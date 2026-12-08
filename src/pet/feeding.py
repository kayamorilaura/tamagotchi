import cv2
from config import DISTANCIA_ABRIR_BOCA, DISTANCIA_COMER

class Feeding:

    def __init__(self):
        self.x = 100
        self.y = 100
        self.raio = 20
        self.agarrado = False

    def perto_boca(self, boca):
        if not self.agarrado:
            return False

        bx, by = boca

        distancia = (
            (self.x - bx)**2 +
            (self.y - by)**2
        )**0.5

        return distancia <= DISTANCIA_ABRIR_BOCA
    
    def chegou_boca(self, boca):

        if not self.agarrado:
            return False

        bx, by = boca

        distancia = (
            (self.x - bx)**2 +
            (self.y - by)**2
        )**0.5

        return distancia <= DISTANCIA_COMER

    def draw(self, frame):
        cv2.circle(
            frame,
            (self.x, self.y),
            self.raio,
            (0, 0, 255),
            -1
        )

        return frame
    
    def update(self, pinca):
        if pinca is None:
            self.agarrado = False
            return

        px, py = pinca

        distancia = (
            (px - self.x)**2 +
            (py - self.y)**2
        )**0.5

        if distancia <= self.raio:
            self.agarrado = True

        if self.agarrado:
            self.x = px
            self.y = py