# Diagramas e fluxogramas

Os diagramas do sistema, em Mermaid, que o GitHub desenha direto na página. Outros diagramas estão nas páginas de cada assunto: [instrumentos](../2_contexto/instrumentos_de_registro.md#como-o-sistema-escolhe-o-instrumento), [ciclo da glosa](../4_uso/glosas.md#o-ciclo-de-uma-glosa), [caminho do faturamento](../2_contexto/do_atendimento_ao_faturamento.md) e [roadmap](../1_projeto/roadmap.md).

## Contexto

Quem e o que se relaciona com o sistema.

```mermaid
flowchart LR
    RESP(["Responsável pela<br>produção"])
    TI(["TI da FMS"])
    FAT(["Faturamento da FMS"])
    SIS["PEC → BPA e RAAS"]
    PEC[("PEC e-SUS APS<br>PostgreSQL")]
    DS["DATASUS<br>SIGTAP, BDSIA, CNES"]
    OF["RAAS3 e BPA-Mag"]
    RESP -->|usa a tela ou o terminal| SIS
    TI -->|fornece acesso somente leitura| PEC
    SIS -->|lê, somente leitura| PEC
    SIS -->|baixa tabelas públicas| DS
    SIS -->|gera arquivos| OF
    RESP -->|importa e entrega| FAT
    FAT -->|informa glosas| RESP
```

## Componentes

```mermaid
flowchart TB
    NAV["Navegador<br>janela própria"] -->|"HTTP 127.0.0.1<br>senha da sessão"| SRV["interface/servidor.py"]
    SRV --> SVC["interface/servico.py"]
    SRV --> GLT["interface/glosas_tela.py<br>interface/ficha.py"]
    CLI["__main__.py<br>linha de comando"] --> EXR
    SVC --> EXR["raas/__main__.py executa()"]
    SVC --> EXB["bpa/__main__.py executa()"]
    CLI --> EXB
    EXR --> GR["raas/gerador.py, regras.py, protocolo.py"]
    EXB --> GB["bpa/gerador.py, regras.py, relexp.py"]
    GR & GB --> CORE["core/: extracao, producao, layout, controle,<br>validadores, relatorio, glosas, complementos"]
    CORE --> BANCO["core/banco.py"] --> PEC[("PEC")]
    CORE --> PUB["core/sigtap.py, bdsia.py, cnes.py"] --> DS["FTP do DATASUS"]
    CORE --> ARQ["core/arquivo.py"] --> SAIDA["saida/&lt;unidade&gt;/&lt;competência&gt;/"]
```

## Execução de um instrumento

O que acontece em `python -m pec_bpa_raas raas` (o BPA é igual, sem o BDSIA no passo 3).

```mermaid
sequenceDiagram
    autonumber
    participant U as Usuário
    participant E as executa()
    participant S as SIGTAP e BDSIA
    participant P as PEC
    participant G as gerador
    participant R as Relatório
    participant A as Pasta do mês
    U->>E: unidade, competência, validar?
    E->>E: confere a configuração
    E->>S: carrega o SIGTAP da competência
    E->>S: resolve a versão do BDSIA
    E->>P: extrai a competência (somente leitura)
    E->>E: aplica documentos digitados e a lista da unidade
    E->>E: confere com a base do CNES (avisos)
    E->>G: monta as linhas com as correções de glosa
    G->>R: registra cada erro e aviso
    E->>A: grava o relatório
    alt há erro bloqueante
        E->>A: move o arquivo anterior para anteriores/
        E-->>U: código 1, nada gerado
    else validar apenas
        E-->>U: código 0, só o relatório
    else tudo certo
        E->>A: grava o arquivo e o protocolo
        E-->>U: código 0, arquivo gerado
    end
```

## "Buscar dados do PEC" na tela

```mermaid
sequenceDiagram
    participant N as Navegador
    participant S as servidor.py
    participant V as servico.processa()
    participant X as executa() RAAS e BPA
    participant P as PEC
    N->>S: POST /api/buscar (X-Senha)
    S->>S: confere endereço e senha; um trabalho por vez
    S->>V: unidade, competência, validar_apenas
    loop RAAS, depois BPA
        V->>X: executa com conexão própria
        X->>P: consultas somente leitura
        X-->>V: relatório e contagens
    end
    V->>P: nomes dos pacientes com ocorrência (só para a tela)
    V-->>S: sistemas, ocorrências, SIGTAP, BDSIA, estado do mês
    S-->>N: JSON, sem cache
```

## Identificação do paciente

```mermaid
flowchart TD
    A["Paciente da ação"] --> B{"CPF válido<br>no PEC?"}
    B -- sim --> C["Usa o CPF<br>CNS zerado"]
    B -- não --> D{"CNS válido<br>no PEC?"}
    D -- sim --> E["Usa o CNS<br>aviso se havia CPF inválido"]
    D -- não --> F{"Número digitado<br>na ficha?"}
    F -- sim --> G["Usa o digitado<br>aviso DOCUMENTO_DIGITADO"]
    F -- não --> H["Erro SEM_DOCUMENTO<br>bloqueia"]
    C & E & G --> I{"Mesmo documento em<br>outro cadastro?"}
    I -- sim --> J["Erro PACIENTE_DUPLICADO"]
    I -- não --> K["Segue para a geração"]
```

## Geração bloqueada

```mermaid
flowchart TD
    A["Fim da montagem"] --> B["Grava o relatório"]
    B --> C{"Há erro<br>bloqueante?"}
    C -- não --> D{"Só validar?"}
    D -- sim --> E["Fim: nada muda na pasta"]
    D -- não --> F["Grava AA ou PA,<br>protocolo ou RELEXP.PRN"]
    C -- sim --> G{"Só validar?"}
    G -- sim --> E
    G -- não --> H{"Há arquivo de geração<br>anterior na pasta?"}
    H -- sim --> I["Move para anteriores/data-hora/<br>aviso ARQUIVO_ANTERIOR_RETIRADO"]
    H -- não --> J["Fim: nada gerado"]
    I --> J
```

## Dados dentro e fora do Git

```mermaid
flowchart LR
    subgraph NoGit["No Git"]
        SRC["src/ código, sql/, layouts/"]
        CFG["config/ unidades"]
        PUBD["dados/sigtap/ e dados/bdsia.json<br>tabelas públicas"]
        DOC["docs/ e wiki/"]
    end
    subgraph ForaGit["Só no computador da unidade"]
        ENV[".env<br>acesso ao banco"]
        SAI["saida/<br>arquivos de produção"]
        CNES["dados/cnes/<br>CNS de profissionais"]
        COMP["dados/complementos/<br>glosas e documentos digitados"]
        REF["referencia_real/<br>arquivos reais antigos"]
    end
    HOOK{{"Gancho de commit e CI<br>tools/verifica_seguranca.py"}} -.->|bloqueia| ForaGit
```

## Especificações de layout

```mermaid
flowchart LR
    PDF["PDF oficial<br>docs/oficiais/"] --> TXT["Texto extraído<br>docs/oficiais/*_extraido.txt"]
    TXT --> MD["Tabela posição a posição<br>docs/especificacao/layout_*.md"]
    MD -->|tools/gera_specs.py| YML["src/pec_bpa_raas/layouts/*.yml"]
    CFG["layout_overrides<br>config/&lt;unidade&gt;.yml"] --> LAY
    YML --> LAY["core/layout.py"]
    LAY --> LIN["Linhas de largura fixa<br>ASCII, CR+LF"]
```

## CI

```mermaid
flowchart TB
    EV["push na main<br>ou pull request"] --> L["Linux: Python 3.11 e 3.12"]
    EV --> W["Windows: Python 3.12"]
    L --> L1["Instala dependências fixas"] --> L2["Segurança (LGPD)"] --> L3["Lint"] --> L4["Banco simulado:<br>esquema e dados fictícios"] --> L5["Testes com cobertura"]
    W --> W1["Instala dependências fixas"] --> W2["Testes (os de banco pulados)"]
```

## Fluxo de Git

Os nomes dos ramos estão abreviados; os reais seguem o padrão `tipo/descricao`, como `refatoracao/organizacao-do-projeto`.

```mermaid
gitGraph
    commit id: "5e8e38b"
    commit id: "cf19650"
    commit id: "f48b665"
    branch organizacao
    commit id: "1662c51"
    commit id: "9c32847"
    checkout main
    merge organizacao
    branch readme
    commit id: "6dd21e7"
    checkout main
    merge readme
    branch wiki
    commit id: "f005dc8"
    checkout main
    merge wiki
```

## Leia também

- [Arquitetura do sistema](arquitetura.md)
- [Pipeline de CI/CD](../8_operacao/ci_cd.md)
- [Fluxo de Git](../7_desenvolvimento/fluxo_de_git.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Arquitetura do sistema](arquitetura.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Estrutura de pastas →](estrutura_de_pastas.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
