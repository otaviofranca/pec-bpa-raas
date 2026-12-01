#!/usr/bin/env python3
"""Inspeciona a ESTRUTURA do banco do PEC (somente leitura).

Consulta apenas o catálogo do PostgreSQL (information_schema) e, se existirem,
as colunas de versão do PEC listadas em FONTES_VERSAO. Nenhum dado de paciente
é lido.

Conexão: variáveis PGHOST, PGPORT, PGDATABASE, PGUSER e PGPASSWORD, vindas do
ambiente ou de um arquivo .env na raiz do projeto (o ambiente tem prioridade).
Use um usuário só de leitura, de preferência contra uma cópia/réplica.

Requer psycopg (versão 3) ou psycopg2:
    pip install "psycopg[binary]"

Uso:
    python tools/inspeciona_banco.py [--schema public] [--saida inspecao_banco.txt]

Saída: arquivo UTF-8 (fora do Git) com uma linha por coluna:
    COLUNA <tab> tabela <tab> posição <tab> coluna <tab> tipo <tab> aceita_nulo
"""
import argparse
import os
import pathlib
import sys

OPCOES_SESSAO = "-c default_transaction_read_only=on -c statement_timeout=30000"

# (tabela, coluna, SQL). Nenhuma delas guarda dado pessoal. Identificadores vêm
# só desta lista fixa, nunca de entrada externa.
FONTES_VERSAO = [
    # Últimas migrações aplicadas: o caminho/etiqueta costuma indicar a versão.
    ("tb_migracao_estrutura", "no_arquivo_migracao",
     "SELECT no_arquivo_migracao, no_etiqueta FROM {t} ORDER BY nu_ordem_execucao DESC LIMIT 5"),
    ("tb_envio_rnds", "nu_versao_pec",
     "SELECT nu_versao_pec, COUNT(*) FROM {t} GROUP BY 1 ORDER BY 1 DESC LIMIT 5"),
]

SQL_TABELAS = """
SELECT table_name
FROM information_schema.tables
WHERE table_schema = %s AND table_type = 'BASE TABLE' AND table_name LIKE %s
ORDER BY table_name
"""

SQL_COLUNAS = """
SELECT table_name, ordinal_position, column_name, data_type,
       character_maximum_length, is_nullable
FROM information_schema.columns
WHERE table_schema = %s AND table_name LIKE %s
ORDER BY table_name, ordinal_position
"""

SQL_EXISTE_COLUNA = """
SELECT 1 FROM information_schema.columns
WHERE table_schema = %s AND table_name = %s AND column_name = %s
"""


def carrega_env(caminho):
    """Lê KEY=VALOR de um .env simples, sem sobrescrever o ambiente."""
    if not caminho.is_file():
        return
    for linha in caminho.read_text(encoding="utf-8").splitlines():
        linha = linha.strip()
        if not linha or linha.startswith("#") or "=" not in linha:
            continue
        chave, valor = linha.split("=", 1)
        os.environ.setdefault(chave.strip(), valor.strip().strip("\"'"))


def importa_driver():
    try:
        import psycopg
        return psycopg
    except ImportError:
        pass
    try:
        import psycopg2
        return psycopg2
    except ImportError:
        sys.exit('Instale o driver: pip install "psycopg[binary]"')


def conecta(driver):
    faltando = [v for v in ("PGHOST", "PGDATABASE", "PGUSER") if not os.environ.get(v)]
    if faltando:
        sys.exit(f"Variáveis ausentes (ambiente ou .env): {', '.join(faltando)}")
    return driver.connect(
        host=os.environ["PGHOST"],
        port=os.environ.get("PGPORT", "5432"),
        dbname=os.environ["PGDATABASE"],
        user=os.environ["PGUSER"],
        password=os.environ.get("PGPASSWORD"),
        options=OPCOES_SESSAO,
        connect_timeout=10,
    )


def confirma_somente_leitura(cur):
    cur.execute("SHOW transaction_read_only")
    if cur.fetchone()[0] != "on":
        sys.exit("A sessão não ficou em modo somente leitura. Abortado.")


def tipo_legivel(data_type, tamanho):
    return f"{data_type}({tamanho})" if tamanho else data_type


def grupo(nome):
    for prefixo in ("tb_fat_", "tb_dim_", "tb_cds_"):
        if nome.startswith(prefixo):
            return prefixo + "*"
    return "tb_* (demais)"


def versoes_pec(cur, schema):
    achados = []
    for tabela, coluna, sql in FONTES_VERSAO:
        cur.execute(SQL_EXISTE_COLUNA, (schema, tabela, coluna))
        if not cur.fetchone():
            achados.append(f"{tabela}.{coluna}: não existe")
            continue
        cur.execute(sql.format(t=f'"{schema}"."{tabela}"'))
        linhas = cur.fetchall()
        valores = "; ".join(" | ".join(str(c) for c in linha) for linha in linhas) or "sem registros"
        achados.append(f"{tabela}.{coluna}: {valores}")
    return achados


def inspeciona(cur, schema):
    padrao = "tb\\_%"
    saida = []
    cur.execute("SHOW server_version")
    saida.append(f"# PostgreSQL: {cur.fetchone()[0]}")
    for item in versoes_pec(cur, schema):
        saida.append(f"# versao_pec {item}")

    cur.execute(SQL_TABELAS, (schema, padrao))
    tabelas = [linha[0] for linha in cur.fetchall()]
    contagem = {}
    for t in tabelas:
        contagem[grupo(t)] = contagem.get(grupo(t), 0) + 1
    saida.append(f"# tabelas_tb: {len(tabelas)} {contagem}")
    saida.append("# (information_schema só lista o que este usuário tem permissão de ver)")
    saida += [f"TABELA\t{t}" for t in tabelas]

    cur.execute(SQL_COLUNAS, (schema, padrao))
    colunas = cur.fetchall()
    saida.append(f"# colunas: {len(colunas)}")
    for tab, pos, col, tipo, tam, nulo in colunas:
        saida.append(f"COLUNA\t{tab}\t{pos}\t{col}\t{tipo_legivel(tipo, tam)}\t{nulo}")
    return saida


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--schema", default="public")
    ap.add_argument("--saida", default="inspecao_banco.txt")
    args = ap.parse_args()

    carrega_env(pathlib.Path(__file__).resolve().parent.parent / ".env")
    driver = importa_driver()
    try:
        conn = conecta(driver)
    except driver.Error as e:
        sys.exit(f"Falha ao conectar ({type(e).__name__}). Confira host, porta, usuário e senha.")
    try:
        cur = conn.cursor()
        confirma_somente_leitura(cur)
        linhas = inspeciona(cur, args.schema)
        conn.rollback()
    except driver.Error as e:
        sys.exit(f"Falha na consulta ({type(e).__name__}).")
    finally:
        conn.close()

    pathlib.Path(args.saida).write_text("\n".join(linhas) + "\n", encoding="utf-8")
    n_tab = sum(1 for linha in linhas if linha.startswith("TABELA"))
    n_col = sum(1 for linha in linhas if linha.startswith("COLUNA"))
    print(f"OK: {n_tab} tabelas, {n_col} colunas gravadas em {args.saida}")


if __name__ == "__main__":
    main()
