"""Gera as evidencias em texto dos casos de aceitacao do verificacoes/ROTEIRO.md.

Uso: python scripts/gerar_evidencias.py
Saida: verificacoes/evidencias/ (ou verificacoes/evidencias_teste/ com USAR_MAPAS_TESTE=1)
Os casos 1 e 3 tambem pedem PRINT da interface (tirem manualmente e salvem nesta pasta)."""
import sys, io, tempfile, unittest, subprocess, datetime
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config import RAIZ, MODO_TESTE
from src import servidor, experimento, banco
from src.mapa import carregar_recorte, ErroMapa
from src.simulacao import simular

PASTA = RAIZ / "verificacoes" / ("evidencias_teste" if MODO_TESTE else "evidencias")
PASTA.mkdir(parents=True, exist_ok=True)
CABECALHO = (f"Gerado em {datetime.datetime.now().isoformat(timespec='seconds')}"
             + ("  (MAPAS SINTETICOS - nao usar na entrega)" if MODO_TESTE else "") + "\n\n")


def salvar(nome, texto):
    (PASTA / nome).write_text(CABECALHO + texto + "\n", encoding="utf-8")
    print("  ", nome)


def primeiro_mapa():
    return experimento.listar_mapas()[0]


def caso_teste(nome_teste):
    buf = io.StringIO()
    suite = unittest.defaultTestLoader.loadTestsFromName("tests.test_aceitacao." + nome_teste)
    res = unittest.TextTestRunner(stream=buf, verbosity=2).run(suite)
    return buf.getvalue() + ("RESULTADO: OK\n" if res.wasSuccessful() else "RESULTADO: FALHOU\n")


def main():
    arq = primeiro_mapa()
    nome = arq.stem
    mapa = carregar_recorte(arq)

    # 1. Fluxo principal (resultado de uma execucao completa, agente com memoria)
    r = simular(mapa, "memoria", 500, 0)
    from src.explicacao import explicar
    texto = f"Mapa {nome}, agente memoria, energia 500, semente 0\n\n" + "\n".join(f"{k}: {v}" for k, v in r.items())
    texto += "\n\nExplicacao exibida na interface:\n" + "\n".join("- " + l for l in explicar(r))
    salvar("01_principal.txt", texto + "\n\n(Tirar tambem um print da interface com esta execucao.)")

    # 2. Entrada invalida (mesma rota usada pela interface)
    msgs = []
    for energia in ("0", "", "-5", "abc"):
        try:
            servidor.novo({"mapa": nome, "agente": "memoria", "energia": energia, "sem_amb": "0"})
            msgs.append(f"energia={energia!r}: aceita (inesperado)")
        except ValueError as e:
            msgs.append(f"energia={energia!r}: erro exibido -> {e}")
    salvar("02_entrada_invalida.txt", "\n".join(msgs))

    # 3. Energia insuficiente
    linhas = []
    for ag in ("reativo", "memoria"):
        r = simular(mapa, ag, 20, 0)
        linhas.append(f"{ag}: motivo_fim={r['motivo_fim']} energia_gasta={r['energia_gasta']} "
                      f"cobertura={r['cobertura']} removida={r['sujeira_removida']} de {r['sujeira_alcancavel']} alcancaveis")
    salvar("03_energia_insuficiente.txt", f"Mapa {nome}, energia 20, semente 0\n\n" + "\n".join(linhas)
           + "\n\n(Tirar tambem um print da interface.)")

    # 4. Area inacessivel (usa o CSV do experimento, se existir)
    csv_exp = experimento.RESULTADOS_DIR / "experimento_25_cenarios.csv"
    if csv_exp.exists():
        import csv
        ls = list(csv.DictReader(open(csv_exp, encoding="utf-8")))
        inac = [l for l in ls if int(l["celulas_alcancaveis"]) < int(l["celulas_livres"]) and l["agente"] == "memoria"]
        txt = "Cenarios (agente memoria) em que celulas_alcancaveis < celulas_livres:\n"
        txt += "\n".join(f"{l['mapa']} sem={l['semente_ambiente']}: livres={l['celulas_livres']} "
                         f"alcancaveis={l['celulas_alcancaveis']} sujeira_total={l['sujeira_total']} "
                         f"sujeira_alcancavel={l['sujeira_alcancavel']}" for l in inac) or "nenhum cenario com area inacessivel nos recortes"
        salvar("04_area_inacessivel.txt", txt)
    else:
        salvar("04_area_inacessivel.txt", "Rode python rodar_experimento.py antes.")

    # 5 e 6. Testes automatizados
    salvar("05_parede.txt", caso_teste("TestAmbiente.test_movimento_bloqueado_nao_atravessa_parede"))
    salvar("06_reinicio_reproduz.txt", caso_teste("TestAmbiente.test_reiniciar_reproduz_cenario"))

    # 7. Memoria melhora a decisao
    saida = subprocess.run([sys.executable, str(RAIZ / "scripts" / "demo_memoria.py")],
                           capture_output=True, text=True, cwd=RAIZ).stdout
    salvar("07_memoria_melhora_decisao.txt", saida)

    # 8. Mapa ausente
    original = experimento.MAPAS_DIR
    try:
        experimento.MAPAS_DIR = Path(tempfile.mkdtemp())
        try:
            experimento.listar_mapas()
            msg = "nenhum erro (inesperado)"
        except ErroMapa as e:
            msg = f"mensagem exibida na interface: {e}"
    finally:
        experimento.MAPAS_DIR = original
    salvar("08_mapa_ausente.txt", "Pasta de mapas vazia simulada.\n" + msg)
    print("Evidencias em", PASTA)


if __name__ == "__main__":
    main()
