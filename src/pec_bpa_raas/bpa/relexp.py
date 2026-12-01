"""RELEXP.PRN: relatório de controle de remessa que acompanha o arquivo do BPA.

O texto repete o relatório do BPA-Mag 05.00, linha a linha. Órgão, destino e totais vêm do
cabeçalho do próprio arquivo gerado, para os dois nunca divergirem. A única linha a mais,
em um dos espaços em branco, identifica que o relatório não saiu do BPA-Mag.
"""
import pathlib

from pec_bpa_raas.core.arquivo import MESES
from pec_bpa_raas.core.layout import CRLF, interpreta_linha

NOME = "RELEXP.PRN"
IDENTIFICACAO = "    Gerado pelo sistema de exportacao PEC-BPA (nao e o BPA-Mag)."
LARGURA_DESTINO = 28  # O BPA-Mag completa o nome do destino com brancos até esta largura.


def monta_relexp(cabecalho, layout_01, arquivo, data, bdsia):
    """`cabecalho` é a linha 01 já montada; `arquivo`, o nome do PA; `bdsia`, "" se desconhecido."""
    c = {nome: valor.strip() for nome, valor in interpreta_linha(layout_01, cabecalho).items()}
    competencia = c["cbc_mvm"]
    mes_ano = f"{MESES[int(competencia[4:]) - 1]}/{competencia[:4]}"
    linhas = [
        "",
        "*" * 67 + "Versao: " + c["cbc_versao"],
        "MS/SAS/DATASUS/     SISTEMA DE INFORMACOES AMBULATORIAIS            DATA COMP.",
        f"{data:%d/%m/%Y}            RELATORIO DE CONTROLE DE REMESSA                {mes_ano}",
        "*" * 60 + "Versao banco :" + bdsia,
        "", "",
        " ORGAO RESPONSAVEL PELA INFORMACAO",
        "",
        " NOME   : " + c["cbc_rsp"],
        "",
        " SIGLA  : " + c["cbc_sgl"],
        "",
        " CGC/CPF: " + c["cbc_cgccpf"],
        "", "",
        " Carimbo e",
        " Assinatura : ___________________",
        "", "", "",
        " SECRETARIA DE SAUDE DESTINO DOS B.P.A.(s)",
        "",
        " NOME  : " + c["cbc_dst"].ljust(LARGURA_DESTINO),
        "",
        " ORGAO (M)UNICIPAL OU (E)STADUAL : " + c["cbc_dst_in"],
        "", "",
        " Setor de                                       Carimbo e",
        " Recebimento : ____________ Data : ___/___/___  Assinatura : ________________",
        "", "", "",
        " ARQUIVO DE BPA(s) GERADO",
        "",
        "               NOME : " + arquivo,
        "",
        " REGISTROS GRAVADOS : " + c["cbc_lin"],
        "",
        "             BPA(s) : " + c["cbc_flh"],
        "",
        "  CAMPO DE CONTROLE : " + c["cbc_smt_vrf"],
        "", "", "",
        IDENTIFICACAO,
        "",
        "    (ENCAMINHAR ESTE RELATORIO JUNTAMENTE COM O ARQUIVO DE BPA(s) GERADO.)",
        "",
    ]
    return "".join(linha + CRLF for linha in linhas)


def grava_relexp(pasta, texto):
    caminho = pathlib.Path(pasta) / NOME
    caminho.write_bytes(texto.encode("ascii"))
    return caminho
