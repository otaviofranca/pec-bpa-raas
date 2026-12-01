"""Busca na base oficial do CNES os profissionais e serviços da unidade (dados/cnes/, fora do Git).

Com `conferir_cnes: true` na unidade, RAAS e BPA usam a última base salva. Rode uma vez por mês;
leva de 13 a 22 minutos. Se a base da competência já estiver salva, termina na hora.
Mostra apenas contagens.

Uso: python -m pec_bpa_raas cnes --unidade caps_ad --competencia 202610
(na tela: botão "Atualizar base do CNES")
"""
import argparse
import json

from pec_bpa_raas.core.cnes import ERROS_DE_ACESSO, atualiza
from pec_bpa_raas.core.config import ErroConfig, carrega_config


def main(argv=None, prog=None):
    ap = argparse.ArgumentParser(prog=prog, description=__doc__.splitlines()[0])
    ap.add_argument("--unidade", required=True, help="nome da configuração em config/, por exemplo caps_ad")
    ap.add_argument("--competencia", required=True, help="mês de referência, AAAAMM")
    args = ap.parse_args(argv)
    try:
        cfg = carrega_config(args.unidade)
    except ErroConfig as e:
        raise SystemExit(f"Falha: {e}") from None
    try:
        caminho = atualiza(cfg["cnes"], cfg["municipio_ibge"] + cfg["cnes"], args.competencia)
    except ERROS_DE_ACESSO:
        raise SystemExit("Sem acesso à base do CNES no DATASUS: tente de novo mais tarde") from None
    if caminho is None:
        raise SystemExit("Nenhuma base do CNES publicada até essa competência")
    dados = json.loads(caminho.read_text(encoding="utf-8"))
    cbos = {c for lista in dados["profissionais"].values() for c in lista}
    print(f"OK: base {dados['competencia']} | {len(dados['profissionais'])} profissionais | "
          f"{len(cbos)} CBOs | serviços: {dados['servicos']}")


if __name__ == "__main__":
    main()
