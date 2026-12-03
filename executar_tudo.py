"""Roda tudo em sequencia: mapas, testes, experimento, evidencias e rascunho do relatorio.

Uso:  python executar_tudo.py            (mapas reais - valem para a entrega)
      USAR_MAPAS_TESTE=1 python executar_tudo.py   (ensaio com mapas sinteticos)
"""
import subprocess, sys, os
from pathlib import Path
from config import RAIZ, MAPAS_DIR, MODO_TESTE


def passo(titulo, args, obrigatorio=True):
    print(f"\n=== {titulo}")
    r = subprocess.run([sys.executable] + args, cwd=RAIZ)
    if r.returncode != 0 and obrigatorio:
        sys.exit(f"\nParou em: {titulo}. Corrija e rode de novo.")
    return r.returncode == 0


if __name__ == "__main__":
    if MODO_TESTE:
        passo("Gerar mapas sinteticos (so ensaio)", ["scripts/gerar_mapas_teste.py"])
        print("\n*** MODO TESTE: nada disto vale para a entrega. ***")
    else:
        if len(list(MAPAS_DIR.glob("*.map"))) < 5:
            print(f"Menos de 5 mapas em {MAPAS_DIR}. Tentando baixar...")
            if not passo("Baixar mapas reais", ["scripts/baixar_mapas.py"], obrigatorio=False):
                sys.exit("\nNao foi possivel baixar. Baixe os 5 arquivos maze512-1-0.map ... maze512-1-4.map "
                         "manualmente em https://www.movingai.com/benchmarks/maze/index.html (coluna Map), "
                         "coloque em data/maps/ e rode este comando de novo.")
        else:
            passo("Registrar SHA-256 dos mapas", ["scripts/baixar_mapas.py"])
    passo("Testes de aceitacao", ["-m", "unittest", "discover", "-s", "tests"])
    passo("Experimento (25 cenarios x 2 agentes)", ["rodar_experimento.py"])
    passo("Evidencias dos casos de aceitacao", ["scripts/gerar_evidencias.py"])
    passo("Rascunho do relatorio", ["scripts/gerar_relatorio.py"])
    print("\nPronto. Proximos passos: python iniciar.py (interface) e revisar docs/relatorio_rascunho.html")
