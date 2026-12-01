-- titulo: Registro de situação de rua mais recente do cidadão no prontuário
-- status: SIMULADO, colunas do mapa PEC 5.6.1 (iguais na 5.5.28), não confirmadas no banco real
-- tabelas: tb_situacao_rua
-- parametros: ids_cidadao (lista de bigint)
SELECT DISTINCT ON (s.co_cidadao)
       s.co_cidadao,
       s.st_em_situacao_rua
FROM tb_situacao_rua s
WHERE s.co_cidadao = ANY(%(ids_cidadao)s)
ORDER BY s.co_cidadao, s.co_seq_situacao_rua DESC;
