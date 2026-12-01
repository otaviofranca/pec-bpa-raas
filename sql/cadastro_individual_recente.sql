-- titulo: Situação de rua e uso de álcool/drogas na ficha de cadastro individual mais recente
-- status: SIMULADO, colunas do mapa PEC 5.6.1 (iguais na 5.5.28), não confirmadas no banco real
-- tabelas: tb_fat_cad_individual, tb_fat_cidadao_pec
-- parametros: ids_cidadao (lista de bigint, co_cidadao vindo da consulta pacientes)
-- base: armadilhas.md, item 5: escolher a ficha mais recente ANTES de descartar a inativa
-- limitacoes: só alcança registros do DW com co_cidadao preenchido.
--             O PEC não distingue crack: st_outra_droga cobre qualquer droga que não seja álcool.
WITH mais_recente AS (
    SELECT DISTINCT ON (f.co_cidadao)
           f.co_cidadao,
           ci.st_morador_rua,
           ci.st_alcool,
           ci.st_outra_droga,
           ci.st_ficha_inativa,
           ci.co_dim_tempo AS data_ficha_aaaammdd
    FROM tb_fat_cad_individual ci
    JOIN tb_fat_cidadao_pec f ON f.co_seq_fat_cidadao_pec = ci.co_fat_cidadao_pec
    WHERE f.co_cidadao = ANY(%(ids_cidadao)s)
    ORDER BY f.co_cidadao, ci.co_dim_tempo DESC, ci.co_seq_fat_cad_individual DESC
)
SELECT co_cidadao, st_morador_rua, st_alcool, st_outra_droga, data_ficha_aaaammdd
FROM mais_recente
WHERE COALESCE(st_ficha_inativa, 0) = 0
ORDER BY co_cidadao;
