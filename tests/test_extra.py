"""Testes da explicacao do resultado e das rotas usadas pela interface."""
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.mapa import mapa_de_texto
from src.simulacao import simular
from src.explicacao import explicar
from src import servidor

ILHA = ["#######", "#..#..#", "#######"]


class TestExplicacao(unittest.TestCase):
    def test_explica_area_inalcancavel(self):
        r = simular(mapa_de_texto("i", ILHA), "memoria", 100, 0)
        texto = " ".join(explicar(r))
        self.assertIn("parou", texto)
        self.assertEqual(r["celulas_alcancaveis"], 2)

    def test_explica_energia_esgotada(self):
        r = simular(mapa_de_texto("i", ["#########", "#.......#", "#########"]), "memoria", 2, 0)
        self.assertIn("energia acabou", " ".join(explicar(r)))


class TestServidor(unittest.TestCase):
    def test_passo_sem_cenario_da_erro_claro(self):
        servidor.SESSAO = None
        with self.assertRaises(ValueError) as e:
            servidor.passos(1)
        self.assertIn("Carregue um cenario", str(e.exception))

    def test_energia_invalida(self):
        for valor in ("0", "", "abc"):
            with self.assertRaises(ValueError):
                servidor.novo({"mapa": "x", "agente": "memoria", "energia": valor, "sem_amb": "0"})


if __name__ == "__main__":
    unittest.main()
