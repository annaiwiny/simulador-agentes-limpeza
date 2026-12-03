"""Leitura de mapas do Moving AI Lab (formato .map) e recorte 32x32.

Interpretacao dos simbolos (Sturtevant, 2012): '.' e 'G' = transitavel.
Qualquer outro simbolo ('@', 'O', 'T', 'S', 'W') e tratado como OBSTACULO.
"""
from dataclasses import dataclass
from pathlib import Path
from config import LADO_RECORTE

CHARS_LIVRES = {".", "G"}


class ErroMapa(Exception):
    pass


@dataclass
class Mapa:
    nome: str
    grade: list          # grade[linha][coluna] = True se livre
    linhas: int
    colunas: int

    def celulas_livres(self):
        return [(l, c) for l in range(self.linhas) for c in range(self.colunas) if self.grade[l][c]]


def ler_linhas(caminho):
    """Le o arquivo .map e devolve (altura, largura, linhas_do_mapa). Valida o cabecalho."""
    caminho = Path(caminho)
    if not caminho.exists():
        raise ErroMapa(f"Arquivo de mapa nao encontrado: {caminho}")
    texto = caminho.read_text(encoding="ascii", errors="replace").splitlines()
    if len(texto) < 5 or not texto[0].lower().startswith("type"):
        raise ErroMapa("Cabecalho invalido: o arquivo deve comecar com 'type octile'.")
    try:
        altura = int(texto[1].split()[1])
        largura = int(texto[2].split()[1])
    except (IndexError, ValueError):
        raise ErroMapa("Cabecalho invalido: nao foi possivel ler 'height' e 'width'.")
    if texto[3].strip().lower() != "map":
        raise ErroMapa("Cabecalho invalido: faltou a linha 'map'.")
    corpo = texto[4:4 + altura]
    if len(corpo) < altura or any(len(l) < largura for l in corpo):
        raise ErroMapa("Arquivo incompleto: dimensoes do corpo diferem do cabecalho.")
    return altura, largura, corpo


def carregar_recorte(caminho, lado=LADO_RECORTE, linha0=0, coluna0=0):
    altura, largura, corpo = ler_linhas(caminho)
    if altura < linha0 + lado or largura < coluna0 + lado:
        raise ErroMapa(f"O mapa e menor que o recorte {lado}x{lado}.")
    grade = [[corpo[l][c] in CHARS_LIVRES for c in range(coluna0, coluna0 + lado)]
             for l in range(linha0, linha0 + lado)]
    return Mapa(Path(caminho).stem, grade, lado, lado)


def mapa_de_texto(nome, linhas):
    """Cria um Mapa a partir de linhas de texto ('#' parede, '.' livre). Usado em testes/demo."""
    grade = [[ch == "." for ch in l] for l in linhas]
    return Mapa(nome, grade, len(grade), len(grade[0]))
