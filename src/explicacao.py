"""Gera, em portugues simples, a explicacao do resultado de uma execucao.

Usa so os numeros do dicionario de resultado (o mesmo salvo no banco)."""

NOMES = {"reativo": "reativo simples", "memoria": "baseado em modelo (memoria + BFS)"}


def explicar(r):
    ag = NOMES.get(r["agente"], r["agente"])
    linhas = []
    motivo = r["motivo_fim"]
    if motivo == "energia_esgotada":
        linhas.append(f"A execucao terminou porque a energia acabou ({r['energia_gasta']} de "
                      f"{r['energia_inicial']} unidades gastas).")
    elif motivo == "agente_parou":
        if r["agente"] == "memoria":
            linhas.append("O agente parou por decisao propria: nao restava nenhuma celula conhecida "
                          "e ainda nao visitada (exploracao concluida).")
        else:
            linhas.append("O agente parou porque nao tinha nenhuma direcao livre.")
    else:
        linhas.append("A execucao ainda esta em andamento.")

    alc, rem, tot = r["sujeira_alcancavel"], r["sujeira_removida"], r["sujeira_total"]
    linhas.append(f"O agente {ag} removeu {rem} sujeiras. Havia {tot} no mapa, das quais {alc} "
                  f"estavam em areas alcancaveis a partir da posicao inicial.")
    if tot > alc:
        linhas.append(f"{tot - alc} sujeira(s) ficam em areas isoladas por paredes e nao podiam ser "
                      "removidas por nenhum agente.")

    cob = r["cobertura"]
    linhas.append(f"Cobertura: {cob * 100:.1f}% das celulas alcancaveis foram visitadas "
                  f"({r['movimentos']} movimentos, {r['limpezas']} limpezas, "
                  f"{r['tentativas_bloqueadas']} tentativas contra parede).")

    if motivo == "energia_esgotada" and alc and rem < alc:
        linhas.append(f"Faltaram {alc - rem} sujeira(s) alcancaveis: a energia nao foi suficiente "
                      "para explorar tudo (caso de falha por energia insuficiente).")
    elif motivo == "agente_parou" and alc and rem == alc:
        linhas.append("Todas as sujeiras alcancaveis foram removidas.")
    return linhas
