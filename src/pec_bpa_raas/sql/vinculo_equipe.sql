-- titulo: Vínculo mais recente do cidadão com equipe, para a cobertura de ESF da RAAS
-- status: SIMULADO, colunas do mapa PEC 5.6.1 (iguais na 5.5.28), não confirmadas no banco real
-- tabelas: tb_cidadao_vinculacao_equipe, tb_equipe, tb_tipo_equipe
-- parametros: ids_cidadao (lista de bigint)
SELECT DISTINCT ON (v.co_cidadao)
       v.co_cidadao,
       v.nu_cnes,
       v.nu_ine,
       v.st_saida_cadastro_obito,
       v.st_saida_cadastro_territorio,
       te.sg_tipo_equipe AS sigla_tipo_equipe
FROM tb_cidadao_vinculacao_equipe v
LEFT JOIN tb_equipe eq       ON eq.nu_ine = v.nu_ine
LEFT JOIN tb_tipo_equipe te  ON te.co_seq_tipo_equipe = eq.tp_equipe
WHERE v.co_cidadao = ANY(%(ids_cidadao)s)
ORDER BY v.co_cidadao, v.dt_atualizacao_cadastro DESC NULLS LAST, v.co_seq_cidadao_vinculacao_eqp DESC;
