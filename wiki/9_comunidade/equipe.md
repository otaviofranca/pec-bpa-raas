# Equipe e mantenedores

## Responsável pelo sistema

O projeto é conduzido por um profissional do **CAPS AD II Dr. Clidenor**, de Teresina (PI), que criou o sistema, é dono do repositório no GitHub ([otaviofranca](https://github.com/otaviofranca)) e responde por ele.

O responsável:

- toma as **decisões de negócio**: o que vai em cada instrumento, que valor usar para campo que o PEC não tem, que regra adotar enquanto a FMS não responde. Elas ficam registradas em [docs/decisoes.md](../../docs/decisoes.md);
- **aprova as mudanças**: commits, envios e merges só acontecem quando o responsável pede;
- faz a ponte com a FMS e os **testes de importação** nos programas oficiais;
- é o primeiro contato para **problemas de segurança** ([SECURITY.md](../../SECURITY.md)).

## Quem participa

| Papel | Quem | Participação |
|---|---|---|
| Responsável e mantenedor | O profissional do CAPS AD II | Decide, aprova, testa e mantém |
| Faturamento da FMS | Equipe da Fundação Municipal de Saúde de Teresina | Recebe a produção, informa glosas e responde às [pendências](../../docs/pendencias_fms.md) |
| TI da FMS | Equipe que administra o PEC | Autoriza e fornece o acesso somente leitura |
| Equipe do CAPS | Profissionais que registram no PEC | A qualidade do registro é a qualidade da produção |
| Assistentes de IA | Ferramentas como o Claude Code | Ajudam a escrever código e documentação, sob as regras de [CLAUDE.md](../../CLAUDE.md) e com aprovação do responsável; não aparecem como coautores ([D06](../../docs/decisoes.md#d06-commit-e-push-só-quando-o-responsável-pedir)) |

## Como entrar

O repositório é público para leitura; para contribuir:

1. fale com o responsável;
2. leia o [Guia de contribuição](../7_desenvolvimento/guia_de_contribuicao.md), o [SECURITY.md](../../SECURITY.md) e o [Código de conduta](codigo_de_conduta.md);
3. trabalhe sempre com o banco simulado e dados fictícios.

## Leia também

- [Canais de comunicação](canais_de_comunicacao.md)
- [Público-alvo e personas](../1_projeto/publico_alvo_e_personas.md)
- [Licença e créditos](licenca_e_creditos.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Notas de versão](notas_de_versao.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Canais de comunicação →](canais_de_comunicacao.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
