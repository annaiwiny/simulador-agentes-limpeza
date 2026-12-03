"""Demonstra uma situacao em que a memoria melhora a decisao (mapa SINTETICO pequeno em 'pente':
um corredor com ramos sem saida). Uso: python scripts/demo_memoria.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.mapa import mapa_de_texto
from src.simulacao import simular

PENTE = ["###############",
         "#.............#",
         "#.#.#.#.#.#.#.#",
         "#.#.#.#.#.#.#.#",
         "#.#.#.#.#.#.#.#",
         "###############"]

if __name__ == "__main__":
    mapa = mapa_de_texto("pente-sintetico", PENTE)
    print("Mapa sintetico em pente (corredor com 7 ramos sem saida), energia 150")
    for ag in ("reativo", "memoria"):
        r = simular(mapa, ag, 150, 0, 7)
        print(f"{ag:8s} removida={r['sujeira_removida']:3d} de {r['sujeira_alcancavel']} alcancaveis | "
              f"cobertura={r['cobertura']:.2f} | energia_gasta={r['energia_gasta']} | fim={r['motivo_fim']}")
