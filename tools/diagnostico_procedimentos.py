#!/usr/bin/env python3
"""Mostra, só com códigos e contagens, onde o PEC grava os procedimentos de um mês (somente leitura).

Uso: python tools/diagnostico_procedimentos.py --unidade caps_ad --competencia 202610
Ver docs/verificar_banco_real.md para interpretar o resultado.
"""
import argparse
import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from core.banco import ErroBanco, conecta_somente_leitura, consulta, limites_competencia  # noqa: E402
from core.config import ErroConfig, carrega_config  # noqa: E402
from core.validadores import competencia_valida  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description="Onde o PEC grava os procedimentos do mês")
    ap.add_argument("--unidade", required=True)
    ap.add_argument("--competencia", required=True)
    args = ap.parse_args()
    if not competencia_valida(args.competencia):
        sys.exit("Competência deve estar no formato AAAAMM")
    try:
        cfg = carrega_config(args.unidade)
        inicio, fim = limites_competencia(args.competencia)
        conn = conecta_somente_leitura()
        try:
            linhas = consulta(conn, "diagnostico_procedimentos", {"cnes": cfg["cnes"], "inicio": inicio, "fim": fim})
        finally:
            conn.close()
    except (ErroBanco, ErroConfig) as e:
        sys.exit(f"Falha: {e}")
    print(f"{'fonte':<24} {'procedimento':<14} {'quantidade':>10} {'também na ficha':>16}")
    for l in linhas:
        repetidas = "" if l["tambem_na_ficha"] is None else l["tambem_na_ficha"]
        print(f"{l['fonte']:<24} {str(l['procedimento'] or ''):<14} {l['quantidade']:>10} {repetidas:>16}")
    if not linhas:
        print("Nenhum procedimento nas três fontes neste mês.")


if __name__ == "__main__":
    main()
