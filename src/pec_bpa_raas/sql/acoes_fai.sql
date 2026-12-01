-- titulo: Ações da competência vindas da Ficha de Atendimento Individual
-- status: SIMULADO, colunas do mapa PEC 5.6.1 (iguais na 5.5.28), não confirmadas no banco real
-- tabelas: tb_fat_atd_ind_procedimentos, tb_fat_atendimento_individual, tb_dim_procedimento,
--          tb_dim_unidade_saude, tb_dim_cbo, tb_dim_profissional, tb_dim_equipe, tb_dim_local_atendimento
-- parametros: cnes (texto), inicio e fim (inteiros AAAAMMDD)
-- base: esus-mapeamento-sql/sql/modelagem_dw/06_padrao_anti_fan_out_para_subfatos_satelites_ctes_i.sql
-- atencao: a base é uma demonstração de junção, e o exemplo dela é um exame. Há indícios de que "avaliado" guarda exames;
--          confirmar no banco real (docs/operacao/verificar_banco_real.md) antes de gerar produção.
-- observacao: cada linha é um procedimento avaliado. O subfato liga a um único atendimento, sem fan-out.
--             co_dim_procedimento_avaliado = 1 significa "não informado" (armadilhas.md, item 4).
SELECT 'FAI'                          AS origem,
       p.co_seq_fat_atend_ind_proced  AS id_tecnico,
       p.co_fat_cidadao_pec           AS id_fat_cidadao,
       p.co_fat_atd_ind               AS id_atendimento,
       dp.co_proced                   AS procedimento,
       cbo.nu_cbo                     AS cbo,
       prof.nu_cns                    AS cns_profissional,
       eq.nu_ine                      AS ine,
       p.co_dim_tempo                 AS data_aaaammdd,
       loc.ds_local_atendimento       AS local_atendimento
FROM tb_fat_atd_ind_procedimentos p
JOIN tb_fat_atendimento_individual a ON a.co_seq_fat_atd_ind = p.co_fat_atd_ind
JOIN tb_dim_unidade_saude u          ON u.co_seq_dim_unidade_saude = p.co_dim_unidade_saude_1
JOIN tb_dim_procedimento dp          ON dp.co_seq_dim_procedimento = p.co_dim_procedimento_avaliado
LEFT JOIN tb_dim_cbo cbo             ON cbo.co_seq_dim_cbo = p.co_dim_cbo_1
LEFT JOIN tb_dim_profissional prof   ON prof.co_seq_dim_profissional = p.co_dim_profissional_1
LEFT JOIN tb_dim_equipe eq           ON eq.co_seq_dim_equipe = p.co_dim_equipe_1
LEFT JOIN tb_dim_local_atendimento loc ON loc.co_seq_dim_local_atendimento = a.co_dim_local_atendimento
WHERE u.nu_cnes = %(cnes)s
  AND p.co_dim_tempo BETWEEN %(inicio)s AND %(fim)s
  AND p.co_dim_procedimento_avaliado <> 1
ORDER BY p.co_seq_fat_atend_ind_proced;
