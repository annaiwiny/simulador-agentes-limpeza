# Verificacoes (entrada, saida esperada, evidencia)

Salve prints/saidas em `verificacoes/evidencias/`.

| # | Caso | Como executar | Saida esperada |
|---|---|---|---|
| 1 | Principal | `python iniciar.py`; mapa maze512-1-0, agente memoria, energia 500, semente 0; Executar | Mapas lado a lado; energia diminui; ao fim, execucao aparece no historico |
| 2 | Entrada invalida | Na interface, energia 0 (ou vazia) e Carregar | Mensagem vermelha: "A energia inicial deve ser pelo menos 1." (ou "...numeros inteiros.") |
| 3 | Caso-limite: energia insuficiente | Energia 20, qualquer agente | Fim por "energia esgotada" com cobertura baixa |
| 4 | Caso-limite: area inacessivel | Conferir no CSV `celulas_alcancaveis < celulas_livres` | cobertura calculada so sobre alcancaveis |
| 5 | Parede | `python -m unittest tests.test_aceitacao.TestAmbiente.test_movimento_bloqueado_nao_atravessa_parede -v` | OK |
| 6 | Reinicio reproduz | teste `test_reiniciar_reproduz_cenario` | OK |
| 7 | Memoria melhora decisao | `python scripts/demo_memoria.py` | memoria remove mais sujeira gastando menos energia |
| 8 | Mapa ausente | Apagar um .map e abrir a interface | Mensagem clara com o comando de download |
