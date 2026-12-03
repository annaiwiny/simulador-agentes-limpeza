"""Busca em largura (BFS) implementada pela equipe."""
from collections import deque
from src.constantes import ORDEM_DIRECOES, DELTAS


def bfs(inicio, eh_objetivo, eh_transitavel):
    """Menor caminho (em passos) de 'inicio' ate a celula mais proxima que satisfaz eh_objetivo.

    Desempate: as vizinhas sao expandidas na ordem fixa CIMA, DIREITA, BAIXO, ESQUERDA;
    entre objetivos a mesma distancia vence o primeiro encontrado na fila.
    Retorna lista de posicoes (sem incluir o inicio) ou None se nao ha caminho.
    """
    if eh_objetivo(inicio):
        return []
    fila = deque([inicio])
    pai = {inicio: None}
    while fila:
        atual = fila.popleft()
        for d in ORDEM_DIRECOES:
            dl, dc = DELTAS[d]
            viz = (atual[0] + dl, atual[1] + dc)
            if viz in pai or not eh_transitavel(viz):
                continue
            pai[viz] = atual
            if eh_objetivo(viz):
                caminho = [viz]
                while pai[caminho[-1]] != inicio:
                    caminho.append(pai[caminho[-1]])
                return caminho[::-1]
            fila.append(viz)
    return None


def alcancaveis(eh_transitavel, origem):
    """Conjunto de celulas alcancaveis a partir de 'origem' (usado SO pelo avaliador)."""
    vistos = {origem}
    fila = deque([origem])
    while fila:
        atual = fila.popleft()
        for d in ORDEM_DIRECOES:
            dl, dc = DELTAS[d]
            viz = (atual[0] + dl, atual[1] + dc)
            if viz not in vistos and eh_transitavel(viz):
                vistos.add(viz)
                fila.append(viz)
    return vistos
