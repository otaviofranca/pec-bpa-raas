# Licença e créditos

## Licença

**O projeto ainda não tem licença definida.** O repositório é público desde 02/12/2026, mas não traz arquivo de licença. Estar público permite ler o código; sem licença, valem as regras gerais de direito autoral: usar, copiar, modificar ou distribuir o código depende de autorização de quem detém os direitos.

A escolha da licença é uma **decisão pendente do responsável pelo sistema**, que ficou mais urgente com o repositório público. Alguns caminhos comuns:

| Tipo de licença | Exemplos | Efeito principal |
|---|---|---|
| Permissiva | MIT, Apache 2.0 | Qualquer um pode usar e adaptar, inclusive em sistemas fechados, mantendo o aviso de autoria |
| Copyleft | GPL 3.0 | Quem distribuir versão modificada precisa distribuir também o código, sob a mesma licença |
| Copyleft de rede | AGPL 3.0 | Como a GPL, estendida a quem oferece o sistema como serviço |
| Uso restrito | Sem licença aberta | O uso fica limitado ao que o responsável autorizar |

Quando a decisão for tomada, registre em [docs/decisoes.md](../../docs/decisoes.md), acrescente o arquivo `LICENSE` na raiz e atualize esta página.

## Dados e documentos de terceiros

| Material | Origem | Como o projeto usa |
|---|---|---|
| Layouts de exportação do BPA e da RAAS, notas do RAAS3 | DATASUS / Ministério da Saúde | Fonte da verdade dos formatos, guardados em `docs/oficiais/` |
| Tabela SIGTAP | DATASUS | Dado público, baixado a cada competência e guardado em `dados/sigtap/` |
| Versões do BDSIA | DATASUS | Dado público, em `dados/bdsia.json` |
| Base do CNES | DATASUS | Dado público com CNS de profissionais, guardado fora do Git |
| Formulários oficiais (RAAS, BPA-I, BPA-C) | Ministério da Saúde | Modelo das fichas da área Glosas |
| Portarias SAS 719/2007 e 384/2010 | Ministério da Saúde | Códigos de motivo de saída da RAAS |
| Logotipo da Fundação Municipal de Saúde | FMS de Teresina | Identificação na tela do sistema |

## Créditos

- **PEC e-SUS APS**, do Ministério da Saúde: o prontuário cujos dados o sistema lê.
- **`esus-mapeamento-sql`**: o mapa do esquema do banco do PEC que serviu de ponto de partida para as consultas e para o banco simulado ([inventário](../../docs/historico/inventario_esus_mapeamento.md)).
- **Guia de saúde mental da SMS de Porto Alegre (2024)**: fonte da regra de contagem do BPA-C ([D54](../../docs/decisoes.md#d54-contagem-no-bpa-c)).
- **Programas oficiais BPA-Mag e RAAS3**, do DATASUS: os arquivos exportados por eles, analisados só na estrutura, mostraram o formato que os programas realmente gravam.

### Software livre

| Projeto | Uso |
|---|---|
| Python | Linguagem do sistema |
| PostgreSQL | Banco do PEC e banco simulado |
| psycopg | Conexão com o PostgreSQL |
| PyYAML | Configuração e especificações |
| pytest, pytest-cov e coverage | Testes e cobertura |
| ruff | Lint |
| pgserver | PostgreSQL embutido para o banco simulado |
| Mermaid | Diagramas desta wiki, desenhados pelo GitHub |

Cada um tem a sua própria licença, que deve ser respeitada.

### Autoria

O sistema foi criado e é mantido pelo responsável pelo sistema no CAPS AD II ([Equipe e mantenedores](equipe.md)). Assistentes de IA ajudaram a escrever código e documentação sob a direção e a aprovação do responsável, e não figuram como coautores ([D06](../../docs/decisoes.md#d06-commit-e-push-só-quando-o-responsável-pedir)).

## Leia também

- [Equipe e mantenedores](equipe.md)
- [Código de conduta](codigo_de_conduta.md)
- [Stack tecnológica](../5_tecnico/stack_tecnologica.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Código de conduta](codigo_de_conduta.md) · [Início](../README.md) · [Índice](../_Sidebar.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
