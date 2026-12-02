# Canais de comunicação

Onde levar cada assunto. Em todos os canais vale a mesma regra: **nenhum dado de paciente**. Descreva o problema pela estrutura (a mensagem, o código do relatório, o tipo de linha, o ID técnico), nunca pelo conteúdo.

## Por assunto

| Assunto | Canal |
|---|---|
| Dúvida de uso, erro na tela, mensagem estranha | Primeiro, [Solução de problemas](../3_instalacao/solucao_de_problemas.md) e [Perguntas frequentes](../4_uso/faq.md); depois, o responsável pelo sistema |
| Defeito no sistema ou sugestão de melhoria | Issue no repositório do GitHub, que é público: nunca com dado de paciente, print de tela real ou trecho de arquivo de produção |
| Mudança no código ou na documentação | Ramo e pull request ([Fluxo de Git](../7_desenvolvimento/fluxo_de_git.md)) |
| Problema de segurança ou suspeita de dado pessoal exposto | Só direto com o responsável, nunca em issue ([SECURITY.md](../../SECURITY.md#como-relatar-um-problema-de-segurança)) |
| Regra de preenchimento, glosa, aceitação de um campo pela FMS | Faturamento da FMS, com a lista de [pendências](../../docs/pendencias_fms.md) |
| Acesso ao banco do PEC, versão do PEC, carga noturna | TI da FMS ([Configuração de banco de dados](../3_instalacao/banco_de_dados.md)) |
| Decisão nova ou mudança de regra | Responsável pelo sistema, com registro em [docs/decisoes.md](../../docs/decisoes.md) |

## Como escrever uma issue

- **Título** curto, com o que acontece: "Geração da RAAS bloqueia com CORRECAO_NAO_APLICADA depois de remover glosa".
- **Passos** para reproduzir, de preferência com o banco simulado e a unidade fictícia `caps_teste`.
- **O que era esperado** e **o que aconteceu**.
- **Versão** (`python -m pec_bpa_raas --version`), competência e unidade.
- **Mensagens e códigos** do relatório, com IDs técnicos.
- **Nunca:** nomes, CPF, CNS, endereços, datas de nascimento, trechos dos arquivos de produção ou capturas de tela com dados reais.

## Registros do projeto

As conversas viram documentos, para que nada dependa da memória de ninguém:

| O quê | Onde |
|---|---|
| Decisões | [docs/decisoes.md](../../docs/decisoes.md) |
| Perguntas à FMS e respostas | [docs/pendencias_fms.md](../../docs/pendencias_fms.md) |
| O que aconteceu em cada sessão de trabalho | [docs/situacao.md](../../docs/situacao.md) |
| Resultados dos testes de importação | [docs/operacao/teste_importacao.md](../../docs/operacao/teste_importacao.md) |
| Mudanças por versão | [CHANGELOG.md](../../CHANGELOG.md) |

## Leia também

- [Equipe e mantenedores](equipe.md)
- [Código de conduta](codigo_de_conduta.md)
- [Guia de contribuição](../7_desenvolvimento/guia_de_contribuicao.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Equipe e mantenedores](equipe.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Código de conduta →](codigo_de_conduta.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
