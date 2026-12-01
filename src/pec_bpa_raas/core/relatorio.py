"""Relatório de erros e avisos, sem dados pessoais.

A interface só aceita identificador técnico, nome do campo e código da
ocorrência. Por isso nenhum valor de paciente chega ao relatório ou ao log.
"""
import collections
import pathlib
import re

MENSAGENS = {
    "CAMPO_OBRIGATORIO": "Campo obrigatório vazio",
    "FORMATO_INVALIDO": "Formato inválido para o campo",
    "TAMANHO_EXCEDIDO": "Valor maior que o tamanho do campo",
    "FORA_DO_DOMINIO": "Valor fora dos códigos aceitos pelo layout",
    "TEXTO_TRUNCADO": "Texto cortado no tamanho do campo",
    "CAMPO_DESCONHECIDO": "Valor informado para campo inexistente no layout",
    "CNES_SEM_BASE": "Sem base do CNES salva até esta competência: use Atualizar base do CNES (ou python -m pec_bpa_raas cnes)",
    "CNES_PROFISSIONAL_AUSENTE": "Profissional da ação não consta na unidade na base do CNES",
    "CNES_CBO_DIFERENTE": "CBO da ação diferente do registrado para o profissional no CNES",
    "CNES_SERVICO_AUSENTE": "Unidade sem o serviço e a classificação exigidos pelo procedimento no CNES",
    "SIGTAP_SEM_ACESSO": "Sem acesso ao DATASUS: usada a tabela SIGTAP já salva",
    "SEXO_INCOMPATIVEL": "Sexo do paciente não permitido para o procedimento no SIGTAP",
    "IDADE_INCOMPATIVEL": "Idade do paciente fora da faixa do procedimento no SIGTAP",
    "CID_INCOMPATIVEL": "CID não aceito para o procedimento no SIGTAP",
    "QUANTIDADE_ACIMA_DO_MAXIMO": "Quantidade no mês acima do máximo do SIGTAP: o excedente pode ser glosado",
    "BDSIA_LISTA_ANTIGA": "Sem acesso ao DATASUS: usada a última lista salva do BDSIA",
    "BDSIA_INDISPONIVEL": "BDSIA desta competência não publicado pelo DATASUS",
    "BDSIA_SEM_VERSAO": "BDSIA da competência não encontrado: a versão do banco sai em branco no RELEXP.PRN",
    "PROCEDIMENTO_NAO_SIGTAP": "Código não é SIGTAP: ação não entra no arquivo",
    "PROCEDIMENTO_FORA_DA_LISTA": "Procedimento fora da lista da unidade: ação não entra no arquivo",
    "PROCEDIMENTO_FORA_DA_TABELA": "Procedimento não consta no SIGTAP da competência: ação não entra no arquivo",
    "PACIENTE_NAO_LOCALIZADO": "Ação sem cidadão localizado no PEC",
    "PACIENTE_DUPLICADO": "Mesmo documento em mais de um cadastro: unificar no PEC",
    "CNS_INVALIDO": "CNS do paciente inválido",
    "CPF_INVALIDO": "CPF do paciente inválido",
    "SEM_DOCUMENTO": "Paciente sem CNS e sem CPF",
    "IBGE_INVALIDO": "Código de município inválido",
    "CEP_INVALIDO": "CEP deve ter 8 dígitos",
    "CID_INVALIDO": "CID em formato inválido",
    "ETNIA_OBRIGATORIA": "Etnia obrigatória para raça/cor indígena",
    "CBO_INVALIDO": "CBO do executante ausente ou inválido",
    "CBO_INCOMPATIVEL": "CBO não permitido para o procedimento no SIGTAP",
    "CNS_PROFISSIONAL_INVALIDO": "CNS do executante ausente ou inválido",
    "CLASSIFICACAO_INDEFINIDA": "Classificação do serviço 115 indefinida para o procedimento",
    "LOCAL_SEM_REGRA": "Local de atendimento sem regra C/T na configuração",
    "AUTORIZACAO_OBRIGATORIA": "Procedimento exige autorização no SIGTAP e o PEC não guarda o número",
    "IDADE_OBRIGATORIA": "Procedimento exige idade no BPA-C, mas não há paciente com nascimento",
    "FOLHA_EXCEDIDA": "Limite de 999 folhas excedido",
    "CID_AUSENTE": "Sem CID para o atendimento",
    "ADMISSAO_SEM_CONSULTA": "Sem atendimento individual no histórico: admissão pela primeira ação do paciente na unidade",
    "ADMISSAO_ANTES_DA_CONSULTA": "Há atendimento antes da primeira consulta: admissão pela data desse atendimento",
    "CID_DO_HISTORICO": "Sem CID no mês: usado o mais recente do paciente na unidade",
    "DOCUMENTO_DIGITADO": "CNS ou CPF digitado na ficha da tela, pois o PEC está sem os dois",
    "CID_OBRIGATORIO": "Procedimento exige CID e não há CID para o atendimento",
    "SERVICO_INDEFINIDO": "Procedimento exige serviço/classificação e não foi possível definir",
    "INSTRUMENTO_INVALIDO": "Instrumento configurado deve ser C ou I",
    "ATIVIDADE_SEM_PARTICIPANTE": "Atividade sem participantes identificados não entra no BPA-I: registrar os participantes no PEC",
    "CORRECAO_APLICADA": "Correção de glosa aplicada neste registro",
    "CORRECAO_DESATUALIZADA": "O PEC mudou depois da correção: abra a glosa, confira e salve de novo ou remova",
    "CORRECAO_NAO_APLICADA": "Há correção de glosa para um registro que não está na produção: abra a glosa e remova ou refaça",
    "DOIS_DOCUMENTOS": "Preencha CPF ou cartão SUS, nunca os dois",
    "DROGA_INCOERENTE": "Usuário de drogas Sim exige ao menos um tipo; Não exige nenhum",
    "ARQUIVO_ANTERIOR_RETIRADO": "Geração bloqueada: o arquivo da geração anterior foi movido para a pasta anteriores, "
                                 "para não ser enviado por engano",
}

_POSSIVEL_DOCUMENTO = re.compile(r"\d{11,}")


class Relatorio:
    def __init__(self):
        self.ocorrencias = []

    def _registra(self, nivel, registro, campo, codigo):
        registro = str(registro)
        if _POSSIVEL_DOCUMENTO.search(registro):
            raise ValueError("Identificador parece CPF ou CNS: use um ID técnico")
        self.ocorrencias.append((nivel, registro, campo, codigo))

    def erro(self, registro, campo, codigo):
        self._registra("ERRO", registro, campo, codigo)

    def aviso(self, registro, campo, codigo):
        self._registra("AVISO", registro, campo, codigo)

    def descarta(self, condicao):
        """Tira ocorrências superadas por uma correção; `condicao` recebe (nível, registro, campo, código)."""
        self.ocorrencias = [o for o in self.ocorrencias if not condicao(o)]

    @property
    def erros(self):
        return [o for o in self.ocorrencias if o[0] == "ERRO"]

    @property
    def avisos(self):
        return [o for o in self.ocorrencias if o[0] == "AVISO"]

    @property
    def tem_erros(self):
        return bool(self.erros)

    def resumo(self):
        """Contagens por código, seguras para log."""
        por_codigo = collections.Counter(o[3] for o in self.ocorrencias)
        return {"erros": len(self.erros), "avisos": len(self.avisos), "por_codigo": dict(por_codigo)}

    def grava(self, caminho):
        caminho = pathlib.Path(caminho)
        caminho.parent.mkdir(parents=True, exist_ok=True)
        linhas = ["nivel;registro;campo;codigo;mensagem"]
        for nivel, registro, campo, codigo in self.ocorrencias:
            linhas.append(f"{nivel};{registro};{campo};{codigo};{MENSAGENS.get(codigo, codigo)}")
        caminho.write_text("\n".join(linhas) + "\n", encoding="utf-8")
