"""Roda o conjunto rotulado em um modelo e grava cada resposta.

Cada variante (modelo + esforço) tem uma pasta com:
- resultados.jsonl: uma linha por (chamado, repetição) que produziu resposta;
- erros.jsonl: uma linha por tentativa que falhou antes de produzir resposta.

A linha é gravada assim que o chamado termina. Rodar de novo retoma de onde parou:
o que já está em resultados.jsonl não roda outra vez. Falha não ocupa lugar em
resultados.jsonl, então é tentada de novo na próxima execução.
"""

from __future__ import annotations

import asyncio
import json
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import anthropic

from .classificador import Classificacao, FalhaDeClassificacao, classificar
from .dados import Chamado
from .precos import APELIDOS, custo_usd

TEMPO_LIMITE_S = 120.0


@dataclass(frozen=True)
class Variante:
    modelo: str
    esforco: str

    @property
    def nome(self) -> str:
        apelido = next((a for a, m in APELIDOS.items() if m == self.modelo), self.modelo)
        return f"{apelido}-{self.esforco}"


@dataclass
class Resumo:
    variante: str
    feitos: int
    pulados: int
    falhas: int
    custo_usd: float


def _agora() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _chaves_feitas(caminho: Path) -> set[tuple[str, int]]:
    if not caminho.exists():
        return set()
    feitas = set()
    with caminho.open(encoding="utf-8") as arquivo:
        for linha in arquivo:
            if linha.strip():
                dado = json.loads(linha)
                feitas.add((dado["id"], dado["rep"]))
    return feitas


def _linha_resultado(chamado: Chamado, rep: int, variante: Variante, c: Classificacao) -> dict[str, Any]:
    ok = not c.truncada
    return {
        "id": chamado.id,
        "rep": rep,
        "variante": variante.nome,
        "modelo_pedido": variante.modelo,
        "modelo": c.modelo,
        "esforco": variante.esforco,
        "etiquetas": list(chamado.etiquetas),
        "categoria_esperada": chamado.categoria,
        "prioridade_esperada": chamado.prioridade,
        "categoria": c.categoria,
        "prioridade": c.prioridade,
        "confianca": c.confianca,
        "justificativa": c.justificativa,
        "acerto_categoria": ok and c.categoria == chamado.categoria,
        "acerto_prioridade": ok and c.prioridade == chamado.prioridade,
        "acerto_ambos": ok and c.categoria == chamado.categoria and c.prioridade == chamado.prioridade,
        "status": "ok" if ok else "truncado",
        "motivo_parada": c.motivo_parada,
        "uso": c.uso,
        "custo_usd": round(custo_usd(variante.modelo, c.uso), 8),
        "latencia_s": c.latencia_s,
        "em": _agora(),
    }


async def avaliar(
    cliente: Any,
    chamados: Iterable[Chamado],
    variante: Variante,
    pasta: Path,
    *,
    repeticoes: int = 1,
    concorrencia: int = 8,
    tempo_limite_s: float = TEMPO_LIMITE_S,
    ao_terminar: Callable[[str], None] | None = None,
) -> Resumo:
    rotulados = [c for c in chamados if c.rotulado]
    destino = pasta / variante.nome
    destino.mkdir(parents=True, exist_ok=True)
    arquivo_resultados = destino / "resultados.jsonl"
    arquivo_erros = destino / "erros.jsonl"

    feitas = _chaves_feitas(arquivo_resultados)
    pendentes = [(c, r) for r in range(repeticoes) for c in rotulados if (c.id, r) not in feitas]
    semaforo = asyncio.Semaphore(concorrencia)
    resumo = Resumo(variante.nome, 0, len(rotulados) * repeticoes - len(pendentes), 0, 0.0)

    def gravar(caminho: Path, dado: dict[str, Any]) -> None:
        with caminho.open("a", encoding="utf-8") as arquivo:
            arquivo.write(json.dumps(dado, ensure_ascii=False) + "\n")

    async def um(chamado: Chamado, rep: int) -> None:
        async with semaforo:
            try:
                c = await asyncio.wait_for(
                    classificar(cliente, chamado.texto, modelo=variante.modelo, esforco=variante.esforco),
                    timeout=tempo_limite_s,
                )
            except FalhaDeClassificacao as falha:
                custo = custo_usd(variante.modelo, falha.uso) if falha.uso else 0.0
                _registrar_falha(chamado, rep, falha.classe, str(falha), falha.modelo, falha.uso, custo)
                return
            except asyncio.TimeoutError:
                _registrar_falha(chamado, rep, "tempo_esgotado", f"Passou de {tempo_limite_s:.0f} s.")
                return
            except anthropic.APIError as erro:
                _registrar_falha(chamado, rep, "erro_api", f"{type(erro).__name__}: {erro}")
                return

            linha = _linha_resultado(chamado, rep, variante, c)
            gravar(arquivo_resultados, linha)
            resumo.feitos += 1
            resumo.custo_usd += linha["custo_usd"]
            if ao_terminar:
                ao_terminar(chamado.id)

    def _registrar_falha(
        chamado: Chamado,
        rep: int,
        classe: str,
        mensagem: str,
        modelo: str | None = None,
        uso: dict | None = None,
        custo: float = 0.0,
    ) -> None:
        gravar(
            arquivo_erros,
            {
                "id": chamado.id,
                "rep": rep,
                "variante": variante.nome,
                "classe": classe,
                "mensagem": mensagem,
                "modelo": modelo,
                "uso": uso,
                "custo_usd": round(custo, 8),
                "em": _agora(),
            },
        )
        resumo.falhas += 1
        resumo.custo_usd += custo

    await asyncio.gather(*(um(c, r) for c, r in pendentes))
    return resumo
