#!/usr/bin/env python3
"""Analisa SOMENTE a ESTRUTURA dos arquivos de produção em referencia_real/.

LGPD: este script nunca imprime valor de campo de linha de paciente. A saída
contém apenas comprimentos, contagens, classes de caracteres por campo, nomes
de arquivo de produção (PAxxxxxx.mmm / AAxxxxxx.mmm) e campos não pessoais do
cabeçalho (competência, contadores, controle, versão).

Uso: python tools/analisa_referencia.py [pasta]
"""
import collections
import pathlib
import re
import sys

MESES = dict(zip("JAN FEV MAR ABR MAI JUN JUL AGO SET OUT NOV DEZ".split(), range(1, 13), strict=True))
PADRAO_NOME = re.compile(r"^(PA|AA)\d{6}\.(" + "|".join(MESES) + r")$", re.I)

# Posições dos layouts ATUAIS (1-based, inclusivo), truncadas no ponto em que
# o layout antigo termina. Só servem para classificar caracteres por campo.
CAMPOS = {
    "BPA-02": [("ident", 1, 2), ("cnes", 3, 9), ("cmp", 10, 15), ("cbo", 16, 21), ("flh", 22, 24),
               ("seq", 25, 26), ("pa", 27, 36), ("idade", 37, 39), ("qt", 40, 45), ("org", 46, 48)],
    "BPA-03": [("ident", 1, 2), ("cnes", 3, 9), ("cmp", 10, 15), ("cnsmed", 16, 30), ("cbo", 31, 36),
               ("dtaten", 37, 44), ("flh", 45, 47), ("seq", 48, 49), ("pa", 50, 59), ("cnspac", 60, 74),
               ("sexo", 75, 75), ("ibge", 76, 81), ("cid", 82, 85), ("idade", 86, 88), ("qt", 89, 94),
               ("caten", 95, 96), ("naut", 97, 109), ("org", 110, 112), ("nmpac", 113, 142),
               ("dtnasc", 143, 150), ("raca", 151, 152), ("etnia", 153, 156), ("nac", 157, 159),
               ("srv", 160, 162), ("clf", 163, 165), ("eq_seq", 166, 173), ("eq_area", 174, 177),
               ("cnpj", 178, 191), ("cep", 192, 199), ("lograd", 200, 202), ("end", 203, 232),
               ("compl", 233, 242), ("num", 243, 247), ("bairro", 248, 277), ("tel", 278, 288),
               ("email", 289, 328), ("ine", 329, 338)],
    "RAAS-15": [("codlinha", 1, 2), ("coduf", 3, 4), ("cmp", 5, 10), ("codcnes", 11, 17), ("cnspct", 18, 32),
                ("dtiinval", 33, 40), ("dtfimval", 41, 48), ("nomepcnte", 49, 78), ("npront", 79, 88),
                ("nomemae", 89, 118), ("logpcnte", 119, 148), ("numpcnte", 149, 153), ("cplpcnte", 154, 163),
                ("ceppcnte", 164, 171), ("munpcnte", 172, 178), ("datanascim", 179, 186), ("sexopcnte", 187, 187),
                ("raca", 188, 189), ("nomeresp", 190, 219), ("nascpcnte", 220, 222), ("etnia", 223, 226),
                ("telefone", 227, 237), ("celular", 238, 248), ("motsaida", 249, 250), ("dtobitoalta", 251, 258),
                ("cidp", 259, 262), ("cids1", 263, 266), ("cids2", 267, 270), ("cids3", 271, 274),
                ("cidca", 275, 278), ("carate", 279, 280), ("origempcn", 281, 282), ("cobertura_esf", 283, 283),
                ("cnes_esd", 284, 290), ("total_acoes", 291, 295), ("dest_paciente", 296, 297), ("org", 298, 300),
                ("situacao_rua", 301, 301), ("usu_droga", 302, 302), ("usu_tipo_droga", 303, 305),
                ("autorizacao", 306, 318), ("bairro", 319, 348), ("cod_logradouro", 349, 351), ("email", 352, 391),
                ("resto_antigo", 392, 395)],
    "RAAS-16": [("codlinha", 1, 2), ("coduf", 3, 4), ("cmp", 5, 10), ("codcnes", 11, 17), ("cnspct", 18, 32),
                ("dtiinval", 33, 40), ("acao", 41, 50), ("cbo", 51, 56), ("cns", 57, 71), ("dtexec", 72, 79),
                ("srv", 80, 82), ("class", 83, 85), ("qtd", 86, 91), ("org", 92, 94), ("local_realizacao", 95, 95),
                ("resto_antigo", 96, 99)],
}


def corta(linha, ini, fim):
    return linha[ini - 1:fim]


def classe(v):
    """Classifica um campo sem revelar seu conteúdo."""
    if not v:
        return "ausente"
    if any(b > 0x7F for b in v):
        return "nao_ascii"
    t = v.decode("ascii")
    if not t.strip():
        return "brancos"
    if t.isdigit():
        return "zeros" if not t.strip("0") else "digitos"
    if re.fullmatch(r"\d+ +", t):
        return "digitos+brancos_dir"
    if re.fullmatch(r" +\d+", t):
        return "brancos_esq+digitos"
    if re.fullmatch(r"[A-Z ]+", t):
        return "letras_maiusc"
    if re.fullmatch(r"[A-Za-z ]+", t):
        return "letras_mistas"
    return "alfanum/outros"


def inteiro(v):
    return int(v) if v.strip().isdigit() else None


def controle(soma):
    return soma % 1111 + 1111


def analisa_terminadores(dados):
    crlf = dados.count(b"\r\n")
    return {
        "bytes": len(dados),
        "crlf": crlf,
        "lf_solto": dados.count(b"\n") - crlf,
        "cr_solto": dados.count(b"\r") - crlf,
        "termina_crlf": dados.endswith(b"\r\n"),
        "byte_1a": dados.count(b"\x1a"),
        "bytes_gt_7f": sum(1 for b in dados if b > 0x7F),
        "ctrl_outros": sum(1 for b in dados if b < 0x20 and b not in (0x0D, 0x0A, 0x1A)),
    }


def linhas_de(dados):
    return [bruta for bruta in dados.split(b"\r\n") if bruta != b""]


class Agregado:
    def __init__(self):
        self.classes = collections.defaultdict(collections.Counter)
        self.org = collections.Counter()
        self.comprimentos = collections.defaultdict(collections.Counter)

    def registra(self, chave, linha):
        self.comprimentos[chave][len(linha)] += 1
        for nome, ini, fim in CAMPOS[chave]:
            v = corta(linha, ini, fim)
            self.classes[(chave, nome)][classe(v)] += 1
            if nome == "org":  # código de sistema, não é dado pessoal
                self.org[(chave, v.decode("ascii", "replace"))] += 1


def analisa_bpa(linhas, ag):
    hdr = linhas[0]
    corpo = linhas[1:]
    tipos = collections.Counter(bruta[:2] for bruta in corpo)
    soma = 0
    sem_num = 0
    folhas = {b"02": collections.defaultdict(list), b"03": collections.defaultdict(list)}
    invertidas = 0
    visto_03 = False
    for bruta in corpo:
        t = bruta[:2]
        if t == b"02":
            if visto_03:
                invertidas += 1
            ag.registra("BPA-02", bruta)
            pa, qt, flh, seq = corta(bruta, 27, 36), corta(bruta, 40, 45), corta(bruta, 22, 24), corta(bruta, 25, 26)
        elif t == b"03":
            visto_03 = True
            ag.registra("BPA-03", bruta)
            pa, qt, flh, seq = corta(bruta, 50, 59), corta(bruta, 89, 94), corta(bruta, 45, 47), corta(bruta, 48, 49)
        else:
            continue
        p, q = inteiro(pa), inteiro(qt)
        if p is None or q is None:
            sem_num += 1
            continue
        soma += p + q
        folhas[t][flh].append(inteiro(seq))

    # Folha = número + tipo: confirma se 02 e 03 compartilham numeração
    so_02, so_03 = set(folhas[b"02"]), set(folhas[b"03"])

    def resumo_seq(d):
        if not d:
            return "-"
        tamanhos = collections.Counter(len(v) for v in d.values())
        continua = sum(1 for v in d.values() if sorted(x or 0 for x in v) == list(range(1, len(v) + 1)))
        return f"folhas={len(d)} max_seq={max(max(x or 0 for x in v) for v in d.values())} " \
               f"linhas/folha_mais_comum={tamanhos.most_common(2)} seq_continua={continua}/{len(d)}"

    return {
        "hdr_comprimento": len(hdr),
        "mvm": corta(hdr, 8, 13).decode("ascii", "replace"),
        "lin_hdr": inteiro(corta(hdr, 14, 19)),
        "flh_hdr": inteiro(corta(hdr, 20, 25)),
        "ctrl_hdr": inteiro(corta(hdr, 26, 29)),
        "ctrl_calc": controle(soma),
        "ctrl_ok": inteiro(corta(hdr, 26, 29)) == controle(soma),
        "lin_real": len(corpo),
        "tipos": {k.decode("ascii", "replace"): v for k, v in tipos.items()},
        "dst_in": corta(hdr, 120, 120).decode("ascii", "replace"),
        "versao": corta(hdr, 121, 130).decode("ascii", "replace").strip(),
        "classes_hdr": {n: classe(corta(hdr, i, f)) for n, i, f in
                        [("rsp", 30, 59), ("sgl", 60, 65), ("cgccpf", 66, 79), ("dst", 80, 119)]},
        "linhas_sem_numero": sem_num,
        "02_apos_03": invertidas,
        "folhas_02": resumo_seq(folhas[b"02"]),
        "folhas_03": resumo_seq(folhas[b"03"]),
        "flh_em_02_e_03": len(so_02 & so_03),
        "flh_real_soma": len(so_02) + len(so_03),
    }


def analisa_raas(linhas, ag):
    hdr = linhas[0]
    corpo = linhas[1:]
    tipos = collections.Counter(bruta[:2] for bruta in corpo)
    s16, s_cnes, s_cns = 0, 0, 0
    sem_num = 0
    grupos, total_ok, total_ruim, orfas = 0, 0, 0, 0
    atual_15 = None
    n16 = 0
    vinculo_ok = vinculo_ruim = 0
    cns_zero = 0

    def fecha():
        nonlocal total_ok, total_ruim
        if atual_15 is None:
            return
        if inteiro(corta(atual_15, 291, 295)) == n16:
            total_ok += 1
        else:
            total_ruim += 1

    for bruta in corpo:
        t = bruta[:2]
        if t == b"15":
            fecha()
            atual_15, n16 = bruta, 0
            grupos += 1
            ag.registra("RAAS-15", bruta)
            c, n = inteiro(corta(bruta, 11, 17)), inteiro(corta(bruta, 18, 32))
            if c is None or n is None:
                sem_num += 1
            else:
                s_cnes += c
                s_cns += n
                cns_zero += n == 0
        elif t == b"16":
            ag.registra("RAAS-16", bruta)
            if atual_15 is None:
                orfas += 1
            else:
                n16 += 1
                if corta(bruta, 18, 40) == corta(atual_15, 18, 40):
                    vinculo_ok += 1
                else:
                    vinculo_ruim += 1
            p, q = inteiro(corta(bruta, 41, 50)), inteiro(corta(bruta, 86, 91))
            if p is None or q is None:
                sem_num += 1
            else:
                s16 += p + q
    fecha()

    ctrl = inteiro(corta(hdr, 20, 23))
    variantes = {
        "A_pdf(16+cnes+cns)": controle(s16 + s_cnes + s_cns),
        "B_so_16": controle(s16),
        "C_16+cns": controle(s16 + s_cns),
        "D_16+cnes": controle(s16 + s_cnes),
    }
    return {
        "hdr_comprimento": len(hdr),
        "mvm": corta(hdr, 8, 13).decode("ascii", "replace"),
        "lin_hdr": inteiro(corta(hdr, 14, 19)),
        "ctrl_hdr": ctrl,
        "ctrl_variantes_que_batem": [k for k, v in variantes.items() if v == ctrl],
        "ctrl_ok": variantes["A_pdf(16+cnes+cns)"] == ctrl,
        "tipos": {k.decode("ascii", "replace"): v for k, v in tipos.items()},
        "grupos_15": grupos,
        "total_acoes_ok": total_ok,
        "total_acoes_divergente": total_ruim,
        "16_orfas": orfas,
        "16_vinculo_ok": vinculo_ok,
        "16_vinculo_divergente": vinculo_ruim,
        "15_cns_zerado": cns_zero,
        "linhas_sem_numero": sem_num,
        "dst_in": corta(hdr, 114, 114).decode("ascii", "replace"),
        "dtger_classe": classe(corta(hdr, 115, 122)),
        "versao": corta(hdr, 123, 127).decode("ascii", "replace").strip(),
        "filler_classe": classe(corta(hdr, 128, 137)),
        "bdversao": corta(hdr, 138, 144).decode("ascii", "replace").strip(),
        "resto_hdr_apos_144": len(hdr) - 144,
        "classes_hdr": {n: classe(corta(hdr, i, f)) for n, i, f in
                        [("rsp", 24, 53), ("sgl", 54, 59), ("cgccpf", 60, 73), ("dst", 74, 113)]},
    }


def mascara(nome):
    return re.sub(r"[A-Za-zÀ-ÿ]", "a", re.sub(r"\d", "9", nome))


def main():
    pasta = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "referencia_real")
    ag = collections.defaultdict(Agregado)
    for f in sorted(pasta.rglob("*")):
        if not f.is_file():
            continue
        dados = f.read_bytes()
        if dados.startswith(b"01#BPA#"):
            tipo = "BPA"
        elif dados.startswith(b"01#RAS#"):
            tipo = "RAAS"
        else:
            print(f"[outro] {mascara(f.name)} ext={f.suffix} bytes={len(dados)} "
                  f"prod=nao crlf={dados.count(bytes([13, 10]))}")
            continue
        nome_ok = bool(PADRAO_NOME.match(f.name))
        print(f"\n=== {tipo} {f.name if nome_ok else mascara(f.name)} nome_padrao={nome_ok}")
        print("terminadores:", analisa_terminadores(dados))
        linhas = linhas_de(dados)
        res = (analisa_bpa if tipo == "BPA" else analisa_raas)(linhas, ag[tipo])
        res["ext_mes"] = MESES.get(f.suffix[1:].upper())
        for k, v in res.items():
            print(f"  {k}: {v}")

    for tipo, a in ag.items():
        print(f"\n######## AGREGADO {tipo}")
        print("comprimentos por tipo de linha:")
        for k, c in a.comprimentos.items():
            print(f"  {k}: {dict(c)}")
        print("origem (org):", {f"{k[0]}:{k[1]}": v for k, v in a.org.items()})
        print("classes por campo:")
        for (ch, nome), c in a.classes.items():
            print(f"  {ch}.{nome}: {dict(c)}")


if __name__ == "__main__":
    main()
