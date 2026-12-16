"""Mametchi: coordena movimento, animação e necessidades por composição."""
import time
from config import MARGEM, DURACAO_THANK_YOU, DURACAO_MASTIGACAO, HIGIENE_TRISTE
from interface.renderer import overlay_rgba
from pet.movement import Movement
from pet.animation import Animation
from pet.needs import Needs


class Mametchi:
    def __init__(self):
        agora = time.monotonic()
        self.movimento = Movement()
        self.animacao = Animation(agora)
        self.necessidades = Needs(agora)
        self.tempo_anterior = agora
        self.y = self.desvio_x = 0
        self.mastigar_ate = self.agradecer_ate = 0.0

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

    def ocupado(self):
        return time.monotonic() < self.agradecer_ate

    def terminar_limpeza(self, agora):
        self.necessidades.limpar()
        self.agradecer_ate = agora + DURACAO_THANK_YOU
        self.movimento.estado = "THANK_YOU"
        self.animacao.update(self.movimento, agora)

    def comer(self, valor_nutricional=25):
        if self.ocupado():
            return
        agora = time.monotonic()
        self.necessidades.alimentar(valor_nutricional) # receber quantidades diferentes de alimento
        self.mastigar_ate = agora + DURACAO_MASTIGACAO
        self.agradecer_ate = self.mastigar_ate + DURACAO_THANK_YOU
        self.movimento.estado = "EATING"
        self.animacao.inicio_mastigacao = agora
        self.animacao.update(self.movimento, agora)
        # O ciclo principal continua normalmente, sem time.sleep().

    def get_boca(self): # Altura da boca no sprite
        altura, largura = self.animacao.sprite.shape[:2]

        # Compensar o centramento do sprite dentro da largura máxima.
        offset = (self.animacao.largura - largura) / 2

        # Coordenadas aproximadas da boca no sprite aberto.
        x = self.movimento.x + offset + largura * 0.437
        y = self.y + altura * 0.365

        return int(x), int(y)  

    def update(self, frame_w, frame_h, rosto_x=None, espaco_menu=0, boca_aberta=False,
               coco_na_mao=None, jogo=None):
        agora = time.monotonic()
        dt = min(agora - self.tempo_anterior, 0.1)
        self.tempo_anterior = agora

        self.necessidades.update(dt, agora)
        # Suspender o movimento durante a mastigação e o agradecimento.
        if agora < self.mastigar_ate:
            self.movimento.estado = "EATING"
        elif agora < self.agradecer_ate:
            self.movimento.estado = "THANK_YOU"

        elif jogo is not None:
            if jogo.fase == "CENTERING":
                if self.movimento.centrar(frame_w, self.animacao.largura, dt):
                    jogo.mudar("WAIT_CENTER", agora)
            self.movimento.estado = jogo.fase
            self.movimento.chegou = False
            self.movimento.ultimo_rosto_x = None
        else:
            centro_y = frame_h - MARGEM - espaco_menu - self.animacao.sprite.shape[0] / 2
            self.movimento.update(
                frame_w, self.animacao.largura,
                rosto_x, dt, agora, coco_na_mao, centro_y
            )

            if boca_aberta:
                self.movimento.estado = "HUNGRY"

        if jogo is not None and jogo.fase != "CENTERING":
            self.animacao.jogar(jogo)
        else:
            self.animacao.update(self.movimento, agora, triste=self.higiene <= HIGIENE_TRISTE)

        # Colocar a personagem acima da barra do menu.
        self.y = frame_h - self.animacao.sprite.shape[0] - MARGEM - espaco_menu

        self.desvio_x = 0
        if jogo is not None:
            self.desvio_x, salto = self.animacao.impulso(jogo)
            self.y -= salto

    def draw(self, frame):
        sprite = self.animacao.sprite
        offset = (self.animacao.largura - sprite.shape[1]) / 2
        return overlay_rgba(frame, sprite, int(self.movimento.x + offset + self.desvio_x), int(self.y))


