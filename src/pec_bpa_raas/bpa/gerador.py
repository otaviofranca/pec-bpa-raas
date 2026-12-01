"""Transforma os dados do PEC nas linhas do arquivo BPA (BPA-C e BPA-I)."""
import collections

from pec_bpa_raas.bpa import regras
from pec_bpa_raas.core.complementos import falta_no_pec
from pec_bpa_raas.core.controle import controle_bpa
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
    reg_acao,
)
from pec_bpa_raas.core.texto import so_digitos
from pec_bpa_raas.core.validadores import cbo_valido, cid_valido, cns_valido, normaliza_cid, sigtap_valido


def _tem(info, atributo):
    return atributo in info["atributos"]


def _procedimento_valido(acao, sigtap, rel, contagem):
    """Devolve (código, info) ou (None, None), registrando o motivo de ficar de fora."""
    codigo = (acao["procedimento"] or "").strip()
    if not sigtap_valido(codigo):
        rel.aviso(reg_acao(acao), "prd_pa", "PROCEDIMENTO_NAO_SIGTAP")
        contagem["nao_sigtap"] += 1
        return None, None
    if codigo not in sigtap:
        rel.aviso(reg_acao(acao), "prd_pa", "PROCEDIMENTO_FORA_DA_TABELA")
        contagem["fora_da_tabela"] += 1
        return None, None
    return codigo, sigtap[codigo]


def _instrumento(codigo, info, acao, cfg_bpa, rel):
    escolhido = regras.instrumento(codigo, info, cfg_bpa)
    if escolhido not in (regras.CONSOLIDADO, regras.INDIVIDUALIZADO, None):
        rel.erro(reg_acao(acao), "prd_pa", "INSTRUMENTO_INVALIDO")
        return None
    return escolhido


def _valida_cbo(cbo, info, reg, rel, campo="prd_cbo"):
    if not cbo:
        if not _tem(info, "021"):
            rel.erro(reg, campo, "CBO_INVALIDO")
        return
    if not cbo_valido(cbo):
        rel.erro(reg, campo, "CBO_INVALIDO")
    elif info["cbos"] and cbo not in info["cbos"]:
        rel.erro(reg, campo, "CBO_INCOMPATIVEL")


def _idade_consolidado(acao, info, pacientes, reg, rel):
    """Idade só entra no BPA-C quando o SIGTAP exige (atributo 012)."""
    if not _tem(info, "012"):
        return 0
    paciente = pacientes.get(acao.get("id_fat_cidadao"))
    if not paciente or paciente["data_nascimento"] is None:
        rel.erro(reg, "prd_idade", "IDADE_OBRIGATORIA")
        return 0
    return regras.idade_em(paciente["data_nascimento"], acao["data_aaaammdd"])


def classifica(dados, sigtap, cfg_bpa, rel):
    """Separa a produção em consolidado {(cbo, proc, idade): qtd} e lista de ações individuais."""
    consolidado, individuais, contagem = collections.Counter(), [], collections.Counter()
    for acao in dados["acoes"]:
        codigo, info = _procedimento_valido(acao, sigtap, rel, contagem)
        if codigo is None:
            continue
        destino = _instrumento(codigo, info, acao, cfg_bpa, rel)
        if destino is None:
            contagem["outro_instrumento"] += 1
        elif destino == regras.INDIVIDUALIZADO:
            individuais.append(acao)
        elif not (acao["origem"] == "COL" and regras.conta_por_atividade(codigo, info, cfg_bpa)):
            _soma_consolidado(consolidado, acao, codigo, info, dados["pacientes"], 1, rel)
    for atividade in dados["atividades"]:
        codigo, info = _procedimento_valido(atividade, sigtap, rel, collections.Counter())
        if codigo is None:
            continue
        destino = _instrumento(codigo, info, atividade, cfg_bpa, rel)
        if destino == regras.INDIVIDUALIZADO and not atividade["linhas_participantes"]:
            rel.aviso(reg_acao(atividade), "prd_pa", "ATIVIDADE_SEM_PARTICIPANTE")
            contagem["sem_participante"] += 1
        if destino != regras.CONSOLIDADO:
            continue
        por_atividade = regras.conta_por_atividade(codigo, info, cfg_bpa)
        if por_atividade or not atividade["linhas_participantes"]:
            quantidade = regras.quantidade_atividade(atividade, codigo, cfg_bpa)
            _soma_consolidado(consolidado, atividade, codigo, info, dados["pacientes"], quantidade, rel)
    return consolidado, individuais, contagem


def _soma_consolidado(consolidado, acao, codigo, info, pacientes, quantidade, rel):
    reg = reg_acao(acao)
    cbo = (acao["cbo"] or "").strip()
    _valida_cbo(cbo, info, reg, rel)
    idade = _idade_consolidado(acao, info, pacientes, reg, rel)
    consolidado[(cbo, codigo, idade)] += quantidade


def _paginas(itens, limite, rel, registro):
    """Numera (folha, sequência) de 001/01 em diante, respeitando o limite por folha."""
    for indice, item in enumerate(itens):
        folha, seq = indice // limite + 1, indice % limite + 1
        if folha > regras.MAX_FOLHAS:
            rel.erro(registro, "prd_flh", "FOLHA_EXCEDIDA")
            return
        yield folha, seq, item


def _consolidado_corrigido(consolidado, cfg, competencia, sigtap, rel, correcoes):
    """Aplica as correções linha a linha e junta de novo as que ficaram iguais em CBO, procedimento e idade."""
    limite = regras.LINHAS_POR_FOLHA[regras.CONSOLIDADO]
    juntas = collections.Counter()
    for folha, seq, (cbo, codigo, idade) in _paginas(sorted(consolidado), limite, rel, "bpa_c"):
        valores = {"prd_cnes": cfg["cnes"], "prd_cmp": competencia, "prd_cbo": cbo, "prd_flh": str(folha), "prd_seq": str(seq),
                   "prd_pa": codigo, "prd_idade": str(idade), "prd_qt": str(consolidado[(cbo, codigo, idade)]),
                   "prd_org": cfg["bpa"]["org"]}
        v = correcoes.aplica(f"bpac:{cbo}:{codigo}:{idade}", valores, f"bpa_c:{folha:03d}:{seq:02d}", rel, sigtap, tipo="BPA-C")
        quantidade = str(v["prd_qt"])
        resto = (v["prd_cbo"], v["prd_pa"], str(v["prd_idade"]).zfill(3), v["prd_org"], v["prd_cnes"], v["prd_cmp"])
        juntas[resto] += int(quantidade) if quantidade.isdigit() else 0
    return juntas


def linhas_consolidado(consolidado, cfg, competencia, layout, rel, correcoes=None, sigtap=None):
    linhas, folhas, somas = [], set(), []
    limite = regras.LINHAS_POR_FOLHA[regras.CONSOLIDADO]
    juntas = _consolidado_corrigido(consolidado, cfg, competencia, sigtap, rel, correcoes or Correcoes())
    for folha, seq, chave in _paginas(sorted(juntas), limite, rel, "bpa_c"):
        cbo, codigo, idade, org, cnes, cmp = chave
        valores = {"prd_cnes": cnes, "prd_cmp": cmp, "prd_cbo": cbo, "prd_flh": str(folha), "prd_seq": str(seq),
                   "prd_pa": codigo, "prd_idade": idade, "prd_qt": str(juntas[chave]), "prd_org": org}
        linhas.append(monta_linha(layout["02"], valores, f"bpa_c:{folha:03d}:{seq:02d}", rel))
        folhas.add(folha)
        somas.append((codigo, juntas[chave]))
    return linhas, folhas, somas


def _cid_da_acao(acao, grupo, dados, info, reg, rel):
    """Prefere o CID do mesmo atendimento; senão, o mais recente do paciente na competência."""
    linhas = sorted((c for i in grupo["ids_fat"] for c in dados["cids"].get(i, [])),
                    key=lambda c: (c["data_aaaammdd"], c["id_tecnico"]))
    mesmas = [c for c in linhas if acao.get("id_atendimento") and c["id_atendimento"] == acao["id_atendimento"]]
    aceitos = set(info.get("cids") or ())

    def compativeis(lista):
        return [c for c in lista if normaliza_cid(c["cid"]) in aceitos]
    candidatas = compativeis(mesmas) or compativeis(linhas) or mesmas or linhas
    if not candidatas:
        if _tem(info, "048"):
            rel.erro(reg, "prd_cid", "CID_OBRIGATORIO")
        else:
            rel.aviso(reg, "prd_cid", "CID_AUSENTE")
        return ""
    cid = normaliza_cid(candidatas[-1]["cid"])
    if not cid_valido(cid):
        rel.erro(reg, "prd_cid", "CID_INVALIDO")
    return cid


def _obrigatorio(valor, reg, campo, rel):
    """Dados que o manual do BPA-I exige, embora o layout não marque."""
    if not valor:
        rel.erro(reg, campo, "CAMPO_OBRIGATORIO")
    return valor


def _etnia(paciente, raca, reg, rel):
    if raca != "05":
        return ""
    if not paciente["etnia_cadsus"]:
        rel.erro(reg, "prd_etnia", "ETNIA_OBRIGATORIA")
    return paciente["etnia_cadsus"]


def _documentos(paciente, info, reg, rel):
    """CPF ou CNS, nunca os dois. Sem nenhum, bloqueia; o atributo 058 do SIGTAP exige o CPF."""
    cns, cpf = identifica(paciente, reg, rel, "prd_cnspac", "prd_cpf_pcnte")
    if _tem(info, "058") and not cpf:
        rel.erro(reg, "prd_cpf_pcnte", "CAMPO_OBRIGATORIO")
    return cns, cpf


def _servico(info, cfg_bpa, reg, rel):
    servico, classe = regras.servico_classificacao(info, cfg_bpa["servico_classificacao_preferida"])
    if servico is None and _tem(info, "038"):
        rel.erro(reg, "prd_srv", "SERVICO_INDEFINIDO")
    return servico, classe


def valores_individual(acao, grupo, folha, seq, co_cidadao, dados, sigtap, cfg, competencia, rel):
    paciente, cfg_bpa, reg = grupo["paciente"], cfg["bpa"], reg_acao(acao)
    codigo, info = acao["procedimento"].strip(), sigtap[acao["procedimento"].strip()]
    cbo, cns_prof = (acao["cbo"] or "").strip(), so_digitos(acao["cns_profissional"])
    _valida_cbo(cbo, info, reg, rel)
    if not cns_valido(cns_prof):
        rel.erro(reg, "prd_cnsmed", "CNS_PROFISSIONAL_INVALIDO")
    cns, cpf = _documentos(paciente, info, f"paciente:{co_cidadao}", rel)
    nasc = _obrigatorio(paciente["data_nascimento"], reg, "prd_dtnasc", rel)
    municipio = _obrigatorio(codigo_municipio(paciente, reg, rel, "prd_ibge"), reg, "prd_ibge", rel)
    sexo = _obrigatorio((paciente["sexo"] or "")[:1], reg, "prd_sexo", rel)
    raca = paciente["raca_ms"] or "99"
    servico, classe = _servico(info, cfg_bpa, reg, rel)
    cadastro = dados["cadastros"].get(co_cidadao)
    cid = _cid_da_acao(acao, grupo, dados, info, reg, rel)
    confere_cid(info, cid, reg, "prd_cid", rel)
    confere_sexo_idade(info, paciente, acao["data_aaaammdd"], reg, "prd_pa", rel)
    return {
        "prd_cnes": cfg["cnes"], "prd_cmp": competencia, "prd_cnsmed": cns_prof, "prd_cbo": cbo,
        "prd_dtaten": str(acao["data_aaaammdd"]), "prd_flh": str(folha), "prd_seq": str(seq), "prd_pa": codigo,
        "prd_cnspac": cns, "prd_sexo": sexo, "prd_ibge": municipio[:6], "prd_cid": cid,
        "prd_idade": str(regras.idade_em(nasc, acao["data_aaaammdd"])) if nasc else "0", "prd_qt": "1",
        "prd_caten": cfg_bpa["carater_padrao"], "prd_org": cfg_bpa["org"],
        "prd_nmpac": _obrigatorio(paciente["nome"], reg, "prd_nmpac", rel),
        "prd_dtnasc": nasc.strftime("%Y%m%d") if nasc else "", "prd_raca": raca, "prd_etnia": _etnia(paciente, raca, reg, rel),
        "prd_nac": cfg_bpa["nacionalidade_padrao"], "prd_srv": servico, "prd_clf": classe,
        "prd_cep_pcnte": cep_do_paciente(paciente, reg, rel, "prd_cep_pcnte"),
        "prd_lograd_pcnte": paciente["tipo_logradouro_dne"], "prd_end_pcnte": paciente["logradouro"],
        "prd_compl_pcnte": paciente["complemento"], "prd_num_pcnte": None if paciente["sem_numero"] == 1 else paciente["numero"],
        "prd_bairro_pcnte": paciente["bairro"],
        "prd_ddtel_pcnte": so_digitos(paciente["celular"] or paciente["telefone_contato"] or paciente["telefone_residencial"]),
        "prd_email_pcnte": paciente["email"], "prd_ine": (acao["ine"] or "").strip() if cfg_bpa["preenche_ine"] else "", "prd_cpf_pcnte": cpf,
        "prd_situacao_rua": regras.situacao_rua_bpa(dados["situacao_rua"].get(co_cidadao), cadastro, competencia),
        "prd_sem_cpf": regras.sem_cpf_bpa(paciente["sem_cpf"], competencia),
    }


def linhas_individual(acoes, dados, sigtap, cfg, competencia, layout, rel, correcoes):
    """A folha do BPA-I é por profissional e CBO, com numeração própria.

    Cada folha de cada profissional conta no total do cabeçalho, como faz o BPA-Mag 05.00.
    """
    grupos = agrupa_por_pessoa(acoes, dados["pacientes"], rel, campo="prd_cnspac")
    aponta_duplicados(grupos, rel, "prd_cnspac", "prd_cpf_pcnte")
    por_id = {}
    for co_cidadao, grupo in grupos.items():
        confere_quantidade(grupo["acoes"], sigtap, f"paciente:{co_cidadao}", "prd_pa", rel)
        for acao in grupo["acoes"]:
            por_id[reg_acao(acao)] = (acao, co_cidadao, grupo)
    por_profissional = collections.defaultdict(list)
    for acao, _, _ in por_id.values():
        chave = f"bpai:{reg_acao(acao)}"  # a folha é do profissional e CBO já corrigidos
        por_profissional[(correcoes.valor(chave, "prd_cnsmed", so_digitos(acao["cns_profissional"])),
                          correcoes.valor(chave, "prd_cbo", (acao["cbo"] or "").strip()))].append(acao)
    linhas, folhas, somas = [], set(), []
    limite = regras.LINHAS_POR_FOLHA[regras.INDIVIDUALIZADO]
    for chave in sorted(por_profissional):
        ordenadas = sorted(por_profissional[chave], key=lambda a: (a["data_aaaammdd"], a["origem"], a["id_tecnico"]))
        for folha, seq, acao in _paginas(ordenadas, limite, rel, "bpa_i"):
            _, co_cidadao, grupo = por_id[reg_acao(acao)]
            valores = valores_individual(acao, grupo, folha, seq, co_cidadao, dados, sigtap, cfg, competencia, rel)
            valores = correcoes.aplica(f"bpai:{reg_acao(acao)}", valores, reg_acao(acao), rel, sigtap,
                                       tambem=(f"paciente:{co_cidadao}",), tipo="BPA-I", co_cidadao=co_cidadao,
                                       pec_sem_documento=falta_no_pec(grupo["paciente"]))
            linhas.append(monta_linha(layout["03"], valores, reg_acao(acao), rel))
            folhas.add((chave, folha))
            quantidade = str(valores["prd_qt"])
            somas.append((valores["prd_pa"], int(quantidade) if quantidade.isdigit() else 0))
    return linhas, folhas, somas


def _cabecalho(linhas_dados, folhas, controle, cfg, competencia):
    """cbc-lin inclui o cabeçalho, como nos 9 arquivos reais analisados."""
    return {"cbc_mvm": competencia, "cbc_lin": str(linhas_dados + 1), "cbc_flh": str(folhas), "cbc_smt_vrf": str(controle),
            "cbc_rsp": cfg["orgao_responsavel"], "cbc_sgl": cfg["sigla"], "cbc_cgccpf": cfg["cnpj"], "cbc_dst": cfg["destino_nome"],
            "cbc_dst_in": cfg["destino_indicador"], "cbc_versao": cfg["bpa"]["versao_sistema"]}


def monta_remessa(dados, cfg, competencia, sigtap, layout, rel, correcoes=None):
    """Devolve (linhas com CR+LF, contagens). Problemas ficam em `rel`."""
    competencia = str(competencia)
    correcoes = correcoes or Correcoes()
    consolidado, individuais, contagem = classifica(dados, sigtap, cfg["bpa"], rel)
    linhas_c, folhas_c, somas_c = linhas_consolidado(consolidado, cfg, competencia, layout, rel, correcoes, sigtap)
    linhas_i, folhas_i, somas_i = linhas_individual(individuais, dados, sigtap, cfg, competencia, layout, rel, correcoes)
    correcoes.confere_todas(rel, "bpac:")
    correcoes.confere_todas(rel, "bpai:")
    corpo = linhas_c + linhas_i
    controle = controle_bpa(somas_c + somas_i)
    cabecalho = monta_linha(layout["01"], _cabecalho(len(corpo), len(folhas_c) + len(folhas_i), controle, cfg, competencia),
                            "cabecalho", rel)
    contagem.update(linhas_c=len(linhas_c), linhas_i=len(linhas_i), quantidade_c=sum(consolidado.values()))
    return [cabecalho] + corpo, contagem
