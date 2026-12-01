"""CNS ou CPF digitado na ficha da tela, só com documentos fictícios."""
from pec_bpa_raas.core import complementos
from pec_bpa_raas.core.relatorio import Relatorio
from popula_banco_ficticio import cns_ficticio, cpf_ficticio

CNES = "9999990"


def _pacientes(**ajustes):
    base = dict(co_cidadao=1, cns=None, cpf=None, sem_cpf=1)
    base.update(ajustes)
    return {"pacientes": {11: base}}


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
