-- titulo: Dados cadastrais dos pacientes que tiveram ação na competência
-- status: SIMULADO, colunas do mapa PEC 5.6.1 (iguais na 5.5.28), não confirmadas no banco real
-- tabelas: tb_fat_cidadao_pec, tb_cidadao, tb_raca_cor, tb_etnia, tb_tipo_logradouro, tb_localidade
-- parametros: ids_fat_cidadao (lista de bigint, vinda das consultas acoes_*)
-- base: armadilhas.md, item 13, e sql/indicadores_cofinanciamento/12_indicador_c5_hipertensao_por_pessoa.sql
--       (mesma pessoa em vários registros do DW: casa por co_cidadao, depois CPF, depois CNS)
-- observacao: devolve uma linha por registro do DW. A detecção de paciente duplicado fica na validação.
SELECT f.co_seq_fat_cidadao_pec   AS id_fat_cidadao,
       c.co_seq_cidadao           AS co_cidadao,
       c.no_cidadao               AS nome,
       c.no_mae                   AS nome_mae,
       c.no_responsavel           AS nome_responsavel,
       c.nu_cns                   AS cns,
       c.nu_cpf                   AS cpf,
       c.st_nao_possui_cpf        AS sem_cpf,
       c.dt_nascimento            AS data_nascimento,
       c.no_sexo                  AS sexo,
       r.nu_ms                    AS raca_ms,
       e.co_etnia_cadsus          AS etnia_cadsus,
       c.ds_cep                   AS cep,
       c.ds_logradouro            AS logradouro,
       tl.nu_dne                  AS tipo_logradouro_dne,
       c.nu_numero                AS numero,
       c.st_sem_numero            AS sem_numero,
       c.ds_complemento           AS complemento,
       c.no_bairro                AS bairro,
       lo.co_ibge                 AS municipio_ibge,
       c.nu_telefone_contato      AS telefone_contato,
       c.nu_telefone_residencial  AS telefone_residencial,
       c.nu_telefone_celular      AS celular,
       c.ds_email                 AS email,
       c.st_faleceu               AS faleceu,
       c.dt_obito                 AS data_obito
FROM tb_fat_cidadao_pec f
LEFT JOIN LATERAL (
    SELECT x.*
    FROM tb_cidadao x
    WHERE x.co_seq_cidadao = f.co_cidadao
       OR (f.co_cidadao IS NULL AND f.nu_cpf_cidadao <> '' AND x.nu_cpf = f.nu_cpf_cidadao)
       OR (f.co_cidadao IS NULL AND f.nu_cns <> '' AND x.nu_cns = f.nu_cns)
    ORDER BY (x.co_seq_cidadao = f.co_cidadao) DESC NULLS LAST,
             x.dt_atualizado DESC NULLS LAST,
             x.co_seq_cidadao DESC
    LIMIT 1
) c ON TRUE
LEFT JOIN tb_raca_cor r         ON r.co_raca_cor = c.co_raca_cor
LEFT JOIN tb_etnia e            ON e.co_etnia = c.co_etnia
LEFT JOIN tb_tipo_logradouro tl ON tl.co_tipo_logradouro = c.tp_logradouro
LEFT JOIN tb_localidade lo      ON lo.co_localidade = c.co_localidade_endereco
WHERE f.co_seq_fat_cidadao_pec = ANY(%(ids_fat_cidadao)s)
ORDER BY f.co_seq_fat_cidadao_pec;
