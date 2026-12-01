# Testes automatizados

## Em números (01/12/2026)

| | |
|---|---|
| Testes | 380, em 22 arquivos |
| Cobertura | 85%, contando ramos |
| Com o banco simulado | Todos passam, nenhum pulado (com `referencia_real/` presente) |
| Na CI do pull request #1, Linux (Python 3.11 e 3.12) | 358 aprovados; 17 pulados, os que precisam dos arquivos reais, que nunca vão ao GitHub |
| Na CI do pull request #1, Windows (Python 3.12, sem banco) | 326 aprovados; 49 pulados (os 17 dos arquivos reais e os 32 de banco) |

## Como rodar

```bat
.venv\Scripts\python -m pytest                       :: todos
.venv\Scripts\python -m pytest --cov                 :: com cobertura
.venv\Scripts\python -m pytest -m "not banco"        :: sem o banco simulado
.venv\Scripts\python -m pytest tests\test_glosas.py  :: um arquivo
```

Para os testes de banco, suba o banco simulado e defina as variáveis `PG*` ([Configuração via Docker](../3_instalacao/docker.md)). Sem elas, os testes da marca `banco` são pulados.

A configuração fica no `pyproject.toml`: `pythonpath` com `src` e `tools`, `--strict-markers`, `-ra` (resumo dos pulados) e sem cache do pytest.

## Camadas

| Camada | Arquivos | Precisa de |
|---|---|---|
| Unidade: regras, layout, validadores, glosas, tela | A maioria de `tests/` | Nada |
| Execução completa sem banco | `test_execucao.py` | Nada: a extração é trocada por dados fictícios |
| Ponta a ponta no banco simulado | `test_*_simulado.py`, `test_cenario_importacao.py` e parte de `test_painel.py` | Banco simulado (marca `banco`) |
| Ida e volta com arquivos reais | `test_referencia_real.py` | `referencia_real/` (só contagens; pulado sem a pasta) |
| Segurança do repositório | `test_verifica_seguranca.py` | Git |
| Documentação | `test_documentacao.py` | Nada |

## Os arquivos

| Arquivo | Testes | O que cobre |
|---|--:|---|
| `test_raas_regras.py` | 41 | Regras da RAAS: drogas, destino, ESF, classificação, CID, admissão, linhas 15 e 16 |
| `test_bpa_regras.py` | 32 | Regras do BPA: instrumento, contagem, folhas, BPA-C e BPA-I |
| `test_nucleo.py` | 32 | Relatório, configuração, arquivo, controle, bloqueio |
| `test_layout.py` | 23 | Montagem e leitura de linhas, especificações em dia, ajustes por unidade |
| `test_glosas.py` | 19 | Correções de glosa, fichas e área Glosas |
| `test_extracao_simulado.py` | 18 | Consultas no banco simulado |
| `test_cnes.py` | 14 | Conferência com a base do CNES |
| `test_validadores.py` | 12 | CNS, CPF, CNES, CBO, IBGE, CID, datas |
| `test_referencia_real.py` | 10 | Estrutura e campo de controle dos arquivos reais (só contagens) |
| `test_verifica_seguranca.py` | 10 | Verificador de LGPD e `.gitignore` |
| `test_bpa_simulado.py`, `test_painel.py` | 8 cada | BPA de ponta a ponta; tela e serviço com banco |
| `test_comandos.py` | 7 | Ponto de entrada, consultas existentes e usadas |
| `test_execucao.py`, `test_interface.py` | 6 cada | Execução completa; funções da tela |
| `test_cenario_importacao.py`, `test_formato_oficial.py`, `test_raas_simulado.py`, `test_relexp.py` | 5 cada | Cenário de importação; formato dos programas oficiais; RAAS de ponta a ponta; `RELEXP.PRN` |
| `test_complementos.py` | 4 | Documento digitado |
| `test_documentacao.py` | 5 | Links e âncoras da documentação e da wiki, índice da wiki, navegação e o gerador da navegação |
| `test_protocolo_raas.py` | 3 | Protocolo da RAAS |

Os números contam funções de teste; com os casos parametrizados, o total coletado é 380.

## Dados de teste

- **Só dados fictícios.** CPF com prefixo `000000` (`cpf_ficticio`) e CNS com prefixo `7000000000` (`cns_ficticio`), gerados com dígitos verificadores válidos por `tools/popula_banco_ficticio.py`.
- Número fictício fora desses prefixos, como o CPF de exemplo dos testes de glosas, precisa do comentário `lgpd: ficticio` na linha; o verificador de segurança bloqueia o resto.
- O banco simulado tem casos de erro de propósito: CNS inválido, nascimento faltando, paciente duplicado, sem documento, só CPF, indígena sem etnia, sem raça/cor, junções que multiplicam linhas, código CDS, atendimento sem CID, outro mês e outra unidade, cadastro recente e inativo.
- A fixture `glosas_isoladas` (`tests/conftest.py`), automática em todos os testes, faz as correções de glosa e os documentos digitados serem gravados numa pasta temporária, longe de `dados/complementos/`.

## Regras

- Toda correção de defeito vem com um teste que falhava antes.
- Teste que precisa do banco leva a marca `banco`.
- `tests/test_comandos.py` exige que toda consulta citada no código exista em `sql/` e que todo arquivo de `sql/` seja usado.
- `tests/test_documentacao.py` confere links e âncoras de toda a documentação e da wiki, o índice da wiki e a navegação.
- **Nunca** rode `pytest -l` com `referencia_real/` presente: mostraria valores dos arquivos reais.

## Na CI

A CI roda os testes em todo pull request e em todo envio à `main`: no Linux, com um PostgreSQL de serviço carregado com o esquema e os dados fictícios, e com cobertura; no Windows, sem banco ([Pipeline de CI/CD](../8_operacao/ci_cd.md)).

## O que os testes não provam

- Que o **banco real** do PEC é igual ao simulado: só a verificação no banco real responde ([verificar_banco_real.md](../../docs/operacao/verificar_banco_real.md)).
- Que os **programas oficiais** aceitam o arquivo: só o teste de importação responde.

## Leia também

- [Checklist de revisão de código](checklist_de_code_review.md)
- [Configuração via Docker](../3_instalacao/docker.md)
- [Pipeline de CI/CD](../8_operacao/ci_cd.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Checklist de revisão de código](checklist_de_code_review.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [8. Operação →](../8_operacao/README.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
