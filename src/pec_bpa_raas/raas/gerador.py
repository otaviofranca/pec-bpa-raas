"""Transforma os dados extraídos do PEC nas linhas do arquivo RAAS."""
import collections
import datetime as dt

from pec_bpa_raas.core.banco import limites_competencia
from pec_bpa_raas.core.complementos import falta_no_pec
from pec_bpa_raas.core.controle import controle_raas
from pec_bpa_raas.core.glosas import Correcoes
from pec_bpa_raas.core.layout import monta_linha
from pec_bpa_raas.core.producao import (
    agrupa_por_pessoa,
    aponta_duplicados,
    cep_do_paciente,
    codigo_municipio,
    confere_cid,
    confere_quantidade,
    confere_sexo_idade,
    identifica,
)
from pec_bpa_raas.core.producao import reg_acao as _reg_acao
from pec_bpa_raas.core.sigtap import RAAS_PSICOSSOCIAL
from pec_bpa_raas.core.texto import so_digitos
from pec_bpa_raas.core.validadores import cbo_valido, cid_valido, cns_valido, normaliza_cid, sigtap_valido
from pec_bpa_raas.raas import regras


def seleciona_acoes(acoes, sigtap, rel):
    """Mantém só o que o SIGTAP registra em RAAS-PSI. O resto vai ao relatório ou ao BPA."""
    selecionadas, contagem = [], collections.Counter()
    for acao in acoes:
        codigo = (acao["procedimento"] or "").strip()
        if not sigtap_valido(codigo):
            rel.aviso(_reg_acao(acao), "ras_acao", "PROCEDIMENTO_NAO_SIGTAP")
            contagem["nao_sigtap"] += 1
        elif codigo not in sigtap:
            rel.aviso(_reg_acao(acao), "ras_acao", "PROCEDIMENTO_FORA_DA_TABELA")
            contagem["fora_da_tabela"] += 1
        elif RAAS_PSICOSSOCIAL not in sigtap[codigo]["instrumentos"]:
            contagem["outro_instrumento"] += 1
        else:
            selecionadas.append(acao)
    return selecionadas, contagem


def _cids_aceitos(grupo, sigtap):
    """CIDs que o SIGTAP aceita em todas as ações do paciente; vazio se não houver lista."""
    listas = [set(sigtap[a["procedimento"].strip()].get("cids") or ()) for a in grupo["acoes"]]
    listas = [linha for linha in listas if linha]
    return set.intersection(*listas) if listas else set()


def _linhas_cid(co_cidadao, grupo, dados, reg, rel, aceitos):
    """CIDs do mês. Sem nenhum, usa só o mais recente do histórico na unidade, com aviso."""
    do_mes = sorted((c for i in grupo["ids_fat"] for c in dados["cids"].get(i, [])),
                    key=lambda c: (c["data_aaaammdd"], c["id_tecnico"]))
    if do_mes:
        return do_mes
    validos = [c for c in dados["cids_historico"].get(co_cidadao, []) if cid_valido(normaliza_cid(c["cid"]))]
    if not validos:
        return []
    rel.aviso(reg, "pap_cidp", "CID_DO_HISTORICO")
    return [max(validos, key=lambda c: (not aceitos or normaliza_cid(c["cid"]) in aceitos, c["data_aaaammdd"], c["id_tecnico"]))]


def _cids(linhas, reg, rel, aceitos):
    """O mais recente aceito pelo SIGTAP vira principal; os demais distintos são secundários."""
    distintos = []
    for linha in reversed(linhas):
        cid = normaliza_cid(linha["cid"])
        if not cid_valido(cid):
            rel.erro(reg, "pap_cidp", "CID_INVALIDO")
        elif cid not in distintos:
            distintos.append(cid)
    if aceitos:
        distintos.sort(key=lambda c: c not in aceitos)
    return distintos + [None] * 4


def _nome_responsavel(paciente, nasc, fim):
    if regras.maior_de_idade(nasc, fim):
        return paciente["nome"]
    return paciente["nome_responsavel"] or paciente["nome_mae"]


def _etnia(paciente, raca, reg, rel):
    if raca != "05":
        return ""
    if not paciente["etnia_cadsus"]:
        rel.erro(reg, "ras_etnia", "ETNIA_OBRIGATORIA")
    return paciente["etnia_cadsus"]


def _telefone_principal(paciente):
    return (paciente["telefone_contato"] or paciente["telefone_residencial"] or paciente["celular"])


def _data(valor):
    return valor.strftime("%Y%m%d") if valor else ""


def _admissao(grupo, dados, reg, rel):
    """Data da primeira consulta do paciente no CAPS, nunca posterior ao primeiro atendimento.

    A consulta também é um atendimento, então vale a data mais antiga de qualquer ficha, em todo o histórico:
    é a que não fica depois de nenhuma ação nem muda de um mês para o outro. Avisa quando ela não é a de uma
    consulta (atendimento individual), por não haver consulta ou por haver atendimento anterior a ela.
    """
    datas = [dados["primeira_acao"][i] for i in grupo["ids_fat"] if i in dados["primeira_acao"]]
    datas += [a["data_aaaammdd"] for a in grupo["acoes"]]
    admissao = min(datas)
    consultas = [dados["primeira_consulta"][i] for i in grupo["ids_fat"] if i in dados["primeira_consulta"]]
    consultas += [a["data_aaaammdd"] for a in grupo["acoes"] if a["origem"] == "FAI"]
    if not consultas:
        rel.aviso(reg, "ras_dtiinval", "ADMISSAO_SEM_CONSULTA")
    elif admissao < min(consultas):
        rel.aviso(reg, "ras_dtiinval", "ADMISSAO_ANTES_DA_CONSULTA")
    return str(admissao)


def _desfecho(grupo, dados, inicio, fim, pelas_condutas):
    """Sem `pelas_condutas`, só o óbito do cadastro muda o destino; o resto é permanência."""
    linhas = sorted((d for i in grupo["ids_fat"] for d in dados["desfechos"].get(i, [])),
                    key=lambda d: (d["data_aaaammdd"], d["id_tecnico"])) if pelas_condutas else []
    return regras.destino(grupo["paciente"], linhas, inicio, fim)


def valores_paciente(co_cidadao, grupo, dados, cfg, competencia, sigtap, rel):
    paciente, cfg_raas = grupo["paciente"], cfg["raas"]
    reg = f"paciente:{co_cidadao}"
    inicio, fim = limites_competencia(competencia)
    fim_data = dt.datetime.strptime(str(fim), "%Y%m%d").date()
    cns, cpf = identifica(paciente, reg, rel, "ras_cnspct", "ras_cpfpct")
    aceitos = _cids_aceitos(grupo, sigtap)
    linhas_cid = _linhas_cid(co_cidadao, grupo, dados, reg, rel, aceitos)
    cids = _cids(linhas_cid, reg, rel, aceitos)
    cadastro, condicoes = dados["cadastros"].get(co_cidadao), dados["condicoes"].get(co_cidadao)
    drogas = regras.tipos_de_droga([normaliza_cid(c["cid"]) for c in linhas_cid], cadastro, condicoes)
    destino, conclusao = _desfecho(grupo, dados, inicio, fim, cfg_raas.get("destino_pelas_condutas", True))
    cobertura, cnes_esf = regras.cobertura_esf(dados["vinculos"].get(co_cidadao), cfg_raas["siglas_equipe_esf"])
    raca = paciente["raca_ms"]
    sem_numero = paciente["sem_numero"] == 1
    municipio = codigo_municipio(paciente, reg, rel, "ras_munpcnte")
    if cfg_raas.get("municipio_sem_dv"):  # 6 dígitos; o campo de 7 fica com espaço no fim
        municipio = municipio[:6]
    return {
        "ras_coduf": cfg["uf_ibge"], "ras_cmp": competencia, "ras_codcnes": cfg["cnes"], "ras_cnspct": cns,
        "ras_dtiinval": _admissao(grupo, dados, reg, rel), "ras_nomepcnte": paciente["nome"], "ras_nomemae": paciente["nome_mae"],
        "ras_logpcnte": paciente["logradouro"], "ras_numpcnte": None if sem_numero else paciente["numero"],
        "ras_cplpcnte": paciente["complemento"], "ras_ceppcnte": cep_do_paciente(paciente, reg, rel, "ras_ceppcnte"),
        "ras_munpcnte": municipio, "ras_datanascim": _data(paciente["data_nascimento"]),
        "ras_sexopcnte": (paciente["sexo"] or "")[:1], "ras_raca": raca,
        "ras_nomeresp": _nome_responsavel(paciente, paciente["data_nascimento"], fim_data),
        "ras_nascpcnte": cfg_raas["nacionalidade_padrao"],
        "ras_etnia": _etnia(paciente, raca, reg, rel), "ras_telefone": so_digitos(_telefone_principal(paciente)),
        "ras_celular": so_digitos(paciente["celular"]),
        "ras_motsaida": cfg_raas["motivo_saida_por_destino"].get(destino), "ras_dtobitoalta": conclusao,
        "pap_cidp": cids[0], "pap_cids1": cids[1], "pap_cids2": cids[2], "pap_cids3": cids[3],
        "ras_carate": cfg_raas.get("carater_padrao"), "ras_origempcn": cfg_raas["origem_padrao"], "ras_cobertura_esf": cobertura, "ras_cnes_esd": cnes_esf,
        "ras_total_acoes": str(len(grupo["acoes"])), "ras_dest_paciente": destino, "ras_org": cfg_raas["org_linha_15"],
        "ras_situacao_rua": regras.em_situacao_rua(dados["situacao_rua"].get(co_cidadao), cadastro),
        "ras_usu_droga": "S" if drogas else "N", "ras_usu_tipo_droga": drogas, "ras_autorizacao": None,
        "ras_bairro": paciente["bairro"], "ras_cod_logradouro": paciente["tipo_logradouro_dne"],
        "ras_email": paciente["email"], "ras_cpfpct": cpf,
        "ras_pct_sem_cpf_rgc": "S" if paciente["sem_cpf"] == 1 else "N",
    }


def _local(acao, cfg_raas):
    if cfg_raas.get("local_padrao"):
        return cfg_raas["local_padrao"]
    if acao["origem"] == "COL":
        return cfg_raas["local_atividade_coletiva"]
    return cfg_raas["local_por_descricao"].get((acao["local_atendimento"] or "").strip().upper())


def valores_acao(acao, folha, sigtap, cfg_raas, rel):
    reg, info = _reg_acao(acao), sigtap[acao["procedimento"].strip()]
    cbo, cns = (acao["cbo"] or "").strip(), so_digitos(acao["cns_profissional"])
    if not cbo_valido(cbo):
        rel.erro(reg, "ras_cbo", "CBO_INVALIDO")
    elif info.get("cbos") and cbo not in info["cbos"]:
        rel.erro(reg, "ras_cbo", "CBO_INCOMPATIVEL")
    if not cns_valido(cns):
        rel.erro(reg, "ras_cns", "CNS_PROFISSIONAL_INVALIDO")
    if info["exige_autorizacao"]:  # Atributo 036 do SIGTAP; o PEC não guarda o número.
        rel.erro(reg, "ras_autorizacao", "AUTORIZACAO_OBRIGATORIA")
    classe = regras.classificacao(info, cfg_raas["classificacao_preferida"])
    if classe is None:
        rel.erro(reg, "ras_class", "CLASSIFICACAO_INDEFINIDA")
    local = _local(acao, cfg_raas)
    if local is None:
        rel.erro(reg, "ras_local_realizacao", "LOCAL_SEM_REGRA")
    comuns = {c: folha[c] for c in ("ras_coduf", "ras_cmp", "ras_codcnes", "ras_cnspct", "ras_dtiinval", "ras_cpfpct")}
    return {**comuns, "ras_acao": acao["procedimento"].strip(), "ras_cbo": cbo, "ras_cns": cns,
            "ras_dtexec": str(acao["data_aaaammdd"]), "ras_srv": regras.SERVICO_PSICOSSOCIAL, "ras_class": classe,
            "ras_qtd": "1", "ras_org": cfg_raas["org_linha_16"], "ras_local_realizacao": local}


def _cabecalho(folhas, controle, cfg, competencia, data_geracao):
    raas = cfg["raas"]
    return {"cbc_mvm": competencia, "cbc_lin": str(folhas), "cbc_smt_vrf": str(controle),
            "cbc_rsp": cfg["orgao_responsavel"], "cbc_sgl": cfg["sigla"], "cbc_cgccpf": cfg["cnpj"],
            "cbc_dst": cfg["destino_nome"], "cbc_dst_in": cfg["destino_indicador"],
            "cbc_dtger": data_geracao.strftime("%Y%m%d"), "cbc_versao": raas["versao_sistema"],
            "cbc_bdversao": raas["versao_bdsia"]}


def monta_remessa(dados, cfg, competencia, sigtap, layout, rel, data_geracao, correcoes=None):
    """Devolve (linhas com CR+LF, contagens). Problemas ficam em `rel`."""
    competencia = str(competencia)
    correcoes = correcoes or Correcoes()
    acoes, contagem = seleciona_acoes(dados["acoes"], sigtap, rel)
    grupos = agrupa_por_pessoa(acoes, dados["pacientes"], rel)
    aponta_duplicados(grupos, rel, "ras_cnspct", "ras_cpfpct")
    corpo, somas_acoes, somas_pacientes = [], [], []
    for co_cidadao in sorted(grupos):
        grupo = grupos[co_cidadao]
        chave = f"raas:{co_cidadao}"
        folha = valores_paciente(co_cidadao, grupo, dados, cfg, competencia, sigtap, rel)
        folha = correcoes.aplica(chave, folha, f"paciente:{co_cidadao}", rel, sigtap, tipo="RAAS", co_cidadao=co_cidadao,
                                 pec_sem_documento=falta_no_pec(grupo["paciente"]))
        corpo.append(monta_linha(layout["15"], folha, f"paciente:{co_cidadao}", rel))
        somas_pacientes.append((cfg["cnes"], folha["ras_cnspct"] or "0"))
        confere_quantidade(grupo["acoes"], sigtap, f"paciente:{co_cidadao}", "ras_acao", rel)
        for acao in grupo["acoes"]:
            info, reg = sigtap[acao["procedimento"].strip()], _reg_acao(acao)
            confere_sexo_idade(info, grupo["paciente"], acao["data_aaaammdd"], reg, "ras_acao", rel)
            confere_cid(info, folha["pap_cidp"], reg, "pap_cidp", rel)
            valores = valores_acao(acao, folha, sigtap, cfg["raas"], rel)
            valores = correcoes.aplica(f"{chave}:{reg}", valores, reg, rel, sigtap, tipo="RAAS-ACAO", paciente=chave)
            corpo.append(monta_linha(layout["16"], valores, reg, rel))
            quantidade = str(valores["ras_qtd"])  # correção inválida já virou erro na montagem da linha
            somas_acoes.append((valores["ras_acao"], quantidade if quantidade.isdigit() else "0"))
    correcoes.confere_todas(rel, "raas:")
    controle = controle_raas(somas_acoes, somas_pacientes)
    valores_cab = _cabecalho(len(grupos), controle, cfg, competencia, data_geracao)
    linhas = [monta_linha(layout["01"], valores_cab, "cabecalho", rel)] + corpo
    contagem.update(folhas=len(grupos), acoes=len(somas_acoes))
    return linhas, contagem
