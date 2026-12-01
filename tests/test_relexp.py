"""RELEXP.PRN do BPA, com órgão e totais fictícios."""
import datetime as dt

from pec_bpa_raas.bpa.relexp import IDENTIFICACAO, monta_relexp
from pec_bpa_raas.core import bdsia
from pec_bpa_raas.core.layout import carrega_layout, monta_linha
from pec_bpa_raas.core.relatorio import Relatorio

AJUSTES = {"01": {"campos": {"cbc_versao": {"fim": 126}, "cbc_fim": {"ini": 127, "fim": 128}}}}


def _relexp(versao_banco="202611a"):
    layout = carrega_layout("bpa", AJUSTES)
    rel = Relatorio()
    cabecalho = monta_linha(layout["01"], {
        "cbc_mvm": "202611", "cbc_lin": "27", "cbc_flh": "5", "cbc_smt_vrf": "1171", "cbc_rsp": "ORGAO FICTICIO",
        "cbc_sgl": "TESTE", "cbc_cgccpf": "00000000000000", "cbc_dst": "DESTINO FICTICIO", "cbc_dst_in": "M",
        "cbc_versao": "05.00"}, "cabecalho", rel)
    assert not rel.tem_erros, rel.resumo()
    return monta_relexp(cabecalho, layout["01"], "PA999999.NOV", dt.date(2026, 11, 27), versao_banco)


def test_formato_do_relatorio_do_bpa_mag():
    texto = _relexp()
    linhas = texto.split("\r\n")
    assert len(linhas) == 50 and linhas[-1] == "" and "\n" not in texto.replace("\r\n", "")
    texto.encode("ascii")
    assert linhas[1] == "*" * 67 + "Versao: 05.00"
    assert linhas[3] == "27/11/2026            RELATORIO DE CONTROLE DE REMESSA                NOV/2026"
    assert linhas[4] == "*" * 60 + "Versao banco :202611a"
    assert (linhas[9], linhas[11], linhas[13]) == (" NOME   : ORGAO FICTICIO", " SIGLA  : TESTE", " CGC/CPF: 00000000000000")
    assert linhas[23] == " NOME  : DESTINO FICTICIO" + " " * 12
    assert linhas[25] == " ORGAO (M)UNICIPAL OU (E)STADUAL : M"
    assert linhas[35] == "               NOME : PA999999.NOV"
    assert max(map(len, linhas)) == len(linhas[4]) == 81  # como no relatório real com a versão do banco


def test_totais_vem_do_cabecalho_do_arquivo():
    linhas = _relexp().split("\r\n")
    assert linhas[37] == " REGISTROS GRAVADOS : 000027"
    assert linhas[39] == "             BPA(s) : 000005"
    assert linhas[41] == "  CAMPO DE CONTROLE : 1171"


def test_identifica_que_nao_saiu_do_bpa_mag():
    assert _relexp().split("\r\n")[45] == IDENTIFICACAO


def test_sem_versao_do_banco_fica_em_branco():
    assert _relexp("").split("\r\n")[4].endswith("Versao banco :")


def test_bdsia_nao_publicado_so_avisa_no_bpa():
    rel = Relatorio()
    assert bdsia.informativa("auto", 202611, rel, lambda: (["202610a"], True)) == ""
    assert not rel.tem_erros and {o[3] for o in rel.avisos} == {"BDSIA_SEM_VERSAO"}
    assert bdsia.informativa("auto", 202610, Relatorio(), lambda: (["202610a", "202610b"], True)) == "202610b"
    assert bdsia.informativa(None, 202610, Relatorio()) == ""
