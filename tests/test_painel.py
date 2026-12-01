"""Tela nova: serviço e servidor local. Só dados fictícios."""
import datetime as dt
import http.client
import json
import threading

import pytest

import popula_banco_ficticio as pop
from pec_bpa_raas.core.banco import ErroBanco, conecta_somente_leitura
from pec_bpa_raas.core.relatorio import Relatorio
from pec_bpa_raas.interface import servico, servidor


def test_inicio_sugere_o_mes_anterior_e_o_caps_ad():
    r = servico.inicio(dt.date(2026, 11, 27))
    assert (r["unidade"], r["competencia"]) == ("caps_ad", "202610") and "caps_ad" in r["unidades"]


@pytest.mark.parametrize("unidade,competencia", [("../config/caps_ad", "202610"), ("nao_existe", "202610"), ("caps_ad", "../..")])
def test_recusa_unidade_ou_competencia_que_nao_existe(unidade, competencia):
    with pytest.raises(servico.PedidoInvalido):
        servico.confere_pedido(unidade, competencia)


def test_lista_de_arquivos_diz_o_que_fazer_com_cada_um(tmp_path):
    for nome in ("AA999999.OUT", "AA999999_PROTOCOLO.OUT", "PA999999.OUT", "RELEXP.PRN", "relatorio_bpa.txt"):
        (tmp_path / nome).write_text("x", encoding="ascii")
    lista = servico.lista_arquivos(tmp_path)
    assert [(a["nome"], a["o_que"]) for a in lista] == [
        ("AA999999.OUT", "Importar no RAAS3"), ("AA999999_PROTOCOLO.OUT", "Acompanha o arquivo"),
        ("PA999999.OUT", "Importar no BPA-Mag"), ("RELEXP.PRN", "Acompanha o arquivo")]


class ConexaoFalsa:
    def close(self):
        pass


def test_nome_aparece_na_tela_e_texto_de_erro_inesperado_nao(monkeypatch, tmp_path):
    def raas(cfg, competencia, validar_apenas, pasta, conn, correcoes=None):
        rel = Relatorio()
        rel.erro("paciente:7", "ras_raca", "CAMPO_OBRIGATORIO")
        return rel, None, {"folhas": 1, "acoes": 2, "sigtap_competencia": "202610"}

    def bpa(*args, **kwargs):
        raise ValueError("valor secreto do paciente")

    monkeypatch.setattr(servico, "EXECUTA", {"raas": raas, "bpa": bpa})
    r = servico.processa("caps_ad", "202610", True, raiz=tmp_path, conecta=ConexaoFalsa, nomes=lambda ids: {"7": "TESTE PESSOA"})
    erro = r["sistemas"]["raas"]["ocorrencias"][0]
    assert (erro["quem"], erro["campo"], erro["mensagem"]) == ("TESTE PESSOA", "Raça/cor", "Campo obrigatório vazio")
    assert r["sistemas"]["bpa"] == {"falha": servico.AVISO_FALHA}
    assert "secreto" not in json.dumps(r)


@pytest.fixture
def no_ar():
    app = servidor.Aplicacao(senha="senha-de-teste")
    s = servidor.cria_servidor(app)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    yield app, s.server_address[1]
    s.shutdown()
    s.server_close()


def _pede(porta, metodo, caminho, senha=None, host=None, corpo=None):
    conexao = http.client.HTTPConnection("127.0.0.1", porta, timeout=20)
    cabecalhos = {"Host": host or f"127.0.0.1:{porta}"}
    if senha:
        cabecalhos["X-Senha"] = senha
    conexao.request(metodo, caminho, body=json.dumps(corpo) if corpo is not None else None, headers=cabecalhos)
    resposta = conexao.getresponse()
    texto = resposta.read()
    conexao.close()
    return resposta.status, dict(resposta.getheaders()), texto


def test_pagina_so_abre_com_a_senha_e_pelo_proprio_computador(no_ar):
    _, porta = no_ar
    assert _pede(porta, "GET", "/")[0] == 403
    assert _pede(porta, "GET", "/?s=errada")[0] == 403
    assert _pede(porta, "GET", "/?s=senha-de-teste", host="outro.site:80")[0] == 403
    codigo, cabecalhos, texto = _pede(porta, "GET", "/?s=senha-de-teste")
    assert codigo == 200 and b"app.js" in texto and cabecalhos["Cache-Control"] == "no-store"


def test_dados_so_saem_com_a_senha(no_ar):
    _, porta = no_ar
    assert _pede(porta, "GET", "/api/inicio")[0] == 403
    assert _pede(porta, "POST", "/api/gerar", corpo={"unidade": "caps_ad", "competencia": "202610"})[0] == 403
    assert _pede(porta, "GET", "/api/inicio", senha="senha-de-teste")[0] == 200
    codigo, _, texto = _pede(porta, "POST", "/api/abrir-pasta", senha="senha-de-teste",
                             corpo={"unidade": "..", "competencia": "202610"})
    assert codigo == 400 and "Unidade" in json.loads(texto)["erro"]


def test_arquivos_da_tela_nao_exigem_senha_mas_nada_mais_e_servido(no_ar):
    _, porta = no_ar
    assert _pede(porta, "GET", "/app.js")[0] == 200 and _pede(porta, "GET", "/estilo.css")[0] == 200
    assert _pede(porta, "GET", "/../config/caps_ad.yml")[0] == 403
    assert _pede(porta, "GET", "/.env", senha="senha-de-teste")[0] == 404


@pytest.mark.banco
def test_busca_e_geracao_no_banco_simulado(tmp_path):
    try:
        conecta_somente_leitura().close()
    except (ErroBanco, ImportError):
        pytest.skip("banco simulado indisponível")
    r = servico.processa("caps_teste", "202610", True, raiz=tmp_path)
    raas, bpa = r["sistemas"]["raas"], r["sistemas"]["bpa"]
    assert raas["falha"] is None and bpa["falha"] is None
    assert raas["contagem"]["folhas"] > 0 and raas["arquivo"] is None and r["arquivos"] == []
    quem = {o["quem"] for o in raas["ocorrencias"] if o["registro"] == f"paciente:{pop.CIDADAO_SEM_DOCUMENTO}"}
    assert quem == {"PACIENTE FICTICIO 025"}
