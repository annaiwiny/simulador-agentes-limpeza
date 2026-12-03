# DADOS.md

- **Nome da base:** Moving AI Lab - Grid-Based Path Planning Benchmarks, colecao *Maze* (`maze512-1-0` a `maze512-1-4`)
- **Responsavel:** Moving AI Lab (Nathan R. Sturtevant)
- **URL:** https://www.movingai.com/benchmarks/maze/index.html  (descricao: https://www.movingai.com/benchmarks/grids.html)
- **Data de acesso:** <!--DATA-->PREENCHER (preenchida automaticamente por `scripts/baixar_mapas.py`; se baixou manualmente, escreva a data)<!--/DATA-->
- **Condicoes de uso:** PREENCHER apos ler a pagina da colecao (citar Sturtevant, 2012). Se nao for permitido redistribuir
  os arquivos, nao os coloque no Git: o script de download basta (o `.gitignore` ja ignora `data/maps/*.map`).
- **Arquivos utilizados:** `maze512-1-0.map` ... `maze512-1-4.map`
- **Registros antes/depois do tratamento:** cada mapa tem 512x512 = 262.144 celulas; usamos o recorte 32x32 = 1.024 celulas
  (linha 0, coluna 0). O numero de celulas livres em cada recorte esta em `data/registro_dados.md`.
- **Hash SHA-256 e tamanho de cada arquivo:** tabela abaixo (preenchida automaticamente por `scripts/baixar_mapas.py`).

<!--REGISTRO-->
PREENCHER: rode `python scripts/baixar_mapas.py` com os mapas reais em data/maps/.
<!--/REGISTRO-->

- **Commit da fonte:** nao se aplica (arquivos baixados diretamente do site, nao de um repositorio Git).

## Dicionario (formato .map)
Cabecalho: `type octile`, `height N`, `width N`, `map`. Depois, N linhas de N caracteres:

| simbolo | significado na fonte | neste projeto |
|---|---|---|
| `.` | terreno transitavel | livre |
| `G` | terreno transitavel | livre |
| `@` `O` | fora do mapa/bloqueado | obstaculo |
| `T` | arvore (intransitavel) | obstaculo |
| `S` `W` | pantano / agua | obstaculo (tratamos todo nao transitavel simples como obstaculo) |

(Confirme os simbolos presentes nos seus arquivos abrindo-os num editor de texto.)

## Tratamento
Recorte 32x32 sem redesenhar obstaculos. Sujeira (20% das celulas livres) e posicao inicial sao gerados pela equipe
com sementes 0 a 4 (dados **gerados**, complementam a fonte externa).

## Reproducao
`python scripts/baixar_mapas.py` baixa os arquivos e gera `data/registro_dados.md`.
