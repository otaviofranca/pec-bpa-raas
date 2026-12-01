"""Controle, arquivo, relatório e configuração. Somente dados fictícios."""
import collections
import datetime as dt
import json

import pytest
import yaml

from pec_bpa_raas.bpa.__main__ import valida_config_bpa
from pec_bpa_raas.bpa.regras import instrumento
from pec_bpa_raas.core import bdsia, sigtap
from pec_bpa_raas.core import config as cfg
from pec_bpa_raas.core.arquivo import ArquivoBloqueado, grava_arquivo, nome_arquivo
from pec_bpa_raas.core.banco import carrega_env, limites_competencia
from pec_bpa_raas.core.controle import controle_bpa, controle_raas
from pec_bpa_raas.core.producao import meses_completos, restringe_procedimentos
from pec_bpa_raas.core.relatorio import Relatorio
from pec_bpa_raas.core.sigtap import carrega_sigtap
from pec_bpa_raas.raas.__main__ import valida_config_raas


def _item(id_tecnico, procedimento):
    return dict(origem="FAI", id_tecnico=id_tecnico, procedimento=procedimento)


def test_lista_da_unidade_filtra_acoes_e_atividades():
    dados, rel = dict(acoes=[_item(1, "0301080208"), _item(2, "0301080178")], atividades=[_item(3, "0301080143")]), Relatorio()
    restringe_procedimentos(dados, ["0301080208"], rel)
    assert [a["id_tecnico"] for a in dados["acoes"]] == [1] and dados["atividades"] == []
    assert [o[1] for o in rel.avisos] == ["acao:FAI:2", "acao:FAI:3"] and not rel.tem_erros


def test_sem_lista_nao_filtra():
    dados, rel = dict(acoes=[_item(1, "0301080178")], atividades=[]), Relatorio()
    restringe_procedimentos(dados, None, rel)
    assert len(dados["acoes"]) == 1 and not rel.ocorrencias


def test_lista_do_caps_ad_vai_para_o_instrumento_certo():
    with open(cfg.PASTA_CONFIG / "caps_ad.yml", encoding="utf-8") as f:
        unidade = yaml.safe_load(f)
    sigtap, _ = carrega_sigtap("202611")
    destinos = collections.Counter(instrumento(c, sigtap[c], unidade["bpa"]) for c in unidade["procedimentos_permitidos"])
    assert destinos == {None: 10, "I": 1, "C": 7}
    assert not {"0301080038", "0301080020"} & set(unidade["procedimentos_permitidos"])


def test_caps_ad_tem_configuracao_completa():
    unidade = cfg.carrega_config("caps_ad")
    valida_config_bpa(unidade)
    valida_config_raas(unidade)
    assert nome_arquivo("bpa", unidade["cnes"], "202610") == "PA378803.OUT"
    assert nome_arquivo("raas", unidade["cnes"], "202610") == "AA378803.OUT"


LISTAGEM = b"TabelaUnificada_202610_v1.zip TabelaUnificada_202610_v2.zip TabelaUnificada_202611_v1.zip"


def test_sigtap_escolhe_o_arquivo_mais_recente():
    texto = LISTAGEM.decode()
    assert sigtap.escolhe_arquivo(texto, "202610") == "TabelaUnificada_202610_v2.zip"
    assert sigtap.escolhe_arquivo(texto) == "TabelaUnificada_202611_v1.zip"
    assert sigtap.escolhe_arquivo(texto, "202612") is None


def _salva_json(pasta, origem, formato=sigtap.FORMATO):
    (pasta / "202610.json").write_text(json.dumps(dict(origem=origem, formato=formato, procedimentos={})), encoding="utf-8")


def _atualiza(pasta, monkeypatch):
    baixados = []
    monkeypatch.setattr(sigtap, "salva_tabela", lambda conteudo, nome, destino: baixados.append(nome))
    sigtap.atualiza_se_preciso("202610", Relatorio(), pasta, lambda url: LISTAGEM)
    return baixados


def test_sigtap_nao_baixa_o_que_ja_tem(tmp_path, monkeypatch):
    _salva_json(tmp_path, sigtap.FTP + "TabelaUnificada_202610_v2.zip")
    assert _atualiza(tmp_path, monkeypatch) == []


def test_sigtap_baixa_versao_nova_ou_formato_antigo(tmp_path, monkeypatch):
    _salva_json(tmp_path, sigtap.FTP + "TabelaUnificada_202610_v1.zip")
    assert _atualiza(tmp_path, monkeypatch) == ["TabelaUnificada_202610_v2.zip"]
    _salva_json(tmp_path, sigtap.FTP + "TabelaUnificada_202610_v2.zip", formato=1)
    assert _atualiza(tmp_path, monkeypatch) == ["TabelaUnificada_202610_v2.zip"]


def test_sigtap_sem_internet_avisa(tmp_path):
    def sem_rede(url):
        raise OSError
    rel = Relatorio()
    sigtap.atualiza_se_preciso("202610", rel, tmp_path, sem_rede)
    assert [o[3] for o in rel.avisos] == ["SIGTAP_SEM_ACESSO"] and not rel.tem_erros


def test_sigtap_salvo_traz_as_regras_do_caps():
    tabela, _ = carrega_sigtap("202611")
    individual, diurno = tabela["0301080208"], tabela["0301080194"]
    assert individual["sexo"] == "I" and individual["idade_max"] == 1571
    assert len(individual["cids"]) == 407 and "F102" in individual["cids"] and "I10" not in individual["cids"]
    assert diurno["qt_maxima"] == 30 and individual["qt_maxima"] == 9999


def test_meses_completos():
    assert meses_completos(dt.date(2000, 1, 15), 20000215) == 1
    assert meses_completos(dt.date(2000, 1, 15), 20000214) == 0


VERSOES = ["202609c", "202610a", "202610b"]


def test_bdsia_usa_a_ultima_revisao_da_competencia():
    assert bdsia.versao_da_competencia(VERSOES, 202610) == "202610b"
    assert bdsia.versao_da_competencia(VERSOES, 202611) is None


def test_bdsia_valor_fixo_nao_consulta_o_datasus():
    def nao_chamar():
        raise AssertionError
    assert bdsia.resolve("202610a", "202610", Relatorio(), nao_chamar) == "202610a"


def test_bdsia_auto_acha_a_versao():
    rel = Relatorio()
    assert bdsia.resolve("auto", "202610", rel, lambda: (VERSOES, True)) == "202610b"
    assert not rel.ocorrencias


def test_bdsia_de_competencia_nao_publicada_bloqueia():
    rel = Relatorio()
    assert bdsia.resolve("auto", "202611", rel, lambda: (VERSOES, True)) is None
    assert [o[3] for o in rel.erros] == ["BDSIA_INDISPONIVEL"]


def test_bdsia_sem_internet_usa_lista_salva_e_avisa(tmp_path):
    arquivo = tmp_path / "bdsia.json"
    assert bdsia.atualiza(arquivo, lambda: VERSOES) == (VERSOES, True)

    def sem_rede():
        raise OSError
    assert bdsia.atualiza(arquivo, sem_rede) == (VERSOES, False)
    rel = Relatorio()
    assert bdsia.resolve("auto", "202610", rel, lambda: bdsia.atualiza(arquivo, sem_rede)) == "202610b"
    assert [o[3] for o in rel.avisos] == ["BDSIA_LISTA_ANTIGA"] and not rel.tem_erros


def test_bdsia_le_a_listagem_do_datasus():
    assert bdsia.PADRAO.findall("10-09-26 BDSIA202609c.exe\r\n11-01-26 BDSIA202610a.EXE\r\nBPAMAG.exe") == ["202609c", "202610a"]


def test_controle_bpa():
    assert controle_bpa([("0301080208", "1")]) == (301080209 % 1111) + 1111


def test_controle_bpa_no_dominio():
    for n in range(0, 3000, 137):
        assert 1111 <= controle_bpa([(str(n), "0")]) <= 2221


def test_controle_raas_soma_todas_as_partes():
    acoes = [("0301080208", "2"), ("0301080216", "1")]
    pacientes = [("9999990", "700000000012345")]
    esperado = (301080210 + 301080217 + 9999990 + 700000000012345) % 1111 + 1111
    assert controle_raas(acoes, pacientes) == esperado


def test_controle_raas_paciente_so_com_cpf_soma_zero_no_cns():
    assert controle_raas([], [("9999990", "0" * 15)]) == 9999990 % 1111 + 1111


@pytest.mark.parametrize("sistema,comp,nome", [
    ("bpa", "202601", "PA999999.JAN"), ("raas", "202610", "AA999999.OUT"), ("raas", "202612", "AA999999.DEZ"),
])
def test_nome_arquivo(sistema, comp, nome):
    assert nome_arquivo(sistema, "9999990", comp) == nome


def test_nome_arquivo_recusa_dados_invalidos():
    with pytest.raises(ValueError):
        nome_arquivo("bpa", "123", "202601")
    with pytest.raises(ValueError):
        nome_arquivo("bpa", "9999990", "202613")


def test_grava_preserva_crlf_em_ascii(tmp_path):
    destino = grava_arquivo(tmp_path / "s" / "PA999999.OUT", ["01\r\n", "02\r\n"], Relatorio())
    assert destino.read_bytes() == b"01\r\n02\r\n"


def test_nao_grava_com_erro_bloqueante(tmp_path):
    rel = Relatorio()
    rel.erro("p1", "campo", "CAMPO_OBRIGATORIO")
    destino = tmp_path / "PA999999.OUT"
    with pytest.raises(ArquivoBloqueado):
        grava_arquivo(destino, ["01\r\n"], rel)
    assert not destino.exists()


def test_grava_exige_crlf(tmp_path):
    with pytest.raises(ValueError):
        grava_arquivo(tmp_path / "x", ["01\n"], Relatorio())


def test_relatorio_recusa_documento_como_identificador():
    rel = Relatorio()
    with pytest.raises(ValueError):
        rel.erro("700000000012345", "campo", "X")
    with pytest.raises(ValueError):
        rel.aviso("cpf-00000000191", "campo", "X")


def test_relatorio_grava_e_resume(tmp_path):
    rel = Relatorio()
    rel.erro("paciente:9001", "ras_cnspct", "CAMPO_OBRIGATORIO")
    rel.aviso("paciente:9002", "ras_nomepcnte", "TEXTO_TRUNCADO")
    assert rel.resumo()["erros"] == 1 and rel.resumo()["avisos"] == 1
    rel.grava(tmp_path / "r" / "relatorio.txt")
    assert "paciente:9001" in (tmp_path / "r" / "relatorio.txt").read_text(encoding="utf-8")


def test_config_ficticia_valida():
    dados = cfg.carrega_config("caps_teste")
    assert dados["raas"]["org_linha_16"] == "EXT"
    assert cfg.ajustes_layout(dados, "raas")["01"]["tamanho_total"] == 159


def test_config_inexistente():
    with pytest.raises(cfg.ErroConfig):
        cfg.carrega_config("nao_existe")


def test_config_com_erros(tmp_path):
    dados = yaml.safe_load((cfg.PASTA_CONFIG / "caps_teste.yml").read_text(encoding="utf-8"))
    dados["cnes"] = "123"
    dados["destino_indicador"] = "X"
    (tmp_path / "ruim.yml").write_text(yaml.safe_dump(dados), encoding="utf-8")
    with pytest.raises(cfg.ErroConfig, match="cnes.*destino_indicador"):
        cfg.carrega_config("ruim", pasta=tmp_path)


def test_limites_competencia():
    assert limites_competencia(202610) == (20261001, 20261031)
    assert limites_competencia("202402") == (20240201, 20240229)


def test_env_nao_sobrescreve_ambiente(tmp_path, monkeypatch):
    env = tmp_path / ".env"
    env.write_text("# comentario\nVAR_A=do_arquivo\nVAR_B='com aspas'\n", encoding="utf-8")
    monkeypatch.setenv("VAR_A", "do_ambiente")
    monkeypatch.delenv("VAR_B", raising=False)
    carrega_env(env)
    import os
    assert os.environ["VAR_A"] == "do_ambiente" and os.environ["VAR_B"] == "com aspas"
    monkeypatch.delenv("VAR_B", raising=False)
