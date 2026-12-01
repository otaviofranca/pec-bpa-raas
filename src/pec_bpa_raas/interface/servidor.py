"""Tela do sistema: python -m pec_bpa_raas tela (o mesmo que "Abrir sistema.bat"). Roda só neste computador.

Proteções: o servidor escuta apenas em 127.0.0.1, em porta sorteada; toda chamada de dados exige
a senha sorteada a cada abertura; o endereço do pedido é conferido; nada é registrado em log e o
navegador é instruído a não guardar as respostas. Fecha sozinho quando a janela é fechada.
Detalhes e riscos aceitos em SECURITY.md.
"""
import argparse
import json
import os
import secrets
import subprocess
import threading
import time
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from pec_bpa_raas import caminhos
from pec_bpa_raas.core.config import ErroConfig
from pec_bpa_raas.interface import servico
from pec_bpa_raas.interface.glosas_tela import Glosas

PASTA_WEB = caminhos.PASTA_WEB
ESTATICOS = {"/app.js": ("app.js", "text/javascript; charset=utf-8"), "/glosas.js": ("glosas.js", "text/javascript; charset=utf-8"),
             "/estilo.css": ("estilo.css", "text/css; charset=utf-8"), "/logo_fms.png": ("logo_fms.png", "image/png")}
SEM_SINAL_SEGUNDOS = 180  # o navegador atrasa temporizadores de janela minimizada
SEM_CONSOLE = getattr(subprocess, "CREATE_NO_WINDOW", 0)
NAVEGADORES = (r"%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe", r"%ProgramFiles%\Microsoft\Edge\Application\msedge.exe",
               r"%ProgramFiles%\Google\Chrome\Application\chrome.exe")


class Aplicacao:
    def __init__(self, senha=None):
        self.senha = senha or secrets.token_urlsafe(24)
        self.trabalho = threading.Lock()  # uma busca ou geração por vez
        self.ultimo_sinal = time.monotonic()
        self.cnes = None  # processo da atualização do CNES
        self.cnes_mensagem = ""
        self.glosas = Glosas()

    def ocupada(self):
        return self.trabalho.locked() or (self.cnes is not None and self.cnes.poll() is None)

    def inicia_cnes(self, unidade, competencia):
        servico.confere_pedido(unidade, competencia)
        if self.cnes is not None and self.cnes.poll() is None:
            return
        self.cnes_mensagem = "Atualizando a base do CNES (13 a 22 minutos quando há base nova)..."
        self.cnes = subprocess.Popen(servico.comando_cnes(unidade, competencia), cwd=caminhos.RAIZ, stdout=subprocess.DEVNULL,
                                     stderr=subprocess.DEVNULL, creationflags=SEM_CONSOLE)

    def situacao_cnes(self):
        if self.cnes is None:
            return {"rodando": False, "mensagem": ""}
        codigo = self.cnes.poll()
        if codigo is None:
            return {"rodando": True, "mensagem": self.cnes_mensagem}
        return {"rodando": False, "mensagem": "Base do CNES atualizada." if codigo == 0 else "Não foi possível atualizar a base do CNES."}


def cria_tratador(app):
    class Tratador(BaseHTTPRequestHandler):
        def log_message(self, *args):  # LGPD: nenhum registro de pedidos
            pass

        def _responde(self, codigo, corpo, tipo="application/json; charset=utf-8"):
            if not isinstance(corpo, bytes):
                corpo = json.dumps(corpo, ensure_ascii=False).encode("utf-8")
            self.send_response(codigo)
            for nome, valor in (("Content-Type", tipo), ("Content-Length", str(len(corpo))), ("Cache-Control", "no-store"),
                                ("X-Content-Type-Options", "nosniff"), ("Referrer-Policy", "no-referrer"),
                                ("Content-Security-Policy", "default-src 'self'; style-src 'self' 'unsafe-inline'")):
                self.send_header(nome, valor)
            self.end_headers()
            self.wfile.write(corpo)

        def _local(self):
            """Recusa pedido feito por outro nome de endereço (proteção contra sites que apontem para este computador)."""
            return self.headers.get("Host") == f"127.0.0.1:{self.server.server_address[1]}"

        def _autorizado(self):
            return secrets.compare_digest(self.headers.get("X-Senha", "").encode(), app.senha.encode())

        def _trata(self, funcao):
            try:
                self._responde(200, funcao())
            except (servico.PedidoInvalido, ErroConfig) as e:
                self._responde(400, {"erro": str(e)})
            except Exception:  # noqa: BLE001 - o texto pode trazer dado de paciente
                self._responde(500, {"erro": servico.AVISO_FALHA})

        def do_GET(self):
            endereco = urllib.parse.urlsplit(self.path)
            consulta = dict(urllib.parse.parse_qsl(endereco.query))
            if not self._local():
                return self._responde(403, {"erro": "Acesso recusado"})
            if endereco.path in ESTATICOS:  # arquivos da tela, sem nenhum dado
                nome, tipo = ESTATICOS[endereco.path]
                return self._responde(200, (PASTA_WEB / nome).read_bytes(), tipo)
            if endereco.path == "/":
                if not secrets.compare_digest(consulta.get("s", "").encode(), app.senha.encode()):
                    return self._responde(403, {"erro": "Abra o sistema pelo atalho"})
                return self._responde(200, (PASTA_WEB / "index.html").read_bytes(), "text/html; charset=utf-8")
            if not self._autorizado():
                return self._responde(403, {"erro": "Acesso recusado"})
            app.ultimo_sinal = time.monotonic()
            if endereco.path == "/api/inicio":
                return self._trata(servico.inicio)
            if endereco.path == "/api/estado":
                return self._trata(lambda: servico.estado(consulta.get("unidade"), consulta.get("competencia", "")))
            if endereco.path == "/api/cnes":
                return self._trata(app.situacao_cnes)
            return self._responde(404, {"erro": "Não encontrado"})

        def do_POST(self):
            if not self._local() or not self._autorizado():
                return self._responde(403, {"erro": "Acesso recusado"})
            app.ultimo_sinal = time.monotonic()
            tamanho = int(self.headers.get("Content-Length") or 0)
            if tamanho > 100_000:
                return self._responde(413, {"erro": "Pedido grande demais"})
            try:
                pedido = json.loads(self.rfile.read(tamanho) or b"{}")
            except ValueError:
                return self._responde(400, {"erro": "Pedido inválido"})
            unidade, competencia = pedido.get("unidade"), str(pedido.get("competencia", ""))
            if self.path in ("/api/buscar", "/api/gerar"):
                return self._processa(unidade, competencia, validar_apenas=self.path == "/api/buscar")
            if self.path == "/api/abrir-pasta":
                return self._trata(lambda: abre_pasta(unidade, competencia))
            if self.path == "/api/cnes":
                return self._trata(lambda: app.inicia_cnes(unidade, competencia) or app.situacao_cnes())
            glosas, registro = app.glosas, str(pedido.get("id", ""))
            chamadas = {
                "/api/glosas": lambda: glosas.lista(unidade, competencia),
                "/api/procurar": lambda: glosas.procura(unidade, competencia, str(pedido.get("termo", ""))),
                "/api/ficha": lambda: glosas.ficha(unidade, competencia, registro),
                "/api/salvar": lambda: glosas.salva(unidade, competencia, registro, pedido.get("erro"), pedido.get("mudancas") or []),
                "/api/remover": lambda: glosas.remove(unidade, competencia, registro),
            }
            if self.path in chamadas:
                return self._um_por_vez(chamadas[self.path], espera=True)
            return self._responde(404, {"erro": "Não encontrado"})

        def _um_por_vez(self, funcao, espera=False):
            """Busca, geração e correção não rodam ao mesmo tempo."""
            if not app.trabalho.acquire(blocking=espera, timeout=120 if espera else -1):
                return self._responde(409, {"erro": "Aguarde: já há uma busca ou geração em andamento."})
            try:
                return self._trata(funcao)
            finally:
                app.ultimo_sinal = time.monotonic()
                app.trabalho.release()

        def _processa(self, unidade, competencia, validar_apenas):
            return self._um_por_vez(lambda: servico.processa(unidade, competencia, validar_apenas, guarda=app.glosas))

    return Tratador


def abre_pasta(unidade, competencia):
    servico.confere_pedido(unidade, competencia)
    pasta = caminhos.pasta_saida(unidade, competencia)
    if not pasta.is_dir():
        return {"aberta": False}
    os.startfile(pasta)  # só existe no Windows
    return {"aberta": True}


class Servidor(ThreadingHTTPServer):
    daemon_threads = True

    def handle_error(self, request, client_address):  # sem rastreamentos, que poderiam trazer dados
        pass


def cria_servidor(app):
    return Servidor(("127.0.0.1", 0), cria_tratador(app))


def endereco(servidor, app):
    return f"http://127.0.0.1:{servidor.server_address[1]}/?s={app.senha}"


def abre_janela(url):
    """Em janela própria, sem barra de endereço; sem Edge ou Chrome, no navegador padrão."""
    for caminho in map(os.path.expandvars, NAVEGADORES):
        if os.path.isfile(caminho):
            subprocess.Popen([caminho, f"--app={url}", "--window-size=1280,900"])
            return
    webbrowser.open(url)


def vigia(servidor, app):
    while True:
        time.sleep(5)
        if not app.ocupada() and time.monotonic() - app.ultimo_sinal > SEM_SINAL_SEGUNDOS:
            servidor.shutdown()
            return


def main(argv=None, prog=None):
    ap = argparse.ArgumentParser(prog=prog, description="Abre a tela do sistema, só neste computador")
    ap.add_argument("--sem-janela", action="store_true", help="só mostra o endereço, para testes")
    args = ap.parse_args(argv)
    app = Aplicacao()
    servidor = cria_servidor(app)
    if args.sem_janela:
        print(endereco(servidor, app), flush=True)
    else:
        abre_janela(endereco(servidor, app))
        threading.Thread(target=vigia, args=(servidor, app), daemon=True).start()
    try:
        servidor.serve_forever()
    finally:
        servidor.server_close()


if __name__ == "__main__":
    main()
