"""Protocolo da RAAS, com dados 100% fictícios."""
import datetime as dt
import pathlib

import test_raas_regras as base
from pec_bpa_raas.core.layout import carrega_layout, interpreta_linha
from pec_bpa_raas.core.relatorio import Relatorio
from pec_bpa_raas.raas import gerador
from pec_bpa_raas.raas.protocolo import IDENTIFICACAO, grava_protocolo, monta_protocolo, nome_protocolo

MOMENTO = dt.datetime(2026, 11, 27, 9, 5, 3)


def _remessa():
    layout = carrega_layout("raas", {"15": {"campos": {"ras_autorizacao": {"obrigatorio": False}}}})
    dados = base.dados_base(acoes=[base.acao_base(1), base.acao_base(2, data_aaaammdd=20261012)])
    rel = Relatorio()
    linhas, _ = gerador.monta_remessa(dados, base.CFG, "202610", base.SIGTAP, layout, rel, dt.date(2026, 11, 27))
    return linhas, layout


def test_nome_como_no_raas3():
    assert nome_protocolo("pasta/AA999999.OUT").name == "AA999999_PROTOCOLO.OUT"


def test_formato_e_totais_do_arquivo():
    linhas, layout = _remessa()
    texto = monta_protocolo(linhas, layout, pathlib.Path("AA999999_PROTOCOLO.OUT"), MOMENTO)
    p = texto.split("\r\n")
    assert len(p) == 57 and p[-1] == "" and "\n" not in texto.replace("\r\n", "")
    assert p[0] == p[3] == "*" * 85 and p[5] == "-" * 85
    assert p[2] == "27/11/2026  09:05:03    RELATORIO DE OCORRENCIA NA EXPORTAÇÃO DO RAAS        202610"
    assert p[26] == "     NOME: AA999999_PROTOCOLO.OUT"
    assert p[27:30] == ["     ATENDIMENTOS EXPORTADOS : 1", "     TOTAL DE AÇÕES          : 2",
                        "     SOMA DAS QUANT DAS AÇÕES: 2"]
    assert p[44] == "CAMPO DE CONTROLE : " + interpreta_linha(layout["01"], linhas[0])["cbc_smt_vrf"]
    assert p[53].strip() == IDENTIFICACAO


def test_grava_ao_lado_do_arquivo(tmp_path):
    linhas, layout = _remessa()
    caminho = grava_protocolo(linhas, layout, tmp_path / "AA999999.OUT", MOMENTO)
    assert caminho == tmp_path.resolve() / "AA999999_PROTOCOLO.OUT"
    assert f"NOME: {caminho}" in caminho.read_bytes().decode("latin-1")
