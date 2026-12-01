"""Somente dados fictícios."""
import pytest
import yaml

import gera_specs
from pec_bpa_raas.core.layout import PASTA_LAYOUTS, Campo, ErroLayout, carrega_layout, formata_campo, interpreta_linha, monta_linha
from pec_bpa_raas.core.relatorio import Relatorio


@pytest.fixture
def rel():
    return Relatorio()


@pytest.mark.parametrize("sistema,tipo,tamanho", [
    ("bpa", "01", 132), ("bpa", "02", 50), ("bpa", "03", 353),
    ("raas", "01", 159), ("raas", "15", 409), ("raas", "16", 112),
])
def test_tamanho_das_linhas_segue_o_pdf(sistema, tipo, tamanho):
    assert carrega_layout(sistema)[tipo].tamanho_total == tamanho


@pytest.mark.parametrize("sistema", ["bpa", "raas"])
def test_yaml_esta_em_dia_com_os_layouts(sistema):
    with open(PASTA_LAYOUTS / f"{sistema}.yml", encoding="utf-8") as f:
        assert yaml.safe_load(f) == gera_specs.gera_todos()[sistema]


@pytest.mark.parametrize("tipo,nome,fixo", [("01", "cbc_codlinha", "01"), ("01", "cbc_hdr", "#BPA#"),
                                            ("02", "prd_ident", "02"), ("03", "prd_ident", "03")])
def test_campos_fixos_do_bpa(tipo, nome, fixo):
    campos = {c.nome: c for c in carrega_layout("bpa")[tipo].campos}
    assert campos[nome].fixo == fixo


def test_cabecalho_raas_configuravel():
    cabecalho = carrega_layout("raas", {"01": {"tamanho_total": 146}})["01"]
    assert cabecalho.tamanho_total == 146
    assert carrega_layout("raas")["01"].tamanho_total == 159


def test_ajuste_de_tamanho_impossivel_e_recusado():
    with pytest.raises(ErroLayout):
        carrega_layout("raas", {"01": {"tamanho_total": 145}})


def test_ajuste_de_obrigatoriedade():
    ajustes = {"15": {"campos": {"ras_autorizacao": {"obrigatorio": False}}}}
    campos = {c.nome: c for c in carrega_layout("raas", ajustes)["15"].campos}
    assert campos["ras_autorizacao"].obrigatorio is False


def test_ajuste_em_campo_inexistente():
    with pytest.raises(ErroLayout):
        carrega_layout("raas", {"15": {"campos": {"nao_existe": {"obrigatorio": False}}}})


def valores_cabecalho_raas():
    return dict(cbc_mvm="202610", cbc_lin="3", cbc_smt_vrf="1500", cbc_rsp="CAPS FICTICIO", cbc_sgl="CAPSFI",
                cbc_cgccpf="123", cbc_dst="SECRETARIA", cbc_dst_in="M", cbc_dtger="20261109",
                cbc_versao="03.01", cbc_bdversao="202610a")


def test_monta_cabecalho_raas(rel):
    linha = carrega_layout("raas")["01"]
    texto = monta_linha(linha, valores_cabecalho_raas(), "cab", rel)
    assert not rel.ocorrencias
    assert len(texto) == 159 and texto.endswith("\r\n")
    campos = interpreta_linha(linha, texto)
    assert campos["cbc_codlinha"] == "01" and campos["cbc_hdr"] == "#RAS#"
    assert campos["cbc_lin"] == "000003"
    assert campos["cbc_cgccpf"] == "00000000000123"
    assert campos["filler"] == "0" * 10
    assert texto[144:157] == " " * 13


def test_cabecalho_raas_com_146(rel):
    linha = carrega_layout("raas", {"01": {"tamanho_total": 146}})["01"]
    texto = monta_linha(linha, valores_cabecalho_raas(), "cab", rel)
    assert len(texto) == 146 and texto[144:] == "\r\n"


def campos_de(sistema, tipo):
    return {c.nome: c for c in carrega_layout(sistema)[tipo].campos}


def test_obrigatorio_vazio_gera_erro(rel):
    campo = campos_de("raas", "15")["ras_autorizacao"]
    assert formata_campo(campo, None, "p1", rel) == " " * 13
    assert rel.erros == [("ERRO", "p1", "ras_autorizacao", "CAMPO_OBRIGATORIO")]


def test_cns_ausente_na_raas_vira_zeros(rel):
    assert formata_campo(campos_de("raas", "15")["ras_cnspct"], "", "p1", rel) == "0" * 15
    assert not rel.ocorrencias


def test_cns_ausente_no_bpa_vira_brancos(rel):
    assert formata_campo(campos_de("bpa", "03")["prd_cnspac"], "", "p1", rel) == " " * 15


def test_num_com_letra_e_erro(rel):
    formata_campo(campos_de("bpa", "03")["prd_ibge"], "22A100", "p1", rel)
    assert rel.erros[0][3] == "FORMATO_INVALIDO"


def test_num_completa_com_zeros(rel):
    assert formata_campo(campos_de("bpa", "02")["prd_qt"], 12, "p1", rel) == "000012"


def test_telefone_alinha_a_esquerda(rel):
    assert formata_campo(campos_de("bpa", "03")["prd_ddtel_pcnte"], "8632221234", "p1", rel) == "8632221234 "


def test_numero_vazio_no_bpa_usa_sn(rel):
    assert formata_campo(campos_de("bpa", "03")["prd_num_pcnte"], None, "p1", rel) == "SN   "


def test_texto_longo_trunca_com_aviso(rel):
    campo = campos_de("raas", "15")["ras_nomepcnte"]
    assert len(formata_campo(campo, "NOME FICTICIO " * 5, "p1", rel)) == 30
    assert rel.avisos and not rel.erros


def test_texto_longo_nao_truncavel_e_erro(rel):
    formata_campo(campos_de("raas", "15")["ras_numpcnte"], "1234567", "p1", rel)
    assert rel.erros[0][3] == "TAMANHO_EXCEDIDO"


def test_dominio(rel):
    formata_campo(campos_de("raas", "16")["ras_local_realizacao"], "X", "a1", rel)
    assert rel.erros[0][3] == "FORA_DO_DOMINIO"


def test_tipo_de_droga_aceita_combinacao(rel):
    campo = campos_de("raas", "15")["ras_usu_tipo_droga"]
    assert formata_campo(campo, "AC", "p1", rel) == "AC "
    assert not rel.ocorrencias
    formata_campo(campo, "Z", "p1", rel)
    assert rel.erros[0][3] == "FORA_DO_DOMINIO"


def test_email_preserva_minusculas(rel):
    campo = campos_de("raas", "15")["ras_email"]
    assert formata_campo(campo, "a@ficticio.test", "p1", rel).strip() == "a@ficticio.test"


def test_campo_desconhecido(rel):
    monta_linha(carrega_layout("bpa")["02"], {"inventado": "1"}, "x", rel)
    assert ("ERRO", "x", "inventado", "CAMPO_DESCONHECIDO") in rel.erros


def test_campo_sem_dado_pessoal_no_relatorio(rel):
    campo = Campo(nome="c", ini=1, fim=3, tipo="NUM")
    formata_campo(campo, "ABC", "p1", rel)
    assert "ABC" not in str(rel.ocorrencias)
