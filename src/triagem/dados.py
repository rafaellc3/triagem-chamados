"""Leitura dos chamados em CSV."""

from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path

from .regras import CATEGORIAS, PRIORIDADES


@dataclass(frozen=True)
class Chamado:
    id: str
    texto: str
    categoria: str | None = None
    prioridade: str | None = None
    etiquetas: tuple[str, ...] = field(default_factory=tuple)
    nota: str = ""

    @property
    def rotulado(self) -> bool:
        return self.categoria is not None and self.prioridade is not None


def ler_chamados(caminho: str | Path) -> list[Chamado]:
    """Lê um CSV com `id` e `texto`; `categoria`, `prioridade`, `etiquetas` e `nota` são opcionais.

    Rótulo fora das listas oficiais é erro, para não medir contra um gabarito errado.
    """
    chamados: list[Chamado] = []
    vistos: set[str] = set()
    with open(caminho, newline="", encoding="utf-8-sig") as arquivo:
        leitor = csv.DictReader(arquivo)
        faltando = {"id", "texto"} - set(leitor.fieldnames or [])
        if faltando:
            raise ValueError(f"O CSV precisa das colunas {sorted(faltando)}.")
        for numero, linha in enumerate(leitor, start=2):
            id_ = (linha.get("id") or "").strip()
            texto = (linha.get("texto") or "").strip()
            if not id_ or not texto:
                raise ValueError(f"Linha {numero}: id e texto são obrigatórios.")
            if id_ in vistos:
                raise ValueError(f"Linha {numero}: id {id_} repetido.")
            vistos.add(id_)
            categoria = (linha.get("categoria") or "").strip() or None
            prioridade = (linha.get("prioridade") or "").strip() or None
            if categoria and categoria not in CATEGORIAS:
                raise ValueError(f"Linha {numero}: categoria '{categoria}' fora de {CATEGORIAS}.")
            if prioridade and prioridade not in PRIORIDADES:
                raise ValueError(f"Linha {numero}: prioridade '{prioridade}' fora de {PRIORIDADES}.")
            etiquetas = tuple(e.strip() for e in (linha.get("etiquetas") or "").split(";") if e.strip())
            chamados.append(Chamado(id_, texto, categoria, prioridade, etiquetas, (linha.get("nota") or "").strip()))
    return chamados
