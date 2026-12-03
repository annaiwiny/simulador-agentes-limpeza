"""Agentes. IMPORTANTE: este modulo NAO importa o ambiente; so recebe a Percepcao."""
import random
from src.constantes import *
from src.busca import bfs


class AgenteReativo:
    nome = "reativo"

    def __init__(self, semente=0):
        self.rng = random.Random(semente)
        self.ultima = None

    def agir(self, p):
        self.ultima = p
        if p.sujeira_aqui:
            return LIMPAR
        livres = [d for d in ORDEM_DIRECOES if not p.bloqueado[d]]
        if not livres:
            return PARAR
        return self.rng.choice(livres)

    def conhecimento(self):
        """Sem memoria: so conhece a posicao atual e as 4 vizinhas da ultima percepcao."""
        p = self.ultima
        if p is None:
            return {"livres": [], "paredes": [], "visitadas": [], "limpas": [], "alvo": None}
        l, c = p.posicao
        livres, paredes = [], []
        for d in ORDEM_DIRECOES:
            v = (l + DELTAS[d][0], c + DELTAS[d][1])
            (paredes if p.bloqueado[d] else livres).append(v)
        return {"livres": livres, "paredes": paredes, "visitadas": [p.posicao], "limpas": [], "alvo": None}


class AgenteModelo:
    """Agente baseado em modelo e objetivo: memoria do mapa + BFS ate fronteira de exploracao."""
    nome = "memoria"

    def __init__(self, semente=0):
        self.semente = semente          # registrado por padrao; o agente e deterministico
        self.livres, self.paredes = set(), set()
        self.visitadas, self.limpas = set(), set()
        self.plano, self.alvo = [], None

    def _observar(self, p):
        l, c = p.posicao
        self.livres.add(p.posicao)
        self.visitadas.add(p.posicao)
        for d in ORDEM_DIRECOES:
            v = (l + DELTAS[d][0], c + DELTAS[d][1])
            if p.bloqueado[d]:
                self.paredes.add(v)
            else:
                self.livres.add(v)

    def agir(self, p):
        self._observar(p)
        if p.sujeira_aqui:
            self.limpas.add(p.posicao)
            return LIMPAR
        pos = p.posicao
        # Objetivo: fronteira = celula conhecida e livre, ainda nao visitada.
        if not self.plano or self.alvo in self.visitadas:
            caminho = bfs(pos, lambda x: x in self.livres and x not in self.visitadas,
                          lambda x: x in self.livres)
            if not caminho:      # None (sem fronteira) -> exploracao concluida
                return PARAR
            self.plano, self.alvo = caminho, caminho[-1]
        prox = self.plano.pop(0)
        for d, (dl, dc) in DELTAS.items():
            if (pos[0] + dl, pos[1] + dc) == prox:
                return d
        raise RuntimeError("Plano inconsistente")   # nao deve ocorrer

    def conhecimento(self):
        return {"livres": list(self.livres), "paredes": list(self.paredes),
                "visitadas": list(self.visitadas), "limpas": list(self.limpas), "alvo": self.alvo}


AGENTES = {"reativo": AgenteReativo, "memoria": AgenteModelo}
