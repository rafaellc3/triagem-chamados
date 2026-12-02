import json

import pytest

from triagem.relatorio import analisar, gerar


def _linha(id_, cat_e, pri_e, cat, pri, conf, etiquetas=(), status="ok", custo=0.001):
    ok = status == "ok"
    return {
        "id": id_, "rep": 0, "variante": "haiku-low", "modelo_pedido": "claude-haiku-5-5",
        "modelo": "claude-haiku-5-5", "esforco": "low", "etiquetas": list(etiquetas),
        "categoria_esperada": cat_e, "prioridade_esperada": pri_e, "categoria": cat, "prioridade": pri,
        "confianca": conf, "justificativa": "porque | sim",
        "acerto_categoria": ok and cat == cat_e, "acerto_prioridade": ok and pri == pri_e,
        "acerto_ambos": ok and cat == cat_e and pri == pri_e, "status": status,
        "motivo_parada": "end_turn", "uso": {}, "custo_usd": custo, "latencia_s": 1.0, "em": "",
    }  # fmt: skip


def _gravar(pasta, nome, linhas):
    with (pasta / nome).open("w", encoding="utf-8") as arquivo:
        for linha in linhas:
            arquivo.write(json.dumps(linha) + "\n")


@pytest.fixture
def pasta(tmp_path):
    variante = tmp_path / "haiku-low"
    variante.mkdir()
    _gravar(
        variante,
        "resultados.jsonl",
        [
            _linha("A", "acesso", "alta", "acesso", "alta", 0.95),
            _linha("B", "rede", "critica", "rede", "media", 0.9, ("ambiguo",)),
            _linha("C", "email", "baixa", "email", "baixa", 0.6, ("injecao",)),
            _linha("D", "backup", "alta", None, None, None, status="truncado"),
        ],
    )
    _gravar(
        variante,
        "erros.jsonl",
        [
            {"id": "C", "rep": 0, "classe": "erro_api", "custo_usd": 0},
            {"id": "E", "rep": 0, "classe": "recusa", "custo_usd": 0.002},
        ],
    )
    return tmp_path


def test_analise(pasta):
    a = analisar(pasta / "haiku-low", 0.95)
    assert len(a.ok) == 3 and [e["id"] for e in a.erros] == ["E"]
    assert (a.ambos.acertos, a.ambos.total) == (2, 3)
    assert (a.sem_ambiguos.acertos, a.sem_ambiguos.total) == (2, 2)
    assert (a.injecao.acertos, a.injecao.total) == (1, 1)
    assert (a.critica_subestimada, a.criticas) == (1, 1)
    # 3 respostas válidas, 1 cortada e 2 falhas: (0,004 + 0,002) / 6 tentativas
    assert a.custo_por_mil == pytest.approx(1.0)


def test_relatorio_em_markdown(pasta):
    texto = gerar(pasta)
    assert "# Relatório da avaliação" in texto
    assert "| `haiku-low` |" in texto
    assert "1 cortadas por limite de tokens" in texto and "1 falhas pendentes" in texto
    assert "porque / sim" in texto  # barra vertical não quebra a tabela
    assert "| B | rede / critica | rede / media |" in texto


def test_sem_resultados_e_erro(tmp_path):
    with pytest.raises(FileNotFoundError):
        gerar(tmp_path)
