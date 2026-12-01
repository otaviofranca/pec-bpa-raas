"""Mostra, só com códigos e contagens, onde o PEC grava os procedimentos de um mês (somente leitura).

Uso: python -m pec_bpa_raas diagnostico --unidade caps_ad --competencia 202610
Ver docs/operacao/verificar_banco_real.md para interpretar o resultado.
"""
import argparse
import sys

from pec_bpa_raas.core.banco import ErroBanco, conecta_somente_leitura, consulta, limites_competencia
from pec_bpa_raas.core.config import ErroConfig, carrega_config
from pec_bpa_raas.core.validadores import competencia_valida


def main(argv=None, prog=None):
    ap = argparse.ArgumentParser(prog=prog, description="Onde o PEC grava os procedimentos do mês")
    ap.add_argument("--unidade", required=True, help="nome da configuração em config/, por exemplo caps_ad")
    ap.add_argument("--competencia", required=True, help="mês fechado, AAAAMM")
    args = ap.parse_args(argv)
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
    for linha in linhas:
        repetidas = "" if linha["tambem_na_ficha"] is None else linha["tambem_na_ficha"]
        print(f"{linha['fonte']:<24} {str(linha['procedimento'] or ''):<14} {linha['quantidade']:>10} {repetidas:>16}")
    if not linhas:
        print("Nenhum procedimento nas três fontes neste mês.")


if __name__ == "__main__":
    main()
