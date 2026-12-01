"""Conferência com o CNES, sem rede e só com dados fictícios."""
import io
import json
import zipfile

from pec_bpa_raas.core import cnes
from pec_bpa_raas.core.relatorio import Relatorio

UNIDADE = "2299999999990"
CNS_A, CNS_B = "700000000000001", "700000000000002"


def _csv(cabecalho, *linhas):
    return "\r\n".join(";".join(f'"{c}"' for c in linha) for linha in (cabecalho, *linhas)) + "\r\n"


def _zip():
    memoria = io.BytesIO()
    with zipfile.ZipFile(memoria, "w") as z:
        z.writestr("tbCargaHorariaSus202609.csv", _csv(
            ("CO_UNIDADE", "CO_PROFISSIONAL_SUS", "CO_CBO", "TP_SUS_NAO_SUS"),
            (UNIDADE, "P1", "251510", "S"), (UNIDADE, "P1", "223505", "S"), (UNIDADE, "P2", "322205", "N"),
            ("2299999999982", "P3", "251510", "S")))
        z.writestr("tbDadosProfissionalSus202609.csv", _csv(
            ("CO_PROFISSIONAL_SUS", "CO_CPF", "NO_PROFISSIONAL", "CO_CNS"),
            ("P1", "0", "NOME FICTICIO", CNS_A), ("P2", "0", "NOME FICTICIO", CNS_B), ("P3", "0", "NOME FICTICIO", "700000000000003")))
        z.writestr("rlEstabServClass202609.csv", _csv(
            ("CO_UNIDADE", "CO_SERVICO", "CO_CLASSIFICACAO", "ST_ATIVO_SN"),
            (UNIDADE, "115", "002", ""), (UNIDADE, "135", "001", "N"), ("2299999999982", "119", "001", "")))
    memoria.seek(0)
    return zipfile.ZipFile(memoria)


def test_extrai_so_a_unidade_e_so_sus():
    base = cnes.extrai_unidade(_zip(), UNIDADE, "202609")
    assert base == {"competencia": "202609", "profissionais": {CNS_A: ["223505", "251510"]}, "servicos": [("115", "002")]}


class _ConexaoFalsa:
    def __init__(self, dados, cair_depois):
        self.dados, self.cair_depois = dados, cair_depois

    def recv_into(self, destino):
        if self.cair_depois == 0:
            raise OSError
        n = min(len(destino), len(self.dados), 3)
        destino[:n] = self.dados[:n]
        self.dados = self.dados[n:]
        self.cair_depois -= 1
        return n

    def close(self):
        pass


class _FtpFalso:
    aberturas = []

    def __init__(self, conteudo, cair_depois):
        self.conteudo, self.cair_depois = conteudo, cair_depois

    def transfercmd(self, _comando, rest=0):
        _FtpFalso.aberturas.append(rest)
        return _ConexaoFalsa(self.conteudo[rest:], self.cair_depois if len(_FtpFalso.aberturas) == 1 else -1)

    def close(self):
        pass


def test_queda_no_meio_da_leitura_retoma_da_mesma_posicao(monkeypatch):
    conteudo = bytes(range(32))
    _FtpFalso.aberturas = []
    monkeypatch.setattr(cnes, "_conecta", lambda: _FtpFalso(conteudo, cair_depois=2))
    arquivo = cnes._ArquivoFtp("base.zip", len(conteudo))
    assert io.BufferedReader(arquivo, 8).read() == conteudo
    assert _FtpFalso.aberturas == [0, 6]


def test_base_guarda_apenas_cns_e_cbo():
    assert "NOME" not in json.dumps(cnes.extrai_unidade(_zip(), UNIDADE, "202609"))


def test_escolhe_a_ultima_base_ate_a_competencia():
    nomes = ["BASE_DE_DADOS_CNES_202608.ZIP", "BASE_DE_DADOS_CNES_202609.ZIP", "LEIA_ME_COMPLETO.ZIP"]
    assert cnes.base_mais_recente(nomes, "202610") == "BASE_DE_DADOS_CNES_202609.ZIP"
    assert cnes.base_mais_recente(nomes, "202608") == "BASE_DE_DADOS_CNES_202608.ZIP"
    assert cnes.base_mais_recente(nomes, "202607") is None


BASE = {"competencia": "202609", "profissionais": {CNS_A: ["251510"]}, "servicos": [["115", "002"]]}
SIGTAP = {"0301080208": {"servicos": [["115", "002"]]}, "0301080011": {"servicos": [["119", "001"]]}, "0301080143": {"servicos": []}}


def _acao(id_tecnico, cns=CNS_A, cbo="251510", procedimento="0301080208"):
    return dict(origem="FAI", id_tecnico=id_tecnico, cns_profissional=cns, cbo=cbo, procedimento=procedimento)


def _avisos(acoes):
    rel = Relatorio()
    dados = dict(acoes=acoes, atividades=[])
    cnes.confere_profissionais(dados, BASE, rel)
    cnes.confere_servicos(dados, BASE, SIGTAP, rel)
    return [(o[1], o[3]) for o in rel.avisos]


def test_profissional_e_servico_corretos_nao_avisam():
    assert _avisos([_acao(1)]) == []


def test_profissional_fora_do_cnes_avisa_uma_vez():
    assert _avisos([_acao(1, cns=CNS_B), _acao(2, cns=CNS_B)]) == [("acao:FAI:1", "CNES_PROFISSIONAL_AUSENTE")]


def test_cbo_diferente_avisa():
    assert _avisos([_acao(1, cbo="223505")]) == [("acao:FAI:1", "CNES_CBO_DIFERENTE")]


def test_servico_que_a_unidade_nao_tem_avisa():
    assert _avisos([_acao(1, procedimento="0301080011")]) == [("procedimento:0301080011", "CNES_SERVICO_AUSENTE")]


def test_procedimento_sem_servico_no_sigtap_nao_avisa():
    assert _avisos([_acao(1, procedimento="0301080143")]) == []


CFG = {"conferir_cnes": True, "cnes": "9999990", "municipio_ibge": "229999"}


def _confere(tmp_path, acoes=()):
    rel = Relatorio()
    cnes.confere_unidade(CFG, dict(acoes=list(acoes), atividades=[]), "202610", SIGTAP, rel, tmp_path)
    return rel


def test_sem_a_opcao_nao_confere_nada():
    rel = Relatorio()
    cnes.confere_unidade({"cnes": "9999990"}, {}, "202610", SIGTAP, rel)
    assert not rel.ocorrencias


def test_sem_base_salva_so_avisa(tmp_path):
    rel = _confere(tmp_path)
    assert [o[3] for o in rel.avisos] == ["CNES_SEM_BASE"] and not rel.tem_erros


def test_confere_com_a_base_salva(tmp_path):
    (tmp_path / "9999990_202609.json").write_text(json.dumps(BASE), encoding="utf-8")
    rel = _confere(tmp_path, [_acao(1, cns=CNS_B)])
    assert [o[3] for o in rel.avisos] == ["CNES_PROFISSIONAL_AUSENTE"]


def test_recusa_de_conexao_tenta_de_novo(monkeypatch):
    conteudo, chamadas = b"abcdef", []

    def conecta_instavel():
        chamadas.append(1)
        if len(chamadas) < 3:
            raise ConnectionResetError
        return _FtpFalso(conteudo, cair_depois=-1)
    _FtpFalso.aberturas = []
    monkeypatch.setattr(cnes, "_conecta", conecta_instavel)
    monkeypatch.setattr(cnes.time, "sleep", lambda _: None)
    assert io.BufferedReader(cnes._ArquivoFtp("base.zip", len(conteudo)), 8).read() == conteudo and len(chamadas) == 3


def test_base_posterior_a_competencia_nao_e_usada(tmp_path):
    (tmp_path / "9999990_202611.json").write_text(json.dumps(BASE), encoding="utf-8")
    assert cnes.carrega("9999990", "202610", tmp_path) is None
