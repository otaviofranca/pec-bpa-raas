"""Campo de controle dos cabeçalhos, conforme as observações dos layouts."""


def _fecha(soma):
    return soma % 1111 + 1111


def controle_bpa(producao):
    """`producao`: iterável de (código do procedimento, quantidade)."""
    return _fecha(sum(int(proc) + int(qtd) for proc, qtd in producao))


def controle_raas(acoes, pacientes):
    """`acoes`: (procedimento, quantidade) das linhas 16. `pacientes`: (CNES, CNS) das linhas 15.

    Paciente identificado só por CPF tem o CNS zerado e soma 0 nessa parcela.
    Confirmada em arquivo real apenas com uma ação por paciente: ver docs/pendencias_fms.md.
    """
    soma_acoes = sum(int(proc) + int(qtd) for proc, qtd in acoes)
    soma_pacientes = sum(int(cnes) + int(cns) for cnes, cns in pacientes)
    return _fecha(soma_acoes + soma_pacientes)
