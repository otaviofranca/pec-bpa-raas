"""Roda as consultas de sql/ no banco SIMULADO, com dados 100% fictícios.

Pulado se o banco não estiver no ar. Prova que as consultas funcionam com o
esquema simulado, não que as colunas existam no PEC real.
"""
import collections

import pytest

import popula_banco_ficticio as pop
from pec_bpa_raas.core.banco import ErroBanco, conecta_somente_leitura, consulta, limites_competencia
from pec_bpa_raas.core.validadores import cns_valido, sigtap_valido

pytestmark = pytest.mark.banco


@pytest.fixture(scope="module")
def conn():
    try:
        c = conecta_somente_leitura()
    except (ErroBanco, ImportError):
        pytest.skip("banco simulado indisponível")
    yield c
    c.close()


@pytest.fixture(scope="module")
def massa():
    return pop.monta_massa()


@pytest.fixture(scope="module")
def parametros():
    inicio, fim = limites_competencia(pop.COMPETENCIA)
    return {"cnes": pop.CNES_TESTE, "inicio": inicio, "fim": fim}


@pytest.fixture(scope="module")
def acoes(conn, parametros):
    return {n: consulta(conn, n, parametros) for n in ("acoes_fai", "acoes_ficha_procedimentos", "acoes_coletivas")}


@pytest.fixture(scope="module")
def pacientes(conn, acoes):
    ids = sorted({a["id_fat_cidadao"] for linhas in acoes.values() for a in linhas})
    return {p["id_fat_cidadao"]: p for p in consulta(conn, "pacientes", {"ids_fat_cidadao": ids})}


def fat(co_cidadao):
    return 5000 + co_cidadao


def test_quantidade_de_acoes(acoes, massa):
    assert len(acoes["acoes_fai"]) == massa.esperado["acoes_fai"]
    assert len(acoes["acoes_ficha_procedimentos"]) == massa.esperado["acoes_fp"]
    assert len(acoes["acoes_coletivas"]) == massa.esperado["acoes_col"]


def test_filtra_competencia(acoes):
    assert all(20261001 <= a["data_aaaammdd"] <= 20261031 for linhas in acoes.values() for a in linhas)


def test_outra_unidade_fica_de_fora(conn, parametros):
    outra = dict(parametros, cnes=pop.CNES_OUTRA_UNIDADE)
    assert len(consulta(conn, "acoes_fai", outra)) == 2


def test_sem_fan_out(conn, acoes, parametros):
    id_fat = fat(pop.CIDADAO_FAN_OUT)
    assert sum(a["id_fat_cidadao"] == id_fat for a in acoes["acoes_fai"]) == 2
    cids = consulta(conn, "cids_competencia", parametros)
    assert sum(c["id_fat_cidadao"] == id_fat for c in cids) == 2


def test_quantidade_de_cids(conn, parametros, massa):
    assert len(consulta(conn, "cids_competencia", parametros)) == massa.esperado["cids"]


def test_codigo_cds_e_detectado_como_nao_sigtap(acoes):
    invalidos = [a for a in acoes["acoes_fai"] if not sigtap_valido(a["procedimento"])]
    assert len(invalidos) == 1


def test_uma_linha_por_registro_do_dw(pacientes, acoes):
    ids = {a["id_fat_cidadao"] for linhas in acoes.values() for a in linhas}
    assert set(pacientes) == ids


def test_cns_invalido_e_detectado(pacientes):
    assert not cns_valido(pacientes[fat(pop.CIDADAO_CNS_INVALIDO)]["cns"])


def test_data_de_nascimento_faltando(pacientes):
    assert pacientes[fat(pop.CIDADAO_SEM_NASCIMENTO)]["data_nascimento"] is None


def test_paciente_duplicado_e_detectavel(pacientes):
    por_cns = collections.defaultdict(set)
    for p in pacientes.values():
        if p["cns"]:
            por_cns[p["cns"]].add(p["co_cidadao"])
    assert {pop.CIDADAO_DUPLICADO_A, pop.CIDADAO_DUPLICADO_B} in list(por_cns.values())


def test_sem_documento(pacientes):
    p = pacientes[fat(pop.CIDADAO_SEM_DOCUMENTO)]
    assert p["cns"] is None and p["cpf"] is None and p["sem_cpf"] == 1


def test_registro_do_dw_sem_cidadao_resolve_pelo_cns(pacientes):
    assert pacientes[pop.FAT_SO_CNS]["co_cidadao"] == 102


def test_indigena_sem_etnia(pacientes):
    p = pacientes[fat(pop.CIDADAO_INDIGENA_SEM_ETNIA)]
    assert p["raca_ms"] == "05" and p["etnia_cadsus"] is None


def test_raca_ausente(pacientes):
    assert pacientes[fat(pop.CIDADAO_SEM_RACA)]["raca_ms"] is None


def test_cadastro_usa_ficha_mais_recente(conn):
    ids = [pop.CIDADAO_CAD_RECENTE]
    linhas = consulta(conn, "cadastro_individual_recente", {"ids_cidadao": ids})
    assert len(linhas) == 1 and linhas[0]["st_morador_rua"] == 1 and linhas[0]["st_alcool"] == 1


def test_ficha_recente_inativa_nao_volta_para_a_antiga(conn):
    assert consulta(conn, "cadastro_individual_recente", {"ids_cidadao": [pop.CIDADAO_CAD_INATIVO]}) == []


def test_vinculo_equipe(conn):
    linhas = consulta(conn, "vinculo_equipe", {"ids_cidadao": [101, 102]})
    assert [v["co_cidadao"] for v in linhas] == [101]


def test_sessao_e_somente_leitura(conn):
    import psycopg

    with pytest.raises(psycopg.Error):
        with conn.cursor() as cur:
            cur.execute("INSERT INTO tb_uf (co_uf) VALUES (99)")
    conn.rollback()
