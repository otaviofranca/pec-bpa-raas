-- titulo: Condutas de alta e encaminhamento a CAPS registradas na competência
-- status: SIMULADO, colunas do mapa PEC 5.6.1 (iguais na 5.5.28), não confirmadas no banco real
-- tabelas: tb_fat_atendimento_individual, tb_dim_unidade_saude
-- parametros: cnes (texto), inicio e fim (inteiros AAAAMMDD)
SELECT a.co_seq_fat_atd_ind       AS id_tecnico,
       a.co_fat_cidadao_pec       AS id_fat_cidadao,
       a.st_conduta_alta_episodio AS alta,
       a.st_encaminhamento_caps   AS encaminhado_caps,
       a.co_dim_tempo             AS data_aaaammdd
FROM tb_fat_atendimento_individual a
JOIN tb_dim_unidade_saude u ON u.co_seq_dim_unidade_saude = a.co_dim_unidade_saude_1
WHERE u.nu_cnes = %(cnes)s
  AND a.co_dim_tempo BETWEEN %(inicio)s AND %(fim)s
  AND (a.st_conduta_alta_episodio = 1 OR a.st_encaminhamento_caps = 1)
ORDER BY a.co_dim_tempo, a.co_seq_fat_atd_ind;
