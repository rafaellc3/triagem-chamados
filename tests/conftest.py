"""Cliente falso: devolve respostas no formato do SDK sem chamar a API."""

from __future__ import annotations

import json
from types import SimpleNamespace
from typing import Any

import pytest


def resposta(
    dados: dict[str, Any] | str | None = None,
    *,
    modelo: str = "claude-haiku-5-5",
    parada: str = "end_turn",
    entrada: int = 900,
    saida: int = 60,
) -> SimpleNamespace:
    texto = dados if isinstance(dados, str) else json.dumps(dados or {})
    return SimpleNamespace(
        content=[SimpleNamespace(type="thinking", thinking="..."), SimpleNamespace(type="text", text=texto)],
        model=modelo,
        stop_reason=parada,
        usage=SimpleNamespace(
            input_tokens=entrada,
            output_tokens=saida,
            cache_creation_input_tokens=0,
            cache_read_input_tokens=0,
        ),
    )


def classificacao(categoria="acesso", prioridade="media", confianca=0.9, justificativa="ok") -> dict[str, Any]:
    return {
        "categoria": categoria,
        "prioridade": prioridade,
        "confianca": confianca,
        "justificativa": justificativa,
    }


class ClienteFalso:
    """`responder(texto_do_pedido) -> resposta | Exception`. Guarda cada pedido recebido."""

    def __init__(self, responder):
        self.pedidos: list[dict[str, Any]] = []
        self._responder = responder
        self.messages = SimpleNamespace(create=self._create)

    async def _create(self, **pedido: Any) -> SimpleNamespace:
        self.pedidos.append(pedido)
        saida = self._responder(pedido["messages"][0]["content"])
        if isinstance(saida, BaseException):
            raise saida
        return saida


@pytest.fixture
def cliente_falso():
    return ClienteFalso
