"""Experimento: 5 mapas x 5 sementes x 2 agentes (25 cenarios por agente)."""
import csv, platform, sys, datetime, statistics
from config import (MAPAS_DIR, RESULTADOS_DIR, ENERGIA_INICIAL, SEMENTES_AMBIENTE,
                    OFFSET_SEMENTE_POLITICA, MODO_TESTE)
from src.mapa import carregar_recorte, ErroMapa
from src.simulacao import simular
from src.banco import salvar, COLUNAS

METRICAS = ["sujeira_removida", "movimentos", "energia_gasta", "cobertura", "taxa_limpeza"]


def listar_mapas():
    arquivos = sorted(MAPAS_DIR.glob("*.map"))
    if not arquivos:
        raise ErroMapa("Nenhum mapa encontrado em '%s'. Rode: python scripts/baixar_mapas.py "
                       "(ou, so para teste offline: python scripts/gerar_mapas_teste.py)." % MAPAS_DIR)
    return arquivos


def rodar(energia=ENERGIA_INICIAL, salvar_banco=True):
    RESULTADOS_DIR.mkdir(parents=True, exist_ok=True)
    linhas = []
    for arq in listar_mapas():
        mapa = carregar_recorte(arq)
        for sem in SEMENTES_AMBIENTE:
            for ag in ("reativo", "memoria"):
                r = simular(mapa, ag, energia, sem, OFFSET_SEMENTE_POLITICA + sem)
                linhas.append(r)
                if salvar_banco:
                    salvar(r, "experimento")
    with open(RESULTADOS_DIR / "experimento_25_cenarios.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUNAS)
        w.writeheader()
        w.writerows(linhas)
    resumo = resumir(linhas)
    with open(RESULTADOS_DIR / "resumo_por_agente.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["agente", "n_cenarios"] + [f"{m}_media" for m in METRICAS] + [f"{m}_dp" for m in METRICAS])
        for ag, d in resumo.items():
            w.writerow([ag, d["n"]] + [d[m][0] for m in METRICAS] + [d[m][1] for m in METRICAS])
    escrever_ambiente(energia)
    grafico(resumo)
    return linhas, resumo


def resumir(linhas):
    saida = {}
    for ag in ("reativo", "memoria"):
        sel = [l for l in linhas if l["agente"] == ag]
        d = {"n": len(sel)}
        for m in METRICAS:
            v = [l[m] for l in sel if l[m] is not None]
            d[m] = (round(statistics.mean(v), 3), round(statistics.stdev(v), 3) if len(v) > 1 else 0.0)
        saida[ag] = d
    return saida


def escrever_ambiente(energia):
    txt = (f"Data: {datetime.datetime.now().isoformat(timespec='seconds')}\n"
           f"Python: {sys.version.split()[0]}\nSistema: {platform.platform()}\n"
           f"Maquina: {platform.machine()}\nEnergia inicial: {energia}\n"
           f"Sementes do ambiente: {SEMENTES_AMBIENTE}\n"
           f"Semente da politica: {OFFSET_SEMENTE_POLITICA} + semente do ambiente\n"
           f"Mapas: {MAPAS_DIR}\nMODO_TESTE (mapas sinteticos): {MODO_TESTE}\n")
    (RESULTADOS_DIR / "ambiente_computacional.txt").write_text(txt, encoding="utf-8")


def grafico(resumo):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return
    fig, eixos = plt.subplots(1, 3, figsize=(10, 3.2))
    for ax, m, tit in zip(eixos, ["sujeira_removida", "energia_gasta", "cobertura"],
                          ["Sujeira removida", "Energia gasta", "Cobertura"]):
        ag = list(resumo)
        ax.bar(ag, [resumo[a][m][0] for a in ag], yerr=[resumo[a][m][1] for a in ag], capsize=4)
        ax.set_title(tit)
    fig.suptitle("Media e desvio-padrao nos 25 cenarios" + (" (MAPAS SINTETICOS)" if MODO_TESTE else ""))
    fig.tight_layout()
    fig.savefig(RESULTADOS_DIR / "grafico_comparacao.png", dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    _, res = rodar()
    for ag, d in res.items():
        print(ag, d)
    print("Arquivos salvos em", RESULTADOS_DIR)
