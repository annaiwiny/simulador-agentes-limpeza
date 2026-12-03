"""Constantes compartilhadas entre ambiente e agentes (nao contem estado do ambiente)."""
CIMA, DIREITA, BAIXO, ESQUERDA = "CIMA", "DIREITA", "BAIXO", "ESQUERDA"
LIMPAR, PARAR = "LIMPAR", "PARAR"
# Ordem fixa usada em desempates (BFS e escolha de direcoes)
ORDEM_DIRECOES = (CIMA, DIREITA, BAIXO, ESQUERDA)
DELTAS = {CIMA: (-1, 0), DIREITA: (0, 1), BAIXO: (1, 0), ESQUERDA: (0, -1)}
