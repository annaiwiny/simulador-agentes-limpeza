"""Gera 5 mapas 32x32 SINTETICOS (labirintos) em data/teste/, so para testar offline.
NAO use estes mapas nos resultados oficiais: eles NAO sao do Moving AI Lab."""
import random, sys
from pathlib import Path

DESTINO = Path(__file__).resolve().parent.parent / "data" / "teste"
N = 32


def labirinto(semente):
    rng = random.Random(semente)
    g = [["@"] * N for _ in range(N)]
    pilha, vis = [(1, 1)], {(1, 1)}
    g[1][1] = "."
    while pilha:
        l, c = pilha[-1]
        viz = [(l + dl, c + dc) for dl, dc in ((-2, 0), (2, 0), (0, -2), (0, 2))
               if 1 <= l + dl < N - 1 and 1 <= c + dc < N - 1 and (l + dl, c + dc) not in vis]
        if not viz:
            pilha.pop()
            continue
        nl, nc = rng.choice(viz)
        g[(l + nl) // 2][(c + nc) // 2] = "."
        g[nl][nc] = "."
        vis.add((nl, nc))
        pilha.append((nl, nc))
    # areas inacessiveis (para demonstrar casos de falha): fecha a passagem de 3 becos sem saida
    becos = []
    for l in range(1, N - 1, 2):
        for c in range(1, N - 1, 2):
            if (l, c) == (1, 1) or g[l][c] != ".":
                continue
            abertas = [(l + dl, c + dc) for dl, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)) if g[l + dl][c + dc] == "."]
            if len(abertas) == 1:
                becos.append(abertas[0])
    for l, c in rng.sample(becos, 3):
        g[l][c] = "@"
    return ["".join(l) for l in g]


if __name__ == "__main__":
    DESTINO.mkdir(parents=True, exist_ok=True)
    for i in range(5):
        corpo = labirinto(i)
        (DESTINO / f"maze-teste-{i}.map").write_text(
            f"type octile\nheight {N}\nwidth {N}\nmap\n" + "\n".join(corpo) + "\n")
    print(f"5 mapas SINTETICOS gerados em {DESTINO}")
