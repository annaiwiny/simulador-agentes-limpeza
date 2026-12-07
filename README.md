# Projeto 4 – Simulador de Agentes de Limpeza

Trabalho final de Inteligência Artificial – UFC Campus Crateús – Prof. Wellington Franco
**Tema definido:** 4 – Simulador de agentes de limpeza

**Integrantes:** Anna Iwiny Alves Andrade (540134) | Alycia Alves Andrade (536593) | Cícero Artagnaldo Coelho Vale (500660) | Érico Portela Viana Filho (565539) | Maria Larissa Rodrigues do Nascimento (554982)

## O que o projeto faz
Dois agentes (reativo simples e baseado em modelo com memória + BFS) limpam labirintos 32x32 recortados dos
mapas `maze512-1-0` a `maze512-1-4` do Moving AI Lab, com 500 de energia e visão apenas das células vizinhas.
Há interface web, histórico em SQLite e experimento com 5 mapas x 5 sementes x 2 agentes.

## Requisitos
Python 3.10 ou superior e navegador web. Nenhuma biblioteca obrigatória; `matplotlib` é opcional
(só para o gráfico PNG): `pip install -r requirements.txt`.
Use `python` no Windows e `python3` no Linux/Mac, se necessário.

## Primeira execução
Abra o terminal na pasta do projeto e rode:

```
python executar_tudo.py
python iniciar.py
```

O primeiro comando baixa os mapas (com SHA-256 registrado), roda os testes e o experimento e salva os resultados
em `resultados/oficial/`. O segundo abre a interface em http://127.0.0.1:8000.

Se o download falhar: baixe `maze512-1-0` a `maze512-1-4` na coluna **Map** de
https://www.movingai.com/benchmarks/maze/index.html (vêm em `.zip`), extraia e coloque os 5 `.map` em
`data/maps/`; depois rode `python executar_tudo.py` de novo.

## Execuções seguintes
```
python iniciar.py                                   # abrir a interface
python -m unittest discover -s tests -v             # testes de aceitação
python rodar_experimento.py                         # refazer o experimento
```

## Uso da interface
Escolha mapa, agente, energia e sementes, clique em *Carregar cenário* e depois em *Executar*
(ou *Avançar 1 passo*). À esquerda está o ambiente real; à direita, o que o agente conhece.
Ao terminar, a execução é salva no histórico, que pode ser consultado e exportado em CSV na própria página.

## Dados e ferramentas
Fonte, data de acesso, hashes e tratamento dos dados: `DADOS.md`. Bibliotecas e uso de IA: `USO_DE_FERRAMENTAS.md`.
Os `.map` não são versionados no Git; `scripts/baixar_mapas.py` os obtém.
