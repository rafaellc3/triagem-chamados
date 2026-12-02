"""Preço por milhão de tokens (USD) e cálculo de custo a partir do uso real.

Fonte: tabela de preços da Anthropic para a API direta, conferida em 02/12/2026.
Escrita em cache (5 minutos) custa 1,25x a entrada. Leitura de cache custa 0,05x no Opus 5.5
e no Sonnet 5.5 e 0,1x no Haiku 5.5. Este projeto não usa cache; o cálculo fica certo caso use.
"""

from __future__ import annotations

from collections.abc import Mapping

PRECOS_USD_POR_MTOK: dict[str, tuple[float, float]] = {
    "claude-haiku-5-5": (0.10, 0.50),
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-opus-5-5": (4.00, 20.00),
}

# Multiplicador da leitura de cache sobre o preço de entrada.
LEITURA_CACHE = {"claude-haiku-5-5": 0.10, "claude-sonnet-5-5": 0.05, "claude-opus-5-5": 0.05}

APELIDOS = {
    "haiku": "claude-haiku-5-5",
    "sonnet": "claude-sonnet-5-5",
    "opus": "claude-opus-5-5",
}


def resolver_modelo(nome: str) -> str:
    return APELIDOS.get(nome.strip().lower(), nome.strip())


def custo_usd(modelo: str, uso: Mapping[str, int | None]) -> float:
    """Custo de uma chamada. Modelo fora da tabela gera erro: custo errado é pior que nenhum."""
    if modelo not in PRECOS_USD_POR_MTOK:
        raise KeyError(f"Sem preço para {modelo}; acrescente em PRECOS_USD_POR_MTOK.")
    entrada, saida = PRECOS_USD_POR_MTOK[modelo]
    tokens_entrada = uso.get("input_tokens") or 0
    tokens_saida = uso.get("output_tokens") or 0
    escrita_cache = uso.get("cache_creation_input_tokens") or 0
    leitura_cache = uso.get("cache_read_input_tokens") or 0
    return (
        tokens_entrada * entrada
        + escrita_cache * entrada * 1.25
        + leitura_cache * entrada * LEITURA_CACHE[modelo]
        + tokens_saida * saida
    ) / 1_000_000
