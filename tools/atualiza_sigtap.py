#!/usr/bin/env python3
"""Baixa a Tabela Unificada do SIGTAP (FTP oficial do DATASUS) e gera dados/sigtap/AAAAMM.json.

Guarda, para procedimentos de BPA-C (01), BPA-I (02) e RAAS-PSI (09): instrumentos de
registro, serviço/classificação, atributos usados nas críticas, CBOs permitidos, sexo,
idade em meses, quantidade máxima e CIDs aceitos. Não há dado pessoal nesses arquivos.

Com `sigtap_automatico: true` na unidade, RAAS e BPA fazem isso sozinhos a cada execução.

Uso: python tools/atualiza_sigtap.py [--competencia 202611]
Sem --competencia, usa a mais recente publicada.
"""
import argparse
import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from core.sigtap import FTP, baixa, escolhe_arquivo, salva_tabela  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--competencia")
    args = ap.parse_args()
    nome = escolhe_arquivo(baixa(FTP).decode("latin-1"), args.competencia)
    if nome is None:
        raise SystemExit("Competência não encontrada no FTP do DATASUS")
    destino, quantidade = salva_tabela(baixa(FTP + nome), nome)
    print(f"OK: {quantidade} procedimentos em {destino.relative_to(RAIZ)} (origem: {nome})")


if __name__ == "__main__":
    main()
