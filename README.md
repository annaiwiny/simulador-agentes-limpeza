# Projeto 4 – Simulador de Agentes de Limpeza

Trabalho final de Inteligência Artificial – UFC Campus Crateús – Prof. Wellington Franco
**Tema definido:** 4 – Simulador de agentes de limpeza

## Integrantes
Anna Iwiny Alves Andrade (540134) | Alycia Alves Andrade (536593) | Cícero Artagnaldo Coelho Vale (500660) | Érico Portela Viana Filho (565539) | Maria Larissa Rodrigues do Nascimento (554982)

## Problema e público-alvo
Em um labirinto em grade com energia limitada (500), um agente de limpeza vê apenas a própria célula e as quatro
vizinhas (ambiente parcialmente observável) e precisa decidir para onde ir, quando limpar e quando parar.
Público-alvo: estudantes e professor de IA, como protótipo para comparar estratégias de agentes.

## Técnicas de IA
- **Agente reativo simples:** limpa se há sujeira; senão, escolhe aleatoriamente uma direção livre.
- **Agente baseado em modelo e objetivo:** guarda o que já observou e usa **BFS** (busca em largura) para chegar à
  fronteira de exploração mais próxima; para quando não há mais fronteira.
- Comparação em 5 mapas x 5 sementes x 2 agentes (25 cenários por agente), com as métricas de sujeira removida,
  movimentos, energia gasta e cobertura.

## Fonte dos dados
Mapas `maze512-1-0` a `maze512-1-4` do Moving AI Lab (Sturtevant, 2012):
https://www.movingai.com/benchmarks/maze/index.html. Usamos o recorte 32x32 a partir da linha 0, coluna 0.
A sujeira e a posição inicial são geradas pela equipe com sementes. Detalhes, data de acesso e SHA-256: `DADOS.md`.
Os `.map` não ficam no Git; `scripts/baixar_mapas.py` os obtém.

## Requisitos
Python 3.10 ou superior e navegador web. A única dependência externa é o `matplotlib>=3.7` (opcional, só para o
gráfico PNG): `pip install -r requirements.txt`. Use `python` no Windows e `python3` no Linux/Mac, se necessário.

## Instalação e primeira execução
Abra o terminal na pasta do projeto e rode:

```
python executar_tudo.py
```

Esse comando baixa os mapas, roda os testes e o experimento e salva os resultados em `resultados/oficial/`.
Se o download falhar: baixe `maze512-1-0` a `maze512-1-4` na coluna **Map** do site acima (vêm em `.zip`), extraia
e coloque os 5 `.map` em `data/maps/`; depois rode o comando de novo.

## Iniciar a interface
```
python iniciar.py
```
Abre http://127.0.0.1:8000. (Porta ocupada: `python iniciar.py 8001`.) Nas execuções seguintes basta este comando.

## Uso da interface
Escolha mapa, agente, energia e sementes, clique em *Carregar cenário* e depois em *Executar* (ou *Avançar 1 passo*).
À esquerda está o ambiente real; à direita, o que o agente conhece. Ao terminar, aparece a explicação do resultado
e a execução é salva no histórico (SQLite), que pode ser exportado em CSV na própria página.

## Outros comandos
```
python -m unittest discover -s tests -v     # testes de aceitação
python rodar_experimento.py                  # refazer o experimento
```

## Documentos
`DADOS.md` (dados), `USO_DE_FERRAMENTAS.md` (bibliotecas e uso de IA), `docs/PEAS.md` (modelagem do agente),
`docs/relatorio.pdf` (relatório técnico) e `verificacoes/` (evidências dos casos de teste).
