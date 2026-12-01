"""Regras e montagem da RAAS, sem banco. Somente dados fictícios."""
import datetime as dt

import pytest

from pec_bpa_raas.core.config import ErroConfig
from pec_bpa_raas.core.controle import controle_raas
from pec_bpa_raas.core.layout import carrega_layout, interpreta_linha
from pec_bpa_raas.core.relatorio import Relatorio
from pec_bpa_raas.raas import gerador, regras
from pec_bpa_raas.raas.__main__ import valida_config_raas
from popula_banco_ficticio import cns_ficticio, cpf_ficticio


@pytest.mark.parametrize("cids,cad,cond,esperado", [
    (["F100"], None, None, "A"),
    (["F140"], None, None, "C"),
    (["F190"], None, None, "O"),
    (["F100", "F140", "F190"], None, None, "ACO"),
    (["F171"], None, None, ""),
    (["F200"], {"st_alcool": 1}, None, "A"),
    (["F200"], None, {"st_uso_outras_drogas": 1}, "O"),
    (["F140"], {"st_outra_droga": 1}, None, "C"),
    ([], None, None, ""),
])
def test_tipos_de_droga(cids, cad, cond, esperado):
    assert regras.tipos_de_droga(cids, cad, cond) == esperado


def test_situacao_de_rua():
    assert regras.em_situacao_rua({"st_em_situacao_rua": 1}, None) == "S"
    assert regras.em_situacao_rua(None, {"st_morador_rua": 1}) == "S"
    assert regras.em_situacao_rua(None, None) == "N"


def paciente_base(**ajustes):
    base = dict(co_cidadao=1, id_fat_cidadao=11, nome="PACIENTE FICTICIO", nome_mae="MAE FICTICIA", nome_responsavel=None,
                cns=cns_ficticio(1000), cpf=cpf_ficticio(1), sem_cpf=0, data_nascimento=dt.date(1980, 1, 1),
                sexo="MASCULINO", raca_ms="01", etnia_cadsus=None, nacionalidade_cadsus="1", cep="64000000",
                logradouro="RUA FICTICIA", tipo_logradouro_dne="081", numero="10", sem_numero=0, complemento=None,
                bairro="BAIRRO", municipio_ibge="2211001", telefone_contato="86999990000", telefone_residencial=None,
                celular=None, email=None, faleceu=0, data_obito=None)
    base.update(ajustes)
    return base


def test_destino_prioriza_obito():
    p = paciente_base(faleceu=1, data_obito=dt.date(2026, 10, 30))
    desf = [{"alta": 1, "encaminhado_caps": 0, "data_aaaammdd": 20261010}]
    assert regras.destino(p, desf, 20261001, 20261031) == ("04", "20261030")


def test_obito_fora_da_competencia_nao_encerra():
    p = paciente_base(faleceu=1, data_obito=dt.date(2026, 9, 30))
    assert regras.destino(p, [], 20261001, 20261031) == ("00", None)


def test_destino_alta_caps_e_permanencia():
    p = paciente_base()
    alta = [{"alta": 1, "encaminhado_caps": 1, "data_aaaammdd": 20261010}]
    caps = [{"alta": 0, "encaminhado_caps": 1, "data_aaaammdd": 20261011}]
    assert regras.destino(p, alta, 20261001, 20261031) == ("03", "20261010")
    assert regras.destino(p, caps, 20261001, 20261031) == ("01", "20261011")
    assert regras.destino(p, [], 20261001, 20261031) == ("00", None)


def test_cobertura_esf():
    assert regras.cobertura_esf({"sigla_tipo_equipe": "esf", "nu_cnes": "9999974"}, ["ESF"]) == ("S", "9999974")
    assert regras.cobertura_esf({"sigla_tipo_equipe": "OUTRA", "nu_cnes": "1"}, ["ESF"]) == ("N", None)
    assert regras.cobertura_esf(None, ["ESF"]) == ("N", None)


def test_classificacao():
    assert regras.classificacao({"servicos": [["115", "002"], ["115", "011"]]}, "002") == "002"
    assert regras.classificacao({"servicos": [["115", "006"]]}, "002") == "006"
    assert regras.classificacao({"servicos": [["115", "006"], ["115", "007"]]}, "002") is None


def test_maior_de_idade():
    fim = dt.date(2026, 10, 31)
    assert regras.maior_de_idade(dt.date(2008, 10, 31), fim)
    assert not regras.maior_de_idade(dt.date(2008, 11, 1), fim)
    assert not regras.maior_de_idade(None, fim)


SIGTAP = {
    "0301080208": {"instrumentos": ["09"], "servicos": [["115", "002"]], "exige_autorizacao": False, "cbos": ["251510"]},
    "0301080232": {"instrumentos": ["02"], "servicos": [["115", "002"]], "exige_autorizacao": False},
    "0301080364": {"instrumentos": ["09"], "servicos": [["115", "008"]], "exige_autorizacao": True},
    "0301080194": {"instrumentos": ["09"], "servicos": [["115", "002"]], "exige_autorizacao": False,
                   "cids": ["F102", "F200"], "qt_maxima": 1},
    "0000000012": {"instrumentos": ["09"], "servicos": [["115", "002"]], "exige_autorizacao": False, "sexo": "F"},
    "0000000020": {"instrumentos": ["09"], "servicos": [["115", "002"]], "exige_autorizacao": False, "idade_min": 0, "idade_max": 12},
}
CFG = {
    "cnes": "9999990", "uf_ibge": "22", "orgao_responsavel": "CAPS", "sigla": "CAPS", "cnpj": "0" * 14,
    "destino_nome": "SECRETARIA", "destino_indicador": "M",
    "raas": dict(versao_sistema="03.01", versao_bdsia="202610a", org_linha_15="EXT", org_linha_16="EXT", origem_padrao="01",
                 motivo_saida_por_destino={"00": "21", "01": "31", "03": "18", "04": "41"}, classificacao_preferida="002",
                 local_por_descricao={"UBS": "C"}, local_atividade_coletiva="C", siglas_equipe_esf=["ESF"],
                 nacionalidade_padrao="010"),
}


def acao_base(id_tecnico=1, **ajustes):
    base = dict(origem="FAI", id_tecnico=id_tecnico, id_fat_cidadao=11, procedimento="0301080208", cbo="251510",
                cns_profissional=cns_ficticio(100), ine=None, data_aaaammdd=20261010, local_atendimento="UBS")
    base.update(ajustes)
    return base


def dados_base(pacientes=None, acoes=None):
    pacientes = pacientes or {11: paciente_base()}
    return dict(acoes=acoes or [acao_base()], pacientes=pacientes,
                cids={11: [dict(id_tecnico=1, cid="F200", data_aaaammdd=20261010)]}, cids_historico={}, desfechos={},
                primeira_acao={11: 20250301}, primeira_consulta={11: 20250301}, cadastros={}, situacao_rua={}, condicoes={},
                vinculos={})


def _monta_com(cfg_raas_extra, dados):
    cfg = {**CFG, "raas": {**CFG["raas"], **cfg_raas_extra}}
    rel = Relatorio()
    layout = carrega_layout("raas", {"15": {"campos": {"ras_autorizacao": {"obrigatorio": False}}}})
    linhas, _ = gerador.monta_remessa(dados, cfg, "202610", SIGTAP, layout, rel, dt.date(2026, 11, 9))
    return interpreta_linha(layout["15"], linhas[1]), rel


AVISOS_ADMISSAO = {"ADMISSAO_SEM_CONSULTA", "ADMISSAO_ANTES_DA_CONSULTA"}


def _admissao_com(primeira_acao, primeira_consulta, acoes=None):
    d = dados_base(acoes=acoes)
    d["primeira_acao"], d["primeira_consulta"] = {11: primeira_acao}, {11: primeira_consulta} if primeira_consulta else {}
    pac, rel = _monta_com({}, d)
    return pac["ras_dtiinval"], {o[3] for o in rel.avisos} & AVISOS_ADMISSAO


def test_admissao_e_a_primeira_consulta_quando_ela_e_o_primeiro_atendimento():
    assert _admissao_com(20250301, 20250301) == ("20250301", set())


def test_admissao_nunca_fica_depois_de_um_atendimento_anterior_a_consulta():
    assert _admissao_com(20240101, 20250301) == ("20240101", {"ADMISSAO_ANTES_DA_CONSULTA"})


def test_admissao_com_consulta_so_depois_da_competencia():
    grupo = [acao_base(1, origem="COL", data_aaaammdd=20261008)]
    assert _admissao_com(20261008, 20261105, grupo) == ("20261008", {"ADMISSAO_ANTES_DA_CONSULTA"})


def test_sem_consulta_admissao_pela_primeira_acao_com_aviso():
    d = dados_base(acoes=[acao_base(1, origem="COL", data_aaaammdd=20261008)])
    d["primeira_acao"], d["primeira_consulta"] = {11: 20260902}, {}
    pac, rel = _monta_com({}, d)
    assert pac["ras_dtiinval"] == "20260902" and "ADMISSAO_SEM_CONSULTA" in {o[3] for o in rel.avisos}


def test_sem_registro_de_droga_sai_nao():
    pac, rel = _monta_com({}, dados_base())  # CID F200, sem marca no cadastro
    assert pac["ras_usu_droga"] == "N" and pac["ras_usu_tipo_droga"].strip() == "" and not rel.tem_erros


def _com_alta():
    d = dados_base()
    d["desfechos"] = {11: [dict(id_tecnico=5, alta=1, encaminhado_caps=0, data_aaaammdd=20261020)]}
    return d


def test_destino_pelas_condutas_quando_configurado():
    pac, _ = _monta_com({}, _com_alta())
    assert (pac["ras_dest_paciente"], pac["ras_motsaida"], pac["ras_dtobitoalta"]) == ("03", "18", "20261020")


def test_destino_padrao_permanencia_ignora_condutas():
    pac, rel = _monta_com({"destino_pelas_condutas": False}, _com_alta())
    assert (pac["ras_dest_paciente"], pac["ras_motsaida"], pac["ras_dtobitoalta"].strip()) == ("00", "21", "")
    assert not rel.tem_erros


def test_obito_do_cadastro_continua_automatico():
    d = dados_base(pacientes={11: paciente_base(faleceu=1, data_obito=dt.date(2026, 10, 30))})
    pac, _ = _monta_com({"destino_pelas_condutas": False}, d)
    assert (pac["ras_dest_paciente"], pac["ras_motsaida"], pac["ras_dtobitoalta"]) == ("04", "41", "20261030")


def historico(*cids):
    return [dict(id_tecnico=i, cid=cid, data_aaaammdd=data) for i, (cid, data) in enumerate(cids, start=1)]


def test_sem_cid_no_mes_usa_o_mais_recente_do_historico():
    d = dados_base()
    d["cids"], d["cids_historico"] = {}, {1: historico(("F200", 20260101), ("F102", 20260901))}
    linhas, _, rel, layout = monta(d)
    pac = interpreta_linha(layout["15"], linhas[1])
    assert not rel.tem_erros and "CID_DO_HISTORICO" in {o[3] for o in rel.avisos}
    assert pac["pap_cidp"].strip() == "F102" and pac["pap_cids1"].strip() == ""
    assert pac["ras_usu_droga"] == "S" and pac["ras_usu_tipo_droga"].strip() == "A"


def test_cid_do_mes_tem_prioridade_sobre_o_historico():
    d = dados_base()
    d["cids_historico"] = {1: historico(("F102", 20260901))}
    linhas, _, rel, layout = monta(d)
    assert interpreta_linha(layout["15"], linhas[1])["pap_cidp"].strip() == "F200"
    assert "CID_DO_HISTORICO" not in {o[3] for o in rel.avisos}


def test_historico_prefere_cid_aceito_pelo_sigtap():
    d = dados_base(acoes=[acao_base(1, procedimento="0301080194")])
    d["cids"], d["cids_historico"] = {}, {1: historico(("F102", 20260101), ("F999", 20260901))}
    linhas, _, rel, layout = monta(d)
    assert interpreta_linha(layout["15"], linhas[1])["pap_cidp"].strip() == "F102"


def test_sem_cid_no_mes_e_no_historico_bloqueia():
    d = dados_base()
    d["cids"] = {}
    assert ("paciente:1", "pap_cidp", "CAMPO_OBRIGATORIO") in {(o[1], o[2], o[3]) for o in monta(d)[2].erros}


def monta(dados, layout=None):
    rel = Relatorio()
    layout = layout or carrega_layout("raas", {"15": {"campos": {"ras_autorizacao": {"obrigatorio": False}}}})
    linhas, contagem = gerador.monta_remessa(dados, CFG, "202610", SIGTAP, layout, rel, dt.date(2026, 11, 9))
    return linhas, contagem, rel, layout


def test_remessa_valida_tem_tamanhos_e_controle_corretos():
    linhas, contagem, rel, layout = monta(dados_base())
    assert not rel.tem_erros
    assert [len(linha) for linha in linhas] == [159, 409, 112]
    cab = interpreta_linha(layout["01"], linhas[0])
    pac = interpreta_linha(layout["15"], linhas[1])
    acao = interpreta_linha(layout["16"], linhas[2])
    assert cab["cbc_lin"] == "000001" and cab["cbc_bdversao"] == "202610a"
    assert int(cab["cbc_smt_vrf"]) == controle_raas([("0301080208", "1")], [("9999990", pac["ras_cnspct"])])
    assert pac["ras_dtiinval"] == "20250301" and acao["ras_dtiinval"] == "20250301"
    assert pac["ras_cnspct"] == "0" * 15 and pac["ras_cpfpct"] == cpf_ficticio(1) and acao["ras_cpfpct"] == cpf_ficticio(1)
    assert pac["ras_origempcn"] == "01"
    assert pac["ras_motsaida"] == "21" and pac["ras_dest_paciente"] == "00"
    assert pac["ras_total_acoes"] == "00001" and pac["ras_munpcnte"] == "2211001"
    assert acao["ras_srv"] == "115" and acao["ras_class"] == "002" and acao["ras_org"] == "EXT"
    assert acao["ras_local_realizacao"] == "C" and acao["ras_qtd"] == "000001"
    assert contagem["folhas"] == 1 and contagem["acoes"] == 1


def test_autorizacao_ausente_bloqueia_sem_o_ajuste():
    _, _, rel, _ = monta(dados_base(), layout=carrega_layout("raas"))
    assert ("ERRO", "paciente:1", "ras_autorizacao", "CAMPO_OBRIGATORIO") in rel.erros


def test_procedimento_com_atributo_036_bloqueia_mesmo_com_o_ajuste():
    _, _, rel, _ = monta(dados_base(acoes=[acao_base(procedimento="0301080364")]))
    assert "AUTORIZACAO_OBRIGATORIA" in {o[3] for o in rel.erros}


def _so_erros(procedimento, **ajustes):
    return {o[3] for o in monta(dados_base(acoes=[acao_base(procedimento=procedimento)], **ajustes))[2].erros}


def _com_cids(*cids):
    d = dados_base(acoes=[acao_base(procedimento="0301080194")])
    d["cids"] = {11: [dict(id_tecnico=n, cid=c, data_aaaammdd=20261001 + n) for n, c in enumerate(cids)]}
    return d


def test_principal_e_o_mais_recente_aceito_pelo_sigtap():
    linhas, _, rel, layout = monta(_com_cids("F102", "I10"))
    assert "CID_INCOMPATIVEL" not in {o[3] for o in rel.erros}
    pac = interpreta_linha(layout["15"], linhas[1])
    assert pac["pap_cidp"].strip() == "F102" and pac["pap_cids1"].strip() == "I10"


def test_cid_nao_aceito_bloqueia():
    assert "CID_INCOMPATIVEL" in {o[3] for o in monta(_com_cids("I10"))[2].erros}


def test_sexo_incompativel_bloqueia():
    assert "SEXO_INCOMPATIVEL" in _so_erros("0000000012")


def test_idade_fora_da_faixa_bloqueia():
    assert "IDADE_INCOMPATIVEL" in _so_erros("0000000020")


def test_quantidade_acima_do_maximo_avisa_sem_bloquear():
    d = dados_base(acoes=[acao_base(n, procedimento="0301080194") for n in (1, 2)])
    d["cids"] = {11: [dict(id_tecnico=1, cid="F200", data_aaaammdd=20261010)]}
    _, _, rel, _ = monta(d)
    assert "QUANTIDADE_ACIMA_DO_MAXIMO" in {o[3] for o in rel.avisos} and not rel.tem_erros


def test_local_padrao_vale_para_qualquer_local():
    assert gerador._local(acao_base(local_atendimento="RUA"), {"local_padrao": "C"}) == "C"
    assert gerador._local(acao_base(origem="COL"), {"local_padrao": "C"}) == "C"


def test_configuracao_sem_regra_de_local_e_recusada():
    raas = {k: v for k, v in CFG["raas"].items() if k != "local_por_descricao"}
    with pytest.raises(ErroConfig):
        valida_config_raas({"raas": raas})
    valida_config_raas({"raas": {**raas, "local_padrao": "C"}})


def test_acao_de_outro_instrumento_nao_entra():
    d = dados_base(acoes=[acao_base(), acao_base(2, procedimento="0301080232")])
    linhas, contagem, rel, _ = monta(d)
    assert len(linhas) == 3 and contagem["outro_instrumento"] == 1 and not rel.tem_erros


def test_codigo_cds_vira_aviso():
    d = dados_base(acoes=[acao_base(), acao_base(2, procedimento="ABEX008")])
    _, _, rel, _ = monta(d)
    assert rel.avisos[0][3] == "PROCEDIMENTO_NAO_SIGTAP" and not rel.tem_erros


def test_somente_cpf_zera_cns():
    d = dados_base(pacientes={11: paciente_base(cns=None)})
    linhas, _, rel, layout = monta(d)
    pac = interpreta_linha(layout["15"], linhas[1])
    assert pac["ras_cnspct"] == "0" * 15 and pac["ras_cpfpct"] == cpf_ficticio(1) and not rel.tem_erros


def codigos_erro(rel):
    return {o[3] for o in rel.erros}


@pytest.mark.parametrize("ajuste,codigo", [
    (dict(cns="700000000000000", cpf=None), "CNS_INVALIDO"),
    (dict(cns=None, cpf=None), "SEM_DOCUMENTO"),
    (dict(cns=None, cpf="12345678900"), "CPF_INVALIDO"),
    (dict(data_nascimento=None), "CAMPO_OBRIGATORIO"),
    (dict(raca_ms="05"), "ETNIA_OBRIGATORIA"),
    (dict(raca_ms="99"), "FORA_DO_DOMINIO"),
    (dict(cep="123"), "CEP_INVALIDO"),
    (dict(municipio_ibge="2211002"), "IBGE_INVALIDO"),
])
def test_erros_de_paciente(ajuste, codigo):
    _, _, rel, _ = monta(dados_base(pacientes={11: paciente_base(**ajuste)}))
    assert codigo in codigos_erro(rel)


def test_municipio_sem_dv_e_carater_pela_configuracao():
    cfg = {**CFG, "raas": {**CFG["raas"], "municipio_sem_dv": True, "carater_padrao": "01"}}
    rel = Relatorio()
    layout = carrega_layout("raas", {"15": {"campos": {"ras_autorizacao": {"obrigatorio": False}}}})
    linhas, _ = gerador.monta_remessa(dados_base(), cfg, "202610", SIGTAP, layout, rel, dt.date(2026, 11, 9))
    pac = interpreta_linha(layout["15"], linhas[1])
    assert pac["ras_munpcnte"] == "221100 " and pac["ras_carate"] == "01" and not rel.tem_erros


def test_cpf_valido_dispensa_cns_invalido():
    linhas, _, rel, layout = monta(dados_base(pacientes={11: paciente_base(cns="700000000000000")}))
    pac = interpreta_linha(layout["15"], linhas[1])
    assert not rel.tem_erros and pac["ras_cpfpct"] == cpf_ficticio(1) and pac["ras_cnspct"] == "0" * 15


def test_cpf_invalido_com_cns_valido_usa_o_cns_e_avisa():
    linhas, _, rel, layout = monta(dados_base(pacientes={11: paciente_base(cpf="12345678900")}))
    pac = interpreta_linha(layout["15"], linhas[1])
    assert not rel.tem_erros and "CPF_INVALIDO" in {o[3] for o in rel.avisos}
    assert pac["ras_cnspct"] == cns_ficticio(1000) and pac["ras_cpfpct"] == "0" * 11


@pytest.mark.parametrize("ajuste,codigo", [
    (dict(cbo="223505"), "CBO_INCOMPATIVEL"),
    (dict(cbo=None), "CBO_INVALIDO"),
    (dict(cns_profissional=None), "CNS_PROFISSIONAL_INVALIDO"),
    (dict(local_atendimento="OUTRO"), "LOCAL_SEM_REGRA"),
    (dict(id_fat_cidadao=None), "PACIENTE_NAO_LOCALIZADO"),
])
def test_erros_de_acao(ajuste, codigo):
    _, _, rel, _ = monta(dados_base(acoes=[acao_base(**ajuste)]))
    assert codigo in codigos_erro(rel)


def test_duplicado_bloqueia_os_dois():
    a, b = paciente_base(), paciente_base(co_cidadao=2, id_fat_cidadao=12)
    d = dados_base(pacientes={11: a, 12: b}, acoes=[acao_base(1), acao_base(2, id_fat_cidadao=12)])
    _, _, rel, _ = monta(d)
    registros = {o[1] for o in rel.erros if o[3] == "PACIENTE_DUPLICADO"}
    assert registros == {"paciente:1", "paciente:2"}


def test_mesma_pessoa_em_dois_registros_vira_uma_folha():
    a, b = paciente_base(), paciente_base(id_fat_cidadao=12)
    d = dados_base(pacientes={11: a, 12: b}, acoes=[acao_base(1), acao_base(2, id_fat_cidadao=12)])
    linhas, contagem, rel, layout = monta(d)
    assert contagem["folhas"] == 1 and len(linhas) == 4 and not rel.tem_erros
    assert interpreta_linha(layout["15"], linhas[1])["ras_total_acoes"] == "00002"


def test_menor_usa_responsavel_ou_mae():
    d = dados_base(pacientes={11: paciente_base(data_nascimento=dt.date(2015, 1, 1), nome_responsavel=None)})
    linhas, _, _, layout = monta(d)
    assert interpreta_linha(layout["15"], linhas[1])["ras_nomeresp"].strip() == "MAE FICTICIA"
