"""Alimentação: escolher, agarrar, transportar e entregar a comida."""
from math import hypot
from random import choice, uniform
import cv2
import numpy as np
from config import (
    DISTANCIA_ABRIR_BOCA, DISTANCIA_COMER, TAMANHO_COMIDA, TOLERANCIA_PINCA,
    COMIDA_X_MIN, COMIDA_X_MAX, COMIDA_Y_MIN, COMIDA_Y_MAX,
)
from interface.renderer import overlay_rgba
import time

# Pixel art original: cada letra representa uma cor RGBA; o ponto é transparente.
PALETA = {
    ".": (0, 0, 0, 0), "k": (83, 48, 47, 255),
    "r": (231, 66, 83, 255), "p": (255, 139, 145, 255),
    "g": (75, 156, 80, 255), "y": (255, 219, 97, 255),
    "w": (255, 247, 225, 255), "b": (185, 123, 73, 255),
    "d": (103, 65, 44, 255),
}
ALIMENTOS = {
    "morango": ("..g.g...", "...gg...", ".krrrrk.", "kprryrrk",
                "kryrryrk", ".krryrk.", "..krrk..", "...kk..."),
    "onigiri": ("...kk...", "..kwwk..", "..kwwk..", ".kwwwwk.",
                ".kwddwk.", "kwwddwwk", "kwwddwwk", ".kkkkkk."),
    "bolacha": ("..kkkk..", ".kbybbk.", "kbbdbbyk", "kbybbbkk",
                "kbbdbbbk", "kbbbdybk", ".kbbbbk.", "..kkkk.."),
}


class Feeding:
    def __init__(self):
        # Converter as matrizes de cores em sprites, uma única vez.
        self.sprites = {
            nome: cv2.resize(
                np.array([[PALETA[c] for c in linha] for linha in desenho],
                         dtype=np.uint8),
                (TAMANHO_COMIDA, TAMANHO_COMIDA), interpolation=cv2.INTER_NEAREST
            ) for nome, desenho in ALIMENTOS.items()
        }
        self.raio = TAMANHO_COMIDA // 2
        self.reset()

    def reset(self):
        self.x, self.y = 100, 100
        self.agarrado = False
        self.ativo = False
        self.sprite = None
        self.ultima_pinca = 0.0 #Tolerancia pinça

    def distancia(self, ponto):
        # Distância euclidiana entre a comida e outro ponto do frame.
        return hypot(self.x - ponto[0], self.y - ponto[1])

    def perto_boca(self, boca):
        return self.agarrado and self.distancia(boca) <= DISTANCIA_ABRIR_BOCA

    def chegou_boca(self, boca):
        return self.agarrado and self.distancia(boca) <= DISTANCIA_COMER

    def update(self, pinca):
        agora = time.monotonic()

        # Tolerar pequenas falhas no reconhecimento da pinça.
        if pinca is None:
            if agora - self.ultima_pinca > TOLERANCIA_PINCA:
                self.agarrado = False
            return

        self.ultima_pinca = agora

        # Agarrar a comida quando a pinça estiver suficientemente perto.
        if self.distancia(pinca) <= self.raio:
            self.agarrado = True

        if self.agarrado:
            self.x, self.y = pinca


    def preparar(self, modo, pinca, pet, rosto_x, w, h):
        if modo != "FEED" or pet.ocupado():
            self.reset()
            return rosto_x, False

        if not self.ativo:
            x = int(w * uniform(COMIDA_X_MIN, COMIDA_X_MAX))
            y = int(h * uniform(COMIDA_Y_MIN, COMIDA_Y_MAX))

            # Manter o sprite dentro da imagem e abaixo do painel de 68 px.
            self.x = min(max(self.raio, x), max(self.raio, w - self.raio))
            self.y = min(max(68 + self.raio, y), max(self.raio, h - self.raio))
            self.sprite = choice(list(self.sprites.values()))
            self.ativo = True
        # Antes do movimento: escolher o alvo e verificar a abertura da boca.
        self.update(pinca)
        if self.agarrado:
            return self.x, self.perto_boca(pet.get_boca())
        return rosto_x, False

    def concluir(self, modo, pet):
        # Depois do movimento: confirmar o contacto com a boca atual.
        if modo == "FEED" and self.ativo and self.chegou_boca(pet.get_boca()):
            pet.comer()
            self.reset()
            print("Mametchi comeu!")
            return True
        return False

    def draw(self, frame):
        if self.sprite is not None:
            return overlay_rgba(frame, self.sprite, self.x - self.raio, self.y - self.raio)
        return frame
