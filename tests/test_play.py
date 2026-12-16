"""Executar com src no PYTHONPATH."""
import unittest
from unittest.mock import patch

from interactions.body_direction import direcao_corpo
from pet.playing import Playing
from config import PLAY_INTERVALO


class TestPlay(unittest.TestCase):
    def test_posicao(self):
        self.assertIsNone(direcao_corpo(None))
        for x, lado in ((0.25, -1), (0.5, 0), (0.75, 1)):
            self.assertEqual(direcao_corpo([(x, 0), (x-.1, .2), (x+.1, .2)]), lado)

    def test_recentrar(self):
        jogo = Playing()
        jogo.mudar("WAIT_CENTER", 0)
        for t, pos in enumerate((1, 1, 0, None, 0)):
            jogo.update(t, pos)
            self.assertEqual(jogo.fase, "WAIT_CENTER")
        jogo.update(5, 0)
        self.assertEqual(jogo.numero, 1)

    def test_impulso(self):
        from pet.animation import Animation
        from config import PLAY_PASSO, PLAY_SALTO, PLAY_AVANCO
        jogo = Playing()
        jogo.mudar("CHOOSING", 0)
        jogo.tempo = PLAY_INTERVALO / 2
        for lado in (-1, 1):
            jogo.lado = lado
            self.assertEqual(Animation.impulso(jogo), (lado * PLAY_PASSO, PLAY_SALTO))
        jogo.mudar("REVEAL", 0)
        jogo.tempo = 0.5
        self.assertEqual(Animation.impulso(jogo), (PLAY_AVANCO, 0))
        jogo.mudar("WIN", 1)
        self.assertEqual(Animation.impulso(jogo), (0, 0))

    def test_partidas(self):
        for resultados, bonus in (("VVV", 25), ("DDD", 0), ("VDDD", 5),
                                  ("DVDVD", 10), ("VDVDV", 25)):
            jogo = Playing()
            jogo.mudar("WAIT_CENTER", 0)
            for i, resultado in enumerate(resultados):
                t = i * 12
                jogo.update(t, 0)
                for n in (1, 2, 3):
                    jogo.update(t+n, 0)
                    self.assertEqual(jogo.numero, n)
                final = 1 if resultado == "V" else -1
                with patch("pet.playing.choice", side_effect=[1, final]):
                    jogo.update(t+4, 1)
                    for j in range(7):
                        jogo.update(t+4+(j+0.1)*PLAY_INTERVALO, 1)
                        self.assertEqual(jogo.lado, (-1)**j)
                    jogo.update(t+7.5, None)
                    self.assertEqual(jogo.fase, "CHOOSING")
                    jogo.update(t+8, 1)
                    jogo.update(t+8.3, 1)
                self.assertEqual(jogo.fase, "REVEAL")
                jogo.update(t+9.4, -1)
                self.assertEqual(jogo.fase, "WIN" if final == 1 else "LOSE")
                premio = jogo.update(t+11, None)
                if i < len(resultados)-1:
                    self.assertIsNone(premio)
                    self.assertEqual(jogo.fase, "WAIT_CENTER")
            self.assertEqual(premio, bonus)
            self.assertEqual(jogo.fase, "GAME_OVER")
            self.assertIsNone(jogo.update(t+15, None))
            self.assertEqual(jogo.fase, "DONE")
