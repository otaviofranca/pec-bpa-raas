# PEC → BPA e RAAS

Lê a produção registrada no banco do PEC e-SUS APS e gera os arquivos do DATASUS, prontos para importar nos sistemas oficiais:

| Sistema | Arquivo | Importar em |
|---|---|---|
| BPA (BPA-C e BPA-I) | `PAxxxxxx.mmm` e `RELEXP.PRN` (controle de remessa, entregue junto) | BPA-Mag |
| RAAS-PSI | `AAxxxxxx.mmm` e `AAxxxxxx_PROTOCOLO.mmm` (relatório entregue junto) | RAAS3 |

`xxxxxx` são os 6 primeiros dígitos do CNES, e `mmm` é o mês (`JAN` a `DEZ`).

> **Situação atual:** testado só com banco simulado e dados fictícios. Ainda não rodou no PEC real nem foi importado no BPA-Mag ou no RAAS3. Antes do primeiro uso real, siga [verificar_banco_real.md](docs/verificar_banco_real.md) e [teste_importacao.md](docs/teste_importacao.md).

## Proteção de dados (LGPD)

- **Dados reais de pacientes nunca vão para o Git, logs, mensagens de erro ou chats.** Isso vale para o banco, os arquivos de produção e o conteúdo de `saida/`.
- O banco é acessado **somente para leitura**, de preferência em uma cópia ou réplica, com autorização formal da FMS.
- A senha fica só no `.env`, que não entra no Git.
- Relatórios e mensagens mostram apenas contagens e IDs técnicos, nunca nome, CNS, CPF ou endereço. A única exceção é a tela **Completar CNS/CPF**, que mostra o nome buscado no PEC na hora, sem gravar em arquivo.
- `saida/`, `referencia_real/`, `dados/cnes/` e `dados/complementos/` ficam fora do Git. `dados/cnes/` guarda CNS e CBO dos profissionais da unidade. `dados/complementos/` guarda as correções de glosa, que podem ter nomes e documentos: não copie nem envie essa pasta.
- Os testes usam dados fictícios. A exceção é `tests/test_referencia_real.py`, que lê os arquivos reais e mostra só contagens: não rode esse teste com `pytest -l`.
- `tools/popula_banco_ficticio.py` é o único script que grava em banco. Ele recusa qualquer banco que não seja o simulado.

## Instalação

Requer Python 3.11 ou superior.

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

Copie `.env.example` para `.env` e preencha com o acesso **somente leitura** fornecido pela TI da FMS. Para trocar de banco, altere só o `.env`.

## Usar pela tela

Dê dois cliques em `Abrir sistema.bat`. A tela abre em uma janela própria e é servida só neste computador (127.0.0.1); fecha sozinha alguns minutos depois que a janela é fechada.

**Produção**

1. Escolha o mês nas setas. **Atualizar base do CNES**, uma vez por mês.
2. **Buscar dados do PEC** e confira os quadros. O que impede gerar aparece logo abaixo; em erro de usuário, **Corrigir** leva à ficha dele.
3. **Gerar arquivos**, e **Abrir pasta** para pegar o resultado.

**Glosas** (o faturamento informa o erro)

1. Procure o registro pelo nome, CPF ou procedimento.
2. Anote o erro informado, altere o campo no formulário e **Salvar correção**.
3. Com todas corrigidas, **Gerar a produção completa de novo** e reenvie todos os arquivos.

Quem não tem CPF nem cartão SUS no PEC se resolve na mesma ficha (no quadro de erros, **Corrigir**): o número digitado vale em todos os meses, até o PEC ser preenchido. As demais correções valem só para o mês.

A correção fica só neste computador (`dados/complementos/`), vale para o arquivo e é aplicada em toda geração daquele mês, inclusive pelo terminal. O PEC não muda: corrija lá também. Se o PEC mudar depois, ou o registro sumir da produção, a geração é bloqueada até você conferir ou remover a glosa.

Se aparecer "Falta instalar o sistema", siga a seção de instalação abaixo.

## Rotina mensal

Pelo terminal, rode depois do fechamento da competência e da carga noturna do PEC. O exemplo usa a unidade `caps_ad` e a competência 10/2026.

**1. Atualize a base do CNES.** Leva de 13 a 22 minutos, e termina na hora se a base já estiver salva.

```bash
python tools/atualiza_cnes.py --unidade caps_ad --competencia 202610
```

**2. Valide, sem gerar arquivo.**

```bash
python -m raas --unidade caps_ad --competencia 202610 --validar-apenas
python -m bpa  --unidade caps_ad --competencia 202610 --validar-apenas
```

**3. Corrija no PEC** o que o relatório apontar e repita a validação.

**4. Gere os arquivos**, com os mesmos comandos, sem `--validar-apenas`.

```bash
python -m raas --unidade caps_ad --competencia 202610
python -m bpa  --unidade caps_ad --competencia 202610
```

Tudo fica em `saida/<unidade>/<competência>/`. **Com qualquer erro bloqueante, o arquivo não é gerado.** Nesse caso, o comando termina com código 1.

**5. Importe** no BPA-Mag e no RAAS3.

Com internet, SIGTAP e BDSIA se atualizam sozinhos a cada execução. Sem internet, o sistema usa o que já está salvo e avisa no relatório.

## Como o sistema decide o destino de cada ação

O [SIGTAP](docs/procedimentos_caps.md) da competência define o instrumento de cada procedimento:

| No SIGTAP | Vai para |
|---|---|
| RAAS-PSI | Arquivo RAAS |
| Só BPA-C | BPA-C |
| Só BPA-I | BPA-I |
| BPA-C e BPA-I | O instrumento configurado na unidade, o mesmo na competência inteira |

Se a unidade tiver `procedimentos_permitidos`, o que estiver fora da lista não entra no arquivo e aparece como aviso.

## Como ler o relatório

`relatorio_raas.txt` e `relatorio_bpa.txt` têm uma ocorrência por linha, separadas por `;`:

```text
nivel;registro;campo;codigo;mensagem
```

- **`ERRO`** impede a geração do arquivo. **`AVISO`** não impede, mas pede atenção.
- **`registro`** é um ID técnico: `paciente:123` é o `co_cidadao` e `acao:FAI:456` é o ID da ação no PEC, com a ficha de origem.

| Código | Nível | O que fazer |
|---|---|---|
| `CNS_INVALIDO`, `CPF_INVALIDO`, `SEM_DOCUMENTO` | Erro | Corrigir o documento no cadastro do cidadão. `CPF_INVALIDO` é só aviso quando há CNS válido, que passa a ser usado |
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
| `PROCEDIMENTO_FORA_DA_LISTA` | Aviso | Conferir se o lançamento está certo ou se o procedimento deve entrar na lista |
| `PROCEDIMENTO_NAO_SIGTAP`, `PROCEDIMENTO_FORA_DA_TABELA` | Aviso | A ação ficou de fora: conferir o código lançado |
| `ATIVIDADE_SEM_PARTICIPANTE` | Aviso | Registrar os participantes da atividade no PEC, para não perder a produção |
| `CID_AUSENTE` | Aviso | Registrar o CID no atendimento |
| `QUANTIDADE_ACIMA_DO_MAXIMO` | Aviso | Procurar lançamento duplicado: o excedente pode ser glosado |
| `CNES_PROFISSIONAL_AUSENTE`, `CNES_CBO_DIFERENTE` | Aviso | Conferir o cadastro no CNES; a base pública pode estar atrasada |
| `CNES_SERVICO_AUSENTE` | Aviso | Conferir se a unidade tem o serviço e a classificação no CNES |
| `CNES_SEM_BASE` | Aviso | Rodar `tools/atualiza_cnes.py` |
| `SIGTAP_SEM_ACESSO`, `BDSIA_LISTA_ANTIGA` | Aviso | Sem internet: conferir a conexão antes de gerar o arquivo final |

As demais mensagens estão em `core/relatorio.py`.

## Configurar uma nova unidade

Copie `config/caps_ad.yml` para `config/<nome>.yml` e rode com `--unidade <nome>`. O código é o mesmo para todas.

**Dados da unidade**

| Chave | Conteúdo |
|---|---|
| `unidade` | Nome usado na pasta de saída |
| `cnes`, `cnpj` | Só dígitos, entre aspas |
| `uf_ibge`, `municipio_ibge` | 2 e 6 dígitos, entre aspas |
| `orgao_responsavel`, `sigla` | Até 30 e até 6 caracteres |
| `destino_nome`, `destino_indicador` | Até 40 caracteres; `M` municipal ou `E` estadual |
| `procedimentos_permitidos` | Opcional. Sem a lista, aceita todos os procedimentos |
| `sigtap_automatico` | `true` para atualizar o SIGTAP sozinho |
| `conferir_cnes` | `true` para conferir com a base do CNES; exige `municipio_ibge` |

**Bloco `bpa`**

| Chave | Conteúdo |
|---|---|
| `versao_sistema` | Versão do BPA-Mag |
| `versao_bdsia` | Opcional; `auto` ou fixa. Só aparece como "Versao banco" no `RELEXP.PRN` |
| `org` | Campo de origem do registro |
| `instrumento_quando_ambos` | `C` ou `I`, para procedimentos que aceitam os dois |
| `instrumento_por_procedimento` | Exceções por código, por exemplo `{"0301080313": "C"}` |
| `contagem_por_usuario` | Procedimentos do BPA-C contados por usuário |
| `preenche_ine` | `true` na Atenção Primária; `false` fora dela, como no CAPS |
| `carater_padrao`, `nacionalidade_padrao` | Valores para o que o PEC não registra |
| `servico_classificacao_preferida` | Pares de serviço e classificação, em ordem de preferência |

**Bloco `raas`**

| Chave | Conteúdo |
|---|---|
| `versao_sistema` | Versão do RAAS3 |
| `versao_bdsia` | `auto`, ou uma versão fixa como `202610a` |
| `org_linha_15`, `org_linha_16` | Campos de origem do registro |
| `origem_padrao`, `nacionalidade_padrao` | Valores para o que o PEC não registra |
| `motivo_saida_por_destino` | Motivo de saída para cada destino do paciente |
| `classificacao_preferida` | Classificação do serviço 115 |
| `local_padrao` | `C` ou `T` para todas as ações; ou use `local_por_descricao` |
| `local_atividade_coletiva` | Local das atividades coletivas, sem `local_padrao` |
| `siglas_equipe_esf` | Siglas das equipes de Saúde da Família |

`layout_overrides` ajusta o layout por unidade sem alterar a especificação oficial, como o tamanho do cabeçalho da RAAS ou um campo que deixa de ser obrigatório. Os valores atuais estão comentados em `config/caps_ad.yml`.

## Testes

```bash
python -m pytest
```

Os testes marcados como `banco` precisam do banco simulado e são pulados sem ele. Para criá-lo, veja [banco_simulado.md](docs/banco_simulado.md). Os testes dos arquivos reais são pulados quando `referencia_real/` não existe.

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `raas/`, `bpa/` | Regras e geração de cada sistema |
| `interface/` | Tela do sistema (servidor local e páginas), que chama os mesmos comandos de RAAS, BPA e CNES |
| `core/` | Layout, validadores, relatório, banco, SIGTAP, CNES e BDSIA |
| `sql/` | Uma consulta ao PEC por arquivo. Ajustes para o banco real são feitos aqui |
| `layouts/` | Especificações geradas de `docs/layout_*.md` |
| `config/` | Uma configuração por unidade |
| `dados/` | SIGTAP, lista do BDSIA e CNES da unidade |
| `tools/` | Atualizações, inspeção do banco e geradores |
| `db_simulado/` | Esquema do banco fictício |

## Documentos

| Documento | Para quê |
|---|---|
| [verificar_banco_real.md](docs/verificar_banco_real.md) | O que conferir ao trocar para o PEC real |
| [teste_importacao.md](docs/teste_importacao.md) | Roteiro da importação com a TI da FMS |
| [pendencias_fms.md](docs/pendencias_fms.md) | Decisões a confirmar com a FMS |
| [procedimentos_caps.md](docs/procedimentos_caps.md) | Procedimentos de saúde mental e seu instrumento |
| [mapeamento_raas.md](docs/mapeamento_raas.md), [mapeamento_bpa.md](docs/mapeamento_bpa.md) | De onde vem cada campo dos arquivos |
| [layout_raas.md](docs/layout_raas.md), [layout_bpa.md](docs/layout_bpa.md) | Layouts oficiais, posição a posição |
| [banco_simulado.md](docs/banco_simulado.md) | Banco fictício de teste |
