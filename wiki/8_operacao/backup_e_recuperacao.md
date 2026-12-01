# Backup e recuperação

O que precisa de cópia de segurança, o que se recupera sozinho e como agir em cada perda. Parte do que importa tem **dados pessoais**: a cópia precisa da mesma proteção do original, seguindo as regras da FMS, e nunca vai para o Git, para nuvens pessoais ou para e-mail.

## O que guardar

| Item | Onde | Tem dado pessoal? | Se perder | Cópia |
|---|---|---|---|---|
| Código, `config/`, `docs/`, `wiki/`, SIGTAP e BDSIA | Git (GitHub) | Não | Baixar de novo do GitHub | O próprio GitHub |
| `.env` | Raiz do projeto | Segredo | Pedir o acesso de novo à TI | Opcional, em local protegido |
| `dados/complementos/` | Correções de glosa e documentos digitados | **Sim** | As correções de glosa e os documentos digitados somem: refazer na tela | **Sim**, em local protegido da unidade |
| `saida/` | Arquivos de produção e relatórios | **Sim** | Gerar de novo a partir do PEC (enquanto os dados do mês não mudarem) | Conforme a política de guarda da FMS |
| `dados/cnes/` | Base do CNES | CNS de profissionais | Baixar de novo: `python -m pec_bpa_raas cnes` | Não precisa |
| `.venv/` | Ambiente Python | Não | Rodar `Instalar sistema.bat` | Não precisa |
| Bases do BPA-Mag e do RAAS3 | Pastas dos programas oficiais | **Sim** | Restaurar o backup do próprio programa | **Sim**, antes de cada teste de importação |

O que **não** precisa de cópia: tudo o que está no Git e tudo o que se baixa ou se gera de novo.

## Recuperação, caso a caso

### Computador da unidade perdido ou formatado

1. Instale o Python e baixe o projeto do GitHub ([Instalação local](../3_instalacao/instalacao_local.md)).
2. Rode `Instalar sistema.bat`.
3. Recrie o `.env` com o acesso da TI.
4. Restaure `dados/complementos/` da cópia, se houver.
5. Atualize a base do CNES.
6. Para um mês já entregue, gere de novo, se precisar dos arquivos.

### Correções de glosa perdidas

Sem cópia de `dados/complementos/`, as correções precisam ser refeitas na área Glosas, com base no retorno do faturamento. As que já foram corrigidas também no PEC, como recomendado, não precisam ser refeitas.

### Arquivo de produção apagado

Gere de novo. Se o PEC mudou desde a entrega, o arquivo novo pode ser diferente do entregue.

### Arquivo "sumido" depois de uma geração bloqueada

Está em `anteriores/<data-hora>/`, na pasta do mês. Nada é apagado.

### Banco simulado apagado (desenvolvimento)

Recrie pela receita de [banco_simulado.md](../../docs/operacao/banco_simulado.md) e repopule. Não há nada a recuperar: os dados são fictícios e reproduzíveis.

## Antes de um teste de importação

1. **Faça backup** das bases do BPA-Mag e do RAAS3 pelo próprio programa, ou use uma instalação de teste.
2. Anote as versões do programa e do kit do SIA.
3. Depois do teste com dados fictícios, **tire os pacientes fictícios** da base antes de exportar qualquer produção real.

## Incidente de 10/11/2026 no RAAS3

**O que aconteceu:** um backup antigo do RAAS3 (`.GBK`) foi renomeado para `.FBK` e restaurado. O RAAS3 passou a falhar no login (`Table unknown TB_USUARIO`/`TB_GESTOR`): a base ativa (`BDRAAS.FDB`) virou o banco antigo, com dados reais, e o banco em uso ficou noutro arquivo.

**Correção indicada**, com o RAAS3 fechado: renomear a base antiga para um nome que deixe claro que não deve ser usada (por exemplo, `BDRAAS_ANTIGO_NAO_USAR.FDB`), **sem apagar**, e devolver ao banco em uso o nome `BDRAAS.FDB`. Não há registro de que tenha sido feita.

**Lições:**

- restaurar backup de programa oficial só pela forma prevista no programa, com ele fechado;
- renomear em vez de apagar;
- conferir o login e a versão logo depois;
- risco a observar: o RAAS3 procura o paciente por CNS ou CPF; com CNS zerado, pacientes identificados por CPF podem ser confundidos entre si.

## Cópia dos dados pessoais: cuidados

- Guarde em local protegido, com acesso só de quem precisa, seguindo a orientação da FMS.
- Não guarde em pen drive solto, nuvem pessoal ou e-mail.
- Apague cópias antigas que não são mais necessárias.
- Perda ou vazamento de cópia é incidente de segurança: avise o responsável e a FMS ([SECURITY.md](../../SECURITY.md)).

## Leia também

- [Reversão (rollback)](rollback.md)
- [Segurança e autenticação](../5_tecnico/seguranca.md)
- [Lições aprendidas](../1_projeto/licoes_aprendidas.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Monitoramento e logs](monitoramento_e_logs.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [9. Comunidade →](../9_comunidade/README.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
