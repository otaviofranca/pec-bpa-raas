#!/usr/bin/env python3
"""Confere se o que vai para o Git tem dado pessoal ou segredo (LGPD). Nunca mostra o valor encontrado.

Bloqueia:
- caminhos que nunca vão para o Git: .env, referencia_real/, saida/, entrada/, dados/cnes/, dados/complementos/;
- arquivos de produção e relatórios dos sistemas oficiais (extensão de mês, .PRN, .csv, bancos do BPA-Mag/RAAS3);
- números com dígito verificador válido de CPF ou CNS, exceto os prefixos fictícios usados nos testes
  (CPF 000000…, CNS 7000000000…);
- chaves e senhas com formato conhecido (token do GitHub, chave privada, URL de banco com senha).

Uso:
    python tools/verifica_seguranca.py           # o que está preparado para o commit (gancho .githooks/pre-commit)
    python tools/verifica_seguranca.py --todos   # todos os arquivos versionados (CI e conferência antes do push)

Sai com código 1 se achar algo e mostra só arquivo, linha e tipo do achado. Linha com número fictício
fora dos prefixos pode ser liberada com o comentário "lgpd: ficticio" na própria linha.
"""
import argparse
import pathlib
import re
import subprocess
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
# Funciona com qualquer Python 3.11+, mesmo fora do .venv (o gancho do Git pode usar o Python do sistema).
sys.path.insert(0, str(RAIZ / "src"))

from pec_bpa_raas.core.validadores import cns_valido, cpf_valido  # noqa: E402

MESES = "JAN|FEV|MAR|ABR|MAI|JUN|JUL|AGO|SET|OUT|NOV|DEZ"
CAMINHOS_PROIBIDOS = [
    (r"(^|/)\.env$", "segredo (.env)"),
    (r"(^|/)\.env\.(?!example$)[^/]+$", "segredo (.env.*)"),
    (r"^referencia_real/", "arquivo de produção real"),
    (r"^saida/", "saída gerada, com dados de pacientes"),
    (r"^entrada/", "arquivo de entrada com dados reais"),
    (r"^dados/cnes/", "base do CNES, com CNS de profissionais"),
    (r"^dados/complementos/", "glosas e documentos digitados"),
    (rf"\.({MESES})$", "arquivo de produção do BPA ou da RAAS"),
    (r"\.prn$", "relatório impresso dos sistemas oficiais"),
    (r"\.(csv|xps)$", "planilha ou impressão, pode ter dados pessoais"),
    (r"\.(fdb|gdb|gbk|fbk)$", "banco do BPA-Mag ou do RAAS3"),
    (r"(^|/)inspecao_banco[^/]*\.txt$", "estrutura do banco real"),
]
SEM_LEITURA = {".pdf", ".png", ".jpg", ".jpeg", ".gif", ".ico", ".zip", ".gz", ".exe"}
PREFIXO_CPF_FICTICIO, PREFIXO_CNS_FICTICIO = "000000", "7000000000"
LIBERADO = "lgpd: ficticio"
CPF = re.compile(r"(?<![\d.])\d{3}\.?\d{3}\.?\d{3}-?\d{2}(?![\d-])")
CNS = re.compile(r"(?<!\d)\d{3} ?\d{4} ?\d{4} ?\d{4}(?!\d)")
SEGREDOS = [
    (re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}"), "token do GitHub"),
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "chave privada"),
    (re.compile(r"postgres(?:ql)?://[^\s:/@]+:[^\s@/]+@"), "URL de banco com senha"),
]


def caminho_proibido(caminho):
    """Motivo pelo qual o caminho não pode ir para o Git, ou None."""
    caminho = caminho.replace("\\", "/")
    for padrao, motivo in CAMINHOS_PROIBIDOS:
        if re.search(padrao, caminho, re.IGNORECASE):
            return motivo
    return None


def _documento(bruto):
    digitos = re.sub(r"\D", "", bruto)
    if len(digitos) == 11 and cpf_valido(digitos) and not digitos.startswith(PREFIXO_CPF_FICTICIO):
        return "possível CPF"
    if len(digitos) == 15 and cns_valido(digitos) and not digitos.startswith(PREFIXO_CNS_FICTICIO):
        return "possível CNS"
    return None


def achados_no_texto(texto):
    """Lista (número da linha, tipo). O valor encontrado nunca sai daqui."""
    achados = []
    for numero, linha in enumerate(texto.splitlines(), start=1):
        if LIBERADO in linha:
            continue
        tipos = {_documento(m.group()) for m in CPF.finditer(linha)} | {_documento(m.group()) for m in CNS.finditer(linha)}
        tipos |= {motivo for padrao, motivo in SEGREDOS if padrao.search(linha)}
        achados += [(numero, tipo) for tipo in sorted(tipos - {None})]
    return achados


def _git(*argumentos):
    return subprocess.run(["git", *argumentos], cwd=RAIZ, capture_output=True, check=True).stdout


def arquivos(todos):
    """Com --todos: versionados e novos ainda não ignorados (o que um `git add -A` levaria)."""
    if todos:
        saida = _git("ls-files", "-z", "--cached", "--others", "--exclude-standard")
        return sorted({c for c in saida.decode("utf-8").split("\0") if c and (RAIZ / c).is_file()})
    saida = _git("diff", "--cached", "--name-only", "-z", "--diff-filter=ACMR")
    return [c for c in saida.decode("utf-8").split("\0") if c]


def conteudo(caminho, todos):
    """Versão preparada para o commit (índice) ou, com --todos, a do disco."""
    return (RAIZ / caminho).read_bytes() if todos else _git("show", f":{caminho}")


def confere(caminhos, ler):
    problemas = []
    for caminho in caminhos:
        motivo = caminho_proibido(caminho)
        if motivo:
            problemas.append(f"{caminho}: {motivo}")
            continue
        if pathlib.PurePath(caminho).suffix.lower() in SEM_LEITURA:
            continue
        try:
            dados = ler(caminho)
        except (OSError, subprocess.CalledProcessError):
            continue  # removido do disco depois de versionado
        if b"\0" in dados:
            continue  # binário
        problemas += [f"{caminho}:{n}: {tipo}" for n, tipo in achados_no_texto(dados.decode("utf-8", errors="replace"))]
    return problemas


def main(argv=None):
    ap = argparse.ArgumentParser(description="Confere dados pessoais e segredos antes de ir para o Git")
    ap.add_argument("--todos", action="store_true", help="todos os arquivos versionados, não só os preparados")
    args = ap.parse_args(argv)
    caminhos = arquivos(args.todos)
    problemas = confere(caminhos, lambda c: conteudo(c, args.todos))
    if not problemas:
        print(f"Segurança: {len(caminhos)} arquivo(s) conferido(s), nada encontrado.")
        return 0
    print("BLOQUEADO (LGPD): possível dado pessoal ou segredo. Os valores não são mostrados.", file=sys.stderr)
    for problema in problemas:
        print(f"  {problema}", file=sys.stderr)
    print("Tire do commit com: git restore --staged <arquivo>. Veja SECURITY.md.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
