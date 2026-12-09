"""Alimentação: agarrar, transportar e entregar a comida ao Mametchi."""
from math import hypot
import cv2
from config import DISTANCIA_ABRIR_BOCA, DISTANCIA_COMER


class Feeding:
    def __init__(self):
        self.raio = 20
        self.reset()

    def reset(self):
        self.x, self.y = 100, 100
        self.agarrado = False

    def distancia(self, ponto):
        # Distância euclidiana entre a comida e outro ponto do frame.
        return hypot(self.x - ponto[0], self.y - ponto[1])

    def perto_boca(self, boca):
        return self.agarrado and self.distancia(boca) <= DISTANCIA_ABRIR_BOCA

    def chegou_boca(self, boca):
        return self.agarrado and self.distancia(boca) <= DISTANCIA_COMER

    def update(self, pinca):
        if pinca is None:
            self.agarrado = False
            return
        if self.distancia(pinca) <= self.raio:
            self.agarrado = True
        if self.agarrado:
            self.x, self.y = pinca

    def preparar(self, modo, pinca, pet, rosto_x):
        # Antes do movimento: escolher o alvo e verificar a abertura da boca.
        if modo == "FEED":
            self.update(pinca)
            if self.agarrado:
                return self.x, self.perto_boca(pet.get_boca())
        return rosto_x, False

    def concluir(self, modo, pet):
        # Depois do movimento: confirmar o contacto com a boca atual.
        if modo == "FEED" and self.chegou_boca(pet.get_boca()):
            pet.comer()
            self.reset()
            print("Mametchi comeu!")
            return True
        return False

    def draw(self, frame):
        cv2.circle(frame, (self.x, self.y), self.raio, (0, 0, 255), -1)
        return frame
