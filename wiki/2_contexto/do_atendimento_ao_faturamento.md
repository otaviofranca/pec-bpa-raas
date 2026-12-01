# Do atendimento ao faturamento

O caminho de um atendimento do CAPS, do registro no PEC até a produção aceita pela FMS, e o que acontece quando há glosa.

## O caminho

```mermaid
sequenceDiagram
    autonumber
    participant P as Profissional
    participant PEC as PEC e-SUS APS
    participant R as Responsável pela produção
    participant S as PEC → BPA e RAAS
    participant O as RAAS3 e BPA-Mag
    participant F as FMS (faturamento)
    P->>PEC: Registra o atendimento (ficha, procedimento, CID)
    Note over PEC: Carga noturna do DW
    R->>S: Atualiza a base do CNES (uma vez por mês)
    R->>S: Busca os dados do PEC da competência
    S->>PEC: Consultas somente leitura
    S-->>R: Relatório: erros e avisos
    R->>PEC: Corrige no PEC o que impede gerar
    R->>S: Gera os arquivos
    S-->>R: AA… e protocolo, PA… e RELEXP.PRN
    R->>O: Importa e roda a consistência
    R->>F: Entrega a produção
    F-->>R: Aceita, ou informa glosas
```

## Passo a passo

1. **Registro.** O profissional registra o atendimento no PEC: a ficha (atendimento individual, procedimentos ou atividade coletiva), o procedimento SIGTAP, o CID e, nas atividades em grupo, os participantes.
2. **Carga noturna.** O PEC atualiza o armazém de dados à noite. O fechamento do mês deve esperar a carga do último dia.
3. **Bases do mês.** O responsável atualiza a base do CNES uma vez por mês, o que leva de 13 a 22 minutos quando há base nova. O SIGTAP e o BDSIA se atualizam sozinhos a cada execução.
4. **Conferência.** "Buscar dados do PEC" (ou `--validar-apenas`) lê a competência, aplica as regras e as conferências e mostra o que impede gerar, sem gravar arquivo.
5. **Correção na origem.** O que é erro de registro se corrige **no PEC**: cadastro do cidadão, CID, CBO, participantes. Depois, busca-se de novo.
6. **Geração.** Sem erro bloqueante, o sistema grava os arquivos na pasta do mês.
7. **Importação.** Os arquivos são importados no RAAS3 e no BPA-Mag. No BPA-Mag, a consistência é obrigatória antes de exportar.
8. **Entrega à FMS.** A produção é entregue ao faturamento, que, como gestor, a processa no SIA.
9. **Resultado.** A FMS aceita ou informa as glosas.

## Quando há glosa

Um erro reprova o arquivo inteiro: **depois da correção, toda a produção do mês é gerada e enviada de novo** ([D60](../../docs/decisoes.md#d60-como-a-glosa-funciona)).

```mermaid
flowchart LR
    G["Faturamento informa<br>a glosa"] --> T["Aba Glosas:<br>procurar o registro"]
    T --> C["Corrigir o campo<br>na ficha e salvar"]
    C --> PEC["Corrigir também<br>no PEC"]
    PEC --> N["Gerar a produção<br>completa de novo"]
    N --> E["Reenviar todos<br>os arquivos do mês"]
```

A correção feita na tela vale para o arquivo, fica guardada fora do Git e é aplicada em **toda geração daquele mês**. Se o PEC mudar depois, ou se o registro sumir da produção, a geração é bloqueada até a glosa ser conferida ([D61](../../docs/decisoes.md#d61-correção-desatualizada-bloqueia)). Detalhes em [Glosas](../4_uso/glosas.md).

## Calendário do mês

| Quando | O quê |
|---|---|
| Durante o mês | Registro dos atendimentos no PEC |
| Depois do último dia e da carga noturna | Fechamento: atualizar o CNES, buscar, corrigir no PEC, gerar |
| Quando o DATASUS publicar o BDSIA da competência | A RAAS só é gerada com o BDSIA publicado ([D17](../../docs/decisoes.md#d17-bdsia-automático-e-sem-contorno)) |
| No prazo definido pela FMS | Importação nos programas oficiais e entrega |
| Quando a FMS informar | Correção das glosas e reenvio de toda a produção do mês |

## O que melhora a produção na origem

- CID com subdivisão quando houver (`F102`, não `F10`).
- Participantes identificados nas atividades em grupo.
- Cadastro do cidadão completo: CPF ou CNS, raça/cor, etnia para indígenas, município e CEP.
- Um só cadastro por pessoa: duplicados são erro.
- Procedimento lançado com o CBO de quem o executou.

## Leia também

- [Guia do usuário](../4_uso/guia_do_usuario.md)
- [Relatório de validação](../4_uso/relatorio_de_validacao.md)
- [Glosas](../4_uso/glosas.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← O PEC e-SUS APS](pec_esus_aps.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [3. Instalação e configuração →](../3_instalacao/README.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
