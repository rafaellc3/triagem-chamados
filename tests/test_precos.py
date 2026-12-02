import pytest

from triagem.precos import custo_usd, resolver_modelo


def test_custo_com_cache():
    uso = {
        "input_tokens": 1_000_000,
        "output_tokens": 100_000,
        "cache_creation_input_tokens": 1_000_000,
        "cache_read_input_tokens": 1_000_000,
    }
    # 2,00 + 2,50 (escrita 1,25x) + 0,20 (leitura 0,1x) + 1,00 de saída
    assert custo_usd("claude-sonnet-5-5", uso) == pytest.approx(5.70)


def test_campos_ausentes_contam_zero():
    assert custo_usd("claude-haiku-5-5", {"input_tokens": 1000, "output_tokens": None}) == pytest.approx(0.0001)


def test_modelo_sem_preco_e_erro():
    with pytest.raises(KeyError):
        custo_usd("claude-desconhecido", {})


def test_apelidos():
    assert resolver_modelo(" Opus ") == "claude-opus-5-5"
    assert resolver_modelo("claude-haiku-5-5") == "claude-haiku-5-5"
