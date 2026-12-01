"""Baixa a Tabela Unificada do SIGTAP (FTP oficial do DATASUS) e gera dados/sigtap/AAAAMM.json.

Guarda, para procedimentos de BPA-C (01), BPA-I (02) e RAAS-PSI (09): instrumentos de
registro, serviço/classificação, atributos usados nas críticas, CBOs permitidos, sexo,
idade em meses, quantidade máxima e CIDs aceitos. Não há dado pessoal nesses arquivos.

Com `sigtap_automatico: true` na unidade, RAAS e BPA fazem isso sozinhos a cada execução.

Uso: python -m pec_bpa_raas sigtap [--competencia 202611]
Sem --competencia, usa a mais recente publicada.
"""
import argparse

from pec_bpa_raas import caminhos
from pec_bpa_raas.core.sigtap import FTP, baixa, escolhe_arquivo, salva_tabela


def main(argv=None, prog=None):
    ap = argparse.ArgumentParser(prog=prog, description=__doc__.splitlines()[0])
    ap.add_argument("--competencia", help="AAAAMM; sem ela, a mais recente publicada")
    args = ap.parse_args(argv)
    nome = escolhe_arquivo(baixa(FTP).decode("latin-1"), args.competencia)
    if nome is None:
        raise SystemExit("Competência não encontrada no FTP do DATASUS")
    destino, quantidade = salva_tabela(baixa(FTP + nome), nome)
    print(f"OK: {quantidade} procedimentos em {destino.relative_to(caminhos.RAIZ)} (origem: {nome})")


if __name__ == "__main__":
    main()
