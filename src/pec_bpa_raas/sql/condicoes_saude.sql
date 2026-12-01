-- titulo: Uso de álcool e outras drogas autorreferido, registro mais recente
-- status: SIMULADO, colunas do mapa PEC 5.6.1 (iguais na 5.5.28), não confirmadas no banco real
-- tabelas: tb_condicoes_saude_auto
-- parametros: ids_cidadao (lista de bigint)
SELECT DISTINCT ON (c.co_cidadao)
       c.co_cidadao,
       c.st_uso_alcool,
       c.st_uso_outras_drogas
FROM tb_condicoes_saude_auto c
WHERE c.co_cidadao = ANY(%(ids_cidadao)s)
ORDER BY c.co_cidadao, c.co_seq_condicoes_saude_auto DESC;
