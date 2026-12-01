-- titulo: Ações da competência vindas da Ficha de Procedimentos
-- status: SIMULADO, colunas do mapa PEC 5.6.1 (iguais na 5.5.28), não confirmadas no banco real
-- tabelas: tb_fat_proced_atend_proced, tb_dim_procedimento, tb_dim_unidade_saude, tb_dim_cbo,
--          tb_dim_profissional, tb_dim_equipe, tb_dim_local_atendimento
-- parametros: cnes (texto), inicio e fim (inteiros AAAAMMDD)
SELECT 'FP'                              AS origem,
       p.co_seq_fat_proced_atend_proced  AS id_tecnico,
       p.co_fat_cidadao_pec              AS id_fat_cidadao,
       dp.co_proced                      AS procedimento,
       cbo.nu_cbo                        AS cbo,
       prof.nu_cns                       AS cns_profissional,
       eq.nu_ine                         AS ine,
       p.co_dim_tempo                    AS data_aaaammdd,
       loc.ds_local_atendimento          AS local_atendimento
FROM tb_fat_proced_atend_proced p
JOIN tb_dim_unidade_saude u          ON u.co_seq_dim_unidade_saude = p.co_dim_unidade_saude
JOIN tb_dim_procedimento dp          ON dp.co_seq_dim_procedimento = p.co_dim_procedimento
LEFT JOIN tb_dim_cbo cbo             ON cbo.co_seq_dim_cbo = p.co_dim_cbo
LEFT JOIN tb_dim_profissional prof   ON prof.co_seq_dim_profissional = p.co_dim_profissional
LEFT JOIN tb_dim_equipe eq           ON eq.co_seq_dim_equipe = p.co_dim_equipe
LEFT JOIN tb_dim_local_atendimento loc ON loc.co_seq_dim_local_atendimento = p.co_dim_local_atendimento
WHERE u.nu_cnes = %(cnes)s
  AND p.co_dim_tempo BETWEEN %(inicio)s AND %(fim)s
  AND p.co_dim_procedimento <> 1
ORDER BY p.co_seq_fat_proced_atend_proced;
