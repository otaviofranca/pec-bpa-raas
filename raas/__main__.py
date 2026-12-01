"""Linha de comando: python -m raas --unidade <nome> --competencia AAAAMM [--validar-apenas]."""
import argparse
import datetime as dt
import pathlib
import sys

from core import bdsia, complementos
from core.arquivo import grava_arquivo, nome_arquivo
from core.banco import ErroBanco, conecta_somente_leitura
from core.cnes import confere_unidade
from core.config import ErroConfig, ajustes_layout, carrega_config
from core.glosas import Correcoes
from core.layout import ErroLayout, carrega_layout
from core.producao import restringe_procedimentos
from core.relatorio import Relatorio
from core.sigtap import ErroSigtap, tabela_da_unidade
from core.validadores import competencia_valida
from core.extracao import extrai
from raas.gerador import monta_remessa
from raas.protocolo import grava_protocolo, nome_protocolo

RAIZ = pathlib.Path(__file__).resolve().parent.parent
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

    As correções de glosa guardadas para o mês entram sempre. Devolve (relatório, arquivo, contagens).
    """
    competencia = str(competencia)
    valida_config_raas(cfg)
    rel = Relatorio()
    sigtap, sigtap_usada = tabela_da_unidade(cfg, competencia, rel)
    layout = carrega_layout("raas", ajustes_layout(cfg, "raas"))
    cfg["raas"]["versao_bdsia"] = bdsia.resolve(cfg["raas"]["versao_bdsia"], competencia, rel)
    dados = extrai(conn, cfg["cnes"], competencia)
    complementos.aplica(dados, complementos.carrega(cfg["cnes"]), rel)
    restringe_procedimentos(dados, cfg.get("procedimentos_permitidos"), rel)
    confere_unidade(cfg, dados, competencia, sigtap, rel)
    correcoes = correcoes or Correcoes.da_unidade(cfg["cnes"], competencia)
    linhas, contagem = monta_remessa(dados, cfg, competencia, sigtap, layout, rel, data_geracao or dt.date.today(), correcoes)
    contagem["sigtap_competencia"] = sigtap_usada
    pasta = pathlib.Path(pasta_saida)
    rel.grava(pasta / "relatorio_raas.txt")
    complementos.grava_pendencias(pasta / "pendencias_documento_raas.txt", dados, rel)
    arquivo = None
    if not validar_apenas and not rel.tem_erros:
        arquivo = grava_arquivo(pasta / nome_arquivo("raas", cfg["cnes"], competencia), linhas, rel)
        momento = dt.datetime.combine(data_geracao or dt.date.today(), dt.datetime.now().time())
        grava_protocolo(linhas, layout, arquivo, momento)
    return rel, arquivo, contagem


def main():
    ap = argparse.ArgumentParser(description="Gera o arquivo RAAS-PSI a partir do PEC")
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
    print(f"Folhas: {contagem['folhas']} | Ações: {contagem['acoes']} | SIGTAP: {contagem['sigtap_competencia']}")
    print(f"Erros: {resumo['erros']} | Avisos: {resumo['avisos']} | {resumo['por_codigo']}")
    print(f"Relatório: {pasta / 'relatorio_raas.txt'}")
    if arquivo:
        print(f"Arquivo gerado: {arquivo}")
        print(f"Protocolo: {nome_protocolo(arquivo)}")
    elif not args.validar_apenas:
        print("Arquivo NÃO gerado: há erros bloqueantes.")
    sys.exit(1 if rel.tem_erros else 0)


if __name__ == "__main__":
    main()
