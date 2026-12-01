# Configurar uma unidade

Cada unidade tem um arquivo em `config/<nome>.yml`, e o código é o mesmo para todas. Para criar uma, copie `config/caps_ad.yml` (unidade real) ou `config/caps_teste.yml` (unidade fictícia do banco simulado) e rode com `--unidade <nome>`. A tela lista sozinha todas as unidades de `config/`.

Números (CNES, CNPJ, códigos IBGE e SIGTAP) vão **sempre entre aspas**, para não perder zeros à esquerda. A configuração é conferida ao carregar: campo obrigatório ausente ou fora do formato impede a execução, com mensagem dizendo qual é.

## Dados da unidade

| Chave | Obrigatória | Conteúdo |
|---|:-:|---|
| `unidade` | Sim | Nome usado na pasta de saída |
| `cnes`, `cnpj` | Sim | 7 e 14 dígitos |
| `uf_ibge` | Sim | 2 dígitos |
| `orgao_responsavel`, `sigla` | Sim | Até 30 e até 6 caracteres, como no cabeçalho dos arquivos |
| `destino_nome`, `destino_indicador` | Sim | Até 40 caracteres; `M` (municipal) ou `E` (estadual) |
| `municipio_ibge` | Com `conferir_cnes` | 6 dígitos, para localizar a unidade na base do CNES |
| `nome_exibicao` | Não | Nome mostrado na tela |
| `nome_estabelecimento`, `municipio_nome` | Não | Textos das fichas da aba Glosas |
| `procedimentos_permitidos` | Não | Lista de códigos SIGTAP aceitos. Sem a lista, aceita todos; fora dela, a ação vira aviso e não entra no arquivo |
| `sigtap_automatico` | Não | `true` para baixar o SIGTAP da competência a cada execução |
| `conferir_cnes` | Não | `true` para conferir profissional, CBO e serviço com a base do CNES (só avisos) |

## Bloco `bpa`

| Chave | Conteúdo |
|---|---|
| `versao_sistema` | Versão do BPA-Mag, gravada no cabeçalho |
| `versao_bdsia` | Opcional: `auto` ou uma versão fixa. Só aparece como "Versao banco" no `RELEXP.PRN` |
| `org` | Campo de origem do registro (`EXT` para sistema externo) |
| `instrumento_quando_ambos` | `C` ou `I`, para procedimentos que o SIGTAP aceita nos dois |
| `instrumento_por_procedimento` | Exceções por código, por exemplo `{"0301080313": "C"}` |
| `contagem_por_usuario` | Procedimentos do BPA-C contados 1 por usuário (os demais, 1 por atividade) |
| `preenche_ine` | `true` na Atenção Primária (INE obrigatório); `false` fora dela, como no CAPS |
| `carater_padrao`, `nacionalidade_padrao` | Valores para o que o PEC não registra |
| `servico_classificacao_preferida` | Pares de serviço e classificação, em ordem de preferência |

## Bloco `raas`

| Chave | Conteúdo |
|---|---|
| `versao_sistema` | Versão do RAAS3, gravada no cabeçalho |
| `versao_bdsia` | `auto` (última revisão publicada para a competência) ou uma versão fixa, como `202610a` |
| `org_linha_15`, `org_linha_16` | Campos de origem do registro |
| `origem_padrao`, `nacionalidade_padrao`, `carater_padrao` | Valores para o que o PEC não registra |
| `motivo_saida_por_destino` | Motivo de saída para cada destino do paciente |
| `destino_pelas_condutas` | `false`: todos como permanência, só o óbito muda; `true` (padrão, se a chave faltar): usa as condutas de alta e encaminhamento a CAPS do PEC |
| `classificacao_preferida` | Classificação do serviço 115 |
| `local_padrao` | `C` (CAPS) ou `T` (território) para todas as ações; ou use `local_por_descricao` |
| `local_por_descricao` | Local por descrição do local de atendimento do PEC, por exemplo `{"UBS": "C", "RUA": "T"}` |
| `local_atividade_coletiva` | Local das atividades coletivas, quando não há `local_padrao` |
| `siglas_equipe_esf` | Siglas das equipes de Saúde da Família, para a cobertura de ESF |
| `municipio_sem_dv` | `true` para gravar o município com 6 dígitos e espaço, como os programas oficiais |

## Ajustes de layout (`layout_overrides`)

Ajustam o layout por unidade sem alterar a especificação oficial. Servem para os casos em que o programa oficial grava diferente do PDF ou em que um campo obrigatório no PDF não se aplica à unidade. Exemplo do `caps_ad.yml`:

```yaml
layout_overrides:
  bpa:
    "01":                      # tipo de linha
      campos:
        cbc_versao: {fim: 126}
        cbc_fim: {ini: 127, fim: 128}
  raas:
    "01":
      tamanho_total: 146       # o RAAS3 grava 146 posições, não 159
      campos:
        cbc_bdversao: {maiusculas: true}
    "15":
      campos:
        ras_autorizacao: {obrigatorio: false}   # CAPS não emite autorização
```

Cada ajuste de uma unidade real deve ter uma decisão registrada em [decisoes.md](../decisoes.md). O carregamento confere de novo que as posições continuam contíguas e terminam em CR+LF.

## Depois de configurar

1. Rode a validação: `.venv\Scripts\python -m pec_bpa_raas raas --unidade <nome> --competencia AAAAMM --validar-apenas` e o mesmo com `bpa`.
2. Confira o relatório ([uso.md](uso.md#como-ler-o-relatório)).
3. Antes de enviar o primeiro arquivo, faça o teste de importação ([teste_importacao.md](teste_importacao.md)).
