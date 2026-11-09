"""Acesso somente leitura ao banco do PEC e carga das consultas em sql/.

A conexão vem só do .env (ou do ambiente). Para trocar o banco simulado pelo
real basta alterar o .env.
"""
import calendar
import os
import pathlib

RAIZ = pathlib.Path(__file__).resolve().parent.parent
PASTA_SQL = RAIZ / "sql"
OPCOES_SESSAO = "-c default_transaction_read_only=on -c statement_timeout=120000"


class ErroBanco(Exception):
    """Mensagem sem detalhes do driver, que poderiam conter valores de pacientes."""


def carrega_env(caminho=RAIZ / ".env"):
    """Lê KEY=VALOR de um .env simples, sem sobrescrever o ambiente."""
    caminho = pathlib.Path(caminho)
    if not caminho.is_file():
        return
    for linha in caminho.read_text(encoding="utf-8").splitlines():
        linha = linha.strip()
        if not linha or linha.startswith("#") or "=" not in linha:
            continue
        chave, valor = linha.split("=", 1)
        os.environ.setdefault(chave.strip(), valor.strip().strip("\"'"))


def conecta_somente_leitura():
    import psycopg

    carrega_env()
    faltando = [v for v in ("PGHOST", "PGDATABASE", "PGUSER") if not os.environ.get(v)]
    if faltando:
        raise ErroBanco(f"Variáveis ausentes no .env: {', '.join(faltando)}")
    try:
        conn = psycopg.connect(
            host=os.environ["PGHOST"], port=os.environ.get("PGPORT", "5432"),
            dbname=os.environ["PGDATABASE"], user=os.environ["PGUSER"],
            password=os.environ.get("PGPASSWORD"), options=OPCOES_SESSAO, connect_timeout=10,
        )
    except psycopg.Error as e:
        raise ErroBanco(f"Falha ao conectar ({type(e).__name__})") from None
    with conn.cursor() as cur:
        cur.execute("SHOW transaction_read_only")
        if cur.fetchone()[0] != "on":
            conn.close()
            raise ErroBanco("A sessão não ficou em modo somente leitura")
    return conn


def carrega_sql(nome):
    caminho = PASTA_SQL / f"{nome}.sql"
    if not caminho.is_file():
        raise ErroBanco(f"Consulta não encontrada: {nome}")
    return caminho.read_text(encoding="utf-8")


def consulta(conn, nome, parametros):
    """Executa sql/<nome>.sql e devolve lista de dicionários."""
    import psycopg
    from psycopg.rows import dict_row

    try:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(carrega_sql(nome), parametros)
            return cur.fetchall()
    except psycopg.Error as e:
        conn.rollback()
        raise ErroBanco(f"Falha na consulta {nome} ({type(e).__name__})") from None


def limites_competencia(competencia):
    """202610 vira (20261001, 20261031), no formato de co_dim_tempo."""
    ano, mes = int(str(competencia)[:4]), int(str(competencia)[4:])
    return ano * 10000 + mes * 100 + 1, ano * 10000 + mes * 100 + calendar.monthrange(ano, mes)[1]
