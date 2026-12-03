"""Persistencia em SQLite + exportacao CSV."""
import csv, sqlite3, datetime
from config import RESULTADOS_DIR

COLUNAS = ["mapa", "agente", "energia_inicial", "semente_ambiente", "semente_politica",
           "celulas_livres", "celulas_alcancaveis", "sujeira_total", "sujeira_alcancavel",
           "sujeira_removida", "taxa_limpeza", "movimentos", "limpezas", "tentativas_bloqueadas",
           "energia_gasta", "passos", "cobertura", "motivo_fim"]


def _conectar():
    RESULTADOS_DIR.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(RESULTADOS_DIR / "execucoes.db")
    cols = ", ".join(f"{c} TEXT" for c in COLUNAS)
    con.execute(f"CREATE TABLE IF NOT EXISTS execucoes (id INTEGER PRIMARY KEY AUTOINCREMENT, "
                f"data_hora TEXT, origem TEXT, {cols})")
    return con


def salvar(resultado, origem="interface"):
    con = _conectar()
    with con:
        con.execute(f"INSERT INTO execucoes (data_hora, origem, {', '.join(COLUNAS)}) VALUES "
                    f"(?, ?, {', '.join('?' * len(COLUNAS))})",
                    [datetime.datetime.now().isoformat(timespec="seconds"), origem]
                    + [resultado.get(c) for c in COLUNAS])
    con.close()


def listar(limite=200):
    con = _conectar()
    con.row_factory = sqlite3.Row
    linhas = [dict(l) for l in con.execute("SELECT * FROM execucoes ORDER BY id DESC LIMIT ?", (limite,))]
    con.close()
    return linhas


def exportar_csv(caminho):
    linhas = listar(10**9)
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "data_hora", "origem"] + COLUNAS)
        w.writeheader()
        w.writerows(linhas)
    return len(linhas)
