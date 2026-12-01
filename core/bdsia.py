"""Versão do BDSIA por competência, lida da pasta pública do DATASUS a cada execução."""
import json
import pathlib
import re
import urllib.request

FTP = "ftp://arpoador.datasus.gov.br/siasus/sia/"
ARQUIVO = pathlib.Path(__file__).resolve().parent.parent / "dados" / "bdsia.json"
PADRAO = re.compile(r"BDSIA(\d{6}[a-z])\.exe", re.IGNORECASE)
AUTOMATICO = "auto"


def versoes_do_datasus():
    with urllib.request.urlopen(FTP, timeout=40) as resposta:
        return sorted({v.lower() for v in PADRAO.findall(resposta.read().decode("latin-1"))})


def _versoes_salvas(arquivo):
    return json.loads(arquivo.read_text(encoding="utf-8")) if arquivo.is_file() else []


def atualiza(arquivo=ARQUIVO, baixa=versoes_do_datasus):
    """Devolve (versões, atualizada). Sem acesso ao DATASUS, usa a última lista salva."""
    try:
        versoes = baixa()
    except OSError:
        versoes = []
    if not versoes:
        return _versoes_salvas(arquivo), False
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    arquivo.write_text(json.dumps(versoes), encoding="utf-8")
    return versoes, True


def versao_da_competencia(versoes, competencia):
    """Última revisão publicada da competência (202610a, b, c...), ou None."""
    return max((v for v in versoes if v[:6] == str(competencia)), default=None)


def informativa(valor, competencia, rel, atualizar=atualiza):
    """Para o RELEXP.PRN do BPA, que só informa a versão: sem ela, fica em branco e nada é bloqueado."""
    if valor != AUTOMATICO:
        return valor or ""
    versoes, atualizada = atualizar()
    if not atualizada:
        rel.aviso("relexp", "versao_banco", "BDSIA_LISTA_ANTIGA")
    versao = versao_da_competencia(versoes, competencia)
    if versao is None:
        rel.aviso("relexp", "versao_banco", "BDSIA_SEM_VERSAO")
    return versao or ""


def resolve(valor, competencia, rel, atualizar=atualiza):
    """Com `auto` na configuração, busca a versão; qualquer outro valor é usado como está."""
    if valor != AUTOMATICO:
        return valor
    versoes, atualizada = atualizar()
    if not atualizada:
        rel.aviso("cabecalho", "cbc_bdversao", "BDSIA_LISTA_ANTIGA")
    versao = versao_da_competencia(versoes, competencia)
    if versao is None:
        rel.erro("cabecalho", "cbc_bdversao", "BDSIA_INDISPONIVEL")
    return versao
