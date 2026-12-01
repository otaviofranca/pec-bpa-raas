"""Cenário do teste de importação no BPA-Mag: pessoas sempre fictícias, datas dentro do mês."""
import datetime as dt
import re

import popula_banco_ficticio as pop


def _massa():
    m = pop.monta_massa()
    pop.monta_importacao(m, "9999966")
    return m


def test_chaves_nao_se_repetem():
    m = _massa()
    for tabela, chave in (("tb_cidadao", "co_seq_cidadao"), ("tb_fat_cidadao_pec", "co_seq_fat_cidadao_pec"),
                          ("tb_dim_procedimento", "co_seq_dim_procedimento"), ("tb_dim_cid", "co_seq_dim_cid")):
        valores = [linha[chave] for linha in m.tabelas[tabela]]
        assert len(valores) == len(set(valores)), tabela


def test_nao_altera_o_cenario_padrao():
    assert _massa().esperado == pop.monta_massa().esperado


def test_pessoas_sao_ficticias_e_sem_digitos_no_nome():
    cidadaos = _massa().tabelas["tb_cidadao"]
    for inicio, nomes in ((pop.CIDADAO_IMPORTACAO, pop.NOMES_IMPORTACAO), (pop.CIDADAO_RAAS, pop.NOMES_RAAS)):
        novos = [c for c in cidadaos if c["co_seq_cidadao"] in range(inicio, inicio + len(nomes))]
        assert len(novos) == len(nomes)
        for c in novos:
            texto = c["no_cidadao"] + c["no_mae"]
            assert c["no_cidadao"].startswith("TESTE ") and c["no_mae"].startswith("TESTE ") and not re.search(r"\d", texto)
            assert "TESTE" in c["ds_logradouro"] and "TESTE" in c["no_bairro"] and "TESTE" in c["ds_complemento"]
            assert c["ds_email"].startswith("teste.") and len(c["ds_email"]) <= 40
            assert len(c["nu_telefone_contato"]) == 10 and len(c["nu_telefone_celular"]) == 11
        assert [c["nu_cpf"] for c in novos].count(None) == 1
        sexo = {"F": "FEMININO", "M": "MASCULINO"}
        assert [c["no_sexo"] for c in novos] == [sexo[p[1]] for p in nomes]


def _datas(dias):
    return [dt.datetime.strptime(str(d), "%Y%m%d").date() for d in dias]


def test_atendimentos_em_dias_uteis_sem_data_futura():
    for data in _datas(pop.DIAS_IMPORTACAO):
        assert data.weekday() < 5 and dt.date(2026, 11, 1) <= data <= dt.date(2026, 11, 9)
    outubro = _datas(pop.DIAS_OUTUBRO)
    assert all(d.weekday() < 5 and d.month == 10 for d in outubro) and max(outubro) < pop.OBITO_RAAS


def test_producao_fica_so_na_unidade_do_teste():
    m = _massa()
    for tabela, coluna in (("tb_fat_proced_atend", "co_dim_unidade_saude"), ("tb_fat_atividade_coletiva", "co_dim_unidade_saude")):
        datas_nov = [linha for linha in m.tabelas[tabela] if linha["co_dim_tempo"] // 100 == 202611]
        assert datas_nov and all(linha[coluna] == pop.UNIDADE_IMPORTACAO for linha in datas_nov)
