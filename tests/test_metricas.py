import pytest

from triagem.metricas import (
    calibracao,
    curva_limiar,
    matriz_confusao,
    melhor_limiar,
    percentil,
    por_classe,
    proporcao,
    wilson,
)


def test_wilson_valores_conhecidos():
    baixo, alto = wilson(8, 10)
    assert baixo == pytest.approx(0.4902, abs=1e-3)
    assert alto == pytest.approx(0.9433, abs=1e-3)
    assert wilson(0, 0) == (0.0, 0.0)
    assert wilson(10, 10)[1] == pytest.approx(1.0)


def test_proporcao():
    p = proporcao([True, True, False, True])
    assert (p.acertos, p.total, p.valor) == (3, 4, 0.75)


def test_matriz_e_por_classe():
    m = matriz_confusao(["a", "a", "b", "b"], ["a", "b", "b", "b"], ["a", "b", "c"])
    assert m["a"] == {"a": 1, "b": 1, "c": 0}
    classes = {c.rotulo: c for c in por_classe(m)}
    assert classes["a"].precisao == 1.0 and classes["a"].recall == 0.5
    assert classes["b"].precisao == pytest.approx(2 / 3) and classes["b"].recall == 1.0
    assert classes["c"].precisao is None and classes["c"].suporte == 0


def test_calibracao_perfeita_e_exagerada():
    ece, _ = calibracao([0.9] * 10, [True] * 9 + [False])
    assert ece == pytest.approx(0.0)
    ece, faixas = calibracao([0.95] * 10, [True] * 5 + [False] * 5)
    assert ece == pytest.approx(0.45)
    assert faixas[-1].quantidade == 10


def test_confianca_1_cai_na_ultima_faixa():
    _, faixas = calibracao([1.0, 0.1], [True, False])
    assert faixas[-1].quantidade == 1 and faixas[0].quantidade == 1


def test_curva_e_melhor_limiar():
    confiancas = [0.99] * 100 + [0.6] * 50
    acertos = [True] * 100 + [True] * 25 + [False] * 25
    curva = curva_limiar(confiancas, acertos, [0.5, 0.9])
    assert curva[0].cobertura == 1.0 and curva[0].acerto.valor == pytest.approx(125 / 150)
    assert curva[1].automaticos == 100 and curva[1].cobertura == pytest.approx(2 / 3)
    escolhido = melhor_limiar(curva, 0.95)
    assert escolhido is not None and escolhido.limiar == 0.9
    assert melhor_limiar(curva, 0.999) is None


def test_percentil():
    assert percentil([], 0.5) is None
    assert percentil([1, 2, 3, 4], 0.5) == 2.5
    assert percentil([5], 0.9) == 5
