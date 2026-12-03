# PEAS, observacoes, acoes e medida de desempenho

**Performance (medida):** sujeira removida (principal), com energia gasta, movimentos e cobertura como medidas auxiliares.
Compara-se tambem com a sujeira alcancavel (calculada so pelo avaliador).

**Environment (ambiente):** grade 32x32 (recorte de labirinto), 4 direcoes, obstaculos, sujeira em 20% das celulas livres,
parcialmente observavel, estatico (a sujeira so muda quando limpa), deterministico (dada a semente), de agente unico.

**Actuators (atuadores / acoes):** CIMA, DIREITA, BAIXO, ESQUERDA, LIMPAR e PARAR (encerrar). Cada uma, exceto PARAR, custa 1 de energia.

**Sensors (observacoes):** posicao propria; sujeira na celula atual; se cada uma das 4 vizinhas e obstaculo. Nao ha mapa
completo, nem localizacao de sujeira distante, nem leitura de energia pelo agente.

## Agentes
- Reativo: regra condicao-acao. Se ha sujeira, LIMPAR; senao, direcao livre aleatoria (semente da politica). Se nao ha direcao livre, PARAR.
- Baseado em modelo/objetivo: mantem `livres`, `paredes`, `visitadas`, `limpas`. Objetivo: alcancar a fronteira (celula conhecida,
  livre e nao visitada) mais proxima, planejada com BFS sobre o mapa conhecido. Sem fronteira: PARAR.
- Desempate: ordem CIMA, DIREITA, BAIXO, ESQUERDA.

## Por que a memoria ajuda
O reativo repete celulas e entra varias vezes em becos sem saida; o agente com memoria nao revisita e planeja o caminho
mais curto ate o proximo ponto novo (veja `scripts/demo_memoria.py` e o teste `test_memoria_melhora_decisao_no_pente`).
