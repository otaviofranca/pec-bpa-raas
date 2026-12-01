"""AAxxxxxx_PROTOCOLO.mmm: relatório que acompanha o arquivo da RAAS.

O texto repete o protocolo do RAAS3 03.00, linha a linha, inclusive no campo "NOME", que traz o
caminho do próprio protocolo. Órgão, destino e totais vêm das linhas do arquivo gerado, para os dois
nunca divergirem. A única linha a mais, em um dos espaços em branco, identifica que o relatório não
saiu do RAAS3.
"""
import pathlib

from pec_bpa_raas.core.layout import CRLF, interpreta_linha

LARGURA = 85
IDENTIFICACAO = "Gerado pelo sistema de exportacao PEC-RAAS (nao e o RAAS3)."
ORGAO_DESTINO = {"M": "MUNICIPAL", "E": "ESTADUAL"}
CODIFICACAO = "latin-1"


def nome_protocolo(arquivo):
    """AA378803.OUT -> AA378803_PROTOCOLO.OUT, como o RAAS3."""
    arquivo = pathlib.Path(arquivo)
    return arquivo.with_name(f"{arquivo.stem}_PROTOCOLO{arquivo.suffix}")


def _totais(linhas, layout):
    acoes = [interpreta_linha(layout["16"], t) for t in linhas if t.startswith("16")]
    return sum(t.startswith("15") for t in linhas), len(acoes), sum(int(a["ras_qtd"]) for a in acoes)


def monta_protocolo(linhas, layout, caminho, momento):
    """`linhas` são as do arquivo já montado; `caminho`, onde o protocolo será gravado."""
    c = {nome: valor.strip() for nome, valor in interpreta_linha(layout["01"], linhas[0]).items()}
    atendimentos, acoes, quantidade = _totais(linhas, layout)
    estrelas, tracos, branco = "*" * LARGURA, "-" * LARGURA, " " * LARGURA

    def cheia(texto):
        return texto.ljust(LARGURA)

    def titulo(recuo, texto):
        return cheia(" " * recuo + texto)

    texto = [
        estrelas,
        " " * 26 + "REGISTRO DAS AÇÕES AMBULATORIAIS EM SAÚDE      " + c["cbc_versao"],
        f"{momento:%d/%m/%Y  %H:%M:%S}    RELATORIO DE OCORRENCIA NA EXPORTAÇÃO DO RAAS        {c['cbc_mvm']}",
        estrelas, branco, tracos, titulo(26, "ORGAO RESPONSAVEL PELA INFORMACAO"), tracos, branco,
        "     NOME : " + c["cbc_rsp"],
        "     SIGLA: " + c["cbc_sgl"].ljust(6),
        "     CGC  : " + c["cbc_cgccpf"],
        branco, cheia("     Carimbo e Assinatura: ________________________"), branco,
        tracos, titulo(19, "SECRETARIA DE SAUDE DE DESTINO DOS ATENDIMENTOS"), tracos, branco,
        "     NOME  : " + c["cbc_dst"],
        "     ORGAO : " + ORGAO_DESTINO.get(c["cbc_dst_in"], c["cbc_dst_in"]),
        branco, tracos, titulo(35, "ARQUIVO GERADO"), tracos, branco,
        f"     NOME: {caminho}",
        f"     ATENDIMENTOS EXPORTADOS : {atendimentos}",
        f"     TOTAL DE AÇÕES          : {acoes}",
        f"     SOMA DAS QUANT DAS AÇÕES: {quantidade}",
        branco, tracos, titulo(32, "TIPO DE PROCESSAMENTO"), tracos, branco,
        cheia("     NORMAL[  ] - CORRECAO [  ] - SUBSTITUICAO [  ]"), branco, branco,
        cheia("     CAMPO DE CONTROLE DA REMESSA A SUBSTITUIR: __________"), branco, branco,
        cheia("     DATA GERACAO DA REMESSA A SUBSTITUIR     : __/__/____"), branco,
        tracos,
        "CAMPO DE CONTROLE : " + c["cbc_smt_vrf"],
        tracos, branco, branco,
        cheia("Setor de Recebimento: _____________________________________________ Data: __/__/____"), branco, branco,
        cheia("Carimbo e Assinatura: _____________________________________________"), branco,
        cheia(IDENTIFICACAO), branco,
        cheia("(ENCAMINHAR ESTE RELATORIO JUNTAMENTE COM O DISQUETE DE ATENDIMENTOS GERADOS)."),
    ]
    return "".join(linha + CRLF for linha in texto)


def grava_protocolo(linhas, layout, arquivo, momento):
    """Grava o protocolo ao lado do arquivo de dados e devolve o caminho."""
    caminho = nome_protocolo(pathlib.Path(arquivo).resolve())
    caminho.write_bytes(monta_protocolo(linhas, layout, caminho, momento).encode(CODIFICACAO, errors="replace"))
    return caminho
