-- titulo: Ações da competência vindas de Atividade Coletiva, uma linha por participante
-- status: SIMULADO, colunas do mapa PEC 5.6.1 (iguais na 5.5.28), não confirmadas no banco real
-- tabelas: tb_fat_atvdd_coletiva_part, tb_fat_atividade_coletiva, tb_dim_procedimento,
--          tb_dim_unidade_saude, tb_dim_cbo, tb_dim_profissional, tb_dim_equipe
-- parametros: cnes (texto), inicio e fim (inteiros AAAAMMDD)
-- observacao: atividade coletiva não tem local de atendimento no mapa; a regra C/T fica para a Etapa 3.
SELECT 'COL'                         AS origem,
       part.co_seq_fat_atvdd_cltv_part AS id_tecnico,
       part.co_fat_cidadao_pec       AS id_fat_cidadao,
       dp.co_proced                  AS procedimento,
       cbo.nu_cbo                    AS cbo,
       prof.nu_cns                   AS cns_profissional,
       eq.nu_ine                     AS ine,
       ativ.co_dim_tempo             AS data_aaaammdd,
       NULL::text                    AS local_atendimento
FROM tb_fat_atvdd_coletiva_part part
JOIN tb_fat_atividade_coletiva ativ ON ativ.co_seq_fat_atividade_coletiva = part.co_fat_atividade_coletiva
JOIN tb_dim_unidade_saude u         ON u.co_seq_dim_unidade_saude = ativ.co_dim_unidade_saude
JOIN tb_dim_procedimento dp         ON dp.co_seq_dim_procedimento = ativ.co_dim_procedimento
LEFT JOIN tb_dim_cbo cbo            ON cbo.co_seq_dim_cbo = ativ.co_dim_cbo
LEFT JOIN tb_dim_profissional prof  ON prof.co_seq_dim_profissional = ativ.co_dim_profissional
LEFT JOIN tb_dim_equipe eq          ON eq.co_seq_dim_equipe = ativ.co_dim_equipe
WHERE u.nu_cnes = %(cnes)s
  AND ativ.co_dim_tempo BETWEEN %(inicio)s AND %(fim)s
  AND ativ.co_dim_procedimento <> 1
ORDER BY part.co_seq_fat_atvdd_cltv_part;
