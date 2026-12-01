"""Formato que os programas oficiais gravam (BPA-Mag 05.00, RAAS 02.35 e RAAS3 03.00), aplicado pela configuração."""
from pec_bpa_raas.bpa.__main__ import ajustes_da_unidade
from pec_bpa_raas.core.config import ajustes_layout, carrega_config
from pec_bpa_raas.core.layout import carrega_layout, formata_campo, interpreta_linha, monta_linha
from pec_bpa_raas.core.relatorio import Relatorio


def _cfg():
    return carrega_config("caps_ad")


def test_cabecalho_do_bpa_com_128_posicoes():
    cab = carrega_layout("bpa", ajustes_da_unidade(_cfg()))["01"]
    rel = Relatorio()
    linha = monta_linha(cab, {"cbc_mvm": "202611", "cbc_lin": "27", "cbc_flh": "10", "cbc_smt_vrf": "1171",
                              "cbc_rsp": "CENTRO DE ATENCAO PSICOSSOCIAL", "cbc_sgl": "CAPSAD", "cbc_cgccpf": "0" * 14,
                              "cbc_dst": "FUNDACAO MUNICIPAL DE SAUDE", "cbc_dst_in": "M", "cbc_versao": "05.00"}, "cab", rel)
    assert len(linha) == 128 and linha.endswith("05.00 \r\n") and not rel.tem_erros


def test_cabecalho_da_raas_com_146_posicoes_e_bdsia_em_maiuscula():
    cab = carrega_layout("raas", ajustes_layout(_cfg(), "raas"))["01"]
    assert cab.tamanho_total == 146
    campo = next(c for c in cab.campos if c.nome == "cbc_bdversao")
    assert formata_campo(campo, "202610a", "cab", Relatorio()) == "202610A"


def test_linhas_de_dados_continuam_no_layout_atual():
    layout = carrega_layout("raas", ajustes_layout(_cfg(), "raas"))
    assert (layout["15"].tamanho_total, layout["16"].tamanho_total) == (409, 112)
    assert carrega_layout("bpa", ajustes_da_unidade(_cfg()))["03"].tamanho_total == 353


def test_destino_e_orgao_das_remessas_reais():
    cfg = _cfg()
    assert (cfg["orgao_responsavel"], cfg["destino_nome"], cfg["destino_indicador"]) == (
        "CENTRO DE ATENCAO PSICOSSOCIAL", "FUNDACAO MUNICIPAL DE SAUDE", "M")


def test_ida_e_volta_do_cabecalho_da_raas():
    cab = carrega_layout("raas", ajustes_layout(_cfg(), "raas"))["01"]
    linha = monta_linha(cab, {"cbc_mvm": "202610", "cbc_lin": "10", "cbc_smt_vrf": "1698", "cbc_rsp": "CENTRO DE ATENCAO PSICOSSOCIAL",
                              "cbc_sgl": "CAPSAD", "cbc_cgccpf": "0" * 14, "cbc_dst": "FUNDACAO MUNICIPAL DE SAUDE",
                              "cbc_dst_in": "M", "cbc_dtger": "20261116", "cbc_versao": "03.01", "cbc_bdversao": "202610a"},
                        "cab", Relatorio())
    assert len(linha) == 146 and interpreta_linha(cab, linha)["cbc_bdversao"] == "202610A"
