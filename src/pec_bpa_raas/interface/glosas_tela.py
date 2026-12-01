"""A aba Glosas: procurar o registro, abrir a ficha, guardar a correção. Sem HTTP, para testar.

Um registro é: um paciente da RAAS (com as ações), um atendimento do BPA-I ou uma linha do BPA-C.
Os valores do PEC ficam só na memória enquanto a tela está aberta; em disco vão apenas as correções.
"""
from pec_bpa_raas.bpa.__main__ import ajustes_da_unidade
from pec_bpa_raas.core import complementos, glosas
from pec_bpa_raas.core.config import ajustes_layout, carrega_config
from pec_bpa_raas.core.glosas import confere_valores, preenchido, texto
from pec_bpa_raas.core.layout import carrega_layout, monta_linha
from pec_bpa_raas.core.relatorio import MENSAGENS, Relatorio
from pec_bpa_raas.core.sigtap import carrega_sigtap
from pec_bpa_raas.core.texto import normaliza_texto, so_digitos
from pec_bpa_raas.interface import servico
from pec_bpa_raas.interface.ficha import SOMENTE_LEITURA, ValorInvalido, para_arquivo, para_tela

UF_POR_CODIGO = {"11": "RO", "12": "AC", "13": "AM", "14": "RR", "15": "PA", "16": "AP", "17": "TO", "21": "MA", "22": "PI",
                 "23": "CE", "24": "RN", "25": "PB", "26": "PE", "27": "AL", "28": "SE", "29": "BA", "31": "MG", "32": "ES",
                 "33": "RJ", "35": "SP", "41": "PR", "42": "SC", "43": "RS", "50": "MS", "51": "MT", "52": "GO", "53": "DF"}
TIPOS = {"raas": ("RAAS", "15"), "bpai": ("BPA-I", "03"), "bpac": ("BPA-C", "02")}
# Campos de CPF e de cartão SUS do paciente, nesta ordem.
DOCUMENTOS = {"RAAS": ("ras_cpfpct", "ras_cnspct"), "BPA-I": ("prd_cpf_pcnte", "prd_cnspac")}
# Conferências que olham mais de um campo: aparecem mesmo que o campo apontado não tenha sido o alterado.
CONFERENCIAS_CRUZADAS = {"DOIS_DOCUMENTOS", "SEM_DOCUMENTO", "CBO_INCOMPATIVEL", "CID_INCOMPATIVEL",
                         "PROCEDIMENTO_FORA_DA_TABELA", "ETNIA_OBRIGATORIA", "DROGA_INCOERENTE"}


def _prefixo(chave):
    return chave.split(":", 1)[0]


def _e_registro(chave, info):
    return info.get("tipo") in ("RAAS", "BPA-I", "BPA-C")


class Glosas:
    def __init__(self, processa=None):
        self._producao = {}  # (unidade, competência) -> {chave da linha: {"valores", "tipo", ...}}
        self._processa = processa or servico.processa

    def recebe(self, unidade, competencia, sistema, correcoes):
        """Guarda o que veio do PEC na última busca ou geração."""
        linhas = self._producao.setdefault((unidade, str(competencia)), {})
        prefixos = ("raas",) if sistema == "raas" else ("bpai", "bpac")
        for chave in [c for c in linhas if _prefixo(c) in prefixos]:
            del linhas[chave]
        linhas.update(correcoes.originais)

    def _linhas(self, unidade, competencia):
        servico.confere_pedido(unidade, competencia)
        chave = (unidade, str(competencia))
        if chave not in self._producao:
            self._processa(unidade, str(competencia), True, guarda=self)
        return self._producao.get(chave, {})

    def _guardadas(self, unidade, competencia):
        cfg = carrega_config(unidade)
        return cfg, glosas.carrega(cfg["cnes"], str(competencia))

    # ---------- como o registro aparece nas listas ----------
    def _valores(self, linhas, glosa, chave):
        """Valores do PEC com a correção guardada por cima."""
        valores = dict(linhas[chave]["valores"])
        for campo, troca in (glosa or {}).get("linhas", {}).get(chave, {}).items():
            valores[campo] = troca["novo"]
        return valores

    def _resumo(self, linhas, registro, glosa=None):
        tipo = TIPOS[_prefixo(registro)][0]
        if registro not in linhas:
            return {"id": registro, "tipo": tipo, "titulo": "Registro fora da produção", "detalhe": "remova ou refaça"}
        v = self._valores(linhas, glosa, registro)
        if tipo == "RAAS":
            acoes = sum(1 for i in linhas.values() if i.get("paciente") == registro)
            titulo, detalhe = texto(v["ras_nomepcnte"]), f"{acoes} {'ação' if acoes == 1 else 'ações'}"
        elif tipo == "BPA-I":
            titulo, detalhe = texto(v["prd_nmpac"]), f"atendimento de {para_tela('prd_dtaten', v['prd_dtaten'])[:5]}"
        else:
            titulo, detalhe = f"Folha {int(v['prd_flh']):03d}", f"linha {int(v['prd_seq']):02d} · {v['prd_pa']}"
        return {"id": registro, "tipo": tipo, "titulo": titulo, "detalhe": detalhe}

    def lista(self, unidade, competencia):
        servico.confere_pedido(unidade, competencia)
        _, guardadas = self._guardadas(unidade, competencia)
        if not guardadas:
            return {"glosas": []}
        linhas = self._linhas(unidade, competencia)
        return {"glosas": [{**self._resumo(linhas, r, g), "feito": bool(g.get("linhas") or g.get("documento"))}
                           for r, g in sorted(guardadas.items())]}

    def _combina(self, linhas, chave, info, termo, digitos):
        v = info["valores"]
        if digitos:
            campos = ("ras_cpfpct", "ras_cnspct", "prd_cpf_pcnte", "prd_cnspac", "prd_pa")
            if any(digitos in texto(v.get(c)) for c in campos):
                return True
            return any(digitos in texto(i["valores"].get("ras_acao")) for i in linhas.values() if i.get("paciente") == chave)
        nome = v.get("ras_nomepcnte") or v.get("prd_nmpac") or (f"BPA-C folha {int(v['prd_flh']):03d}" if info["tipo"] == "BPA-C" else "")
        return termo in normaliza_texto(nome)

    def procura(self, unidade, competencia, termo):
        linhas = self._linhas(unidade, competencia)
        limpo = normaliza_texto(termo or "").strip()
        digitos = so_digitos(limpo) if limpo and not any(c.isalpha() for c in limpo) else ""
        if len(digitos or limpo) < 3:
            return {"achados": []}
        achados = [self._resumo(linhas, c) for c, i in linhas.items() if _e_registro(c, i) and self._combina(linhas, c, i, limpo, digitos)]
        return {"achados": sorted(achados, key=lambda r: (r["titulo"], r["tipo"], r["detalhe"]))[:30]}

    # ---------- a ficha ----------
    def _chaves(self, linhas, registro):
        if registro not in linhas:
            raise servico.PedidoInvalido("Este registro não está na produção do mês. Busque os dados de novo ou remova a glosa.")
        tipo = TIPOS[_prefixo(registro)][0]
        if tipo == "RAAS":
            return {"v": registro, "acoes": [c for c, i in linhas.items() if i.get("paciente") == registro]}
        if tipo == "BPA-I":
            return {"v": registro}
        folha = linhas[registro]["valores"]["prd_flh"]
        mesmas = [c for c, i in linhas.items() if i.get("tipo") == "BPA-C" and i["valores"]["prd_flh"] == folha]
        return {"linhas": sorted(mesmas, key=lambda c: int(linhas[c]["valores"]["prd_seq"]))}

    def _fixos(self, cfg, competencia, sigtap, valores):
        procedimentos = {}
        for v in valores:
            codigo = texto(v.get("ras_acao") or v.get("prd_pa"))
            if codigo in sigtap:
                procedimentos[codigo] = sigtap[codigo].get("nome", "")
        return {"estabelecimento": cfg.get("nome_estabelecimento") or cfg.get("nome_exibicao") or "",
                "municipio": cfg.get("municipio_nome", ""), "municipio_ibge": str(cfg.get("municipio_ibge", "")),
                "uf": UF_POR_CODIGO.get(str(cfg["uf_ibge"]), ""), "mes": str(competencia)[4:], "ano": str(competencia)[:4],
                "profissional": "", "cids": {}, "procedimentos": procedimentos}

    def ficha(self, unidade, competencia, registro):
        linhas = self._linhas(unidade, competencia)
        cfg, guardadas = self._guardadas(unidade, competencia)
        glosa = guardadas.get(registro, {})
        chaves = self._chaves(linhas, registro)
        sigtap, _ = carrega_sigtap(int(competencia))
        todas = [chaves["v"]] + chaves.get("acoes", []) if "v" in chaves else chaves["linhas"]
        mostra = {c: self._valores(linhas, glosa, c) for c in todas}
        tela = {c: {campo: para_tela(campo, v) for campo, v in valores.items()} for c, valores in mostra.items()}
        dados = {}
        if "v" in chaves:
            dados["v"] = tela[chaves["v"]]
        if "acoes" in chaves:
            dados["acoes"] = [tela[c] for c in chaves["acoes"]]
        if "linhas" in chaves:
            dados["linhas"] = [tela[c] for c in chaves["linhas"]]
        corrigidos, desatualizados = [], []
        for chave, campos in glosa.get("linhas", {}).items():
            for campo, troca in campos.items():
                corrigidos.append([chave, campo])
                atual = texto(linhas.get(chave, {}).get("valores", {}).get(campo))
                if atual not in (troca["antes"], troca["novo"]):
                    desatualizados.append([chave, campo, para_tela(campo, atual)])
        info = linhas[registro]
        sem_documento = bool(info.get("pec_sem_documento"))
        if sem_documento:  # o número digitado aqui aparece marcado, como as outras correções
            corrigidos += [[registro, c] for c in DOCUMENTOS.get(info["tipo"], ()) if preenchido(mostra[registro].get(c))]
        return {**self._resumo(linhas, registro, glosa), "dados": dados, "chaves": chaves, "erro": glosa.get("erro", ""),
                "pec_sem_documento": sem_documento,
                "corrigidos": corrigidos, "desatualizados": desatualizados, "somente_leitura": sorted(SOMENTE_LEITURA),
                "glosada": chaves["linhas"].index(registro) if "linhas" in chaves else None,
                "fixos": self._fixos(cfg, competencia, sigtap, mostra.values())}

    # ---------- gravar ----------
    def salva(self, unidade, competencia, registro, erro, mudancas):
        """Guarda as mudanças. Recusa valor que o arquivo não aceitaria, sem gravar nada."""
        linhas = self._linhas(unidade, competencia)
        cfg, guardadas = self._guardadas(unidade, competencia)
        chaves = self._chaves(linhas, registro)
        permitidas = set(chaves.get("linhas", [])) | set(chaves.get("acoes", [])) | ({chaves["v"]} if "v" in chaves else set())
        glosa = guardadas.get(registro) or {"tipo": TIPOS[_prefixo(registro)][0], "erro": "", "linhas": {}}
        novas = {c: dict(campos) for c, campos in glosa["linhas"].items()}
        tocadas = {}
        for m in mudancas:
            chave, campo = m.get("chave"), m.get("campo")
            if chave not in permitidas or campo not in linhas[chave]["valores"] or campo in SOMENTE_LEITURA:
                raise servico.PedidoInvalido("Campo que não pode ser alterado")
            original = texto(linhas[chave]["valores"][campo])
            try:
                novo = para_arquivo(campo, m.get("valor"), original)
            except ValorInvalido as e:
                raise servico.PedidoInvalido(f"{servico.NOMES_CAMPOS.get(campo, campo)}: {e}") from None
            self._troca(novas, chave, campo, novo, original)
            tocadas.setdefault(chave, set()).add(campo)
        if "ras_dest_paciente" in tocadas.get(registro, ()):
            self._destino(cfg, linhas[registro]["valores"], novas, registro, tocadas[registro])
        numero = self._separa_documento(linhas[registro], novas, tocadas, registro)
        if tocadas:
            self._confere(cfg, competencia, linhas, novas, tocadas)
        guardada = {"tipo": glosa["tipo"], "erro": str(erro or "")[:500], "linhas": {c: v for c, v in novas.items() if v}}
        if glosa.get("documento"):
            guardada["documento"] = glosa["documento"]
        if numero is not None:
            self._guarda_documento(cfg["cnes"], linhas[registro]["co_cidadao"], numero, guardada)
        guardadas[registro] = guardada
        glosas.grava(cfg["cnes"], str(competencia), guardadas)
        return {"salvo": True}

    @staticmethod
    def _separa_documento(info, novas, tocadas, registro):
        """Documento de quem não tem nenhum no PEC vale para todos os meses: não é correção só deste mês.

        Devolve o número digitado, "" para apagar o que havia, ou None se não há o que guardar à parte.
        """
        campos = DOCUMENTOS.get(info["tipo"], ())
        if not info.get("pec_sem_documento") or not tocadas.get(registro, set()) & set(campos):
            return None
        valores = [novas.get(registro, {}).get(c, {}).get("novo", texto(info["valores"].get(c))) for c in campos]
        for campo in campos:
            novas.get(registro, {}).pop(campo, None)
            tocadas[registro].discard(campo)
        cheios = [(tipo, v) for tipo, v in zip(("cpf", "cns"), valores, strict=True) if preenchido(v)]
        if len(cheios) > 1:
            raise servico.PedidoInvalido("Preencha CPF ou cartão SUS, nunca os dois")
        if not cheios:
            return ""
        tipo, numero = cheios[0]
        if complementos.tipo_do_numero(numero) != tipo:
            nome = "CPF" if tipo == "cpf" else "Cartão SUS"
            raise servico.PedidoInvalido(f"{nome}: número inválido, confira os dígitos")
        return numero

    def _guarda_documento(self, cnes, co_cidadao, numero, guardada):
        if numero:
            complementos.salva(cnes, co_cidadao, numero)
            guardada["documento"] = co_cidadao
        else:
            complementos.remove(cnes, co_cidadao)
            guardada.pop("documento", None)
        self._producao.clear()  # vale para todos os meses: o que estava na memória ficou velho

    @staticmethod
    def _troca(novas, chave, campo, novo, original):
        """Voltar ao valor do PEC desfaz a correção do campo."""
        if novo == original:
            novas.get(chave, {}).pop(campo, None)
        else:
            novas.setdefault(chave, {})[campo] = {"novo": novo, "antes": original}

    def _destino(self, cfg, originais, novas, chave, tocados):
        """Destino da RAAS muda junto o motivo de saída e a data de conclusão."""
        def atual(campo):
            return novas.get(chave, {}).get(campo, {}).get("novo", texto(originais.get(campo)))

        destino = atual("ras_dest_paciente") or "00"
        if "ras_motsaida" not in tocados:
            motivo = cfg["raas"]["motivo_saida_por_destino"].get(destino)
            if motivo is None:
                raise servico.PedidoInvalido("Informe também o motivo de saída (quadro no fim da ficha)")
            self._troca(novas, chave, "ras_motsaida", motivo, texto(originais.get("ras_motsaida")))
        if destino == "00":
            self._troca(novas, chave, "ras_dtobitoalta", "", texto(originais.get("ras_dtobitoalta")))
        elif not atual("ras_dtobitoalta"):
            raise servico.PedidoInvalido("Informe a data de conclusão")

    def _confere(self, cfg, competencia, linhas, novas, tocadas):
        sigtap, _ = carrega_sigtap(int(competencia))
        layouts = {"raas": carrega_layout("raas", ajustes_layout(cfg, "raas")), "bpa": carrega_layout("bpa", ajustes_da_unidade(cfg))}
        rel = Relatorio()
        corrigidos = set()
        for chave in tocadas:
            campos = set(novas.get(chave, {}))
            if not campos:
                continue
            corrigidos |= campos
            valores = {**linhas[chave]["valores"], **{c: t["novo"] for c, t in novas[chave].items()}}
            tipo = linhas[chave]["tipo"]
            layout = layouts["raas"] if tipo.startswith("RAAS") else layouts["bpa"]
            linha = "16" if tipo == "RAAS-ACAO" else TIPOS[_prefixo(chave)][1]
            monta_linha(layout[linha], valores, "ficha", rel)
            confere_valores(valores, campos, sigtap, "ficha", rel)
        problemas = {f"{servico.NOMES_CAMPOS.get(o[2], o[2])}: {MENSAGENS.get(o[3], o[3])}"
                     for o in rel.erros if o[2] in corrigidos or o[3] in CONFERENCIAS_CRUZADAS}
        if problemas:
            raise servico.PedidoInvalido(". ".join(sorted(problemas)))

    def remove(self, unidade, competencia, registro):
        servico.confere_pedido(unidade, competencia)
        cfg, guardadas = self._guardadas(unidade, competencia)
        removida = guardadas.pop(registro, None)
        if removida is not None:
            if removida.get("documento"):
                complementos.remove(cfg["cnes"], removida["documento"])
                self._producao.clear()
            glosas.grava(cfg["cnes"], str(competencia), guardadas)
        return {"removido": True}
