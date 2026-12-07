# Projeto 4 - Simulador de Agentes de Limpeza

Trabalho final de Inteligencia Artificial - UFC Campus Crateus - Prof. Wellington Franco.

**Integrantes:** 
Anna Iwiny Alves Andrade - 540134 | Alycia Alves Andrade - 536593 | Cícero Artagnaldo Coelho Vale - 500660 | Érico Portela Viana Filho - 565539 | Maria Larissa Rodrigues do Nascimento - 554982
  |  **Tema definido 4** - Simulador de agentes de limpeza


## Problema
Dois agentes limpam labirintos em grade (recortes 32x32 dos mapas `maze512-1-0..4` do Moving AI Lab)
com energia limitada (500). Cada movimento ou limpeza custa 1; observar nao custa. O agente ve apenas
sua posicao, a sujeira da celula atual e se as 4 vizinhas sao obstaculos.
Publico-alvo: estudantes/professor de IA (prototipo academico).

## Tecnicas
- **Agente reativo simples**: limpa se há sujeira, senão anda numa direção livre aleatoria.
- **Agente baseado em modelo e objetivo**: memoria de celulas observadas/visitadas e **BFS** (implementada
  pela equipe, `src/busca.py`) ate a fronteira de exploracao mais proxima.
- Avaliador separado (`src/avaliador.py`) calcula sujeira alcancavel e cobertura; os agentes nunca o acessam.

## Requisitos
Python 3.10 ou superior. Nenhuma biblioteca obrigatoria; `matplotlib` e opcional (grafico PNG).

## Comando unico
`python executar_tudo.py` baixa os mapas, roda testes, experimento, gera evidencias e o rascunho do relatorio
(`docs/relatorio_rascunho.html`). Detalhes abaixo.

## Instalacao (passo a passo)
```
cd projeto4-agentes-limpeza
python -m venv .venv
# Linux/Mac: source .venv/bin/activate     Windows: .venv\Scripts\activate
pip install -r requirements.txt
python scripts/baixar_mapas.py        # baixa os 5 mapas reais + calcula SHA-256 (precisa de internet)
python -m unittest discover -s tests -v   # testes de aceitacao
python rodar_experimento.py           # 25 cenarios x 2 agentes -> resultados/oficial/
python iniciar.py                     # abre a interface em http://127.0.0.1:8000
```
Sem internet (apenas para treinar): `python scripts/gerar_mapas_teste.py` e depois rodar com
`USAR_MAPAS_TESTE=1` (Windows PowerShell: `$env:USAR_MAPAS_TESTE=1`). Esses mapas sao SINTETICOS e
seus resultados ficam em `resultados/teste/`; **nunca use na entrega**.

## Uso da interface
1. Escolha mapa, agente, energia e sementes e clique em *Carregar / reiniciar*.
2. *Executar*, *Pausar* ou *Avancar 1 passo*. Esquerda: ambiente real; direita: o que o agente sabe.
3. Ao terminar, a execucao e salva no historico (SQLite). *Ver historico* / *Exportar historico (CSV)*.
4. *Rodar os 25 cenarios* executa o experimento completo e mostra media (desvio-padrao).

## Estrutura
```
config.py            parametros do enunciado (energia 500, 20%, sementes 0-4, recorte 32x32)
src/mapa.py          leitura do .map e recorte 32x32
src/ambiente.py      regras, energia, sujeira, percepcao
src/agentes.py       agente reativo e agente com memoria
src/busca.py         BFS e alcancabilidade
src/avaliador.py     metricas globais (so o avaliador usa)
src/simulacao.py     liga ambiente + agente
src/banco.py         persistencia SQLite e exportacao CSV
src/experimento.py   25 cenarios, tabelas, grafico, ambiente computacional
src/servidor.py      servidor web local + web/index.html (interface)
scripts/             baixar_mapas.py, gerar_mapas_teste.py, demo_memoria.py
tests/               casos de aceitacao
docs/                PEAS.md e modelo do relatorio
verificacoes/        roteiro de verificacao e evidencias
```

## Decisoes de projeto (documentadas)
- Simbolos: `.` e `G` livres; qualquer outro = obstaculo.
- Posicao inicial: primeira celula livre em ordem de leitura. Sujeira: `round(0.2 * livres)` celulas sorteadas
  com `random.Random(semente)`, podendo incluir a celula inicial.
- Mover contra parede nao move, **gasta 1 energia** e e contado em `tentativas_bloqueadas`.
- Cobertura = celulas livres visitadas / celulas livres alcancaveis a partir da origem.
- Semente da politica = 1000 + semente do ambiente (registrada separadamente). O agente com memoria e deterministico.
- Desempate: direcoes na ordem CIMA, DIREITA, BAIXO, ESQUERDA (BFS e escolha aleatoria sobre essa lista).
- Fim da simulacao: energia zero, ou o agente com memoria escolhe PARAR quando nao ha mais fronteira.

## Dados e licenca
Ver `DADOS.md`. Ferramentas de apoio: `USO_DE_FERRAMENTAS.md`.
