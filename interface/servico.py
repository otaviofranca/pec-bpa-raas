"""O que a tela nova pede ao sistema. Sem HTTP, para poder testar sem abrir nada.

Nomes de pacientes saem daqui só para a tela (autorizado pelo responsável). Texto de erro
inesperado nunca sai, porque pode carregar valores de campos.
"""
import datetime as dt
import pathlib

from bpa.__main__ import executa as executa_bpa
from core.banco import ErroBanco, conecta_somente_leitura
from core.config import ErroConfig, carrega_config
from core.glosas import Correcoes
from core.layout import ErroLayout
from core.relatorio import MENSAGENS
from core.sigtap import ErroSigtap
from core.validadores import competencia_valida
from interface import acoes
from raas.__main__ import executa as executa_raas

EXECUTA = {"raas": executa_raas, "bpa": executa_bpa}
ERROS_SEGUROS = (ErroBanco, ErroConfig, ErroLayout, ErroSigtap)
PASTA_CNES = acoes.RAIZ / "dados" / "cnes"
PREFIXO_PACIENTE = "paciente:"
NOMES_CAMPOS = {
    "ras_nomepcnte": "Nome", "ras_raca": "Raça/cor", "ras_etnia": "Etnia", "ras_datanascim": "Data de nascimento",
    "ras_sexopcnte": "Sexo", "ras_nomemae": "Nome da mãe", "ras_nomeresp": "Nome do responsável", "ras_munpcnte": "Município",
    "ras_ceppcnte": "CEP", "ras_logpcnte": "Endereço", "ras_cnspct": "Cartão SUS", "ras_cpfpct": "CPF",
    "pap_cidp": "CID principal", "ras_cbo": "CBO", "ras_cns": "CNS do profissional", "ras_acao": "Procedimento",
    "prd_nmpac": "Nome", "prd_raca": "Raça/cor", "prd_etnia": "Etnia", "prd_dtnasc": "Data de nascimento",
    "prd_sexo": "Sexo", "prd_ibge": "Município", "prd_cep_pcnte": "CEP", "prd_cnspac": "Cartão SUS", "prd_cpf_pcnte": "CPF",
    "prd_cid": "CID", "prd_cbo": "CBO", "prd_cnsmed": "CNS do profissional", "prd_pa": "Procedimento",
    "documento": "CPF ou cartão SUS", "cbc_bdversao": "BDSIA",
}


class PedidoInvalido(Exception):
    pass


def confere_pedido(unidade, competencia):
    """Só aceita unidade que existe em config/ e competência AAAAMM: nada vira caminho sem passar aqui."""
    if unidade not in acoes.lista_unidades():
        raise PedidoInvalido("Unidade desconhecida")
    if not competencia_valida(str(competencia)):
        raise PedidoInvalido("Competência inválida")


def inicio(hoje=None):
    hoje = hoje or dt.date.today()
    unidades = acoes.lista_unidades()
    ano, mes = acoes.competencia_anterior(hoje)
    return {"unidades": unidades, "unidade": "caps_ad" if "caps_ad" in unidades else unidades[0],
            "competencia": acoes.monta_competencia(ano, mes)}


def _base_cnes(cnes, pasta=PASTA_CNES):
    bases = sorted(pasta.glob(f"{cnes}_*.json"))
    if not bases:
        return None
    competencia = bases[-1].stem.split("_", 1)[1]
    return f"{competencia[4:]}/{competencia[:4]}"


def lista_arquivos(pasta):
    """Arquivos de exportação e relatórios que os acompanham, com a data em que foram gravados."""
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


def estado(unidade, competencia, raiz=acoes.RAIZ):
    confere_pedido(unidade, competencia)
    cfg = carrega_config(unidade)
    return {"unidade": {"nome": cfg.get("nome_exibicao") or unidade, "cnes": cfg["cnes"]},
            "arquivos": lista_arquivos(acoes.pasta_saida(unidade, str(competencia), raiz)),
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
    """Devolve (relatório, arquivo, contagem, versão do BDSIA) de um sistema, com conexão própria."""
    cfg = carrega_config(unidade)
    correcoes = Correcoes.da_unidade(cfg["cnes"], competencia)
    conn = conecta()
    try:
        rel, arquivo, contagem = EXECUTA[sistema](cfg, competencia, validar_apenas, pasta, conn, correcoes=correcoes)
    finally:
        conn.close()
    if guarda is not None:
        guarda.recebe(unidade, competencia, sistema, correcoes)
    return rel, arquivo, dict(contagem), cfg["raas"].get("versao_bdsia")


def processa(unidade, competencia, validar_apenas, raiz=acoes.RAIZ, conecta=conecta_somente_leitura, nomes=acoes.nomes_dos_pacientes,
             guarda=None):
    """Busca no PEC e confere (validar_apenas) ou gera os arquivos. Uma falha num sistema não para o outro.

    As correções de glosa do mês entram sempre. `guarda` recebe o que veio do PEC, para a aba Glosas.
    """
    competencia = str(competencia)
    confere_pedido(unidade, competencia)
    pasta = acoes.pasta_saida(unidade, competencia, raiz)
    resultado = {"sistemas": {}, "bdsia": None, "sigtap": None}
    for sistema in acoes.SISTEMAS:
        try:
            rel, arquivo, contagem, bdsia = _roda(sistema, unidade, competencia, validar_apenas, pasta, conecta, guarda)
        except ERROS_SEGUROS as e:
            resultado["sistemas"][sistema] = {"falha": str(e)}
            continue
        except Exception:  # noqa: BLE001 - o texto pode trazer dado de paciente
            resultado["sistemas"][sistema] = {"falha": acoes.AVISO_FALHA}
            continue
        ids = sorted({o[1][len(PREFIXO_PACIENTE):] for o in rel.ocorrencias if o[1].startswith(PREFIXO_PACIENTE)})
        resultado["sistemas"][sistema] = {"falha": None, "contagem": contagem, "arquivo": arquivo.name if arquivo else None,
                                          "ocorrencias": _ocorrencias(rel, nomes(ids) if ids else {})}
        resultado["sigtap"] = contagem.get("sigtap_competencia") or resultado["sigtap"]
        if sistema == "raas" and bdsia and bdsia != "auto":
            resultado["bdsia"] = str(bdsia).upper()
    resultado.update(estado(unidade, competencia, raiz))
    return resultado
