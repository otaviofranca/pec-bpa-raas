# Manual de uso

Para quem gera a produção do mês. Instalação no [README](../../README.md#instalação). Antes do primeiro uso com o PEC real, siga [verificar_banco_real.md](verificar_banco_real.md).

## Pela tela

Dê dois cliques em `Abrir sistema.bat`. A tela abre numa janela própria, servida só neste computador, e fecha sozinha alguns minutos depois que a janela é fechada. Se aparecer "Falta instalar o sistema", rode `Instalar sistema.bat`.

### Produção

1. Escolha o mês nas setas. Use **Atualizar base do CNES** uma vez por mês.
2. Clique em **Buscar dados do PEC** e confira os quadros. O que impede gerar aparece logo abaixo; em erro de usuário, **Corrigir** leva à ficha dele.
3. Clique em **Gerar arquivos** e depois em **Abrir pasta** para pegar o resultado.

### Glosas (o faturamento informou um erro)

1. Procure o registro pelo nome, CPF ou procedimento.
2. Anote o erro informado, altere o campo no formulário e clique em **Salvar correção**.
3. Com todas as glosas corrigidas, clique em **Gerar a produção completa de novo** e reenvie todos os arquivos.

A correção fica só neste computador (`dados/complementos/`), vale para o arquivo e é aplicada em toda geração daquele mês, inclusive pelo terminal. O PEC não muda: corrija lá também. Se o PEC mudar depois, ou o registro sumir da produção, a geração é bloqueada até você conferir ou remover a glosa.

Quem não tem CPF nem cartão SUS no PEC se resolve na mesma ficha (no quadro de erros, **Corrigir**). O número digitado vale em todos os meses, até o PEC ser preenchido. As demais correções valem só para o mês.

## Pelo terminal

Na pasta do projeto, use o Python do ambiente instalado:

```bat
.venv\Scripts\python -m pec_bpa_raas --help
```

| Comando | Para quê |
|---|---|
| `tela` | Abre a tela (o mesmo que `Abrir sistema.bat`) |
| `raas --unidade U --competencia AAAAMM [--validar-apenas]` | Valida ou gera a RAAS-PSI |
| `bpa --unidade U --competencia AAAAMM [--validar-apenas]` | Valida ou gera o BPA (BPA-C e BPA-I) |
| `cnes --unidade U --competencia AAAAMM` | Atualiza a base do CNES da unidade |
| `sigtap [--competencia AAAAMM]` | Baixa a tabela do SIGTAP (só se `sigtap_automatico` estiver desligado) |
| `diagnostico --unidade U --competencia AAAAMM` | Mostra onde o PEC grava os procedimentos do mês, só com códigos e contagens |

### Rotina mensal

Rode depois do fechamento da competência e da carga noturna do PEC. O exemplo usa a unidade `caps_ad` e a competência 10/2026.

**1. Atualize a base do CNES.** Leva de 13 a 22 minutos, e termina na hora se a base já estiver salva.

```bat
.venv\Scripts\python -m pec_bpa_raas cnes --unidade caps_ad --competencia 202610
```

**2. Valide, sem gerar arquivo.**

```bat
.venv\Scripts\python -m pec_bpa_raas raas --unidade caps_ad --competencia 202610 --validar-apenas
.venv\Scripts\python -m pec_bpa_raas bpa  --unidade caps_ad --competencia 202610 --validar-apenas
```

**3. Corrija no PEC** o que o relatório apontar e repita a validação.

**4. Gere os arquivos**, com os mesmos comandos, sem `--validar-apenas`. Com qualquer erro bloqueante, o arquivo não é gerado e o comando termina com código 1.

**5. Importe** no RAAS3 e no BPA-Mag e entregue os arquivos à FMS.

Com internet, SIGTAP e BDSIA se atualizam sozinhos a cada execução. Sem internet, o sistema usa o que já está salvo e avisa no relatório.

## O que é gerado

Tudo fica em `saida/<unidade>/<competência>/`:

| Arquivo | O que é | O que fazer |
|---|---|---|
| `AAxxxxxx.mmm` | RAAS-PSI | Importar no RAAS3 |
| `AAxxxxxx_PROTOCOLO.mmm` | Protocolo da RAAS, no formato do RAAS3 | Entregar junto |
| `PAxxxxxx.mmm` | BPA, com BPA-C e BPA-I no mesmo arquivo | Importar no BPA-Mag |
| `RELEXP.PRN` | Controle de remessa do BPA, no formato do BPA-Mag | Entregar junto |
| `relatorio_raas.txt`, `relatorio_bpa.txt` | Erros e avisos da última execução | Conferir |

Os arquivos de produção têm dados de pacientes: não copie para fora do computador da unidade, a não ser para a entrega à FMS.

### Quando a geração é bloqueada

O arquivo novo não é gravado. Se havia arquivo de uma geração anterior desse sistema na pasta do mês (por exemplo, um que o faturamento recusou), ele é movido para `anteriores/<data-hora>/`, com o aviso `ARQUIVO_ANTERIOR_RETIRADO` no relatório, para não ser enviado por engano. Nada é apagado. Só validar não mexe em nenhum arquivo.

## Como o sistema decide o destino de cada ação

O SIGTAP da competência define o instrumento de cada procedimento (lista completa em [procedimentos_caps.md](../especificacao/procedimentos_caps.md)):

| No SIGTAP | Vai para |
|---|---|
| RAAS-PSI (instrumento 09) | Arquivo RAAS |
| Só BPA-C (01) | BPA-C |
| Só BPA-I (02) | BPA-I |
| BPA-C e BPA-I | O instrumento configurado na unidade, o mesmo na competência inteira |

Se a unidade tiver `procedimentos_permitidos`, o que estiver fora da lista não entra no arquivo e aparece como aviso.

## Como ler o relatório

`relatorio_raas.txt` e `relatorio_bpa.txt` têm uma ocorrência por linha, separada por `;`:

```text
nivel;registro;campo;codigo;mensagem
```

- **`ERRO`** impede a geração do arquivo. **`AVISO`** não impede, mas pede atenção.
- **`registro`** é um ID técnico, nunca um nome ou documento: `paciente:123` é o `co_cidadao` do PEC; `acao:FAI:456` é o ID da ação, com a ficha de origem; `glosa:<sistema>` é uma correção de glosa; `arquivo:<nome>` é um arquivo da pasta do mês.

| Código | Nível | O que fazer |
|---|---|---|
| `CNS_INVALIDO`, `CPF_INVALIDO`, `SEM_DOCUMENTO` | Erro | Corrigir o documento no cadastro do cidadão (ou digitar na ficha, se o PEC não tem nenhum dos dois). `CPF_INVALIDO` é só aviso quando há CNS válido, que passa a ser usado |
| `PACIENTE_DUPLICADO` | Erro | Unificar os cadastros no PEC |
| `CAMPO_OBRIGATORIO` | Erro | Preencher o campo indicado no PEC |
| `CEP_INVALIDO`, `IBGE_INVALIDO`, `ETNIA_OBRIGATORIA` | Erro | Corrigir o cadastro do cidadão |
| `CID_INCOMPATIVEL` | Erro | Registrar um CID aceito para o procedimento, com subdivisão quando houver (`F102`, não `F10`) |
| `SEXO_INCOMPATIVEL`, `IDADE_INCOMPATIVEL` | Erro | Conferir o procedimento ou o cadastro do cidadão |
| `CBO_INCOMPATIVEL`, `CBO_INVALIDO` | Erro | Conferir o CBO do profissional e o procedimento lançado |
| `CNS_PROFISSIONAL_INVALIDO` | Erro | Corrigir o cadastro do profissional |
| `AUTORIZACAO_OBRIGATORIA` | Erro | O procedimento exige autorização que o PEC não guarda: conferir se foi lançado por engano |
| `LOCAL_SEM_REGRA` | Erro | Definir `local_padrao` ou incluir o local em `local_por_descricao` |
| `BDSIA_INDISPONIVEL` | Erro | O DATASUS ainda não publicou o BDSIA da competência: aguardar |
| `CORRECAO_DESATUALIZADA`, `CORRECAO_NAO_APLICADA` | Erro | Abrir a glosa na aba Glosas, conferir e salvar de novo ou remover |
| `ARQUIVO_ANTERIOR_RETIRADO` | Aviso | A geração foi bloqueada e o arquivo anterior foi para `anteriores/`: corrigir os erros e gerar de novo |
| `PROCEDIMENTO_FORA_DA_LISTA` | Aviso | Conferir se o lançamento está certo ou se o procedimento deve entrar na lista |
| `PROCEDIMENTO_NAO_SIGTAP`, `PROCEDIMENTO_FORA_DA_TABELA` | Aviso | A ação ficou de fora: conferir o código lançado |
| `ATIVIDADE_SEM_PARTICIPANTE` | Aviso | Registrar os participantes da atividade no PEC, para não perder a produção |
| `CID_AUSENTE`, `CID_DO_HISTORICO` | Aviso | Registrar o CID no atendimento |
| `ADMISSAO_SEM_CONSULTA`, `ADMISSAO_ANTES_DA_CONSULTA` | Aviso | Conferir a data de admissão (primeira ação do paciente na unidade) |
| `DOCUMENTO_DIGITADO` | Aviso | Usado o CNS ou CPF digitado na ficha: completar o cadastro no PEC |
| `CORRECAO_APLICADA` | Aviso | Correção de glosa aplicada no registro |
| `QUANTIDADE_ACIMA_DO_MAXIMO` | Aviso | Procurar lançamento duplicado: o excedente pode ser glosado |
| `CNES_PROFISSIONAL_AUSENTE`, `CNES_CBO_DIFERENTE` | Aviso | Conferir o cadastro no CNES; a base pública pode estar atrasada |
| `CNES_SERVICO_AUSENTE` | Aviso | Conferir se a unidade tem o serviço e a classificação no CNES |
| `CNES_SEM_BASE` | Aviso | Atualizar a base do CNES |
| `SIGTAP_SEM_ACESSO`, `BDSIA_LISTA_ANTIGA` | Aviso | Sem internet: conferir a conexão antes de gerar o arquivo final |

As demais mensagens estão em `src/pec_bpa_raas/core/relatorio.py`.
