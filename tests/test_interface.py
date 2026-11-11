"""Lógica da janela, sem abrir tela e só com dados fictícios."""
import datetime as dt
import os
import sys

from interface import acoes


def test_competencia_padrao_e_o_mes_anterior():
    assert acoes.competencia_anterior(dt.date(2026, 11, 9)) == (2026, "Outubro")
    assert acoes.competencia_anterior(dt.date(2027, 1, 15)) == (2026, "Dezembro")


def test_monta_competencia():
    assert acoes.monta_competencia("2026", "Março") == "202603"


def test_comandos_sao_os_mesmos_do_terminal():
    assert acoes.comando_sistema("raas", "caps_ad", "202610", True) == [
        sys.executable, "-m", "raas", "--unidade", "caps_ad", "--competencia", "202610", "--validar-apenas"]
    assert "--validar-apenas" not in acoes.comando_sistema("bpa", "caps_ad", "202610", False)
    assert acoes.comando_cnes("caps_ad", "202610")[1].endswith("atualiza_cnes.py")


def test_lista_as_unidades_configuradas():
    assert {"caps_ad", "caps_teste"} <= set(acoes.lista_unidades())


def test_mostra_so_arquivos_de_producao(tmp_path):
    for nome in ("PA999999.OUT", "AA999999.OUT", "relatorio_bpa.txt"):
        (tmp_path / nome).write_text("x")
    assert acoes.arquivos_gerados(tmp_path) == ["AA999999.OUT", "PA999999.OUT"]


def test_erro_inesperado_nao_mostra_detalhes():
    filtro = acoes.FiltroSaida()
    assert filtro.linha("Erros: 1 | Avisos: 0") == "Erros: 1 | Avisos: 0"
    assert filtro.linha("Traceback (most recent call last):") == acoes.AVISO_FALHA
    assert filtro.linha("ValueError: invalid literal: 'PACIENTE FICTICIO'") is None


def _relatorio(pasta, nome, *linhas):
    caminho = pasta / nome
    caminho.write_text("\n".join(("nivel;registro;campo;codigo;mensagem", *linhas)) + "\n", encoding="utf-8")
    return caminho


def test_relatorio_traz_os_erros_primeiro(tmp_path):
    _relatorio(tmp_path, "relatorio_raas.txt", "AVISO;acao:FAI:1;cbo;CNES_CBO_DIFERENTE;Texto; com ponto e vírgula")
    _relatorio(tmp_path, "relatorio_bpa.txt", "ERRO;paciente:2;prd_cnspac;CNS_INVALIDO;Inválido")
    ocorrencias = acoes.le_relatorios(tmp_path, ("raas", "bpa"))
    assert [o["nivel"] for o in ocorrencias] == ["ERRO", "AVISO"]
    assert ocorrencias[0]["sistema"] == "BPA" and ocorrencias[1]["mensagem"] == "Texto; com ponto e vírgula"


def test_so_diz_concluido_quando_todos_terminaram():
    assert acoes.situacao_final(("raas", "bpa"), ["raas", "bpa"], [1, 0], 2, 1) == "Concluído: 2 erro(s) e 1 aviso(s)."
    assert acoes.situacao_final(("raas", "bpa"), ["raas"], [0, 1], 0, 0) == acoes.NAO_CONCLUIDO
    assert acoes.situacao_final((), [], [0], 0, 0) == "Concluído."
    assert acoes.situacao_final((), [], [1], 0, 0) == acoes.NAO_CONCLUIDO


def test_identifica_quem_gravou_relatorio_nesta_execucao(tmp_path):
    os.utime(_relatorio(tmp_path, "relatorio_raas.txt"), (1000, 1000))
    os.utime(_relatorio(tmp_path, "relatorio_bpa.txt"), (3000, 3000))
    assert acoes.relatorios_novos(tmp_path, ("raas", "bpa"), 2000) == ["bpa"]


def test_pendencias_juntam_sistemas_e_marcam_o_que_ja_foi_digitado(tmp_path):
    for sistema, linha in (("raas", "7;20261010;0301080208;251510"), ("bpa", "7;20261012;0301080232;251510\n8;20261011;0301080232;223505")):
        (tmp_path / f"pendencias_documento_{sistema}.txt").write_text(f"paciente;data;procedimento;cbo\n{linha}\n", encoding="utf-8")
    digitados = {"8": {"tipo": "cpf", "numero": "fictício"}, "9": {"tipo": "cns", "numero": "fictício"}}
    linhas = acoes.pendencias_documento(tmp_path, acoes.SISTEMAS, digitados)
    assert [(l["paciente"], l["data"], l["situacao"]) for l in linhas] == [
        ("7", "10/10/2026", "Falta"), ("8", "11/10/2026", "Digitado"), ("9", "", "Digitado")]
    assert all("numero" not in l for l in linhas)


def test_nome_indisponivel_sem_banco(monkeypatch):
    def falha():
        raise acoes.ErroBanco("sem conexão")
    monkeypatch.setattr(acoes, "conecta_somente_leitura", falha)
    assert acoes.nomes_dos_pacientes(["7"]) == {}
    linhas = acoes.inclui_nomes([{"paciente": "7"}, {"paciente": "8"}], {"8": "PACIENTE FICTICIO"})
    assert [l["nome"] for l in linhas] == [acoes.NOME_INDISPONIVEL, "PACIENTE FICTICIO"]


def test_nao_mostra_relatorio_de_execucao_anterior(tmp_path):
    caminho = _relatorio(tmp_path, "relatorio_raas.txt", "ERRO;paciente:2;campo;CNS_INVALIDO;Inválido")
    os.utime(caminho, (1000, 1000))
    assert acoes.le_relatorios(tmp_path, ("raas",), desde=2000) == []
