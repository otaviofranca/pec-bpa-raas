"""Nome e gravação dos arquivos de exportação."""
import datetime as dt
import pathlib

from pec_bpa_raas.core.layout import CRLF
from pec_bpa_raas.core.validadores import cnes_valido, competencia_valida

MESES = ("JAN", "FEV", "MAR", "ABR", "MAI", "JUN", "JUL", "AGO", "SET", "OUT", "NOV", "DEZ")
PREFIXOS = {"bpa": "PA", "raas": "AA"}
PASTA_ANTERIORES = "anteriores"


class ArquivoBloqueado(Exception):
    """Há erro bloqueante: o arquivo final não pode ser gravado."""


def nome_arquivo(sistema, cnes, competencia):
    """PAxxxxxx.mmm ou AAxxxxxx.mmm: 6 primeiros dígitos do CNES e mês da competência."""
    competencia = str(competencia)
    if not cnes_valido(cnes):
        raise ValueError("CNES inválido na configuração da unidade")
    if not competencia_valida(competencia):
        raise ValueError("Competência deve estar no formato AAAAMM")
    return f"{PREFIXOS[sistema]}{cnes[:6]}.{MESES[int(competencia[4:]) - 1]}"


def grava_arquivo(caminho, linhas, relatorio):
    """Grava em ASCII, sem converter CR+LF. Recusa se o relatório tiver erros."""
    if relatorio.tem_erros:
        raise ArquivoBloqueado(f"{len(relatorio.erros)} erro(s) bloqueante(s): arquivo não gerado")
    if any(not linha.endswith(CRLF) for linha in linhas):
        raise ValueError("Toda linha precisa terminar em CR+LF")
    caminho = pathlib.Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_bytes("".join(linhas).encode("ascii"))
    return caminho


def retira_anteriores(pasta, nomes, relatorio, momento=None):
    """Tira da pasta do mês os arquivos de uma geração anterior que a geração bloqueada não substituiu.

    Ao lado do relatório novo, pareceriam a produção atual e poderiam ser enviados por engano.
    Nada é apagado: vão para anteriores/<data-hora>/, e cada um vira aviso no relatório.
    Devolve os novos caminhos.
    """
    pasta = pathlib.Path(pasta)
    achados = [pasta / nome for nome in nomes if (pasta / nome).is_file()]
    if not achados:
        return []
    destino = pasta / PASTA_ANTERIORES / f"{momento or dt.datetime.now():%Y%m%d-%H%M%S}"
    destino.mkdir(parents=True, exist_ok=True)
    movidos = []
    for caminho in achados:
        movidos.append(caminho.replace(destino / caminho.name))
        relatorio.aviso(f"arquivo:{caminho.name}", "arquivo", "ARQUIVO_ANTERIOR_RETIRADO")
    return movidos
