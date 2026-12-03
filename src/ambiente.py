"""Ambiente de limpeza: grade, sujeira, energia e regras de execucao."""
import random
from dataclasses import dataclass
from src.constantes import *
from config import ENERGIA_INICIAL, DENSIDADE_SUJEIRA


@dataclass
class Percepcao:
    """Unica informacao entregue ao agente a cada passo."""
    posicao: tuple
    sujeira_aqui: bool
    bloqueado: dict      # direcao -> True se a vizinha e obstaculo (ou fora da grade)


class Ambiente:
    def __init__(self, mapa, energia=ENERGIA_INICIAL, semente=0, densidade=DENSIDADE_SUJEIRA):
        if energia < 1:
            raise ValueError("A energia inicial deve ser pelo menos 1.")
        if not 0 <= densidade <= 1:
            raise ValueError("A densidade de sujeira deve estar entre 0 e 1.")
        self.mapa = mapa
        self.grade = mapa.grade
        self.energia_inicial = energia
        self.semente = semente
        self.densidade = densidade
        livres = mapa.celulas_livres()          # ordem de leitura (linha, coluna)
        if not livres:
            raise ValueError("O mapa nao possui celulas livres.")
        self.inicio = livres[0]                  # primeira celula livre em ordem de leitura
        self.livres = livres
        self.reset()

    def reset(self):
        rng = random.Random(self.semente)
        k = round(self.densidade * len(self.livres))
        self.sujeira = set(rng.sample(self.livres, k))
        self.sujeira_inicial = frozenset(self.sujeira)
        self.pos = self.inicio
        self.energia = self.energia_inicial
        self.visitadas = {self.inicio}
        self.passos = self.movimentos = self.limpezas = 0
        self.tentativas_bloqueadas = self.removida = 0
        self.terminou = False
        self.motivo = ""

    def eh_livre(self, pos):
        l, c = pos
        return 0 <= l < len(self.grade) and 0 <= c < len(self.grade[0]) and self.grade[l][c]

    def percepcao(self):
        l, c = self.pos
        bloq = {d: not self.eh_livre((l + DELTAS[d][0], c + DELTAS[d][1])) for d in ORDEM_DIRECOES}
        return Percepcao(self.pos, self.pos in self.sujeira, bloq)

    def executar(self, acao):
        """Executa uma acao. Retorna True se a simulacao terminou. Apos o fim, nada muda."""
        if self.terminou:
            return True
        if acao == PARAR:
            self.terminou, self.motivo = True, "agente_parou"
            return True
        if acao in DELTAS:
            self.energia -= 1
            self.passos += 1
            alvo = (self.pos[0] + DELTAS[acao][0], self.pos[1] + DELTAS[acao][1])
            if self.eh_livre(alvo):
                self.pos = alvo
                self.movimentos += 1
                self.visitadas.add(alvo)
            else:
                self.tentativas_bloqueadas += 1      # nao atravessa parede; gasta energia
        elif acao == LIMPAR:
            self.energia -= 1
            self.passos += 1
            self.limpezas += 1
            if self.pos in self.sujeira:
                self.sujeira.discard(self.pos)
                self.removida += 1
        else:
            raise ValueError(f"Acao desconhecida: {acao}")
        if self.energia <= 0:
            self.terminou, self.motivo = True, "energia_esgotada"
        return self.terminou
