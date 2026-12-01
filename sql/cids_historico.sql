-- titulo: CID-10 registrados na unidade antes da competência, para quem teve ação no mês
-- status: SIMULADO, colunas do mapa PEC 5.6.1 (iguais na 5.5.28), não confirmadas no banco real
-- tabelas: tb_fat_atd_ind_problemas, tb_fat_cidadao_pec, tb_dim_cid, tb_dim_unidade_saude
-- parametros: cnes (texto), inicio (inteiro AAAAMMDD), ids_fat_cidadao e ids_cidadao (listas de bigint)
-- observacao: só é usada quando o paciente não tem CID no mês, por exemplo quem foi apenas a grupos.
--             Procura também pelo co_cidadao, pois a mesma pessoa pode ter vários registros no DW.
SELECT p.co_seq_fat_atend_ind_problemas AS id_tecnico,
       p.co_fat_cidadao_pec             AS id_fat_cidadao,
       f.co_cidadao                     AS co_cidadao,
       d.nu_cid                         AS cid,
       p.co_dim_tempo                   AS data_aaaammdd
FROM tb_fat_atd_ind_problemas p
JOIN tb_dim_unidade_saude u ON u.co_seq_dim_unidade_saude = p.co_dim_unidade_saude_1
JOIN tb_dim_cid d           ON d.co_seq_dim_cid = p.co_dim_cid
JOIN tb_fat_cidadao_pec f   ON f.co_seq_fat_cidadao_pec = p.co_fat_cidadao_pec
WHERE u.nu_cnes = %(cnes)s
  AND p.co_dim_tempo < %(inicio)s
  AND p.co_dim_cid <> 1
  AND (p.co_fat_cidadao_pec = ANY(%(ids_fat_cidadao)s) OR f.co_cidadao = ANY(%(ids_cidadao)s))
ORDER BY p.co_fat_cidadao_pec, p.co_dim_tempo, p.co_seq_fat_atend_ind_problemas;
