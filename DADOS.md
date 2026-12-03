# DADOS.md

- **Nome da base:** Moving AI Lab - Grid-Based Path Planning Benchmarks, colecao *Maze* (`maze512-1-0` a `maze512-1-4`)
- **Responsavel:** Moving AI Lab (Nathan R. Sturtevant)
- **URL:** https://www.movingai.com/benchmarks/maze/index.html  (descricao: https://www.movingai.com/benchmarks/grids.html)
- **Data de acesso:** <!--DATA-->2026-12-02<!--/DATA-->
- **Condicoes de uso:** PREENCHER apos ler a pagina da colecao (citar Sturtevant, 2012). Se nao for permitido redistribuir
  os arquivos, nao os coloque no Git: o script de download basta (o `.gitignore` ja ignora `data/maps/*.map`).
- **Arquivos utilizados:** `maze512-1-0.map` ... `maze512-1-4.map`
- **Registros antes/depois do tratamento:** cada mapa tem 512x512 = 262.144 celulas; usamos o recorte 32x32 = 1.024 celulas
  (linha 0, coluna 0). O numero de celulas livres em cada recorte esta em `data/registro_dados.md`.
- **Hash SHA-256 e tamanho de cada arquivo:** tabela abaixo (preenchida automaticamente por `scripts/baixar_mapas.py`).

<!--REGISTRO-->
| arquivo | URL | data de acesso | bytes | SHA-256 | celulas livres (512x512) | celulas livres (recorte 32x32) |
|---|---|---|---|---|---|---|
| maze512-1-0.map | ja existia localmente | 2026-12-02 | 262693 | 4a053733e15477598968ae98fa1508d8a14d6181bcb3d79ca26c427904acc985 | 131071 de 262144 | 503 de 1024 |
| maze512-1-1.map | ja existia localmente | 2026-12-02 | 262693 | 1e20f986e3335cbaaee0d6d8804924153eaf5a1bb0d70ae1ef8ce877805d9131 | 131071 de 262144 | 503 de 1024 |
| maze512-1-2.map | ja existia localmente | 2026-12-02 | 262693 | 39b321c58dbebe60df26f1e799c2b93c03c14fa188e6920a9dca4e34307b40da | 131071 de 262144 | 502 de 1024 |
| maze512-1-3.map | ja existia localmente | 2026-12-02 | 262693 | 4d8b36fa6469edca22c99e7c84acceb473a1cf0c19309c38686ccfe8e756253b | 131071 de 262144 | 505 de 1024 |
| maze512-1-4.map | ja existia localmente | 2026-12-02 | 262693 | b4cb39c7b3b13625e7129f958977c74970f2a6dd3892690621e22cb83a9cd077 | 131071 de 262144 | 506 de 1024 |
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
