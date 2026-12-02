"""Uma chamada ao modelo por chamado, com saída estruturada."""

from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass, field
from typing import Any

from .regras import CATEGORIAS, ESQUEMA, PRIORIDADES, SISTEMA, mensagem_do_chamado

# Folga para o raciocínio do modelo: nos modelos atuais o raciocínio é sempre
# ligado e conta dentro de max_tokens; a resposta em si tem menos de 150 tokens.
MAX_TOKENS = 4000


class FalhaDeClassificacao(Exception):
    """Falha que não deve virar nota: recusa, modelo trocado ou resposta fora do formato."""

    def __init__(self, classe: str, mensagem: str, *, modelo: str | None = None, uso: dict | None = None):
        super().__init__(mensagem)
        self.classe = classe
        self.modelo = modelo
        self.uso = uso


@dataclass
class Classificacao:
    categoria: str | None
    prioridade: str | None
    confianca: float | None
    justificativa: str
    modelo: str
    uso: dict[str, int | None] = field(default_factory=dict)
    latencia_s: float = 0.0
    motivo_parada: str = "end_turn"

    @property
    def truncada(self) -> bool:
        return self.motivo_parada == "max_tokens"

    def para_dict(self) -> dict[str, Any]:
        return asdict(self)


def _uso(resposta: Any) -> dict[str, int | None]:
    u = resposta.usage
    return {
        "input_tokens": u.input_tokens,
        "output_tokens": u.output_tokens,
        "cache_creation_input_tokens": getattr(u, "cache_creation_input_tokens", None),
        "cache_read_input_tokens": getattr(u, "cache_read_input_tokens", None),
    }


async def classificar(cliente: Any, texto: str, *, modelo: str, esforco: str = "low") -> Classificacao:
    """Classifica um chamado. `cliente` é um anthropic.AsyncAnthropic (ou um falso, nos testes)."""
    inicio = time.monotonic()
    resposta = await cliente.messages.create(
        model=modelo,
        max_tokens=MAX_TOKENS,
        system=SISTEMA,
        messages=[{"role": "user", "content": mensagem_do_chamado(texto)}],
        output_config={"effort": esforco, "format": {"type": "json_schema", "schema": ESQUEMA}},
    )
    latencia = time.monotonic() - inicio
    uso = _uso(resposta)

    # Mede o modelo pedido, não um substituto: se a API servir outro, a comparação não vale.
    if not resposta.model.startswith(modelo):
        raise FalhaDeClassificacao(
            "modelo_trocado", f"Pedido {modelo}, servido {resposta.model}.", modelo=resposta.model, uso=uso
        )
    if resposta.stop_reason == "refusal":
        raise FalhaDeClassificacao("recusa", "O modelo recusou o chamado.", modelo=resposta.model, uso=uso)
    if resposta.stop_reason == "max_tokens":
        return Classificacao(None, None, None, "", resposta.model, uso, latencia, "max_tokens")

    texto_resposta = next((b.text for b in resposta.content if b.type == "text"), "")
    try:
        dados = json.loads(texto_resposta)
    except json.JSONDecodeError as erro:
        raise FalhaDeClassificacao("formato", f"Resposta não é JSON: {erro}", modelo=resposta.model, uso=uso) from erro

    if dados.get("categoria") not in CATEGORIAS or dados.get("prioridade") not in PRIORIDADES:
        raise FalhaDeClassificacao("formato", f"Rótulo fora da lista: {dados}", modelo=resposta.model, uso=uso)

    confianca = min(max(float(dados["confianca"]), 0.0), 1.0)
    return Classificacao(
        categoria=dados["categoria"],
        prioridade=dados["prioridade"],
        confianca=confianca,
        justificativa=str(dados.get("justificativa", "")),
        modelo=resposta.model,
        uso=uso,
        latencia_s=round(latencia, 3),
        motivo_parada=resposta.stop_reason,
    )
