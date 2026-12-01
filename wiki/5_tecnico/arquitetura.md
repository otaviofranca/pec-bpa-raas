# Arquitetura do sistema

Como o sistema é organizado e por quê. A referência é [docs/arquitetura.md](../../docs/arquitetura.md); esta página explica o desenho com mais contexto. Caminhos de código relativos a `src/pec_bpa_raas/`.

## Princípios

1. **Dados oficiais mandam.** O layout vem das especificações geradas dos PDFs oficiais; o código nunca define posição de campo.
2. **Nada inventado.** Campo sem fonte no PEC vira configuração ou regra explícita, com decisão registrada.
3. **Somente leitura.** O sistema nunca escreve no PEC.
4. **LGPD por desenho.** IDs técnicos no relatório; mensagens sem detalhes do driver; nada pessoal no Git ou em log.
5. **Falhar antes de gravar.** Tudo é validado; com erro bloqueante, nenhum arquivo é gerado.
6. **Uma regra, um lugar.** A tela e a linha de comando chamam a mesma `executa()`; não há regra de negócio na tela.
7. **Unidade por configuração.** O código é o mesmo para todas as unidades.
8. **Poucas dependências.** Biblioteca padrão do Python sempre que possível; só `psycopg` e `PyYAML` em execução.

## Camadas

```mermaid
flowchart TB
    subgraph Entrada["Pontos de entrada"]
        CLI["python -m pec_bpa_raas<br>__main__.py"]
        TELA["Tela local<br>interface/"]
    end
    subgraph Instrumentos["Instrumentos"]
        RAAS["raas/<br>regras, gerador, protocolo"]
        BPA["bpa/<br>regras, gerador, relexp"]
    end
    subgraph Nucleo["Núcleo comum: core/"]
        EXT["extracao, banco"]
        PROD["producao, validadores, texto"]
        LAY["layout, controle, arquivo"]
        REF["sigtap, bdsia, cnes"]
        GL["glosas, complementos"]
        REL["relatorio, config"]
    end
    subgraph Recursos["Recursos do pacote"]
        SQL["sql/*.sql"]
        YML["layouts/*.yml"]
        WEB["interface/web/"]
    end
    CLI --> RAAS & BPA
    TELA --> RAAS & BPA
    RAAS & BPA --> EXT & PROD & LAY & REF & GL & REL
    EXT --> SQL
    LAY --> YML
    TELA --> WEB
```

| Camada | Pasta | Responsabilidade |
|---|---|---|
| Entrada | `__main__.py`, `interface/`, `ferramentas/` | Comando único, tela local e comandos auxiliares (CNES, SIGTAP, diagnóstico) |
| Instrumentos | `raas/`, `bpa/` | Regras próprias de cada instrumento, montagem das linhas e o relatório que acompanha o arquivo |
| Núcleo | `core/` | O que é comum: banco, extração, validação, layout, controle, bases públicas, glosas, relatório, configuração |
| Recursos | `sql/`, `layouts/`, `interface/web/` | Consultas, especificações e páginas, empacotados com o código |
| Caminhos | `caminhos.py` | Todos os caminhos do projeto num lugar só |

## Os módulos do núcleo

| Módulo | Responsabilidade |
|---|---|
| `layout.py` | Monta e interpreta linhas de largura fixa a partir das especificações, com os ajustes da unidade; confere posições contíguas e o CR+LF |
| `controle.py` | Campo de controle: (Σ código do procedimento + quantidade) mod 1111 + 1111; na RAAS, soma também CNES + CNS das linhas 15 |
| `validadores.py` | CNS, CPF, CNES, CBO, SIGTAP, IBGE, CID, competência e data; devolvem só verdadeiro ou falso e nunca registram o valor |
| `texto.py` | Maiúsculas, sem acento, só caracteres aceitos |
| `relatorio.py` | Ocorrências por registro, só com IDs técnicos; recusa identificador com cara de documento |
| `banco.py` | Conexão somente leitura conferida e execução das consultas de `sql/`, sem detalhes do driver nas mensagens |
| `extracao.py` | Junta as consultas da competência num dicionário de dados por paciente e ação |
| `producao.py` | Regras comuns a RAAS e BPA: identificação, duplicidade, sexo, idade, CID, quantidade, município, CEP e lista de procedimentos |
| `sigtap.py`, `bdsia.py`, `cnes.py` | Bases públicas do DATASUS: download, cópia em `dados/` e consultas |
| `config.py` | Leitura e validação de `config/<unidade>.yml` |
| `arquivo.py` | Nome dos arquivos, gravação em ASCII (caractere fora do ASCII é erro), retirada do arquivo da geração anterior |
| `glosas.py` | Correções de glosa: guarda, aplica, confere de novo e bloqueia se o PEC mudou |
| `complementos.py` | CNS ou CPF digitado para quem não tem nenhum dos dois no PEC |

## Fluxo de uma execução

`executa(cfg, competencia, validar_apenas, pasta, conn)`, igual na RAAS e no BPA:

1. Confere a configuração do sistema.
2. Carrega o SIGTAP da competência (baixa, se `sigtap_automatico`) e o layout com os ajustes da unidade.
3. RAAS: resolve a versão do BDSIA; sem versão publicada, erro bloqueante.
4. Extrai do PEC e aplica os CNS e CPF digitados.
5. Restringe aos procedimentos da unidade e confere com a base do CNES, gerando avisos.
6. Monta as linhas, com as correções de glosa do mês e todas as conferências; cada problema vira uma ocorrência.
7. Grava o relatório. Com erro bloqueante, tira da pasta o arquivo da geração anterior e para.
8. Sem erro e sem `--validar-apenas`: grava o arquivo (ASCII, CR+LF) e o protocolo ou o `RELEXP.PRN`.

O diagrama de sequência está em [Diagramas e fluxogramas](diagramas.md#execução-de-um-instrumento).

## A tela local

A tela é um servidor HTTP da biblioteca padrão (`http.server`) que só escuta em 127.0.0.1, com páginas em HTML, CSS e JavaScript sem bibliotecas externas. `servidor.py` cuida do HTTP e da segurança; `servico.py` faz o que a tela pede (início, estado do mês, buscar, gerar) sem HTTP, para poder ser testado; `glosas_tela.py` e `ficha.py` cuidam da área Glosas. Detalhes em [API local](../6_api/README.md).

## Por que essas escolhas

| Escolha | Motivo |
|---|---|
| Pacote em `src/` | Os testes rodam contra o pacote instalado, e não contra arquivos soltos (layout recomendado pela PyPA) |
| Instalação em modo editável | O sistema sempre roda a partir do repositório; configuração, dados e saída ficam na raiz |
| Especificações de layout em YAML gerado | O layout oficial continua sendo a fonte; o código não guarda posições |
| Consultas em arquivos `.sql` | Fáceis de revisar e de ajustar ao banco real sem mexer no código; um teste exige que toda consulta exista e seja usada |
| Servidor da biblioteca padrão | Sem framework, sem dependência nova, suficiente para uma tela local de uma pessoa |
| JavaScript sem bibliotecas | Nada baixado da internet em tempo de uso; política de segurança restrita ao próprio servidor |

As decisões estruturais estão em [Decisões de arquitetura (ADRs)](adrs.md).

## Qualidades do sistema

| Qualidade | Como é obtida |
|---|---|
| Segurança e privacidade | Somente leitura, IDs técnicos, verificação de LGPD no commit e na CI, tela só local |
| Correção | Validação completa antes de gravar; layout gerado dos PDFs; teste de importação nos programas oficiais |
| Testabilidade | `servico.py` sem HTTP; extração trocável por dados fictícios; banco simulado; 380 testes |
| Manutenibilidade | Funções pequenas, regras com decisão registrada, documentação e wiki |
| Portabilidade | Uso em Windows; testes em Linux e Windows na CI |
| Extensibilidade | Unidade por configuração; instrumento novo segue o mesmo desenho de `raas/` e `bpa/` |

## Limitações conhecidas

- **Extração em dobro na tela:** "Buscar dados do PEC" roda a RAAS e o BPA em sequência, cada um com a extração completa. É correto, mas dobra o tempo de espera.
- **Senha da tela na linha de comando do navegador:** visível para outros programas do mesmo usuário do Windows enquanto a janela está aberta. Risco aceito: quem tem esse acesso já tem acesso aos arquivos.
- **BPA-C:** os erros apontam folha e sequência anteriores à fusão das linhas iguais, e `FOLHA_EXCEDIDA` pode aparecer duas vezes. Só afeta a mensagem.
- **Guarda do relatório:** um ID técnico com 11 dígitos ou mais interromperia a geração. Os IDs do PEC são bem menores.
- **Tipagem:** o código não tem anotações de tipo nem checagem estática.

## Leia também

- [Diagramas e fluxogramas](diagramas.md)
- [Estrutura de pastas](estrutura_de_pastas.md)
- [Como estender o sistema](como_estender.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← 5. Técnico](README.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Diagramas e fluxogramas →](diagramas.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
