"""Funções de apoio da tela (interface/servico.py), sem abrir tela e só com dados fictícios."""
import datetime as dt
import sys

from pec_bpa_raas.interface import servico


def test_competencia_padrao_e_o_mes_anterior():
    assert servico.competencia_anterior(dt.date(2026, 11, 9)) == (2026, "Outubro")
    assert servico.competencia_anterior(dt.date(2027, 1, 15)) == (2026, "Dezembro")


def test_monta_competencia():
    assert servico.monta_competencia("2026", "Março") == "202603"


def test_cnes_roda_pelo_comando_do_pacote():
    assert servico.comando_cnes("caps_ad", 202610) == [
        sys.executable, "-m", "pec_bpa_raas", "cnes", "--unidade", "caps_ad", "--competencia", "202610"]


def test_lista_as_unidades_configuradas():
    assert {"caps_ad", "caps_teste"} <= set(servico.lista_unidades())


def test_nome_indisponivel_sem_banco(monkeypatch):
    def falha():
        raise servico.ErroBanco("sem conexão")
    monkeypatch.setattr(servico, "conecta_somente_leitura", falha)
    assert servico.nomes_dos_pacientes(["7"]) == {}


def test_lista_de_arquivos_ignora_a_pasta_de_anteriores(tmp_path):
    (tmp_path / "anteriores" / "20261201-101500").mkdir(parents=True)
    (tmp_path / "anteriores" / "20261201-101500" / "PA999999.OUT").write_text("x", encoding="ascii")
    (tmp_path / "relatorio_bpa.txt").write_text("x", encoding="ascii")
    assert servico.lista_arquivos(tmp_path) == []
