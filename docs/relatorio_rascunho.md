# Simulador de agentes de limpeza - Relatorio tecnico

**Projeto 4** - Inteligencia Artificial - UFC Campus Crateus - Prof. Wellington Franco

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

| arquivo | URL | data de acesso | bytes | SHA-256 | celulas livres (512x512) | celulas livres (recorte 32x32) |
|---|---|---|---|---|---|---|
| maze512-1-0.map | ja existia localmente | 2026-12-02 | 262693 | 4a053733e15477598968ae98fa1508d8a14d6181bcb3d79ca26c427904acc985 | 131071 de 262144 | 503 de 1024 |
| maze512-1-1.map | ja existia localmente | 2026-12-02 | 262693 | 1e20f986e3335cbaaee0d6d8804924153eaf5a1bb0d70ae1ef8ce877805d9131 | 131071 de 262144 | 503 de 1024 |
| maze512-1-2.map | ja existia localmente | 2026-12-02 | 262693 | 39b321c58dbebe60df26f1e799c2b93c03c14fa188e6920a9dca4e34307b40da | 131071 de 262144 | 502 de 1024 |
| maze512-1-3.map | ja existia localmente | 2026-12-02 | 262693 | 4d8b36fa6469edca22c99e7c84acceb473a1cf0c19309c38686ccfe8e756253b | 131071 de 262144 | 505 de 1024 |
| maze512-1-4.map | ja existia localmente | 2026-12-02 | 262693 | b4cb39c7b3b13625e7129f958977c74970f2a6dd3892690621e22cb83a9cd077 | 131071 de 262144 | 506 de 1024 |


Em 25 dos 25 cenarios o recorte tem celulas livres inacessiveis a partir da origem (ex.: maze512-1-0: 427 alcancaveis de 503 livres). A cobertura e a taxa de limpeza usam apenas as alcancaveis.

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
Data: 2026-12-02T22:31:28
Python: 3.13.1
Sistema: Windows-11-10.0.26200-SP0
Maquina: AMD64
Energia inicial: 500
Sementes do ambiente: [0, 1, 2, 3, 4]
Semente da politica: 1000 + semente do ambiente
Mapas: C:\Users\annai\Documents\MINHA PASTA\FACULDADE\ATIVIDADES - MATERIAS\IA\projeto4-agentes-limpeza\projeto4-agentes-limpeza\data\maps
MODO_TESTE (mapas sinteticos): False
```

## 7. Metricas e resultados

| Agente | sujeira_removida (media / dp) | movimentos (media / dp) | energia_gasta (media / dp) | cobertura (media / dp) | taxa_limpeza (media / dp) |
|---|---|---|---|---|---|
| reativo | 5.92 / 2.78 | 494.08 / 2.78 | 500.00 / 0.00 | 0.13 / 0.06 | 0.10 / 0.05 |
| memoria | 49.60 / 8.71 | 435.76 / 17.23 | 485.36 / 20.15 | 0.83 / 0.16 | 0.83 / 0.17 |

Nos 25 cenarios, o agente com memoria removeu em media 49.6 sujeiras (dp 8.7) contra 5.9 (dp 2.8) do reativo. A cobertura media foi 0.83 contra 0.13. [REVISAR: interpretar a diferenca e o desvio-padrao.]

| Mapa | Agente | Sujeira alcancavel (media) | Removida (media) | Cobertura (media) | Energia gasta (media) |
|---|---|---|---|---|---|
| maze512-1-0 | reativo | 86.6 | 6.6 | 0.09 | 500.0 |
| maze512-1-0 | memoria | 86.6 | 47.6 | 0.58 | 500.0 |
| maze512-1-1 | reativo | 50.2 | 5.6 | 0.15 | 500.0 |
| maze512-1-1 | memoria | 50.2 | 50.2 | 1.00 | 476.2 |
| maze512-1-2 | reativo | 79.4 | 6.0 | 0.09 | 500.0 |
| maze512-1-2 | memoria | 79.4 | 64.0 | 0.77 | 500.0 |
| maze512-1-3 | reativo | 40.6 | 5.4 | 0.18 | 500.0 |
| maze512-1-3 | memoria | 40.6 | 40.6 | 1.00 | 450.6 |
| maze512-1-4 | reativo | 58.6 | 6.0 | 0.14 | 500.0 |
| maze512-1-4 | memoria | 58.6 | 45.6 | 0.80 | 500.0 |

![Comparacao entre agentes](../resultados/oficial/grafico_comparacao.png)

## 8. Casos de falha

| Agente | Terminou por energia esgotada | Parou por decisao propria | Cenarios com sujeira alcancavel nao removida |
|---|---|---|---|
| reativo | 25 | 0 | 25 |
| memoria | 15 | 10 | 15 |

Pior cenario do agente com memoria: maze512-1-0, semente 2 - removeu 41 de 81 sujeiras alcancaveis, cobertura 0.5902, fim por energia_esgotada.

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

| Integrante | Contribuicao |
|---|---|
| P1 - [nome] | [PREENCHER] |
| P2 - [nome] | [PREENCHER] |
| P3 - [nome] | [PREENCHER] |
| P4 - [nome] | [PREENCHER] |
| P5 - [nome] | [PREENCHER] |
