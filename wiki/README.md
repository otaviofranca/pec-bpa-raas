# Wiki do PEC → BPA e RAAS

Bem-vindo à wiki do **PEC → BPA e RAAS**, o sistema que gera, direto do Prontuário Eletrônico do Cidadão (**PEC e-SUS APS**), os arquivos de produção que o SUS exige das unidades de saúde. Hoje ele gera a **RAAS-PSI** e o **BPA** de um Centro de Atenção Psicossocial (CAPS) de Teresina (PI). A ambição é maior: fazer do PEC o **prontuário único** do cidadão, em que o que é registrado no atendimento basta para informar e financiar a produção, sem digitar tudo de novo em outro sistema.

Esta wiki conta a história do projeto, explica o contexto do SUS, ensina a instalar, usar, manter e estender o sistema e registra o que vem pela frente.

> **Fonte da verdade.** As regras que o sistema segue (layouts oficiais, decisões, mapeamentos) estão nos documentos de [`docs/`](../docs/README.md). A wiki resume e explica; se as duas divergirem, valem os documentos de `docs/`, e a wiki deve ser corrigida.
>
> **LGPD.** Nada nesta wiki contém dado de paciente. Exemplos usam só dados fictícios.

## Comece por aqui

| Se você quer... | Leia |
|---|---|
| Entender o projeto em poucos minutos | [Visão geral](1_projeto/visao_geral.md) |
| Saber por que ele existe e aonde quer chegar | [Problema e solução](1_projeto/problema_e_solucao.md) e [A visão do prontuário único](1_projeto/prontuario_unico.md) |
| Conhecer a história, do primeiro dia até hoje | [História do projeto](1_projeto/historia.md) |
| Ver em que pé está e o que vem depois | [Status](1_projeto/status.md) e [Roadmap](1_projeto/roadmap.md) |
| Gerar a produção do mês | [Guia do usuário](4_uso/guia_do_usuario.md) e [Tutoriais](4_uso/tutoriais.md) |
| Instalar numa unidade | [Pré-requisitos](3_instalacao/pre_requisitos.md) e [Instalação local](3_instalacao/instalacao_local.md) |
| Liberar o acesso ao banco do PEC (TI) | [Configuração de banco de dados](3_instalacao/banco_de_dados.md) |
| Resolver um problema | [Solução de problemas](3_instalacao/solucao_de_problemas.md) e [Perguntas frequentes](4_uso/faq.md) |
| Entender um termo (SIA, SIGTAP, competência...) | [Glossário](1_projeto/glossario.md) |
| Programar no projeto | [Guia de contribuição](7_desenvolvimento/guia_de_contribuicao.md) e [Arquitetura](5_tecnico/arquitetura.md) |
| Acrescentar um instrumento novo (APAC, AIH) | [Como estender o sistema](5_tecnico/como_estender.md) |

## Seções

| Seção | O que tem |
|---|---|
| [1. O projeto](1_projeto/README.md) | Visão geral, problema e solução, visão do prontuário único, história, personas, status, roadmap, glossário e lições aprendidas |
| [2. Contexto do SUS](2_contexto/README.md) | Sistemas de informação do SUS, instrumentos de registro da produção, o PEC e-SUS APS e o caminho do atendimento até o faturamento |
| [3. Instalação e configuração](3_instalacao/README.md) | Pré-requisitos, instalação, Docker, variáveis de ambiente, banco de dados, configuração da unidade e solução de problemas |
| [4. Uso](4_uso/README.md) | Guia do usuário, tutoriais, funcionalidades, telas, exemplos, comandos, relatório de validação, glosas e perguntas frequentes |
| [5. Técnico](5_tecnico/README.md) | Arquitetura, diagramas, estrutura de pastas, tecnologias, decisões de arquitetura, regras de negócio, layouts, mapeamento do PEC, segurança e como estender |
| [6. API local](6_api/README.md) | A API da tela: autenticação, endpoints, exemplos, códigos de erro, eventos e integrações externas |
| [7. Desenvolvimento](7_desenvolvimento/README.md) | Contribuição, padrões de código, fluxo de Git, revisão de código e testes automatizados |
| [8. Operação](8_operacao/README.md) | Ambientes, CI/CD, implantação, reversão, monitoramento e cópias de segurança |
| [9. Comunidade](9_comunidade/README.md) | Notas de versão, equipe, canais de comunicação, código de conduta, licença e créditos |

Índice completo, página por página: [_Sidebar.md](_Sidebar.md).

## O projeto em números (01/12/2026)

| | |
|---|---|
| Versão | 0.4.0 ([notas de versão](9_comunidade/notas_de_versao.md)) |
| Instrumentos gerados | RAAS-PSI (RAAS3) e BPA consolidado e individualizado (BPA-Mag) |
| Unidade em uso | CAPS AD II Dr. Clidenor, Teresina (PI), CNES 3788032 |
| Procedimentos da unidade | 18 (10 da RAAS, 7 do BPA-C e 1 do BPA-I) |
| Consultas ao PEC | 15 arquivos SQL, 26 tabelas, somente leitura |
| Conferências antes de gerar | 53 códigos de erro e aviso no relatório |
| Testes automatizados | 380, com cobertura de 85% |
| Situação | Formato aceito pelo RAAS3 e pelo BPA-Mag com dados fictícios; **ainda sem rodar no PEC real** ([status](1_projeto/status.md)) |

## Como esta wiki é mantida

- As páginas ficam na pasta `wiki/` do repositório, entram por pull request e passam pela mesma verificação de LGPD da CI que o código.
- Cada página termina com um rodapé de navegação (anterior, início, índice, próxima), gerado por `python tools/gera_navegacao_wiki.py` a partir do [_Sidebar.md](_Sidebar.md). O texto comum do rodapé fica em [_Footer.md](_Footer.md).
- `tests/test_documentacao.py` confere todos os links, que toda página está no índice e que a navegação está em dia.
- Página nova: crie o arquivo na seção, inclua no `_Sidebar.md` e no `README.md` da seção, rode o gerador da navegação e os testes. Veja o [Guia de contribuição](7_desenvolvimento/guia_de_contribuicao.md#documentação-e-wiki).

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[Início](README.md) · [Índice](_Sidebar.md) · [1. O projeto →](1_projeto/README.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
