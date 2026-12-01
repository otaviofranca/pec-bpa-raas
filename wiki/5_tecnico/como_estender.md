# Como estender o sistema

Do mais simples ao mais ambicioso: uma unidade nova, um procedimento, uma consulta, um layout novo do DATASUS e um instrumento novo, como a APAC ou a AIH, que estão no [Roadmap](../1_projeto/roadmap.md). Em todos os casos valem as seis regras inegociáveis, o [fluxo de Git](../7_desenvolvimento/fluxo_de_git.md) e a atualização da documentação.

## Resumo

| Para | Faça |
|---|---|
| Nova unidade | Copie `config/caps_ad.yml` e ajuste ([Configuração da unidade](../3_instalacao/configuracao_da_unidade.md)) |
| Novo procedimento | Inclua em `procedimentos_permitidos`, com decisão registrada; o instrumento vem do SIGTAP |
| Mudar uma consulta | Edite o arquivo em `src/pec_bpa_raas/sql/`, mantendo os nomes das colunas devolvidas |
| Nova consulta | Crie `sql/<nome>.sql` e chame `consulta(conn, "<nome>", parametros)` |
| Layout novo do DATASUS | Atualize o PDF e a tabela em `docs/especificacao/`, rode `tools/gera_specs.py` e os testes |
| Nova regra de preenchimento | Registre a decisão, implemente em `raas/regras.py` ou `bpa/regras.py` com teste, atualize o mapeamento e o dicionário de dados |
| Novo instrumento | Siga o roteiro abaixo |

## Nova consulta ao PEC

1. Crie `src/pec_bpa_raas/sql/<nome>.sql` com o cabeçalho de comentário:

   ```sql
   -- titulo: O que a consulta traz
   -- status: SIMULADO, colunas do mapa PEC 5.6.1, não confirmadas no banco real
   -- tabelas: tb_...
   -- parametros: cnes (texto), inicio e fim (inteiros AAAAMMDD)
   -- base: de qual consulta do mapa veio, se veio
   ```

2. Use só os parâmetros `%(cnes)s`, `%(inicio)s` e `%(fim)s`. Nada de montar SQL com texto.
3. Chame em `core/extracao.py` com `consulta(conn, "<nome>", parametros)`.
4. Se a consulta usa tabela nova, atualize o banco simulado (`tools/gera_schema_simulado.py`) e o populador.
5. Atualize o mapeamento em `docs/especificacao/` e rode os testes. `tests/test_comandos.py` exige que a consulta exista e seja usada.

## Novo instrumento: o roteiro

O desenho de `raas/` e `bpa/` é o modelo. Um instrumento novo (por exemplo, `apac/`) segue os mesmos passos que levaram a RAAS e o BPA à importação aceita.

```mermaid
flowchart TD
    A["1. Layout oficial<br>PDF em docs/oficiais/"] --> B["2. Transcrição<br>docs/especificacao/layout_x.md"]
    B --> C["3. Especificação gerada<br>layouts/x.yml"]
    C --> D["4. Mapeamento campo a campo<br>docs/especificacao/mapeamento_x.md"]
    D --> E{"Todo campo tem<br>fonte?"}
    E -- não --> F["Decisão do responsável<br>e pergunta à FMS"]
    F --> D
    E -- sim --> G["5. Consultas<br>sql/"]
    G --> H["6. Regras e gerador<br>x/regras.py, x/gerador.py"]
    H --> I["7. Comando e tela<br>__main__.py, interface/"]
    I --> J["8. Testes<br>fictícios e banco simulado"]
    J --> K["9. Teste de importação<br>no programa oficial"]
    K --> L["10. Documentação<br>decisões, mapeamento, wiki"]
```

### 1. Layout oficial

Obtenha o PDF atual do layout de exportação do instrumento e guarde em `docs/oficiais/`, com o texto extraído. Sem PDF oficial, não há como começar: a regra 1 proíbe inventar posição, tamanho ou domínio.

### 2. Transcrição

Transcreva a tabela posição a posição em `docs/especificacao/layout_<x>.md`, no mesmo formato das existentes, e registre as divergências encontradas no PDF.

### 3. Especificação gerada

Estenda `tools/gera_specs.py` para gerar `src/pec_bpa_raas/layouts/<x>.yml` da tabela nova, e o teste que confere que os YAML estão em dia.

### 4. Mapeamento campo a campo

Para cada campo, a coluna do PEC ou a solução (configuração, regra explícita ou "não existe no PEC"), com o status (`LAYOUT`, `MAPA`, `CALC`, `CONFIG`, `SIGTAP`, `REGRA`, `VAZIO`, `PENDENTE`). **Pare e confirme com o responsável** antes de escrever código. Para APAC e AIH, as perguntas críticas já são conhecidas:

- **Número de autorização:** APAC e AIH dependem de número emitido pelo gestor. Até onde o projeto verificou, o PEC não guarda número de autorização ([D13](../../docs/decisoes.md#d13-autorização-da-raas-em-branco-no-caps)). De onde ele viria: digitado na tela, como o documento de [D30](../../docs/decisoes.md#d30-a-unidade-não-digita-dados-por-paciente), ou de outra fonte?
- **Dados clínicos:** o PEC instalado registra o que o instrumento exige (laudos, dados da internação, procedimentos especiais, órteses, próteses e materiais)? Verifique no banco real, com `tools/inspeciona_banco.py`, antes de presumir.

### 5. Consultas

Uma por arquivo em `sql/`, como descrito acima, testadas no banco simulado.

### 6. Regras e gerador

Crie o pacote `src/pec_bpa_raas/<x>/` com o mesmo desenho:

| Arquivo | Conteúdo |
|---|---|
| `regras.py` | Regras explícitas do instrumento, cada uma com decisão registrada |
| `gerador.py` | Transforma os dados extraídos em linhas, registrando cada problema no relatório |
| `__main__.py` | `executa()` (extração, validação, gravação) e a linha de comando, com o bloqueio e a retirada do arquivo anterior |
| Relatório próprio, se houver | Como `protocolo.py` na RAAS e `relexp.py` no BPA |

Reaproveite o núcleo: `core/layout.py`, `core/controle.py`, `core/validadores.py`, `core/relatorio.py`, `core/producao.py`, `core/sigtap.py`, `core/arquivo.py` e `core/glosas.py`. Códigos de relatório novos entram em `core/relatorio.py`, com mensagem.

### 7. Comando e tela

- Registre o comando em `COMANDOS`, no `__main__.py` do pacote.
- Para a tela, inclua o sistema em `SISTEMAS` e `EXECUTA`, em `interface/servico.py`, e o quadro do instrumento na página.
- Nome do arquivo em `core/arquivo.py`, seguindo a convenção oficial do instrumento.

### 8. Testes

- Regras e gerador com dados fictícios (CPF com prefixo `000000`, CNS com prefixo `7000000000`).
- Execução completa sem banco, como `tests/test_execucao.py`.
- Ponta a ponta no banco simulado, com a marca `banco`.
- Formato do programa oficial, como `tests/test_formato_oficial.py`.

### 9. Teste de importação

Gere um arquivo com dados fictícios e importe no programa oficial, numa instalação de teste ou com backup. **Só o teste de importação diz se o formato está certo** ([Lições aprendidas](../1_projeto/licoes_aprendidas.md)). Se o programa gravar diferente do PDF, ajuste por `layout_overrides`, com decisão registrada.

### 10. Documentação

Decisões em [docs/decisoes.md](../../docs/decisoes.md), mapeamento em `docs/especificacao/`, perguntas em [docs/pendencias_fms.md](../../docs/pendencias_fms.md), [CHANGELOG](../../CHANGELOG.md), [docs/situacao.md](../../docs/situacao.md) e as páginas desta wiki: [Instrumentos de registro](../2_contexto/instrumentos_de_registro.md), [Status](../1_projeto/status.md) e [Roadmap](../1_projeto/roadmap.md).

## Leia também

- [Arquitetura do sistema](arquitetura.md)
- [Guia de contribuição](../7_desenvolvimento/guia_de_contribuicao.md)
- [A visão do prontuário único](../1_projeto/prontuario_unico.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Segurança e autenticação](seguranca.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [6. API local →](../6_api/README.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
