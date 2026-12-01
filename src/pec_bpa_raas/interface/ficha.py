"""Conversão entre o valor do arquivo e o que aparece na ficha. CPF e cartão SUS saem mascarados."""
import re

from pec_bpa_raas.core.glosas import CNS_PACIENTE, CNS_PROFISSIONAL, CPF, DATAS, preenchido, texto
from pec_bpa_raas.core.texto import so_digitos

CNS = CNS_PACIENTE | CNS_PROFISSIONAL
COMPETENCIAS = {"ras_cmp", "prd_cmp"}
NUMEROS = {"ras_qtd", "ras_total_acoes", "prd_qt", "prd_idade"}
COM_ZEROS = {"prd_flh": 3, "prd_seq": 2}  # folha e sequência, como no formulário
DIA_E_MES = {"ras_dtexec"}  # o formulário da RAAS mostra só DD/MM
# Calculados pelo sistema ou fixados por regra: não são editados na ficha.
SOMENTE_LEITURA = {"ras_origempcn", "ras_cmp", "prd_cmp", "prd_flh", "prd_seq", "ras_total_acoes"}
MASCARA = "•"


class ValorInvalido(ValueError):
    pass


def para_tela(campo, valor):
    v = texto(valor)
    if campo in CPF:
        return MASCARA * 6 + v[-5:] if preenchido(v) else ""
    if campo in CNS:
        return v[:4] + MASCARA * 7 + v[-4:] if preenchido(v) else ""
    if campo in DATAS and len(v) == 8:
        return f"{v[6:]}/{v[4:6]}" if campo in DIA_E_MES else f"{v[6:]}/{v[4:6]}/{v[:4]}"
    if campo in COMPETENCIAS and len(v) == 6:
        return f"{v[4:]}/{v[:4]}"
    if campo in NUMEROS and v.isdigit():
        return str(int(v))
    if campo in COM_ZEROS and v.isdigit():
        return v.zfill(COM_ZEROS[campo])
    return v


def _data(campo, digitado, original):
    if campo in DIA_E_MES:
        partes = re.fullmatch(r"(\d{2})/(\d{2})", digitado)
        if partes and len(original) == 8:
            return original[:4] + partes[2] + partes[1]
        raise ValorInvalido("Use a data no formato DD/MM")
    partes = re.fullmatch(r"(\d{2})/(\d{2})/(\d{4})", digitado)
    if not partes:
        raise ValorInvalido("Use a data no formato DD/MM/AAAA")
    return partes[3] + partes[2] + partes[1]


def para_arquivo(campo, digitado, original):
    """Devolve o valor como a linha do arquivo espera. `original` é o valor que veio do PEC."""
    digitado, original = texto(digitado), texto(original)
    if digitado == para_tela(campo, original):
        return original
    if digitado == "":
        return ""
    if campo in CPF or campo in CNS:
        if MASCARA in digitado:
            raise ValorInvalido("Digite o número completo do documento")
        if not re.fullmatch(r"[\d .\-]+", digitado):
            raise ValorInvalido("Documento aceita só números")
        return so_digitos(digitado)
    if campo in DATAS:
        return _data(campo, digitado, original)
    if campo in NUMEROS:
        if not digitado.isdigit():
            raise ValorInvalido("Use só números")
        return str(int(digitado))
    return digitado
