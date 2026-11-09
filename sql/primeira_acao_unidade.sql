-- titulo: Primeira ação de cada registro do cidadão na unidade, em todo o histórico
-- status: SIMULADO, colunas do mapa PEC 5.5.28, não confirmadas no banco real
-- tabelas: tb_fat_atendimento_individual, tb_fat_proced_atend, tb_fat_atvdd_coletiva_part, tb_dim_unidade_saude
-- parametros: cnes (texto), ids_fat_cidadao (lista de bigint)
-- observacao: base da data inicial da RAAS. O manual do RAAS trata esse campo como data de admissão.
SELECT id_fat_cidadao, MIN(data_aaaammdd) AS data_aaaammdd
FROM (
    SELECT a.co_fat_cidadao_pec AS id_fat_cidadao, a.co_dim_tempo AS data_aaaammdd
    FROM tb_fat_atendimento_individual a
    JOIN tb_dim_unidade_saude u ON u.co_seq_dim_unidade_saude = a.co_dim_unidade_saude_1
    WHERE u.nu_cnes = %(cnes)s AND a.co_fat_cidadao_pec = ANY(%(ids_fat_cidadao)s)
    UNION ALL
    SELECT f.co_fat_cidadao_pec, f.co_dim_tempo
    FROM tb_fat_proced_atend f
    JOIN tb_dim_unidade_saude u ON u.co_seq_dim_unidade_saude = f.co_dim_unidade_saude
    WHERE u.nu_cnes = %(cnes)s AND f.co_fat_cidadao_pec = ANY(%(ids_fat_cidadao)s)
    UNION ALL
    SELECT p.co_fat_cidadao_pec, p.co_dim_tempo
    FROM tb_fat_atvdd_coletiva_part p
    JOIN tb_dim_unidade_saude u ON u.co_seq_dim_unidade_saude = p.co_dim_unidade_saude
    WHERE u.nu_cnes = %(cnes)s AND p.co_fat_cidadao_pec = ANY(%(ids_fat_cidadao)s)
) fatos
WHERE data_aaaammdd IS NOT NULL
GROUP BY id_fat_cidadao;
