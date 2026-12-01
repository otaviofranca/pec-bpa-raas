# Reversão (rollback)

Como voltar atrás em três situações: uma versão nova do sistema deu problema, uma geração saiu errada, ou um programa oficial ficou num estado ruim.

## Voltar a uma versão anterior do sistema

O sistema roda a partir da pasta do repositório, em modo editável: voltar a versão é voltar o código e reinstalar.

**Com Git:**

```bat
git log --oneline -10              :: encontre o commit ou a marca da versão boa
git switch --detach <commit>       :: ou: git switch --detach v0.4.0, quando houver marcas
Instalar sistema.bat
.venv\Scripts\python -m pec_bpa_raas --version
```

Para voltar à versão mais nova depois: `git switch main`.

**Sem Git:** baixe o ZIP da versão anterior no GitHub e substitua os arquivos, **preservando** `.env`, `config/`, `dados/` e `saida/`; rode `Instalar sistema.bat`.

**Na `main`:** se o problema veio de um merge, desfaça com um commit de reversão (`git revert`), por pull request, com a CI verde. Nunca reescreva o histórico publicado da `main`.

## Desfazer uma geração

| Situação | O que fazer |
|---|---|
| A geração foi bloqueada e o arquivo anterior "sumiu" | Nada foi apagado: está em `saida/<unidade>/<competência>/anteriores/<data-hora>/`. Corrija os erros e gere de novo; se precisar do arquivo antigo, copie de volta |
| O arquivo gerado tem um problema | Corrija a causa (no PEC, numa glosa ou no código) e gere de novo: o arquivo novo substitui o antigo |
| Uma correção de glosa estava errada | Abra a glosa na área Glosas e corrija ou remova; gere de novo |
| Um documento digitado estava errado | Remova a glosa em que ele foi digitado, ou corrija na ficha |

Só validar (`--validar-apenas` ou "Buscar dados do PEC") nunca mexe em arquivo nenhum.

## Restaurar um programa oficial

O sistema não mexe na base do BPA-Mag nem do RAAS3 ([D07](../../docs/decisoes.md#d07-não-contornar-erro-dos-sistemas-oficiais)). Se um teste de importação deixou a base num estado ruim:

1. **Feche o programa.**
2. Restaure o backup feito antes do teste, pela forma prevista no próprio programa.
3. **Renomeie em vez de apagar**: guarde a base problemática com outro nome (por exemplo, `BDRAAS_ANTIGO_NAO_USAR.FDB`) até ter certeza.
4. Confira o login e a versão do kit do SIA antes de voltar a importar.

O incidente de 10/11/2026 mostrou o risco: restaurar um backup antigo sobre a base do RAAS3 fez o programa falhar no login ([Backup e recuperação](backup_e_recuperacao.md#incidente-de-10112026-no-raas3)).

## Desfazer um envio de dado pessoal ao Git

Não é reversão comum: é incidente de segurança. Siga [SECURITY.md](../../SECURITY.md#se-um-dado-pessoal-for-parar-no-git).

## Leia também

- [Processo de implantação](deploy.md)
- [Backup e recuperação](backup_e_recuperacao.md)
- [Glosas](../4_uso/glosas.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Processo de implantação](deploy.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Monitoramento e logs →](monitoramento_e_logs.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
