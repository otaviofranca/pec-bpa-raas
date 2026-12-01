"""Configuração por unidade (config/<unidade>.yml)."""
import pathlib
import re

import yaml

from pec_bpa_raas import caminhos
from pec_bpa_raas.core.validadores import cnes_valido

PASTA_CONFIG = caminhos.PASTA_CONFIG
LIMITES = {"orgao_responsavel": 30, "sigla": 6, "destino_nome": 40}
OBRIGATORIAS = ["unidade", "cnes", "uf_ibge", "orgao_responsavel", "sigla", "cnpj",
                "destino_nome", "destino_indicador", "bpa", "raas"]


class ErroConfig(Exception):
    pass


def valida_config(cfg):
    problemas = [f"campo ausente: {c}" for c in OBRIGATORIAS if cfg.get(c) in (None, "")]
    if problemas:
        return problemas
    if not cnes_valido(str(cfg["cnes"])):
        problemas.append("cnes deve ter 7 dígitos, entre aspas")
    if not re.fullmatch(r"\d{2}", str(cfg["uf_ibge"])):
        problemas.append("uf_ibge deve ter 2 dígitos, entre aspas")
    if not re.fullmatch(r"\d{14}", str(cfg["cnpj"])):
        problemas.append("cnpj deve ter 14 dígitos, entre aspas")
    if cfg["destino_indicador"] not in ("M", "E"):
        problemas.append("destino_indicador deve ser M ou E")
    if cfg.get("conferir_cnes") and not re.fullmatch(r"\d{6}", str(cfg.get("municipio_ibge"))):
        problemas.append("municipio_ibge deve ter 6 dígitos, entre aspas, para conferir o CNES")
    for campo, limite in LIMITES.items():
        if len(str(cfg[campo])) > limite:
            problemas.append(f"{campo} aceita no máximo {limite} caracteres")
    return problemas


def carrega_config(unidade, pasta=PASTA_CONFIG):
    caminho = pathlib.Path(pasta) / f"{unidade}.yml"
    if not caminho.is_file():
        raise ErroConfig(f"Configuração não encontrada: {caminho.name}")
    with open(caminho, encoding="utf-8") as f:
        cfg = yaml.safe_load(f) or {}
    problemas = valida_config(cfg)
    if problemas:
        raise ErroConfig("; ".join(problemas))
    return cfg


def ajustes_layout(cfg, sistema):
    """Devolve layout_overrides do sistema, para core.layout.carrega_layout."""
    return (cfg.get("layout_overrides") or {}).get(sistema)
