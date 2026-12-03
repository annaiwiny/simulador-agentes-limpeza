# Simulador de agentes de limpeza - Relatorio tecnico

> **ATENCAO: rascunho gerado com MAPAS SINTETICOS. Nao usar na entrega.**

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

[REVISAR] rode scripts/baixar_mapas.py

Em 25 dos 25 cenarios o recorte tem celulas livres inacessiveis a partir da origem (ex.: maze-teste-0: 443 alcancaveis de 446 livres). A cobertura e a taxa de limpeza usam apenas as alcancaveis.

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
Data: 2026-12-02T21:49:42
Python: 3.13.1
Sistema: Windows-11-10.0.26200-SP0
Maquina: AMD64
Energia inicial: 500
Sementes do ambiente: [0, 1, 2, 3, 4]
Semente da politica: 1000 + semente do ambiente
Mapas: C:\Users\annai\Documents\MINHA PASTA\FACULDADE\ATIVIDADES - MATERIAS\IA\projeto4-agentes-limpeza\projeto4-agentes-limpeza\data\teste
MODO_TESTE (mapas sinteticos): True
```

## 7. Metricas e resultados

| Agente | sujeira_removida (media / dp) | movimentos (media / dp) | energia_gasta (media / dp) | cobertura (media / dp) | taxa_limpeza (media / dp) |
|---|---|---|---|---|---|
| reativo | 4.32 / 2.61 | 495.68 / 2.61 | 500.00 / 0.00 | 0.07 / 0.02 | 0.05 / 0.03 |
| memoria | 71.68 / 2.69 | 428.32 / 2.69 | 500.00 / 0.00 | 0.80 / 0.03 | 0.81 / 0.03 |

Nos 25 cenarios, o agente com memoria removeu em media 71.7 sujeiras (dp 2.7) contra 4.3 (dp 2.6) do reativo. A cobertura media foi 0.80 contra 0.07. [REVISAR: interpretar a diferenca e o desvio-padrao.]

| Mapa | Agente | Sujeira alcancavel (media) | Removida (media) | Cobertura (media) | Energia gasta (media) |
|---|---|---|---|---|---|
| maze-teste-0 | reativo | 88.2 | 4.0 | 0.08 | 500.0 |
| maze-teste-0 | memoria | 88.2 | 71.8 | 0.81 | 500.0 |
| maze-teste-1 | reativo | 88.6 | 5.4 | 0.06 | 500.0 |
| maze-teste-1 | memoria | 88.6 | 70.8 | 0.78 | 500.0 |
| maze-teste-2 | reativo | 88.4 | 3.8 | 0.07 | 500.0 |
| maze-teste-2 | memoria | 88.4 | 71.2 | 0.77 | 500.0 |
| maze-teste-3 | reativo | 88.4 | 5.6 | 0.09 | 500.0 |
| maze-teste-3 | memoria | 88.4 | 72.0 | 0.84 | 500.0 |
| maze-teste-4 | reativo | 88.8 | 2.8 | 0.06 | 500.0 |
| maze-teste-4 | memoria | 88.8 | 72.6 | 0.82 | 500.0 |

![Comparacao entre agentes](../resultados/teste/grafico_comparacao.png)

## 8. Casos de falha

| Agente | Terminou por energia esgotada | Parou por decisao propria | Cenarios com sujeira alcancavel nao removida |
|---|---|---|---|
| reativo | 25 | 0 | 25 |
| memoria | 25 | 0 | 25 |

Pior cenario do agente com memoria: maze-teste-1, semente 0 - removeu 66 de 88 sujeiras alcancaveis, cobertura 0.7878, fim por energia_esgotada.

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
