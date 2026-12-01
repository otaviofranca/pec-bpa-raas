# Exemplos de uso

Saídas **reais** dos comandos, capturadas em 01/12/2026 com o banco simulado e a unidade fictícia `caps_teste`, que tem erros de propósito. Nenhum dado real aparece aqui. Os comandos usam o Python do ambiente: no Windows, `.venv\Scripts\python`; os exemplos abreviam para `python`.

## Ver os comandos

```text
$ python -m pec_bpa_raas --help
PEC → BPA e RAAS 0.4.0

Uso: python -m pec_bpa_raas <comando> [opções]

Comandos:
  tela         Abre a tela do sistema, só neste computador
  raas         Valida ou gera o arquivo RAAS-PSI (AAxxxxxx.mmm)
  bpa          Valida ou gera o arquivo BPA, com BPA-C e BPA-I (PAxxxxxx.mmm)
  cnes         Atualiza a base do CNES da unidade (uma vez por mês)
  sigtap       Baixa a tabela do SIGTAP de uma competência
  diagnostico  Mostra onde o PEC grava os procedimentos do mês (só códigos e contagens)

Ajuda de um comando: python -m pec_bpa_raas <comando> --help
```

## Validar a RAAS

```text
$ python -m pec_bpa_raas raas --unidade caps_teste --competencia 202610 --validar-apenas
Folhas: 23 | Ações: 32 | SIGTAP: 202610
Erros: 9 | Avisos: 2 | {'PROCEDIMENTO_NAO_SIGTAP': 1, 'PACIENTE_DUPLICADO': 4, 'CNS_INVALIDO': 1, 'CAMPO_OBRIGATORIO': 2, 'SEM_DOCUMENTO': 1, 'ETNIA_OBRIGATORIA': 1, 'CID_DO_HISTORICO': 1}
Relatório: D:\SISTEMA_arquivo\saida\caps_teste\202610\relatorio_raas.txt
```

- **Folhas** é o número de pacientes (linhas `15`), o mesmo valor que vai para o cabeçalho; **Ações** são as linhas `16`; **SIGTAP** é a competência da tabela usada.
- A segunda linha resume erros e avisos por código.
- O código de saída é **1** porque há erros. Sem erros, é 0.

## O relatório

As primeiras linhas de `relatorio_raas.txt` da mesma execução:

```text
nivel;registro;campo;codigo;mensagem
AVISO;acao:FAI:21;ras_acao;PROCEDIMENTO_NAO_SIGTAP;Código não é SIGTAP: ação não entra no arquivo
ERRO;paciente:9003;ras_cnspct;PACIENTE_DUPLICADO;Mesmo documento em mais de um cadastro: unificar no PEC
ERRO;paciente:9004;ras_cnspct;PACIENTE_DUPLICADO;Mesmo documento em mais de um cadastro: unificar no PEC
ERRO;paciente:9001;ras_cnspct;CNS_INVALIDO;CNS do paciente inválido
ERRO;paciente:9002;ras_datanascim;CAMPO_OBRIGATORIO;Campo obrigatório vazio
ERRO;paciente:9005;ras_cnspct;SEM_DOCUMENTO;Paciente sem CNS e sem CPF
ERRO;paciente:9007;ras_etnia;ETNIA_OBRIGATORIA;Etnia obrigatória para raça/cor indígena
ERRO;paciente:9008;ras_raca;CAMPO_OBRIGATORIO;Campo obrigatório vazio
AVISO;paciente:9013;pap_cidp;CID_DO_HISTORICO;Sem CID no mês: usado o mais recente do paciente na unidade
```

Repare que não há nome, CPF nem CNS: só **IDs técnicos**. `paciente:9003` é o `co_cidadao` do PEC; `acao:FAI:21` é a ação 21 da Ficha de Atendimento Individual. O campo usa o nome técnico do layout (`ras_cnspct` é o cartão SUS do paciente na RAAS). O que fazer com cada código está em [Relatório de validação](relatorio_de_validacao.md).

Para contar as ocorrências por código no PowerShell:

```powershell
Import-Csv saida\caps_teste\202610\relatorio_raas.txt -Delimiter ';' -Encoding UTF8 |
    Group-Object codigo | Sort-Object Count -Descending | Select-Object Count, Name
```

## Validar o BPA

```text
$ python -m pec_bpa_raas bpa --unidade caps_teste --competencia 202610 --validar-apenas
BPA-C: 2 linhas (8 procedimentos) | BPA-I: 7 linhas | SIGTAP: 202610
Erros: 7 | Avisos: 1 | {'PROCEDIMENTO_NAO_SIGTAP': 1, 'PACIENTE_DUPLICADO': 4, 'CNS_INVALIDO': 1, 'CAMPO_OBRIGATORIO': 1, 'SEM_DOCUMENTO': 1}
Relatório: D:\SISTEMA_arquivo\saida\caps_teste\202610\relatorio_bpa.txt
```

No BPA-C, 2 linhas somam 8 procedimentos, porque cada linha tem uma quantidade. Os mesmos pacientes com problema aparecem nos dois relatórios: o cadastro é o mesmo.

## Gerar os arquivos

Sem erros e sem `--validar-apenas`, o comando grava os arquivos e diz onde. Na RAAS, as linhas finais são:

```text
Arquivo gerado: <pasta do mês>\AA378803.OUT
Protocolo: <pasta do mês>\AA378803_PROTOCOLO.OUT
```

Com erro bloqueante, a última linha é "Arquivo NÃO gerado: há erros bloqueantes." e, se havia arquivo de uma geração anterior, aparece também "Os arquivos da geração anterior foram movidos para …\anteriores.". No exemplo, `378803` são os 6 primeiros dígitos do CNES 3788032 e `OUT` é outubro.

## Diagnóstico do banco

```text
$ python -m pec_bpa_raas diagnostico --unidade caps_teste --competencia 202610
fonte                    procedimento   quantidade  também na ficha
consulta: avaliado       0301080208             26                0
consulta: avaliado       0301080232              6                0
consulta: avaliado       0301080178              1                0
consulta: avaliado       0301080216              1                0
consulta: avaliado       ABEX008                 1                0
ficha de procedimentos   0301080208              1
```

Só códigos e contagens. No banco simulado, os procedimentos aparecem em "consulta: avaliado" porque o banco foi montado assim; **é exatamente isso que precisa ser conferido no banco real**. `ABEX008` é um código CDS, que não entra nos arquivos. Como interpretar: [verificar_banco_real.md](../../docs/operacao/verificar_banco_real.md#conferir-primeiro-o-procedimento-do-atendimento-individual).

## Abrir a tela sem janela (para testes)

```text
$ python -m pec_bpa_raas tela --sem-janela
http://127.0.0.1:<porta sorteada>/?s=<senha da sessão>
```

Mostra o endereço com a senha da sessão, para testes automatizados. Cada execução sorteia porta e senha novas. Uso normal: `Abrir sistema.bat`.

## Atualizar a base do CNES

```text
$ python -m pec_bpa_raas cnes --unidade caps_ad --competencia 202610
```

Baixa a base do mês, que leva de 13 a 22 minutos quando há base nova, e guarda o que é da unidade em `dados/cnes/`, fora do Git.

## Baixar o SIGTAP à mão

```text
$ python -m pec_bpa_raas sigtap --competencia 202611
```

Sem `--competencia`, baixa a mais recente publicada. Normalmente não é preciso: com `sigtap_automatico: true`, a tabela é baixada sozinha a cada execução.

## Usar o sistema numa sessão apontando para o banco simulado

```powershell
$env:PGHOST = "127.0.0.1"; $env:PGPORT = "55432"; $env:PGDATABASE = "pec_simulado"
$env:PGUSER = "pec_leitura"; $env:PGPASSWORD = "leitura_simulado"
.venv\Scripts\python -m pec_bpa_raas raas --unidade caps_teste --competencia 202610 --validar-apenas
```

As variáveis do terminal têm prioridade sobre o `.env` ([Variáveis de ambiente](../3_instalacao/variaveis_de_ambiente.md)).

## Leia também

- [Atalhos e comandos](comandos_e_atalhos.md)
- [Relatório de validação](relatorio_de_validacao.md)
- [Exemplos de requisição e resposta](../6_api/exemplos_de_requisicao.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Capturas de tela](capturas_de_tela.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Atalhos e comandos →](comandos_e_atalhos.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
