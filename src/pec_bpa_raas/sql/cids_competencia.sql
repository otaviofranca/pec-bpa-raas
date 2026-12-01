-- titulo: CID-10 registrados nos atendimentos individuais da competência
-- status: SIMULADO, colunas do mapa PEC 5.6.1 (iguais na 5.5.28), não confirmadas no banco real
-- tabelas: tb_fat_atd_ind_problemas, tb_dim_cid, tb_dim_unidade_saude
-- parametros: cnes (texto), inicio e fim (inteiros AAAAMMDD)
-- observacao: consulta separada das ações para evitar fan-out (armadilhas.md, item 2).
--             co_dim_cid = 1 é "não informado": atendimento só com CIAP não gera linha.
SELECT p.co_seq_fat_atend_ind_problemas AS id_tecnico,
       p.co_fat_atd_ind                 AS id_atendimento,
       p.co_fat_cidadao_pec             AS id_fat_cidadao,
       d.nu_cid                         AS cid,
       p.co_dim_tempo                   AS data_aaaammdd
FROM tb_fat_atd_ind_problemas p
JOIN tb_dim_unidade_saude u ON u.co_seq_dim_unidade_saude = p.co_dim_unidade_saude_1
JOIN tb_dim_cid d           ON d.co_seq_dim_cid = p.co_dim_cid
WHERE u.nu_cnes = %(cnes)s
  AND p.co_dim_tempo BETWEEN %(inicio)s AND %(fim)s
  AND p.co_dim_cid <> 1
ORDER BY p.co_fat_cidadao_pec, p.co_dim_tempo, p.co_seq_fat_atend_ind_problemas;
