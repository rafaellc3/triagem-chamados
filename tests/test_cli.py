from pathlib import Path

from triagem import cli
from triagem.dados import Chamado

RAIZ = Path(__file__).resolve().parents[1]


def test_amostra_espalhada():
    chamados = [Chamado(str(i), "x", "acesso", "baixa") for i in range(120)]
    amostra = cli._amostra(chamados, 5)
    assert [c.id for c in amostra] == ["0", "24", "48", "72", "96"]
    assert cli._amostra(chamados, None) == chamados


def test_avaliar_sem_confirmacao_nao_chama_a_api(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr("builtins.input", lambda _: "n")
    monkeypatch.setattr(cli, "_cliente", lambda: (_ for _ in ()).throw(AssertionError("não devia criar cliente")))
    codigo = cli.main(
        [
            "avaliar",
            "--dados",
            str(RAIZ / "dados" / "chamados.csv"),
            "--limite",
            "3",
            "--modelos",
            "haiku",
            "--resultados",
            str(tmp_path),
        ]
    )
    assert codigo == 1
    assert "Nada foi rodado" in capsys.readouterr().out
