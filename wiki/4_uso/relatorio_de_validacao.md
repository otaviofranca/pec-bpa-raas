# Relatório de validação

Toda execução grava, na pasta do mês, `relatorio_raas.txt` e `relatorio_bpa.txt`. Eles dizem o que impede gerar o arquivo e o que pede atenção, registro a registro, **sem nenhum dado pessoal**. Na tela, o mesmo conteúdo aparece em "O que impede gerar" e nos avisos, com o nome do paciente buscado no PEC só para a tela.

## Formato

```text
nivel;registro;campo;codigo;mensagem
ERRO;paciente:9001;ras_cnspct;CNS_INVALIDO;CNS do paciente inválido
```

| Coluna | Conteúdo |
|---|---|
| `nivel` | `ERRO` impede a geração; `AVISO` não impede, mas pede atenção |
| `registro` | ID técnico, nunca nome ou documento (tabela abaixo) |
| `campo` | Nome técnico do campo do layout, ou o assunto (`documento`, `arquivo`, `glosa`) |
| `codigo` | Um dos 53 códigos desta página |
| `mensagem` | Texto curto do código |

### Registros

| Registro | O que identifica |
|---|---|
| `paciente:<n>` | O `co_cidadao` do PEC |
| `acao:<ficha>:<n>` | Uma ação, com a ficha de origem (por exemplo, `acao:FAI:21`) |
| `glosa:<sistema>` | Uma correção de glosa |
| `arquivo:<nome>` | Um arquivo da pasta do mês |

O relatório recusa qualquer identificador com 11 dígitos ou mais, que poderia ser CPF ou CNS ([D02](../../docs/decisoes.md#d02-nenhum-dado-pessoal-em-relatório-log-ou-mensagem-de-erro)).

### Nomes dos campos mais comuns

| Campo técnico | Na tela |
|---|---|
| `ras_cnspct`, `prd_cnspac` | Cartão SUS |
| `ras_cpfpct`, `prd_cpf_pcnte` | CPF |
| `ras_datanascim`, `prd_dtnasc` | Data de nascimento |
| `ras_raca`, `prd_raca` / `ras_etnia`, `prd_etnia` | Raça/cor / Etnia |
| `ras_munpcnte`, `prd_ibge` / `ras_ceppcnte`, `prd_cep_pcnte` | Município / CEP |
| `pap_cidp`, `prd_cid` | CID principal / CID |
| `ras_cbo`, `prd_cbo` / `ras_cns`, `prd_cnsmed` | CBO / CNS do profissional |
| `ras_acao`, `prd_pa` | Procedimento |

## Os códigos

**53 códigos:** 32 erros, 19 avisos e 2 que dependem do caso. As mensagens estão em [`core/relatorio.py`](../../src/pec_bpa_raas/core/relatorio.py).

### Documento e cadastro do paciente

| Código | Nível | Mensagem | O que fazer |
|---|---|---|---|
| `CNS_INVALIDO` | Erro | CNS do paciente inválido | Corrigir o cartão SUS no cadastro do cidadão |
| `CPF_INVALIDO` | Erro; aviso se houver CNS válido | CPF do paciente inválido | Corrigir o CPF. Com CNS válido, o CNS é usado e vira só aviso |
| `SEM_DOCUMENTO` | Erro | Paciente sem CNS e sem CPF | Completar o cadastro no PEC, ou digitar um dos dois na ficha (**Corrigir**) |
| `DOIS_DOCUMENTOS` | Erro | Preencha CPF ou cartão SUS, nunca os dois | Na ficha de glosa, informar só um |
| `DOCUMENTO_DIGITADO` | Aviso | CNS ou CPF digitado na ficha da tela, pois o PEC está sem os dois | Completar o cadastro no PEC |
| `PACIENTE_DUPLICADO` | Erro | Mesmo documento em mais de um cadastro: unificar no PEC | Unificar os cadastros no PEC |
| `PACIENTE_NAO_LOCALIZADO` | Erro | Ação sem cidadão localizado no PEC | Conferir no PEC o cidadão ligado à ação |
| `CAMPO_OBRIGATORIO` | Erro | Campo obrigatório vazio | Preencher no PEC o campo indicado |
| `IBGE_INVALIDO` | Erro | Código de município inválido | Corrigir o município do cidadão |
| `CEP_INVALIDO` | Erro | CEP deve ter 8 dígitos | Corrigir o CEP |
| `ETNIA_OBRIGATORIA` | Erro | Etnia obrigatória para raça/cor indígena | Informar a etnia no cadastro |

### Procedimento, CID e profissional (SIGTAP)

| Código | Nível | Mensagem | O que fazer |
|---|---|---|---|
| `CID_INCOMPATIVEL` | Erro | CID não aceito para o procedimento no SIGTAP | Registrar um CID aceito, com subdivisão quando houver (`F102`, não `F10`) |
| `CID_INVALIDO` | Erro | CID em formato inválido | Corrigir o CID no atendimento |
| `CID_OBRIGATORIO` | Erro | Procedimento exige CID e não há CID para o atendimento | Registrar o CID no atendimento |
| `CID_AUSENTE` | Aviso | Sem CID para o atendimento | Registrar o CID no atendimento |
| `CID_DO_HISTORICO` | Aviso | Sem CID no mês: usado o mais recente do paciente na unidade | Registrar o CID do mês, se houver ([D33](../../docs/decisoes.md#d33-cid-principal-da-raas)) |
| `SEXO_INCOMPATIVEL` | Erro | Sexo do paciente não permitido para o procedimento no SIGTAP | Conferir o procedimento ou o cadastro |
| `IDADE_INCOMPATIVEL` | Erro | Idade do paciente fora da faixa do procedimento no SIGTAP | Conferir o procedimento ou a data de nascimento |
| `IDADE_OBRIGATORIA` | Erro | Procedimento exige idade no BPA-C, mas não há paciente com nascimento | Conferir os participantes e as datas de nascimento |
| `CBO_INVALIDO` | Erro | CBO do executante ausente ou inválido | Conferir o CBO do profissional |
| `CBO_INCOMPATIVEL` | Erro | CBO não permitido para o procedimento no SIGTAP | Conferir quem executou e o procedimento lançado |
| `CNS_PROFISSIONAL_INVALIDO` | Erro | CNS do executante ausente ou inválido | Corrigir o cadastro do profissional |
| `QUANTIDADE_ACIMA_DO_MAXIMO` | Aviso | Quantidade no mês acima do máximo do SIGTAP: o excedente pode ser glosado | Procurar lançamento duplicado |
| `AUTORIZACAO_OBRIGATORIA` | Erro | Procedimento exige autorização no SIGTAP e o PEC não guarda o número | Conferir se foi lançado por engano ([D13](../../docs/decisoes.md#d13-autorização-da-raas-em-branco-no-caps)) |
| `PROCEDIMENTO_NAO_SIGTAP` | Aviso | Código não é SIGTAP: ação não entra no arquivo | Conferir o código lançado (por exemplo, um código CDS) |
| `PROCEDIMENTO_FORA_DA_TABELA` | Aviso na geração; erro na correção de glosa | Procedimento não consta no SIGTAP da competência: ação não entra no arquivo | Conferir o código; na ficha de glosa, escolher um procedimento da tabela |
| `PROCEDIMENTO_FORA_DA_LISTA` | Aviso | Procedimento fora da lista da unidade: ação não entra no arquivo | Conferir o lançamento ou incluir o código na lista, com decisão registrada |
| `CLASSIFICACAO_INDEFINIDA` | Erro | Classificação do serviço 115 indefinida para o procedimento | Conferir `classificacao_preferida` na configuração e o SIGTAP |
| `SERVICO_INDEFINIDO` | Erro | Procedimento exige serviço/classificação e não foi possível definir | Conferir `servico_classificacao_preferida` e o CNES da unidade |
| `INSTRUMENTO_INVALIDO` | Erro | Instrumento configurado deve ser C ou I | Corrigir `instrumento_quando_ambos` ou `instrumento_por_procedimento` |
| `ATIVIDADE_SEM_PARTICIPANTE` | Aviso | Atividade sem participantes identificados não entra no BPA-I: registrar os participantes no PEC | Registrar os participantes, para não perder a produção |

### Regras da RAAS

| Código | Nível | Mensagem | O que fazer |
|---|---|---|---|
| `ADMISSAO_SEM_CONSULTA` | Aviso | Sem atendimento individual no histórico: admissão pela primeira ação do paciente na unidade | Conferir a data de admissão ([D35](../../docs/decisoes.md#d35-data-de-admissão)) |
| `ADMISSAO_ANTES_DA_CONSULTA` | Aviso | Há atendimento antes da primeira consulta: admissão pela data desse atendimento | Conferir a data de admissão |
| `LOCAL_SEM_REGRA` | Erro | Local de atendimento sem regra C/T na configuração | Definir `local_padrao` ou incluir o local em `local_por_descricao` |
| `DROGA_INCOERENTE` | Erro | Usuário de drogas Sim exige ao menos um tipo; Não exige nenhum | Na ficha de glosa, acertar o uso de drogas e os tipos |

### Layout e formato

| Código | Nível | Mensagem | O que fazer |
|---|---|---|---|
| `FORMATO_INVALIDO` | Erro | Formato inválido para o campo | Conferir o dado no PEC (data, número) |
| `TAMANHO_EXCEDIDO` | Erro | Valor maior que o tamanho do campo | Conferir o dado no PEC |
| `FORA_DO_DOMINIO` | Erro | Valor fora dos códigos aceitos pelo layout | Conferir o código (por exemplo, raça/cor) |
| `TEXTO_TRUNCADO` | Aviso | Texto cortado no tamanho do campo | Conferir se o texto cortado ainda identifica bem (nome, endereço) |
| `CAMPO_DESCONHECIDO` | Erro | Valor informado para campo inexistente no layout | Problema de programa ou de `layout_overrides`: avisar quem mantém o sistema |
| `FOLHA_EXCEDIDA` | Erro | Limite de 999 folhas excedido | Avisar quem mantém o sistema |

### Bases públicas

| Código | Nível | Mensagem | O que fazer |
|---|---|---|---|
| `BDSIA_INDISPONIVEL` | Erro | BDSIA desta competência não publicado pelo DATASUS | Aguardar a publicação ([D17](../../docs/decisoes.md#d17-bdsia-automático-e-sem-contorno)) |
| `BDSIA_LISTA_ANTIGA` | Aviso | Sem acesso ao DATASUS: usada a última lista salva do BDSIA | Conferir a internet antes de gerar o arquivo final |
| `BDSIA_SEM_VERSAO` | Aviso | BDSIA da competência não encontrado: a versão do banco sai em branco no RELEXP.PRN | Nada a fazer; não bloqueia |
| `SIGTAP_SEM_ACESSO` | Aviso | Sem acesso ao DATASUS: usada a tabela SIGTAP já salva | Conferir a internet antes de gerar o arquivo final |
| `CNES_SEM_BASE` | Aviso | Sem base do CNES salva até esta competência: use Atualizar base do CNES (ou python -m pec_bpa_raas cnes) | Atualizar a base do CNES |
| `CNES_PROFISSIONAL_AUSENTE` | Aviso | Profissional da ação não consta na unidade na base do CNES | Conferir o cadastro no CNES; a base pública pode estar atrasada |
| `CNES_CBO_DIFERENTE` | Aviso | CBO da ação diferente do registrado para o profissional no CNES | Conferir o CBO no CNES e no PEC |
| `CNES_SERVICO_AUSENTE` | Aviso | Unidade sem o serviço e a classificação exigidos pelo procedimento no CNES | Conferir se a unidade tem o serviço no CNES |

### Glosas e arquivos

| Código | Nível | Mensagem | O que fazer |
|---|---|---|---|
| `CORRECAO_APLICADA` | Aviso | Correção de glosa aplicada neste registro | Nada; confirma a correção |
| `CORRECAO_DESATUALIZADA` | Erro | O PEC mudou depois da correção: abra a glosa, confira e salve de novo ou remova | Abrir a glosa na aba Glosas ([D61](../../docs/decisoes.md#d61-correção-desatualizada-bloqueia)) |
| `CORRECAO_NAO_APLICADA` | Erro | Há correção de glosa para um registro que não está na produção: abra a glosa e remova ou refaça | Abrir a glosa e remover ou refazer |
| `ARQUIVO_ANTERIOR_RETIRADO` | Aviso | Geração bloqueada: o arquivo da geração anterior foi movido para a pasta anteriores, para não ser enviado por engano | Corrigir os erros e gerar de novo ([D09](../../docs/decisoes.md#d09-geração-bloqueada-tira-da-pasta-o-arquivo-da-geração-anterior)) |

## Leia também

- [Exemplos de uso](exemplos_de_uso.md)
- [Glosas](glosas.md)
- [Códigos de erro da API](../6_api/codigos_de_erro.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Atalhos e comandos](comandos_e_atalhos.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Glosas →](glosas.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
