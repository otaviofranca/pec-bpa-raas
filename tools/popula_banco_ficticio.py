#!/usr/bin/env python3
"""Popula o banco SIMULADO com dados 100% fictícios, incluindo casos de erro.

Este é o único script do projeto que grava em banco. Proteções:
- usa variáveis próprias SIMULADO_PG*, nunca as PG* do .env;
- exige o banco chamado pec_simulado e a tabela marcadora zz_banco_simulado.

CNS e CPF têm dígitos válidos e prefixos cheios de zeros (7000000000... e
000000...), feitos para serem claramente artificiais. Códigos SIGTAP, CBO e CID
são apenas ilustrativos.

Uso: python tools/popula_banco_ficticio.py
"""
import calendar
import datetime as dt
import os
import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from core.validadores import cns_valido  # noqa: E402

BANCO_ESPERADO = "pec_simulado"
COMPETENCIA = 202610
CNES_TESTE = "9999990"
CNES_OUTRA_UNIDADE = "9999982"

# Identificadores dos cenários, usados também nos testes
CIDADAO_CNS_INVALIDO = 9001
CIDADAO_SEM_NASCIMENTO = 9002
CIDADAO_DUPLICADO_A = 9003
CIDADAO_DUPLICADO_B = 9004
CIDADAO_SEM_DOCUMENTO = 9005
CIDADAO_SO_CPF = 9006
CIDADAO_INDIGENA_SEM_ETNIA = 9007
CIDADAO_SEM_RACA = 9008
CIDADAO_FAN_OUT = 9009
CIDADAO_CAD_RECENTE = 9010
CIDADAO_CAD_INATIVO = 9011
CIDADAO_OBITO = 9012
FAT_SO_CNS = 8100  # registro do DW sem co_cidadao, resolvido pelo CNS

UNIDADE, OUTRA_UNIDADE = 2, 3
CBO_PSICOLOGO, CBO_ENFERMEIRO = 2, 3
PROF_A, PROF_B = 2, 3
EQUIPE = 2
PROC_INDIVIDUAL, PROC_GRUPO, PROC_CDS, PROC_SO_BPA = 2, 3, 4, 5
PROC_ARTICULACAO, PROC_MATRICIAMENTO, PROC_PSICOTERAPIA = 6, 7, 8
CID_A, CID_B, CID_COCAINA = 2, 3, 4
LOCAL_UNIDADE, LOCAL_RUA = 2, 3


def cns_ficticio(semente):
    """CNS provisório com DV válido e prefixo artificial."""
    for n in range(semente, semente + 12):
        for ultimo in "0123456789":
            candidato = f"7000000000{n:04d}{ultimo}"
            if cns_valido(candidato):
                return candidato
    raise ValueError("Sem CNS para esta semente")


def cpf_ficticio(n):
    """CPF com prefixo 000000 e dígitos verificadores corretos."""
    base = f"000000{n:03d}"
    digitos = [int(d) for d in base]
    for tamanho in (9, 10):
        soma = sum(d * (tamanho + 1 - i) for i, d in enumerate(digitos))
        digitos.append(soma * 10 % 11 % 10)
    return "".join(map(str, digitos))


def invalida_cns(cns):
    """Troca o último dígito para quebrar a verificação."""
    return cns[:-1] + str((int(cns[-1]) + 1) % 10)


class Massa:
    """Acumula as linhas fictícias por tabela e conta o que deve ser extraído."""

    def __init__(self):
        self.tabelas = {}
        self.proximo = {}
        self.esperado = {"acoes_fai": 0, "acoes_fp": 0, "acoes_col": 0, "cids": 0}

    def adiciona(self, tabela, **colunas):
        self.tabelas.setdefault(tabela, []).append(colunas)

    def novo_id(self, serie, inicio=1):
        self.proximo[serie] = self.proximo.get(serie, inicio - 1) + 1
        return self.proximo[serie]


def monta_dimensoes(m):
    inicio, fim = dt.date(2026, 9, 1), dt.date(2026, 11, 30)
    for n in range((fim - inicio).days + 1):
        dia = inicio + dt.timedelta(days=n)
        m.adiciona("tb_dim_tempo", co_seq_dim_tempo=int(dia.strftime("%Y%m%d")), dt_registro=dia,
                   nu_dia=dia.day, nu_mes=dia.month, nu_ano=dia.year,
                   ds_dia_semana=calendar.day_name[dia.weekday()])

    def dim(tabela, pk, linhas):
        for i, colunas in enumerate(linhas, start=1):
            m.adiciona(tabela, **{pk: i}, **colunas)

    dim("tb_dim_unidade_saude", "co_seq_dim_unidade_saude", [
        dict(nu_cnes=None, no_unidade_saude="NAO INFORMADO", st_registro_valido=1),
        dict(nu_cnes=CNES_TESTE, no_unidade_saude="CAPS FICTICIO", st_registro_valido=1),
        dict(nu_cnes=CNES_OUTRA_UNIDADE, no_unidade_saude="OUTRA UNIDADE FICTICIA", st_registro_valido=1),
    ])
    dim("tb_dim_cbo", "co_seq_dim_cbo", [
        dict(nu_cbo=None, no_cbo="NAO INFORMADO", st_registro_valido=1),
        dict(nu_cbo="251510", no_cbo="PSICOLOGO FICTICIO", st_registro_valido=1),
        dict(nu_cbo="223505", no_cbo="ENFERMEIRO FICTICIO", st_registro_valido=1),
    ])
    dim("tb_dim_profissional", "co_seq_dim_profissional", [
        dict(nu_cns=None, no_profissional="NAO INFORMADO", st_registro_valido=1),
        dict(nu_cns=cns_ficticio(100), no_profissional="PROFISSIONAL FICTICIO A", st_registro_valido=1),
        dict(nu_cns=cns_ficticio(200), no_profissional="PROFISSIONAL FICTICIO B", st_registro_valido=1),
    ])
    dim("tb_dim_equipe", "co_seq_dim_equipe", [
        dict(nu_ine=None, no_equipe="NAO INFORMADO", st_registro_valido=1),
        dict(nu_ine="9999999990", no_equipe="EQUIPE FICTICIA", st_registro_valido=1),
    ])
    dim("tb_dim_procedimento", "co_seq_dim_procedimento", [
        dict(co_proced=None, ds_proced="NAO INFORMADO", st_registro_valido=1),
        dict(co_proced="0301080208", ds_proced="ATENDIMENTO INDIVIDUAL (ILUSTRATIVO)", st_registro_valido=1),
        dict(co_proced="0301080216", ds_proced="ATENDIMENTO EM GRUPO (ILUSTRATIVO)", st_registro_valido=1),
        dict(co_proced="ABEX008", ds_proced="CODIGO CDS, NAO E SIGTAP", st_registro_valido=1),
        dict(co_proced="0301080232", ds_proced="ACOLHIMENTO INICIAL (SO BPA-I)", st_registro_valido=1),
        dict(co_proced="0301080259", ds_proced="ARTICULACAO DE REDES (SO BPA-C)", st_registro_valido=1),
        dict(co_proced="0301080305", ds_proced="MATRICIAMENTO (BPA-C)", st_registro_valido=1),
        dict(co_proced="0301080178", ds_proced="PSICOTERAPIA (BPA-C E BPA-I)", st_registro_valido=1),
    ])
    dim("tb_dim_cid", "co_seq_dim_cid", [
        dict(nu_cid=None, no_cid="NAO INFORMADO", st_registro_valido=1),
        dict(nu_cid="F200", no_cid="CID ILUSTRATIVO A", st_registro_valido=1),
        dict(nu_cid="F102", no_cid="CID ILUSTRATIVO B", st_registro_valido=1),
        dict(nu_cid="F140", no_cid="CID ILUSTRATIVO COCAINA", st_registro_valido=1),
    ])
    dim("tb_dim_local_atendimento", "co_seq_dim_local_atendimento", [
        dict(nu_identificador="0", ds_local_atendimento="NAO INFORMADO"),
        dict(nu_identificador="1", ds_local_atendimento="UBS"),
        dict(nu_identificador="2", ds_local_atendimento="RUA"),
    ])


def monta_dominios(m):
    m.adiciona("tb_uf", co_uf=1, sg_uf="PI", no_uf="PIAUI")
    m.adiciona("tb_localidade", co_localidade=1, co_uf=1, no_localidade="TERESINA", co_ibge="2211001")
    for i, (nome, ms) in enumerate([("BRANCA", "01"), ("PRETA", "02"), ("PARDA", "03"), ("AMARELA", "04"),
                                    ("INDIGENA", "05"), ("SEM INFORMACAO", "99")], start=1):
        m.adiciona("tb_raca_cor", co_raca_cor=i, no_raca_cor=nome, nu_ms=ms)
    m.adiciona("tb_etnia", co_etnia=1, no_etnia="ETNIA FICTICIA", co_etnia_cadsus="0001")
    m.adiciona("tb_nacionalidade", co_nacionalidade=1, no_nacionalidade="BRASILEIRA", co_nacionalidade_cadsus="1")
    m.adiciona("tb_tipo_logradouro", co_tipo_logradouro=1, nu_dne="081", no_tipo_logradouro="RUA")
    m.adiciona("tb_tipo_equipe", co_seq_tipo_equipe=1, sg_tipo_equipe="ESF", no_tipo_equipe="ESF FICTICIA")
    m.adiciona("tb_tipo_equipe", co_seq_tipo_equipe=2, sg_tipo_equipe="OUTRA", no_tipo_equipe="OUTRA FICTICIA")
    m.adiciona("tb_equipe", co_seq_equipe=1, nu_ine="9999999982", tp_equipe=1, no_equipe="ESF FICTICIA")


def novo_cidadao(m, co_cidadao, n, **ajustes):
    """Cria cidadão e registro no DW. Devolve co_seq_fat_cidadao_pec."""
    c = dict(
        co_seq_cidadao=co_cidadao, no_cidadao=f"PACIENTE FICTICIO {n:03d}", no_mae=f"MAE FICTICIA {n:03d}",
        no_responsavel=None, nu_cns=cns_ficticio(1000 + n * 20), nu_cpf=cpf_ficticio(n),
        dt_nascimento=dt.date(1980, 1, 1) + dt.timedelta(days=n * 97), no_sexo="MASCULINO" if n % 2 else "FEMININO",
        co_raca_cor=(n % 4) + 1, co_etnia=None, co_nacionalidade=1, ds_cep="64000000",
        ds_logradouro=f"RUA FICTICIA {n}", tp_logradouro=1, nu_numero=str(n), st_sem_numero=0,
        ds_complemento=None, no_bairro="BAIRRO FICTICIO", co_localidade_endereco=1, co_uf=1,
        nu_telefone_contato="86999990000", nu_telefone_celular="86999990000", ds_email=None,
        st_nao_possui_cpf=0, st_ativo=1, st_unificado=0, st_faleceu=0, dt_atualizado=dt.datetime(2026, 1, 1, 12),
    )
    c.update(ajustes)
    m.adiciona("tb_cidadao", **c)
    fat = 5000 + co_cidadao
    m.adiciona("tb_fat_cidadao_pec", co_seq_fat_cidadao_pec=fat, co_cidadao=co_cidadao, nu_cns=c["nu_cns"],
               no_cidadao=c["no_cidadao"], nu_cpf_cidadao=c["nu_cpf"], st_faleceu=0)
    return fat


def atendimento(m, fat, data, procs=(PROC_INDIVIDUAL,), cids=(CID_A,), unidade=UNIDADE, local=LOCAL_UNIDADE,
                alta=0, encaminhado_caps=0):
    """Cria atendimento individual; só conta no esperado se estiver no escopo."""
    no_escopo = unidade == UNIDADE and data // 100 == COMPETENCIA
    id_atd = m.novo_id("fai")
    comuns = dict(co_dim_profissional_1=PROF_A, co_dim_cbo_1=CBO_PSICOLOGO, co_dim_unidade_saude_1=unidade,
                  co_dim_equipe_1=EQUIPE, co_dim_tempo=data, co_fat_cidadao_pec=fat)
    m.adiciona("tb_fat_atendimento_individual", co_seq_fat_atd_ind=id_atd, co_dim_local_atendimento=local,
               st_conduta_alta_episodio=alta, st_encaminhamento_caps=encaminhado_caps, **comuns)
    for proc in procs:
        m.adiciona("tb_fat_atd_ind_procedimentos", co_seq_fat_atend_ind_proced=m.novo_id("fai_proc"),
                   co_fat_atd_ind=id_atd, co_dim_procedimento_avaliado=proc, co_dim_procedimento_solicitado=1, **comuns)
        if no_escopo and proc != 1:
            m.esperado["acoes_fai"] += 1
    for cid in cids:
        m.adiciona("tb_fat_atd_ind_problemas", co_seq_fat_atend_ind_problemas=m.novo_id("fai_cid"),
                   co_fat_atd_ind=id_atd, co_dim_cid=cid, **comuns)
        if no_escopo and cid != 1:
            m.esperado["cids"] += 1


def ficha_procedimento(m, fat, data, proc=PROC_INDIVIDUAL):
    id_ficha = m.novo_id("fp")
    comuns = dict(co_dim_unidade_saude=UNIDADE, co_dim_equipe=EQUIPE, co_dim_profissional=PROF_B,
                  co_dim_cbo=CBO_ENFERMEIRO, co_dim_tempo=data, co_dim_local_atendimento=LOCAL_RUA,
                  co_fat_cidadao_pec=fat)
    m.adiciona("tb_fat_proced_atend", co_seq_fat_proced_atend=id_ficha, **comuns)
    m.adiciona("tb_fat_proced_atend_proced", co_seq_fat_proced_atend_proced=m.novo_id("fp_proc"),
               co_fat_procedimento=id_ficha, co_dim_procedimento=proc, **comuns)
    m.esperado["acoes_fp"] += 1


def atividade_coletiva(m, data, participantes, proc=PROC_GRUPO, unidade=UNIDADE, nu_participantes=None):
    id_ativ = m.novo_id("col")
    comuns = dict(co_dim_unidade_saude=unidade, co_dim_equipe=EQUIPE, co_dim_profissional=PROF_A,
                  co_dim_cbo=CBO_PSICOLOGO, co_dim_tempo=data)
    m.adiciona("tb_fat_atividade_coletiva", co_seq_fat_atividade_coletiva=id_ativ, co_dim_procedimento=proc,
               nu_participantes=nu_participantes, **comuns)
    for fat in participantes:
        m.adiciona("tb_fat_atvdd_coletiva_part", co_seq_fat_atvdd_cltv_part=m.novo_id("col_part"),
                   co_fat_atividade_coletiva=id_ativ, co_fat_cidadao_pec=fat, **comuns)
        if proc != 1 and unidade == UNIDADE:
            m.esperado["acoes_col"] += 1


def cadastro_individual(m, fat, data, **ajustes):
    linha = dict(co_seq_fat_cad_individual=m.novo_id("cad"), co_fat_cidadao_pec=fat, co_dim_tempo=data,
                 st_morador_rua=0, st_alcool=0, st_outra_droga=0, st_ficha_inativa=0)
    linha.update(ajustes)
    m.adiciona("tb_fat_cad_individual", **linha)


def monta_cenarios(m):
    normais = [novo_cidadao(m, 100 + n, n) for n in range(1, 11)]
    for i, fat in enumerate(normais):
        atendimento(m, fat, 20261001 + i)

    duplicado = dict(nu_cns=cns_ficticio(1900), nu_cpf=cpf_ficticio(190))
    cenarios = [
        (CIDADAO_CNS_INVALIDO, 21, dict(nu_cns=invalida_cns(cns_ficticio(1420)))),
        (CIDADAO_SEM_NASCIMENTO, 22, dict(dt_nascimento=None)),
        (CIDADAO_DUPLICADO_A, 23, duplicado),
        (CIDADAO_DUPLICADO_B, 24, duplicado),
        (CIDADAO_SEM_DOCUMENTO, 25, dict(nu_cns=None, nu_cpf=None, st_nao_possui_cpf=1)),
        (CIDADAO_SO_CPF, 26, dict(nu_cns=None)),
        (CIDADAO_INDIGENA_SEM_ETNIA, 27, dict(co_raca_cor=5, co_etnia=None)),
        (CIDADAO_SEM_RACA, 28, dict(co_raca_cor=None)),
    ]
    for co_cidadao, n, ajustes in cenarios:
        atendimento(m, novo_cidadao(m, co_cidadao, n, **ajustes), 20261015)

    # Dois procedimentos e dois CIDs no mesmo atendimento: não pode multiplicar linhas
    fan_out = novo_cidadao(m, CIDADAO_FAN_OUT, 29)
    atendimento(m, fan_out, 20261016, procs=(PROC_INDIVIDUAL, PROC_GRUPO), cids=(CID_A, CID_B))

    # Procedimento com código da ficha CDS, que não é SIGTAP, e atendimento só com CIAP (sem CID)
    atendimento(m, normais[0], 20261017, procs=(PROC_CDS,), cids=(1,))

    # Mesma pessoa em dois registros do DW: o segundo sem co_cidadao, só com CNS
    cns_paciente2 = m.tabelas["tb_fat_cidadao_pec"][1]["nu_cns"]
    m.adiciona("tb_fat_cidadao_pec", co_seq_fat_cidadao_pec=FAT_SO_CNS, co_cidadao=None, nu_cns=cns_paciente2)
    atendimento(m, FAT_SO_CNS, 20261018)

    # Fora do escopo: outro mês e outra unidade
    atendimento(m, normais[1], 20260920)
    atendimento(m, normais[2], 20261020, unidade=OUTRA_UNIDADE)

    ficha_procedimento(m, normais[3], 20261021)
    atividade_coletiva(m, 20261022, normais[4:7])
    atividade_coletiva(m, 20261023, normais[7:9], proc=1)  # sem procedimento: não entra

    # Ficha antiga diz "não" e a recente diz "sim": vale a recente
    cad = novo_cidadao(m, CIDADAO_CAD_RECENTE, 30)
    atendimento(m, cad, 20261024)
    cadastro_individual(m, cad, 20260901)
    cadastro_individual(m, cad, 20261001, st_morador_rua=1, st_alcool=1)

    # Ficha mais recente inativa: o cidadão fica sem dado, sem voltar à ficha antiga
    inativo = novo_cidadao(m, CIDADAO_CAD_INATIVO, 31)
    atendimento(m, inativo, 20261025)
    cadastro_individual(m, inativo, 20260901, st_morador_rua=1)
    cadastro_individual(m, inativo, 20261002, st_ficha_inativa=1)

    m.adiciona("tb_cidadao_vinculacao_equipe", co_seq_cidadao_vinculacao_eqp=1, co_cidadao=101,
               nu_cnes="9999974", nu_ine="9999999982", dt_atualizacao_cadastro=dt.datetime(2026, 2, 1, 8))

    # Regras da RAAS: rua, drogas, desfechos e procedimento que só vai para o BPA
    m.adiciona("tb_situacao_rua", co_seq_situacao_rua=1, co_cidadao=102, st_em_situacao_rua=1)
    m.adiciona("tb_condicoes_saude_auto", co_seq_condicoes_saude_auto=1, co_cidadao=103, st_uso_alcool=1,
               st_uso_outras_drogas=0)
    atendimento(m, normais[5], 20261026, cids=(CID_COCAINA,))
    atendimento(m, normais[6], 20261027, alta=1)
    atendimento(m, normais[7], 20261028, encaminhado_caps=1)
    atendimento(m, normais[8], 20261029, procs=(PROC_SO_BPA,))
    obito = novo_cidadao(m, CIDADAO_OBITO, 32, st_faleceu=1, dt_obito=dt.date(2026, 10, 30))
    atendimento(m, obito, 20261029)

    # BPA: articulação (1 por atividade), matriciamento (1 por usuário) e procedimento que aceita C e I
    atividade_coletiva(m, 20261012, normais[0:2], proc=PROC_ARTICULACAO)
    atividade_coletiva(m, 20261013, normais[2:5], proc=PROC_MATRICIAMENTO)
    atividade_coletiva(m, 20261014, [], proc=PROC_MATRICIAMENTO, nu_participantes=4)
    atendimento(m, normais[9], 20261030, procs=(PROC_PSICOTERAPIA,))

    # Casos de erro também em ações de BPA-I
    for co_cidadao in (CIDADAO_CNS_INVALIDO, CIDADAO_SEM_NASCIMENTO, CIDADAO_DUPLICADO_A, CIDADAO_DUPLICADO_B):
        atendimento(m, 5000 + co_cidadao, 20261011, procs=(PROC_SO_BPA,))

    # Unidade sem erros, para gerar arquivo BPA completo
    atendimento(m, normais[3], 20261020, procs=(PROC_SO_BPA,), unidade=OUTRA_UNIDADE)
    atividade_coletiva(m, 20261021, normais[4:6], proc=PROC_ARTICULACAO, unidade=OUTRA_UNIDADE)


def monta_massa():
    m = Massa()
    monta_dimensoes(m)
    monta_dominios(m)
    monta_cenarios(m)
    return m


def conecta():
    import psycopg
    return psycopg.connect(
        host=os.environ.get("SIMULADO_PGHOST", "localhost"),
        port=os.environ.get("SIMULADO_PGPORT", "55432"),
        dbname=os.environ.get("SIMULADO_PGDATABASE", BANCO_ESPERADO),
        user=os.environ.get("SIMULADO_PGUSER", "simulado"),
        password=os.environ.get("SIMULADO_PGPASSWORD", "simulado"),
        connect_timeout=10,
    )


def confirma_banco_simulado(cur):
    cur.execute("SELECT current_database(), to_regclass('public.zz_banco_simulado') IS NOT NULL")
    banco, marcado = cur.fetchone()
    if banco != BANCO_ESPERADO or not marcado:
        sys.exit("Recusado: este não é o banco simulado. Nada foi gravado.")


def grava(cur, massa):
    ordem = list(massa.tabelas)
    cur.execute("TRUNCATE " + ", ".join(ordem) + " CASCADE")
    prioridade = ["tb_uf", "tb_localidade", "tb_fat_cidadao_pec"]
    for tabela in sorted(ordem, key=lambda t: (t not in prioridade, not t.startswith("tb_dim_"))):
        linhas = massa.tabelas[tabela]
        colunas = sorted({c for linha in linhas for c in linha})
        sql = (f"INSERT INTO {tabela} ({', '.join(colunas)}) "
               f"VALUES ({', '.join('%(' + c + ')s' for c in colunas)})")
        cur.executemany(sql, [{c: linha.get(c) for c in colunas} for linha in linhas])


def main():
    massa = monta_massa()
    with conecta() as conn, conn.cursor() as cur:
        confirma_banco_simulado(cur)
        grava(cur, massa)
    total = sum(len(v) for v in massa.tabelas.values())
    print(f"OK: {total} linhas fictícias em {len(massa.tabelas)} tabelas. Esperado: {massa.esperado}")


if __name__ == "__main__":
    main()
