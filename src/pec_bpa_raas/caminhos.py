"""Caminhos do projeto, definidos num lugar só.

Recursos do código (consultas SQL, layouts e páginas da tela) ficam dentro do pacote.
Configuração, dados e saída ficam na raiz do repositório, de onde o sistema roda:
o pacote é instalado em modo editável (pip install -e .), nunca copiado para outro lugar.
"""
import pathlib

PACOTE = pathlib.Path(__file__).resolve().parent
RAIZ = PACOTE.parents[1]  # src/pec_bpa_raas -> raiz do repositório

# Recursos do pacote (versionados, sem dado pessoal)
PASTA_SQL = PACOTE / "sql"
PASTA_LAYOUTS = PACOTE / "layouts"
PASTA_WEB = PACOTE / "interface" / "web"

# Configuração por unidade e conexão com o banco
PASTA_CONFIG = RAIZ / "config"
ARQUIVO_ENV = RAIZ / ".env"  # fora do Git

# Dados de apoio
PASTA_DADOS = RAIZ / "dados"
PASTA_SIGTAP = PASTA_DADOS / "sigtap"  # tabela pública, versionada
ARQUIVO_BDSIA = PASTA_DADOS / "bdsia.json"  # lista pública, versionada
PASTA_CNES = PASTA_DADOS / "cnes"  # CNS de profissionais: fora do Git
PASTA_COMPLEMENTOS = PASTA_DADOS / "complementos"  # glosas e documentos digitados: fora do Git

# Arquivos gerados (dados de pacientes): fora do Git
PASTA_SAIDA = RAIZ / "saida"


def pasta_saida(unidade, competencia, raiz=RAIZ):
    """saida/<unidade>/<competência>/, onde ficam os arquivos e relatórios do mês."""
    return pathlib.Path(raiz) / "saida" / unidade / str(competencia)
