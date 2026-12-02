"""Linha de comando: `triagem classificar`, `triagem avaliar` e `triagem relatorio`."""

from __future__ import annotations

import argparse
import asyncio
import csv
import json
import sys
from pathlib import Path

from .avaliacao import Variante, avaliar
from .classificador import FalhaDeClassificacao, classificar
from .dados import Chamado, ler_chamados
from .precos import PRECOS_USD_POR_MTOK, custo_usd, resolver_modelo
from .relatorio import gerar

ESFORCOS = ("low", "medium", "high", "xhigh", "max")


def _cliente():
    import anthropic

    return anthropic.AsyncAnthropic(max_retries=4)


def _modelo(nome: str) -> str:
    modelo = resolver_modelo(nome)
    if modelo not in PRECOS_USD_POR_MTOK:
        raise SystemExit(f"Modelo desconhecido: {nome}. Use haiku, sonnet, opus ou um id da tabela de preços.")
    return modelo


# --------------------------------------------------------------------------- classificar


async def _classificar(args: argparse.Namespace) -> int:
    modelo = _modelo(args.modelo)
    cliente = _cliente()

    if args.texto:
        c = await classificar(cliente, args.texto, modelo=modelo, esforco=args.esforco)
        revisar = c.confianca is None or c.confianca < args.limiar
        print(f"Categoria:  {c.categoria}")
        print(f"Prioridade: {c.prioridade}")
        print(f"Confiança:  {c.confianca:.2f}" + ("  → revisão humana" if revisar else "  → pode ir direto"))
        print(f"Motivo:     {c.justificativa}")
        print(f"Custo:      US$ {custo_usd(modelo, c.uso):.5f} em {c.latencia_s:.1f} s ({c.modelo})")
        return 0

    chamados = ler_chamados(args.csv)
    saida = Path(args.saida or Path(args.csv).with_name(Path(args.csv).stem + "-triado.csv"))
    semaforo = asyncio.Semaphore(args.concorrencia)
    custo_total = 0.0

    async def um(ch: Chamado) -> dict[str, object]:
        nonlocal custo_total
        async with semaforo:
            try:
                c = await classificar(cliente, ch.texto, modelo=modelo, esforco=args.esforco)
            except FalhaDeClassificacao as falha:
                return {"id": ch.id, "texto": ch.texto, "revisao_humana": "sim", "justificativa": f"[{falha.classe}]"}
        custo_total += custo_usd(modelo, c.uso)
        revisar = c.confianca is None or c.confianca < args.limiar
        return {
            "id": ch.id,
            "texto": ch.texto,
            "categoria": c.categoria or "",
            "prioridade": c.prioridade or "",
            "confianca": f"{c.confianca:.2f}" if c.confianca is not None else "",
            "revisao_humana": "sim" if revisar else "não",
            "justificativa": c.justificativa,
        }

    linhas = await asyncio.gather(*(um(ch) for ch in chamados))
    campos = ["id", "texto", "categoria", "prioridade", "confianca", "revisao_humana", "justificativa"]
    with saida.open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=campos)
        escritor.writeheader()
        escritor.writerows(linhas)
    revisao = sum(1 for linha in linhas if linha["revisao_humana"] == "sim")
    print(
        f"{len(linhas)} chamados triados em {saida}: {len(linhas) - revisao} direto, {revisao} para revisão humana "
        f"(limiar {args.limiar:.2f}). Custo: US$ {custo_total:.4f}."
    )
    return 0


# --------------------------------------------------------------------------- avaliar


def _amostra(chamados: list[Chamado], limite: int | None) -> list[Chamado]:
    """Amostra espalhada pelo conjunto (que vem agrupado por categoria)."""
    if not limite or limite >= len(chamados):
        return chamados
    passo = len(chamados) / limite
    return [chamados[int(i * passo)] for i in range(limite)]


def _custo_medio_ja_medido(pasta: Path, variante: Variante) -> float | None:
    arquivo = pasta / variante.nome / "resultados.jsonl"
    if not arquivo.exists():
        return None
    custos = [json.loads(linha)["custo_usd"] for linha in arquivo.open(encoding="utf-8") if linha.strip()]
    return sum(custos) / len(custos) if custos else None


async def _avaliar(args: argparse.Namespace) -> int:
    chamados = _amostra([c for c in ler_chamados(args.dados) if c.rotulado], args.limite)
    variantes = [Variante(_modelo(m), args.esforco) for m in args.modelos.split(",") if m.strip()]
    pasta = Path(args.resultados)

    print(f"Plano: {len(chamados)} chamados × {args.repeticoes} repetição(ões) em {len(variantes)} variante(s).")
    sem_medicao = []
    total_estimado = 0.0
    for v in variantes:
        medio = _custo_medio_ja_medido(pasta, v)
        if medio is None:
            sem_medicao.append(v.nome)
            print(f"  {v.nome}: custo ainda não medido")
        else:
            estimado = medio * len(chamados) * args.repeticoes
            total_estimado += estimado
            print(f"  {v.nome}: ~US$ {estimado:.2f} (média medida de US$ {medio:.5f} por chamado)")
    if sem_medicao and not args.limite:
        print("  Dica: rode antes com --limite 5 para medir o custo real por chamado.")
    if not sem_medicao:
        print(f"  Total estimado (sem contar o que já está gravado): ~US$ {total_estimado:.2f}")

    if not args.sim:
        resposta = input("Rodar? Isto chama a API e tem custo. [s/N] ").strip().lower()
        if resposta not in ("s", "sim"):
            print("Nada foi rodado.")
            return 1

    cliente = _cliente()
    for v in variantes:
        resumo = await avaliar(cliente, chamados, v, pasta, repeticoes=args.repeticoes, concorrencia=args.concorrencia)
        print(
            f"{resumo.variante}: {resumo.feitos} novos, {resumo.pulados} já gravados, {resumo.falhas} falhas, "
            f"US$ {resumo.custo_usd:.4f} nesta execução."
        )
    print(f"Pronto. Gere o relatório com: triagem relatorio --resultados {pasta}")
    return 0


# --------------------------------------------------------------------------- relatorio


def _relatorio(args: argparse.Namespace) -> int:
    pasta = Path(args.resultados)
    texto = gerar(pasta, acerto_minimo=args.acerto_minimo)
    saida = Path(args.saida) if args.saida else pasta / "relatorio.md"
    saida.write_text(texto + "\n", encoding="utf-8")
    print(f"Relatório em {saida}")
    return 0


# --------------------------------------------------------------------------- entrada


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="triagem", description=__doc__)
    sub = parser.add_subparsers(dest="comando", required=True)

    p = sub.add_parser("classificar", help="classifica um chamado ou uma planilha")
    p.add_argument("texto", nargs="?", help="texto do chamado (ou use --csv)")
    p.add_argument("--csv", help="CSV com colunas id e texto")
    p.add_argument("--saida", help="CSV de saída (padrão: <entrada>-triado.csv)")
    p.add_argument("--modelo", default="haiku")
    p.add_argument("--esforco", default="low", choices=ESFORCOS)
    p.add_argument("--limiar", type=float, default=0.8, help="abaixo disto vai para revisão humana")
    p.add_argument("--concorrencia", type=int, default=8)

    a = sub.add_parser("avaliar", help="mede modelos no conjunto rotulado")
    a.add_argument("--dados", default="dados/chamados.csv")
    a.add_argument("--modelos", default="haiku,sonnet,opus", help="lista separada por vírgula")
    a.add_argument("--esforco", default="low", choices=ESFORCOS)
    a.add_argument("--repeticoes", type=int, default=1)
    a.add_argument("--limite", type=int, help="usa só N chamados, espalhados pelo conjunto (piloto)")
    a.add_argument("--resultados", default="resultados")
    a.add_argument("--concorrencia", type=int, default=8)
    a.add_argument("--sim", action="store_true", help="não pede confirmação antes de gastar")

    r = sub.add_parser("relatorio", help="gera o relatório comparativo em Markdown")
    r.add_argument("--resultados", default="resultados")
    r.add_argument("--acerto-minimo", type=float, default=0.95)
    r.add_argument("--saida")

    args = parser.parse_args(argv)
    if args.comando == "classificar":
        if bool(args.texto) == bool(args.csv):
            parser.error("informe o texto do chamado ou --csv, um dos dois")
        return asyncio.run(_classificar(args))
    if args.comando == "avaliar":
        return asyncio.run(_avaliar(args))
    return _relatorio(args)


if __name__ == "__main__":
    sys.exit(main())
