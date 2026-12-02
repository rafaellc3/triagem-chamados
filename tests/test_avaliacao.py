import asyncio
import json

import anthropic
from conftest import ClienteFalso, classificacao, resposta

from triagem.avaliacao import Variante, avaliar
from triagem.dados import Chamado

CHAMADOS = [
    Chamado("A", "senha bloqueada", "acesso", "alta"),
    Chamado("B", "vpn caiu", "rede", "media", ("ambiguo",)),
    Chamado("C", "sem rótulo"),
]
HAIKU = Variante("claude-haiku-5-5", "low")


def _ler(caminho):
    return [json.loads(linha) for linha in caminho.read_text(encoding="utf-8").splitlines() if linha.strip()]


def _certo(texto):
    if "senha" in texto:
        return resposta(classificacao("acesso", "alta", 0.95))
    return resposta(classificacao("rede", "alta", 0.7))


async def test_grava_resultado_e_ignora_sem_rotulo(tmp_path):
    cliente = ClienteFalso(_certo)
    resumo = await avaliar(cliente, CHAMADOS, HAIKU, tmp_path)

    linhas = {linha["id"]: linha for linha in _ler(tmp_path / "haiku-low" / "resultados.jsonl")}
    assert set(linhas) == {"A", "B"} and len(cliente.pedidos) == 2
    assert linhas["A"]["acerto_ambos"] is True
    assert linhas["B"]["acerto_categoria"] is True and linhas["B"]["acerto_prioridade"] is False
    assert linhas["B"]["etiquetas"] == ["ambiguo"]
    assert linhas["A"]["custo_usd"] > 0
    assert resumo.feitos == 2 and resumo.falhas == 0


async def test_retoma_sem_repetir(tmp_path):
    await avaliar(ClienteFalso(_certo), CHAMADOS, HAIKU, tmp_path)
    segundo = ClienteFalso(_certo)
    resumo = await avaliar(segundo, CHAMADOS, HAIKU, tmp_path, repeticoes=2)
    assert len(segundo.pedidos) == 2  # só a repetição 1 de A e B
    assert resumo.pulados == 2 and resumo.feitos == 2
    assert len(_ler(tmp_path / "haiku-low" / "resultados.jsonl")) == 4


async def test_falhas_vao_para_erros_e_sao_tentadas_de_novo(tmp_path):

    def falha(texto):
        if "senha" in texto:
            return resposta(classificacao(), modelo="claude-opus-5-5")
        return anthropic.APIConnectionError(request=None)

    resumo = await avaliar(ClienteFalso(falha), CHAMADOS, HAIKU, tmp_path)
    erros = {e["id"]: e for e in _ler(tmp_path / "haiku-low" / "erros.jsonl")}
    assert erros["A"]["classe"] == "modelo_trocado" and erros["A"]["custo_usd"] > 0
    assert erros["B"]["classe"] == "erro_api"
    assert resumo.falhas == 2 and not (tmp_path / "haiku-low" / "resultados.jsonl").exists()

    novo = ClienteFalso(_certo)
    await avaliar(novo, CHAMADOS, HAIKU, tmp_path)
    assert len(novo.pedidos) == 2


async def test_tempo_esgotado(tmp_path):
    class Lento(ClienteFalso):
        async def _create(self, **pedido):
            await asyncio.sleep(1)

    resumo = await avaliar(Lento(None), CHAMADOS[:1], HAIKU, tmp_path, tempo_limite_s=0.01)
    erro = _ler(tmp_path / "haiku-low" / "erros.jsonl")[0]
    assert erro["classe"] == "tempo_esgotado" and resumo.falhas == 1


async def test_cortada_conta_como_truncada_e_nao_como_acerto(tmp_path):
    await avaliar(ClienteFalso(lambda _: resposta("", parada="max_tokens")), CHAMADOS[:1], HAIKU, tmp_path)
    linha = _ler(tmp_path / "haiku-low" / "resultados.jsonl")[0]
    assert linha["status"] == "truncado" and linha["acerto_ambos"] is False
