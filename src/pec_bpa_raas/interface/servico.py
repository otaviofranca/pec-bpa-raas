"""O que a tela pede ao sistema. Sem HTTP, para poder testar sem abrir nada.

Nomes de pacientes saem daqui só para a tela (autorizado pelo responsável). Texto de erro
inesperado nunca sai, porque pode carregar valores de campos.
"""
import datetime as dt
import pathlib
import sys

from pec_bpa_raas import caminhos
from pec_bpa_raas.bpa.__main__ import executa as executa_bpa
from pec_bpa_raas.core.banco import ErroBanco, conecta_somente_leitura, consulta
from pec_bpa_raas.core.config import ErroConfig, carrega_config
from pec_bpa_raas.core.glosas import Correcoes
from pec_bpa_raas.core.layout import ErroLayout
from pec_bpa_raas.core.relatorio import MENSAGENS
from pec_bpa_raas.core.sigtap import ErroSigtap
from pec_bpa_raas.core.validadores import competencia_valida
from pec_bpa_raas.raas.__main__ import executa as executa_raas

SISTEMAS = ("raas", "bpa")
EXECUTA = {"raas": executa_raas, "bpa": executa_bpa}
ERROS_SEGUROS = (ErroBanco, ErroConfig, ErroLayout, ErroSigtap)
AVISO_FALHA = "Erro inesperado no programa. Detalhes omitidos por segurança (LGPD): rode pelo terminal para investigar."
NOMES_MESES = ("Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", "Julho", "Agosto", "Setembro", "Outubro",
               "Novembro", "Dezembro")
PASTA_CNES = caminhos.PASTA_CNES
PREFIXO_PACIENTE = "paciente:"
NOMES_CAMPOS = {
    "ras_nomepcnte": "Nome", "ras_raca": "Raça/cor", "ras_etnia": "Etnia", "ras_datanascim": "Data de nascimento",
    "ras_sexopcnte": "Sexo", "ras_nomemae": "Nome da mãe", "ras_nomeresp": "Nome do responsável", "ras_munpcnte": "Município",
    "ras_ceppcnte": "CEP", "ras_logpcnte": "Endereço", "ras_cnspct": "Cartão SUS", "ras_cpfpct": "CPF",
    "pap_cidp": "CID principal", "ras_cbo": "CBO", "ras_cns": "CNS do profissional", "ras_acao": "Procedimento",
    "prd_nmpac": "Nome", "prd_raca": "Raça/cor", "prd_etnia": "Etnia", "prd_dtnasc": "Data de nascimento",
    "prd_sexo": "Sexo", "prd_ibge": "Município", "prd_cep_pcnte": "CEP", "prd_cnspac": "Cartão SUS", "prd_cpf_pcnte": "CPF",
    "prd_cid": "CID", "prd_cbo": "CBO", "prd_cnsmed": "CNS do profissional", "prd_pa": "Procedimento",
    "documento": "CPF ou cartão SUS", "cbc_bdversao": "BDSIA", "arquivo": "Arquivo",
}


class PedidoInvalido(Exception):
    pass


def lista_unidades(pasta=caminhos.PASTA_CONFIG):
    return sorted(p.stem for p in pathlib.Path(pasta).glob("*.yml"))


def competencia_anterior(hoje):
    """A produção a enviar costuma ser a do mês anterior. Devolve (ano, nome do mês)."""
    ultimo_dia = hoje.replace(day=1) - dt.timedelta(days=1)
    return ultimo_dia.year, NOMES_MESES[ultimo_dia.month - 1]


def monta_competencia(ano, nome_mes):
    return f"{int(ano)}{NOMES_MESES.index(nome_mes) + 1:02d}"


def comando_cnes(unidade, competencia):
    """Atualização do CNES, que roda em processo separado por levar de 13 a 22 minutos."""
    return [sys.executable, "-m", "pec_bpa_raas", "cnes", "--unidade", unidade, "--competencia", str(competencia)]


def nomes_dos_pacientes(ids):
    """Busca os nomes na hora, só para a tela. Nada é gravado; sem banco, devolve vazio."""
    try:
        conn = conecta_somente_leitura()
        try:
            linhas = consulta(conn, "nomes_pacientes", {"ids_cidadao": [int(i) for i in ids]})
        finally:
            conn.close()
    except (ErroBanco, ImportError):
        return {}
    return {str(linha["co_cidadao"]): linha["nome"] for linha in linhas}


def confere_pedido(unidade, competencia):
    """Só aceita unidade que existe em config/ e competência AAAAMM: nada vira caminho sem passar aqui."""
    if unidade not in lista_unidades():
        raise PedidoInvalido("Unidade desconhecida")
    if not competencia_valida(str(competencia)):
        raise PedidoInvalido("Competência inválida")


def inicio(hoje=None):
    hoje = hoje or dt.date.today()
    unidades = lista_unidades()
    ano, mes = competencia_anterior(hoje)
    return {"unidades": unidades, "unidade": "caps_ad" if "caps_ad" in unidades else unidades[0],
            "competencia": monta_competencia(ano, mes)}


def _base_cnes(cnes, pasta=PASTA_CNES):
    bases = sorted(pasta.glob(f"{cnes}_*.json"))
    if not bases:
        return None
    competencia = bases[-1].stem.split("_", 1)[1]
    return f"{competencia[4:]}/{competencia[:4]}"


def lista_arquivos(pasta):
    """Arquivos de exportação e relatórios que os acompanham, com a data em que foram gravados.

    Só a pasta do mês: o que foi para anteriores/ (geração bloqueada) não aparece.
    """
    achados = []
    for caminho in sorted(pathlib.Path(pasta).glob("*")):
        nome = caminho.name.upper()
        if not caminho.is_file() or not (nome.startswith(("AA", "PA")) or nome == "RELEXP.PRN"):
            continue
        if nome.startswith("AA"):
            instrumento, o_que = "RAAS", "Acompanha o arquivo" if "_PROTOCOLO" in nome else "Importar no RAAS3"
        elif nome.startswith("PA"):
            instrumento, o_que = "BPA-I e BPA-C", "Importar no BPA-Mag"
        else:
            instrumento, o_que = "BPA", "Acompanha o arquivo"
        quando = dt.datetime.fromtimestamp(caminho.stat().st_mtime)
        achados.append({"instrumento": instrumento, "nome": caminho.name, "o_que": o_que, "gerado_em": f"{quando:%d/%m/%Y %H:%M}"})
    return sorted(achados, key=lambda a: (a["instrumento"] != "RAAS", a["nome"].upper() == "RELEXP.PRN", a["nome"]))


def estado(unidade, competencia, raiz=caminhos.RAIZ):
    confere_pedido(unidade, competencia)
    cfg = carrega_config(unidade)
    return {"unidade": {"nome": cfg.get("nome_exibicao") or unidade, "cnes": cfg["cnes"]},
            "arquivos": lista_arquivos(caminhos.pasta_saida(unidade, competencia, raiz)),
            "base_cnes": _base_cnes(cfg["cnes"])}


def _ocorrencias(rel, nomes):
    linhas = []
    for nivel, registro, campo, codigo in rel.ocorrencias:
        quem = registro
        if registro.startswith(PREFIXO_PACIENTE):
            quem = nomes.get(registro[len(PREFIXO_PACIENTE):]) or registro
        linhas.append({"nivel": nivel, "registro": registro, "quem": quem, "campo": NOMES_CAMPOS.get(campo, campo),
                       "codigo": codigo, "mensagem": MENSAGENS.get(codigo, codigo)})
    return linhas


def _roda(sistema, unidade, competencia, validar_apenas, pasta, conecta, guarda):
    """Devolve (relatório, arquivo, contagem) de um sistema, com conexão própria."""
    cfg = carrega_config(unidade)
    correcoes = Correcoes.da_unidade(cfg["cnes"], competencia)
    conn = conecta()
    try:
        rel, arquivo, contagem = EXECUTA[sistema](cfg, competencia, validar_apenas, pasta, conn, correcoes=correcoes)
    finally:
        conn.close()
    if guarda is not None:
        guarda.recebe(unidade, competencia, sistema, correcoes)
    return rel, arquivo, dict(contagem)


def processa(unidade, competencia, validar_apenas, raiz=caminhos.RAIZ, conecta=conecta_somente_leitura, nomes=nomes_dos_pacientes,
             guarda=None):
    """Busca no PEC e confere (validar_apenas) ou gera os arquivos. Uma falha num sistema não para o outro.

    As correções de glosa do mês entram sempre. `guarda` recebe o que veio do PEC, para a aba Glosas.
    """
    competencia = str(competencia)
    confere_pedido(unidade, competencia)
    pasta = caminhos.pasta_saida(unidade, competencia, raiz)
    resultado = {"sistemas": {}, "bdsia": None, "sigtap": None}
    for sistema in SISTEMAS:
        try:
            rel, arquivo, contagem = _roda(sistema, unidade, competencia, validar_apenas, pasta, conecta, guarda)
        except ERROS_SEGUROS as e:
            resultado["sistemas"][sistema] = {"falha": str(e)}
            continue
        except Exception:  # noqa: BLE001 - o texto pode trazer dado de paciente
            resultado["sistemas"][sistema] = {"falha": AVISO_FALHA}
            continue
        ids = sorted({o[1][len(PREFIXO_PACIENTE):] for o in rel.ocorrencias if o[1].startswith(PREFIXO_PACIENTE)})
        resultado["sistemas"][sistema] = {"falha": None, "contagem": contagem, "arquivo": arquivo.name if arquivo else None,
                                          "ocorrencias": _ocorrencias(rel, nomes(ids) if ids else {})}
        resultado["sigtap"] = contagem.get("sigtap_competencia") or resultado["sigtap"]
        if sistema == "raas" and contagem.get("versao_bdsia"):
            resultado["bdsia"] = str(contagem["versao_bdsia"]).upper()
    resultado.update(estado(unidade, competencia, raiz))
    return resultado
