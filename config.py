"""Configuracao central do projeto (valores definidos no enunciado da Questao 4)."""
import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parent

# Modo de teste: usa mapas SINTETICOS (so para treinar/testar offline).
# Os resultados oficiais da entrega devem usar os mapas reais do Moving AI Lab.
MODO_TESTE = os.environ.get("USAR_MAPAS_TESTE") == "1"

MAPAS_DIR = RAIZ / "data" / ("teste" if MODO_TESTE else "maps")
RESULTADOS_DIR = RAIZ / "resultados" / ("teste" if MODO_TESTE else "oficial")

NOMES_MAPAS_OFICIAIS = [f"maze512-1-{i}" for i in range(5)]
LADO_RECORTE = 32          # recorte 32x32 a partir da linha 0, coluna 0
ENERGIA_INICIAL = 500
DENSIDADE_SUJEIRA = 0.20   # 20% das celulas livres
SEMENTES_AMBIENTE = [0, 1, 2, 3, 4]
OFFSET_SEMENTE_POLITICA = 1000   # semente da politica = 1000 + semente do ambiente
