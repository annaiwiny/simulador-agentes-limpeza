"""Sessao de simulacao: liga ambiente, agente e avaliador."""
from src.ambiente import Ambiente
from src.agentes import AGENTES
from src.avaliador import avaliar
from config import OFFSET_SEMENTE_POLITICA


class Sessao:
    def __init__(self, mapa, tipo_agente, energia, sem_amb, sem_pol=None):
        if tipo_agente not in AGENTES:
            raise ValueError(f"Agente desconhecido: {tipo_agente}")
        if sem_pol is None:
            sem_pol = OFFSET_SEMENTE_POLITICA + sem_amb
        self.mapa, self.tipo, self.sem_amb, self.sem_pol = mapa, tipo_agente, sem_amb, sem_pol
        self.amb = Ambiente(mapa, energia, sem_amb)
        self.agente = AGENTES[tipo_agente](sem_pol)
        self.salvo = False

    def passo(self):
        if self.amb.terminou:
            return False
        self.amb.executar(self.agente.agir(self.amb.percepcao()))
        return True

    def executar_ate_fim(self):
        while self.passo():
            pass
        return self.resultado()

    def resultado(self):
        a = self.amb
        r = {"mapa": self.mapa.nome, "agente": self.tipo, "energia_inicial": a.energia_inicial,
             "semente_ambiente": self.sem_amb, "semente_politica": self.sem_pol,
             "sujeira_removida": a.removida, "movimentos": a.movimentos, "limpezas": a.limpezas,
             "tentativas_bloqueadas": a.tentativas_bloqueadas,
             "energia_gasta": a.energia_inicial - a.energia, "passos": a.passos,
             "motivo_fim": a.motivo or "em_andamento"}
        r.update(avaliar(a))
        return r


def simular(mapa, tipo_agente, energia, sem_amb, sem_pol=None):
    return Sessao(mapa, tipo_agente, energia, sem_amb, sem_pol).executar_ate_fim()
