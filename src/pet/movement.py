"""Movimento horizontal, limites e estados comportamentais."""
from config import (
    MARGEM, VELOCIDADE, DURACAO_VIRAGEM, DISTANCIA_TOLERANCIA,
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

    def update(self, frame_w, largura, rosto_x, dt, agora):
        limite = max(MARGEM, frame_w - largura - MARGEM)
        self.x = min(limite, max(MARGEM, self.x))
        # Manter a última deteção durante falhas curtas da webcam.
        if rosto_x is not None:
            self.ultimo_rosto_x, self.ultima_deteccao = rosto_x, agora
        elif agora - self.ultima_deteccao > TEMPO_PERDER_ROSTO:
            self.ultimo_rosto_x = None
        if self.ultimo_rosto_x is None:
            self.chegou = False
            self.caminhar(dt, agora, limite)
        else:
            self.seguir(self.ultimo_rosto_x, dt, agora, limite, largura)
