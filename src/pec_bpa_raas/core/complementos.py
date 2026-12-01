"""CNS ou CPF digitado na ficha, para paciente sem nenhum dos dois no PEC. Vale para todos os meses.

O PEC sempre tem prioridade: o número digitado só vale enquanto o cadastro estiver vazio.
O arquivo fica em dados/complementos/, fora do Git, e o número nunca vai para relatório ou log.
"""
import json
import os
import pathlib

from pec_bpa_raas import caminhos
from pec_bpa_raas.core.texto import so_digitos
from pec_bpa_raas.core.validadores import cns_valido, cpf_valido

PASTA = caminhos.PASTA_COMPLEMENTOS
PREFIXO_PACIENTE = "paciente:"


def _caminho(cnes, pasta):
    return pathlib.Path(pasta or PASTA) / f"{cnes}.json"


def carrega(cnes, pasta=None):
    """Devolve {co_cidadao em texto: {"tipo": "cns" ou "cpf", "numero": dígitos}}."""
    caminho = _caminho(cnes, pasta)
    return json.loads(caminho.read_text(encoding="utf-8")) if caminho.is_file() else {}


def _grava(cnes, itens, pasta):
    caminho = _caminho(cnes, pasta)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    temporario = caminho.with_suffix(".tmp")
    temporario.write_text(json.dumps(itens, indent=1, sort_keys=True), encoding="utf-8")
    os.replace(temporario, caminho)


def tipo_do_numero(numero):
    """Devolve "cpf", "cns" ou None, conferindo os dígitos verificadores."""
    digitos = so_digitos(numero)
    if len(digitos) == 11 and cpf_valido(digitos):
        return "cpf"
    if len(digitos) == 15 and cns_valido(digitos):
        return "cns"
    return None


def salva(cnes, co_cidadao, numero, pasta=None):
    """Guarda o número válido e devolve o tipo, ou None sem gravar se for inválido."""
    tipo = tipo_do_numero(numero)
    if tipo is None:
        return None
    itens = carrega(cnes, pasta)
    itens[str(co_cidadao)] = {"tipo": tipo, "numero": so_digitos(numero)}
    _grava(cnes, itens, pasta)
    return tipo


def remove(cnes, co_cidadao, pasta=None):
    itens = carrega(cnes, pasta)
    if itens.pop(str(co_cidadao), None) is not None:
        _grava(cnes, itens, pasta)


def aplica(dados, complementos, rel):
    """Preenche quem está sem CNS e sem CPF no PEC. Cada uso vira aviso, sem o número."""
    avisados = set()
    for paciente in dados["pacientes"].values():
        if so_digitos(paciente["cns"]) or so_digitos(paciente["cpf"]):
            continue
        co_cidadao = str(paciente["co_cidadao"])
        item = complementos.get(co_cidadao)
        if not item:
            continue
        paciente[item["tipo"]] = item["numero"]
        paciente["documento_digitado"] = True
        if item["tipo"] == "cpf":
            paciente["sem_cpf"] = 0
        if co_cidadao not in avisados:
            avisados.add(co_cidadao)
            rel.aviso(f"{PREFIXO_PACIENTE}{co_cidadao}", "documento", "DOCUMENTO_DIGITADO")


def falta_no_pec(paciente):
    """O PEC não tem CNS nem CPF deste paciente, tenha ou não um número digitado aqui."""
    return bool(paciente.get("documento_digitado")) or not (so_digitos(paciente["cns"]) or so_digitos(paciente["cpf"]))
