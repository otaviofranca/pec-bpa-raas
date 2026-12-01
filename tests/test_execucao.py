"""Execução completa de RAAS e BPA sem banco: a extração é trocada por dados fictícios.

Cobre o que só aparece em executa(): arquivo de geração anterior quando a geração é bloqueada
e a configuração recebida, que não pode ser alterada.
"""
import copy
import datetime as dt

import test_bpa_regras as bpa_base
import test_raas_regras as raas_base
from pec_bpa_raas.bpa import __main__ as bpa_main
from pec_bpa_raas.core.arquivo import PASTA_ANTERIORES, retira_anteriores
from pec_bpa_raas.core.relatorio import Relatorio
from pec_bpa_raas.raas import __main__ as raas_main

SEM_AUTORIZACAO = {"raas": {"15": {"campos": {"ras_autorizacao": {"obrigatorio": False}}}}}
DATA = dt.date(2026, 11, 9)


def _raas_sem_banco(monkeypatch):
    monkeypatch.setattr(raas_main, "extrai", lambda conn, cnes, competencia: raas_base.dados_base())
    monkeypatch.setattr(raas_main, "tabela_da_unidade", lambda cfg, competencia, rel: (raas_base.SIGTAP, "202610"))


def _antigos(pasta, *nomes):
    for nome in nomes:
        (pasta / nome).write_text("geracao anterior", encoding="ascii")


def test_raas_bloqueada_tira_o_arquivo_anterior_da_pasta_do_mes(tmp_path, monkeypatch):
    _raas_sem_banco(monkeypatch)
    _antigos(tmp_path, "AA999999.OUT", "AA999999_PROTOCOLO.OUT")
    cfg = copy.deepcopy(raas_base.CFG)  # sem o ajuste da autorização: a geração é bloqueada
    rel, arquivo, _ = raas_main.executa(cfg, "202610", False, tmp_path, None, data_geracao=DATA)
    assert rel.tem_erros and arquivo is None
    assert not list(tmp_path.glob("AA*"))
    movidos = sorted(p.name for p in (tmp_path / PASTA_ANTERIORES).glob("*/*"))
    assert movidos == ["AA999999.OUT", "AA999999_PROTOCOLO.OUT"]
    assert ("AVISO", "arquivo:AA999999.OUT", "arquivo", "ARQUIVO_ANTERIOR_RETIRADO") in rel.ocorrencias
    assert "ARQUIVO_ANTERIOR_RETIRADO" in (tmp_path / "relatorio_raas.txt").read_text(encoding="utf-8")


def test_validar_apenas_nao_mexe_na_geracao_anterior(tmp_path, monkeypatch):
    _raas_sem_banco(monkeypatch)
    _antigos(tmp_path, "AA999999.OUT")
    rel, _, _ = raas_main.executa(copy.deepcopy(raas_base.CFG), "202610", True, tmp_path, None, data_geracao=DATA)
    assert rel.tem_erros and (tmp_path / "AA999999.OUT").is_file() and not (tmp_path / PASTA_ANTERIORES).exists()


def test_raas_gerada_substitui_e_nao_altera_a_configuracao(tmp_path, monkeypatch):
    _raas_sem_banco(monkeypatch)
    monkeypatch.setattr(raas_main.bdsia, "resolve", lambda valor, competencia, rel: "202610b")
    cfg = copy.deepcopy({**raas_base.CFG, "layout_overrides": SEM_AUTORIZACAO})
    cfg["raas"]["versao_bdsia"] = "auto"
    original = copy.deepcopy(cfg)
    _antigos(tmp_path, "AA999999.OUT")
    rel, arquivo, contagem = raas_main.executa(cfg, "202610", False, tmp_path, None, data_geracao=DATA)
    assert not rel.tem_erros, rel.resumo()
    assert cfg == original and contagem["versao_bdsia"] == "202610b"
    assert arquivo.name == "AA999999.OUT" and arquivo.read_bytes().startswith(b"01#RAS#")
    assert (tmp_path / "AA999999_PROTOCOLO.OUT").is_file() and not (tmp_path / PASTA_ANTERIORES).exists()


def test_bpa_bloqueado_tira_pa_e_relexp_da_pasta_do_mes(tmp_path, monkeypatch):
    def remessa_com_erro(dados, cfg, competencia, sigtap, layout, rel, correcoes):
        rel.erro("paciente:1", "prd_cnspac", "SEM_DOCUMENTO")
        return [], {"linhas_c": 0, "linhas_i": 0, "quantidade_c": 0}

    monkeypatch.setattr(bpa_main, "extrai", lambda conn, cnes, competencia: bpa_base.dados_base())
    monkeypatch.setattr(bpa_main, "tabela_da_unidade", lambda cfg, competencia, rel: (bpa_base.SIGTAP, "202610"))
    monkeypatch.setattr(bpa_main, "monta_remessa", remessa_com_erro)
    _antigos(tmp_path, "PA999999.OUT", "RELEXP.PRN")
    rel, arquivo, _ = bpa_main.executa(copy.deepcopy(bpa_base.CFG), "202610", False, tmp_path, None, data_geracao=DATA)
    assert rel.tem_erros and arquivo is None
    assert not (tmp_path / "PA999999.OUT").exists() and not (tmp_path / "RELEXP.PRN").exists()
    assert sorted(p.name for p in (tmp_path / PASTA_ANTERIORES).glob("*/*")) == ["PA999999.OUT", "RELEXP.PRN"]


def test_sem_arquivo_anterior_nada_muda(tmp_path):
    rel = Relatorio()
    assert retira_anteriores(tmp_path, ["PA999999.OUT"], rel) == []
    assert not rel.ocorrencias and not (tmp_path / PASTA_ANTERIORES).exists()


def test_cada_geracao_bloqueada_tem_a_sua_pasta(tmp_path):
    rel = Relatorio()
    _antigos(tmp_path, "PA999999.OUT")
    primeiro = retira_anteriores(tmp_path, ["PA999999.OUT"], rel, dt.datetime(2026, 12, 1, 10, 0, 0))
    _antigos(tmp_path, "PA999999.OUT")
    segundo = retira_anteriores(tmp_path, ["PA999999.OUT"], rel, dt.datetime(2026, 12, 1, 11, 0, 0))
    assert primeiro[0].parent.name == "20261201-100000" and segundo[0].parent.name == "20261201-110000"
    assert all(p.is_file() for p in primeiro + segundo)
