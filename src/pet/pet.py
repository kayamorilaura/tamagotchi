"""Mametchi: coordena movimento, animação e necessidades por composição."""
import time
from config import MARGEM
from interface.renderer import overlay_rgba
from pet.movement import Movement
from pet.animation import Animation
from pet.needs import Needs
from config import DURACAO_THANK_YOU


class Mametchi:
    def __init__(self):
        agora = time.monotonic()
        self.movimento = Movement()
        self.animacao = Animation(agora)
        self.necessidades = Needs(agora)
        self.tempo_anterior = agora
        self.y = 0
        self.agradecer_ate = 0.0

    # Propriedades para manter a interface utilizada pelo HUD.
    @property
    def estado(self):
        return self.movimento.estado

    @property
    def saciedade(self):
        return self.necessidades.saciedade

    @property
    def higiene(self):
        return self.necessidades.higiene

    @property
    def felicidade(self):
        return self.necessidades.felicidade

    def comer(self):
        self.necessidades.alimentar(25)

        self.agradecer_ate = (
            time.monotonic() + DURACAO_THANK_YOU
        )

        self.movimento.estado = "THANK_YOU"
        self.animacao.sprite = self.animacao.thank_you
        """ 
            O programa continua a executar o while True normalmente. A cada frame, verifica se já passaram os dois segundos.
        """

    def get_boca(self):
        altura = self.animacao.sprite.shape[0]

        x = self.movimento.x + self.animacao.largura / 2
        y = self.y + altura * 0.65

        return int(x), int(y)    

    def update(self, frame_w, frame_h, rosto_x=None, espaco_menu=0, boca_aberta=False):
        agora = time.monotonic()
        dt = min(agora - self.tempo_anterior, 0.1)
        self.tempo_anterior = agora

        self.necessidades.update(dt, agora)
        if agora < self.agradecer_ate:
            self.movimento.estado = "THANK_YOU" # Movimento suspenso!

        else:
            self.movimento.update(
                frame_w, self.animacao.largura,
                rosto_x, dt, agora
            )

            if boca_aberta:
                self.movimento.estado = "HUNGRY"

        self.animacao.update(self.movimento, agora)
            

        # Colocar a personagem acima da barra do menu.
        self.y = frame_h - self.animacao.sprite.shape[0] - MARGEM - espaco_menu

    def draw(self, frame):
        sprite = self.animacao.sprite
        offset = (self.animacao.largura - sprite.shape[1]) / 2
        return overlay_rgba(frame, sprite, int(self.movimento.x + offset), int(self.y))


