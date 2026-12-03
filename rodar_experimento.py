"""Roda os 25 cenarios x 2 agentes e salva CSVs e grafico em resultados/."""
import sys
from src.experimento import rodar
from src.mapa import ErroMapa
from config import RESULTADOS_DIR

if __name__ == "__main__":
    try:
        _, resumo = rodar()
    except ErroMapa as e:
        sys.exit("ERRO: " + str(e))
    for ag, d in resumo.items():
        print(ag, d)
    print("Arquivos salvos em", RESULTADOS_DIR)
