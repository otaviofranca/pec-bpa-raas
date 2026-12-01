"""Regras e montagem do BPA, sem banco. Somente dados fictícios."""
import datetime as dt

import pytest

from pec_bpa_raas.bpa import gerador, regras
from pec_bpa_raas.core.controle import controle_bpa
from pec_bpa_raas.core.layout import carrega_layout, interpreta_linha
from pec_bpa_raas.core.relatorio import Relatorio
from popula_banco_ficticio import cns_ficticio, cpf_ficticio

CBOS = ["251510"]


def info(instrumentos, atributos=(), servicos=(("115", "002"),)):
    return {"instrumentos": list(instrumentos), "atributos": list(atributos), "servicos": [list(s) for s in servicos],
            "exige_autorizacao": False, "cbos": CBOS}


SIGTAP = {
    "0301080259": info(["01"]),               # só BPA-C
    "0301080305": info(["01", "10"]),         # matriciamento
    "0301080232": info(["02"]),               # só BPA-I
    "0301080178": info(["01", "02"]),         # aceita os dois
    "0301080208": info(["09"]),               # RAAS
    "0000000012": info(["01"], ["012"]),      # exige idade no BPA-C
    "0000000020": info(["02"], ["009"]),      # exige CPF/CNS
    "0000000039": info(["02"], ["048"]),      # exige CID
    "0000000047": info(["02"], ["058"]),      # CPF obrigatório
    "0000000055": info(["01"], ["021"]),      # não exige CBO
    "0000000063": info(["02"], ["038"], servicos=(("115", "002"), ("135", "001"))),
    "0000000071": {**info(["02"]), "cids": ["F102"]},
}
CFG_BPA = dict(versao_sistema="TESTE", org="EXT", instrumento_quando_ambos="I", instrumento_por_procedimento={},
               contagem_por_usuario=["0301080305"], carater_padrao="01", servico_classificacao_preferida=[],
               nacionalidade_padrao="010", preenche_ine=True)
CFG = {"cnes": "9999990", "orgao_responsavel": "CAPS", "sigla": "CAPS", "cnpj": "0" * 14, "destino_nome": "SECRETARIA",
       "destino_indicador": "M", "bpa": CFG_BPA}


@pytest.mark.parametrize("codigo,cfg_extra,esperado", [
    ("0301080259", {}, "C"), ("0301080232", {}, "I"), ("0301080208", {}, None),
    ("0301080178", {}, "I"),
    ("0301080178", {"instrumento_quando_ambos": "C"}, "C"),
    ("0301080178", {"instrumento_por_procedimento": {"0301080178": "C"}}, "C"),
])
def test_instrumento(codigo, cfg_extra, esperado):
    assert regras.instrumento(codigo, SIGTAP[codigo], {**CFG_BPA, **cfg_extra}) == esperado


def test_conta_por_atividade():
    assert regras.conta_por_atividade("0301080259", SIGTAP["0301080259"], CFG_BPA)
    assert not regras.conta_por_atividade("0301080305", SIGTAP["0301080305"], CFG_BPA)
    assert not regras.conta_por_atividade("0301080178", SIGTAP["0301080178"], CFG_BPA)


def test_idade():
    assert regras.idade_em(dt.date(2000, 10, 15), 20261014) == 25
    assert regras.idade_em(dt.date(2000, 10, 15), 20261015) == 26


def test_situacao_rua_por_competencia():
    assert regras.situacao_rua_bpa({"st_em_situacao_rua": 1}, None, "202411") == ""
    assert regras.situacao_rua_bpa({"st_em_situacao_rua": 1}, None, "202412") == "S"
    assert regras.situacao_rua_bpa(None, {"st_morador_rua": 0}, "202610") == "N"
    assert regras.situacao_rua_bpa(None, None, "202610") == ""


def test_sem_cpf_por_competencia():
    assert regras.sem_cpf_bpa(1, "202606") == ""
    assert regras.sem_cpf_bpa(1, "202607") == "S"
    assert regras.sem_cpf_bpa(0, "202610") == "N"
    assert regras.sem_cpf_bpa(None, "202610") == ""


def paciente_base(**ajustes):
    base = dict(co_cidadao=1, id_fat_cidadao=11, nome="PACIENTE FICTICIO", nome_mae="MAE", nome_responsavel=None,
                cns=cns_ficticio(1000), cpf=cpf_ficticio(1), sem_cpf=0, data_nascimento=dt.date(1980, 1, 1), sexo="FEMININO",
                raca_ms="03", etnia_cadsus=None, nacionalidade_cadsus="1", cep="64000000", logradouro="RUA FICTICIA",
                tipo_logradouro_dne="081", numero="10", sem_numero=0, complemento=None, bairro="BAIRRO", municipio_ibge="2211001",
                telefone_contato="86999990000", telefone_residencial=None, celular=None, email=None, faleceu=0, data_obito=None)
    base.update(ajustes)
    return base


def acao_base(id_tecnico=1, procedimento="0301080232", **ajustes):
    base = dict(origem="FAI", id_tecnico=id_tecnico, id_fat_cidadao=11, id_atendimento=100 + id_tecnico, procedimento=procedimento,
                cbo="251510", cns_profissional=cns_ficticio(100), ine="9999999990", data_aaaammdd=20261010, local_atendimento="UBS")
    base.update(ajustes)
    return base


def atividade_base(id_tecnico=1, procedimento="0301080259", **ajustes):
    base = dict(origem="ATIV", id_tecnico=id_tecnico, procedimento=procedimento, cbo="251510", cns_profissional=cns_ficticio(100),
                ine=None, data_aaaammdd=20261010, nu_participantes=None, linhas_participantes=0)
    base.update(ajustes)
    return base


def dados_base(acoes=None, atividades=None, pacientes=None, cids=None):
    return dict(acoes=acoes if acoes is not None else [acao_base()], atividades=atividades or [],
                pacientes=pacientes or {11: paciente_base()},
                cids=cids if cids is not None else {11: [dict(id_tecnico=1, id_atendimento=101, cid="F20.0", data_aaaammdd=20261010)]},
                desfechos={}, primeira_acao={}, cadastros={}, situacao_rua={}, condicoes={}, vinculos={})


def monta(dados, cfg=CFG):
    rel = Relatorio()
    layout = carrega_layout("bpa")
    linhas, contagem = gerador.monta_remessa(dados, cfg, "202610", SIGTAP, layout, rel)
    return linhas, contagem, rel, layout


def codigos(rel):
    return {o[3] for o in rel.erros}


def test_remessa_individual():
    linhas, contagem, rel, layout = monta(dados_base())
    assert not rel.tem_erros, rel.ocorrencias
    assert [len(linha) for linha in linhas] == [132, 353]
    cab = interpreta_linha(layout["01"], linhas[0])
    i = interpreta_linha(layout["03"], linhas[1])
    assert cab["cbc_lin"] == "000002" and cab["cbc_flh"] == "000001"
    assert int(cab["cbc_smt_vrf"]) == controle_bpa([("0301080232", 1)])
    assert i["prd_flh"] == "001" and i["prd_seq"] == "01" and i["prd_idade"] == "046"
    assert i["prd_ibge"] == "221100" and i["prd_cid"] == "F200" and i["prd_cpf_pcnte"] == cpf_ficticio(1)
    assert i["prd_cnspac"].strip() == "" and i["prd_srv"] == "115" and i["prd_clf"] == "002"
    assert contagem["linhas_i"] == 1 and contagem["linhas_c"] == 0


def test_consolida_por_cbo_procedimento_e_idade():
    acoes = [acao_base(n, "0301080178") for n in (1, 2)] + [acao_base(3, "0000000055", cbo=None)]
    cfg = {**CFG, "bpa": {**CFG_BPA, "instrumento_quando_ambos": "C"}}
    linhas, contagem, rel, layout = monta(dados_base(acoes=acoes), cfg)
    assert not rel.tem_erros
    c = [interpreta_linha(layout["02"], linha) for linha in linhas[1:]]
    assert len(linhas) == 3 and {(x["prd_pa"], x["prd_qt"]) for x in c} == {("0000000055", "000001"), ("0301080178", "000002")}
    assert contagem["quantidade_c"] == 3
    assert all(x["prd_idade"] == "000" for x in c)


def test_idade_so_quando_sigtap_exige():
    linhas, _, rel, layout = monta(dados_base(acoes=[acao_base(1, "0000000012")]))
    assert not rel.tem_erros
    assert interpreta_linha(layout["02"], linhas[1])["prd_idade"] == "046"


def _cid(n, id_atendimento, cid):
    return dict(id_tecnico=n, id_atendimento=id_atendimento, cid=cid, data_aaaammdd=20261001 + n)


def test_bpa_i_prefere_o_cid_aceito_pelo_sigtap():
    d = dados_base(acoes=[acao_base(1, procedimento="0000000071")], cids={11: [_cid(1, 900, "F10.2"), _cid(2, 101, "I10")]})
    linhas, _, rel, layout = monta(d)
    assert not rel.tem_erros and interpreta_linha(layout["03"], linhas[1])["prd_cid"].strip() == "F102"


def test_bpa_i_com_cid_nao_aceito_bloqueia():
    d = dados_base(acoes=[acao_base(1, procedimento="0000000071")], cids={11: [_cid(1, 101, "I10")]})
    assert "CID_INCOMPATIVEL" in codigos(monta(d)[2])


def test_atividade_em_bpa_i_sem_participantes_gera_aviso():
    d = dados_base(acoes=[], atividades=[atividade_base(procedimento="0301080178")])
    _, contagem, rel, _ = monta(d)
    assert not rel.tem_erros and contagem["sem_participante"] == 1
    assert "ATIVIDADE_SEM_PARTICIPANTE" in {o[3] for o in rel.ocorrencias}


def test_atividade_em_bpa_i_com_participantes_nao_gera_aviso():
    d = dados_base(acoes=[], atividades=[atividade_base(procedimento="0301080178", linhas_participantes=2)])
    _, contagem, rel, _ = monta(d)
    assert contagem["sem_participante"] == 0
    assert "ATIVIDADE_SEM_PARTICIPANTE" not in {o[3] for o in rel.ocorrencias}


def test_atividade_so_c_conta_uma_vez_e_ignora_participantes():
    acoes = [acao_base(n, "0301080259", origem="COL") for n in (1, 2, 3)]
    d = dados_base(acoes=acoes, atividades=[atividade_base(linhas_participantes=3)])
    linhas, contagem, rel, layout = monta(d)
    assert not rel.tem_erros and contagem["quantidade_c"] == 1
    assert interpreta_linha(layout["02"], linhas[1])["prd_qt"] == "000001"


def test_matriciamento_conta_por_usuario():
    acoes = [acao_base(n, "0301080305", origem="COL") for n in (1, 2, 3)]
    d = dados_base(acoes=acoes, atividades=[atividade_base(procedimento="0301080305", linhas_participantes=3)])
    _, contagem, rel, _ = monta(d)
    assert not rel.tem_erros and contagem["quantidade_c"] == 3


def test_matriciamento_sem_participante_registrado_usa_numero_informado():
    d = dados_base(acoes=[], atividades=[atividade_base(procedimento="0301080305", nu_participantes=4)])
    _, contagem, _, _ = monta(d)
    assert contagem["quantidade_c"] == 4


def test_procedimento_com_c_e_i_em_grupo_vira_linha_por_participante():
    d = dados_base(acoes=[acao_base(n, "0301080178", origem="COL", id_atendimento=None) for n in (1, 2)])
    linhas, contagem, _, _ = monta(d)
    assert contagem["linhas_i"] == 2 and len(linhas) == 3


def test_raas_e_codigo_cds_nao_entram():
    d = dados_base(acoes=[acao_base(1), acao_base(2, "0301080208"), acao_base(3, "ABEX008")])
    linhas, contagem, rel, _ = monta(d)
    assert len(linhas) == 2 and contagem["outro_instrumento"] == 1 and contagem["nao_sigtap"] == 1 and not rel.tem_erros


def test_folhas_consolidado_vinte_linhas():
    consolidado = {("251510", f"{n:010d}", 0): 1 for n in range(21)}
    rel = Relatorio()
    linhas, folhas, _ = gerador.linhas_consolidado(consolidado, CFG, "202610", carrega_layout("bpa"), rel)
    layout = carrega_layout("bpa")
    assert interpreta_linha(layout["02"], linhas[19])["prd_seq"] == "20"
    ultimo = interpreta_linha(layout["02"], linhas[20])
    assert (ultimo["prd_flh"], ultimo["prd_seq"]) == ("002", "01") and folhas == {1, 2}


def test_folha_individual_por_profissional_e_limite():
    outro = cns_ficticio(200)
    acoes = [acao_base(n) for n in range(100)] + [acao_base(200, cns_profissional=outro)]
    linhas, _, _, layout = monta(dados_base(acoes=acoes))
    registros = [interpreta_linha(layout["03"], linha) for linha in linhas[1:]]
    pares = {(r["prd_cnsmed"], r["prd_flh"], r["prd_seq"]) for r in registros}
    assert len(pares) == 101
    assert (cns_ficticio(100), "002", "01") in pares and (outro, "001", "01") in pares
    # Duas folhas do primeiro profissional e uma do segundo, como conta o BPA-Mag 05.00.
    assert interpreta_linha(layout["01"], linhas[0])["cbc_flh"] == "000003"


def test_c_e_i_no_mesmo_arquivo_com_02_antes():
    d = dados_base(acoes=[acao_base(1)], atividades=[atividade_base()])
    linhas, _, rel, layout = monta(d)
    assert not rel.tem_erros
    assert [linha[:2] for linha in linhas] == ["01", "02", "03"]
    cab = interpreta_linha(layout["01"], linhas[0])
    assert cab["cbc_lin"] == "000003" and cab["cbc_flh"] == "000002"
    assert int(cab["cbc_smt_vrf"]) == controle_bpa([("0301080259", 1), ("0301080232", 1)])


def test_folhas_do_bpa_i_contam_por_profissional():
    d = dados_base(acoes=[acao_base(1), acao_base(2, cns_profissional=cns_ficticio(200))])
    linhas, _, rel, layout = monta(d)
    assert interpreta_linha(layout["01"], linhas[0])["cbc_flh"] == "000002" and not rel.tem_erros


def test_cpf_quando_nao_ha_cns():
    d = dados_base(pacientes={11: paciente_base(cns=None)})
    linhas, _, rel, layout = monta(d)
    i = interpreta_linha(layout["03"], linhas[1])
    assert i["prd_cnspac"].strip() == "" and i["prd_cpf_pcnte"] == cpf_ficticio(1) and not rel.tem_erros


def test_sem_documento_bloqueia_bpa_i_mesmo_sem_exigencia_do_sigtap():
    rel = monta(dados_base(pacientes={11: paciente_base(cns=None, cpf=None)}))[2]
    assert [(o[1], o[3]) for o in rel.erros] == [("paciente:1", "SEM_DOCUMENTO")]


def test_cns_quando_cpf_invalido():
    linhas, _, rel, layout = monta(dados_base(pacientes={11: paciente_base(cpf="12345678900")}))
    i = interpreta_linha(layout["03"], linhas[1])
    assert i["prd_cnspac"] == cns_ficticio(1000) and i["prd_cpf_pcnte"].strip() == "" and not rel.tem_erros
    assert "CPF_INVALIDO" in {o[3] for o in rel.avisos}


def test_atributo_058_com_cpf_invalido_bloqueia():
    d = dados_base(acoes=[acao_base(1, "0000000047")], pacientes={11: paciente_base(cpf="12345678900")})
    assert "CAMPO_OBRIGATORIO" in codigos(monta(d)[2])


def test_sem_documento_nao_afeta_bpa_c():
    d = dados_base(acoes=[acao_base(1, "0301080259")], pacientes={11: paciente_base(cns=None, cpf=None)})
    assert not monta(d)[2].tem_erros


def test_atributo_058_prioriza_cpf():
    linhas, _, rel, layout = monta(dados_base(acoes=[acao_base(1, "0000000047")]))
    i = interpreta_linha(layout["03"], linhas[1])
    assert i["prd_cpf_pcnte"] == cpf_ficticio(1) and i["prd_cnspac"].strip() == "" and not rel.tem_erros


def test_raca_ausente_vira_sem_informacao():
    linhas, _, rel, layout = monta(dados_base(pacientes={11: paciente_base(raca_ms=None)}))
    assert interpreta_linha(layout["03"], linhas[1])["prd_raca"] == "99" and not rel.tem_erros


def test_cid_ausente_avisa_ou_bloqueia():
    _, _, rel, _ = monta(dados_base(cids={}))
    assert rel.avisos[0][3] == "CID_AUSENTE" and not rel.tem_erros
    _, _, rel, _ = monta(dados_base(acoes=[acao_base(1, "0000000039")], cids={}))
    assert "CID_OBRIGATORIO" in codigos(rel)


def test_servico_indefinido_so_bloqueia_com_038():
    _, _, rel, _ = monta(dados_base(acoes=[acao_base(1, "0000000063")]))
    assert "SERVICO_INDEFINIDO" in codigos(rel)


@pytest.mark.parametrize("ajuste,codigo", [
    (dict(data_nascimento=None), "CAMPO_OBRIGATORIO"),
    (dict(cns="700000000000000", cpf=None), "CNS_INVALIDO"),
    (dict(sexo=None), "CAMPO_OBRIGATORIO"),
    (dict(municipio_ibge=None), "CAMPO_OBRIGATORIO"),
    (dict(raca_ms="05"), "ETNIA_OBRIGATORIA"),
])
def test_erros_de_paciente(ajuste, codigo):
    assert codigo in codigos(monta(dados_base(pacientes={11: paciente_base(**ajuste)}))[2])


@pytest.mark.parametrize("ajuste,codigo", [
    (dict(cbo="223505"), "CBO_INCOMPATIVEL"),
    (dict(cbo=None), "CBO_INVALIDO"),
    (dict(cns_profissional=None), "CNS_PROFISSIONAL_INVALIDO"),
    (dict(ine=None), "CAMPO_OBRIGATORIO"),
    (dict(id_fat_cidadao=None), "PACIENTE_NAO_LOCALIZADO"),
])
def test_erros_de_acao(ajuste, codigo):
    assert codigo in codigos(monta(dados_base(acoes=[acao_base(**ajuste)]))[2])
