"""Confere a produção com a base oficial do CNES, publicada por competência no FTP do DATASUS.

Guarda só o CNS e os CBOs dos profissionais da unidade e os seus serviços, em dados/cnes/
(fora do Git). Tudo aqui gera aviso: a base pública costuma estar um ou dois meses atrasada.
"""
import csv
import ftplib
import io
import json
import pathlib
import re
import time
import zipfile

from pec_bpa_raas import caminhos
from pec_bpa_raas.core.producao import reg_acao
from pec_bpa_raas.core.texto import so_digitos

HOST = "ftp.datasus.gov.br"
PASTA_FTP = "cnes"
PASTA = caminhos.PASTA_CNES
PADRAO = re.compile(r"BASE_DE_DADOS_CNES_(\d{6})\.ZIP", re.IGNORECASE)
ERROS_DE_ACESSO = (*ftplib.all_errors, zipfile.BadZipFile, KeyError)
TENTATIVAS = 3
ESPERAS_SEGUNDOS = (10, 30, 60, 120)  # O servidor recusa conexões de forma intermitente.


def _conecta():
    ftp = ftplib.FTP(HOST, timeout=120)
    ftp.login()
    ftp.cwd(PASTA_FTP)
    ftp.voidcmd("TYPE I")
    return ftp


class _ArquivoFtp(io.RawIOBase):
    """Lê um arquivo do FTP por posição, para buscar só as tabelas usadas (a base tem 745 MB).

    Cada reposicionamento usa uma conexão nova: o servidor derruba a sessão depois de uma
    transferência interrompida. Queda no meio da leitura retoma da mesma posição.
    """

    def __init__(self, nome, tamanho):
        super().__init__()
        self._nome, self._tamanho = nome, tamanho
        self._pos, self._ftp, self._conn, self._pos_conn = 0, None, None, None

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self._pos

    def seek(self, deslocamento, origem=io.SEEK_SET):
        base = {io.SEEK_SET: 0, io.SEEK_CUR: self._pos, io.SEEK_END: self._tamanho}[origem]
        self._pos = base + deslocamento
        return self._pos

    def _encerra(self):
        for recurso in (self._conn, self._ftp):
            if recurso:
                recurso.close()
        self._conn = self._ftp = None

    def _abre(self):
        for espera in (*ESPERAS_SEGUNDOS, None):
            self._encerra()
            try:
                self._ftp = _conecta()
                self._conn = self._ftp.transfercmd(f"RETR {self._nome}", rest=self._pos)
                self._pos_conn = self._pos
                return
            except ftplib.all_errors:
                if espera is None:
                    raise
                time.sleep(espera)

    def _recebe(self, destino):
        for tentativa in range(TENTATIVAS):
            try:
                return self._conn.recv_into(destino)
            except OSError:
                if tentativa == TENTATIVAS - 1:
                    raise
                self._abre()

    def readinto(self, destino):
        if self._pos >= self._tamanho:
            return 0
        if self._conn is None or self._pos_conn != self._pos:
            self._abre()
        lido = self._recebe(destino)
        self._pos += lido
        self._pos_conn = self._pos
        return lido

    def close(self):
        self._encerra()
        super().close()


def _linhas(zipado, tabela, filtro):
    """Percorre um CSV da base sem carregar tudo; `filtro` recebe o primeiro campo de cada linha."""
    with zipado.open(tabela) as bruto:
        texto = io.TextIOWrapper(bruto, encoding="latin-1", newline="")
        cabecalho = next(csv.reader([next(texto)], delimiter=";"))
        for linha in texto:
            if filtro(linha.split(";", 1)[0].strip('"')):
                yield dict(zip(cabecalho, next(csv.reader([linha], delimiter=";")), strict=False))  # linha curta: campos ausentes


def extrai_unidade(zipado, co_unidade, competencia):
    """Devolve {competencia, profissionais: {cns: [cbos]}, servicos: [[serviço, classificação]]}."""
    # A tabela menor vem primeiro: se o servidor estiver instável, a falha aparece logo.
    servicos = {(item["CO_SERVICO"], item["CO_CLASSIFICACAO"])
                for item in _linhas(zipado, f"rlEstabServClass{competencia}.csv", lambda c: c == co_unidade)
                if item["ST_ATIVO_SN"].strip() != "N"}  # A coluna vem em branco em quase todas as linhas.
    cbos_por_id = {}
    for linha in _linhas(zipado, f"tbCargaHorariaSus{competencia}.csv", lambda c: c == co_unidade):
        if linha["TP_SUS_NAO_SUS"] == "S":
            cbos_por_id.setdefault(linha["CO_PROFISSIONAL_SUS"], set()).add(linha["CO_CBO"])
    profissionais = {}
    for linha in _linhas(zipado, f"tbDadosProfissionalSus{competencia}.csv", lambda c: c in cbos_por_id):
        if linha["CO_CNS"]:
            profissionais[linha["CO_CNS"]] = sorted(cbos_por_id[linha["CO_PROFISSIONAL_SUS"]])
    return {"competencia": str(competencia), "profissionais": profissionais, "servicos": sorted(servicos)}


def base_mais_recente(nomes, competencia):
    """Nome da última base publicada até a competência, ou None."""
    candidatas = [n for n in nomes if PADRAO.fullmatch(n) and PADRAO.fullmatch(n).group(1) <= str(competencia)]
    return max(candidatas, key=lambda n: PADRAO.fullmatch(n).group(1), default=None)


def atualiza(cnes, co_unidade, competencia, pasta=PASTA):
    """Busca a base mais recente até a competência, se ainda não estiver salva. Devolve o caminho."""
    ftp = _conecta()
    try:
        nome = base_mais_recente([n.rsplit("/", 1)[-1] for n in ftp.nlst()], competencia)
        tamanho = ftp.size(nome) if nome else None
    finally:
        ftp.close()
    if nome is None:
        return None
    mes = PADRAO.fullmatch(nome).group(1)
    destino = pathlib.Path(pasta) / f"{cnes}_{mes}.json"
    if not destino.is_file():
        with zipfile.ZipFile(io.BufferedReader(_ArquivoFtp(nome, tamanho), 1 << 20)) as zipado:
            dados = extrai_unidade(zipado, co_unidade, mes)
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(json.dumps(dados), encoding="utf-8")
    return destino


def carrega(cnes, competencia, pasta=PASTA):
    """Base salva mais recente até a competência, ou None."""
    salvas = sorted(p for p in pathlib.Path(pasta).glob(f"{cnes}_*.json") if p.stem.split("_")[1] <= str(competencia))
    return json.loads(salvas[-1].read_text(encoding="utf-8")) if salvas else None


def confere_profissionais(dados, base, rel):
    """Um aviso por combinação de profissional e CBO, apontando a primeira ação encontrada."""
    vistos = set()
    for item in dados["acoes"] + dados["atividades"]:
        cns, cbo = so_digitos(item["cns_profissional"]), (item["cbo"] or "").strip()
        if not cns or (cns, cbo) in vistos:
            continue
        vistos.add((cns, cbo))
        if cns not in base["profissionais"]:
            rel.aviso(reg_acao(item), "cns_profissional", "CNES_PROFISSIONAL_AUSENTE")
        elif cbo and cbo not in base["profissionais"][cns]:
            rel.aviso(reg_acao(item), "cbo", "CNES_CBO_DIFERENTE")


def confere_servicos(dados, base, sigtap, rel):
    """O procedimento exige serviço e classificação que a unidade precisa ter no CNES."""
    habilitados = {tuple(s) for s in base["servicos"]}
    codigos = {(item["procedimento"] or "").strip() for item in dados["acoes"] + dados["atividades"]}
    for codigo in sorted(c for c in codigos if sigtap.get(c, {}).get("servicos")):
        if not {tuple(s) for s in sigtap[codigo]["servicos"]} & habilitados:
            rel.aviso(f"procedimento:{codigo}", "servico", "CNES_SERVICO_AUSENTE")


def confere_unidade(cfg, dados, competencia, sigtap, rel, pasta=PASTA):
    """Com `conferir_cnes: true`, confere a produção com a última base salva da unidade.

    A busca leva de 13 a 22 minutos e fica no comando `cnes` (ferramentas/atualiza_cnes.py), fora da geração.
    """
    if not cfg.get("conferir_cnes"):
        return
    base = carrega(cfg["cnes"], competencia, pasta)
    if base is None:
        rel.aviso("cnes", "base", "CNES_SEM_BASE")
        return
    confere_profissionais(dados, base, rel)
    confere_servicos(dados, base, sigtap, rel)
