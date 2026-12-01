"""BPA de ponta a ponta no banco SIMULADO, com dados 100% fictícios."""
import re

import pytest

import popula_banco_ficticio as pop
from bpa.__main__ import executa
from core.banco import ErroBanco, conecta_somente_leitura, consulta
from core.config import ErroConfig, carrega_config
from core.controle import controle_bpa
from core.layout import carrega_layout, interpreta_linha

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


def test_unidade_com_casos_de_erro_bloqueia(conn, cfg, tmp_path):
    rel, arquivo, contagem = executa(cfg, 202610, False, tmp_path, conn)
    assert arquivo is None and not list(tmp_path.glob("PA*")) and not (tmp_path / "RELEXP.PRN").exists()
    assert contagem["linhas_c"] >= 2 and contagem["linhas_i"] >= 2
    # articulação 1 + matriciamento 3 + matriciamento sem participantes 4
    assert contagem["quantidade_c"] == 8
    erros = {(o[1], o[3]) for o in rel.erros}
    assert ("paciente:%d" % pop.CIDADAO_DUPLICADO_A, "PACIENTE_DUPLICADO") in erros
    assert ("paciente:%d" % pop.CIDADAO_DUPLICADO_B, "PACIENTE_DUPLICADO") in erros
    assert {o[3] for o in rel.erros} >= {"CNS_INVALIDO", "CAMPO_OBRIGATORIO"}
    assert ("paciente:%d" % pop.CIDADAO_SEM_DOCUMENTO, "SEM_DOCUMENTO") in erros
    pendencias = (tmp_path / "pendencias_documento_bpa.txt").read_text(encoding="utf-8")
    assert f"{pop.CIDADAO_SEM_DOCUMENTO};20261011;0301080232;" in pendencias and not re.search(r"\d{11,}", pendencias)
    assert "PACIENTE FICTICIO" not in pendencias


def test_nome_para_a_tela_de_digitacao(conn):
    linhas = consulta(conn, "nomes_pacientes", {"ids_cidadao": [pop.CIDADAO_SEM_DOCUMENTO]})
    assert linhas == [{"co_cidadao": pop.CIDADAO_SEM_DOCUMENTO, "nome": "PACIENTE FICTICIO 025"}]


def test_relatorio_sem_documentos(conn, cfg, tmp_path):
    executa(cfg, 202610, True, tmp_path, conn)
    assert not re.search(r"\d{11,}", (tmp_path / "relatorio_bpa.txt").read_text(encoding="utf-8"))


def test_unidade_sem_erros_gera_c_e_i(conn, cfg, tmp_path):
    cfg["cnes"] = pop.CNES_OUTRA_UNIDADE
    rel, arquivo, contagem = executa(cfg, 202610, False, tmp_path, conn)
    assert not rel.tem_erros, rel.resumo()
    assert arquivo.name == "PA999998.OUT"
    linhas = arquivo.read_bytes().decode("ascii").split("\r\n")[:-1]
    assert [len(l) + 2 for l in linhas] == [132, 50, 353]
    layout = carrega_layout("bpa")
    cab = interpreta_linha(layout["01"], linhas[0] + "\r\n")
    c = interpreta_linha(layout["02"], linhas[1] + "\r\n")
    i = interpreta_linha(layout["03"], linhas[2] + "\r\n")
    assert cab["cbc_lin"] == "000003" and cab["cbc_flh"] == "000002"
    assert (c["prd_pa"], c["prd_qt"]) == ("0301080259", "000001")
    assert i["prd_pa"] == "0301080232" and i["prd_ine"].strip() == ""
    relexp = (tmp_path / "RELEXP.PRN").read_bytes().decode("ascii")
    assert "NOME : PA999998.OUT" in relexp and f"CAMPO DE CONTROLE : {cab['cbc_smt_vrf']}" in relexp
    assert i["prd_nac"] == "010"
    assert int(cab["cbc_smt_vrf"]) == controle_bpa([("0301080259", 1), ("0301080232", 1)])
    assert contagem["outro_instrumento"] >= 1


def test_lista_da_unidade_deixa_de_fora_o_resto(conn, cfg, tmp_path):
    cfg["cnes"] = pop.CNES_OUTRA_UNIDADE
    cfg["procedimentos_permitidos"] = ["0301080232"]
    rel, arquivo, contagem = executa(cfg, 202610, False, tmp_path, conn)
    assert not rel.tem_erros and contagem["linhas_c"] == 0 and contagem["linhas_i"] == 1
    assert "PROCEDIMENTO_FORA_DA_LISTA" in {o[3] for o in rel.avisos}
    assert [len(l) + 2 for l in arquivo.read_bytes().decode("ascii").split("\r\n")[:-1]] == [132, 353]


def test_unidade_da_atencao_primaria_preenche_ine(conn, cfg, tmp_path):
    cfg["cnes"] = pop.CNES_OUTRA_UNIDADE
    cfg["bpa"]["preenche_ine"] = True
    rel, arquivo, _ = executa(cfg, 202610, False, tmp_path, conn)
    assert not rel.tem_erros, rel.resumo()
    linha = arquivo.read_bytes().decode("ascii").split("\r\n")[2]
    assert interpreta_linha(carrega_layout("bpa")["03"], linha + "\r\n")["prd_ine"] == "9999999990"


def test_trocar_ambos_para_consolidado_muda_o_destino(conn, cfg, tmp_path):
    cfg["bpa"]["instrumento_quando_ambos"] = "C"
    _, _, com_c = executa(cfg, 202610, True, tmp_path, conn)
    cfg["bpa"]["instrumento_quando_ambos"] = "I"
    _, _, com_i = executa(cfg, 202610, True, tmp_path, conn)
    assert com_c["linhas_i"] == com_i["linhas_i"] - 1


def test_instrumento_invalido_na_configuracao(conn, cfg, tmp_path):
    cfg["bpa"]["instrumento_quando_ambos"] = "X"
    with pytest.raises(ErroConfig):
        executa(cfg, 202610, True, tmp_path, conn)
