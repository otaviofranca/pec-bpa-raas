#!/usr/bin/env python3
"""
Gerador do arquivo de importação RAAS-PSI (SIA/SUS) a partir de CSVs.

Layout: "RAAS - SIA - layout" (DATASUS), atualizado em AGOSTO/2026.
  linha 01 = cabeçalho
  linha 15 = dados do paciente (uma por paciente/folha)
  linha 16 = ações/procedimentos (uma por ação)

Uso:
  python gerar_raas.py --config config.json --pacientes pacientes.csv \
                       --acoes acoes.csv --saida RAAS_202610.txt

Importante: valide o arquivo gerado no aplicativo RAAS (menu Importar +
botão de Pendências) ANTES de enviar ao SIA. Este script não substitui
a crítica oficial do DATASUS.
"""
import argparse
import csv
import json
import re
import sys
import unicodedata
from datetime import date, datetime
from pathlib import Path

CRLF = "\r\n"

# ---------------------------------------------------------------------------
# Especificação dos layouts: (nome, inicio, fim)  -- posições do PDF (1-based)
# O campo de fim de linha (CR+LF) é tratado à parte.
# ---------------------------------------------------------------------------
SPEC_PACIENTE = [
    ("codlinha", 1, 2), ("coduf", 3, 4), ("cmp", 5, 10), ("codcnes", 11, 17),
    ("cnspct", 18, 32), ("dtiinval", 33, 40), ("dtfimval", 41, 48),
    ("nomepcnte", 49, 78), ("npront", 79, 88), ("nomemae", 89, 118),
    ("logpcnte", 119, 148), ("numpcnte", 149, 153), ("cplpcnte", 154, 163),
    ("ceppcnte", 164, 171), ("munpcnte", 172, 178), ("datanascim", 179, 186),
    ("sexopcnte", 187, 187), ("raca", 188, 189), ("nomeresp", 190, 219),
    ("nascpcnte", 220, 222), ("etnia", 223, 226), ("telefone", 227, 237),
    ("celular", 238, 248), ("motsaida", 249, 250), ("dtobitoalta", 251, 258),
    ("cidp", 259, 262), ("cids1", 263, 266), ("cids2", 267, 270),
    ("cids3", 271, 274), ("cidca", 275, 278), ("carate", 279, 280),
    ("origempcn", 281, 282), ("cobertura_esf", 283, 283),
    ("cnes_esd", 284, 290), ("total_acoes", 291, 295),
    ("dest_paciente", 296, 297), ("org", 298, 300), ("situacao_rua", 301, 301),
    ("usu_droga", 302, 302), ("usu_tipo_droga", 303, 305),
    ("autorizacao", 306, 318), ("bairro", 319, 348),
    ("cod_logradouro", 349, 351), ("email", 352, 391), ("cpfpct", 392, 402),
    ("pct_sem_cpf_rgc", 403, 403), ("filler", 404, 407),
]
TAM_PACIENTE = 409  # com CR+LF (posições 408-409)

SPEC_ACAO = [
    ("codlinha", 1, 2), ("coduf", 3, 4), ("cmp", 5, 10), ("codcnes", 11, 17),
    ("cnspct", 18, 32), ("dtiinval", 33, 40), ("acao", 41, 50),
    ("cbo", 51, 56), ("cns", 57, 71), ("dtexec", 72, 79), ("srv", 80, 82),
    ("class", 83, 85), ("qtd", 86, 91), ("org", 92, 94),
    ("local_realizacao", 95, 95), ("cpfpct", 96, 106), ("filler", 107, 110),
]
TAM_ACAO = 112  # com CR+LF (posições 111-112)

SPEC_HEADER = [
    ("codlinha", 1, 2), ("hdr", 3, 7), ("mvm", 8, 13), ("lin", 14, 19),
    ("smt_vrf", 20, 23), ("rsp", 24, 53), ("sgl", 54, 59), ("cgccpf", 60, 73),
    ("dst", 74, 113), ("dst_in", 114, 114), ("dtger", 115, 122),
    ("versao", 123, 127), ("filler", 128, 137), ("bdversao", 138, 144),
]
# O PDF descreve o "fim" do cabeçalho como posições 145-159 (15 posições).
# Preenchemos 145-157 com brancos e colocamos CR+LF em 158-159, totalizando 159.
TAM_HEADER = 159

# Campos numéricos (alinhados à direita com zeros). Os demais são CHAR
# (alinhados à esquerda com brancos).
NUMERICOS_PACIENTE = {"codlinha", "coduf", "codcnes", "npront", "cnes_esd",
                      "total_acoes"}
NUMERICOS_ACAO = {"codlinha", "coduf", "codcnes", "acao", "qtd"}


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------
def ascii_maiusc(texto):
    """Remove acentos e passa para maiúsculas (o SIA trabalha em ASCII)."""
    texto = unicodedata.normalize("NFKD", str(texto or ""))
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    texto = re.sub(r"[^\x20-\x7E]", " ", texto)
    return texto.upper().strip()


def so_digitos(texto):
    return re.sub(r"\D", "", str(texto or ""))


def parse_data(texto):
    """Aceita AAAA-MM-DD, DD/MM/AAAA e AAAAMMDD. Devolve date ou None."""
    t = str(texto or "").strip()
    if not t:
        return None
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%Y%m%d"):
        try:
            return datetime.strptime(t, fmt).date()
        except ValueError:
            continue
    raise ValueError(f"data inválida: {t!r}")


def fmt_data(d):
    return d.strftime("%Y%m%d") if d else ""


def cns_valido(cns):
    cns = so_digitos(cns)
    if len(cns) != 15:
        return False
    if cns[0] in "12":
        pis = cns[:11]
        soma = sum(int(pis[i]) * (15 - i) for i in range(11))
        dv = 11 - (soma % 11)
        if dv == 11:
            dv = 0
        if dv == 10:
            soma += 2
            dv = 11 - (soma % 11)
            return cns == pis + "001" + str(dv)
        return cns == pis + "000" + str(dv)
    if cns[0] in "789":
        return sum(int(cns[i]) * (15 - i) for i in range(15)) % 11 == 0
    return False


def cpf_valido(cpf):
    cpf = so_digitos(cpf)
    if len(cpf) != 11 or len(set(cpf)) == 1:
        return False
    for n in (9, 10):
        soma = sum(int(cpf[i]) * (n + 1 - i) for i in range(n))
        dv = (soma * 10 % 11) % 10
        if dv != int(cpf[n]):
            return False
    return True


def dv_ibge(cod6):
    """Dígito verificador do código IBGE de município (6 dígitos -> 7º dígito).
    Pesos 1,2,1,2,1,2; produtos > 9 têm os algarismos somados."""
    soma = 0
    for i, ch in enumerate(cod6):
        p = int(ch) * (1 if i % 2 == 0 else 2)
        soma += p - 9 if p > 9 else p
    return str((10 - soma % 10) % 10)


def cid_normaliza(cid):
    """Aceita A00, A00.1, a001 -> 'A001' (sem ponto)."""
    c = ascii_maiusc(cid).replace(".", "")
    return c


class Relatorio:
    def __init__(self):
        self.erros = []
        self.avisos = []

    def erro(self, onde, msg):
        self.erros.append(f"ERRO   [{onde}] {msg}")

    def aviso(self, onde, msg):
        self.avisos.append(f"AVISO  [{onde}] {msg}")


def campo(valor, ini, fim, numerico=False):
    """Formata um campo de largura fixa. Valor vazio vira brancos."""
    largura = fim - ini + 1
    v = str(valor if valor is not None else "")
    if v == "":
        return " " * largura
    if numerico:
        v = so_digitos(v)
        return v.zfill(largura)[-largura:] if len(v) <= largura else v[:largura]
    return v.ljust(largura)[:largura]


def monta_linha(spec, valores, numericos, tamanho_total):
    """Monta linha de largura fixa conferindo posições contíguas."""
    partes = []
    pos_esperada = 1
    for nome, ini, fim in spec:
        assert ini == pos_esperada, f"layout quebrado em {nome}: {ini} != {pos_esperada}"
        partes.append(campo(valores.get(nome, ""), ini, fim, nome in numericos))
        pos_esperada = fim + 1
    texto = "".join(partes)
    # completa até antes do CR+LF
    texto = texto.ljust(tamanho_total - 2)
    return texto + CRLF


# ---------------------------------------------------------------------------
# Leitura e validação
# ---------------------------------------------------------------------------
OBRIG_PACIENTE = [
    "dt_ini_validade", "nome", "nome_mae", "cep", "municipio_ibge",
    "nascimento", "sexo", "raca", "nome_responsavel", "nacionalidade",
    "telefone", "motivo_saida", "cid_principal", "origem", "cobertura_esf",
    "destino", "situacao_rua", "usuario_droga", "autorizacao",
]


def le_csv(caminho):
    with open(caminho, newline="", encoding="utf-8-sig") as f:
        amostra = f.read(4096)
        f.seek(0)
        try:
            dialeto = csv.Sniffer().sniff(amostra, delimiters=";,\t")
        except csv.Error:
            dialeto = csv.excel
        leitor = csv.DictReader(f, dialect=dialeto)
        linhas = []
        for i, row in enumerate(leitor, start=2):
            row = {(k or "").strip().lower(): (v or "").strip() for k, v in row.items()}
            if any(row.values()):
                row["_linha"] = i
                linhas.append(row)
        return linhas


def valida_e_prepara_paciente(row, cfg, rel):
    onde = f"pacientes.csv linha {row['_linha']} ({row.get('id_paciente') or '?'})"
    v = {}
    for c in OBRIG_PACIENTE:
        if not row.get(c):
            rel.erro(onde, f"campo obrigatório vazio: {c}")

    # Identificação: CNS ou CPF (o layout manda zerar o outro)
    cns = so_digitos(row.get("cns"))
    cpf = so_digitos(row.get("cpf"))
    if not cns and not cpf:
        rel.erro(onde, "informe CNS ou CPF (ou marque sem_cpf_rgc=S e informe CNS)")
    if cns:
        if not cns_valido(cns):
            rel.erro(onde, f"CNS inválido: {cns}")
        if cpf:
            rel.aviso(onde, "CNS e CPF informados: será gravado só o CNS (CPF zerado), conforme o layout")
        v["cnspct"], v["cpfpct"] = cns, "0" * 11
    else:
        if cpf and not cpf_valido(cpf):
            rel.erro(onde, f"CPF inválido: {cpf}")
        v["cnspct"], v["cpfpct"] = "0" * 15, cpf

    v["codlinha"] = "15"
    v["coduf"] = cfg["uf"]
    v["cmp"] = cfg["competencia"]
    v["codcnes"] = cfg["cnes"]

    try:
        d_ini = parse_data(row.get("dt_ini_validade"))
        d_fim = parse_data(row.get("dt_fim_validade"))
        d_nasc = parse_data(row.get("nascimento"))
        d_alta = parse_data(row.get("dt_obito_alta"))
    except ValueError as e:
        rel.erro(onde, str(e))
        d_ini = d_fim = d_nasc = d_alta = None
    v["dtiinval"], v["dtfimval"] = fmt_data(d_ini), fmt_data(d_fim)
    v["datanascim"], v["dtobitoalta"] = fmt_data(d_nasc), fmt_data(d_alta)
    if d_nasc and d_nasc > date.today():
        rel.erro(onde, "data de nascimento no futuro")
    if d_ini and d_fim and d_fim < d_ini:
        rel.erro(onde, "data final de validade anterior à inicial")

    for dest, orig, tam in [("nomepcnte", "nome", 30), ("nomemae", "nome_mae", 30),
                            ("logpcnte", "logradouro", 30), ("numpcnte", "numero", 5),
                            ("cplpcnte", "complemento", 10), ("nomeresp", "nome_responsavel", 30),
                            ("bairro", "bairro", 30), ("email", "email", 40)]:
        t = ascii_maiusc(row.get(orig))
        if dest == "email":
            t = str(row.get(orig, "")).strip().lower()
        if len(t) > tam:
            rel.aviso(onde, f"{orig} truncado em {tam} posições")
        v[dest] = t[:tam]

    v["npront"] = so_digitos(row.get("prontuario"))
    if len(v["npront"]) > 10:
        rel.erro(onde, "prontuário com mais de 10 dígitos")

    cep = so_digitos(row.get("cep"))
    if cep and len(cep) != 8:
        rel.erro(onde, f"CEP deve ter 8 dígitos: {cep}")
    v["ceppcnte"] = cep

    mun = so_digitos(row.get("municipio_ibge"))
    if mun and len(mun) not in (6, 7):
        rel.erro(onde, f"município IBGE deve ter 6 ou 7 dígitos: {mun}")
    if len(mun) == 6:
        mun = mun + dv_ibge(mun)  # o layout pede 7 dígitos (com dígito verificador)
    elif len(mun) == 7 and mun[6] != dv_ibge(mun[:6]):
        rel.erro(onde, f"dígito verificador do código IBGE não confere: {mun}")
    v["munpcnte"] = mun

    sexo = ascii_maiusc(row.get("sexo"))[:1]
    if sexo and sexo not in ("M", "F"):
        rel.erro(onde, "sexo deve ser M ou F")
    v["sexopcnte"] = sexo

    raca = so_digitos(row.get("raca")).zfill(2) if row.get("raca") else ""
    if raca and raca not in ("01", "02", "03", "04", "05"):
        rel.erro(onde, f"raça/cor inválida (use 01 a 05): {raca}")
    v["raca"] = raca
    etnia = so_digitos(row.get("etnia"))
    if raca == "05" and not etnia:
        rel.erro(onde, "etnia é obrigatória quando raça/cor = 05 (indígena)")
    if raca != "05" and etnia:
        rel.aviso(onde, "etnia ignorada: só é gravada quando raça/cor = 05 (indígena)")
        etnia = ""
    v["etnia"] = etnia

    nac = so_digitos(row.get("nacionalidade"))
    v["nascpcnte"] = nac.zfill(3) if nac else ""
    for dest, orig in (("telefone", "telefone"), ("celular", "celular")):
        t = so_digitos(row.get(orig))
        if t and len(t) > 11:
            rel.erro(onde, f"{orig} com mais de 11 dígitos (use DDD + número)")
        v[dest] = t

    ms = so_digitos(row.get("motivo_saida"))
    v["motsaida"] = ms.zfill(2) if ms else ""

    cids = {}
    for dest, orig in (("cidp", "cid_principal"), ("cids1", "cid_sec1"),
                       ("cids2", "cid_sec2"), ("cids3", "cid_sec3"),
                       ("cidca", "cid_causas_assoc")):
        c = cid_normaliza(row.get(orig))
        if c and not re.fullmatch(r"[A-Z]\d{2,3}", c):
            rel.erro(onde, f"{orig} em formato inválido: {row.get(orig)!r}")
        cids[dest] = c
    v.update(cids)

    car = so_digitos(row.get("carater"))
    v["carate"] = car.zfill(2) if car else ""
    if v["carate"] and v["carate"] not in ("01", "02", "03", "04", "05", "06"):
        rel.erro(onde, "caráter do atendimento deve ser 01 a 06 ou vazio")

    ori = so_digitos(row.get("origem"))
    v["origempcn"] = ori.zfill(2) if ori else ""
    if v["origempcn"] and v["origempcn"] not in ("01", "02", "03", "04", "05", "06"):
        rel.erro(onde, "origem do paciente deve ser 01 a 06")

    esf = ascii_maiusc(row.get("cobertura_esf"))[:1]
    if esf and esf not in ("S", "N"):
        rel.erro(onde, "cobertura_esf deve ser S ou N")
    v["cobertura_esf"] = esf
    cnes_esf = so_digitos(row.get("cnes_esf"))
    if esf == "N" and cnes_esf:
        rel.erro(onde, "cnes_esf só deve ser informado se cobertura_esf = S")
    v["cnes_esd"] = cnes_esf

    dest = so_digitos(row.get("destino"))
    v["dest_paciente"] = dest.zfill(2) if dest else ""
    if v["dest_paciente"] and v["dest_paciente"] not in ("00", "01", "02", "03", "04"):
        rel.erro(onde, "destino deve ser 00 a 04")
    if v["dest_paciente"] in ("03", "04") and not d_alta:
        rel.aviso(onde, "destino = alta/óbito sem data em dt_obito_alta")

    v["org"] = "EXT"
    for dest_, orig in (("situacao_rua", "situacao_rua"), ("usu_droga", "usuario_droga")):
        t = ascii_maiusc(row.get(orig))[:1]
        if t and t not in ("S", "N"):
            rel.erro(onde, f"{orig} deve ser S ou N")
        v[dest_] = t
    tipo = re.sub(r"[^ACO]", "", ascii_maiusc(row.get("tipo_droga")))
    if v["usu_droga"] == "S" and not tipo:
        rel.erro(onde, "tipo_droga obrigatório (A, C, O) quando usuario_droga = S")
    if v["usu_droga"] != "S" and tipo:
        rel.erro(onde, "tipo_droga só deve ser informado quando usuario_droga = S")
    v["usu_tipo_droga"] = tipo[:3]

    aut = so_digitos(row.get("autorizacao"))
    if len(aut) > 13:
        rel.erro(onde, "autorização com mais de 13 dígitos")
    v["autorizacao"] = aut

    cl = so_digitos(row.get("cod_logradouro"))
    v["cod_logradouro"] = cl[:3]

    sem = ascii_maiusc(row.get("sem_cpf_rgc"))[:1] or "N"
    if sem not in ("S", "N"):
        rel.erro(onde, "sem_cpf_rgc deve ser S ou N")
    v["pct_sem_cpf_rgc"] = sem
    v["filler"] = ""
    return v, d_ini


def valida_e_prepara_acao(row, cfg, pacientes, rel):
    onde = f"acoes.csv linha {row['_linha']} ({row.get('id_paciente') or '?'})"
    idp = row.get("id_paciente", "")
    pac = pacientes.get(idp)
    if not pac:
        rel.erro(onde, "id_paciente não existe em pacientes.csv")
        return None, None
    v = {"codlinha": "16", "coduf": cfg["uf"], "cmp": cfg["competencia"],
         "codcnes": cfg["cnes"], "cnspct": pac["v"]["cnspct"],
         "dtiinval": pac["v"]["dtiinval"], "cpfpct": pac["v"]["cpfpct"],
         "org": "EXT", "filler": ""}

    proc = so_digitos(row.get("procedimento_sigtap"))
    if len(proc) != 10:
        rel.erro(onde, f"procedimento SIGTAP deve ter 10 dígitos (sem ponto/hífen): {row.get('procedimento_sigtap')!r}")
    v["acao"] = proc

    cbo = ascii_maiusc(row.get("cbo"))
    if cbo and not re.fullmatch(r"[0-9A-Z]{6}", cbo):
        rel.erro(onde, f"CBO deve ter 6 caracteres: {cbo!r}")
    v["cbo"] = cbo

    cns = so_digitos(row.get("cns_executante"))
    if cns and not cns_valido(cns):
        rel.erro(onde, f"CNS do executante inválido: {cns}")
    v["cns"] = cns

    try:
        d = parse_data(row.get("data_execucao"))
    except ValueError as e:
        rel.erro(onde, str(e))
        d = None
    if not d:
        rel.aviso(onde, "data_execucao vazia")
    elif d.strftime("%Y%m") != cfg["competencia"]:
        rel.aviso(onde, f"data de execução {d} fora da competência {cfg['competencia']}")
    v["dtexec"] = fmt_data(d)

    for dest, orig in (("srv", "servico"), ("class", "classificacao")):
        t = so_digitos(row.get(orig))
        v[dest] = t.zfill(3) if t else ""

    qtd = so_digitos(row.get("quantidade") or "1")
    if not qtd or int(qtd) < 1:
        rel.erro(onde, "quantidade deve ser >= 1")
        qtd = "0"
    v["qtd"] = qtd

    local = ascii_maiusc(row.get("local"))[:1]
    if local not in ("C", "T"):
        rel.erro(onde, "local deve ser C (CAPS) ou T (território)")
    v["local_realizacao"] = local
    return v, idp


def campo_controle(linhas_paciente, linhas_acao):
    """Cálculo do PDF: soma(procedimento+qtd das 16) + soma(CNES+CNS das 15),
    resto da divisão por 1111, mais 1111."""
    sub16 = sum(int(a["acao"] or 0) + int(a["qtd"] or 0) for a in linhas_acao)
    sub15 = sum(int(p["codcnes"] or 0) + int(p["cnspct"] or 0) for p in linhas_paciente)
    return ((sub16 + sub15) % 1111) + 1111


# ---------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description="Gera arquivo de importação RAAS-PSI")
    ap.add_argument("--config", required=True)
    ap.add_argument("--pacientes", required=True)
    ap.add_argument("--acoes", required=True)
    ap.add_argument("--saida", default=None)
    ap.add_argument("--validar-apenas", action="store_true",
                    help="só valida, não grava o arquivo")
    args = ap.parse_args()

    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    rel = Relatorio()
    for k in ("cnes", "uf", "competencia", "orgao_responsavel", "sigla",
              "cnpj", "destino_nome", "destino_indicador", "versao_sistema",
              "versao_bdsia"):
        if not str(cfg.get(k, "")).strip():
            rel.erro("config", f"campo ausente: {k}")
    if rel.erros:
        print("\n".join(rel.erros)); sys.exit(1)

    cfg["cnes"] = so_digitos(cfg["cnes"])
    cfg["uf"] = so_digitos(cfg["uf"]).zfill(2)
    cfg["competencia"] = so_digitos(cfg["competencia"])
    if len(cfg["cnes"]) != 7:
        rel.erro("config", "CNES deve ter 7 dígitos")
    if not re.fullmatch(r"\d{6}", cfg["competencia"]):
        rel.erro("config", "competencia deve ser AAAAMM")
    if len(so_digitos(cfg["cnpj"])) != 14:
        rel.erro("config", "CNPJ deve ter 14 dígitos")
    if cfg["destino_indicador"].upper() not in ("M", "E"):
        rel.erro("config", "destino_indicador deve ser M ou E")
    if not re.fullmatch(r"\d{2}\.\d{2}", cfg["versao_sistema"]):
        rel.aviso("config", "versao_sistema normalmente segue o formato XX.XX (ex.: 03.01)")
    if len(str(cfg["versao_bdsia"])) > 7:
        rel.erro("config", "versao_bdsia aceita no máximo 7 caracteres")

    pacientes_csv = le_csv(args.pacientes)
    acoes_csv = le_csv(args.acoes)

    pacientes = {}
    for row in pacientes_csv:
        idp = row.get("id_paciente", "")
        if not idp:
            rel.erro(f"pacientes.csv linha {row['_linha']}", "id_paciente vazio")
            continue
        if idp in pacientes:
            rel.erro(f"pacientes.csv linha {row['_linha']}", f"id_paciente repetido: {idp}")
            continue
        v, _ = valida_e_prepara_paciente(row, cfg, rel)
        pacientes[idp] = {"v": v, "acoes": []}

    for row in acoes_csv:
        v, idp = valida_e_prepara_acao(row, cfg, pacientes, rel)
        if v is not None:
            pacientes[idp]["acoes"].append(v)

    for idp, p in pacientes.items():
        if not p["acoes"]:
            rel.erro(f"paciente {idp}", "sem nenhuma ação em acoes.csv (total de ações deve ser >= 1)")
        p["v"]["total_acoes"] = str(len(p["acoes"]))
        if len(p["acoes"]) > 99999:
            rel.erro(f"paciente {idp}", "ações demais para uma folha")

    for m in rel.avisos:
        print(m)
    if rel.erros:
        print()
        for m in rel.erros:
            print(m)
        print(f"\n{len(rel.erros)} erro(s). Arquivo NÃO gerado.")
        sys.exit(1)
    if args.validar_apenas:
        print(f"Validação OK: {len(pacientes)} paciente(s), "
              f"{sum(len(p['acoes']) for p in pacientes.values())} ação(ões).")
        return

    todas_15 = [p["v"] for p in pacientes.values()]
    todas_16 = [a for p in pacientes.values() for a in p["acoes"]]
    controle = campo_controle(todas_15, todas_16)

    hdr = {
        "codlinha": "01", "hdr": "#RAS#", "mvm": cfg["competencia"],
        "lin": str(len(todas_15)), "smt_vrf": str(controle),
        "rsp": ascii_maiusc(cfg["orgao_responsavel"])[:30],
        "sgl": ascii_maiusc(cfg["sigla"])[:6],
        "cgccpf": so_digitos(cfg["cnpj"]),
        "dst": ascii_maiusc(cfg["destino_nome"])[:40],
        "dst_in": cfg["destino_indicador"].upper(),
        "dtger": date.today().strftime("%Y%m%d"),
        "versao": cfg["versao_sistema"], "filler": "0" * 10,
        "bdversao": str(cfg["versao_bdsia"]),
    }
    numericos_hdr = {"lin", "cgccpf", "smt_vrf"}
    saida = [monta_linha(SPEC_HEADER, hdr, numericos_hdr, TAM_HEADER)]
    # filler do cabeçalho: "Preencher com zero"
    saida[0] = saida[0][:127] + "0" * 10 + saida[0][137:]

    for p in pacientes.values():
        saida.append(monta_linha(SPEC_PACIENTE, p["v"], NUMERICOS_PACIENTE, TAM_PACIENTE))
        for a in p["acoes"]:
            saida.append(monta_linha(SPEC_ACAO, a, NUMERICOS_ACAO, TAM_ACAO))

    destino = Path(args.saida or f"RAAS_{cfg['cnes']}_{cfg['competencia']}.txt")
    with open(destino, "wb") as f:
        f.write("".join(saida).encode("ascii", errors="replace"))

    print(f"Arquivo gerado: {destino}")
    print(f"  folhas (linha 15): {len(todas_15)} | ações (linha 16): {len(todas_16)}")
    print(f"  campo de controle: {controle}")
    print("Próximo passo: importar no RAAS e conferir o botão de Pendências.")


if __name__ == "__main__":
    main()
