"""Lógica da janela, separada do Tk para poder ser testada sem abrir tela."""
import datetime as dt
import pathlib
import sys

from core.banco import ErroBanco, conecta_somente_leitura, consulta
from core.config import PASTA_CONFIG, carrega_config

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SISTEMAS = ("raas", "bpa")
NOMES_MESES = ("Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", "Julho", "Agosto", "Setembro", "Outubro",
               "Novembro", "Dezembro")
NAO_CONCLUIDO = "Não concluído: veja a mensagem abaixo."
SITUACAO_FALTA, SITUACAO_DIGITADO = "Falta", "Digitado"
NOME_INDISPONIVEL = "(sem acesso ao banco)"
AVISO_FALHA ="Erro inesperado no programa. Detalhes omitidos por segurança (LGPD): rode pelo terminal para investigar."


def lista_unidades(pasta=PASTA_CONFIG):
    return sorted(p.stem for p in pathlib.Path(pasta).glob("*.yml"))


def competencia_anterior(hoje):
    """A produção a enviar costuma ser a do mês anterior. Devolve (ano, nome do mês)."""
    ultimo_dia = hoje.replace(day=1) - dt.timedelta(days=1)
    return ultimo_dia.year, NOMES_MESES[ultimo_dia.month - 1]


def monta_competencia(ano, nome_mes):
    return f"{int(ano)}{NOMES_MESES.index(nome_mes) + 1:02d}"


def comando_sistema(sistema, unidade, competencia, validar_apenas):
    comando = [sys.executable, "-m", sistema, "--unidade", unidade, "--competencia", competencia]
    return comando + ["--validar-apenas"] if validar_apenas else comando


def comando_cnes(unidade, competencia):
    return [sys.executable, str(RAIZ / "tools" / "atualiza_cnes.py"), "--unidade", unidade, "--competencia", competencia]


def pasta_saida(unidade, competencia, raiz=RAIZ):
    return pathlib.Path(raiz) / "saida" / unidade / competencia


def arquivos_gerados(pasta):
    return sorted(p.name for p in pathlib.Path(pasta).glob("*") if p.is_file() and p.name[:2] in ("PA", "AA"))


def cnes_da_unidade(unidade):
    return carrega_config(unidade)["cnes"]


def _data_na_tela(aaaammdd):
    return f"{aaaammdd[6:]}/{aaaammdd[4:6]}/{aaaammdd[:4]}" if len(aaaammdd) == 8 else aaaammdd


def pendencias_documento(pasta, sistemas, digitados):
    """Pacientes para completar: quem falta e quem já foi digitado. Nunca traz o número."""
    linhas = {}
    for sistema in sistemas:
        caminho = pathlib.Path(pasta) / f"pendencias_documento_{sistema}.txt"
        if not caminho.is_file():
            continue
        for texto in caminho.read_text(encoding="utf-8").splitlines()[1:]:
            paciente, data, procedimento, cbo = texto.split(";")
            linhas.setdefault(paciente, {"paciente": paciente, "data": _data_na_tela(data), "procedimento": procedimento,
                                         "cbo": cbo, "situacao": SITUACAO_FALTA})
    for paciente in digitados:
        linha = linhas.setdefault(paciente, {"paciente": paciente, "data": "", "procedimento": "", "cbo": ""})
        linha["situacao"] = SITUACAO_DIGITADO
    return sorted(linhas.values(), key=lambda l: (l["situacao"] != SITUACAO_FALTA, l["paciente"]))


def nomes_dos_pacientes(ids):
    """Busca os nomes na hora, só para a tela de digitação. Nada é gravado; sem banco, devolve vazio."""
    try:
        conn = conecta_somente_leitura()
        try:
            linhas = consulta(conn, "nomes_pacientes", {"ids_cidadao": [int(i) for i in ids]})
        finally:
            conn.close()
    except (ErroBanco, ImportError):
        return {}
    return {str(l["co_cidadao"]): l["nome"] for l in linhas}


def inclui_nomes(linhas, nomes):
    for linha in linhas:
        linha["nome"] = nomes.get(linha["paciente"]) or NOME_INDISPONIVEL
    return linhas


class FiltroSaida:
    """Esconde o rastreamento de erros inesperados, que poderia trazer valores de campos."""

    def __init__(self):
        self.oculto = False

    def linha(self, texto):
        if texto.startswith("Traceback"):
            self.oculto = True
            return AVISO_FALHA
        return None if self.oculto else texto


def relatorios_novos(pasta, sistemas, desde):
    """Sistemas que gravaram relatório nesta execução. Quem falhou antes de validar não grava."""
    caminhos = {s: pathlib.Path(pasta) / f"relatorio_{s}.txt" for s in sistemas}
    return [s for s, c in caminhos.items() if c.is_file() and c.stat().st_mtime >= desde]


def situacao_final(sistemas, novos, codigos, erros, avisos):
    """Só diz "Concluído" quando cada comando realmente chegou ao fim."""
    if sistemas:
        concluiu = set(novos) == set(sistemas)
        return f"Concluído: {erros} erro(s) e {avisos} aviso(s)." if concluiu else NAO_CONCLUIDO
    return "Concluído." if all(c == 0 for c in codigos) else NAO_CONCLUIDO


def le_relatorios(pasta, sistemas, desde=0):
    """Ocorrências dos relatórios gravados a partir de `desde`, com os erros primeiro."""
    ocorrencias = []
    for sistema in sistemas:
        caminho = pathlib.Path(pasta) / f"relatorio_{sistema}.txt"
        if not caminho.is_file() or caminho.stat().st_mtime < desde:
            continue
        for linha in caminho.read_text(encoding="utf-8").splitlines()[1:]:
            nivel, registro, campo, codigo, mensagem = linha.split(";", 4)
            ocorrencias.append({"sistema": sistema.upper(), "nivel": nivel, "registro": registro, "campo": campo,
                                "codigo": codigo, "mensagem": mensagem})
    return sorted(ocorrencias, key=lambda o: o["nivel"] != "ERRO")
