"""Tabela oficial do SIGTAP: download do FTP do DATASUS e consulta por competência."""
import collections
import csv
import io
import json
import pathlib
import re
import urllib.request
import zipfile

from pec_bpa_raas import caminhos

PASTA_SIGTAP = caminhos.PASTA_SIGTAP
RAAS_PSICOSSOCIAL = "09"
BPA_CONSOLIDADO = "01"
BPA_INDIVIDUALIZADO = "02"

FTP = "ftp://ftp2.datasus.gov.br/pub/sistemas/tup/downloads/"
FORMATO = 2  # Muda quando o conteúdo salvo muda, para refazer as tabelas antigas.
INSTRUMENTOS = {BPA_CONSOLIDADO, BPA_INDIVIDUALIZADO, RAAS_PSICOSSOCIAL}
ATRIBUTO_EXIGE_AUTORIZACAO = "036"
# 009 exige CPF/CNS, 012 exige idade no BPA-C, 021 não exige CBO, 034 não exige CPF/CNS,
# 036 exige autorização, 038 exige serviço/classificação, 048 exige CID, 058 obrigatório CPF
ATRIBUTOS_USADOS = {"009", "012", "021", "034", "036", "038", "048", "058"}
PADRAO = re.compile(r"TabelaUnificada_(\d{6})_v\d+\.zip")


class ErroSigtap(Exception):
    pass


def baixa(url):
    with urllib.request.urlopen(url, timeout=240) as resposta:
        return resposta.read()


def escolhe_arquivo(listagem, competencia=None):
    """Nome do arquivo mais recente da competência (ou da última publicada), ou None."""
    nomes = sorted(set(m.group(0) for m in PADRAO.finditer(listagem)))
    if competencia:
        nomes = [n for n in nomes if PADRAO.match(n).group(1) == str(competencia)]
    return nomes[-1] if nomes else None


def _le_tabela(zipado, nome):
    """Lê uma tabela de largura fixa usando o arquivo de layout que vem no próprio pacote."""
    layout = csv.reader(io.StringIO(zipado.read(f"{nome}_layout.txt").decode("latin-1")))
    campos = [(linha[0], int(linha[2]), int(linha[3])) for linha in layout if linha and linha[0] != "Coluna"]
    linhas = zipado.read(f"{nome}.txt").decode("latin-1").splitlines()
    return [{c: linha[i - 1:f].strip() for c, i, f in campos} for linha in linhas]


def _agrupa(linhas, chave, valor):
    grupo = collections.defaultdict(set)
    for linha in linhas:
        grupo[linha[chave]].add(valor(linha))
    return grupo


def monta_dados(zipado):
    registros = _agrupa(_le_tabela(zipado, "rl_procedimento_registro"), "CO_PROCEDIMENTO", lambda linha: linha["CO_REGISTRO"])
    servicos = _agrupa(_le_tabela(zipado, "rl_procedimento_servico"), "CO_PROCEDIMENTO",
                       lambda linha: (linha["CO_SERVICO"], linha["CO_CLASSIFICACAO"]))
    atributos = _agrupa(_le_tabela(zipado, "rl_procedimento_detalhe"), "CO_PROCEDIMENTO", lambda linha: linha["CO_DETALHE"])
    ocupacoes = _agrupa(_le_tabela(zipado, "rl_procedimento_ocupacao"), "CO_PROCEDIMENTO", lambda linha: linha["CO_OCUPACAO"])
    principais = [linha for linha in _le_tabela(zipado, "rl_procedimento_cid") if linha["ST_PRINCIPAL"] == "S"]
    cids = _agrupa(principais, "CO_PROCEDIMENTO", lambda linha: linha["CO_CID"])
    procedimentos = {}
    for linha in _le_tabela(zipado, "tb_procedimento"):
        codigo = linha["CO_PROCEDIMENTO"]
        if not registros[codigo] & INSTRUMENTOS:
            continue
        procedimentos[codigo] = {
            "nome": linha["NO_PROCEDIMENTO"], "instrumentos": sorted(registros[codigo]), "servicos": sorted(servicos[codigo]),
            "exige_autorizacao": ATRIBUTO_EXIGE_AUTORIZACAO in atributos[codigo],
            "atributos": sorted(atributos[codigo] & ATRIBUTOS_USADOS), "cbos": sorted(ocupacoes[codigo]),
            "sexo": linha["TP_SEXO"], "idade_min": int(linha["VL_IDADE_MINIMA"]), "idade_max": int(linha["VL_IDADE_MAXIMA"]),
            "qt_maxima": int(linha["QT_MAXIMA_EXECUCAO"]), "cids": sorted(cids[codigo])}
    return procedimentos


def salva_tabela(conteudo_zip, nome, pasta=PASTA_SIGTAP):
    """Grava dados/sigtap/AAAAMM.json a partir do pacote baixado. Devolve (caminho, quantidade)."""
    with zipfile.ZipFile(io.BytesIO(conteudo_zip)) as zipado:
        procedimentos = monta_dados(zipado)
    competencia = PADRAO.match(nome).group(1)
    destino = pathlib.Path(pasta) / f"{competencia}.json"
    destino.parent.mkdir(parents=True, exist_ok=True)
    dados = {"competencia": competencia, "origem": FTP + nome, "formato": FORMATO, "procedimentos": procedimentos}
    destino.write_text(json.dumps(dados, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return destino, len(procedimentos)


def _ja_salva(destino, nome):
    if not destino.is_file():
        return False
    dados = json.loads(destino.read_text(encoding="utf-8"))
    return dados.get("formato") == FORMATO and dados["origem"].endswith(nome)


def atualiza_se_preciso(competencia, rel, pasta=PASTA_SIGTAP, baixar=baixa):
    """Baixa a tabela da competência se ela for nova. Sem acesso, segue com a salva e avisa."""
    try:
        nome = escolhe_arquivo(baixar(FTP).decode("latin-1"), competencia)
        if nome and not _ja_salva(pathlib.Path(pasta) / f"{competencia}.json", nome):
            salva_tabela(baixar(FTP + nome), nome, pasta)
    except (OSError, zipfile.BadZipFile):
        rel.aviso("sigtap", "tabela", "SIGTAP_SEM_ACESSO")


def carrega_sigtap(competencia, pasta=PASTA_SIGTAP):
    """Usa a tabela da competência ou, se não houver, a mais recente anterior a ela.

    Devolve (procedimentos, competência usada).
    """
    competencia = str(competencia)
    disponiveis = sorted(p.stem for p in pathlib.Path(pasta).glob("*.json") if p.stem <= competencia)
    if not disponiveis:
        raise ErroSigtap("Sem tabela SIGTAP: rode python -m pec_bpa_raas sigtap")
    usada = disponiveis[-1]
    dados = json.loads((pathlib.Path(pasta) / f"{usada}.json").read_text(encoding="utf-8"))
    return dados["procedimentos"], usada


def tabela_da_unidade(cfg, competencia, rel):
    """Carrega o SIGTAP; com `sigtap_automatico: true`, antes confere se há tabela nova."""
    if cfg.get("sigtap_automatico"):
        atualiza_se_preciso(competencia, rel)
    return carrega_sigtap(competencia)
