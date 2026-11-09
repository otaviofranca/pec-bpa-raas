#!/usr/bin/env python3
"""Busca na base oficial do CNES os profissionais e serviços da unidade (dados/cnes/, fora do Git).

Com `conferir_cnes: true` na unidade, RAAS e BPA usam a última base salva. Rode uma vez por mês;
leva cerca de 15 minutos. Se a base da competência já estiver salva, termina na hora.
Mostra apenas contagens.

Uso: python tools/atualiza_cnes.py --unidade caps_ad --competencia 202610
"""
import argparse
import json
import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from core.cnes import ERROS_DE_ACESSO, atualiza  # noqa: E402
from core.config import carrega_config  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--unidade", required=True)
    ap.add_argument("--competencia", required=True)
    args = ap.parse_args()
    cfg = carrega_config(args.unidade)
    try:
        caminho = atualiza(cfg["cnes"], cfg["municipio_ibge"] + cfg["cnes"], args.competencia)
    except ERROS_DE_ACESSO:
        raise SystemExit("Sem acesso à base do CNES no DATASUS: tente de novo mais tarde")
    if caminho is None:
        raise SystemExit("Nenhuma base do CNES publicada até essa competência")
    dados = json.loads(caminho.read_text(encoding="utf-8"))
    cbos = {c for lista in dados["profissionais"].values() for c in lista}
    print(f"OK: base {dados['competencia']} | {len(dados['profissionais'])} profissionais | "
          f"{len(cbos)} CBOs | serviços: {dados['servicos']}")


if __name__ == "__main__":
    main()
