# Tutoriais passo a passo

Sete roteiros completos, do primeiro dia à manutenção. Cada um diz para quem é, o que é preciso e como saber que deu certo.

| Tutorial | Para quem |
|---|---|
| [1. Primeira instalação na unidade](#tutorial-1-primeira-instalação-na-unidade) | Responsável pela produção, com apoio da TI |
| [2. Produção do mês](#tutorial-2-produção-do-mês) | Responsável pela produção |
| [3. Corrigir uma glosa](#tutorial-3-corrigir-uma-glosa) | Responsável pela produção |
| [4. Configurar uma unidade nova](#tutorial-4-configurar-uma-unidade-nova) | Quem implanta o sistema numa unidade |
| [5. Testar a importação no BPA-Mag e no RAAS3](#tutorial-5-testar-a-importação-no-bpa-mag-e-no-raas3) | Responsável, com a TI da FMS |
| [6. Passar do banco simulado para o PEC real](#tutorial-6-passar-do-banco-simulado-para-o-pec-real) | Responsável e TI |
| [7. Preparar o ambiente de desenvolvimento](#tutorial-7-preparar-o-ambiente-de-desenvolvimento) | Quem mantém o código |

## Tutorial 1: primeira instalação na unidade

**Precisa de:** Windows, internet, Python 3.11 ou superior e o acesso somente leitura ao PEC ([Pré-requisitos](../3_instalacao/pre_requisitos.md)).

1. Baixe o projeto (`git clone` ou **Code > Download ZIP** no GitHub) para uma pasta de nome curto, como `D:\SISTEMA_arquivo`.
2. Dê dois cliques em `Instalar sistema.bat` e espere "Sistema instalado".
3. Copie `.env.example` para `.env` e preencha `PGHOST`, `PGPORT`, `PGDATABASE`, `PGUSER` e `PGPASSWORD`.
4. Abra um terminal na pasta e confira:

   ```bat
   .venv\Scripts\python -m pec_bpa_raas --version
   ```

5. Faça a verificação do banco real ([tutorial 6](#tutorial-6-passar-do-banco-simulado-para-o-pec-real)) antes de qualquer produção real.
6. Dois cliques em `Abrir sistema.bat`.

**Deu certo se:** a tela abre e mostra a unidade e o CNES no menu lateral.

## Tutorial 2: produção do mês

**Precisa de:** o mês encerrado e a carga noturna do PEC concluída; internet; o BDSIA da competência publicado (para a RAAS).

**Pela tela:**

1. Abra a tela e confira o mês no topo (ela abre no mês anterior).
2. Clique em **Atualizar base do CNES** e espere terminar (13 a 22 minutos quando há base nova).
3. Clique em **Buscar dados do PEC**.
4. Leia **O que impede gerar**. Para cada erro:
   - erro de registro (cadastro, CID, CBO, participantes): corrija **no PEC**;
   - paciente sem CPF e sem cartão SUS: **Corrigir** e digite um dos dois na ficha.
5. Busque de novo, até não restar erro. Leia os avisos.
6. Clique em **Gerar arquivos** e depois em **Abrir pasta**.
7. Importe o `AA…` no RAAS3 e o `PA…` no BPA-Mag (rode a consistência) e entregue tudo à FMS, com o protocolo e o `RELEXP.PRN`.

**Pelo terminal**, o mesmo, com a competência de outubro de 2026 como exemplo:

```bat
.venv\Scripts\python -m pec_bpa_raas cnes --unidade caps_ad --competencia 202610
.venv\Scripts\python -m pec_bpa_raas raas --unidade caps_ad --competencia 202610 --validar-apenas
.venv\Scripts\python -m pec_bpa_raas bpa  --unidade caps_ad --competencia 202610 --validar-apenas
rem corrija no PEC o que o relatório apontar e repita; depois, sem --validar-apenas:
.venv\Scripts\python -m pec_bpa_raas raas --unidade caps_ad --competencia 202610
.venv\Scripts\python -m pec_bpa_raas bpa  --unidade caps_ad --competencia 202610
```

**Deu certo se:** o terminal mostra "Arquivo gerado:" e o código de saída é 0, ou a tela lista os arquivos em **Arquivos do mês**.

## Tutorial 3: corrigir uma glosa

**Precisa de:** a lista de erros informada pelo faturamento.

1. Abra **Glosas** e confira o mês da glosa no topo.
2. Procure o registro pelo nome, CPF ou procedimento e clique nele.
3. Anote o erro informado em **Erro informado pelo faturamento**.
4. Altere o campo com erro na ficha e clique em **Salvar correção**. Se o valor não passar nas regras, a ficha avisa na hora.
5. Corrija o mesmo dado **no PEC**.
6. Repita para cada glosa. Quando todas estiverem corrigidas, clique em **Gerar a produção completa de novo**.
7. Reenvie **todos** os arquivos do mês à FMS.

**Deu certo se:** nenhuma glosa fica "Por corrigir" e a geração termina sem erro.

**Se aparecer `CORRECAO_DESATUALIZADA`:** o PEC mudou depois da correção. Abra a glosa, confira e salve de novo ou remova. Detalhes em [Glosas](glosas.md).

## Tutorial 4: configurar uma unidade nova

**Precisa de:** a ficha do CNES da unidade e a lista de procedimentos que ela realiza.

1. Copie `config/caps_ad.yml` para `config/<nome>.yml` (use letras minúsculas e sublinhado).
2. Preencha os dados da unidade: `unidade`, `nome_exibicao`, `cnes`, `cnpj`, `uf_ibge`, `municipio_ibge`, `orgao_responsavel`, `sigla`, `destino_nome` e `destino_indicador`. Números entre aspas.
3. Ajuste `procedimentos_permitidos` ao tipo de serviço.
4. Reveja os blocos `bpa` e `raas` ([Configuração da unidade](../3_instalacao/configuracao_da_unidade.md)). Na Atenção Primária, `preenche_ine: true`.
5. Mantenha os `layout_overrides`: eles adaptam o arquivo ao que os programas oficiais gravam.
6. Registre em [docs/decisoes.md](../../docs/decisoes.md) as escolhas que não vêm do PEC nem de norma.
7. Atualize a base do CNES e valide:

   ```bat
   .venv\Scripts\python -m pec_bpa_raas cnes --unidade <nome> --competencia AAAAMM
   .venv\Scripts\python -m pec_bpa_raas raas --unidade <nome> --competencia AAAAMM --validar-apenas
   .venv\Scripts\python -m pec_bpa_raas bpa  --unidade <nome> --competencia AAAAMM --validar-apenas
   ```

8. Faça o teste de importação ([tutorial 5](#tutorial-5-testar-a-importação-no-bpa-mag-e-no-raas3)).

**Deu certo se:** a unidade aparece na lista da tela e a validação roda sem erro de configuração.

## Tutorial 5: testar a importação no BPA-Mag e no RAAS3

**Precisa de:** **backup** do BPA-Mag e do RAAS3, ou uma instalação de teste; o kit do SIA da competência importado nos dois programas; a TI da FMS junto.

1. Gere os arquivos de uma competência encerrada ([tutorial 2](#tutorial-2-produção-do-mês)).
2. Importe **um arquivo de cada vez**.
3. No BPA-Mag, rode a **consistência** antes de exportar: registro com crítica não é exportado.
4. Guarde a mensagem do programa oficial, **sem dados de pacientes**.
5. Registre o resultado na tabela de [teste_importacao.md](../../docs/operacao/teste_importacao.md#registro-do-resultado) e marque em [pendencias_fms.md](../../docs/pendencias_fms.md) o que ficou confirmado.

**Sem o PEC real:** use o cenário de importação do banco simulado (`python tools/popula_banco_ficticio.py --importacao caps_ad`), que gera um BPA de 11/2026 e uma RAAS de 10/2026 com o CNES real e pessoas inventadas. **Depois do teste, tire os pacientes fictícios da base do programa oficial antes de exportar qualquer produção real, e nunca envie esses arquivos à FMS.**

**Deu certo se:** os dois programas importam sem erro e exportam a produção.

## Tutorial 6: passar do banco simulado para o PEC real

**Precisa de:** autorização formal e um usuário somente leitura da TI da FMS.

1. Altere só o `.env`, com o acesso real.
2. Rode a inspeção da estrutura, que lê só o catálogo:

   ```bat
   .venv\Scripts\python tools\inspeciona_banco.py
   ```

3. Compare o `inspecao_banco.txt` (fora do Git) com `db_simulado/01_schema.sql`.
4. **Antes de qualquer produção**, rode o diagnóstico de um mês que a equipe conheça bem:

   ```bat
   .venv\Scripts\python -m pec_bpa_raas diagnostico --unidade caps_ad --competencia AAAAMM
   ```

5. Responda às perguntas de [verificar_banco_real.md](../../docs/operacao/verificar_banco_real.md#conferir-primeiro-o-procedimento-do-atendimento-individual): os procedimentos do CAPS aparecem em "consulta: avaliado" ou só na ficha de procedimentos? Aparecem exames? Há repetição?
6. Ajuste as consultas de `sql/` e os mapeamentos, se preciso, e troque o status de SIMULADO para confirmada.
7. Siga o resto da lista de verificação e faça o teste de importação.

**Deu certo se:** os números do diagnóstico batem com o que a equipe registrou e a importação da produção real é aceita.

## Tutorial 7: preparar o ambiente de desenvolvimento

**Precisa de:** Python 3.11 ou superior, Git e Docker (ou o pacote `pgserver`).

1. Clone o repositório e instale:

   ```bat
   python -m venv .venv
   .venv\Scripts\python -m pip install -r requirements-dev.txt
   .venv\Scripts\python -m pip install --no-deps -e .
   git config core.hooksPath .githooks
   ```

2. Suba e popule o banco simulado ([Configuração via Docker](../3_instalacao/docker.md)).
3. Defina as variáveis `PG*` do banco simulado no terminal.
4. Rode as três conferências:

   ```bat
   .venv\Scripts\python -m pytest
   .venv\Scripts\ruff check src tests tools
   .venv\Scripts\python tools\verifica_seguranca.py --todos
   ```

5. Crie um ramo para a sua mudança ([Fluxo de Git](../7_desenvolvimento/fluxo_de_git.md)).

**Deu certo se:** todos os testes passam, sem nenhum pulado (exceto os de `referencia_real/`, se a pasta não existir), o lint não aponta nada e o verificador não encontra nada.

## Leia também

- [Guia do usuário](guia_do_usuario.md)
- [Exemplos de uso](exemplos_de_uso.md)
- [Solução de problemas](../3_instalacao/solucao_de_problemas.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Guia do usuário](guia_do_usuario.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Funcionalidades detalhadas →](funcionalidades.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
