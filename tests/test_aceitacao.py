"""Casos de aceitacao da Questao 4. Rodar: python -m unittest discover -s tests -v
(os testes que usam mapas reais sao ignorados se data/maps estiver vazio)."""
import ast, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.mapa import mapa_de_texto, carregar_recorte, ErroMapa
from src.ambiente import Ambiente, Percepcao
from src.agentes import AgenteReativo, AgenteModelo
from src.simulacao import simular, Sessao
from src.busca import bfs, alcancaveis
from src.constantes import *

CORREDOR = ["#####", "#...#", "#####"]
PENTE = ["###############", "#.............#", "#.#.#.#.#.#.#.#",
         "#.#.#.#.#.#.#.#", "#.#.#.#.#.#.#.#", "###############"]
ILHA = ["#######", "#..#..#", "#######"]   # a segunda parte e inalcancavel


class TestAmbiente(unittest.TestCase):
    def test_movimento_bloqueado_nao_atravessa_parede(self):
        a = Ambiente(mapa_de_texto("c", CORREDOR), 10, 0)
        pos = a.pos
        a.executar(CIMA)
        self.assertEqual(a.pos, pos)
        self.assertEqual(a.tentativas_bloqueadas, 1)

    def test_energia_zero_encerra(self):
        a = Ambiente(mapa_de_texto("c", CORREDOR), 2, 0)
        a.executar(DIREITA); a.executar(DIREITA)
        self.assertTrue(a.terminou); self.assertEqual(a.motivo, "energia_esgotada")
        pos, energia = a.pos, a.energia
        a.executar(ESQUERDA)                      # apos o fim, nada muda
        self.assertEqual((a.pos, a.energia), (pos, energia))

    def test_limpar_celula_limpa_nao_pontua(self):
        a = Ambiente(mapa_de_texto("c", CORREDOR), 10, 0, densidade=0.0)
        a.executar(LIMPAR)
        self.assertEqual(a.removida, 0); self.assertEqual(a.energia, 9)

    def test_limpar_suja_pontua_uma_vez(self):
        a = Ambiente(mapa_de_texto("c", CORREDOR), 10, 0, densidade=1.0)
        a.executar(LIMPAR); a.executar(LIMPAR)
        self.assertEqual(a.removida, 1)

    def test_reiniciar_reproduz_cenario(self):
        m = mapa_de_texto("p", PENTE)
        a = Ambiente(m, 50, 3)
        antes = (a.pos, set(a.sujeira), a.energia)
        a.executar(DIREITA); a.executar(LIMPAR); a.reset()
        self.assertEqual((a.pos, set(a.sujeira), a.energia), antes)
        self.assertEqual(simular(m, "reativo", 50, 3, 9), simular(m, "reativo", 50, 3, 9))

    def test_mesma_semente_mesma_sujeira_e_20_por_cento(self):
        m = mapa_de_texto("p", PENTE)
        a, b = Ambiente(m, 50, 1), Ambiente(m, 50, 1)
        self.assertEqual(a.sujeira, b.sujeira)
        self.assertEqual(len(a.sujeira), round(0.2 * len(m.celulas_livres())))

    def test_agente_comeca_na_primeira_celula_livre_em_ordem_de_leitura(self):
        self.assertEqual(Ambiente(mapa_de_texto("p", PENTE), 5, 0).pos, (1, 1))

    def test_percepcao_so_tem_vizinhas(self):
        p = Ambiente(mapa_de_texto("c", CORREDOR), 5, 0).percepcao()
        self.assertEqual(p.bloqueado, {CIMA: True, DIREITA: False, BAIXO: True, ESQUERDA: True})

    def test_energia_invalida(self):
        with self.assertRaises(ValueError):
            Ambiente(mapa_de_texto("c", CORREDOR), 0, 0)


class TestAgentes(unittest.TestCase):
    def test_agente_nao_importa_ambiente(self):
        fonte = (Path(__file__).resolve().parent.parent / "src" / "agentes.py").read_text()
        mods = [n.module for n in ast.walk(ast.parse(fonte)) if isinstance(n, ast.ImportFrom)]
        mods += [a.name for n in ast.walk(ast.parse(fonte)) if isinstance(n, ast.Import) for a in n.names]
        for proibido in ("src.ambiente", "src.avaliador", "src.simulacao"):
            self.assertNotIn(proibido, mods)

    def test_agentes_funcionam_so_com_percepcao_falsa(self):
        p = Percepcao((1, 1), False, {CIMA: True, DIREITA: False, BAIXO: True, ESQUERDA: True})
        self.assertEqual(AgenteReativo(0).agir(p), DIREITA)
        self.assertEqual(AgenteModelo(0).agir(p), DIREITA)

    def test_reativo_limpa_se_ha_sujeira(self):
        p = Percepcao((1, 1), True, {d: False for d in ORDEM_DIRECOES})
        self.assertEqual(AgenteReativo(0).agir(p), LIMPAR)

    def test_bfs_menor_caminho_e_sem_caminho(self):
        livre = lambda x: x in {(0, 0), (0, 1), (0, 2), (1, 2)}
        self.assertEqual(bfs((0, 0), lambda x: x == (1, 2), livre), [(0, 1), (0, 2), (1, 2)])
        self.assertIsNone(bfs((0, 0), lambda x: x == (5, 5), livre))

    def test_memoria_deterministica(self):
        m = mapa_de_texto("p", PENTE)
        self.assertEqual(simular(m, "memoria", 150, 0, 1), simular(m, "memoria", 150, 0, 2) | {"semente_politica": 1})

    def test_memoria_melhora_decisao_no_pente(self):
        m = mapa_de_texto("pente", PENTE)
        mem_vence = 0
        for sem in range(5):
            r, mm = simular(m, "reativo", 150, sem, 1000 + sem), simular(m, "memoria", 150, sem, 1000 + sem)
            self.assertGreaterEqual(mm["sujeira_removida"], r["sujeira_removida"])
            mem_vence += mm["sujeira_removida"] > r["sujeira_removida"]
        self.assertGreaterEqual(mem_vence, 4)


class TestFalhas(unittest.TestCase):
    def test_area_inacessivel_nao_conta_como_alcancavel(self):
        r = simular(mapa_de_texto("ilha", ILHA), "memoria", 50, 0, 0)
        self.assertEqual(r["celulas_alcancaveis"], 2)
        self.assertLess(r["celulas_alcancaveis"], r["celulas_livres"])
        self.assertEqual(r["cobertura"], 1.0)

    def test_energia_insuficiente(self):
        r = simular(mapa_de_texto("p", PENTE), "memoria", 5, 0, 0)
        self.assertEqual(r["motivo_fim"], "energia_esgotada")
        self.assertLess(r["cobertura"], 1.0)

    def test_memoria_para_quando_nao_ha_mais_o_que_explorar(self):
        r = simular(mapa_de_texto("c", CORREDOR), "memoria", 500, 0, 0)
        self.assertEqual(r["motivo_fim"], "agente_parou")


class TestMapa(unittest.TestCase):
    def test_arquivo_inexistente_e_cabecalho_invalido(self):
        with self.assertRaises(ErroMapa):
            carregar_recorte("nao_existe.map")
        tmp = Path(__file__).parent / "_ruim.map"
        tmp.write_text("lixo\nsem\ncabecalho\n")
        try:
            with self.assertRaises(ErroMapa):
                carregar_recorte(tmp)
        finally:
            tmp.unlink()

    def test_recorte_32x32_dos_mapas_reais(self):
        arqs = sorted((Path(__file__).resolve().parent.parent / "data" / "maps").glob("*.map"))
        if not arqs:
            self.skipTest("mapas reais ainda nao baixados (rode scripts/baixar_mapas.py)")
        for a in arqs:
            m = carregar_recorte(a)
            self.assertEqual((m.linhas, m.colunas), (32, 32))


if __name__ == "__main__":
    unittest.main()
