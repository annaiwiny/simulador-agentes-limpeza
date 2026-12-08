# DADOS.md

- **Nome da base:** Moving AI Lab – Grid-Based Path Planning Benchmarks, coleção *Maze* (`maze512-1-0` a `maze512-1-4`)
- **Responsável:** Moving AI Lab (Nathan R. Sturtevant)
- **URL da coleção:** https://www.movingai.com/benchmarks/maze/index.html (descrição geral: https://www.movingai.com/benchmarks/grids.html)
- **URL dos arquivos:** `https://www.movingai.com/benchmarks/maze/maze512-1-N.map.zip`, com N de 0 a 4 (cada zip contém o `.map`)
- **Data de acesso:** 2026-12-07
- **Condições de uso:** a página da coleção não declara licença nem condições de uso. A referência bibliográfica sugerida pelo
  fornecedor é Sturtevant (2012), citada no relatório e abaixo. Como não há permissão explícita de redistribuição, os arquivos
  `.map` **não são versionados no Git** (`.gitignore`); cada pessoa os obtém na fonte, e o `scripts/baixar_mapas.py` automatiza isso.
- **Arquivos utilizados:** `maze512-1-0.map`, `maze512-1-1.map`, `maze512-1-2.map`, `maze512-1-3.map`, `maze512-1-4.map`
  (em `data/maps/`). Foram usados os arquivos de mapa; os arquivos de cenário (`.scen`) não são usados.
- **Registros antes/depois do tratamento:** antes, cada mapa tem 512x512 = 262.144 células (131.071 livres). Depois do recorte,
  cada mapa tem 32x32 = 1.024 células, das quais 503, 503, 502, 505 e 506 são livres (tabela abaixo). Em cada recorte, apenas
  parte das células livres é alcançável a partir da origem (215 a 427); isso é calculado pelo avaliador a cada execução.
- **Commit da fonte:** não se aplica (arquivos baixados diretamente do site, e não de um repositório Git).
- **Hash SHA-256 e tamanho de cada arquivo:** tabela abaixo.

<!--REGISTRO-->
| arquivo | URL | data de acesso | bytes | SHA-256 | celulas livres (512x512) | celulas livres (recorte 32x32) |
|---|---|---|---|---|---|---|
| maze512-1-0.map | https://www.movingai.com/benchmarks/maze/maze512-1-0.map.zip | 2026-12-08 | 262693 | 4a053733e15477598968ae98fa1508d8a14d6181bcb3d79ca26c427904acc985 | 131071 de 262144 | 503 de 1024 |
| maze512-1-1.map | https://www.movingai.com/benchmarks/maze/maze512-1-1.map.zip | 2026-12-08 | 262693 | 1e20f986e3335cbaaee0d6d8804924153eaf5a1bb0d70ae1ef8ce877805d9131 | 131071 de 262144 | 503 de 1024 |
| maze512-1-2.map | https://www.movingai.com/benchmarks/maze/maze512-1-2.map.zip | 2026-12-08 | 262693 | 39b321c58dbebe60df26f1e799c2b93c03c14fa188e6920a9dca4e34307b40da | 131071 de 262144 | 502 de 1024 |
| maze512-1-3.map | https://www.movingai.com/benchmarks/maze/maze512-1-3.map.zip | 2026-12-08 | 262693 | 4d8b36fa6469edca22c99e7c84acceb473a1cf0c19309c38686ccfe8e756253b | 131071 de 262144 | 505 de 1024 |
| maze512-1-4.map | https://www.movingai.com/benchmarks/maze/maze512-1-4.map.zip | 2026-12-08 | 262693 | b4cb39c7b3b13625e7129f958977c74970f2a6dd3892690621e22cb83a9cd077 | 131071 de 262144 | 506 de 1024 |
<!--/REGISTRO-->

(O hash é do arquivo `.map` já extraído do `.zip`.)

## Dicionário de atributos (formato .map)
Cabeçalho: `type octile`, `height 512`, `width 512`, `map`. Depois, 512 linhas de 512 caracteres, um por célula.

| símbolo | significado na fonte | neste projeto |
|---|---|---|
| `.` | terreno transitável | livre |
| `@` | fora do mapa / bloqueado (parede) | obstáculo |
| `G` | terreno transitável (previsto no formato) | livre |
| qualquer outro | previsto no formato (`O`, `T`, `S`, `W`) | obstáculo |

Nos arquivos desta coleção aparecem apenas `.` e `@`.

## Tratamento e reprodução do recorte
1. `src/mapa.py` valida o cabeçalho (`type octile`, `height`, `width`) e a quantidade de linhas, e lê a grade.
2. Recorte de 32x32 a partir da linha 0, coluna 0 (`LADO_RECORTE = 32` em `config.py`), sem redesenhar obstáculos.
3. A posição inicial do agente é a primeira célula livre em ordem de leitura (linha a linha, da esquerda para a direita).
4. A sujeira ocupa `round(0,20 × células livres)` células livres, sorteadas com `random.Random(semente)` e sementes 0 a 4
   (`SEMENTES_AMBIENTE`). A sujeira e a posição inicial são dados **gerados** pela equipe, e complementam a fonte externa.
5. Para reproduzir: `python scripts/baixar_mapas.py` baixa os arquivos, extrai os `.map` do zip e atualiza esta tabela;
   depois, `python rodar_experimento.py` refaz os 25 cenários por agente. Se o download automático falhar, baixe os 5 arquivos
   na coluna **Map** da página da coleção, extraia e coloque em `data/maps/`.

## Referência
Sturtevant, N. R. Benchmarks for Grid-Based Pathfinding. *IEEE Transactions on Computational Intelligence and AI in Games*,
4(2):144–148, 2012. Fonte: Moving AI Lab, https://www.movingai.com/benchmarks/grids.html (acesso em 2026-12-07).
