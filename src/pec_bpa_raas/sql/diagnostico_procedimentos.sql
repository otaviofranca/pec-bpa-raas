-- titulo: Diagnóstico: onde o PEC grava o procedimento realizado (só códigos e contagens, sem dado de paciente)
-- status: para rodar no banco real antes de confiar na produção; ver docs/operacao/verificar_banco_real.md
-- tabelas: tb_fat_atd_ind_procedimentos, tb_fat_proced_atend_proced, tb_dim_procedimento, tb_dim_unidade_saude
-- parametros: cnes (texto), inicio e fim (inteiros AAAAMMDD)
-- base: sql/acoes_fai.sql e sql/acoes_ficha_procedimentos.sql
-- observacao: tambem_na_ficha = linhas da consulta que repetem, na ficha de procedimentos, o mesmo cidadão, dia e código.
SELECT 'consulta: avaliado'::text AS fonte,
       dp.co_proced               AS procedimento,
       COUNT(*)                   AS quantidade,
       SUM(CASE WHEN EXISTS (SELECT 1 FROM tb_fat_proced_atend_proced f
                             WHERE f.co_fat_cidadao_pec = p.co_fat_cidadao_pec AND f.co_dim_tempo = p.co_dim_tempo
                               AND f.co_dim_procedimento = p.co_dim_procedimento_avaliado)
                THEN 1 ELSE 0 END) AS tambem_na_ficha
FROM tb_fat_atd_ind_procedimentos p
JOIN tb_dim_unidade_saude u  ON u.co_seq_dim_unidade_saude = p.co_dim_unidade_saude_1
JOIN tb_dim_procedimento dp  ON dp.co_seq_dim_procedimento = p.co_dim_procedimento_avaliado
WHERE u.nu_cnes = %(cnes)s AND p.co_dim_tempo BETWEEN %(inicio)s AND %(fim)s AND p.co_dim_procedimento_avaliado <> 1
GROUP BY dp.co_proced
UNION ALL
SELECT 'consulta: solicitado'::text, dp.co_proced, COUNT(*),
       SUM(CASE WHEN EXISTS (SELECT 1 FROM tb_fat_proced_atend_proced f
                             WHERE f.co_fat_cidadao_pec = p.co_fat_cidadao_pec AND f.co_dim_tempo = p.co_dim_tempo
                               AND f.co_dim_procedimento = p.co_dim_procedimento_solicitado)
                THEN 1 ELSE 0 END)
FROM tb_fat_atd_ind_procedimentos p
JOIN tb_dim_unidade_saude u  ON u.co_seq_dim_unidade_saude = p.co_dim_unidade_saude_1
JOIN tb_dim_procedimento dp  ON dp.co_seq_dim_procedimento = p.co_dim_procedimento_solicitado
WHERE u.nu_cnes = %(cnes)s AND p.co_dim_tempo BETWEEN %(inicio)s AND %(fim)s AND p.co_dim_procedimento_solicitado <> 1
GROUP BY dp.co_proced
UNION ALL
SELECT 'ficha de procedimentos'::text, dp.co_proced, COUNT(*), NULL
FROM tb_fat_proced_atend_proced p
JOIN tb_dim_unidade_saude u  ON u.co_seq_dim_unidade_saude = p.co_dim_unidade_saude
JOIN tb_dim_procedimento dp  ON dp.co_seq_dim_procedimento = p.co_dim_procedimento
WHERE u.nu_cnes = %(cnes)s AND p.co_dim_tempo BETWEEN %(inicio)s AND %(fim)s AND p.co_dim_procedimento <> 1
GROUP BY dp.co_proced
ORDER BY 1, 3 DESC, 2;
