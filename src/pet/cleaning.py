"""Cocós no chão e animação das linhas de mau cheiro."""
import time
from math import hypot, sin

import cv2
from config import COCOS, DURACAO_ONDA, GRAVIDADE_COCO, MARGEM, SPRITES_DIR, TOLERANCIA_PINCA
from interface.renderer import load_sprite, overlay_rgba, resize_sprite


class Cleaning:
    def __init__(self):
        imagem = load_sprite(SPRITES_DIR.parent / "actions" / "poop.png")
        # A folha tem 19 × 8 células. Recortar o primeiro cocó sem o cheiro fixo.
        altura, largura = imagem.shape[:2]
        celula = largura // 19
        coco = imagem[3 * altura // 8:, celula:8 * celula]
        coco[:altura // 8, :celula, 3] = 0  # Ocultar o último ponto do cheiro original.
        self.sprite = resize_sprite(coco, 35)

        self.onda = load_sprite(SPRITES_DIR.parent / "actions" / "limpeza.png")
        self.inicio_onda = None
        self.onda_x = 0

        # O índice identifica o cocó mesmo quando aparece outro no chão.
        self.cocos = {}
        self.coco_agarrado = None
        self.quedas = {}
        self.ultima_pinca = 0.0

    def iniciar_onda(self, direcao, altura, agora):
        self.inicio_onda = agora
        self.sentido = 1 if direcao == "SWIPE_RIGHT" else -1
        self.sprite_onda = resize_sprite(self.onda, altura)
        if self.sentido == -1:
            self.sprite_onda = cv2.flip(self.sprite_onda, 1)

    def avancar_onda(self, largura, agora):
        """Devolve True uma única vez, quando a onda sai do ecrã."""
        progresso = min(1.0, (agora - self.inicio_onda) / DURACAO_ONDA)
        tamanho = self.sprite_onda.shape[1]
        percurso = round((largura + tamanho) * progresso)
        self.onda_x = percurso - tamanho if self.sentido == 1 else largura - percurso

        # A onda apanha cada cocó na posição onde foi deixado.
        centro = self.onda_x + tamanho // 2
        for indice, (x, _) in list(self.cocos.items()):
            if (centro - x) * self.sentido >= 0:
                del self.cocos[indice]
                self.quedas.pop(indice, None)

        if progresso >= 1:
            self.inicio_onda = None
            return True
        return False

    def update(self, largura, altura, higiene, espaco_menu, ativo, pinca, agora):
        raio = self.sprite.shape[1] // 2
        chao = altura - MARGEM - espaco_menu - self.sprite.shape[0] // 2

        # Durante a onda, não recriar os cocós já varridos.
        if self.inicio_onda is None:
            for indice, (limite, posicao) in enumerate(COCOS):
                if higiene <= limite:
                    self.cocos.setdefault(indice, (int(largura * posicao), chao))
                else:
                    self.cocos.pop(indice, None)
                    self.quedas.pop(indice, None)

        if not ativo or self.coco_agarrado not in self.cocos:
            self.coco_agarrado = None
        elif pinca is None and agora - self.ultima_pinca > TOLERANCIA_PINCA:
            self.coco_agarrado = None

        for indice, (x, y) in self.cocos.items():
            if ativo and pinca is not None and self.coco_agarrado is None:
                if hypot(pinca[0] - x, pinca[1] - y) <= raio:
                    self.coco_agarrado = indice

            if indice == self.coco_agarrado:
                self.quedas.pop(indice, None)
                if pinca is not None:
                    self.ultima_pinca = agora
                    x, y = pinca
            elif y < chao:
                # Queda livre a partir do repouso. Na imagem, y aumenta para baixo.
                inicio, y_inicial = self.quedas.setdefault(indice, (agora, y))
                y = y_inicial + 0.5 * GRAVIDADE_COCO * (agora - inicio) ** 2

            if y >= chao:
                y = chao
                self.quedas.pop(indice, None)
            self.cocos[indice] = (max(raio, min(x, largura - raio)), int(y))

    def draw(self, frame):
        fase = time.monotonic() * 4
        for x, y in self.cocos.values():
            topo = y - self.sprite.shape[0] // 2
            overlay_rgba(frame, self.sprite, x - self.sprite.shape[1] // 2, topo)
            # A fase desloca as ondas para cima, em pequenos blocos de pixel art.
            for lado in (-1, 1):
                for passo in range(8):
                    onda = round(1.5 * sin(passo - fase + lado))
                    px = x + lado * 12 + onda * 3
                    py = topo - 8 - passo * 4
                    cv2.rectangle(frame, (px, py), (px + 3, py + 3), (0, 0, 0), -1)

        if self.inicio_onda is not None:
            overlay_rgba(frame, self.sprite_onda, self.onda_x, 0)
