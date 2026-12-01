"""Documentação e wiki: links que funcionam, índice da wiki completo e navegação em dia."""
import pathlib
import re
import urllib.parse

import gera_navegacao_wiki as navegacao

RAIZ = pathlib.Path(__file__).resolve().parent.parent
WIKI = RAIZ / "wiki"
LINK = re.compile(r"\]\(([^)\s]+)\)")
TITULO = re.compile(r"^#{1,6}\s+(.*?)\s*#*\s*$")
CERCA = re.compile(r"^\s*(```|~~~)")
EXTERNO = ("http://", "https://", "mailto:")


def documentos():
    return sorted({*RAIZ.glob("*.md"), *(RAIZ / "docs").rglob("*.md"), *WIKI.rglob("*.md")})


def _fora_de_codigo(texto, sem_codigo_em_linha=True):
    """Linhas fora dos blocos de código; por padrão, também sem os trechos de código em linha."""
    dentro = False
    for linha in texto.splitlines():
        if CERCA.match(linha):
            dentro = not dentro
        elif not dentro:
            yield re.sub(r"`[^`]*`", "", linha) if sem_codigo_em_linha else linha


def ancoras(arquivo):
    """Âncoras dos títulos como o GitHub gera: minúsculas, sem pontuação (o texto em `código` fica), espaços viram hífens."""
    vistas, saida = {}, set()
    for linha in _fora_de_codigo(arquivo.read_text(encoding="utf-8"), sem_codigo_em_linha=False):
        achado = TITULO.match(linha)
        if achado:
            base = re.sub(r"[^\w\- ]", "", achado.group(1).lower()).replace(" ", "-")
            n = vistas.get(base, 0)
            saida.add(base if n == 0 else f"{base}-{n}")
            vistas[base] = n + 1
    return saida


def test_links_relativos_e_ancoras_existem():
    quebrados = []
    for arquivo in documentos():
        origem = arquivo.relative_to(RAIZ).as_posix()
        for linha in _fora_de_codigo(arquivo.read_text(encoding="utf-8")):
            for alvo in LINK.findall(linha):
                if alvo.startswith(EXTERNO):
                    continue
                caminho, _, ancora = alvo.partition("#")
                destino = (arquivo.parent / urllib.parse.unquote(caminho)).resolve() if caminho else arquivo
                if not destino.exists():
                    quebrados.append(f"{origem}: {alvo} (não existe)")
                elif ancora and destino.suffix == ".md" and urllib.parse.unquote(ancora) not in ancoras(destino):
                    quebrados.append(f"{origem}: {alvo} (âncora não encontrada)")
    assert not quebrados, "\n".join(quebrados)


def _paginas_da_wiki():
    return {p.relative_to(WIKI).as_posix() for p in WIKI.rglob("*.md") if p.name not in ("_Sidebar.md", "_Footer.md")}


def test_toda_pagina_da_wiki_esta_no_indice():
    no_indice = {p.relative_to(WIKI).as_posix() for p in navegacao.paginas()}
    assert _paginas_da_wiki() - no_indice == set(), "páginas fora do _Sidebar.md"
    assert no_indice - _paginas_da_wiki() == set(), "o _Sidebar.md cita páginas que não existem"


def test_cada_secao_lista_as_suas_paginas():
    faltando = []
    for secao in sorted(p for p in WIKI.iterdir() if (p / "README.md").is_file()):
        indice = (secao / "README.md").read_text(encoding="utf-8")
        faltando += [f"{secao.name}/README.md não lista {p.name}" for p in sorted(secao.glob("*.md"))
                     if p.name != "README.md" and f"]({p.name})" not in indice]
    assert not faltando, "\n".join(faltando)


def test_navegacao_da_wiki_em_dia():
    assert navegacao.atualiza(so_confere=True) == [], "rode python tools/gera_navegacao_wiki.py"


def test_navegacao_troca_o_bloco_sem_duplicar(tmp_path):
    (tmp_path / "secao").mkdir()
    (tmp_path / "README.md").write_text("# Início\n", encoding="utf-8")
    (tmp_path / "secao" / "pagina.md").write_text("# Página\n\nTexto.\n", encoding="utf-8")
    (tmp_path / "_Sidebar.md").write_text("[Início](README.md)\n- [Página](secao/pagina.md)\n", encoding="utf-8")
    (tmp_path / "_Footer.md").write_text("Rodapé de teste\n", encoding="utf-8")
    assert navegacao.atualiza(tmp_path) == ["README.md", "secao/pagina.md"]
    assert navegacao.atualiza(tmp_path) == []
    pagina = (tmp_path / "secao" / "pagina.md").read_text(encoding="utf-8")
    assert pagina.count(navegacao.ABRE) == 1 and "[← Início](../README.md)" in pagina and "Rodapé de teste" in pagina
