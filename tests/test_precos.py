import pytest

from triagem.precos import custo_usd, resolver_modelo


def test_custo_com_cache():
    uso = {
        "input_tokens": 1_000_000,
        "output_tokens": 100_000,
        "cache_creation_input_tokens": 1_000_000,
        "cache_read_input_tokens": 1_000_000,
    }
    # 2,00 + 2,50 (escrita 1,25x) + 0,10 (leitura 0,05x no Sonnet 5.5) + 1,00 de saída
    assert custo_usd("claude-sonnet-5-5", uso) == pytest.approx(5.60)
    # Haiku 5.5 lê o cache a 0,1x: 0,10 + 0,125 + 0,01 + 0,05
    assert custo_usd("claude-haiku-5-5", uso) == pytest.approx(0.285)


def test_campos_ausentes_contam_zero():
    assert custo_usd("claude-haiku-5-5", {"input_tokens": 1000, "output_tokens": None}) == pytest.approx(0.0001)


def test_modelo_sem_preco_e_erro():
    with pytest.raises(KeyError):
        custo_usd("claude-desconhecido", {})


def test_apelidos():
    assert resolver_modelo(" Opus ") == "claude-opus-5-5"
    assert resolver_modelo("claude-haiku-5-5") == "claude-haiku-5-5"
