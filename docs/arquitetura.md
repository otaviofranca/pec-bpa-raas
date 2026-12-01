# Arquitetura

Como o sistema é organizado e por quê. Para o que ele deve fazer, veja [requisitos.md](requisitos.md); para as regras de negócio, [decisoes.md](decisoes.md).

## Visão geral

```mermaid
flowchart LR
    PEC[("Banco do PEC<br>somente leitura")] -->|sql/*.sql| EXT[core/extracao]
    FTP["FTP do DATASUS<br>SIGTAP, BDSIA, CNES"] --> REF[core/sigtap<br>core/bdsia<br>core/cnes]
    CFG["config/&lt;unidade&gt;.yml"] --> RAAS
    CFG --> BPA
    EXT --> RAAS[raas/gerador]
    EXT --> BPA[bpa/gerador]
    REF --> RAAS
    REF --> BPA
    GL["Correções de glosa<br>dados/complementos/"] --> RAAS
    GL --> BPA
    RAAS --> LAY[core/layout<br>core/controle]
    BPA --> LAY
    LAY --> REL[core/relatorio]
    REL -->|sem erro bloqueante| ARQ["saida/&lt;unidade&gt;/&lt;competência&gt;/<br>AA…, PA…, protocolo, RELEXP.PRN"]
    REL -->|sempre| RTX["relatorio_raas.txt<br>relatorio_bpa.txt"]
    ARQ --> OF["RAAS3 e BPA-Mag<br>(importação manual)"]
    TELA["Tela local<br>interface/"] -->|mesmo executa| RAAS
    TELA -->|mesmo executa| BPA
```

A tela e a linha de comando chamam a mesma função `executa()` de cada sistema. Não há regra de negócio na tela.

## Estrutura do repositório

```text
.
├── src/pec_bpa_raas/        Código (pacote Python)
│   ├── __main__.py          Ponto de entrada único: python -m pec_bpa_raas <comando>
│   ├── caminhos.py          Todos os caminhos do projeto, num lugar só
│   ├── core/                Núcleo comum: layout, validação, relatório, banco, SIGTAP, CNES, BDSIA, glosas
│   ├── raas/                Regras e geração da RAAS-PSI (arquivo e protocolo)
│   ├── bpa/                 Regras e geração do BPA (BPA-C, BPA-I e RELEXP.PRN)
│   ├── interface/           Tela local: servidor HTTP, serviço, glosas e páginas (web/)
│   ├── ferramentas/         Comandos auxiliares: base do CNES, SIGTAP, diagnóstico do banco
│   ├── sql/                 Uma consulta ao PEC por arquivo
│   └── layouts/             Especificações dos layouts (YAML gerado das tabelas dos PDFs)
├── config/                  Uma configuração por unidade
├── dados/                   SIGTAP e BDSIA (públicos, versionados); cnes/ e complementos/ (fora do Git)
├── db_simulado/             Esquema do banco fictício de teste e docker-compose
├── tests/                   Testes automatizados (pytest)
├── tools/                   Ferramentas de desenvolvimento e verificação de segurança
├── docs/                    Documentação (índice em docs/README.md)
├── wiki/                    Wiki do projeto (início em wiki/README.md; índice e navegação em wiki/_Sidebar.md)
├── .github/                 CI (testes, lint, segurança) e Dependabot
├── .githooks/pre-commit     Bloqueia commit com dado pessoal ou segredo
├── saida/                   Arquivos gerados (fora do Git)
└── referencia_real/         Arquivos reais antigos, só nesta máquina (fora do Git)
```

O código fica em `src/` (layout recomendado pela PyPA) para que os testes rodem contra o pacote instalado, e não contra arquivos soltos na raiz. O pacote é instalado em modo editável (`pip install -e .`), e o sistema sempre roda a partir do repositório: configuração, dados e saída ficam na raiz, e `caminhos.py` aponta para eles.

## Módulos

### `core/`: núcleo comum

| Módulo | Responsabilidade |
|---|---|
| `layout.py` | Monta e interpreta linhas de largura fixa a partir das especificações em `layouts/`, com os ajustes por unidade (`layout_overrides`). Confere posições contíguas e o CR+LF |
| `controle.py` | Campo de controle: (Σ código do procedimento + quantidade) mod 1111 + 1111; na RAAS, soma também CNES + CNS das linhas 15 |
| `validadores.py` | CNS, CPF, CNES, CBO, SIGTAP, IBGE (com dígito verificador), CID, competência e data. Devolvem `bool` e nunca registram o valor |
| `texto.py` | Normalização de texto: maiúsculas, sem acento, só caracteres aceitos |
| `relatorio.py` | Relatório de erros e avisos por registro, só com IDs técnicos; recusa identificador com cara de documento |
| `banco.py` | Conexão somente leitura conferida e execução das consultas de `sql/`, sem detalhes do driver nas mensagens |
| `extracao.py` | Junta as consultas da competência num dicionário de dados por paciente e ação |
| `producao.py` | Regras comuns a RAAS e BPA: identificação (CPF primeiro), duplicidade, sexo, idade, CID, quantidade, município, CEP e lista de procedimentos |
| `sigtap.py`, `bdsia.py`, `cnes.py` | Bases públicas do DATASUS: download, cache em `dados/` e consultas |
| `config.py` | Leitura e validação de `config/<unidade>.yml` |
| `arquivo.py` | Nome dos arquivos, gravação em ASCII recusada com erro bloqueante, retirada do arquivo de geração anterior |
| `glosas.py` | Correções de glosa: guarda, aplica, confere de novo e bloqueia se o PEC mudou |
| `complementos.py` | CNS ou CPF digitado para quem não tem nenhum dos dois no PEC |

### `raas/` e `bpa/`

Cada sistema tem o mesmo desenho:

- `regras.py`: regras explícitas do instrumento (RAAS: drogas, destino, cobertura de ESF, classificação; BPA: instrumento C ou I e contagem);
- `gerador.py`: transforma os dados extraídos nas linhas do arquivo, registrando cada problema no relatório;
- `__main__.py`: `executa()` (extração, validação, gravação) e a linha de comando;
- `protocolo.py` (RAAS) e `relexp.py` (BPA): o relatório que acompanha o arquivo, no formato do programa oficial.

### `interface/`: tela local

| Módulo | Responsabilidade |
|---|---|
| `servidor.py` | Servidor HTTP da biblioteca padrão, só em 127.0.0.1, com senha por abertura, cabeçalhos de segurança e fechamento automático |
| `servico.py` | O que a tela pede (buscar, gerar, estado do mês), sem HTTP, para ser testado |
| `glosas_tela.py` | Aba Glosas: procurar registro, abrir ficha, guardar e remover correção |
| `ficha.py` | Conversão entre o valor do arquivo e o da ficha (CPF e CNS mascarados) |
| `web/` | Páginas (HTML, CSS e JavaScript sem bibliotecas externas) |

### `ferramentas/`

Comandos da rotina que não geram arquivo: `cnes` (base mensal do CNES, em processo separado quando chamado pela tela), `sigtap` e `diagnostico`.

## Fluxo de uma execução

`executa(cfg, competencia, validar_apenas, pasta, conn)`, igual na RAAS e no BPA:

1. Confere a configuração do sistema.
2. Carrega o SIGTAP da competência (baixa, se `sigtap_automatico`) e o layout com os ajustes da unidade.
3. RAAS: resolve a versão do BDSIA (erro bloqueante se não houver).
4. Extrai do PEC (`core/extracao.py`) e aplica CNS/CPF digitados.
5. Restringe aos procedimentos da unidade e confere com a base do CNES (avisos).
6. Monta as linhas (`gerador.py`), com as correções de glosa do mês e todas as conferências; cada problema vira ocorrência no relatório.
7. Grava o relatório. Com erro bloqueante, tira da pasta o arquivo da geração anterior (D09) e para.
8. Sem erro e sem `--validar-apenas`: grava o arquivo (ASCII, CR+LF) e o protocolo ou o `RELEXP.PRN`.

## Onde ficam os dados

| Caminho | Conteúdo | No Git? | Dado pessoal? |
|---|---|---|---|
| `src/pec_bpa_raas/sql/`, `layouts/` | Consultas e especificações | Sim | Não |
| `config/` | Configuração das unidades (CNES, CNPJ, preferências) | Sim | Não |
| `dados/sigtap/`, `dados/bdsia.json` | Tabelas públicas do DATASUS | Sim | Não |
| `dados/cnes/` | Base do CNES da unidade | **Não** | CNS de profissionais |
| `dados/complementos/` | Correções de glosa e documentos digitados | **Não** | Sim |
| `saida/` | Arquivos gerados e relatórios | **Não** | Sim (arquivos de produção) |
| `referencia_real/` | Arquivos de produção reais de 2020/2021 | **Não** | Sim |
| `.env` | Acesso ao banco | **Não** | Segredo |

## Layouts de largura fixa

As tabelas posição a posição de [especificacao/layout_bpa.md](especificacao/layout_bpa.md) e [layout_raas.md](especificacao/layout_raas.md) foram transcritas dos PDFs oficiais (`docs/oficiais/`). `tools/gera_specs.py` gera delas os YAML de `src/pec_bpa_raas/layouts/`, acrescentando só o que os PDFs descrevem em texto livre (domínios e exceções). O código nunca define posição de campo. Diferenças dos programas oficiais em relação ao PDF (por exemplo, o cabeçalho da RAAS com 146 posições) ficam em `layout_overrides` na configuração da unidade, sem alterar a especificação.

## Como estender

| Para | Faça |
|---|---|
| Nova unidade | Copie `config/caps_ad.yml` e ajuste ([configuracao.md](operacao/configuracao.md)) |
| Mudar uma consulta | Edite o arquivo em `src/pec_bpa_raas/sql/`; o cabeçalho de comentário diz as tabelas e o status |
| Nova consulta | Crie `sql/<nome>.sql` e chame `consulta(conn, "<nome>", parametros)`; `tests/test_comandos.py` exige que toda consulta exista e seja usada |
| Layout novo do DATASUS | Atualize o PDF e a tabela em `docs/especificacao/`, rode `python tools/gera_specs.py` e os testes |
| Novo procedimento | Inclua em `procedimentos_permitidos`; o instrumento vem do SIGTAP |

## Testes

| Camada | Arquivos | Precisa de |
|---|---|---|
| Unidade (regras, layout, validadores, glosas, tela) | maioria de `tests/` | Nada |
| Execução completa sem banco | `test_execucao.py` | Nada (extração trocada por dados fictícios) |
| Ponta a ponta no banco simulado | `test_*_simulado.py`, parte de `test_painel.py` | Banco simulado (marca `banco`; pulados sem ele) |
| Ida e volta com arquivos reais | `test_referencia_real.py` | `referencia_real/` (pulados sem ela; só contagens) |
| Segurança do repositório | `test_verifica_seguranca.py` | Git |
| Documentação e wiki | `test_documentacao.py` (links, âncoras, índice e navegação da wiki) | Nada |

## Limitações conhecidas

- **Extração em dobro na tela:** "Buscar dados do PEC" roda RAAS e BPA em sequência, cada um com a extração completa e as consultas ao FTP. É correto, mas dobra o tempo de espera.
- **Senha da tela na linha de comando do navegador:** visível para outros processos do mesmo usuário enquanto a janela está aberta. Risco aceito: quem tem esse acesso já tem acesso aos arquivos ([SECURITY.md](../SECURITY.md#tela-local)).
- **BPA-C:** os erros apontam folha e sequência anteriores à fusão das linhas iguais, e `FOLHA_EXCEDIDA` pode aparecer duas vezes. Só afeta a mensagem.
- **Guarda do relatório:** um ID técnico com 11 dígitos ou mais interromperia a geração com erro (proteção contra documento no relatório). Os IDs do PEC são bem menores.
- **Tipagem:** o código não tem anotações de tipo nem checagem estática (mypy).
