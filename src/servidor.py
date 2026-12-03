"""Servidor web local (somente biblioteca padrao). Interface em web/index.html."""
import json, tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from config import RAIZ, MAPAS_DIR, MODO_TESTE, ENERGIA_INICIAL, RESULTADOS_DIR
from src.mapa import carregar_recorte, ErroMapa
from src.simulacao import Sessao
from src import banco, experimento
from src.explicacao import explicar
from src.constantes import DELTAS

SESSAO = None


def estado_json(s):
    a, k = s.amb, s.agente.conhecimento()
    n = a.mapa.linhas
    conhec = [["?"] * n for _ in range(n)]
    for l, c in k["livres"]:
        conhec[l][c] = "."
    for l, c in k["paredes"]:
        if 0 <= l < n and 0 <= c < n:
            conhec[l][c] = "#"
    for l, c in k["visitadas"]:
        conhec[l][c] = "v"
    for l, c in k["limpas"]:
        conhec[l][c] = "L"
    est = {"pos": a.pos, "sujeira": sorted(a.sujeira), "conhecimento": ["".join(r) for r in conhec],
           "alvo": k["alvo"], "energia": a.energia, "passos": a.passos, "movimentos": a.movimentos,
           "removida": a.removida, "terminou": a.terminou, "motivo": a.motivo, "salvo": s.salvo}
    if a.terminou:
        est["explicacao"] = explicar(s.resultado())
    return est


def novo(corpo):
    global SESSAO
    arq = MAPAS_DIR / (corpo.get("mapa", "") + ".map")
    try:
        energia, sa = int(corpo["energia"]), int(corpo["sem_amb"])
        sp = corpo.get("sem_pol")
        sp = int(sp) if sp not in (None, "") else None
    except (KeyError, ValueError):
        raise ValueError("Energia e sementes devem ser numeros inteiros.")
    if energia < 1:
        raise ValueError("A energia inicial deve ser pelo menos 1.")
    SESSAO = Sessao(carregar_recorte(arq), corpo.get("agente", ""), energia, sa, sp)
    grade = ["".join("." if x else "#" for x in l) for l in SESSAO.mapa.grade]
    return {"grade": grade, "inicial": estado_json(SESSAO), "sem_pol": SESSAO.sem_pol,
            "sujeira_total": len(SESSAO.amb.sujeira_inicial)}


def passos(n):
    if SESSAO is None:
        raise ValueError("Carregue um cenario antes de executar.")
    for _ in range(max(1, min(int(n), 500))):
        if not SESSAO.passo():
            break
    if SESSAO.amb.terminou and not SESSAO.salvo:
        banco.salvar(SESSAO.resultado(), "interface")
        SESSAO.salvo = True
    return estado_json(SESSAO)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _json(self, obj, codigo=200):
        dados = json.dumps(obj).encode()
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(dados)))
        self.end_headers()
        self.wfile.write(dados)

    def do_GET(self):
        try:
            if self.path == "/":
                dados = (RAIZ / "web" / "index.html").read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(dados)))
                self.end_headers()
                self.wfile.write(dados)
            elif self.path == "/api/mapas":
                self._json({"mapas": [p.stem for p in experimento.listar_mapas()],
                            "teste": MODO_TESTE, "energia": ENERGIA_INICIAL})
            elif self.path == "/api/historico":
                self._json({"linhas": banco.listar(200)})
            elif self.path == "/api/grafico":
                png = RESULTADOS_DIR / "grafico_comparacao.png"
                if not png.exists():
                    self._json({"erro": "Grafico ainda nao gerado."}, 404)
                    return
                dados = png.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "image/png")
                self.send_header("Content-Length", str(len(dados)))
                self.end_headers()
                self.wfile.write(dados)
            elif self.path == "/api/exportar":
                tmp = Path(tempfile.gettempdir()) / "historico_execucoes.csv"
                banco.exportar_csv(tmp)
                dados = tmp.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/csv; charset=utf-8")
                self.send_header("Content-Disposition", "attachment; filename=historico_execucoes.csv")
                self.send_header("Content-Length", str(len(dados)))
                self.end_headers()
                self.wfile.write(dados)
            else:
                self._json({"erro": "Pagina nao encontrada."}, 404)
        except ErroMapa as e:
            self._json({"erro": str(e)}, 400)

    def do_POST(self):
        try:
            tam = int(self.headers.get("Content-Length", 0))
            corpo = json.loads(self.rfile.read(tam) or b"{}")
            if self.path == "/api/novo":
                self._json(novo(corpo))
            elif self.path == "/api/passo":
                self._json(passos(corpo.get("n", 1)))
            elif self.path == "/api/salvar":
                if SESSAO is None:
                    raise ValueError("Nao ha execucao para salvar.")
                banco.salvar(SESSAO.resultado(), "interface")
                SESSAO.salvo = True
                self._json({"ok": True})
            elif self.path == "/api/experimento":
                _, resumo = experimento.rodar(int(corpo.get("energia", ENERGIA_INICIAL)), salvar_banco=False)
                self._json({"resumo": resumo, "pasta": str(RESULTADOS_DIR)})
            else:
                self._json({"erro": "Rota desconhecida."}, 404)
        except (ValueError, ErroMapa, KeyError) as e:
            self._json({"erro": str(e)}, 400)


def iniciar(porta=8000):
    srv = ThreadingHTTPServer(("127.0.0.1", porta), Handler)
    print(f"Interface em http://127.0.0.1:{porta}  (Ctrl+C para encerrar)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nEncerrado.")
