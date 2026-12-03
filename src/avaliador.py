"""Avaliador: usa informacao global do ambiente. NUNCA e acessado pelos agentes."""
from src.busca import alcancaveis


def avaliar(amb):
    alc = alcancaveis(amb.eh_livre, amb.inicio)
    suj_alc = len(amb.sujeira_inicial & alc)
    return {
        "celulas_livres": len(amb.livres),
        "celulas_alcancaveis": len(alc),
        "sujeira_total": len(amb.sujeira_inicial),
        "sujeira_alcancavel": suj_alc,
        "cobertura": round(len(amb.visitadas) / len(alc), 4),     # visitadas / alcancaveis
        "taxa_limpeza": round(amb.removida / suj_alc, 4) if suj_alc else None,
    }
