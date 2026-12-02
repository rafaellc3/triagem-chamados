from pathlib import Path

import pytest

from triagem.dados import ler_chamados
from triagem.regras import CATEGORIAS, PRIORIDADES

RAIZ = Path(__file__).resolve().parents[1]


def _csv(tmp_path, conteudo: str) -> Path:
    caminho = tmp_path / "c.csv"
    caminho.write_text(conteudo, encoding="utf-8")
    return caminho


def test_conjunto_do_repositorio_e_valido():
    chamados = ler_chamados(RAIZ / "dados" / "chamados.csv")
    assert len(chamados) == 120
    assert all(c.rotulado for c in chamados)
    assert {c.categoria for c in chamados} == set(CATEGORIAS)
    assert {c.prioridade for c in chamados} == set(PRIORIDADES)
    assert any("injecao" in c.etiquetas for c in chamados)


def test_csv_sem_rotulo_e_aceito(tmp_path):
    chamados = ler_chamados(_csv(tmp_path, "id,texto\n1,impressora sem toner\n"))
    assert not chamados[0].rotulado


@pytest.mark.parametrize(
    ("conteudo", "trecho"),
    [
        ("codigo,texto\n1,x\n", "colunas"),
        ("id,texto\n1,x\n1,y\n", "repetido"),
        ("id,texto,categoria\n1,x,telefonia\n", "categoria"),
        ("id,texto,prioridade\n1,x,urgente\n", "prioridade"),
        ("id,texto\n1,\n", "obrigatórios"),
    ],
)
def test_erros_de_entrada(tmp_path, conteudo, trecho):
    with pytest.raises(ValueError, match=trecho):
        ler_chamados(_csv(tmp_path, conteudo))
