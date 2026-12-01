"""Linha de comando: python -m bpa --unidade <nome> --competencia AAAAMM [--validar-apenas]."""
import argparse
import copy
import datetime as dt
import pathlib
import sys

from bpa.gerador import monta_remessa
from bpa.relexp import NOME as NOME_RELEXP, grava_relexp, monta_relexp
from core import bdsia, complementos
from core.arquivo import grava_arquivo, nome_arquivo
from core.banco import ErroBanco, conecta_somente_leitura
from core.cnes import confere_unidade
from core.config import ErroConfig, ajustes_layout, carrega_config
from core.extracao import extrai
from core.glosas import Correcoes
from core.layout import ErroLayout, carrega_layout
from core.producao import restringe_procedimentos
from core.relatorio import Relatorio
from core.sigtap import ErroSigtap, tabela_da_unidade
from core.validadores import competencia_valida

RAIZ = pathlib.Path(__file__).resolve().parent.parent
CHAVES_BPA = ("versao_sistema", "org", "instrumento_quando_ambos", "contagem_por_usuario", "carater_padrao",
              "servico_classificacao_preferida", "nacionalidade_padrao", "preenche_ine")


def ajustes_da_unidade(cfg):
    """Unidade fora da Atenção Primária (como o CAPS) não tem INE: o campo deixa de ser exigido."""
    ajustes = copy.deepcopy(ajustes_layout(cfg, "bpa") or {})
    if not cfg["bpa"]["preenche_ine"]:
        ajustes.setdefault("03", {}).setdefault("campos", {}).setdefault("prd_ine", {})["obrigatorio"] = False
    return ajustes


def valida_config_bpa(cfg):
    faltando = [c for c in CHAVES_BPA if cfg["bpa"].get(c) in (None, "")]
    if faltando:
        raise ErroConfig(f"Faltam em bpa: {', '.join(faltando)}")
    cfg["bpa"].setdefault("instrumento_por_procedimento", {})
    escolhas = [cfg["bpa"]["instrumento_quando_ambos"], *cfg["bpa"]["instrumento_por_procedimento"].values()]
    if set(escolhas) - {"C", "I"}:
        raise ErroConfig("Instrumento em bpa deve ser C ou I")


def executa(cfg, competencia, validar_apenas, pasta_saida, conn, data_geracao=None, correcoes=None):
    """Roda extração, validação e, sem erros, a gravação do PA e do RELEXP.PRN.

    As correções de glosa guardadas para o mês entram sempre. Devolve (relatório, arquivo, contagens).
    """
    competencia = str(competencia)
    valida_config_bpa(cfg)
    rel = Relatorio()
    sigtap, sigtap_usada = tabela_da_unidade(cfg, competencia, rel)
    layout = carrega_layout("bpa", ajustes_da_unidade(cfg))
    dados = extrai(conn, cfg["cnes"], competencia)
    complementos.aplica(dados, complementos.carrega(cfg["cnes"]), rel)
    restringe_procedimentos(dados, cfg.get("procedimentos_permitidos"), rel)
    confere_unidade(cfg, dados, competencia, sigtap, rel)
    correcoes = correcoes or Correcoes.da_unidade(cfg["cnes"], competencia)
    linhas, contagem = monta_remessa(dados, cfg, competencia, sigtap, layout, rel, correcoes)
    contagem["sigtap_competencia"] = sigtap_usada
    versao_bdsia = bdsia.informativa(cfg["bpa"].get("versao_bdsia"), competencia, rel)
    pasta = pathlib.Path(pasta_saida)
    rel.grava(pasta / "relatorio_bpa.txt")
    complementos.grava_pendencias(pasta / "pendencias_documento_bpa.txt", dados, rel)
    arquivo = None
    if not validar_apenas and not rel.tem_erros:
        arquivo = grava_arquivo(pasta / nome_arquivo("bpa", cfg["cnes"], competencia), linhas, rel)
        grava_relexp(pasta, monta_relexp(linhas[0], layout["01"], arquivo.name, data_geracao or dt.date.today(), versao_bdsia))
    return rel, arquivo, contagem


def main():
    ap = argparse.ArgumentParser(description="Gera o arquivo BPA (BPA-C e BPA-I) a partir do PEC")
    ap.add_argument("--unidade", required=True)
    ap.add_argument("--competencia", required=True)
    ap.add_argument("--validar-apenas", action="store_true")
    args = ap.parse_args()
    if not competencia_valida(args.competencia):
        sys.exit("Competência deve estar no formato AAAAMM")
    pasta = RAIZ / "saida" / args.unidade / args.competencia
    try:
        cfg = carrega_config(args.unidade)
        conn = conecta_somente_leitura()
        try:
            rel, arquivo, contagem = executa(cfg, args.competencia, args.validar_apenas, pasta, conn)
        finally:
            conn.close()
    except (ErroBanco, ErroConfig, ErroLayout, ErroSigtap) as e:
        sys.exit(f"Falha: {e}")
    resumo = rel.resumo()
    print(f"BPA-C: {contagem['linhas_c']} linhas ({contagem['quantidade_c']} procedimentos) | "
          f"BPA-I: {contagem['linhas_i']} linhas | SIGTAP: {contagem['sigtap_competencia']}")
    print(f"Erros: {resumo['erros']} | Avisos: {resumo['avisos']} | {resumo['por_codigo']}")
    print(f"Relatório: {pasta / 'relatorio_bpa.txt'}")
    if arquivo:
        print(f"Arquivo gerado: {arquivo}")
        print(f"Relatório de remessa: {pasta / NOME_RELEXP}")
    elif not args.validar_apenas:
        print("Arquivo NÃO gerado: há erros bloqueantes.")
    sys.exit(1 if rel.tem_erros else 0)


if __name__ == "__main__":
    main()
