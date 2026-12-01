# Notas de versão

O que mudou em cada versão, em linguagem de quem usa. O registro oficial é o [CHANGELOG.md](../../CHANGELOG.md), no formato [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/), com [versionamento semântico](https://semver.org/lang/pt-BR/). A versão fica em `0.x` enquanto o sistema não estiver em uso real; as versões anteriores à 0.4.0 foram numeradas na reorganização, a partir do histórico.

Para saber a versão instalada: `.venv\Scripts\python -m pec_bpa_raas --version`.

| Versão | Data | Em uma frase |
|---|---|---|
| Não lançado | — | README novo e esta wiki |
| [0.4.0](#040-01122026) | 01/12/2026 | Projeto reorganizado, com comando único, CI e verificação de LGPD |
| [0.3.0](#030-27112026) | 27/11/2026 | Tela no navegador, glosas, RELEXP e protocolo da RAAS |
| [0.2.0](#020-11112026) | 11/11/2026 | CID do histórico, CPF primeiro e digitação de documento |
| [0.1.0](#010-09112026) | 09/11/2026 | Primeira versão |

## Não lançado

- **README reescrito:** o que o sistema confere antes de gerar, diagrama do fluxo, comandos do terminal numa tabela e documentação por público.
- **Wiki do projeto** na pasta `wiki/`, com a história, o contexto do SUS, instalação, uso, técnica, API local, desenvolvimento, operação e comunidade; navegação gerada e teste dos links.

## 0.4.0 (01/12/2026)

**Mudou**

- **Comandos:** ponto de entrada único, `python -m pec_bpa_raas <comando>`, com `tela`, `raas`, `bpa`, `cnes`, `sigtap` e `diagnostico`. Os comandos antigos deixaram de existir. `Abrir sistema.bat` continua igual para quem usa a tela.
- Código organizado como pacote em `src/pec_bpa_raas/`, com as consultas e os layouts dentro do pacote e todos os caminhos em `caminhos.py`.
- `pyproject.toml` como fonte de metadados, dependências e configuração; dependências com versões fixas.
- Documentação reorganizada em `docs/`; `README.md`, `CONTRIBUTING.md` e `SECURITY.md` novos.

**Adicionado**

- `Instalar sistema.bat`.
- Verificação de LGPD e segredos no gancho de commit e na CI.
- CI no GitHub Actions (Linux com banco simulado e Windows) e Dependabot mensal.
- `.editorconfig` e `.gitattributes`.
- Testes do ponto de entrada, da execução completa sem banco e do verificador de segurança.

**Corrigido**

- Geração bloqueada deixava na pasta do mês o arquivo da geração anterior, que podia ser enviado por engano. Agora ele vai para `anteriores/<data-hora>/`, com o aviso `ARQUIVO_ANTERIOR_RETIRADO`.
- A RAAS alterava a configuração recebida para devolver a versão do BDSIA.

**Removido**

- Sobras da janela tkinter, o arquivo `pendencias_documento_*.txt`, que nada lia, o protótipo inicial `gerar_raas.py`, a cópia do prompt (guardada em `docs/historico/`) e os protótipos de tela (que ficam no histórico do Git).

## 0.3.0 (27/11/2026)

Trabalho feito entre 11/11 e 27/11/2026, registrado no Git em 01/12/2026.

**Adicionado**

- Tela no navegador, com Produção e Glosas, servida só no próprio computador, no lugar da janela tkinter.
- Correções de glosa guardadas e reaplicadas em toda geração do mês, com bloqueio quando o PEC muda.
- `RELEXP.PRN` do BPA e protocolo da RAAS, no formato dos programas oficiais.
- Diagnóstico de onde o PEC grava os procedimentos do atendimento individual.

**Mudou**

- Formato dos programas oficiais (16/11): cabeçalho do BPA com 128 posições e da RAAS com 146, município com 6 dígitos, caráter `01`, BDSIA em maiúscula, folhas contadas por profissional; destino FUNDACAO MUNICIPAL DE SAUDE (`M`).
- Admissão pela data mais antiga de qualquer ficha; destino permanência para todos, salvo óbito.
- Consultas conferidas com o mapa do PEC 5.6.1.

## 0.2.0 (11/11/2026)

**Adicionado**

- CID do histórico do paciente quando não há CID no mês.
- CPF como identificador preferencial; digitação de CNS ou CPF para quem não tem nenhum dos dois no PEC.
- Cenário de importação no banco simulado, para testar o BPA-Mag e o RAAS3 sem o PEC.
- Repositório privado no GitHub.

## 0.1.0 (09/11/2026)

**Adicionado**

- Primeira versão: núcleo comum (layout de largura fixa, validadores, campo de controle, relatório, banco somente leitura, SIGTAP, CNES e BDSIA), geração da RAAS-PSI e do BPA, configuração por unidade, janela tkinter, banco simulado, testes, layouts e mapeamentos documentados.

## Como uma versão é lançada

Veja [Processo de implantação](../8_operacao/deploy.md#lançar-uma-versão).

## Leia também

- [História do projeto](../1_projeto/historia.md)
- [Roadmap](../1_projeto/roadmap.md)
- [Fluxo de Git](../7_desenvolvimento/fluxo_de_git.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← 9. Comunidade](README.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Equipe e mantenedores →](equipe.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
