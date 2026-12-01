# Funcionalidades detalhadas

Tudo o que o sistema faz, parte por parte, com a regra e o lugar no código. Caminhos de código relativos a `src/pec_bpa_raas/`.

## 1. Extração da produção do PEC

- **15 consultas SQL**, uma por arquivo em `sql/`, somente leitura, com os parâmetros CNES e competência (do primeiro ao último dia do mês, em `AAAAMMDD`).
- **Fontes das ações:** Ficha de Atendimento Individual, ficha de procedimentos e atividade coletiva (uma ação por participante).
- **Dados do paciente:** cadastro, raça/cor, etnia, município, CEP e endereço; CIDs do mês e do histórico; desfechos (alta e encaminhamento); situação de rua; uso de álcool e drogas; vínculo com equipe; primeira ação na unidade.
- `core/extracao.py` junta as consultas num dicionário por paciente e ação. Detalhes em [Mapeamento do PEC](../5_tecnico/mapeamento_pec.md).

## 2. Identificação do paciente

| Situação | Resultado |
|---|---|
| CPF válido | Usa o CPF e zera o CNS ([D31](../../docs/decisoes.md#d31-identificação-do-paciente-cpf-primeiro)) |
| CPF inválido e CNS válido | Usa o CNS, com aviso `CPF_INVALIDO` |
| Sem CPF válido, CNS válido | Usa o CNS |
| Sem nenhum dos dois no PEC, com número digitado na ficha | Usa o digitado, com aviso `DOCUMENTO_DIGITADO` ([D30](../../docs/decisoes.md#d30-a-unidade-não-digita-dados-por-paciente)) |
| Sem nenhum dos dois | Erro `SEM_DOCUMENTO` ([D32](../../docs/decisoes.md#d32-paciente-sem-documento-bloqueia)) |
| Mesmo documento em mais de um cadastro | Erro `PACIENTE_DUPLICADO` |

Nunca os dois documentos no mesmo registro: é regra do layout. Código: `core/producao.py` (`identifica`).

## 3. Escolha do instrumento

O SIGTAP da competência define se cada procedimento vai na RAAS (instrumento 09), no BPA-C (01) ou no BPA-I (02). Quando aceita os dois BPA, vale a configuração da unidade, um só por procedimento na competência ([D53](../../docs/decisoes.md#d53-um-instrumento-por-procedimento-na-competência)). Procedimento fora de `procedimentos_permitidos` vira aviso e não entra no arquivo. Fluxograma em [Instrumentos de registro](../2_contexto/instrumentos_de_registro.md#como-o-sistema-escolhe-o-instrumento).

## 4. Geração da RAAS-PSI

- Uma linha `15` por paciente, seguida das linhas `16` das ações do mês.
- **CID principal:** o mais recente do mês entre os aceitos pelo SIGTAP para os procedimentos do paciente; sem CID no mês, o mais recente do paciente na unidade, com aviso; sem nenhum, bloqueia ([D33](../../docs/decisoes.md#d33-cid-principal-da-raas)).
- **Data de admissão:** a data mais antiga de qualquer ficha do paciente na unidade, com aviso quando não é uma consulta ([D35](../../docs/decisoes.md#d35-data-de-admissão)).
- **Destino:** permanência (`00`) para todos; só o óbito do cadastro muda para `04`, com a data ([D38](../../docs/decisoes.md#d38-destino-permanência-para-todos)).
- **Motivo de saída** pelo destino: 21, 31, 18 ou 41 ([D39](../../docs/decisoes.md#d39-motivo-de-saída-pelo-destino)).
- **Uso de drogas** pelo CID (F10 álcool; F14 crack; F11, F12, F13, F15, F16, F18 e F19 outras; F17, tabaco, não conta) e pelo cadastro ([D37](../../docs/decisoes.md#d37-uso-de-drogas-pela-regra-original)).
- **Situação de rua** pelo registro de situação de rua ou pelo cadastro.
- **Cobertura de ESF** pelo vínculo do cidadão com uma equipe cuja sigla está em `siglas_equipe_esf`.
- **Classificação do serviço 115** pelo SIGTAP, com a preferida da unidade.
- **Local** sempre `C` no CAPS AD II ([D40](../../docs/decisoes.md#d40-local-da-ação-sempre-no-caps)); **origem** `01` ([D34](../../docs/decisoes.md#d34-origem-do-paciente-demanda-espontânea)); **caráter** `01`; **nacionalidade** `010` ([D18](../../docs/decisoes.md#d18-nacionalidade-brasileira-para-todos)).
- **Autorização** em branco; ação com atributo 036 do SIGTAP bloqueia ([D13](../../docs/decisoes.md#d13-autorização-da-raas-em-branco-no-caps)).
- **Versão do BDSIA** buscada no DATASUS a cada execução; sem versão publicada, bloqueia ([D17](../../docs/decisoes.md#d17-bdsia-automático-e-sem-contorno)).
- **Protocolo** `AAxxxxxx_PROTOCOLO.mmm` no formato do RAAS3 03.00 ([D16](../../docs/decisoes.md#d16-protocolo-junto-com-o-arquivo-da-raas)).

Código: `raas/regras.py`, `raas/gerador.py`, `raas/protocolo.py`.

## 5. Geração do BPA

- **BPA-C** (linha `02`): quantidades por folha, procedimento, CBO e idade. Ação institucional conta 1 por atividade; matriciamento, 1 por usuário ([D54](../../docs/decisoes.md#d54-contagem-no-bpa-c)).
- **BPA-I** (linha `03`): uma linha por ação, com o paciente identificado; INE em branco fora da Atenção Primária ([D14](../../docs/decisoes.md#d14-ine-no-bpa-i-só-na-atenção-primária)).
- BPA-C e BPA-I no **mesmo arquivo** `PA`.
- **Folhas e sequências** numeradas; no BPA-I, as folhas são contadas por profissional ([D10](../../docs/decisoes.md#d10-formato-dos-programas-oficiais)); acima de 999 folhas, erro `FOLHA_EXCEDIDA`.
- Atividade sem participantes identificados não entra no BPA-I (aviso `ATIVIDADE_SEM_PARTICIPANTE`).
- **`RELEXP.PRN`** no formato do BPA-Mag 05.00, com a versão do BDSIA quando publicada ([D15](../../docs/decisoes.md#d15-relexpprn-junto-com-o-arquivo-do-bpa)).

Código: `bpa/regras.py`, `bpa/gerador.py`, `bpa/relexp.py`.

## 6. Conferências antes de gravar

| Conferência | Com o quê | Nível |
|---|---|---|
| CNS, CPF, CNES, CBO, código IBGE, CID, CEP, competência e datas | Dígito verificador e formato (`core/validadores.py`) | Erro |
| Compatibilidade de CID, sexo, idade e CBO com o procedimento | SIGTAP da competência | Erro |
| Quantidade no mês | Máximo do SIGTAP | Aviso |
| Profissional, CBO e serviço da unidade | Base do CNES | Aviso |
| Campos obrigatórios, tamanhos e domínios | Layout oficial, com os ajustes da unidade | Erro |
| Textos | Maiúsculas, sem acento, só caracteres aceitos (`core/texto.py`); texto cortado gera aviso | Aviso |
| Campo de controle | Fórmula oficial (`core/controle.py`) | Calculado |
| Correções de glosa | O valor do PEC na época da correção | Erro se mudou |

São 53 códigos no total: [Relatório de validação](relatorio_de_validacao.md).

## 7. Relatório sem dados pessoais

- Uma ocorrência por linha: `nivel;registro;campo;codigo;mensagem`.
- O registro é sempre um **ID técnico**: `paciente:<co_cidadao>`, `acao:<ficha>:<id>`, `glosa:<sistema>`, `arquivo:<nome>`.
- O relatório **recusa** qualquer identificador com 11 dígitos ou mais, que poderia ser um CPF ou um CNS.
- Gravado em `saida/<unidade>/<competência>/relatorio_raas.txt` e `relatorio_bpa.txt`, em toda execução.

## 8. Bloqueio e retirada do arquivo anterior

Com qualquer erro bloqueante, nada é gravado. Se houver arquivo de uma geração anterior na pasta do mês, ele e o protocolo ou o `RELEXP.PRN` vão para `anteriores/<data-hora>/`, com o aviso `ARQUIVO_ANTERIOR_RETIRADO`. Nada é apagado; só validar não mexe em nada ([D09](../../docs/decisoes.md#d09-geração-bloqueada-tira-da-pasta-o-arquivo-da-geração-anterior)). Código: `core/arquivo.py` (`retira_anteriores`).

## 9. Glosas

Correções guardadas por unidade e competência, aplicadas em toda geração do mês, conferidas contra o PEC e bloqueadas se ele mudar. Fichas no formato dos formulários oficiais. Página própria: [Glosas](glosas.md).

## 10. Documento digitado

CNS ou CPF de quem não tem nenhum dos dois no PEC, digitado na ficha da tela e guardado em `dados/complementos/<cnes>.json`, fora do Git. Vale para todos os meses; o PEC sempre tem prioridade. Código: `core/complementos.py`.

## 11. Bases públicas atualizadas

| Base | Quando | Como |
|---|---|---|
| SIGTAP | A cada execução, com `sigtap_automatico: true` | Baixa a tabela da competência do FTP do DATASUS; sem internet, usa a salva e avisa |
| BDSIA | A cada execução, com `versao_bdsia: auto` | Busca a última revisão publicada para a competência |
| CNES | Uma vez por mês | `cnes`, pela tela ou pelo terminal, de 13 a 22 minutos; fica em `dados/cnes/`, fora do Git |

Detalhes em [Integrações de terceiros](../6_api/integracoes.md).

## 12. Tela local

- Servidor só em 127.0.0.1, em porta sorteada, com senha nova a cada abertura, conferência do endereço, cabeçalhos de segurança e nenhum log.
- Uma busca, geração ou correção por vez.
- Nomes dos pacientes só na tela, buscados no PEC na hora; CPF e CNS mascarados nas fichas.
- Fecha sozinha 3 minutos depois que a janela é fechada.
- A tela não tem regra própria: chama a mesma `executa()` do terminal.

Detalhes em [API local](../6_api/README.md) e [Segurança e autenticação](../5_tecnico/seguranca.md).

## 13. Diagnóstico do banco

`diagnostico` mostra, só com códigos de procedimento e contagens, onde o PEC grava os procedimentos do mês: "consulta: avaliado", "consulta: solicitado" e "ficha de procedimentos", com quantos se repetem nas duas fontes. Feito para responder a principal dúvida antes do uso real ([O PEC e-SUS APS](../2_contexto/pec_esus_aps.md#a-dúvida-mais-importante)).

## 14. Configuração por unidade

Tudo o que é da unidade num arquivo YAML conferido ao carregar, inclusive os ajustes de layout ([Configuração da unidade](../3_instalacao/configuracao_da_unidade.md)).

## 15. Ferramentas de desenvolvimento

| Ferramenta | Para quê |
|---|---|
| `tools/inspeciona_banco.py` | Lê só o catálogo do banco real e grava a estrutura em `inspecao_banco.txt` (fora do Git) |
| `tools/analisa_referencia.py` | Análise estrutural dos arquivos reais de `referencia_real/`, só com contagens |
| `tools/gera_specs.py` | Gera os YAML de `layouts/` a partir das tabelas de `docs/especificacao/layout_*.md` |
| `tools/gera_schema_simulado.py` | Gera o esquema do banco simulado a partir do mapa `esus-mapeamento-sql` |
| `tools/gera_doc_procedimentos.py` | Gera `docs/especificacao/procedimentos_caps.md` a partir do SIGTAP salvo |
| `tools/popula_banco_ficticio.py` | Popula o banco simulado com dados fictícios. **Único script que grava**, e só no banco simulado |
| `tools/verifica_seguranca.py` | Verificação de LGPD e segredos, no gancho de commit e na CI |
| `tools/gera_navegacao_wiki.py` | Rodapé de navegação das páginas desta wiki |

## Leia também

- [Arquitetura do sistema](../5_tecnico/arquitetura.md)
- [Regras de negócio](../5_tecnico/regras_de_negocio.md)
- [Exemplos de uso](exemplos_de_uso.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Tutoriais passo a passo](tutoriais.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Capturas de tela →](capturas_de_tela.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
