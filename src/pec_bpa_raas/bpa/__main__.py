"""Linha de comando: python -m pec_bpa_raas bpa --unidade <nome> --competencia AAAAMM [--validar-apenas]."""
import argparse
import copy
import datetime as dt
import pathlib
import sys

from pec_bpa_raas import caminhos
from pec_bpa_raas.bpa.gerador import monta_remessa
from pec_bpa_raas.bpa.relexp import NOME as NOME_RELEXP
from pec_bpa_raas.bpa.relexp import grava_relexp, monta_relexp
from pec_bpa_raas.core import bdsia, complementos
from pec_bpa_raas.core.arquivo import PASTA_ANTERIORES, grava_arquivo, nome_arquivo, retira_anteriores
from pec_bpa_raas.core.banco import ErroBanco, conecta_somente_leitura
from pec_bpa_raas.core.cnes import confere_unidade
from pec_bpa_raas.core.config import ErroConfig, ajustes_layout, carrega_config
from pec_bpa_raas.core.extracao import extrai
from pec_bpa_raas.core.glosas import Correcoes
from pec_bpa_raas.core.layout import ErroLayout, carrega_layout
from pec_bpa_raas.core.producao import restringe_procedimentos
from pec_bpa_raas.core.relatorio import Relatorio
from pec_bpa_raas.core.sigtap import ErroSigtap, tabela_da_unidade
from pec_bpa_raas.core.validadores import competencia_valida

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

    As correções de glosa guardadas para o mês entram sempre. Se a geração for bloqueada, o PA e o
    RELEXP.PRN de uma geração anterior saem da pasta do mês (core.arquivo.retira_anteriores).
    Devolve (relatório, arquivo, contagens).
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
    nome = nome_arquivo("bpa", cfg["cnes"], competencia)
    if not validar_apenas and rel.tem_erros:
        retira_anteriores(pasta, [nome, NOME_RELEXP], rel)
    rel.grava(pasta / "relatorio_bpa.txt")
    arquivo = None
    if not validar_apenas and not rel.tem_erros:
        arquivo = grava_arquivo(pasta / nome, linhas, rel)
        grava_relexp(pasta, monta_relexp(linhas[0], layout["01"], arquivo.name, data_geracao or dt.date.today(), versao_bdsia))
    return rel, arquivo, contagem


def main(argv=None, prog=None):
    ap = argparse.ArgumentParser(prog=prog, description="Valida ou gera o arquivo BPA (BPA-C e BPA-I) a partir do PEC")
    ap.add_argument("--unidade", required=True, help="nome da configuração em config/, por exemplo caps_ad")
    ap.add_argument("--competencia", required=True, help="mês da produção, AAAAMM")
    ap.add_argument("--validar-apenas", action="store_true", help="só confere e grava o relatório, sem gerar o arquivo")
    args = ap.parse_args(argv)
    if not competencia_valida(args.competencia):
        sys.exit("Competência deve estar no formato AAAAMM")
    pasta = caminhos.pasta_saida(args.unidade, args.competencia)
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
        if "ARQUIVO_ANTERIOR_RETIRADO" in resumo["por_codigo"]:
            print(f"Os arquivos da geração anterior foram movidos para {pasta / PASTA_ANTERIORES}.")
    sys.exit(1 if rel.tem_erros else 0)


if __name__ == "__main__":
    main()
