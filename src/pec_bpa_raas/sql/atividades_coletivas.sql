-- titulo: Atividades coletivas com procedimento, uma linha por atividade
-- status: SIMULADO, colunas do mapa PEC 5.6.1 (iguais na 5.5.28), não confirmadas no banco real
-- tabelas: tb_fat_atividade_coletiva, tb_fat_atvdd_coletiva_part, tb_dim_procedimento, tb_dim_unidade_saude,
--          tb_dim_cbo, tb_dim_profissional, tb_dim_equipe
-- parametros: cnes (texto), inicio e fim (inteiros AAAAMMDD)
-- observacao: base do BPA-C contado por ação do serviço, inclusive atividades sem participante registrado.
SELECT 'ATIV'                          AS origem,
       ativ.co_seq_fat_atividade_coletiva AS id_tecnico,
       dp.co_proced                    AS procedimento,
       cbo.nu_cbo                      AS cbo,
       prof.nu_cns                     AS cns_profissional,
       eq.nu_ine                       AS ine,
       ativ.co_dim_tempo               AS data_aaaammdd,
       ativ.nu_participantes           AS nu_participantes,
       (SELECT COUNT(*) FROM tb_fat_atvdd_coletiva_part p
         WHERE p.co_fat_atividade_coletiva = ativ.co_seq_fat_atividade_coletiva) AS linhas_participantes
FROM tb_fat_atividade_coletiva ativ
JOIN tb_dim_unidade_saude u         ON u.co_seq_dim_unidade_saude = ativ.co_dim_unidade_saude
JOIN tb_dim_procedimento dp         ON dp.co_seq_dim_procedimento = ativ.co_dim_procedimento
LEFT JOIN tb_dim_cbo cbo            ON cbo.co_seq_dim_cbo = ativ.co_dim_cbo
LEFT JOIN tb_dim_profissional prof  ON prof.co_seq_dim_profissional = ativ.co_dim_profissional
LEFT JOIN tb_dim_equipe eq          ON eq.co_seq_dim_equipe = ativ.co_dim_equipe
WHERE u.nu_cnes = %(cnes)s
  AND ativ.co_dim_tempo BETWEEN %(inicio)s AND %(fim)s
  AND ativ.co_dim_procedimento <> 1
ORDER BY ativ.co_seq_fat_atividade_coletiva;
