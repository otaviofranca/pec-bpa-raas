"""Janela para quem não usa o terminal: python -m interface.

Só chama os mesmos comandos de RAAS, BPA e CNES e mostra o que eles relatam.
"""
import datetime as dt
import os
import queue
import subprocess
import threading
import time
import tkinter as tk
from tkinter import messagebox, ttk

from core import complementos
from core.config import ErroConfig
from interface import acoes

COLUNAS = (("sistema", "Sistema", 60), ("nivel", "Nível", 60), ("registro", "Registro", 130), ("campo", "Campo", 120),
           ("mensagem", "O que aconteceu", 480))
COLUNAS_DOCUMENTO = (("nome", "Nome", 240), ("paciente", "ID", 60), ("data", "Atendimento", 85), ("procedimento", "Procedimento", 95),
                     ("cbo", "CBO", 60), ("situacao", "Situação", 70))
AJUDA_DOCUMENTO = ("Pacientes sem CNS e sem CPF no PEC. O nome aparece só nesta tela e não é gravado: confira se o documento "
                   "é da pessoa certa. Se o PEC for corrigido depois, vale o número do PEC.")
SEM_CONSOLE = getattr(subprocess, "CREATE_NO_WINDOW", 0)


class Documentos:
    """Digitação do CNS ou CPF que falta. O número salvo nunca volta a aparecer na tela."""

    def __init__(self, pai, cnes, linhas, ao_fechar, pasta=complementos.PASTA):
        self.cnes, self.pasta, self.ao_fechar, self.alterou = cnes, pasta, ao_fechar, False
        self.jan = tk.Toplevel(pai)
        self.jan.title("Completar CNS ou CPF")
        self.jan.geometry("680x380")
        self.jan.transient(pai)
        self.jan.protocol("WM_DELETE_WINDOW", self.fecha)
        ttk.Label(self.jan, text=AJUDA_DOCUMENTO, wraplength=650).pack(anchor="w", padx=10, pady=(10, 6))
        self._tabela(linhas)
        self._rodape()

    def _tabela(self, linhas):
        self.tabela = ttk.Treeview(self.jan, columns=[c[0] for c in COLUNAS_DOCUMENTO], show="headings", selectmode="browse")
        for nome, titulo, largura in COLUNAS_DOCUMENTO:
            self.tabela.heading(nome, text=titulo)
            self.tabela.column(nome, width=largura, anchor="w")
        for linha in linhas:
            self.tabela.insert("", "end", iid=linha["paciente"], values=[linha[c[0]] for c in COLUNAS_DOCUMENTO])
        self.tabela.pack(fill="both", expand=True, padx=10)
        self.tabela.selection_set(self.tabela.get_children()[0])

    def _rodape(self):
        quadro = ttk.Frame(self.jan, padding=10)
        quadro.pack(fill="x")
        self.numero = tk.StringVar()
        ttk.Label(quadro, text="CNS (15 dígitos) ou CPF (11)").pack(side="left", padx=(0, 8))
        ttk.Entry(quadro, textvariable=self.numero, width=20).pack(side="left", padx=(0, 8))
        for texto, funcao in (("Salvar", self.salvar), ("Remover", self.remover), ("Fechar", self.fecha)):
            ttk.Button(quadro, text=texto, command=funcao, width=9).pack(side="left", padx=(0, 6))

    def _selecionado(self):
        selecao = self.tabela.selection()
        return selecao[0] if selecao else None

    def salvar(self):
        paciente = self._selecionado()
        if paciente is None:
            messagebox.showwarning("Paciente", "Selecione o paciente na lista.", parent=self.jan)
            return
        if complementos.salva(self.cnes, paciente, self.numero.get(), self.pasta) is None:
            messagebox.showerror("Número inválido", "Confira os dígitos do CNS (15) ou do CPF (11).", parent=self.jan)
            return
        self.tabela.set(paciente, "situacao", acoes.SITUACAO_DIGITADO)
        self.numero.set("")
        self.alterou = True

    def remover(self):
        paciente = self._selecionado()
        if paciente is None or self.tabela.set(paciente, "situacao") != acoes.SITUACAO_DIGITADO:
            return
        complementos.remove(self.cnes, paciente, self.pasta)
        self.alterou = True
        if self.tabela.set(paciente, "data"):
            self.tabela.set(paciente, "situacao", acoes.SITUACAO_FALTA)
        else:
            self.tabela.delete(paciente)

    def fecha(self):
        self.jan.destroy()
        self.ao_fechar(self.alterou)


class Janela:
    def __init__(self, raiz):
        self.raiz, self.fila, self.ocupada = raiz, queue.Queue(), False
        self.inicio, self.sistemas_rodados = 0, ()
        raiz.title("Exportação PEC para BPA e RAAS")
        raiz.geometry("920x640")
        raiz.minsize(760, 520)
        self._formulario()
        self._botoes()
        self._resultado()
        self.raiz.after(100, self._verifica_fila)

    def _formulario(self):
        quadro = ttk.LabelFrame(self.raiz, text="O que enviar", padding=10)
        quadro.pack(fill="x", padx=10, pady=(10, 5))
        unidades = acoes.lista_unidades()
        padrao = "caps_ad" if "caps_ad" in unidades else (unidades[0] if unidades else "")
        ano, mes = acoes.competencia_anterior(dt.date.today())
        self.unidade, self.mes, self.ano = tk.StringVar(value=padrao), tk.StringVar(value=mes), tk.StringVar(value=str(ano))
        self.raas, self.bpa = tk.BooleanVar(value=True), tk.BooleanVar(value=True)
        anos = [str(ano + 1 - i) for i in range(6)]
        for coluna, (rotulo, variavel, valores, largura) in enumerate((
                ("Unidade", self.unidade, unidades, 18), ("Mês", self.mes, acoes.NOMES_MESES, 12), ("Ano", self.ano, anos, 7))):
            ttk.Label(quadro, text=rotulo).grid(row=0, column=coluna, sticky="w", padx=(0, 16))
            caixa = ttk.Combobox(quadro, textvariable=variavel, values=valores, state="readonly", width=largura)
            caixa.grid(row=1, column=coluna, sticky="w", padx=(0, 16))
        ttk.Label(quadro, text="Arquivos").grid(row=0, column=3, columnspan=2, sticky="w")
        ttk.Checkbutton(quadro, text="RAAS", variable=self.raas).grid(row=1, column=3, sticky="w", padx=(0, 10))
        ttk.Checkbutton(quadro, text="BPA", variable=self.bpa).grid(row=1, column=4, sticky="w")

    def _botoes(self):
        quadro = ttk.Frame(self.raiz, padding=(10, 5))
        quadro.pack(fill="x")
        self.botoes = []
        for texto, funcao in (("Atualizar CNES", self.atualizar_cnes), ("Validar", self.validar),
                              ("Completar CNS/CPF", self.completar_documentos), ("Gerar arquivos", self.gerar),
                              ("Abrir pasta", self.abrir_pasta)):
            botao = ttk.Button(quadro, text=texto, command=funcao, width=18)
            botao.pack(side="left", padx=(0, 8))
            self.botoes.append(botao)
        self.barra = ttk.Progressbar(quadro, mode="determinate", length=160)
        self.barra.pack(side="right")

    def _resultado(self):
        self.situacao = tk.StringVar(value="Escolha a unidade e o mês. Comece por Validar.")
        ttk.Label(self.raiz, textvariable=self.situacao, font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=10, pady=(4, 2))
        self.registro = tk.Text(self.raiz, height=7, state="disabled", wrap="word", font=("Consolas", 9))
        self.registro.pack(fill="x", padx=10, pady=(0, 6))
        quadro = ttk.Frame(self.raiz)
        quadro.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.tabela = ttk.Treeview(quadro, columns=[c[0] for c in COLUNAS], show="headings")
        for nome, titulo, largura in COLUNAS:
            self.tabela.heading(nome, text=titulo)
            self.tabela.column(nome, width=largura, anchor="w", stretch=nome == "mensagem")
        self.tabela.tag_configure("ERRO", foreground="#b00020")
        rolagem = ttk.Scrollbar(quadro, orient="vertical", command=self.tabela.yview)
        self.tabela.configure(yscrollcommand=rolagem.set)
        self.tabela.pack(side="left", fill="both", expand=True)
        rolagem.pack(side="right", fill="y")

    def _competencia(self):
        return acoes.monta_competencia(self.ano.get(), self.mes.get())

    def _sistemas(self):
        return tuple(s for s, marcado in zip(acoes.SISTEMAS, (self.raas.get(), self.bpa.get())) if marcado)

    def _pode_rodar(self, exige_sistema=True):
        if self.ocupada:
            return False
        if not self.unidade.get():
            messagebox.showwarning("Unidade", "Não há unidade configurada na pasta config.")
            return False
        if exige_sistema and not self._sistemas():
            messagebox.showwarning("Arquivos", "Marque RAAS, BPA ou os dois.")
            return False
        return True

    def validar(self):
        if self._pode_rodar():
            self._roda_sistemas(True, "Validando")

    def gerar(self):
        if not self._pode_rodar():
            return
        existentes = acoes.arquivos_gerados(acoes.pasta_saida(self.unidade.get(), self._competencia()))
        if existentes and not messagebox.askyesno("Substituir arquivos", f"Já existem: {', '.join(existentes)}.\nGerar de novo?"):
            return
        self._roda_sistemas(False, "Gerando")

    def atualizar_cnes(self):
        if self._pode_rodar(exige_sistema=False) and messagebox.askokcancel(
                "Atualizar CNES", "A busca leva de 13 a 22 minutos quando há base nova. Precisa de internet. Continuar?"):
            self.sistemas_rodados = ()
            self._inicia([acoes.comando_cnes(self.unidade.get(), self._competencia())], "Atualizando o CNES")

    def completar_documentos(self):
        if not self._pode_rodar(exige_sistema=False):
            return
        try:
            cnes = acoes.cnes_da_unidade(self.unidade.get())
        except ErroConfig as e:
            messagebox.showerror("Configuração", str(e))
            return
        pasta = acoes.pasta_saida(self.unidade.get(), self._competencia())
        linhas = acoes.pendencias_documento(pasta, acoes.SISTEMAS, complementos.carrega(cnes))
        if linhas:
            nomes = acoes.nomes_dos_pacientes(l["paciente"] for l in linhas)
            Documentos(self.raiz, cnes, acoes.inclui_nomes(linhas, nomes), self._apos_documentos)
        else:
            messagebox.showinfo("CNS e CPF", "Nenhum paciente sem CNS e sem CPF neste mês. Clique em Validar para atualizar a lista.")

    def _apos_documentos(self, alterou):
        if alterou:
            self.situacao.set("Documentos salvos. Clique em Validar de novo.")

    def abrir_pasta(self):
        pasta = acoes.pasta_saida(self.unidade.get(), self._competencia())
        if pasta.is_dir():
            os.startfile(pasta)
        else:
            messagebox.showinfo("Pasta", "Ainda não há resultados para este mês.")

    def _roda_sistemas(self, validar_apenas, rotulo):
        unidade, competencia = self.unidade.get(), self._competencia()
        self.sistemas_rodados = self._sistemas()
        self._inicia([acoes.comando_sistema(s, unidade, competencia, validar_apenas) for s in self.sistemas_rodados], rotulo)

    def _inicia(self, comandos, rotulo):
        self.ocupada, self.inicio = True, time.time() - 2
        self.situacao.set(f"{rotulo}... aguarde.")
        self._limpa()
        for botao in self.botoes:
            botao.state(["disabled"])
        self.barra.configure(mode="indeterminate")
        self.barra.start(12)
        threading.Thread(target=self._trabalha, args=(comandos,), daemon=True).start()

    def _trabalha(self, comandos):
        ambiente, codigos = {**os.environ, "PYTHONIOENCODING": "utf-8"}, []
        for comando in comandos:
            filtro = acoes.FiltroSaida()
            processo = subprocess.Popen(comando, cwd=acoes.RAIZ, env=ambiente, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                        encoding="utf-8", errors="replace", creationflags=SEM_CONSOLE)
            for linha in processo.stdout:
                texto = filtro.linha(linha.rstrip())
                if texto:
                    self.fila.put(("registro", texto))
            codigos.append(processo.wait())
        self.fila.put(("fim", codigos))

    def _verifica_fila(self):
        try:
            while True:
                tipo, conteudo = self.fila.get_nowait()
                if tipo == "registro":
                    self._escreve(conteudo)
                else:
                    self._conclui(conteudo)
        except queue.Empty:
            pass
        self.raiz.after(100, self._verifica_fila)

    def _escreve(self, texto):
        self.registro.configure(state="normal")
        self.registro.insert("end", texto + "\n")
        self.registro.see("end")
        self.registro.configure(state="disabled")

    def _limpa(self):
        self.registro.configure(state="normal")
        self.registro.delete("1.0", "end")
        self.registro.configure(state="disabled")
        self.tabela.delete(*self.tabela.get_children())

    def _conclui(self, codigos):
        self.ocupada = False
        self.barra.stop()
        self.barra.configure(mode="determinate", value=0)
        for botao in self.botoes:
            botao.state(["!disabled"])
        pasta = acoes.pasta_saida(self.unidade.get(), self._competencia())
        ocorrencias = acoes.le_relatorios(pasta, self.sistemas_rodados, self.inicio)
        for o in ocorrencias:
            self.tabela.insert("", "end", values=[o[c[0]] for c in COLUNAS], tags=(o["nivel"],))
        erros = sum(o["nivel"] == "ERRO" for o in ocorrencias)
        novos = acoes.relatorios_novos(pasta, self.sistemas_rodados, self.inicio)
        self.situacao.set(acoes.situacao_final(self.sistemas_rodados, novos, codigos, erros, len(ocorrencias) - erros))


def main():
    raiz = tk.Tk()
    Janela(raiz)
    raiz.mainloop()


if __name__ == "__main__":
    main()
