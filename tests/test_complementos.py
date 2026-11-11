"""CNS ou CPF digitado na janela, só com documentos fictícios."""
import re

from core import complementos
from core.relatorio import Relatorio
from popula_banco_ficticio import cns_ficticio, cpf_ficticio

CNES = "9999990"


def _pacientes(**ajustes):
    base = dict(co_cidadao=1, cns=None, cpf=None, sem_cpf=1)
    base.update(ajustes)
    return {"pacientes": {11: base}}


def _acao(**ajustes):
    base = dict(id_fat_cidadao=11, id_tecnico=1, data_aaaammdd=20261010, procedimento="0301080232", cbo="251510")
    base.update(ajustes)
    return base


def test_reconhece_cns_e_cpf_pelos_digitos():
    assert complementos.tipo_do_numero(cns_ficticio(1000)) == "cns"
    assert complementos.tipo_do_numero(cpf_ficticio(1)) == "cpf"
    assert complementos.tipo_do_numero("123") is None
    assert complementos.tipo_do_numero("1" * 15) is None
    assert complementos.tipo_do_numero(cpf_ficticio(1)[:-1] + "x") is None


def test_salva_remove_e_nao_grava_numero_invalido(tmp_path):
    assert complementos.salva(CNES, 7, "11111111111", tmp_path) is None
    assert complementos.carrega(CNES, tmp_path) == {}
    assert complementos.salva(CNES, 7, cpf_ficticio(1), tmp_path) == "cpf"
    assert complementos.carrega(CNES, tmp_path) == {"7": {"tipo": "cpf", "numero": cpf_ficticio(1)}}
    complementos.remove(CNES, 7, tmp_path)
    assert complementos.carrega(CNES, tmp_path) == {}


def test_aplica_cpf_digitado_e_avisa_sem_mostrar_o_numero():
    dados, rel = _pacientes(), Relatorio()
    complementos.aplica(dados, {"1": {"tipo": "cpf", "numero": cpf_ficticio(1)}}, rel)
    assert dados["pacientes"][11]["cpf"] == cpf_ficticio(1) and dados["pacientes"][11]["sem_cpf"] == 0
    assert rel.ocorrencias == [("AVISO", "paciente:1", "documento", "DOCUMENTO_DIGITADO")]


def test_pec_tem_prioridade_sobre_o_digitado():
    dados, rel = _pacientes(cns=cns_ficticio(1000)), Relatorio()
    complementos.aplica(dados, {"1": {"tipo": "cpf", "numero": cpf_ficticio(1)}}, rel)
    assert dados["pacientes"][11]["cpf"] is None and not rel.ocorrencias


def test_pendencias_listam_a_primeira_acao_e_nao_trazem_documento(tmp_path):
    dados, rel = _pacientes(), Relatorio()
    dados["acoes"] = [_acao(id_tecnico=2, data_aaaammdd=20261020), _acao()]
    rel.erro("paciente:1", "prd_cnspac", "SEM_DOCUMENTO")
    caminho = tmp_path / "pendencias.txt"
    complementos.grava_pendencias(caminho, dados, rel)
    texto = caminho.read_text(encoding="utf-8")
    assert texto.splitlines()[1] == "1;20261010;0301080232;251510"
    assert not re.search(r"\d{11,}", texto)


def test_sem_pendencia_grava_so_o_cabecalho(tmp_path):
    dados = {**_pacientes(), "acoes": [_acao()]}
    caminho = tmp_path / "pendencias.txt"
    complementos.grava_pendencias(caminho, dados, Relatorio())
    assert caminho.read_text(encoding="utf-8").splitlines() == [complementos.CABECALHO_PENDENCIAS]
