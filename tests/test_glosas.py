"""Correções de glosa e aba Glosas, com dados 100% fictícios."""
import datetime as dt
import json

import pytest

import test_bpa_regras as bpa_base
import test_raas_regras as raas_base
from pec_bpa_raas.bpa import gerador as bpa_gerador
from pec_bpa_raas.core import complementos, glosas
from pec_bpa_raas.core.controle import controle_bpa
from pec_bpa_raas.core.layout import carrega_layout, interpreta_linha
from pec_bpa_raas.core.relatorio import Relatorio
from pec_bpa_raas.interface import ficha, servico
from pec_bpa_raas.interface.glosas_tela import Glosas
from pec_bpa_raas.raas import gerador as raas_gerador
from popula_banco_ficticio import cns_ficticio, cpf_ficticio

SEM_AUTORIZACAO = {"15": {"campos": {"ras_autorizacao": {"obrigatorio": False}}}}


def troca(antes, novo):
    return {"antes": antes, "novo": novo}


def raas(linhas=None, dados=None):
    correcoes, rel = glosas.Correcoes(linhas), Relatorio()
    layout = carrega_layout("raas", SEM_AUTORIZACAO)
    saida, _ = raas_gerador.monta_remessa(dados or raas_base.dados_base(), raas_base.CFG, "202610", raas_base.SIGTAP, layout, rel,
                                          dt.date(2026, 11, 9), correcoes)
    paciente = interpreta_linha(layout["15"], saida[1])
    acao = interpreta_linha(layout["16"], saida[2])
    return paciente, acao, rel, correcoes, saida


def codigos(rel):
    return {o[3] for o in rel.erros}


def test_correcao_entra_no_arquivo_e_vira_aviso():
    paciente, _, rel, _, _ = raas({"raas:1": {"ras_raca": troca("01", "03")}})
    assert paciente["ras_raca"] == "03" and not rel.tem_erros, rel.resumo()
    assert "CORRECAO_APLICADA" in {o[3] for o in rel.avisos}


def test_correcao_de_documento_vale_tambem_nas_linhas_das_acoes():
    novo = cpf_ficticio(2)
    paciente, acao, rel, _, _ = raas({"raas:1": {"ras_cpfpct": troca(cpf_ficticio(1), novo)}})
    assert paciente["ras_cpfpct"] == novo and acao["ras_cpfpct"] == novo and not rel.tem_erros


def test_pec_alterado_depois_da_correcao_bloqueia():
    _, _, rel, _, _ = raas({"raas:1": {"ras_raca": troca("02", "03")}})  # hoje o PEC diz 01
    assert "CORRECAO_DESATUALIZADA" in codigos(rel)


def test_pec_corrigido_com_o_mesmo_valor_nao_bloqueia():
    _, _, rel, _, _ = raas({"raas:1": {"ras_raca": troca("02", "01")}})
    assert not rel.tem_erros


def test_correcao_de_registro_que_sumiu_bloqueia():
    _, _, rel, _, _ = raas({"raas:999": {"ras_raca": troca("01", "03")}})
    assert "CORRECAO_NAO_APLICADA" in codigos(rel)


def test_correcao_resolve_paciente_sem_documento():
    dados = raas_base.dados_base(pacientes={11: raas_base.paciente_base(cns=None, cpf=None)})
    _, _, sem, _, _ = raas(dados=dados)
    assert "SEM_DOCUMENTO" in codigos(sem)
    paciente, _, rel, _, _ = raas({"raas:1": {"ras_cpfpct": troca("", cpf_ficticio(7))}}, dados)
    assert paciente["ras_cpfpct"] == cpf_ficticio(7) and not rel.tem_erros, rel.resumo()


@pytest.mark.parametrize("campo,valor,codigo", [
    ("ras_cpfpct", "11111111111", "CPF_INVALIDO"), ("ras_raca", "09", "FORA_DO_DOMINIO"),
    ("ras_datanascim", "20261340", "FORMATO_INVALIDO"), ("ras_raca", "05", "ETNIA_OBRIGATORIA"),
])
def test_valor_corrigido_invalido_bloqueia(campo, valor, codigo):
    antes = raas()[3].originais["raas:1"]["valores"][campo]
    _, _, rel, _, _ = raas({"raas:1": {campo: troca(glosas.texto(antes), valor)}})
    assert codigo in codigos(rel)


def test_sem_correcoes_o_arquivo_nao_muda():
    assert raas()[4] == raas({})[4]


def _bpa(consolidado, linhas=None):
    correcoes, rel = glosas.Correcoes(linhas), Relatorio()
    layout = carrega_layout("bpa")
    saida, folhas, somas = bpa_gerador.linhas_consolidado(consolidado, bpa_base.CFG, "202610", layout, rel, correcoes, bpa_base.SIGTAP)
    return [interpreta_linha(layout["02"], linha) for linha in saida], somas, rel, correcoes


def test_correcao_no_consolidado_junta_linhas_iguais_e_refaz_o_controle():
    consolidado = {("251510", "0301080259", 0): 2, ("223505", "0301080259", 0): 3}
    sigtap = {**bpa_base.SIGTAP}
    linhas, somas, rel, _ = _bpa(consolidado)
    assert [linha["prd_qt"] for linha in linhas] == ["000003", "000002"] and controle_bpa(somas)
    chave = "bpac:223505:0301080259:0"
    linhas, somas, rel, _ = _bpa(consolidado, {chave: {"prd_cbo": troca("223505", "251510")}})
    assert [(linha["prd_cbo"], linha["prd_qt"]) for linha in linhas] == [("251510", "000005")] and somas == [("0301080259", 5)]
    assert not rel.tem_erros, rel.resumo()
    assert sigtap == bpa_base.SIGTAP


def test_quantidade_corrigida_nao_apaga_producao_nova():
    chave = "bpac:251510:0301080259:0"
    _, _, rel, _ = _bpa({("251510", "0301080259", 0): 4}, {chave: {"prd_qt": troca("2", "1")}})  # eram 2, agora são 4
    assert "CORRECAO_DESATUALIZADA" in codigos(rel)


@pytest.mark.parametrize("campo,valor,tela", [
    ("ras_datanascim", "19800101", "01/01/1980"), ("ras_dtexec", "20261005", "05/10"), ("ras_cmp", "202610", "10/2026"),
    ("ras_qtd", "000001", "1"), ("ras_cpfpct", "12345678909", "••••••78909"), ("ras_cpfpct", "00000000000", ""),  # lgpd: ficticio
])
def test_valor_mostrado_na_ficha(campo, valor, tela):
    assert ficha.para_tela(campo, valor) == tela


def test_o_que_foi_digitado_volta_ao_formato_do_arquivo():
    # O CPF destes testes é o de exemplo, com os dígitos de 1 a 9 em sequência: sabidamente fictício.
    assert ficha.para_arquivo("ras_dtexec", "07/10", "20261005") == "20261007"
    assert ficha.para_arquivo("ras_datanascim", "02/03/1990", "19800101") == "19900302"
    assert ficha.para_arquivo("ras_cpfpct", "123.456.789-09", "") == "12345678909"  # lgpd: ficticio
    assert ficha.para_arquivo("ras_cpfpct", "••••••78909", "12345678909") == "12345678909"  # sem mudança; lgpd: ficticio
    with pytest.raises(ficha.ValorInvalido):
        ficha.para_arquivo("ras_cpfpct", "••••••11111", "12345678909")  # lgpd: ficticio


@pytest.fixture
def tela():
    """Aba Glosas com a produção fictícia já na memória, sem banco."""
    def processa(unidade, competencia, validar_apenas, guarda):
        correcoes = glosas.Correcoes()
        raas_gerador.monta_remessa(raas_base.dados_base(), raas_base.CFG, "202610", raas_base.SIGTAP,
                                   carrega_layout("raas", SEM_AUTORIZACAO), Relatorio(), dt.date(2026, 11, 9), correcoes)
        guarda.recebe(unidade, competencia, "raas", correcoes)
    return Glosas(processa=processa)


def test_procurar_registrar_corrigir_e_remover(tela):
    assert tela.procura("caps_ad", "202610", "pa")["achados"] == []  # menos de 3 letras
    achado = tela.procura("caps_ad", "202610", "ficticio")["achados"][0]
    assert (achado["id"], achado["tipo"], achado["detalhe"]) == ("raas:1", "RAAS", "1 ação")
    assert tela.procura("caps_ad", "202610", "0301080208")["achados"][0]["id"] == "raas:1"

    tela.salva("caps_ad", "202610", "raas:1", "", [])
    assert tela.lista("caps_ad", "202610")["glosas"][0]["feito"] is False

    tela.salva("caps_ad", "202610", "raas:1", "Raça/cor errada", [{"chave": "raas:1", "campo": "ras_raca", "valor": "03"}])
    aberta = tela.ficha("caps_ad", "202610", "raas:1")
    assert aberta["dados"]["v"]["ras_raca"] == "03" and aberta["corrigidos"] == [["raas:1", "ras_raca"]]
    assert aberta["erro"] == "Raça/cor errada" and aberta["dados"]["v"]["ras_cpfpct"].startswith("••••••")
    assert tela.lista("caps_ad", "202610")["glosas"][0]["feito"] is True

    tela.salva("caps_ad", "202610", "raas:1", "", [{"chave": "raas:1", "campo": "ras_raca", "valor": "01"}])  # voltou ao PEC
    assert tela.ficha("caps_ad", "202610", "raas:1")["corrigidos"] == []
    tela.remove("caps_ad", "202610", "raas:1")
    assert tela.lista("caps_ad", "202610")["glosas"] == []


@pytest.mark.parametrize("chave,campo,valor", [
    ("raas:1", "ras_raca", "09"),  # fora do domínio
    ("raas:1", "ras_origempcn", "02"),  # origem é sempre Demanda Espontânea
    ("raas:2", "ras_raca", "03"),  # outro registro
    ("raas:1", "ras_cpfpct", "11111111111"),
])
def test_recusa_sem_gravar(tela, chave, campo, valor):
    with pytest.raises(servico.PedidoInvalido):
        tela.salva("caps_ad", "202610", "raas:1", "", [{"chave": chave, "campo": campo, "valor": valor}])
    assert tela.lista("caps_ad", "202610")["glosas"] == []


def test_destino_alta_exige_data_e_ajusta_o_motivo(tela):
    muda = {"chave": "raas:1", "campo": "ras_dest_paciente", "valor": "03"}
    with pytest.raises(servico.PedidoInvalido, match="data de conclusão"):
        tela.salva("caps_ad", "202610", "raas:1", "", [muda])
    data = {"chave": "raas:1", "campo": "ras_dtobitoalta", "valor": "20/10/2026"}
    tela.salva("caps_ad", "202610", "raas:1", "", [muda, data])
    v = tela.ficha("caps_ad", "202610", "raas:1")["dados"]["v"]
    assert (v["ras_dest_paciente"], v["ras_motsaida"], v["ras_dtobitoalta"]) == ("03", "18", "20/10/2026")


@pytest.fixture
def tela_sem_documento():
    """Paciente sem CPF nem CNS no PEC, com os números digitados aplicados como na geração de verdade."""
    def processa(unidade, competencia, validar_apenas, guarda):
        dados = raas_base.dados_base(pacientes={11: raas_base.paciente_base(cns=None, cpf=None)})
        complementos.aplica(dados, complementos.carrega("3788032"), Relatorio())
        correcoes = glosas.Correcoes(glosas.linhas_corrigidas(glosas.carrega("3788032", competencia)))
        raas_gerador.monta_remessa(dados, raas_base.CFG, "202610", raas_base.SIGTAP, carrega_layout("raas", SEM_AUTORIZACAO),
                                   Relatorio(), dt.date(2026, 11, 9), correcoes)
        guarda.recebe(unidade, competencia, "raas", correcoes)
    return Glosas(processa=processa)


def test_documento_de_quem_nao_tem_no_pec_vale_para_todos_os_meses(tela_sem_documento):
    t, numero = tela_sem_documento, cpf_ficticio(7)
    t.salva("caps_ad", "202610", "raas:1", "", [{"chave": "raas:1", "campo": "ras_cpfpct", "valor": numero}])
    assert complementos.carrega("3788032") == {"1": {"tipo": "cpf", "numero": numero}}
    assert glosas.carrega("3788032", "202610")["raas:1"]["linhas"] == {}  # não vira correção presa ao mês
    assert t.lista("caps_ad", "202610")["glosas"][0]["feito"] is True
    aberta = t.ficha("caps_ad", "202610", "raas:1")
    assert aberta["pec_sem_documento"] and aberta["dados"]["v"]["ras_cpfpct"].endswith(numero[-5:])
    assert ["raas:1", "ras_cpfpct"] in aberta["corrigidos"]
    outro_mes = t.ficha("caps_ad", "202611", "raas:1")
    assert outro_mes["dados"]["v"]["ras_cpfpct"].endswith(numero[-5:])
    t.remove("caps_ad", "202610", "raas:1")
    assert complementos.carrega("3788032") == {}


def test_documento_digitado_errado_ou_em_dobro_e_recusado(tela_sem_documento):
    for mudancas in ([{"chave": "raas:1", "campo": "ras_cpfpct", "valor": "11111111111"}],
                     [{"chave": "raas:1", "campo": "ras_cpfpct", "valor": cpf_ficticio(7)},
                      {"chave": "raas:1", "campo": "ras_cnspct", "valor": cns_ficticio(500)}]):
        with pytest.raises(servico.PedidoInvalido):
            tela_sem_documento.salva("caps_ad", "202610", "raas:1", "", mudancas)
    assert complementos.carrega("3788032") == {}


def test_documento_que_existe_no_pec_continua_sendo_correcao_do_mes(tela):
    tela.salva("caps_ad", "202610", "raas:1", "", [{"chave": "raas:1", "campo": "ras_cpfpct", "valor": cpf_ficticio(2)}])
    assert complementos.carrega("3788032") == {}
    assert "ras_cpfpct" in glosas.carrega("3788032", "202610")["raas:1"]["linhas"]["raas:1"]


def test_arquivo_de_correcoes_nao_guarda_nome(tela):
    tela.salva("caps_ad", "202610", "raas:1", "", [{"chave": "raas:1", "campo": "ras_raca", "valor": "03"}])
    guardado = json.dumps(glosas.carrega("3788032", "202610"))
    assert "PACIENTE" not in guardado and cns_ficticio(1000) not in guardado and cpf_ficticio(1) not in guardado
