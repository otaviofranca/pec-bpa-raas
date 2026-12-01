"""Somente dados fictícios."""
import pytest

from pec_bpa_raas.core import validadores as v
from pec_bpa_raas.core.texto import normaliza_texto, so_digitos
from popula_banco_ficticio import cns_ficticio, cpf_ficticio, invalida_cns


def test_cns_ficticio_tem_digito_valido():
    assert v.cns_valido(cns_ficticio(1000))


def test_cns_invalido_e_tamanho_errado():
    assert not v.cns_valido(invalida_cns(cns_ficticio(1000)))
    assert not v.cns_valido("123")
    assert not v.cns_valido(None)


def test_cns_com_primeiro_digito_inexistente():
    assert not v.cns_valido("300000000000000")


def test_cpf():
    assert v.cpf_valido(cpf_ficticio(12))
    assert not v.cpf_valido("11111111111")
    assert not v.cpf_valido(cpf_ficticio(12)[:-1] + "x")


@pytest.mark.parametrize("cbo,ok", [("251510", True), ("2231F9", True), ("25151", False), ("", False)])
def test_cbo(cbo, ok):
    assert v.cbo_valido(cbo) is ok


@pytest.mark.parametrize("codigo,ok", [("0301080208", True), ("ABEX008", False), ("030108020", False)])
def test_sigtap(codigo, ok):
    assert v.sigtap_valido(codigo) is ok


def test_cnes():
    assert v.cnes_valido("9999990")
    assert not v.cnes_valido("999999")


def test_ibge_calculo_e_excecao_do_piaui():
    assert v.dv_ibge("221100") == "1"
    assert v.ibge_valido("2211001")
    assert not v.ibge_valido("2211002")
    assert v.ibge_valido("221100")
    assert v.dv_ibge("220191") == "9"
    assert v.ibge_valido("2201919")


@pytest.mark.parametrize("cid,ok", [("F20.0", True), ("f200", True), ("F20", True), ("200", False), ("", False)])
def test_cid(cid, ok):
    assert v.cid_valido(cid) is ok


def test_normaliza_cid_remove_ponto():
    assert v.normaliza_cid("f20.0") == "F200"


def test_competencia_e_data():
    assert v.competencia_valida("202610")
    assert not v.competencia_valida("202613")
    assert v.data_valida("20240229")
    assert not v.data_valida("20230229")
    assert not v.data_valida("99  9999")


def test_texto():
    assert normaliza_texto("  João  d'Ávila\tÇ ") == "JOAO D'AVILA C"
    assert normaliza_texto("Ana@Exemplo.com", maiusculas=False) == "Ana@Exemplo.com"
    assert so_digitos("064.000-00") == "06400000"
