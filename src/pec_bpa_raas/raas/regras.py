"""Regras explícitas para campos da RAAS sem coluna direta no PEC.

Documentadas em docs/especificacao/mapeamento_raas.md (status REGRA) e em docs/decisoes.md,
sujeitas à aprovação da FMS.
"""
PERMANENCIA, OUTRO_CAPS, ALTA, OBITO = "00", "01", "03", "04"
OUTRAS_DROGAS_CID = {"F11", "F12", "F13", "F15", "F16", "F18", "F19"}
SERVICO_PSICOSSOCIAL = "115"


def _marcado(valor):
    return valor == 1


def tipos_de_droga(cids, cadastro, condicoes):
    """Devolve combinação de A, C e O. Tabaco (F17) não entra.

    F14 é cocaína em geral e foi adotado como crack (C). A marca genérica de
    "outra droga" só vira O quando nenhum CID já explicar o uso.
    """
    prefixos = {c[:3] for c in cids}
    tipos = set()
    if "F10" in prefixos:
        tipos.add("A")
    if "F14" in prefixos:
        tipos.add("C")
    if prefixos & OUTRAS_DROGAS_CID:
        tipos.add("O")
    cadastro, condicoes = cadastro or {}, condicoes or {}
    if _marcado(cadastro.get("st_alcool")) or _marcado(condicoes.get("st_uso_alcool")):
        tipos.add("A")
    outra = _marcado(cadastro.get("st_outra_droga")) or _marcado(condicoes.get("st_uso_outras_drogas"))
    if outra and not tipos & {"C", "O"}:
        tipos.add("O")
    return "".join(t for t in "ACO" if t in tipos)


def em_situacao_rua(situacao, cadastro):
    registro = _marcado((situacao or {}).get("st_em_situacao_rua"))
    return "S" if registro or _marcado((cadastro or {}).get("st_morador_rua")) else "N"


def destino(paciente, desfechos, inicio, fim):
    """Devolve (código do destino, data de conclusão AAAAMMDD ou None)."""
    obito = paciente.get("data_obito")
    if paciente.get("faleceu") == 1 and obito and inicio <= int(obito.strftime("%Y%m%d")) <= fim:
        return OBITO, obito.strftime("%Y%m%d")
    altas = [d for d in desfechos if d.get("alta") == 1]
    if altas:
        return ALTA, str(altas[-1]["data_aaaammdd"])
    caps = [d for d in desfechos if d.get("encaminhado_caps") == 1]
    if caps:
        return OUTRO_CAPS, str(caps[-1]["data_aaaammdd"])
    return PERMANENCIA, None


def cobertura_esf(vinculo, siglas_esf):
    """Devolve (S ou N, CNES da ESF)."""
    vinculo = vinculo or {}
    sigla = (vinculo.get("sigla_tipo_equipe") or "").strip().upper()
    if sigla and sigla in {s.upper() for s in siglas_esf}:
        return "S", vinculo.get("nu_cnes")
    return "N", None


def classificacao(info, preferida):
    """Classificação do serviço 115 para o procedimento, segundo o SIGTAP."""
    opcoes = [c for s, c in info["servicos"] if s == SERVICO_PSICOSSOCIAL]
    if preferida in opcoes:
        return preferida
    return opcoes[0] if len(opcoes) == 1 else None


def maior_de_idade(nascimento, fim_competencia):
    """fim_competencia é um date. Nascimento ausente devolve False."""
    if nascimento is None:
        return False
    anos = fim_competencia.year - nascimento.year
    if (fim_competencia.month, fim_competencia.day) < (nascimento.month, nascimento.day):
        anos -= 1
    return anos >= 18
