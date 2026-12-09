"""Classificação geométrica e confirmação temporal dos gestos."""
import numpy as np
from config import GESTURE_STABLE_FRAMES

# MCP, PIP e ponta de cada dedo (sem o polegar).
DEDOS = ((5, 6, 8), (9, 10, 12), (13, 14, 16), (17, 18, 20))
GESTOS = {
    (False, False, False, False): "FIST", # Posição dos dedos em booleano
    (True, True, True, True): "OPEN_HAND",
    (True, False, False, False): "POINTING",
}


class GestureRecognizer:
    def __init__(self):
        self.candidato = self.estavel = "NONE"
        self.contador = 0

    @staticmethod
    def calcular_angulo(a, b, c):
        # Produto escalar dos vetores com origem na articulação B.
        ba, bc = np.asarray(a, float) - b, np.asarray(c, float) - b
        norma = np.linalg.norm(ba) * np.linalg.norm(bc)
        if norma == 0:
            return 0.0
        coseno = np.clip(np.dot(ba, bc) / norma, -1.0, 1.0)
        return float(np.degrees(np.arccos(coseno)))

    def dedo_estendido(self, pontos, mcp, pip, tip, limite=160):

        angulo = self.calcular_angulo(
            pontos[mcp],
            pontos[pip],
            pontos[tip]
        )

        return angulo >= limite

    def calcular_distancia(self, a, b):
        return np.linalg.norm(np.asarray(a, float) - b)
        #calcula a magnitude do vetor que resulta da subtração dos dois pontos.

    def reconhecer(self, pontos):

        if pontos is None or len(pontos) != 21:
            return "NONE"

        distancia_pinca = self.calcular_distancia(pontos[4], pontos[8])
        tamanho_mao = self.calcular_distancia(pontos[0], pontos[9])

        if tamanho_mao > 0:
            proporcao = distancia_pinca / tamanho_mao

            if proporcao < 0.25:
                return "PINCH"

        # O indicador tem uma tolerância maior
        indicador = self.dedo_estendido(
            pontos, 5, 6, 8, limite=145
        )

        medio = self.dedo_estendido(pontos, 9, 10, 12)
        anelar = self.dedo_estendido(pontos, 13, 14, 16)
        mindinho = self.dedo_estendido(pontos, 17, 18, 20)

        dedos = (indicador, medio, anelar, mindinho)

        return GESTOS.get(dedos, "UNKNOWN")

    def update(self, pontos):
        """Devolve gesto bruto, gesto confirmado e evento (só quando muda)."""
        gesto = self.reconhecer(pontos)
        if gesto == self.candidato:
            self.contador = min(self.contador + 1, GESTURE_STABLE_FRAMES)
        else:
            self.candidato, self.contador = gesto, 1
        evento = None
        if self.contador >= GESTURE_STABLE_FRAMES and gesto != self.estavel:
            self.estavel = evento = gesto
        return gesto, self.estavel, evento

    @staticmethod
    def get_pinch(pontos, bruto, estavel):
        # Divisão inteira: ponto médio entre polegar e indicador.
        if pontos is None or len(pontos) != 21 or bruto != "PINCH" or estavel != "PINCH":
            return None
        polegar, indicador = pontos[4], pontos[8]
        return ((polegar[0] + indicador[0]) // 2,
                (polegar[1] + indicador[1]) // 2)

    @staticmethod
    def get_pointer(pontos, bruto, estavel):
        # Só utilizar a ponta do indicador quando o gesto está confirmado.
        if pontos is not None and len(pontos) == 21 and bruto == estavel == "POINTING":
            return pontos[8]
        return None
