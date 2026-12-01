# Decisões de arquitetura (ADRs)

As escolhas estruturais do sistema, no formato de registro de decisão de arquitetura: contexto, decisão, consequências. Elas resumem decisões já registradas em [docs/decisoes.md](../../docs/decisoes.md), que é a fonte: cada ADR aponta a decisão de origem. As regras de preenchimento, que são decisões de negócio, estão em [Regras de negócio](regras_de_negocio.md).

| ADR | Título | Situação | Origem |
|---|---|---|---|
| [ADR-01](#adr-01-banco-do-pec-somente-leitura) | Banco do PEC somente leitura | Em vigor | D01 |
| [ADR-02](#adr-02-nenhum-dado-pessoal-fora-do-indispensável) | Nenhum dado pessoal fora do indispensável | Em vigor | D02 |
| [ADR-03](#adr-03-banco-simulado-enquanto-não-há-acesso-ao-pec-real) | Banco simulado enquanto não há acesso ao PEC real | Em vigor | D03 |
| [ADR-04](#adr-04-tela-no-navegador-servida-só-no-próprio-computador) | Tela no navegador, servida só no próprio computador | Em vigor; substituiu a janela tkinter | D04 |
| [ADR-05](#adr-05-tudo-que-é-da-unidade-vem-de-configuração) | Tudo que é da unidade vem de configuração | Em vigor | D05 |
| [ADR-06](#adr-06-layout-gerado-dos-pdfs-oficiais) | Layout gerado dos PDFs oficiais | Em vigor | RNF01 |
| [ADR-07](#adr-07-diferenças-dos-programas-oficiais-em-layout_overrides) | Diferenças dos programas oficiais em `layout_overrides` | Em vigor | D10 |
| [ADR-08](#adr-08-uma-consulta-por-arquivo-sql) | Uma consulta por arquivo SQL | Em vigor | D01 |
| [ADR-09](#adr-09-o-sigtap-decide-o-instrumento) | O SIGTAP decide o instrumento | Em vigor | D51, D53 |
| [ADR-10](#adr-10-nenhum-arquivo-com-erro-e-retirada-do-anterior) | Nenhum arquivo com erro, e retirada do anterior | Em vigor | RNF05, D09 |
| [ADR-11](#adr-11-correções-de-glosa-reaplicadas-e-conferidas) | Correções de glosa reaplicadas e conferidas | Em vigor | D60, D61 |
| [ADR-12](#adr-12-pacote-em-src-com-comando-único) | Pacote em `src/`, com comando único | Em vigor | D08 |
| [ADR-13](#adr-13-verificação-de-lgpd-no-commit-e-na-ci) | Verificação de LGPD no commit e na CI | Em vigor | D06 |
| [ADR-14](#adr-14-não-contornar-os-programas-oficiais) | Não contornar os programas oficiais | Em vigor | D07, D12 |

## ADR-01: banco do PEC somente leitura

**Contexto.** O sistema lê o banco de produção do PEC, com dados de saúde de pacientes. Um erro de escrita seria grave.

**Decisão.** A conexão vem só do `.env`, abre a sessão em modo somente leitura (`default_transaction_read_only=on`) e confere isso a cada conexão; sem somente leitura, recusa. O único script do projeto que grava em banco é o populador do banco simulado, que recusa qualquer outro banco.

**Consequências.** Nenhuma possibilidade de alterar o PEC pelo sistema. Correções de dados são sempre feitas no próprio PEC; o sistema só guarda correções de glosa à parte.

## ADR-02: nenhum dado pessoal fora do indispensável

**Contexto.** A LGPD protege dados de saúde como sensíveis. Relatórios, logs e mensagens de erro costumam vazar dados sem querer.

**Decisão.** Relatórios só com IDs técnicos (`paciente:<co_cidadao>`, `acao:<ficha>:<id>`), recusando identificador com 11 dígitos ou mais; validadores devolvem só verdadeiro ou falso; erros do driver sem detalhes; nenhum log de pedidos na tela. **Exceção autorizada:** o nome do paciente aparece na tela, buscado no PEC na hora, sem ir para arquivo, relatório ou log.

**Consequências.** O relatório pode ser compartilhado para pedir ajuda; para investigar um erro inesperado, é preciso rodar pelo terminal.

## ADR-03: banco simulado enquanto não há acesso ao PEC real

**Contexto.** Sem acesso ao banco real no início, as consultas não podiam ser testadas.

**Decisão.** Um PostgreSQL com o esquema inferido do mapa `esus-mapeamento-sql` e dados 100% fictícios, com casos de erro de propósito; consultas marcadas como SIMULADO até a confirmação no banco real.

**Consequências.** Testes de ponta a ponta possíveis desde o primeiro dia, inclusive na CI. Mas o banco simulado **não prova** que o PEC real é igual: a verificação no banco real é obrigatória antes do uso.

## ADR-04: tela no navegador, servida só no próprio computador

**Contexto.** A primeira interface era uma janela tkinter. A área de glosas exigia fichas no formato dos formulários oficiais, difíceis de fazer em tkinter.

**Decisão.** Servidor Python da biblioteca padrão em 127.0.0.1, porta sorteada, senha nova a cada abertura, conferência do endereço, nenhum log, janela própria do Edge (`--app`). Duas áreas, Produção e Glosas, sem painel nem gráficos. A tela só chama os mesmos comandos da linha de comando. Visual aprovado em 27/11/2026.

**Consequências.** Interface mais rica sem dependências novas. Risco aceito: a senha aparece na linha de comando do navegador, visível para programas do mesmo usuário do Windows.

## ADR-05: tudo que é da unidade vem de configuração

**Contexto.** O projeto deve servir a outras unidades.

**Decisão.** CNES, CNPJ, órgão, sigla, destino, procedimentos e preferências em `config/<unidade>.yml`, conferido ao carregar. O código é o mesmo para todas as unidades.

**Consequências.** Unidade nova sem programação. Cada valor de unidade real que não vem do PEC nem de norma precisa de decisão registrada.

## ADR-06: layout gerado dos PDFs oficiais

**Contexto.** Os layouts oficiais são a fonte da verdade, e posições espalhadas no código seriam impossíveis de auditar.

**Decisão.** As tabelas posição a posição transcritas dos PDFs (`docs/especificacao/layout_*.md`) geram os YAML de `layouts/` por `tools/gera_specs.py`. O código nunca define posição de campo; um teste confere que os YAML estão em dia.

**Consequências.** Layout novo do DATASUS: atualizar o PDF e a tabela e regenerar. Os YAML não se editam à mão.

## ADR-07: diferenças dos programas oficiais em `layout_overrides`

**Contexto.** Os testes de importação mostraram que os programas oficiais gravam diferente do PDF: cabeçalho da RAAS com 146 posições em vez de 159, entre outros pontos.

**Decisão.** As diferenças ficam em `layout_overrides`, na configuração da unidade, sem alterar a especificação oficial. O carregamento confere de novo que as posições continuam contíguas e terminam em CR+LF. Cada ajuste de unidade real tem decisão registrada.

**Consequências.** A especificação continua fiel ao PDF, e o arquivo continua aceito pelos programas. Compatibilidade confirmada em 16/11/2026.

## ADR-08: uma consulta por arquivo SQL

**Contexto.** As consultas foram escritas contra um mapa, e não contra o banco real; vão precisar de ajustes.

**Decisão.** Cada consulta num arquivo de `sql/`, com cabeçalho de título, status, tabelas e parâmetros, executada por `consulta(conn, "<nome>", parametros)`. Um teste exige que toda consulta citada exista e que todo arquivo seja usado.

**Consequências.** Ajustar ao banco real mexe só nos `.sql` e nos mapeamentos, sem tocar no código.

## ADR-09: o SIGTAP decide o instrumento

**Contexto.** Listas externas de procedimentos tinham erros; a tabela oficial muda a cada competência.

**Decisão.** Código, nome e instrumento de cada procedimento vêm do SIGTAP da competência: 09 para a RAAS, só 01 para o BPA-C, só 02 para o BPA-I. Quando aceita os dois BPA, vale um só por procedimento na competência, pela configuração da unidade.

**Consequências.** O sistema acompanha a tabela oficial sem mudança de código.

## ADR-10: nenhum arquivo com erro, e retirada do anterior

**Contexto.** Arquivo com erro seria glosado; um arquivo antigo ao lado do relatório novo poderia ser enviado por engano.

**Decisão.** Com erro bloqueante, nada é gravado, e o arquivo da geração anterior vai para `anteriores/<data-hora>/`, com aviso. Nada é apagado; só validar não mexe em nada.

**Consequências.** A pasta do mês só contém arquivos que passaram em todas as conferências.

## ADR-11: correções de glosa reaplicadas e conferidas

**Contexto.** Um erro reprova o arquivo inteiro, e a produção do mês é gerada de novo. A correção precisa sobreviver às novas gerações, sem esconder mudanças no PEC.

**Decisão.** A correção fica guardada por unidade e competência, fora do Git, junto com o valor que o PEC tinha. Em toda geração, é reaplicada; se o PEC mudou ou o registro sumiu, a geração bloqueia até a glosa ser conferida.

**Consequências.** Correção feita uma vez vale para o mês; nunca sobrescreve em silêncio um dado que mudou no prontuário.

## ADR-12: pacote em `src/`, com comando único

**Contexto.** Até 27/11/2026, o código ficava em pastas soltas na raiz, com vários pontos de entrada.

**Decisão.** Pacote Python em `src/pec_bpa_raas/`, instalado em modo editável; `python -m pec_bpa_raas <comando>` como entrada única; `pyproject.toml` como fonte de metadados e configuração; caminhos só por `caminhos.py`.

**Consequências.** Testes contra o pacote instalado; instalação reproduzível; um só lugar para cada coisa.

## ADR-13: verificação de LGPD no commit e na CI

**Contexto.** A regra de não versionar dados pessoais dependia de atenção a cada envio.

**Decisão.** `tools/verifica_seguranca.py` roda no gancho de commit (no conteúdo preparado) e na CI (em todos os arquivos). Bloqueia caminhos proibidos, arquivos de produção, números com dígito verificador válido de CPF ou CNS (exceto os prefixos fictícios) e segredos, sem nunca mostrar o valor.

**Consequências.** Proteção automática. Número sabidamente fictício fora dos prefixos precisa da marca `lgpd: ficticio` na linha.

## ADR-14: não contornar os programas oficiais

**Contexto.** Diante de erros do BPA-Mag e do RAAS3, seria tentador ajustar o arquivo para "passar" ou copiar o código interno que os programas gravam.

**Decisão.** Não alterar o arquivo para contornar erro de programa oficial, não mexer na base deles e não reproduzir o código interno das posições reservadas: arquivo de sistema externo deixa em branco e se identifica como `EXT`.

**Consequências.** Problemas de versão dos programas são resolvidos neles. A origem `EXT` está entre as confirmações pedidas à FMS.

## Como registrar uma decisão nova

1. Registre a decisão em [docs/decisoes.md](../../docs/decisoes.md), com número, data, situação e onde está no código.
2. Para mudar uma decisão, registre a nova e marque a antiga como substituída: nada é apagado.
3. Se for estrutural, acrescente ou atualize o ADR correspondente nesta página.

## Leia também

- [Regras de negócio](regras_de_negocio.md)
- [Arquitetura do sistema](arquitetura.md)
- [História do projeto](../1_projeto/historia.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Stack tecnológica](stack_tecnologica.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Regras de negócio →](regras_de_negocio.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
