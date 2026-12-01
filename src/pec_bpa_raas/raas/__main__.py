"""Linha de comando: python -m pec_bpa_raas raas --unidade <nome> --competencia AAAAMM [--validar-apenas]."""
import argparse
import datetime as dt
import pathlib
import sys

from pec_bpa_raas import caminhos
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
from pec_bpa_raas.raas.gerador import monta_remessa
from pec_bpa_raas.raas.protocolo import grava_protocolo, nome_protocolo

CHAVES_RAAS = ("versao_sistema", "versao_bdsia", "org_linha_15", "org_linha_16", "origem_padrao",
               "motivo_saida_por_destino", "classificacao_preferida",
               "local_atividade_coletiva", "siglas_equipe_esf", "nacionalidade_padrao")


def valida_config_raas(cfg):
    faltando = [c for c in CHAVES_RAAS if cfg["raas"].get(c) in (None, "")]
    if faltando:
        raise ErroConfig(f"Faltam em raas: {', '.join(faltando)}")
    if not (cfg["raas"].get("local_padrao") or cfg["raas"].get("local_por_descricao")):
        raise ErroConfig("Defina local_padrao ou local_por_descricao em raas")


def executa(cfg, competencia, validar_apenas, pasta_saida, conn, data_geracao=None, correcoes=None):
    """Roda extração, validação e, sem erros, a gravação do arquivo e do protocolo.

    As correções de glosa guardadas para o mês entram sempre. Se a geração for bloqueada, o arquivo e o
    protocolo de uma geração anterior saem da pasta do mês (core.arquivo.retira_anteriores).
    `cfg` não é alterado: a versão do BDSIA usada volta em contagens["versao_bdsia"].
    Devolve (relatório, arquivo, contagens).
    """
    competencia = str(competencia)
    valida_config_raas(cfg)
    rel = Relatorio()
    sigtap, sigtap_usada = tabela_da_unidade(cfg, competencia, rel)
    layout = carrega_layout("raas", ajustes_layout(cfg, "raas"))
    versao_bdsia = bdsia.resolve(cfg["raas"]["versao_bdsia"], competencia, rel)
    cfg = {**cfg, "raas": {**cfg["raas"], "versao_bdsia": versao_bdsia}}
    dados = extrai(conn, cfg["cnes"], competencia)
    complementos.aplica(dados, complementos.carrega(cfg["cnes"]), rel)
    restringe_procedimentos(dados, cfg.get("procedimentos_permitidos"), rel)
    confere_unidade(cfg, dados, competencia, sigtap, rel)
    correcoes = correcoes or Correcoes.da_unidade(cfg["cnes"], competencia)
    linhas, contagem = monta_remessa(dados, cfg, competencia, sigtap, layout, rel, data_geracao or dt.date.today(), correcoes)
    contagem["sigtap_competencia"] = sigtap_usada
    contagem["versao_bdsia"] = versao_bdsia
    pasta = pathlib.Path(pasta_saida)
    nome = nome_arquivo("raas", cfg["cnes"], competencia)
    if not validar_apenas and rel.tem_erros:
        retira_anteriores(pasta, [nome, nome_protocolo(nome).name], rel)
    rel.grava(pasta / "relatorio_raas.txt")
    arquivo = None
    if not validar_apenas and not rel.tem_erros:
        arquivo = grava_arquivo(pasta / nome, linhas, rel)
        momento = dt.datetime.combine(data_geracao or dt.date.today(), dt.datetime.now().time())
        grava_protocolo(linhas, layout, arquivo, momento)
    return rel, arquivo, contagem


def main(argv=None, prog=None):
    ap = argparse.ArgumentParser(prog=prog, description="Valida ou gera o arquivo RAAS-PSI a partir do PEC")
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
    print(f"Folhas: {contagem['folhas']} | Ações: {contagem['acoes']} | SIGTAP: {contagem['sigtap_competencia']}")
    print(f"Erros: {resumo['erros']} | Avisos: {resumo['avisos']} | {resumo['por_codigo']}")
    print(f"Relatório: {pasta / 'relatorio_raas.txt'}")
    if arquivo:
        print(f"Arquivo gerado: {arquivo}")
        print(f"Protocolo: {nome_protocolo(arquivo)}")
    elif not args.validar_apenas:
        print("Arquivo NÃO gerado: há erros bloqueantes.")
        if "ARQUIVO_ANTERIOR_RETIRADO" in resumo["por_codigo"]:
            print(f"Os arquivos da geração anterior foram movidos para {pasta / PASTA_ANTERIORES}.")
    sys.exit(1 if rel.tem_erros else 0)


if __name__ == "__main__":
    main()
