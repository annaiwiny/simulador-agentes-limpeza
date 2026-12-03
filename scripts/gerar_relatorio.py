"""Monta o rascunho do relatorio (secoes 1 a 11) com os numeros reais de resultados/oficial/.

Uso: python scripts/gerar_relatorio.py
Saida: docs/relatorio_rascunho.md e docs/relatorio_rascunho.html (o .html abre direto no Word).
O texto automatico cobre dados, protocolo e resultados; revisem tudo e completem os trechos [REVISAR]."""
import csv, re, sys, html, statistics
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config import RAIZ, RESULTADOS_DIR, MODO_TESTE

SUF = "_TESTE" if MODO_TESTE else ""
SAIDA_MD = RAIZ / "docs" / f"relatorio_rascunho{SUF}.md"
SAIDA_HTML = RAIZ / "docs" / f"relatorio_rascunho{SUF}.html"


def media_dp(v):
    v = [x for x in v if x is not None]
    return (statistics.mean(v), statistics.stdev(v) if len(v) > 1 else 0.0) if v else (0.0, 0.0)


def num(x):
    return None if x in ("", "None", None) else float(x)


def tabela(cab, linhas):
    out = ["| " + " | ".join(cab) + " |", "|" + "---|" * len(cab)]
    out += ["| " + " | ".join(str(c) for c in l) + " |" for l in linhas]
    return "\n".join(out)


def main():
    csv_exp = RESULTADOS_DIR / "experimento_25_cenarios.csv"
    if not csv_exp.exists():
        sys.exit("Rode antes: python rodar_experimento.py")
    ls = list(csv.DictReader(open(csv_exp, encoding="utf-8")))
    ag = {a: [l for l in ls if l["agente"] == a] for a in ("reativo", "memoria")}
    M = ["sujeira_removida", "movimentos", "energia_gasta", "cobertura", "taxa_limpeza"]
    res = {a: {m: media_dp([num(l[m]) for l in ag[a]]) for m in M} for a in ag}

    registro = RAIZ / "data" / "registro_dados.md"
    tab_dados = registro.read_text(encoding="utf-8") if registro.exists() else "[REVISAR] rode scripts/baixar_mapas.py"
    amb = (RESULTADOS_DIR / "ambiente_computacional.txt").read_text(encoding="utf-8")
    aviso = ("> **ATENCAO: rascunho gerado com MAPAS SINTETICOS. Nao usar na entrega.**\n\n" if MODO_TESTE else "")

    # Tabelas de resultado
    t_geral = tabela(["Agente"] + [f"{m} (media / dp)" for m in M],
                     [[a] + [f"{res[a][m][0]:.2f} / {res[a][m][1]:.2f}" for m in M] for a in ag])
    mapas = sorted({l["mapa"] for l in ls})
    t_mapa = tabela(["Mapa", "Agente", "Sujeira alcancavel (media)", "Removida (media)", "Cobertura (media)", "Energia gasta (media)"],
                    [[mp, a,
                      f"{media_dp([num(l['sujeira_alcancavel']) for l in ag[a] if l['mapa'] == mp])[0]:.1f}",
                      f"{media_dp([num(l['sujeira_removida']) for l in ag[a] if l['mapa'] == mp])[0]:.1f}",
                      f"{media_dp([num(l['cobertura']) for l in ag[a] if l['mapa'] == mp])[0]:.2f}",
                      f"{media_dp([num(l['energia_gasta']) for l in ag[a] if l['mapa'] == mp])[0]:.1f}"]
                     for mp in mapas for a in ag])

    r, m = res["reativo"], res["memoria"]
    comp = (f"Nos {len(ag['memoria'])} cenarios, o agente com memoria removeu em media {m['sujeira_removida'][0]:.1f} sujeiras "
            f"(dp {m['sujeira_removida'][1]:.1f}) contra {r['sujeira_removida'][0]:.1f} (dp {r['sujeira_removida'][1]:.1f}) do reativo. "
            f"A cobertura media foi {m['cobertura'][0]:.2f} contra {r['cobertura'][0]:.2f}.")

    # Casos de falha
    falhas = []
    for a in ag:
        n_en = sum(l["motivo_fim"] == "energia_esgotada" for l in ag[a])
        n_pa = sum(l["motivo_fim"] == "agente_parou" for l in ag[a])
        incompletos = sum(1 for l in ag[a] if num(l["taxa_limpeza"]) is not None and num(l["taxa_limpeza"]) < 1)
        falhas.append([a, n_en, n_pa, incompletos])
    t_falhas = tabela(["Agente", "Terminou por energia esgotada", "Parou por decisao propria", "Cenarios com sujeira alcancavel nao removida"], falhas)
    inac = [l for l in ag["memoria"] if int(l["celulas_alcancaveis"]) < int(l["celulas_livres"])]
    texto_inac = (f"Em {len(inac)} dos {len(ag['memoria'])} cenarios o recorte tem celulas livres inacessiveis a partir da origem "
                  f"(ex.: {inac[0]['mapa']}: {inac[0]['celulas_alcancaveis']} alcancaveis de {inac[0]['celulas_livres']} livres). "
                  "A cobertura e a taxa de limpeza usam apenas as alcancaveis." if inac else
                  "Nenhum recorte apresentou celulas livres inacessiveis a partir da origem.")
    pior = min(ag["memoria"], key=lambda l: num(l["taxa_limpeza"]) if num(l["taxa_limpeza"]) is not None else 2)
    texto_pior = (f"Pior cenario do agente com memoria: {pior['mapa']}, semente {pior['semente_ambiente']} - removeu "
                  f"{pior['sujeira_removida']} de {pior['sujeira_alcancavel']} sujeiras alcancaveis, cobertura {pior['cobertura']}, "
                  f"fim por {pior['motivo_fim']}.")

    md = f"""# Simulador de agentes de limpeza - Relatorio tecnico

{aviso}**Projeto 4** - Inteligencia Artificial - UFC Campus Crateus - Prof. Wellington Franco

**Integrantes:** [PREENCHER nome e matricula dos 5]

## 1. Problema e motivacao

O simulador coloca um agente de limpeza em um labirinto em grade com energia limitada. O agente enxerga apenas a propria
celula e as quatro vizinhas, portanto precisa decidir com informacao parcial: para onde ir, quando limpar e quando parar.
Isso exige IA porque nao existe uma sequencia fixa de acoes que sirva para qualquer mapa; o agente precisa usar o que observa
(e, no segundo agente, o que lembra) para escolher a proxima acao dentro de um orcamento de 500 unidades de energia.
O publico-alvo e academico (estudantes e professor de IA), como prototipo para comparar estrategias de agentes.

## 2. Fonte e qualidade dos dados

Base: Moving AI Lab, colecao Maze (maze512-1-0 a maze512-1-4), de N. R. Sturtevant (2012).
URL: https://www.movingai.com/benchmarks/maze/index.html. Condicoes de uso: [REVISAR - copiar do DADOS.md].
De cada mapa 512x512 usamos o recorte 32x32 a partir da linha 0, coluna 0, sem redesenhar obstaculos. Apenas `.` e `G` sao
transitaveis; qualquer outro simbolo e tratado como obstaculo. A sujeira (20% das celulas livres) e a posicao inicial
(primeira celula livre em ordem de leitura) sao geradas pela equipe com sementes 0 a 4 - dados gerados que complementam a fonte externa.

{tab_dados}

{texto_inac}

## 3. Representacao

Estado do ambiente: grade (livre/obstaculo), posicao do agente, conjunto de celulas sujas e energia restante. O agente nunca
recebe esse estado: recebe uma `Percepcao` com sua posicao, se ha sujeira na celula atual e se cada uma das 4 vizinhas e obstaculo.
Acoes: CIMA, DIREITA, BAIXO, ESQUERDA, LIMPAR e PARAR; mover (inclusive contra parede) e limpar custam 1; observar custa 0.

PEAS: Performance = sujeira removida (com energia gasta, movimentos e cobertura como auxiliares); Environment = grade 32x32,
parcialmente observavel, deterministico dada a semente, estatico, agente unico; Actuators = as seis acoes; Sensors = a percepcao acima.

## 4. Algoritmos

**Agente reativo simples:** se a celula atual esta suja, limpa; caso contrario escolhe uma direcao livre ao acaso (semente da politica).
Nao tem memoria, entao revisita celulas e se perde em becos sem saida.

**Agente baseado em modelo e objetivo:** mantem as celulas livres, paredes, visitadas e limpas ja observadas. Quando nao ha sujeira
na celula, define como objetivo a fronteira de exploracao mais proxima (celula conhecida, livre e ainda nao visitada) e planeja
o caminho com busca em largura (BFS, implementada pela equipe em `src/busca.py`). Desempate: CIMA, DIREITA, BAIXO, ESQUERDA.
Quando nao ha fronteira, escolhe PARAR. A BFS e adequada porque todos os passos custam 1, logo o caminho com menos passos e o de
menor custo; A* so traria vantagem com custos diferentes ou uma heuristica para um alvo conhecido.

## 5. Arquitetura

```
Interface (web/index.html)  <->  Servidor local (src/servidor.py)
                                   |-- Dados: src/mapa.py (leitura e recorte do .map)
                                   |-- Ambiente e avaliador: src/ambiente.py, src/avaliador.py
                                   |-- Nucleo de IA: src/agentes.py, src/busca.py
                                   '-- Persistencia: src/banco.py (SQLite + CSV)
```

O modulo dos agentes nao importa o ambiente (ha teste automatizado), garantindo que so a percepcao chega a politica.
Apenas o avaliador usa informacao global (celulas alcancaveis, sujeira alcancavel).

## 6. Protocolo experimental

5 mapas x 5 sementes de ambiente (0 a 4) x 2 agentes = 25 cenarios por agente, mesma energia (500) e mesmos cenarios para os dois.
Semente da politica = 1000 + semente do ambiente (registrada separadamente). O agente com memoria e deterministico; o reativo
foi executado uma vez por cenario.

```
{amb.strip()}
```

## 7. Metricas e resultados

{t_geral}

{comp} [REVISAR: interpretar a diferenca e o desvio-padrao.]

{t_mapa}

![Comparacao entre agentes](../resultados/{'teste' if MODO_TESTE else 'oficial'}/grafico_comparacao.png)

## 8. Casos de falha

{t_falhas}

{texto_pior}

Quando o agente termina por energia esgotada com sujeira alcancavel restante, a causa e energia insuficiente frente ao backtracking
exigido pelo labirinto. [REVISAR: citar um exemplo concreto dos CSVs.]

## 9. Limitacoes e conclusao

Recorte pequeno (32x32) e um unico tipo de mapa; uma unica execucao do agente reativo por cenario (uma semente de politica);
o agente com memoria nao pondera o custo de voltar a regioes ja exploradas; a sujeira e gerada artificialmente.
[REVISAR: conclusao curta com base nas tabelas.]

## 10. Referencias

- Russell, S.; Norvig, P. Artificial Intelligence: A Modern Approach, 4a ed. (capitulos sobre agentes e busca).
- Sturtevant, N. R. Benchmarks for Grid-Based Pathfinding. IEEE Transactions on Computational Intelligence and AI in Games, 2012.
- Moving AI Lab. Grid-Based Path Planning Benchmarks - Maze. https://www.movingai.com/benchmarks/maze/index.html (acesso em [PREENCHER]).

## 11. Contribuicoes individuais

{tabela(["Integrante", "Contribuicao"], [[f"P{i} - [nome]", "[PREENCHER]"] for i in range(1, 6)])}
"""
    SAIDA_MD.write_text(md, encoding="utf-8")
    SAIDA_HTML.write_text(md_para_html(md), encoding="utf-8")
    print("Rascunho salvo em", SAIDA_MD, "e", SAIDA_HTML)


def inline(t):
    t = html.escape(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return re.sub(r"`(.+?)`", r"<code>\1</code>", t)


def md_para_html(md):
    out, linhas, i = [], md.split("\n"), 0
    while i < len(linhas):
        l = linhas[i]
        if l.startswith("```"):
            i += 1; bloco = []
            while not linhas[i].startswith("```"):
                bloco.append(html.escape(linhas[i])); i += 1
            out.append("<pre>" + "\n".join(bloco) + "</pre>")
        elif l.startswith("|"):
            linhas_t = []
            while i < len(linhas) and linhas[i].startswith("|"):
                linhas_t.append(linhas[i]); i += 1
            i -= 1
            out.append("<table border='1' cellspacing='0' cellpadding='4'>")
            for k, t in enumerate(linhas_t):
                if k == 1:
                    continue
                cel = [c.strip() for c in t.strip("|").split("|")]
                tag = "th" if k == 0 else "td"
                out.append("<tr>" + "".join(f"<{tag}>{inline(c)}</{tag}>" for c in cel) + "</tr>")
            out.append("</table>")
        elif l.startswith("# "):
            out.append(f"<h1>{inline(l[2:])}</h1>")
        elif l.startswith("## "):
            out.append(f"<h2>{inline(l[3:])}</h2>")
        elif l.startswith("- "):
            out.append(f"<ul><li>{inline(l[2:])}</li></ul>")
        elif l.startswith("!["):
            alt, src = re.match(r"!\[(.*?)\]\((.*?)\)", l).groups()
            out.append(f"<p><img src='{src}' alt='{html.escape(alt)}' width='600'></p>")
        elif l.startswith("> "):
            out.append(f"<p><b>{inline(l[2:])}</b></p>")
        elif l.strip():
            out.append(f"<p>{inline(l)}</p>")
        i += 1
    return ("<!DOCTYPE html><html lang='pt-BR'><head><meta charset='utf-8'><title>Relatorio</title>"
            "<style>body{font-family:Times New Roman,serif;font-size:12pt;max-width:800px;margin:auto}"
            "table{border-collapse:collapse;font-size:10pt}pre{font-size:9pt;background:#f4f4f4;padding:6px}</style></head><body>"
            + "\n".join(out) + "</body></html>")


if __name__ == "__main__":
    main()
