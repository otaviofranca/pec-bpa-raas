# Configuração da unidade

Tudo o que é próprio de uma unidade fica num arquivo `config/<nome>.yml`. O código é o mesmo para todas ([D05](../../docs/decisoes.md#d05-tudo-que-é-da-unidade-vem-de-configuração)). A referência completa, chave por chave, é [configuracao.md](../../docs/operacao/configuracao.md); esta página explica com o exemplo real do CAPS AD II.

## As unidades de hoje

| Arquivo | Unidade | Uso |
|---|---|---|
| `config/caps_ad.yml` | CAPS AD II Dr. Clidenor, Teresina, CNES 3788032 | Unidade real |
| `config/caps_teste.yml` | Unidade fictícia do banco simulado | Testes; termina com erros de propósito |

A tela lista sozinha todas as unidades de `config/`. No terminal, a unidade é o nome do arquivo sem extensão: `--unidade caps_ad`.

## Regras gerais

- **Números sempre entre aspas** (CNES, CNPJ, códigos IBGE e SIGTAP), para não perder zeros à esquerda.
- A configuração é conferida ao carregar: chave obrigatória ausente ou fora do formato impede a execução, com mensagem dizendo qual é.
- Cada ajuste de uma unidade real deve ter uma **decisão registrada** em [docs/decisoes.md](../../docs/decisoes.md).

## O exemplo do CAPS AD II, explicado

### Dados da unidade

```yaml
unidade: caps_ad
nome_exibicao: "CAPS AD II"                     # nome na tela
nome_estabelecimento: "CAPS AD II DR CLIDENOR"  # quadro das fichas de glosa
municipio_nome: "TERESINA"
cnes: "3788032"
uf_ibge: "22"
orgao_responsavel: "CENTRO DE ATENCAO PSICOSSOCIAL"   # como nas remessas reais (D11)
sigla: "CAPSAD"
cnpj: "05522917001737"
destino_nome: "FUNDACAO MUNICIPAL DE SAUDE"
destino_indicador: "M"                          # M municipal, E estadual
sigtap_automatico: true                         # baixa o SIGTAP da competência a cada execução (D70)
conferir_cnes: true                             # confere profissional, CBO e serviço; só avisos (D71)
municipio_ibge: "221100"                        # para localizar a unidade na base do CNES
```

### Procedimentos permitidos

```yaml
procedimentos_permitidos:
  - "0301080232"  # Acolhimento inicial por CAPS (BPA-I)
  - "0301080259"  # Ações de articulação de redes intra e intersetoriais (BPA-C)
  # ... 18 códigos no total
```

Só esses procedimentos entram nos arquivos; os demais viram aviso `PROCEDIMENTO_FORA_DA_LISTA`. Sem a lista, todos os procedimentos do SIGTAP são aceitos, o que, numa unidade sem lista, deixaria passar exames ([verificar_banco_real.md](../../docs/operacao/verificar_banco_real.md#conferir-primeiro-o-procedimento-do-atendimento-individual)). Os 18 códigos do CAPS AD II estão em [Instrumentos de registro](../2_contexto/instrumentos_de_registro.md#os-18-procedimentos-do-caps-ad-ii).

### Bloco `bpa`

```yaml
bpa:
  versao_sistema: "05.00"            # versão do BPA-Mag, no cabeçalho
  versao_bdsia: "auto"               # só aparece no RELEXP.PRN
  org: "EXT"                         # origem: sistema externo (a confirmar com a FMS)
  instrumento_quando_ambos: "I"      # BPA-I quando o SIGTAP aceita C e I (D53)
  instrumento_por_procedimento: {"0301080313": "C", "0301080321": "C"}
  contagem_por_usuario: ["0301080305", "0301080399"]   # matriciamento: 1 por usuário (D54)
  carater_padrao: "01"               # eletivo; o PEC não registra
  servico_classificacao_preferida: [["115", "002"]]
  nacionalidade_padrao: "010"        # brasileira para todos (D18)
  preenche_ine: false                # CAPS não é Atenção Primária: INE em branco (D14)
```

### Bloco `raas`

```yaml
raas:
  versao_sistema: "03.01"            # versão do RAAS3
  versao_bdsia: "auto"               # última revisão publicada para a competência (D17)
  org_linha_15: "EXT"
  org_linha_16: "EXT"
  origem_padrao: "01"                # demanda espontânea (D34)
  motivo_saida_por_destino: {"00": "21", "01": "31", "03": "18", "04": "41"}   # D39
  classificacao_preferida: "002"     # serviço 115, atendimento psicossocial
  local_padrao: "C"                  # sempre CAPS (D40)
  local_atividade_coletiva: "C"
  siglas_equipe_esf: ["ESF"]         # para a cobertura de ESF; confirmar no banco real
  nacionalidade_padrao: "010"
  destino_pelas_condutas: false      # permanência para todos; só o óbito muda (D38)
  carater_padrao: "01"
  municipio_sem_dv: true             # 6 dígitos e espaço, como os programas oficiais (D10)
```

### Ajustes de layout

```yaml
layout_overrides:
  bpa:
    "01":
      campos:
        cbc_versao: {fim: 126}
        cbc_fim: {ini: 127, fim: 128}    # cabeçalho do BPA com 128 posições
  raas:
    "01":
      tamanho_total: 146                 # o RAAS3 grava 146 posições, não 159
      campos:
        cbc_bdversao: {maiusculas: true} # revisão do BDSIA em maiúscula
    "15":
      campos:
        ras_autorizacao: {obrigatorio: false}   # CAPS não emite autorização (D13)
```

Os ajustes adaptam o layout ao que o programa oficial grava, **sem alterar a especificação oficial**. Ao carregar, o sistema confere de novo que as posições continuam contíguas e terminam em CR+LF ([D10](../../docs/decisoes.md#d10-formato-dos-programas-oficiais)).

## Criar uma unidade nova

1. Copie `config/caps_ad.yml` (unidade real) ou `config/caps_teste.yml` (fictícia) para `config/<nome>.yml`.
2. Ajuste os dados da unidade com a ficha do CNES: CNES, CNPJ, órgão, sigla, destino, município.
3. Defina os **procedimentos permitidos** do tipo de serviço. Um CAPS III, por exemplo, inclui o terceiro turno e o acolhimento noturno.
4. Reveja os blocos `bpa` e `raas`. Em unidade da Atenção Primária, `preenche_ine: true`.
5. Registre em [docs/decisoes.md](../../docs/decisoes.md) cada valor que não vier do PEC nem de norma.
6. Valide sem gerar:

   ```bat
   .venv\Scripts\python -m pec_bpa_raas raas --unidade <nome> --competencia AAAAMM --validar-apenas
   .venv\Scripts\python -m pec_bpa_raas bpa  --unidade <nome> --competencia AAAAMM --validar-apenas
   ```

7. Confira o relatório e faça o teste de importação antes do primeiro envio.

Passo a passo completo em [Tutoriais](../4_uso/tutoriais.md#tutorial-4-configurar-uma-unidade-nova).

## Leia também

- [Regras de negócio](../5_tecnico/regras_de_negocio.md)
- [Layouts dos arquivos](../5_tecnico/layouts.md)
- [configuracao.md](../../docs/operacao/configuracao.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Configuração de banco de dados](banco_de_dados.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Solução de problemas →](solucao_de_problemas.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
