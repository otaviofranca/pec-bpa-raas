-- GERADO por tools/gera_schema_simulado.py. Não edite à mão.
-- ESQUEMA SIMULADO, inferido do esus-mapeamento-sql (PEC 5.5.28).
-- NÃO confirmado no banco real do PEC. Contém apenas dados fictícios.

-- Marcador exigido por tools/popula_banco_ficticio.py antes de gravar qualquer dado.
CREATE TABLE zz_banco_simulado (descricao text NOT NULL);
INSERT INTO zz_banco_simulado VALUES ('Banco de teste com dados 100% ficticios');

CREATE TABLE tb_dim_tempo (
    co_seq_dim_tempo bigint NOT NULL,
    dt_registro date,
    nu_dia integer,
    nu_mes integer,
    nu_ano integer,
    ds_dia_semana character varying(100),
    PRIMARY KEY (co_seq_dim_tempo)
);

CREATE TABLE tb_dim_profissional (
    co_seq_dim_profissional bigint NOT NULL,
    nu_cns character varying(15),
    no_profissional character varying(255),
    st_registro_valido integer,
    ds_filtro character varying(255),
    PRIMARY KEY (co_seq_dim_profissional)
);

CREATE TABLE tb_dim_cbo (
    co_seq_dim_cbo bigint NOT NULL,
    nu_cbo character varying(20),
    no_cbo character varying(500),
    st_registro_valido integer,
    ds_filtro character varying(255),
    PRIMARY KEY (co_seq_dim_cbo)
);

CREATE TABLE tb_dim_unidade_saude (
    co_seq_dim_unidade_saude bigint NOT NULL,
    nu_cnes character varying(20),
    no_unidade_saude character varying(500),
    no_bairro character varying(500),
    st_registro_valido integer,
    ds_filtro character varying(255),
    PRIMARY KEY (co_seq_dim_unidade_saude)
);

CREATE TABLE tb_dim_equipe (
    co_seq_dim_equipe bigint NOT NULL,
    nu_ine character varying(20),
    no_equipe character varying(255),
    st_registro_valido integer,
    ds_filtro character varying(255),
    PRIMARY KEY (co_seq_dim_equipe)
);

CREATE TABLE tb_dim_procedimento (
    co_seq_dim_procedimento bigint NOT NULL,
    co_proced character varying(100),
    ds_proced character varying(500),
    co_seq_dim_proced_ref_ab bigint,
    co_pai bigint,
    st_registro_valido integer,
    ds_filtro character varying(350),
    PRIMARY KEY (co_seq_dim_procedimento)
);

CREATE TABLE tb_dim_cid (
    co_seq_dim_cid bigint NOT NULL,
    nu_cid character varying(10),
    no_cid character varying(500),
    st_ativo integer,
    st_registro_valido integer,
    ds_filtro character varying(255),
    PRIMARY KEY (co_seq_dim_cid)
);

CREATE TABLE tb_dim_local_atendimento (
    co_seq_dim_local_atendimento bigint NOT NULL,
    nu_identificador character varying(100),
    ds_local_atendimento character varying(500),
    co_ordem integer,
    ds_filtro character varying(255),
    PRIMARY KEY (co_seq_dim_local_atendimento)
);

CREATE TABLE tb_uf (
    co_uf bigint NOT NULL,
    co_pais bigint,
    sg_uf character varying(2),
    nu_dne character varying(2),
    no_uf character varying(72),
    no_identificador character varying(2),
    PRIMARY KEY (co_uf)
);

CREATE TABLE tb_localidade (
    co_localidade bigint NOT NULL,
    co_uf bigint,
    nu_dne character varying(8),
    no_localidade character varying(72),
    nu_cep character varying(8),
    tp_localidade bigint,
    co_situacao_localidade bigint,
    co_ibge character varying(7),
    no_localidade_filtro character varying(72),
    st_ativo integer,
    PRIMARY KEY (co_localidade)
);

CREATE TABLE tb_raca_cor (
    co_raca_cor bigint NOT NULL,
    no_raca_cor character varying(50),
    nu_ms character varying(100),
    no_identificador character varying(255),
    co_raca_cor_cadsus character varying(3),
    PRIMARY KEY (co_raca_cor)
);

CREATE TABLE tb_etnia (
    co_etnia bigint NOT NULL,
    no_etnia character varying(255),
    co_etnia_cadsus character varying(4),
    PRIMARY KEY (co_etnia)
);

CREATE TABLE tb_nacionalidade (
    co_nacionalidade bigint NOT NULL,
    no_nacionalidade character varying(15),
    no_identificador character varying(15),
    co_nacionalidade_cadsus character varying(1),
    PRIMARY KEY (co_nacionalidade)
);

CREATE TABLE tb_tipo_logradouro (
    co_tipo_logradouro bigint NOT NULL,
    nu_dne character varying(3),
    no_tipo_logradouro character varying(144),
    no_tipo_logradouro_filtro character varying(144),
    co_tp_logradouro_cadsus character varying(3),
    nu_frequencia bigint,
    st_ativo integer,
    PRIMARY KEY (co_tipo_logradouro)
);

CREATE TABLE tb_cidadao (
    co_seq_cidadao bigint NOT NULL,
    st_desconhece_nome_mae integer,
    co_localidade bigint,
    nu_area character varying(3),
    nu_micro_area character varying(3),
    nu_nis_pis_pasep character varying(50),
    dt_atualizado timestamp without time zone,
    nu_cns_responsavel character varying(16),
    no_responsavel character varying(255),
    dt_nascimento_responsavel timestamp without time zone,
    nu_cns_cuidador character varying(16),
    no_cuidador character varying(255),
    dt_nascimento_cuidador timestamp without time zone,
    tp_cds_cuidador bigint,
    co_unico_cidadao character varying(96),
    co_nacionalidade bigint,
    co_pais_nascimento bigint,
    co_unico_ultima_ficha character varying(96),
    dt_ultima_ficha date,
    st_registro_cadsus integer,
    dt_atualizado_cadsus date,
    st_desconhece_nome_pai integer,
    dt_naturalizacao timestamp with time zone,
    dt_entrada_brasil timestamp with time zone,
    nu_portaria_naturalizacao character varying(16),
    st_fora_area integer,
    st_infrm_orientacao_sexual integer,
    tp_orientacao_sexual character varying(25),
    st_infrm_identidade_genero integer,
    tp_identidade_genero character varying(25),
    st_compartilhamento_prontuario integer,
    st_ativo integer,
    st_nao_possui_cuidador integer,
    nu_cpf character varying(11),
    nu_cns character varying(16),
    no_cidadao character varying(500),
    no_cidadao_filtro character varying(600),
    co_escolaridade bigint,
    co_raca_cor bigint,
    co_etnia bigint,
    co_estado_civil bigint,
    co_cbo bigint,
    dt_nascimento date,
    dt_obito date,
    no_mae character varying(500),
    no_mae_filtro character varying(600),
    no_pai character varying(500),
    no_social character varying(255),
    st_faleceu integer,
    nu_documento_obito character varying(255),
    st_dados_obito_cadsus integer,
    no_localidade_exterior character varying(255),
    co_pais_exterior bigint,
    ds_cep character varying(8),
    ds_complemento character varying(50),
    ds_ponto_referencia character varying(100),
    ds_logradouro character varying(150),
    co_uf bigint,
    co_localidade_endereco bigint,
    nu_numero character varying(20),
    st_sem_numero integer,
    no_bairro character varying(255),
    no_bairro_filtro character varying(255),
    tp_logradouro bigint,
    nu_telefone_residencial character varying(255),
    nu_telefone_celular character varying(255),
    nu_telefone_contato character varying(255),
    ds_email character varying(255),
    st_ativo_para_exibicao integer,
    st_unificado integer,
    st_territorio_utiliza_cpf integer,
    nu_cpf_cuidador character varying(11),
    nu_cpf_responsavel character varying(11),
    no_tipo_sanguineo character varying(22),
    no_sexo character varying(24),
    co_aldeia_residencia bigint,
    co_tipo_endereco bigint,
    co_polo_base_residencia bigint,
    co_dsei_residencia bigint,
    nu_familia character varying(7),
    st_cpf_recebido_cadsus integer,
    nu_dnv character varying(15),
    st_nao_possui_cpf integer,
    co_justifica_nao_possui_cpf bigint,
    dt_ultima_recusa date,
    PRIMARY KEY (co_seq_cidadao)
);

CREATE TABLE tb_cidadao_vinculacao_equipe (
    co_seq_cidadao_vinculacao_eqp bigint NOT NULL,
    co_cidadao bigint,
    co_unico_ficha character varying(96),
    co_unico_cadastro_individual character varying(96),
    st_envio integer,
    ds_versao_ficha character varying(30),
    st_usar_cadastro_individual integer,
    st_saida_cadastro_obito integer,
    st_saida_cadastro_territorio integer,
    dt_atualizacao_cadastro timestamp with time zone,
    co_prof_cadastrante_cds bigint,
    co_atorpapel_cadastrante_pec bigint,
    tp_cds_origem bigint,
    nu_cnes character varying(7),
    nu_ine character varying(10),
    PRIMARY KEY (co_seq_cidadao_vinculacao_eqp)
);

CREATE TABLE tb_fat_cidadao_pec (
    co_seq_fat_cidadao_pec bigint NOT NULL,
    co_cidadao bigint,
    nu_cns character varying(15),
    no_cidadao character varying(500),
    no_social_cidadao character varying(500),
    co_dim_tempo_nascimento bigint,
    co_dim_sexo bigint,
    co_dim_identidade_genero bigint,
    nu_telefone_celular character varying(100),
    st_faleceu integer,
    st_lookup_etl integer,
    st_deletar integer,
    nu_cpf_cidadao character varying(11),
    co_dim_unidade_saude_vinc bigint,
    co_dim_equipe_vinc bigint,
    PRIMARY KEY (co_seq_fat_cidadao_pec)
);

CREATE TABLE tb_situacao_rua (
    co_seq_situacao_rua bigint NOT NULL,
    co_cidadao bigint,
    st_em_situacao_rua integer,
    co_tempo_situacao_rua bigint,
    st_recebe_beneficio integer,
    st_possui_referencia_familiar integer,
    co_quantidade_alimento_dia bigint,
    st_visita_familiar_frequencia integer,
    st_acesso_higiene_pessoal integer,
    no_grau_parentesco_familiar character varying(100),
    st_acompanhado_outra_institui integer,
    no_outra_institucao_acompanha character varying(100),
    PRIMARY KEY (co_seq_situacao_rua)
);

CREATE TABLE tb_condicoes_saude_auto (
    co_seq_condicoes_saude_auto bigint NOT NULL,
    co_cidadao bigint,
    st_gestante integer,
    maternidade_referencia character varying(255),
    peso_autorreferido bigint,
    st_acamado integer,
    st_domiciliar integer,
    st_fumante integer,
    st_uso_alcool integer,
    st_uso_outras_drogas integer,
    st_praticas_complementares integer,
    st_problema_saude_mental integer,
    st_hipertensao_arterial integer,
    st_diabetes integer,
    st_cancer integer,
    st_derrame integer,
    st_infarto integer,
    st_hanseniase integer,
    st_tuberculose integer,
    st_doenca_cardiaca integer,
    st_problema_rins integer,
    st_doenca_respiratoria integer,
    st_intern_ult_12_meses integer,
    causa_intern_ult_12_meses character varying(255),
    st_plantas_medicinais integer,
    plantas_medicinais character varying(255),
    condicao_saude1 character varying(255),
    condicao_saude2 character varying(255),
    condicao_saude3 character varying(255),
    PRIMARY KEY (co_seq_condicoes_saude_auto)
);

CREATE TABLE tb_tipo_equipe (
    co_seq_tipo_equipe bigint NOT NULL,
    sg_tipo_equipe character varying(30),
    no_tipo_equipe character varying(200),
    sg_tipo_equipe_filtro character varying(30),
    no_tipo_equipe_filtro character varying(200),
    nu_ms character varying(4),
    ds_tp_equipe character varying(4),
    PRIMARY KEY (co_seq_tipo_equipe)
);

CREATE TABLE tb_equipe (
    co_seq_equipe bigint NOT NULL,
    nu_ine character varying(255),
    st_ativo integer,
    co_unidade_saude bigint,
    qt_referencia bigint,
    tp_equipe bigint,
    ds_area character varying(255),
    no_equipe character varying(255),
    no_equipe_filtro character varying(255),
    co_unico_equipe character varying(255),
    PRIMARY KEY (co_seq_equipe)
);

CREATE TABLE tb_fat_atendimento_individual (
    co_seq_fat_atd_ind bigint NOT NULL,
    co_dim_municipio bigint,
    co_dim_tipo_ficha bigint,
    co_dim_profissional_1 bigint,
    co_dim_profissional_2 bigint,
    co_dim_cbo_1 bigint,
    co_dim_cbo_2 bigint,
    co_dim_unidade_saude_1 bigint,
    co_dim_unidade_saude_2 bigint,
    co_dim_equipe_1 bigint,
    co_dim_equipe_2 bigint,
    co_dim_tempo bigint,
    co_dim_racionalidade_saude bigint,
    nu_uuid_ficha character varying(92),
    nu_atendimento integer,
    nu_cns character(15),
    dt_nascimento date,
    co_dim_faixa_etaria bigint,
    co_dim_sexo bigint,
    co_dim_turno bigint,
    co_dim_local_atendimento bigint,
    co_dim_tipo_atendimento bigint,
    nu_peso double precision,
    nu_altura double precision,
    nu_perimetro_cefalico double precision,
    st_vacinacao_em_dia integer,
    co_dim_aleitamento bigint,
    co_dim_tempo_dum bigint,
    st_gravidez_planejada integer,
    nu_idade_gestacional_semanas integer,
    nu_gestas_previas integer,
    nu_partos integer,
    co_dim_modalidade_ad bigint,
    st_ficou_em_observacao integer,
    st_nasf_avaliacao_diagnostico integer,
    st_nasf_proce_clin_terapeutico integer,
    st_nasf_prescricao_terapeutica integer,
    st_conduta_consulta_agendada integer,
    st_conduta_cuidd_conti_program integer,
    st_conduta_agendamento_grupos integer,
    st_conduta_agendamento_nasf integer,
    st_conduta_alta_episodio integer,
    st_encaminhamento_interno_dia integer,
    st_encaminhamento_serv_special integer,
    st_encaminhamento_caps integer,
    st_encaminhamento_intern_hospi integer,
    st_encaminhamento_urgencia integer,
    st_encaminhamento_servico_ad integer,
    st_encaminhamento_intersetoria integer,
    ds_filtro_cids character varying(4000),
    ds_filtro_ciaps character varying(4000),
    ds_filtro_proced_avaliados character varying(4000),
    ds_filtro_proced_solicitados character varying(4000),
    nu_prontuario character varying(65),
    nu_uuid_dado_transp character varying(92),
    co_dim_tipo_origem_dado_transp bigint,
    co_dim_cds_tipo_origem bigint,
    co_fat_cidadao_pec bigint,
    dt_inicial_atendimento timestamp with time zone,
    dt_final_atendimento timestamp with time zone,
    nu_cpf_cidadao character varying(11),
    st_conduta_manter_observacao integer,
    co_dim_prof_finalizador_obs bigint,
    co_dim_cbo_finalizador_obs bigint,
    co_dim_ubs_finalizador_obs bigint,
    co_dim_equipe_finalizador_obs bigint,
    co_dim_tp_particip_cidadao bigint,
    co_dim_tp_particip_prof_conv bigint,
    st_conduta_agendamento_emulti integer,
    st_nasf integer,
    nu_circ_abdominal numeric(6,1),
    nu_perim_panturrilha numeric(3,1),
    nu_pressao_sistolica numeric(3,0),
    nu_pressao_diastolica numeric(3,0),
    nu_freq_respiratoria numeric(3,0),
    nu_freq_cardiaca numeric(3,0),
    nu_temperatura numeric(3,1),
    nu_saturacao_o2 numeric(3,0),
    nu_glicemia numeric(3,0),
    co_dim_tipo_glicemia bigint,
    st_mchat_preenchido integer,
    nu_mchat_pontuacao integer,
    co_mchat_risco bigint,
    nu_mchat_rf_pontuacao integer,
    co_mchat_rf_risco bigint,
    ds_filtro_ciap_plano character varying(4000),
    ds_filtro_ciap_motivo_consulta character varying(4000),
    co_dim_just_nao_possui_cpf bigint,
    st_nao_possui_cpf integer,
    PRIMARY KEY (co_seq_fat_atd_ind)
);

CREATE TABLE tb_fat_atd_ind_procedimentos (
    co_seq_fat_atend_ind_proced bigint NOT NULL,
    co_fat_atd_ind bigint,
    co_dim_tipo_ficha bigint,
    co_dim_municipio bigint,
    co_dim_profissional_1 bigint,
    co_dim_profissional_2 bigint,
    co_dim_cbo_1 bigint,
    co_dim_cbo_2 bigint,
    co_dim_unidade_saude_1 bigint,
    co_dim_unidade_saude_2 bigint,
    co_dim_equipe_1 bigint,
    co_dim_equipe_2 bigint,
    co_dim_tempo bigint,
    nu_uuid_ficha character varying(92),
    nu_atendimento integer,
    nu_cns character(15),
    co_dim_procedimento_avaliado bigint,
    co_dim_procedimento_solicitado bigint,
    nu_uuid_dado_transp character varying(92),
    co_dim_tipo_origem_dado_transp bigint,
    co_dim_cds_tipo_origem bigint,
    co_fat_cidadao_pec bigint,
    nu_cpf_cidadao character varying(11),
    dt_inicial_atendimento timestamp with time zone,
    co_dim_tipo_atendimento bigint,
    co_dim_faixa_etaria bigint,
    co_dim_sexo bigint,
    co_dim_turno bigint,
    PRIMARY KEY (co_seq_fat_atend_ind_proced)
);

CREATE TABLE tb_fat_atd_ind_problemas (
    co_seq_fat_atend_ind_problemas bigint NOT NULL,
    co_fat_atd_ind bigint,
    co_dim_tipo_ficha bigint,
    co_dim_municipio bigint,
    co_dim_profissional_1 bigint,
    co_dim_profissional_2 bigint,
    co_dim_cbo_1 bigint,
    co_dim_cbo_2 bigint,
    co_dim_unidade_saude_1 bigint,
    co_dim_unidade_saude_2 bigint,
    co_dim_equipe_1 bigint,
    co_dim_equipe_2 bigint,
    co_dim_tempo bigint,
    nu_uuid_ficha character varying(92),
    nu_atendimento integer,
    nu_cns character(15),
    co_dim_cid bigint,
    co_dim_ciap bigint,
    nu_uuid_dado_transp character varying(92),
    co_dim_tipo_origem_dado_transp bigint,
    co_dim_cds_tipo_origem bigint,
    co_fat_cidadao_pec bigint,
    nu_cpf_cidadao character varying(11),
    nu_uuid_problema character varying(44),
    co_unico_evolucao character varying(44),
    co_sequencial_evolucao bigint,
    co_dim_situacao_problema bigint,
    co_dim_data_inicio_problema bigint,
    co_dim_data_fim_problema bigint,
    st_avaliado numeric(1,0),
    PRIMARY KEY (co_seq_fat_atend_ind_problemas)
);

CREATE TABLE tb_fat_proced_atend (
    co_seq_fat_proced_atend bigint NOT NULL,
    co_fat_procedimento bigint,
    co_dim_tipo_ficha bigint,
    co_dim_municipio bigint,
    co_dim_unidade_saude bigint,
    co_dim_equipe bigint,
    co_dim_profissional bigint,
    co_dim_cbo bigint,
    co_dim_tempo bigint,
    co_dim_sexo bigint,
    co_dim_turno bigint,
    co_dim_local_atendimento bigint,
    co_dim_faixa_etaria bigint,
    st_escuta_inicial integer,
    nu_uuid_ficha character varying(92),
    nu_atendimento integer,
    nu_cns character(15),
    dt_nascimento date,
    ds_filtro_procedimento character varying(4000),
    nu_uuid_dado_transp character varying(92),
    nu_prontuario character varying(65),
    co_dim_tipo_origem_dado_transp bigint,
    co_dim_cds_tipo_origem bigint,
    co_fat_cidadao_pec bigint,
    dt_inicial_atendimento timestamp with time zone,
    dt_final_atendimento timestamp with time zone,
    nu_cpf_cidadao character varying(11),
    nu_peso double precision,
    nu_altura double precision,
    nu_circ_abdominal numeric(6,1),
    nu_perim_panturrilha numeric(3,1),
    nu_pressao_sistolica numeric(3,0),
    nu_pressao_diastolica numeric(3,0),
    nu_freq_respiratoria numeric(3,0),
    nu_freq_cardiaca numeric(3,0),
    nu_temperatura numeric(3,1),
    nu_saturacao_o2 numeric(3,0),
    nu_perimetro_cefalico numeric(5,2),
    nu_glicemia numeric(3,0),
    co_dim_tipo_glicemia bigint,
    ds_filtro_ciap_plano character varying(4000),
    ds_filtro_ciap_motivo_consulta character varying(4000),
    co_dim_just_nao_possui_cpf bigint,
    st_nao_possui_cpf integer,
    PRIMARY KEY (co_seq_fat_proced_atend)
);

CREATE TABLE tb_fat_proced_atend_proced (
    co_seq_fat_proced_atend_proced bigint NOT NULL,
    co_fat_procedimento bigint,
    co_dim_tipo_ficha bigint,
    co_dim_municipio bigint,
    co_dim_unidade_saude bigint,
    co_dim_equipe bigint,
    co_dim_profissional bigint,
    co_dim_cbo bigint,
    co_dim_tempo bigint,
    co_dim_sexo bigint,
    co_dim_turno bigint,
    co_dim_local_atendimento bigint,
    st_escuta_inicial integer,
    nu_uuid_ficha character varying(92),
    nu_atendimento integer,
    nu_cns character(15),
    dt_nascimento date,
    co_dim_procedimento bigint,
    nu_uuid_dado_transp character varying(92),
    co_dim_tipo_origem_dado_transp bigint,
    co_dim_cds_tipo_origem bigint,
    co_fat_cidadao_pec bigint,
    nu_cpf_cidadao character varying(11),
    PRIMARY KEY (co_seq_fat_proced_atend_proced)
);

CREATE TABLE tb_fat_atividade_coletiva (
    co_seq_fat_atividade_coletiva bigint NOT NULL,
    co_dim_tipo_ficha bigint,
    co_dim_municipio bigint,
    co_dim_unidade_saude bigint,
    co_dim_equipe bigint,
    co_dim_profissional bigint,
    co_dim_cbo bigint,
    co_dim_tempo bigint,
    co_dim_turno bigint,
    co_dim_undd_sade_acdm_sade bigint,
    co_dim_procedimento bigint,
    nu_uuid_ficha character varying(92),
    nu_participantes integer,
    nu_participantes_registrados integer,
    nu_avaliacoes_alteradas integer,
    co_dim_tipo_atividade bigint,
    ds_filtro_tema_reuniao character varying(4000),
    ds_filtro_tema_para_saude character varying(4000),
    ds_filtro_public_alvo character varying(4000),
    ds_filtro_pratica_em_saude character varying(4000),
    st_pse_educacao integer,
    st_pse_saude integer,
    ds_outra_localidade character varying(250),
    nu_uuid_dado_transp character varying(92),
    co_dim_tipo_origem_dado_transp bigint,
    co_dim_cds_tipo_origem bigint,
    co_dim_inep bigint,
    PRIMARY KEY (co_seq_fat_atividade_coletiva)
);

CREATE TABLE tb_fat_atvdd_coletiva_part (
    co_seq_fat_atvdd_cltv_part bigint NOT NULL,
    co_fat_atividade_coletiva bigint,
    co_dim_tipo_ficha bigint,
    co_dim_municipio bigint,
    co_dim_unidade_saude bigint,
    co_dim_equipe bigint,
    co_dim_profissional bigint,
    co_dim_cbo bigint,
    co_dim_tempo bigint,
    co_dim_turno bigint,
    nu_uuid_ficha character varying(92),
    co_dim_tipo_atividade bigint,
    nu_participante_cns character(15),
    dt_participante_nascimento date,
    co_dim_participante_sexo bigint,
    st_avaliacao_alterada integer,
    st_pcnt_cessou_habito_fumar integer,
    st_pcnt_abandonou_grupo integer,
    nu_participante_altura double precision,
    nu_participante_peso double precision,
    nu_uuid_dado_transp character varying(92),
    co_dim_tipo_origem_dado_transp bigint,
    co_dim_cds_tipo_origem bigint,
    co_fat_cidadao_pec bigint,
    nu_cpf_participante character varying(11),
    st_nao_possui_cpf integer,
    co_dim_just_nao_possui_cpf bigint,
    PRIMARY KEY (co_seq_fat_atvdd_cltv_part)
);

CREATE TABLE tb_fat_cad_individual (
    co_seq_fat_cad_individual bigint NOT NULL,
    nu_uuid_ficha character varying(92),
    nu_uuid_ficha_origem character varying(96),
    st_recusa_cadastro integer,
    nu_cns character(15),
    dt_nascimento date,
    st_desconhece_mae integer,
    co_dim_profissional bigint,
    co_dim_tipo_ficha bigint,
    co_dim_municipio bigint,
    co_dim_unidade_saude bigint,
    co_dim_equipe bigint,
    co_dim_tempo bigint,
    co_dim_tempo_validade bigint,
    co_dim_tempo_validade_recusa bigint,
    co_dim_sexo bigint,
    co_dim_raca_cor bigint,
    co_dim_nacionalidade bigint,
    co_dim_pais_nascimento bigint,
    co_dim_municipio_cidadao bigint,
    nu_cns_responsavel character(15),
    st_responsavel_familiar integer,
    st_frequenta_creche integer,
    st_frequenta_cuidador integer,
    st_participa_grupo_comunitario integer,
    st_plano_saude_privado integer,
    st_comunidade_tradicional integer,
    st_deficiencia integer,
    st_defi_auditiva integer,
    st_defi_intelectual_cognitiva integer,
    st_defi_outra integer,
    st_defi_visual integer,
    st_defi_fisica integer,
    st_gestante integer,
    st_doenca_respiratoria integer,
    st_doenca_respira_asma integer,
    st_doenca_respira_dpoc_enfisem integer,
    st_doenca_respira_outra integer,
    st_doenca_respira_n_sabe integer,
    st_fumante integer,
    st_alcool integer,
    st_outra_droga integer,
    st_hipertensao_arterial integer,
    st_diabete integer,
    st_avc integer,
    st_infarto integer,
    st_hanseniase integer,
    st_tuberculose integer,
    st_cancer integer,
    st_internacao_12 integer,
    st_tratamento_psiquiatra integer,
    st_acamado integer,
    st_domiciliado integer,
    st_usa_planta_medicinal integer,
    st_doenca_cardiaca integer,
    st_doenca_card_insuficiencia integer,
    st_doenca_card_outro integer,
    st_doenca_card_n_sabe integer,
    st_problema_rins integer,
    st_problema_rins_insuficiencia integer,
    st_problema_rins_outro integer,
    st_problema_rins_nao_sabe integer,
    st_pic integer,
    st_morador_rua integer,
    st_recebe_beneficio integer,
    st_referencia_familiar integer,
    co_dim_frequencia_alimentacao bigint,
    st_orig_alimen_restaurante_pop integer,
    st_orig_alimen_doacao_reli integer,
    st_orig_alimen_doacao_rest integer,
    st_orig_alimen_doacao_popular integer,
    st_orig_alimen_outros integer,
    st_acompanhado_instituicao integer,
    st_visita_familiar_frequente integer,
    st_higiene_pessoal_acesso integer,
    st_hig_pess_banho integer,
    st_hig_pess_sanitario integer,
    st_hig_pess_higiene_bucal integer,
    st_hig_pess_outros integer,
    co_dim_tipo_parentesco bigint,
    co_dim_cbo bigint,
    co_dim_tipo_escolaridade bigint,
    co_dim_situacao_trabalho bigint,
    co_dim_tipo_orientacao_sexual bigint,
    co_dim_tipo_saida_cadastro bigint,
    co_dim_tipo_condicao_peso bigint,
    co_dim_tempo_morador_rua bigint,
    co_dim_etnia bigint,
    co_dim_cbo_cidadao bigint,
    co_dim_identidade_genero bigint,
    co_dim_faixa_etaria bigint,
    st_desconhece_pai integer,
    st_informar_orientacao_sexual integer,
    st_informar_identidade_genero integer,
    dt_naturalizacao date,
    dt_entrada_brasil date,
    dt_obito date,
    st_respons_crianca_adulto_resp integer,
    st_respons_crianca_outra_crian integer,
    st_respons_crianca_adolescente integer,
    st_respons_crianca_sozinha integer,
    st_respons_crianca_creche integer,
    st_respons_crianca_outro integer,
    nu_micro_area character varying(3),
    st_processo_linha_tempo integer,
    st_processo_cidadao integer,
    no_nome character varying(500),
    no_nome_social character varying(500),
    no_nome_mae character varying(500),
    no_nome_pai character varying(500),
    nu_nis character varying(32),
    nu_portaria_naturalizacao character varying(65),
    nu_celular character varying(33),
    no_email character varying(500),
    nu_obito_do character varying(32),
    no_maternidade_referencia character varying(500),
    no_causa_internacao12 character varying(500),
    no_plantas_medicinais character varying(500),
    no_outra_condicao1 character varying(500),
    no_outra_condicao2 character varying(500),
    no_outra_condicao3 character varying(500),
    no_acompanhado_instituicao character varying(500),
    no_visita_familiar_parentesco character varying(500),
    nu_uuid_dado_transp character varying(92),
    co_dim_tipo_origem_dado_transp bigint,
    co_dim_cds_tipo_origem bigint,
    st_gerado_automaticamente integer,
    st_ficha_inativa integer,
    co_fat_cidadao_pec bigint,
    co_fat_cidadao_pec_responsvl bigint,
    st_proc_operacionais integer,
    nu_cpf_cidadao character varying(11),
    nu_cpf_responsavel character varying(11),
    co_dim_povo_comunidad_trad bigint,
    st_comeu_que_tinha_dnheir_acab integer,
    st_alimentos_acab_sem_dinheiro integer,
    st_defi_tea integer,
    nu_dnv_cidadao character varying(15),
    st_nao_possui_cpf integer,
    co_dim_just_nao_possui_cpf bigint,
    co_dim_tipo_sanguineo bigint,
    co_dim_estado_civil bigint,
    st_beneficio_bolsa_familia integer,
    st_beneficio_cesta_alimento integer,
    st_beneficio_leite_nao_humano integer,
    st_beneficio_nao_recebe integer,
    st_beneficio_outros integer,
    st_beneficio_aposentado integer,
    st_beneficio_prest_continuada integer,
    st_cidadao_aldeado integer,
    co_dim_tipo_socioeducativo bigint,
    co_dim_tempo_socioeducativo bigint,
    st_atend_socioeducativo integer,
    PRIMARY KEY (co_seq_fat_cad_individual)
);

ALTER TABLE tb_dim_procedimento ADD CONSTRAINT fk_sim_tb_dim_procedimento_1 FOREIGN KEY (co_pai) REFERENCES tb_dim_procedimento (co_seq_dim_procedimento);
ALTER TABLE tb_localidade ADD CONSTRAINT fk_sim_tb_localidade_3 FOREIGN KEY (co_uf) REFERENCES tb_uf (co_uf);
ALTER TABLE tb_cidadao ADD CONSTRAINT fk_sim_tb_cidadao_5 FOREIGN KEY (co_etnia) REFERENCES tb_etnia (co_etnia);
ALTER TABLE tb_cidadao ADD CONSTRAINT fk_sim_tb_cidadao_6 FOREIGN KEY (co_localidade) REFERENCES tb_localidade (co_localidade);
ALTER TABLE tb_cidadao ADD CONSTRAINT fk_sim_tb_cidadao_7 FOREIGN KEY (co_localidade_endereco) REFERENCES tb_localidade (co_localidade);
ALTER TABLE tb_cidadao ADD CONSTRAINT fk_sim_tb_cidadao_8 FOREIGN KEY (co_nacionalidade) REFERENCES tb_nacionalidade (co_nacionalidade);
ALTER TABLE tb_cidadao ADD CONSTRAINT fk_sim_tb_cidadao_11 FOREIGN KEY (co_raca_cor) REFERENCES tb_raca_cor (co_raca_cor);
ALTER TABLE tb_cidadao ADD CONSTRAINT fk_sim_tb_cidadao_12 FOREIGN KEY (tp_logradouro) REFERENCES tb_tipo_logradouro (co_tipo_logradouro);
ALTER TABLE tb_cidadao ADD CONSTRAINT fk_sim_tb_cidadao_13 FOREIGN KEY (co_uf) REFERENCES tb_uf (co_uf);
ALTER TABLE tb_cidadao_vinculacao_equipe ADD CONSTRAINT fk_sim_tb_cidadao_vinculacao_equipe_3 FOREIGN KEY (co_cidadao) REFERENCES tb_cidadao (co_seq_cidadao);
ALTER TABLE tb_fat_cidadao_pec ADD CONSTRAINT fk_sim_tb_fat_cidadao_pec_1 FOREIGN KEY (co_dim_equipe_vinc) REFERENCES tb_dim_equipe (co_seq_dim_equipe);
ALTER TABLE tb_fat_cidadao_pec ADD CONSTRAINT fk_sim_tb_fat_cidadao_pec_4 FOREIGN KEY (co_dim_unidade_saude_vinc) REFERENCES tb_dim_unidade_saude (co_seq_dim_unidade_saude);
ALTER TABLE tb_situacao_rua ADD CONSTRAINT fk_sim_tb_situacao_rua_1 FOREIGN KEY (co_cidadao) REFERENCES tb_cidadao (co_seq_cidadao);
ALTER TABLE tb_condicoes_saude_auto ADD CONSTRAINT fk_sim_tb_condicoes_saude_auto_1 FOREIGN KEY (co_cidadao) REFERENCES tb_cidadao (co_seq_cidadao);
ALTER TABLE tb_equipe ADD CONSTRAINT fk_sim_tb_equipe_1 FOREIGN KEY (tp_equipe) REFERENCES tb_tipo_equipe (co_seq_tipo_equipe);
ALTER TABLE tb_fat_atendimento_individual ADD CONSTRAINT fk_sim_tb_fat_atendimento_individual_2 FOREIGN KEY (co_dim_cbo_1) REFERENCES tb_dim_cbo (co_seq_dim_cbo);
ALTER TABLE tb_fat_atendimento_individual ADD CONSTRAINT fk_sim_tb_fat_atendimento_individual_3 FOREIGN KEY (co_dim_cbo_2) REFERENCES tb_dim_cbo (co_seq_dim_cbo);
ALTER TABLE tb_fat_atendimento_individual ADD CONSTRAINT fk_sim_tb_fat_atendimento_individual_4 FOREIGN KEY (co_dim_equipe_1) REFERENCES tb_dim_equipe (co_seq_dim_equipe);
ALTER TABLE tb_fat_atendimento_individual ADD CONSTRAINT fk_sim_tb_fat_atendimento_individual_5 FOREIGN KEY (co_dim_equipe_2) REFERENCES tb_dim_equipe (co_seq_dim_equipe);
ALTER TABLE tb_fat_atendimento_individual ADD CONSTRAINT fk_sim_tb_fat_atendimento_individual_7 FOREIGN KEY (co_dim_local_atendimento) REFERENCES tb_dim_local_atendimento (co_seq_dim_local_atendimento);
ALTER TABLE tb_fat_atendimento_individual ADD CONSTRAINT fk_sim_tb_fat_atendimento_individual_10 FOREIGN KEY (co_dim_profissional_1) REFERENCES tb_dim_profissional (co_seq_dim_profissional);
ALTER TABLE tb_fat_atendimento_individual ADD CONSTRAINT fk_sim_tb_fat_atendimento_individual_11 FOREIGN KEY (co_dim_profissional_2) REFERENCES tb_dim_profissional (co_seq_dim_profissional);
ALTER TABLE tb_fat_atendimento_individual ADD CONSTRAINT fk_sim_tb_fat_atendimento_individual_14 FOREIGN KEY (co_dim_tempo) REFERENCES tb_dim_tempo (co_seq_dim_tempo);
ALTER TABLE tb_fat_atendimento_individual ADD CONSTRAINT fk_sim_tb_fat_atendimento_individual_15 FOREIGN KEY (co_dim_tempo_dum) REFERENCES tb_dim_tempo (co_seq_dim_tempo);
ALTER TABLE tb_fat_atendimento_individual ADD CONSTRAINT fk_sim_tb_fat_atendimento_individual_20 FOREIGN KEY (co_dim_unidade_saude_1) REFERENCES tb_dim_unidade_saude (co_seq_dim_unidade_saude);
ALTER TABLE tb_fat_atendimento_individual ADD CONSTRAINT fk_sim_tb_fat_atendimento_individual_21 FOREIGN KEY (co_dim_unidade_saude_2) REFERENCES tb_dim_unidade_saude (co_seq_dim_unidade_saude);
ALTER TABLE tb_fat_atendimento_individual ADD CONSTRAINT fk_sim_tb_fat_atendimento_individual_23 FOREIGN KEY (co_fat_cidadao_pec) REFERENCES tb_fat_cidadao_pec (co_seq_fat_cidadao_pec);
ALTER TABLE tb_fat_atendimento_individual ADD CONSTRAINT fk_sim_tb_fat_atendimento_individual_24 FOREIGN KEY (co_dim_prof_finalizador_obs) REFERENCES tb_dim_profissional (co_seq_dim_profissional);
ALTER TABLE tb_fat_atendimento_individual ADD CONSTRAINT fk_sim_tb_fat_atendimento_individual_25 FOREIGN KEY (co_dim_cbo_finalizador_obs) REFERENCES tb_dim_cbo (co_seq_dim_cbo);
ALTER TABLE tb_fat_atendimento_individual ADD CONSTRAINT fk_sim_tb_fat_atendimento_individual_26 FOREIGN KEY (co_dim_ubs_finalizador_obs) REFERENCES tb_dim_unidade_saude (co_seq_dim_unidade_saude);
ALTER TABLE tb_fat_atendimento_individual ADD CONSTRAINT fk_sim_tb_fat_atendimento_individual_27 FOREIGN KEY (co_dim_equipe_finalizador_obs) REFERENCES tb_dim_equipe (co_seq_dim_equipe);
ALTER TABLE tb_fat_atd_ind_procedimentos ADD CONSTRAINT fk_sim_tb_fat_atd_ind_procedimentos_1 FOREIGN KEY (co_dim_cbo_1) REFERENCES tb_dim_cbo (co_seq_dim_cbo);
ALTER TABLE tb_fat_atd_ind_procedimentos ADD CONSTRAINT fk_sim_tb_fat_atd_ind_procedimentos_2 FOREIGN KEY (co_dim_cbo_2) REFERENCES tb_dim_cbo (co_seq_dim_cbo);
ALTER TABLE tb_fat_atd_ind_procedimentos ADD CONSTRAINT fk_sim_tb_fat_atd_ind_procedimentos_3 FOREIGN KEY (co_dim_equipe_1) REFERENCES tb_dim_equipe (co_seq_dim_equipe);
ALTER TABLE tb_fat_atd_ind_procedimentos ADD CONSTRAINT fk_sim_tb_fat_atd_ind_procedimentos_4 FOREIGN KEY (co_dim_equipe_2) REFERENCES tb_dim_equipe (co_seq_dim_equipe);
ALTER TABLE tb_fat_atd_ind_procedimentos ADD CONSTRAINT fk_sim_tb_fat_atd_ind_procedimentos_6 FOREIGN KEY (co_dim_procedimento_avaliado) REFERENCES tb_dim_procedimento (co_seq_dim_procedimento);
ALTER TABLE tb_fat_atd_ind_procedimentos ADD CONSTRAINT fk_sim_tb_fat_atd_ind_procedimentos_7 FOREIGN KEY (co_dim_procedimento_solicitado) REFERENCES tb_dim_procedimento (co_seq_dim_procedimento);
ALTER TABLE tb_fat_atd_ind_procedimentos ADD CONSTRAINT fk_sim_tb_fat_atd_ind_procedimentos_8 FOREIGN KEY (co_dim_profissional_1) REFERENCES tb_dim_profissional (co_seq_dim_profissional);
ALTER TABLE tb_fat_atd_ind_procedimentos ADD CONSTRAINT fk_sim_tb_fat_atd_ind_procedimentos_9 FOREIGN KEY (co_dim_profissional_2) REFERENCES tb_dim_profissional (co_seq_dim_profissional);
ALTER TABLE tb_fat_atd_ind_procedimentos ADD CONSTRAINT fk_sim_tb_fat_atd_ind_procedimentos_10 FOREIGN KEY (co_dim_tempo) REFERENCES tb_dim_tempo (co_seq_dim_tempo);
ALTER TABLE tb_fat_atd_ind_procedimentos ADD CONSTRAINT fk_sim_tb_fat_atd_ind_procedimentos_13 FOREIGN KEY (co_dim_unidade_saude_1) REFERENCES tb_dim_unidade_saude (co_seq_dim_unidade_saude);
ALTER TABLE tb_fat_atd_ind_procedimentos ADD CONSTRAINT fk_sim_tb_fat_atd_ind_procedimentos_14 FOREIGN KEY (co_dim_unidade_saude_2) REFERENCES tb_dim_unidade_saude (co_seq_dim_unidade_saude);
ALTER TABLE tb_fat_atd_ind_procedimentos ADD CONSTRAINT fk_sim_tb_fat_atd_ind_procedimentos_16 FOREIGN KEY (co_fat_cidadao_pec) REFERENCES tb_fat_cidadao_pec (co_seq_fat_cidadao_pec);
ALTER TABLE tb_fat_atd_ind_problemas ADD CONSTRAINT fk_sim_tb_fat_atd_ind_problemas_1 FOREIGN KEY (co_dim_cbo_1) REFERENCES tb_dim_cbo (co_seq_dim_cbo);
ALTER TABLE tb_fat_atd_ind_problemas ADD CONSTRAINT fk_sim_tb_fat_atd_ind_problemas_2 FOREIGN KEY (co_dim_cbo_2) REFERENCES tb_dim_cbo (co_seq_dim_cbo);
ALTER TABLE tb_fat_atd_ind_problemas ADD CONSTRAINT fk_sim_tb_fat_atd_ind_problemas_4 FOREIGN KEY (co_dim_cid) REFERENCES tb_dim_cid (co_seq_dim_cid);
ALTER TABLE tb_fat_atd_ind_problemas ADD CONSTRAINT fk_sim_tb_fat_atd_ind_problemas_5 FOREIGN KEY (co_dim_equipe_1) REFERENCES tb_dim_equipe (co_seq_dim_equipe);
ALTER TABLE tb_fat_atd_ind_problemas ADD CONSTRAINT fk_sim_tb_fat_atd_ind_problemas_6 FOREIGN KEY (co_dim_equipe_2) REFERENCES tb_dim_equipe (co_seq_dim_equipe);
ALTER TABLE tb_fat_atd_ind_problemas ADD CONSTRAINT fk_sim_tb_fat_atd_ind_problemas_8 FOREIGN KEY (co_dim_profissional_1) REFERENCES tb_dim_profissional (co_seq_dim_profissional);
ALTER TABLE tb_fat_atd_ind_problemas ADD CONSTRAINT fk_sim_tb_fat_atd_ind_problemas_9 FOREIGN KEY (co_dim_profissional_2) REFERENCES tb_dim_profissional (co_seq_dim_profissional);
ALTER TABLE tb_fat_atd_ind_problemas ADD CONSTRAINT fk_sim_tb_fat_atd_ind_problemas_10 FOREIGN KEY (co_dim_tempo) REFERENCES tb_dim_tempo (co_seq_dim_tempo);
ALTER TABLE tb_fat_atd_ind_problemas ADD CONSTRAINT fk_sim_tb_fat_atd_ind_problemas_13 FOREIGN KEY (co_dim_unidade_saude_1) REFERENCES tb_dim_unidade_saude (co_seq_dim_unidade_saude);
ALTER TABLE tb_fat_atd_ind_problemas ADD CONSTRAINT fk_sim_tb_fat_atd_ind_problemas_14 FOREIGN KEY (co_dim_unidade_saude_2) REFERENCES tb_dim_unidade_saude (co_seq_dim_unidade_saude);
ALTER TABLE tb_fat_atd_ind_problemas ADD CONSTRAINT fk_sim_tb_fat_atd_ind_problemas_16 FOREIGN KEY (co_fat_cidadao_pec) REFERENCES tb_fat_cidadao_pec (co_seq_fat_cidadao_pec);
ALTER TABLE tb_fat_atd_ind_problemas ADD CONSTRAINT fk_sim_tb_fat_atd_ind_problemas_18 FOREIGN KEY (co_dim_data_inicio_problema) REFERENCES tb_dim_tempo (co_seq_dim_tempo);
ALTER TABLE tb_fat_atd_ind_problemas ADD CONSTRAINT fk_sim_tb_fat_atd_ind_problemas_19 FOREIGN KEY (co_dim_data_fim_problema) REFERENCES tb_dim_tempo (co_seq_dim_tempo);
ALTER TABLE tb_fat_proced_atend ADD CONSTRAINT fk_sim_tb_fat_proced_atend_1 FOREIGN KEY (co_dim_cbo) REFERENCES tb_dim_cbo (co_seq_dim_cbo);
ALTER TABLE tb_fat_proced_atend ADD CONSTRAINT fk_sim_tb_fat_proced_atend_2 FOREIGN KEY (co_dim_equipe) REFERENCES tb_dim_equipe (co_seq_dim_equipe);
ALTER TABLE tb_fat_proced_atend ADD CONSTRAINT fk_sim_tb_fat_proced_atend_4 FOREIGN KEY (co_dim_local_atendimento) REFERENCES tb_dim_local_atendimento (co_seq_dim_local_atendimento);
ALTER TABLE tb_fat_proced_atend ADD CONSTRAINT fk_sim_tb_fat_proced_atend_6 FOREIGN KEY (co_dim_profissional) REFERENCES tb_dim_profissional (co_seq_dim_profissional);
ALTER TABLE tb_fat_proced_atend ADD CONSTRAINT fk_sim_tb_fat_proced_atend_8 FOREIGN KEY (co_dim_tempo) REFERENCES tb_dim_tempo (co_seq_dim_tempo);
ALTER TABLE tb_fat_proced_atend ADD CONSTRAINT fk_sim_tb_fat_proced_atend_12 FOREIGN KEY (co_dim_unidade_saude) REFERENCES tb_dim_unidade_saude (co_seq_dim_unidade_saude);
ALTER TABLE tb_fat_proced_atend ADD CONSTRAINT fk_sim_tb_fat_proced_atend_14 FOREIGN KEY (co_fat_cidadao_pec) REFERENCES tb_fat_cidadao_pec (co_seq_fat_cidadao_pec);
ALTER TABLE tb_fat_proced_atend_proced ADD CONSTRAINT fk_sim_tb_fat_proced_atend_proced_1 FOREIGN KEY (co_dim_cbo) REFERENCES tb_dim_cbo (co_seq_dim_cbo);
ALTER TABLE tb_fat_proced_atend_proced ADD CONSTRAINT fk_sim_tb_fat_proced_atend_proced_2 FOREIGN KEY (co_dim_equipe) REFERENCES tb_dim_equipe (co_seq_dim_equipe);
ALTER TABLE tb_fat_proced_atend_proced ADD CONSTRAINT fk_sim_tb_fat_proced_atend_proced_3 FOREIGN KEY (co_dim_local_atendimento) REFERENCES tb_dim_local_atendimento (co_seq_dim_local_atendimento);
ALTER TABLE tb_fat_proced_atend_proced ADD CONSTRAINT fk_sim_tb_fat_proced_atend_proced_5 FOREIGN KEY (co_dim_profissional) REFERENCES tb_dim_profissional (co_seq_dim_profissional);
ALTER TABLE tb_fat_proced_atend_proced ADD CONSTRAINT fk_sim_tb_fat_proced_atend_proced_6 FOREIGN KEY (co_dim_procedimento) REFERENCES tb_dim_procedimento (co_seq_dim_procedimento);
ALTER TABLE tb_fat_proced_atend_proced ADD CONSTRAINT fk_sim_tb_fat_proced_atend_proced_8 FOREIGN KEY (co_dim_tempo) REFERENCES tb_dim_tempo (co_seq_dim_tempo);
ALTER TABLE tb_fat_proced_atend_proced ADD CONSTRAINT fk_sim_tb_fat_proced_atend_proced_12 FOREIGN KEY (co_dim_unidade_saude) REFERENCES tb_dim_unidade_saude (co_seq_dim_unidade_saude);
ALTER TABLE tb_fat_proced_atend_proced ADD CONSTRAINT fk_sim_tb_fat_proced_atend_proced_14 FOREIGN KEY (co_fat_cidadao_pec) REFERENCES tb_fat_cidadao_pec (co_seq_fat_cidadao_pec);
ALTER TABLE tb_fat_atividade_coletiva ADD CONSTRAINT fk_sim_tb_fat_atividade_coletiva_1 FOREIGN KEY (co_dim_cbo) REFERENCES tb_dim_cbo (co_seq_dim_cbo);
ALTER TABLE tb_fat_atividade_coletiva ADD CONSTRAINT fk_sim_tb_fat_atividade_coletiva_2 FOREIGN KEY (co_dim_equipe) REFERENCES tb_dim_equipe (co_seq_dim_equipe);
ALTER TABLE tb_fat_atividade_coletiva ADD CONSTRAINT fk_sim_tb_fat_atividade_coletiva_5 FOREIGN KEY (co_dim_procedimento) REFERENCES tb_dim_procedimento (co_seq_dim_procedimento);
ALTER TABLE tb_fat_atividade_coletiva ADD CONSTRAINT fk_sim_tb_fat_atividade_coletiva_6 FOREIGN KEY (co_dim_profissional) REFERENCES tb_dim_profissional (co_seq_dim_profissional);
ALTER TABLE tb_fat_atividade_coletiva ADD CONSTRAINT fk_sim_tb_fat_atividade_coletiva_7 FOREIGN KEY (co_dim_tempo) REFERENCES tb_dim_tempo (co_seq_dim_tempo);
ALTER TABLE tb_fat_atividade_coletiva ADD CONSTRAINT fk_sim_tb_fat_atividade_coletiva_12 FOREIGN KEY (co_dim_undd_sade_acdm_sade) REFERENCES tb_dim_unidade_saude (co_seq_dim_unidade_saude);
ALTER TABLE tb_fat_atividade_coletiva ADD CONSTRAINT fk_sim_tb_fat_atividade_coletiva_13 FOREIGN KEY (co_dim_unidade_saude) REFERENCES tb_dim_unidade_saude (co_seq_dim_unidade_saude);
ALTER TABLE tb_fat_atvdd_coletiva_part ADD CONSTRAINT fk_sim_tb_fat_atvdd_coletiva_part_1 FOREIGN KEY (co_dim_cbo) REFERENCES tb_dim_cbo (co_seq_dim_cbo);
ALTER TABLE tb_fat_atvdd_coletiva_part ADD CONSTRAINT fk_sim_tb_fat_atvdd_coletiva_part_2 FOREIGN KEY (co_dim_equipe) REFERENCES tb_dim_equipe (co_seq_dim_equipe);
ALTER TABLE tb_fat_atvdd_coletiva_part ADD CONSTRAINT fk_sim_tb_fat_atvdd_coletiva_part_4 FOREIGN KEY (co_dim_profissional) REFERENCES tb_dim_profissional (co_seq_dim_profissional);
ALTER TABLE tb_fat_atvdd_coletiva_part ADD CONSTRAINT fk_sim_tb_fat_atvdd_coletiva_part_6 FOREIGN KEY (co_dim_tempo) REFERENCES tb_dim_tempo (co_seq_dim_tempo);
ALTER TABLE tb_fat_atvdd_coletiva_part ADD CONSTRAINT fk_sim_tb_fat_atvdd_coletiva_part_11 FOREIGN KEY (co_dim_unidade_saude) REFERENCES tb_dim_unidade_saude (co_seq_dim_unidade_saude);
ALTER TABLE tb_fat_atvdd_coletiva_part ADD CONSTRAINT fk_sim_tb_fat_atvdd_coletiva_part_13 FOREIGN KEY (co_fat_cidadao_pec) REFERENCES tb_fat_cidadao_pec (co_seq_fat_cidadao_pec);
ALTER TABLE tb_fat_cad_individual ADD CONSTRAINT fk_sim_tb_fat_cad_individual_1 FOREIGN KEY (co_dim_cbo) REFERENCES tb_dim_cbo (co_seq_dim_cbo);
ALTER TABLE tb_fat_cad_individual ADD CONSTRAINT fk_sim_tb_fat_cad_individual_2 FOREIGN KEY (co_dim_cbo_cidadao) REFERENCES tb_dim_cbo (co_seq_dim_cbo);
ALTER TABLE tb_fat_cad_individual ADD CONSTRAINT fk_sim_tb_fat_cad_individual_3 FOREIGN KEY (co_dim_equipe) REFERENCES tb_dim_equipe (co_seq_dim_equipe);
ALTER TABLE tb_fat_cad_individual ADD CONSTRAINT fk_sim_tb_fat_cad_individual_11 FOREIGN KEY (co_dim_profissional) REFERENCES tb_dim_profissional (co_seq_dim_profissional);
ALTER TABLE tb_fat_cad_individual ADD CONSTRAINT fk_sim_tb_fat_cad_individual_15 FOREIGN KEY (co_dim_tempo) REFERENCES tb_dim_tempo (co_seq_dim_tempo);
ALTER TABLE tb_fat_cad_individual ADD CONSTRAINT fk_sim_tb_fat_cad_individual_16 FOREIGN KEY (co_dim_tempo_validade_recusa) REFERENCES tb_dim_tempo (co_seq_dim_tempo);
ALTER TABLE tb_fat_cad_individual ADD CONSTRAINT fk_sim_tb_fat_cad_individual_17 FOREIGN KEY (co_dim_tempo_validade) REFERENCES tb_dim_tempo (co_seq_dim_tempo);
ALTER TABLE tb_fat_cad_individual ADD CONSTRAINT fk_sim_tb_fat_cad_individual_26 FOREIGN KEY (co_dim_unidade_saude) REFERENCES tb_dim_unidade_saude (co_seq_dim_unidade_saude);
ALTER TABLE tb_fat_cad_individual ADD CONSTRAINT fk_sim_tb_fat_cad_individual_29 FOREIGN KEY (co_fat_cidadao_pec) REFERENCES tb_fat_cidadao_pec (co_seq_fat_cidadao_pec);
ALTER TABLE tb_fat_cad_individual ADD CONSTRAINT fk_sim_tb_fat_cad_individual_30 FOREIGN KEY (co_fat_cidadao_pec_responsvl) REFERENCES tb_fat_cidadao_pec (co_seq_fat_cidadao_pec);
