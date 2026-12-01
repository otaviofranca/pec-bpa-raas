-- titulo: Nome dos pacientes, só para a tela de digitação do CNS ou CPF
-- status: SIMULADO, colunas do mapa PEC 5.6.1 (iguais na 5.5.28), não confirmadas no banco real
-- tabelas: tb_cidadao
-- parametros: ids_cidadao (lista de bigint)
-- observacao: o resultado aparece só nessa tela e nunca é gravado em arquivo ou log.
SELECT co_seq_cidadao AS co_cidadao,
       no_cidadao     AS nome
FROM tb_cidadao
WHERE co_seq_cidadao = ANY(%(ids_cidadao)s);
