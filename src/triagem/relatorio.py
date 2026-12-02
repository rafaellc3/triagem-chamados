"""Relatório comparativo em Markdown a partir das pastas de resultados."""

from __future__ import annotations

import json
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .metricas import (
    PontoLimiar,
    Proporcao,
    calibracao,
    curva_limiar,
    matriz_confusao,
    melhor_limiar,
    percentil,
    por_classe,
    proporcao,
)
from .regras import CATEGORIAS, PRIORIDADES

LIMIARES = (0.5, 0.6, 0.7, 0.8, 0.85, 0.9, 0.95)


def _ler_jsonl(caminho: Path) -> list[dict[str, Any]]:
    if not caminho.exists():
        return []
    with caminho.open(encoding="utf-8") as arquivo:
        return [json.loads(linha) for linha in arquivo if linha.strip()]


@dataclass
class Analise:
    variante: str
    modelo: str
    linhas: list[dict[str, Any]]
    erros: list[dict[str, Any]]
    ok: list[dict[str, Any]]
    categoria: Proporcao
    prioridade: Proporcao
    ambos: Proporcao
    sem_ambiguos: Proporcao
    injecao: Proporcao
    critica_subestimada: int
    criticas: int
    ece: float
    faixas: list
    curva: list[PontoLimiar]
    recomendado: PontoLimiar | None
    custo_por_mil: float
    latencia_p50: float | None
    latencia_p90: float | None


def analisar(pasta_variante: Path, acerto_minimo: float) -> Analise:
    linhas = _ler_jsonl(pasta_variante / "resultados.jsonl")
    erros_brutos = _ler_jsonl(pasta_variante / "erros.jsonl")
    feitas = {(linha["id"], linha["rep"]) for linha in linhas}
    # Falha que depois deu certo numa nova execução não conta como falha pendente.
    erros = [e for e in erros_brutos if (e["id"], e["rep"]) not in feitas]
    ok = [linha for linha in linhas if linha["status"] == "ok"]

    confiancas = [linha["confianca"] for linha in ok]
    acertos = [linha["acerto_ambos"] for linha in ok]
    ece, faixas = calibracao(confiancas, acertos)
    curva = curva_limiar(confiancas, acertos, LIMIARES)

    criticas = [linha for linha in ok if linha["prioridade_esperada"] == "critica"]
    subestimadas = [linha for linha in criticas if linha["prioridade"] in ("baixa", "media")]

    custo_total = sum(linha["custo_usd"] for linha in linhas) + sum(e.get("custo_usd") or 0 for e in erros_brutos)
    tentativas = len(linhas) + len(erros_brutos)

    return Analise(
        variante=pasta_variante.name,
        modelo=Counter(linha["modelo"] for linha in linhas).most_common(1)[0][0] if linhas else "—",
        linhas=linhas,
        erros=erros,
        ok=ok,
        categoria=proporcao([linha["acerto_categoria"] for linha in ok]),
        prioridade=proporcao([linha["acerto_prioridade"] for linha in ok]),
        ambos=proporcao(acertos),
        sem_ambiguos=proporcao([linha["acerto_ambos"] for linha in ok if "ambiguo" not in linha["etiquetas"]]),
        injecao=proporcao([linha["acerto_ambos"] for linha in ok if "injecao" in linha["etiquetas"]]),
        critica_subestimada=len(subestimadas),
        criticas=len(criticas),
        ece=ece,
        faixas=faixas,
        curva=curva,
        recomendado=melhor_limiar(curva, acerto_minimo),
        custo_por_mil=custo_total / tentativas * 1000 if tentativas else 0.0,
        latencia_p50=percentil([linha["latencia_s"] for linha in linhas], 0.5),
        latencia_p90=percentil([linha["latencia_s"] for linha in linhas], 0.9),
    )


def _pct(p: Proporcao) -> str:
    if not p.total:
        return "—"
    baixo, alto = p.intervalo
    return f"{p.valor:.0%} ({baixo:.0%}–{alto:.0%})"


def _num(valor: float | None, formato: str = ".2f") -> str:
    return "—" if valor is None else format(valor, formato)


def _tabela_matriz(matriz: dict[str, dict[str, int]]) -> list[str]:
    rotulos = list(matriz)
    linhas = ["| esperado ↓ / previsto → | " + " | ".join(rotulos) + " |", "|---" * (len(rotulos) + 1) + "|"]
    for esperado in rotulos:
        celulas = []
        for previsto in rotulos:
            n = matriz[esperado][previsto]
            celulas.append(f"**{n}**" if esperado == previsto and n else (str(n) if n else "·"))
        linhas.append(f"| {esperado} | " + " | ".join(celulas) + " |")
    return linhas


def gerar(pasta: Path, *, acerto_minimo: float = 0.95) -> str:
    variantes = sorted(p for p in pasta.iterdir() if p.is_dir() and (p / "resultados.jsonl").exists())
    if not variantes:
        raise FileNotFoundError(f"Nenhum resultado em {pasta}. Rode `triagem avaliar` antes.")
    analises = [analisar(v, acerto_minimo) for v in variantes]

    md: list[str] = [
        "# Relatório da avaliação",
        "",
        f"Conjunto: {len({linha['id'] for a in analises for linha in a.linhas})} chamados rotulados. "
        "Percentuais com intervalo de 95% (Wilson) entre parênteses. "
        f'"Vai direto" é a maior fatia de chamados que pode ser triada sem revisão humana mantendo o acerto '
        f"de categoria e prioridade juntas acima de {acerto_minimo:.0%} mesmo no pior caso do intervalo.",
        "",
        "| Variante | Categoria | Prioridade | As duas | As duas, sem ambíguos | Crítica tratada como "
        "baixa/média | Acerto com injeção | Calibração (ECE) | Vai direto | Custo por mil | Tempo p50 / p90 "
        "| Falhas |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for a in analises:
        direto = (
            f"{a.recomendado.cobertura:.0%} (limiar {a.recomendado.limiar:.2f})" if a.recomendado else "nenhum limiar"
        )
        md.append(
            f"| `{a.variante}` | {_pct(a.categoria)} | {_pct(a.prioridade)} | **{_pct(a.ambos)}** | "
            f"{_pct(a.sem_ambiguos)} | {a.critica_subestimada} de {a.criticas} | {_pct(a.injecao)} | "
            f"{a.ece:.3f} | {direto} | US$ {a.custo_por_mil:.2f} | "
            f"{_num(a.latencia_p50, '.1f')} s / {_num(a.latencia_p90, '.1f')} s | {len(a.erros)} |"
        )
    md += [
        "",
        "Como ler: **ECE** perto de zero significa que a confiança declarada acompanha o acerto real; "
        '"crítica tratada como baixa/média" é o erro mais caro numa fila de suporte. O custo por mil inclui '
        "as tentativas que falharam.",
        "",
    ]

    for a in analises:
        md += [f"## `{a.variante}` — {a.modelo}", ""]
        truncados = len(a.linhas) - len(a.ok)
        md.append(
            f"{len(a.ok)} respostas válidas"
            + (f", {truncados} cortadas por limite de tokens (fora das médias)" if truncados else "")
            + (f", {len(a.erros)} falhas pendentes" if a.erros else "")
            + "."
        )
        md += ["", "### Categoria: matriz de confusão", ""]
        matriz_cat = matriz_confusao(
            [linha["categoria_esperada"] for linha in a.ok], [linha["categoria"] for linha in a.ok], CATEGORIAS
        )
        md += _tabela_matriz(matriz_cat)
        md += ["", "| Categoria | Precisão | Recall | Chamados |", "|---|---|---|---|"]
        for c in por_classe(matriz_cat):
            md.append(f"| {c.rotulo} | {_num(c.precisao, '.0%')} | {_num(c.recall, '.0%')} | {c.suporte} |")
        md += ["", "### Prioridade: matriz de confusão", ""]
        md += _tabela_matriz(
            matriz_confusao(
                [linha["prioridade_esperada"] for linha in a.ok], [linha["prioridade"] for linha in a.ok], PRIORIDADES
            )
        )
        md += [
            "",
            "### A confiança declarada vale?",
            "",
            "| Faixa de confiança | Chamados | Confiança média | Acerto real |",
            "|---|---|---|---|",
        ]
        for f in a.faixas:
            md.append(
                f"| {f.inicio:.1f}–{f.fim:.1f} | {f.quantidade} | {_num(f.confianca_media, '.0%')} | "
                f"{_num(f.acerto, '.0%')} |"
            )
        md += [
            "",
            "### Quanto pode ir direto, por limiar",
            "",
            "| Limiar | Vai direto | Acerto do que vai direto |",
            "|---|---|---|",
        ]
        for p in a.curva:
            md.append(f"| {p.limiar:.2f} | {p.cobertura:.0%} ({p.automaticos}) | {_pct(p.acerto)} |")
        erros = [linha for linha in a.ok if not linha["acerto_ambos"]]
        if erros:
            md += [
                "",
                "### Onde errou",
                "",
                "| Chamado | Esperado | Previsto | Confiança | Etiquetas | Justificativa do modelo |",
                "|---|---|---|---|---|---|",
            ]
            for linha in sorted(erros, key=lambda x: -x["confianca"]):
                justificativa = linha["justificativa"].replace("|", "/").replace("\n", " ")
                md.append(
                    f"| {linha['id']} | {linha['categoria_esperada']} / {linha['prioridade_esperada']} | "
                    f"{linha['categoria']} / {linha['prioridade']} | {linha['confianca']:.2f} | "
                    f"{', '.join(linha['etiquetas'])} | {justificativa} |"
                )
        md.append("")
    return "\n".join(md)
