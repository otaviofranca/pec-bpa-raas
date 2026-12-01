# Ambientes

O sistema passa por quatro ambientes, do computador de quem desenvolve até o computador da unidade. A regra que atravessa todos: **dado real só existe na produção**.

| Ambiente | Onde | Banco | Dados | Para quê |
|---|---|---|---|---|
| **Desenvolvimento** | Computador de quem desenvolve | Banco simulado (Docker ou `pgserver`, porta 55432) | 100% fictícios | Escrever e testar mudanças |
| **Integração (CI)** | GitHub Actions | PostgreSQL de serviço, com o esquema e os dados fictícios | 100% fictícios | Conferir segurança, lint e testes a cada pull request |
| **Teste de importação** (homologação) | Instalação de teste do RAAS3 e do BPA-Mag, ou instalação real com backup | Banco simulado (cenário de importação) ou PEC real | Fictícios, ou reais com backup | Provar que os programas oficiais aceitam o arquivo |
| **Produção** | Computador da unidade | PEC real, somente leitura | Reais | Gerar a produção do mês |

```mermaid
flowchart LR
    D["Desenvolvimento<br>banco simulado"] -->|pull request| C["Integração<br>GitHub Actions"]
    C -->|merge na main| T["Teste de importação<br>RAAS3 e BPA-Mag"]
    T -->|aceito| P["Produção<br>PEC real, somente leitura"]
```

## Desenvolvimento

- Python 3.11 ou superior, Git e o ambiente de desenvolvimento (`requirements-dev.txt`).
- Banco simulado na porta 55432, com papéis `simulado` (dono) e `pec_leitura` (leitura) ([Configuração via Docker](../3_instalacao/docker.md)).
- Unidade fictícia `caps_teste`, com erros de propósito, e o cenário de importação no CNES real com pessoas inventadas.
- `referencia_real/`, se existir, só no computador do responsável: os testes que a leem mostram só contagens.

## Integração (CI)

- Linux com Python 3.11 e 3.12, e PostgreSQL 16 de serviço; Windows com Python 3.12, sem banco.
- Só dados fictícios: `referencia_real/`, `saida/` e `.env` nunca estão no repositório.
- Detalhes em [Pipeline de CI/CD](ci_cd.md).

## Teste de importação

- **Sempre com backup** do BPA-Mag e do RAAS3, ou numa instalação de teste.
- Os dois programas com o kit do SIA da competência importado.
- Arquivos do cenário fictício têm o CNES real e pessoas inventadas: **nunca** vão à FMS, e os pacientes fictícios saem da base do programa antes de exportar produção real.
- Roteiro em [teste_importacao.md](../../docs/operacao/teste_importacao.md) e no [tutorial 5](../4_uso/tutoriais.md#tutorial-5-testar-a-importação-no-bpa-mag-e-no-raas3).

## Produção

- Computador da unidade, com Windows, Python e o sistema instalado por `Instalar sistema.bat`.
- `.env` com o usuário **somente leitura** fornecido pela TI da FMS.
- `config/<unidade>.yml` da unidade.
- Arquivos de produção em `saida/`, correções em `dados/complementos/` e base do CNES em `dados/cnes/`: tudo fora do Git.
- A tela só é acessível no próprio computador.

## Como trocar de banco

O mesmo sistema serve aos dois bancos. Para trocar, mude só as variáveis `PG*`: no `.env` (permanente) ou no terminal (só naquela sessão, porque o terminal tem prioridade sobre o `.env`) ([Variáveis de ambiente](../3_instalacao/variaveis_de_ambiente.md)).

## Leia também

- [Pipeline de CI/CD](ci_cd.md)
- [Processo de implantação](deploy.md)
- [Configuração de banco de dados](../3_instalacao/banco_de_dados.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← 8. Operação](README.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Pipeline de CI/CD →](ci_cd.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
