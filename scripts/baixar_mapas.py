"""Baixa maze512-1-0 ... maze512-1-4 do Moving AI Lab, calcula SHA-256 e gera o registro para o DADOS.md.
Uso: python scripts/baixar_mapas.py"""
import sys, io, zipfile, hashlib, datetime, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config import MAPAS_DIR, NOMES_MAPAS_OFICIAIS, RAIZ
from src.mapa import ler_linhas, carregar_recorte, CHARS_LIVRES

URLS = ["https://www.movingai.com/benchmarks/maze/{n}.map.zip", "https://movingai.com/benchmarks/maze/{n}.map.zip",
        "https://www.movingai.com/benchmarks/maze/{n}.map"]


def baixar(nome):
    destino = MAPAS_DIR / f"{nome}.map"
    if destino.exists():
        return destino, None
    for modelo in URLS:
        url = modelo.format(n=nome)
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                dados = r.read()
            if dados[:2] == b"PK":      # o site entrega .map.zip: extrai o .map de dentro
                with zipfile.ZipFile(io.BytesIO(dados)) as z:
                    nomes = [x for x in z.namelist() if x.endswith(".map")]
                    dados = z.read(nomes[0]) if nomes else b""
            if not dados.lstrip().lower().startswith(b"type octile"):
                print(f"  {url}: a resposta NAO e um mapa (provavel pagina de erro/bloqueio); ignorada.")
                continue
            destino.write_bytes(dados)
            return destino, url
        except Exception as e:
            print(f"  falhou {url}: {e}")
    raise SystemExit(f"Nao foi possivel baixar {nome}. Baixe manualmente em "
                     f"https://www.movingai.com/benchmarks/maze/index.html (coluna Map) e salve em {MAPAS_DIR}")


if __name__ == "__main__":
    MAPAS_DIR.mkdir(parents=True, exist_ok=True)
    hoje = datetime.date.today().isoformat()
    linhas = ["| arquivo | URL | data de acesso | bytes | SHA-256 | celulas livres (512x512) | celulas livres (recorte 32x32) |",
              "|---|---|---|---|---|---|---|"]
    for n in NOMES_MAPAS_OFICIAIS:
        print("Mapa", n)
        caminho, url = baixar(n)
        bruto = caminho.read_bytes()
        try:
            h, w, corpo = ler_linhas(caminho)
        except Exception as e:
            raise SystemExit(f"O arquivo {caminho} nao e um mapa valido ({e}).\n"
                             "Apague-o e baixe manualmente em https://www.movingai.com/benchmarks/maze/index.html "
                             "(coluna Map), clicando com o botao direito no link > Salvar link como.")
        livres_total = sum(ch in CHARS_LIVRES for l in corpo for ch in l[:w])
        recorte = carregar_recorte(caminho)
        linhas.append(f"| {n}.map | {url or 'ja existia localmente'} | {hoje} | {len(bruto)} | "
                      f"{hashlib.sha256(bruto).hexdigest()} | {livres_total} de {h*w} | {len(recorte.celulas_livres())} de 1024 |")
    saida = RAIZ / "data" / "registro_dados.md"
    saida.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    # Preenche DADOS.md automaticamente (entre as marcas <!--REGISTRO--> e <!--DATA-->)
    import re
    dados = RAIZ / "DADOS.md"
    if dados.exists():
        txt = dados.read_text(encoding="utf-8")
        tabela = "\n".join(linhas)
        txt = re.sub(r"<!--REGISTRO-->.*?<!--/REGISTRO-->", lambda m: "<!--REGISTRO-->\n" + tabela + "\n<!--/REGISTRO-->", txt, flags=re.S)
        txt = re.sub(r"<!--DATA-->.*?<!--/DATA-->", lambda m: "<!--DATA-->" + hoje + "<!--/DATA-->", txt, flags=re.S)
        dados.write_text(txt, encoding="utf-8")
        print("DADOS.md atualizado (data de acesso e tabela SHA-256).")
    print(f"\nTabela de registro salva em {saida}.")