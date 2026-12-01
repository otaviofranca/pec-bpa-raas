"""Validadores de documentos e códigos. Devolvem bool e nunca registram o valor."""
import re
from datetime import date

from pec_bpa_raas.core.texto import normaliza_texto, so_digitos

# Municípios cujo 7º dígito oficial não segue o cálculo do DV (lista usada na
# validação de documentos fiscais). Conferir com a tabela do IBGE ao atualizar.
IBGE_DV_FORA_DA_REGRA = {
    "220191": "9", "220225": "1", "220198": "8", "261153": "3", "311783": "6",
    "315213": "1", "430587": "1", "520393": "9", "520396": "2",
}


def cns_valido(cns):
    """CNS definitivo (inicia em 1 ou 2) ou provisório (7, 8 ou 9)."""
    cns = so_digitos(cns)
    if len(cns) != 15 or cns[0] not in "12789":
        return False
    return sum(int(d) * (15 - i) for i, d in enumerate(cns)) % 11 == 0


def cpf_valido(cpf):
    cpf = so_digitos(cpf)
    if len(cpf) != 11 or len(set(cpf)) == 1:
        return False
    for n in (9, 10):
        soma = sum(int(cpf[i]) * (n + 1 - i) for i in range(n))
        if (soma * 10 % 11) % 10 != int(cpf[n]):
            return False
    return True


def cnes_valido(cnes):
    """Só confere o formato: os layouts citam um DV, mas não publicam o cálculo."""
    return bool(re.fullmatch(r"\d{7}", str(cnes or "")))


def cbo_valido(cbo):
    """Seis caracteres; arquivos reais têm CBO com letra, como 9999A9."""
    return bool(re.fullmatch(r"[0-9A-Z]{6}", str(cbo or "")))


def sigtap_valido(codigo):
    """Dez dígitos. Códigos da ficha CDS, como ABEX008, são recusados.

    Só confere o formato: os layouts citam um DV, mas não publicam o cálculo.
    """
    return bool(re.fullmatch(r"\d{10}", str(codigo or "")))


def dv_ibge(cod6):
    """Calcula o 7º dígito do município a partir dos 6 primeiros."""
    if cod6 in IBGE_DV_FORA_DA_REGRA:
        return IBGE_DV_FORA_DA_REGRA[cod6]
    soma = 0
    for i, ch in enumerate(cod6):
        produto = int(ch) * (1 if i % 2 == 0 else 2)
        soma += produto - 9 if produto > 9 else produto
    return str((10 - soma % 10) % 10)


def ibge_valido(codigo):
    """Aceita 6 dígitos ou 7 com DV correto."""
    codigo = str(codigo or "")
    if re.fullmatch(r"\d{6}", codigo):
        return True
    return bool(re.fullmatch(r"\d{7}", codigo)) and codigo[6] == dv_ibge(codigo[:6])


def normaliza_cid(cid):
    """A00, A00.1 ou a001 viram A00 e A001, sem ponto."""
    return normaliza_texto(cid).replace(".", "")


def cid_valido(cid):
    return bool(re.fullmatch(r"[A-Z]\d{2,3}", normaliza_cid(cid)))


def competencia_valida(competencia):
    texto = str(competencia or "")
    return bool(re.fullmatch(r"\d{6}", texto)) and 1 <= int(texto[4:]) <= 12


def data_valida(aaaammdd):
    texto = str(aaaammdd or "")
    if not re.fullmatch(r"\d{8}", texto):
        return False
    try:
        date(int(texto[:4]), int(texto[4:6]), int(texto[6:]))
    except ValueError:
        return False
    return True
