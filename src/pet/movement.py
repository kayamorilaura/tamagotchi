"""Movimento horizontal, limites e estados comportamentais."""
from math import hypot
from config import (
    RAIO_FUGA, VELOCIDADE_FUGA,
    PLAY_VELOCIDADE, MARGEM, VELOCIDADE, DURACAO_VIRAGEM, DISTANCIA_TOLERANCIA,
    DISTANCIA_RETORNO, DURACAO_FELICIDADE, TEMPO_PERDER_ROSTO,
)


class Movement:
    def __init__(self):
        self.x = float(MARGEM)
        self.direcao = 1
        self.estado = "WANDERING"
        self.virar_ate = self.feliz_ate = self.inicio_idle = 0.0
        self.chegou = False
        self.ultimo_rosto_x = None
        self.ultima_deteccao = 0.0

    def virar(self, direcao, agora):
        self.direcao = direcao
        self.virar_ate = agora + DURACAO_VIRAGEM
        self.estado = "TURNING"

    def caminhar(self, dt, agora, limite):
        if agora < self.virar_ate:
            self.estado = "TURNING"
            return
        self.estado = "WANDERING"
        self.x += VELOCIDADE * self.direcao * dt
        if self.direcao == 1 and self.x >= limite:
            self.x = limite
            self.virar(-1, agora)
        elif self.direcao == -1 and self.x <= MARGEM:
            self.x = MARGEM
            self.virar(1, agora)

    def descansar(self, agora):
        if not self.chegou:
            self.chegou = True
            self.feliz_ate = agora + DURACAO_FELICIDADE
            self.inicio_idle = self.feliz_ate
        self.estado = "HAPPY" if agora < self.feliz_ate else "IDLE"

    def centrar(self, frame_w, largura, dt):
        destino = (frame_w - largura) / 2
        distancia = destino - self.x
        if abs(distancia) <= PLAY_VELOCIDADE * dt:
            self.x = destino
            return True
        self.direcao = 1 if distancia > 0 else -1
        self.x += PLAY_VELOCIDADE * dt * self.direcao
        return False

    def seguir(self, rosto_x, dt, agora, limite, largura):
        destino = min(limite, max(MARGEM, rosto_x - largura / 2))
        distancia = destino - self.x
        # Histerese: parar a 40 px e voltar a seguir depois de 60 px.
        tolerancia = DISTANCIA_RETORNO if self.chegou else DISTANCIA_TOLERANCIA
        if abs(distancia) <= tolerancia:
            self.virar_ate = 0
            self.descansar(agora)
            return
        self.chegou = False
        direcao = 1 if distancia > 0 else -1
        if direcao != self.direcao:
            self.virar(direcao, agora)
            return
        if agora < self.virar_ate:
            self.estado = "TURNING"
            return
        self.estado = "FOLLOWING"
        self.x += min(VELOCIDADE * dt, abs(distancia)) * self.direcao

    def fugir(self, coco, largura, centro_y, limite, dt, agora):
        # O sinal de dx indica o lado oposto ao cocó.
        dx = self.x + largura / 2 - coco[0]
        self.chegou = False
        self.virar_ate = 0
        if hypot(dx, centro_y - coco[1]) <= RAIO_FUGA:
            if dx == 0:
                self.direcao = 1 if self.x < (MARGEM + limite) / 2 else -1
            else:
                self.direcao = 1 if dx > 0 else -1
            destino = self.x + self.direcao * VELOCIDADE_FUGA * dt
            nova_x = min(limite, max(MARGEM, destino))
            if nova_x != self.x:
                self.x = nova_x
                self.estado = "FLEEING"
                return

        # Aguardar em segurança sem voltar a seguir o rosto em direção ao cocó.
        if self.estado != "IDLE":
            self.inicio_idle = agora
        self.estado = "IDLE"

    def update(self, frame_w, largura, rosto_x, dt, agora, coco_na_mao=None, centro_y=0):
        limite = max(MARGEM, frame_w - largura - MARGEM)
        self.x = min(limite, max(MARGEM, self.x))
        # Manter a última deteção durante falhas curtas da webcam.
        if rosto_x is not None:
            self.ultimo_rosto_x, self.ultima_deteccao = rosto_x, agora
        elif agora - self.ultima_deteccao > TEMPO_PERDER_ROSTO:
            self.ultimo_rosto_x = None
        if coco_na_mao is not None:
            self.fugir(coco_na_mao, largura, centro_y, limite, dt, agora)
        elif self.ultimo_rosto_x is None:
            self.chegou = False
            self.caminhar(dt, agora, limite)
        else:
            self.seguir(self.ultimo_rosto_x, dt, agora, limite, largura)
