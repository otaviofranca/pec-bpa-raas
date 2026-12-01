"""CNS ou CPF digitado na ficha, para paciente sem nenhum dos dois no PEC. Vale para todos os meses.

O PEC sempre tem prioridade: o número digitado só vale enquanto o cadastro estiver vazio.
O arquivo fica em dados/complementos/, fora do Git, e o número nunca vai para relatório ou log.
"""
import json
import os
import pathlib

from core.texto import so_digitos
from core.validadores import cns_valido, cpf_valido

PASTA = pathlib.Path(__file__).resolve().parent.parent / "dados" / "complementos"
SEM_DOCUMENTO = "SEM_DOCUMENTO"
PREFIXO_PACIENTE = "paciente:"
CABECALHO_PENDENCIAS = "paciente;data;procedimento;cbo"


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


def _sem_documento(rel):
    return {o[1][len(PREFIXO_PACIENTE):] for o in rel.erros if o[3] == SEM_DOCUMENTO and o[1].startswith(PREFIXO_PACIENTE)}


def grava_pendencias(caminho, dados, rel):
    """Lista para a janela quem está sem documento, com uma ação do mês para localizar o caso no PEC."""
    faltando, primeiras = _sem_documento(rel), {}
    for acao in sorted(dados["acoes"], key=lambda a: (a["data_aaaammdd"], a["id_tecnico"])):
        paciente = dados["pacientes"].get(acao["id_fat_cidadao"])
        co_cidadao = str(paciente["co_cidadao"]) if paciente else None
        if co_cidadao in faltando:
            primeiras.setdefault(co_cidadao, acao)
    linhas = [CABECALHO_PENDENCIAS]
    for co_cidadao, acao in sorted(primeiras.items()):
        linhas.append(f"{co_cidadao};{acao['data_aaaammdd']};{(acao['procedimento'] or '').strip()};{(acao['cbo'] or '').strip()}")
    caminho = pathlib.Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text("\n".join(linhas) + "\n", encoding="utf-8")
