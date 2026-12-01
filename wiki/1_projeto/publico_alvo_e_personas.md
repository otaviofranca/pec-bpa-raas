# Público-alvo e personas

O sistema toca pessoas diferentes, com objetivos diferentes. As personas abaixo são descritas por papel, sem nomes, para não serem confundidas com pessoas reais.

## Resumo

| Persona | Usa o sistema? | O que precisa | Por onde começar |
|---|---|---|---|
| Responsável pela produção no CAPS | Sim, todo mês | Gerar a produção e corrigir glosas com pouco esforço | [Guia do usuário](../4_uso/guia_do_usuario.md) |
| Profissional de saúde do CAPS | Não diretamente | Saber registrar no PEC de forma que a produção saia certa | [Do atendimento ao faturamento](../2_contexto/do_atendimento_ao_faturamento.md) |
| Faturamento da FMS | Recebe os arquivos | Arquivos aceitos pelos sistemas oficiais; poder informar glosas | [Instrumentos de registro](../2_contexto/instrumentos_de_registro.md) |
| TI da FMS | Libera o acesso | Acesso seguro, somente leitura, ao banco do PEC | [Configuração de banco de dados](../3_instalacao/banco_de_dados.md) |
| Gestão do CAPS e da FMS | Acompanha | Entender as regras e decidir as pendências | [Regras de negócio](../5_tecnico/regras_de_negocio.md) |
| Quem mantém o código | Desenvolve | Regras claras, testes e documentação | [Guia de contribuição](../7_desenvolvimento/guia_de_contribuicao.md) |
| Outra unidade interessada | Futuro usuário | Saber se o sistema serve e como configurar | [Configuração da unidade](../3_instalacao/configuracao_da_unidade.md) |
| Paciente | Titular dos dados | Proteção dos dados e cuidado registrado corretamente | [Segurança e autenticação](../5_tecnico/seguranca.md) |

## Responsável pela produção no CAPS

**Quem é:** o profissional que, todo mês, fecha a produção da unidade e a entrega à FMS. Conhece o serviço e o PEC, mas não precisa saber programar.

**Objetivos**
- Gerar os arquivos da RAAS e do BPA logo depois do fechamento do mês.
- Entregar arquivos que o RAAS3 e o BPA-Mag aceitem na primeira vez.
- Corrigir glosas rapidamente e reenviar a produção.

**Dores, antes do sistema**
- Digitar de novo, nos programas oficiais, o que já estava no PEC.
- Descobrir erros de cadastro só quando a produção volta glosada.

**O que o sistema oferece**
- Tela com duas áreas: **Produção** (buscar, conferir, gerar, abrir a pasta) e **Glosas** (procurar o registro, corrigir na ficha, gerar de novo).
- Relatório que diz o que impede gerar e o que fazer, registro a registro.
- Proteção contra enviar por engano um arquivo recusado ([D09](../../docs/decisoes.md#d09-geração-bloqueada-tira-da-pasta-o-arquivo-da-geração-anterior)).

## Profissional de saúde do CAPS

**Quem é:** psicólogo, assistente social, médico, enfermeiro, técnico e demais profissionais que atendem e registram no PEC.

**Por que importa:** a produção sai do que eles registram. Um registro incompleto vira erro ou aviso no relatório, ou ação perdida.

**O que ajuda a produção sair certa**
- Registrar o **CID com subdivisão** quando houver (`F102`, não `F10`).
- Identificar os **participantes** das atividades em grupo; sem eles, a atividade não entra no BPA-I.
- Manter o cadastro do cidadão completo: CPF ou CNS, raça/cor, etnia (para indígenas), município e CEP.
- Lançar o procedimento certo, com o CBO da ocupação que o executou.

Os códigos que apontam cada problema estão em [Relatório de validação](../4_uso/relatorio_de_validacao.md).

## Faturamento da FMS

**Quem é:** a equipe da Fundação Municipal de Saúde de Teresina que recebe a produção das unidades.

**Objetivos:** receber arquivos que os sistemas oficiais aceitam e informar com clareza as glosas.

**Relação com o projeto**
- Algumas regras dependem da confirmação da FMS: origem `EXT`, autorização em branco, INE em branco, origem do paciente, destino, motivo de saída, local da ação, CID principal e outras ([pendências](../../docs/pendencias_fms.md)).
- Um erro reprova o arquivo inteiro: depois da correção, a unidade reenvia toda a produção do mês ([D60](../../docs/decisoes.md#d60-como-a-glosa-funciona)).

## TI da FMS

**Quem é:** a equipe que administra o servidor do PEC e autoriza acessos.

**Objetivos:** dar acesso sem risco ao banco de produção e aos dados dos pacientes.

**O que o sistema oferece**
- Exige só um usuário **somente leitura**, de preferência numa cópia ou réplica, e confere o modo somente leitura a cada conexão.
- Limite de 120 segundos por consulta.
- `tools/inspeciona_banco.py`, que lê só o catálogo do banco, nunca dados de pacientes, e pode ser rodado pela própria TI.

Detalhes em [Configuração de banco de dados](../3_instalacao/banco_de_dados.md).

## Gestão do CAPS e da FMS

**Quem é:** a chefia do serviço e a gestão municipal.

**Objetivos:** entender de onde vem cada número da produção, decidir as regras pendentes e acompanhar o projeto.

**O que o sistema oferece:** as regras e decisões documentadas, com data e situação ([Regras de negócio](../5_tecnico/regras_de_negocio.md)); um dicionário de dados para a chefia, mantido fora do repositório ([D72](../../docs/decisoes.md#d72-dicionário-de-dados-para-a-chefia)); e esta wiki. O sistema não tem painel nem gráficos, por decisão ([D04](../../docs/decisoes.md#d04-tela-no-navegador-servida-só-neste-computador)).

## Quem mantém o código

**Quem é:** o responsável pelo sistema, outros desenvolvedores e assistentes de IA, como o Claude Code, que seguem o [CLAUDE.md](../../CLAUDE.md).

**Objetivos:** mudar o sistema com segurança, sem quebrar regras nem expor dados.

**O que o projeto oferece:** regras inegociáveis, decisões registradas, 380 testes, CI, verificação de LGPD no commit e esta wiki. Comece pelo [Guia de contribuição](../7_desenvolvimento/guia_de_contribuicao.md).

## Outra unidade interessada

**Quem é:** outro CAPS ou serviço que registra no PEC e informa produção em BPA ou RAAS.

**O que precisa saber:** o código é o mesmo para todas as unidades; o que muda fica em `config/<unidade>.yml`. Antes do primeiro envio, a unidade precisa do acesso ao banco, da verificação das consultas no PEC dela e de um teste de importação ([Configuração da unidade](../3_instalacao/configuracao_da_unidade.md)).

## Paciente, titular dos dados

**Quem é:** cada pessoa atendida, cujos dados de saúde a LGPD classifica como **dados pessoais sensíveis**.

**Interesse:** que os dados fiquem protegidos e que o cuidado recebido seja registrado e financiado corretamente.

**Como o projeto protege:** dado pessoal só onde é indispensável (os arquivos de produção, as correções de glosa e a tela); nunca no Git, em logs, em mensagens de erro, em relatórios ou em conversas com IA ([Segurança e autenticação](../5_tecnico/seguranca.md)).

## Leia também

- [Visão geral](visao_geral.md)
- [Guia do usuário](../4_uso/guia_do_usuario.md)
- [Canais de comunicação](../9_comunidade/canais_de_comunicacao.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← História do projeto](historia.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Status do projeto →](status.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
