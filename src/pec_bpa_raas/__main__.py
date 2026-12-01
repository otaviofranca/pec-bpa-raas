"""Ponto de entrada único: python -m pec_bpa_raas <comando> [opções].

Cada comando tem a própria ajuda: python -m pec_bpa_raas <comando> --help.
"""
import importlib
import sys

from pec_bpa_raas import __version__

COMANDOS = {
    "tela": ("pec_bpa_raas.interface.servidor", "Abre a tela do sistema, só neste computador"),
    "raas": ("pec_bpa_raas.raas.__main__", "Valida ou gera o arquivo RAAS-PSI (AAxxxxxx.mmm)"),
    "bpa": ("pec_bpa_raas.bpa.__main__", "Valida ou gera o arquivo BPA, com BPA-C e BPA-I (PAxxxxxx.mmm)"),
    "cnes": ("pec_bpa_raas.ferramentas.atualiza_cnes", "Atualiza a base do CNES da unidade (uma vez por mês)"),
    "sigtap": ("pec_bpa_raas.ferramentas.atualiza_sigtap", "Baixa a tabela do SIGTAP de uma competência"),
    "diagnostico": ("pec_bpa_raas.ferramentas.diagnostico_procedimentos",
                    "Mostra onde o PEC grava os procedimentos do mês (só códigos e contagens)"),
}


def ajuda():
    largura = max(map(len, COMANDOS))
    linhas = [f"PEC → BPA e RAAS {__version__}", "", "Uso: python -m pec_bpa_raas <comando> [opções]", "", "Comandos:"]
    linhas += [f"  {nome:<{largura}}  {descricao}" for nome, (_, descricao) in COMANDOS.items()]
    linhas += ["", "Ajuda de um comando: python -m pec_bpa_raas <comando> --help"]
    return "\n".join(linhas)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else list(argv)
    if not argv or argv[0] in ("-h", "--help"):
        print(ajuda())
        return 0
    if argv[0] in ("-V", "--version"):
        print(__version__)
        return 0
    if argv[0] not in COMANDOS:
        print(f"Comando desconhecido: {argv[0]}\n\n{ajuda()}", file=sys.stderr)
        return 2
    modulo = importlib.import_module(COMANDOS[argv[0]][0])
    return modulo.main(argv[1:], prog=f"python -m pec_bpa_raas {argv[0]}")


if __name__ == "__main__":
    sys.exit(main())
