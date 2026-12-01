"""RAAS de ponta a ponta no banco SIMULADO, com dados 100% fictícios."""
import datetime as dt

import pytest

import popula_banco_ficticio as pop
from pec_bpa_raas.core.banco import ErroBanco, conecta_somente_leitura
from pec_bpa_raas.core.config import carrega_config
from pec_bpa_raas.core.layout import carrega_layout, interpreta_linha
from pec_bpa_raas.raas.__main__ import executa

pytestmark = pytest.mark.banco


@pytest.fixture(scope="module")
def conn():
    try:
        c = conecta_somente_leitura()
    except (ErroBanco, ImportError):
        pytest.skip("banco simulado indisponível")
    yield c
    c.close()


@pytest.fixture
def cfg():
    return carrega_config("caps_teste")


def paciente(co_cidadao):
    return f"paciente:{co_cidadao}"


def test_casos_de_erro_bloqueiam_o_arquivo(conn, cfg, tmp_path):
    rel, arquivo, contagem = executa(cfg, 202610, False, tmp_path, conn)
    assert arquivo is None and not list(tmp_path.glob("AA*"))
    assert contagem["outro_instrumento"] >= 1 and contagem["nao_sigtap"] == 1
    erros = {(o[1], o[3]) for o in rel.erros}
    assert (paciente(pop.CIDADAO_CNS_INVALIDO), "CNS_INVALIDO") in erros
    assert (paciente(pop.CIDADAO_SEM_NASCIMENTO), "CAMPO_OBRIGATORIO") in erros
    assert (paciente(pop.CIDADAO_DUPLICADO_A), "PACIENTE_DUPLICADO") in erros
    assert (paciente(pop.CIDADAO_DUPLICADO_B), "PACIENTE_DUPLICADO") in erros
    assert (paciente(pop.CIDADAO_SEM_DOCUMENTO), "SEM_DOCUMENTO") in erros
    assert (paciente(pop.CIDADAO_INDIGENA_SEM_ETNIA), "ETNIA_OBRIGATORIA") in erros
    assert (paciente(pop.CIDADAO_SEM_RACA), "CAMPO_OBRIGATORIO") in erros


def test_relatorio_nao_tem_documentos(conn, cfg, tmp_path):
    executa(cfg, 202610, True, tmp_path, conn)
    texto = (tmp_path / "relatorio_raas.txt").read_text(encoding="utf-8")
    assert "PACIENTE FICTICIO" not in texto
    import re
    assert not re.search(r"\d{11,}", texto)


def test_validar_apenas_nao_grava(conn, cfg, tmp_path):
    cfg["cnes"] = pop.CNES_OUTRA_UNIDADE
    _, arquivo, _ = executa(cfg, 202610, True, tmp_path, conn)
    assert arquivo is None and not list(tmp_path.glob("AA*"))


def test_unidade_sem_erros_gera_arquivo(conn, cfg, tmp_path):
    cfg["cnes"] = pop.CNES_OUTRA_UNIDADE
    rel, arquivo, contagem = executa(cfg, 202610, False, tmp_path, conn, dt.date(2026, 11, 9))
    assert not rel.tem_erros, rel.resumo()
    assert arquivo.name == "AA999998.OUT"
    bruto = arquivo.read_bytes()
    linhas = bruto.decode("ascii").split("\r\n")
    assert linhas[-1] == "" and [len(linha) + 2 for linha in linhas[:-1]] == [159, 409, 112]
    layout = carrega_layout("raas")
    pac = interpreta_linha(layout["15"], linhas[1] + "\r\n")
    assert pac["ras_usu_droga"] == "S" and pac["ras_usu_tipo_droga"].strip() == "A"
    assert pac["ras_dtiinval"] == "20261020"
    assert pac["ras_nascpcnte"] == "010" and pac["ras_autorizacao"].strip() == ""
    assert contagem["sigtap_competencia"] == "202610"
    protocolo = (tmp_path / "AA999998_PROTOCOLO.OUT").read_bytes().decode("latin-1")
    assert "ATENDIMENTOS EXPORTADOS : 1" in protocolo


def resultado_paciente(conn, cfg, tmp_path, co_cidadao):
    """Monta a remessa da unidade com erros e devolve a linha 15 do cidadão."""
    from pec_bpa_raas.core.extracao import extrai
    from pec_bpa_raas.core.relatorio import Relatorio
    from pec_bpa_raas.core.sigtap import carrega_sigtap
    from pec_bpa_raas.raas.gerador import agrupa_por_pessoa, seleciona_acoes, valores_paciente

    sigtap, _ = carrega_sigtap(202610)
    dados = extrai(conn, cfg["cnes"], "202610")
    rel = Relatorio()
    acoes, _ = seleciona_acoes(dados["acoes"], sigtap, rel)
    grupos = agrupa_por_pessoa(acoes, dados["pacientes"], rel)
    return valores_paciente(co_cidadao, grupos[co_cidadao], dados, cfg, "202610", sigtap, rel), grupos[co_cidadao]


def test_regras_com_dados_do_banco(conn, cfg, tmp_path):
    rua, grupo = resultado_paciente(conn, cfg, tmp_path, 102)
    assert rua["ras_situacao_rua"] == "S"
    assert len(grupo["ids_fat"]) == 2  # registro do DW só com CNS entrou na mesma folha
    assert resultado_paciente(conn, cfg, tmp_path, 101)[0]["ras_cobertura_esf"] == "S"
    assert resultado_paciente(conn, cfg, tmp_path, 106)[0]["ras_usu_tipo_droga"] == "C"
    alta = resultado_paciente(conn, cfg, tmp_path, 107)[0]
    assert (alta["ras_dest_paciente"], alta["ras_motsaida"], alta["ras_dtobitoalta"]) == ("03", "18", "20261027")
    assert resultado_paciente(conn, cfg, tmp_path, 108)[0]["ras_dest_paciente"] == "01"
    so_grupo = resultado_paciente(conn, cfg, tmp_path, pop.CIDADAO_SO_GRUPO)[0]
    assert so_grupo["pap_cidp"] == "F102" and so_grupo["ras_usu_tipo_droga"] == "A"
    obito = resultado_paciente(conn, cfg, tmp_path, pop.CIDADAO_OBITO)[0]
    assert (obito["ras_dest_paciente"], obito["ras_dtobitoalta"]) == ("04", "20261030")
