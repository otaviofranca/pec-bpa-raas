"""Regras de produção comuns a RAAS e BPA."""
import collections
import datetime as dt

from pec_bpa_raas.core.texto import so_digitos
from pec_bpa_raas.core.validadores import cns_valido, cpf_valido, dv_ibge, ibge_valido


def reg_acao(acao):
    return f"acao:{acao['origem']}:{acao['id_tecnico']}"


def restringe_procedimentos(dados, permitidos, rel):
    """Deixa só os procedimentos da lista da unidade; o resto vira aviso. Sem lista, não filtra."""
    if not permitidos:
        return
    for chave in ("acoes", "atividades"):
        mantidas = []
        for item in dados[chave]:
            if (item["procedimento"] or "").strip() in permitidos:
                mantidas.append(item)
            else:
                rel.aviso(reg_acao(item), "procedimento", "PROCEDIMENTO_FORA_DA_LISTA")
        dados[chave] = mantidas


SEM_LIMITE = 9999  # Valor do SIGTAP para idade ou quantidade que não se aplica.


def meses_completos(nascimento, aaaammdd):
    data = dt.datetime.strptime(str(aaaammdd), "%Y%m%d").date()
    meses = (data.year - nascimento.year) * 12 + data.month - nascimento.month
    return meses - 1 if data.day < nascimento.day else meses


def confere_sexo_idade(info, paciente, aaaammdd, reg, campo, rel):
    """Compara o paciente com o sexo e a faixa de idade (em meses) do SIGTAP."""
    sexo = (paciente["sexo"] or "")[:1].upper()
    if info.get("sexo") in ("M", "F") and sexo and sexo != info["sexo"]:
        rel.erro(reg, campo, "SEXO_INCOMPATIVEL")
    maximo = info.get("idade_max", SEM_LIMITE)
    if paciente["data_nascimento"] and maximo != SEM_LIMITE:
        if not info.get("idade_min", 0) <= meses_completos(paciente["data_nascimento"], aaaammdd) <= maximo:
            rel.erro(reg, campo, "IDADE_INCOMPATIVEL")


def confere_cid(info, cid, reg, campo, rel):
    """Só confere procedimento que tem lista de CIDs no SIGTAP."""
    if cid and info.get("cids") and cid not in info["cids"]:
        rel.erro(reg, campo, "CID_INCOMPATIVEL")


def confere_quantidade(acoes, sigtap, reg, campo, rel):
    """Acima do máximo mensal do SIGTAP o arquivo continua válido, mas o excedente pode ser glosado."""
    por_procedimento = collections.Counter(a["procedimento"].strip() for a in acoes)
    for codigo, quantidade in por_procedimento.items():
        maximo = sigtap[codigo].get("qt_maxima", SEM_LIMITE)
        if maximo != SEM_LIMITE and quantidade > maximo:
            rel.aviso(reg, campo, "QUANTIDADE_ACIMA_DO_MAXIMO")


def agrupa_por_pessoa(acoes, pacientes, rel, campo="ras_cnspct"):
    """Junta os registros do DW da mesma pessoa."""
    grupos = {}
    for acao in acoes:
        paciente = pacientes.get(acao["id_fat_cidadao"])
        if not paciente or paciente["co_cidadao"] is None:
            rel.erro(reg_acao(acao), campo, "PACIENTE_NAO_LOCALIZADO")
            continue
        grupo = grupos.setdefault(paciente["co_cidadao"], {"paciente": paciente, "acoes": [], "ids_fat": set()})
        grupo["acoes"].append(acao)
        grupo["ids_fat"].add(acao["id_fat_cidadao"])
    return grupos


def aponta_duplicados(grupos, rel, campo_cns, campo_cpf):
    """Mesmo CNS ou CPF em cidadãos diferentes bloqueia todos eles."""
    for campo, nome_layout in (("cns", campo_cns), ("cpf", campo_cpf)):
        donos = collections.defaultdict(set)
        for co_cidadao, grupo in grupos.items():
            documento = so_digitos(grupo["paciente"][campo])
            if documento:
                donos[documento].add(co_cidadao)
        for cidadaos in donos.values():
            if len(cidadaos) > 1:
                for co_cidadao in sorted(cidadaos):
                    rel.erro(f"paciente:{co_cidadao}", nome_layout, "PACIENTE_DUPLICADO")


def identifica(paciente, reg, rel, campo_cns, campo_cpf):
    """Devolve (cns, cpf) com um só preenchido. CPF válido tem prioridade; sem ele, vale o CNS."""
    cns, cpf = so_digitos(paciente["cns"]), so_digitos(paciente["cpf"])
    if cpf and cpf_valido(cpf):
        return "", cpf
    if cns and cns_valido(cns):
        if cpf:
            rel.aviso(reg, campo_cpf, "CPF_INVALIDO")
        return cns, ""
    if cpf:
        rel.erro(reg, campo_cpf, "CPF_INVALIDO")
        return "", cpf
    if cns:
        rel.erro(reg, campo_cns, "CNS_INVALIDO")
        return cns, ""
    rel.erro(reg, campo_cns, "SEM_DOCUMENTO")
    return "", ""


def codigo_municipio(paciente, reg, rel, campo):
    """Devolve o código IBGE com 7 dígitos, ou vazio."""
    codigo = so_digitos(paciente["municipio_ibge"])
    if not codigo:
        return ""
    if not ibge_valido(codigo):
        rel.erro(reg, campo, "IBGE_INVALIDO")
        return codigo
    return codigo if len(codigo) == 7 else codigo + dv_ibge(codigo)


def cep_do_paciente(paciente, reg, rel, campo):
    cep = so_digitos(paciente["cep"])
    if cep and len(cep) != 8:
        rel.erro(reg, campo, "CEP_INVALIDO")
    return cep
