#!/usr/bin/env python3
"""Gera o rodapé de navegação das páginas da wiki a partir de wiki/_Sidebar.md.

Cada página termina com um bloco entre marcadores, com links para a página anterior, o início, o índice
e a próxima, na ordem do _Sidebar.md, e o texto comum de wiki/_Footer.md. O bloco não se edita à mão:
depois de criar, renomear ou mudar o título de uma página, rode este script.

Uso:
    python tools/gera_navegacao_wiki.py            # atualiza os rodapés
    python tools/gera_navegacao_wiki.py --confere  # só confere; sai com 1 se algum estiver desatualizado
"""
import argparse
import os
import pathlib
import re
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
WIKI = RAIZ / "wiki"
ABRE = "<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->"
FECHA = "<!-- fim da navegação -->"
BLOCO = re.compile(re.escape(ABRE) + r".*?" + re.escape(FECHA), re.DOTALL)
LINK = re.compile(r"\]\(([^)#\s]+\.md)\)")
TITULO = re.compile(r"^# (.+)$", re.MULTILINE)


def paginas(wiki=WIKI):
    """Páginas na ordem de leitura: o início e depois as do índice, sem repetir."""
    ordem = ["README.md"]
    for alvo in LINK.findall((wiki / "_Sidebar.md").read_text(encoding="utf-8")):
        if alvo not in ordem:
            ordem.append(alvo)
    return [wiki / alvo for alvo in ordem]


def titulo(pagina):
    achado = TITULO.search(pagina.read_text(encoding="utf-8"))
    return achado.group(1).strip() if achado else pagina.stem


def _relativo(de, para):
    return pathlib.PurePath(os.path.relpath(para, de.parent)).as_posix()


def rodape(pagina, anterior, proxima, wiki=WIKI):
    partes = [f"[← {titulo(anterior)}]({_relativo(pagina, anterior)})"] if anterior else []
    partes += [f"[Início]({_relativo(pagina, wiki / 'README.md')})", f"[Índice]({_relativo(pagina, wiki / '_Sidebar.md')})"]
    partes += [f"[{titulo(proxima)} →]({_relativo(pagina, proxima)})"] if proxima else []
    comum = (wiki / "_Footer.md").read_text(encoding="utf-8").strip()
    return "\n".join([ABRE, "", "---", "", " · ".join(partes), "", f"<sub>{comum}</sub>", FECHA])


def com_rodape(texto, bloco):
    """Troca o bloco que já existe ou acrescenta no fim da página."""
    if BLOCO.search(texto):
        return BLOCO.sub(lambda _: bloco, texto)
    return texto.rstrip("\n") + "\n\n" + bloco + "\n"


def atualiza(wiki=WIKI, so_confere=False):
    """Devolve as páginas cujo rodapé estava desatualizado; grava o novo, salvo em só conferência."""
    ordem = paginas(wiki)
    desatualizadas = []
    for i, pagina in enumerate(ordem):
        anterior = ordem[i - 1] if i > 0 else None
        proxima = ordem[i + 1] if i + 1 < len(ordem) else None
        texto = pagina.read_text(encoding="utf-8")
        novo = com_rodape(texto, rodape(pagina, anterior, proxima, wiki))
        if novo != texto:
            desatualizadas.append(pagina.relative_to(wiki).as_posix())
            if not so_confere:
                pagina.write_text(novo, encoding="utf-8", newline="\n")
    return desatualizadas


def main(argv=None):
    ap = argparse.ArgumentParser(description="Gera o rodapé de navegação da wiki a partir de wiki/_Sidebar.md")
    ap.add_argument("--confere", action="store_true", help="só confere; sai com 1 se algum rodapé estiver desatualizado")
    args = ap.parse_args(argv)
    desatualizadas = atualiza(so_confere=args.confere)
    if args.confere and desatualizadas:
        print(f"Navegação da wiki desatualizada em {len(desatualizadas)} página(s); rode python tools/gera_navegacao_wiki.py:",
              file=sys.stderr)
        for pagina in desatualizadas:
            print(f"  {pagina}", file=sys.stderr)
        return 1
    situacao = "desatualizada(s)" if args.confere else "atualizada(s)"
    print(f"Navegação da wiki: {len(paginas())} páginas, {len(desatualizadas)} {situacao}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
