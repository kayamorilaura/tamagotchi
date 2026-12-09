"""Carregamento de sprites e escolha da imagem para cada estado."""
from config import (
    SPRITES_DIR, FRAME_NAMES, SPRITE_ESQUERDA, SPRITE_DIREITA,
    SPRITE_IDLE, SPRITE_FELIZ, ALTURA_DESEJADA, SWITCH_INTERVAL,
    INTERVALO_PISCAR, DURACAO_PISCAR, SPRITE_HUNGRY, SPRITE_THANK_YOU
)
from interface.renderer import load_sprite, resize_sprite


class Animation:
    def __init__(self, agora):

        def carregar(nome):
            return resize_sprite(
                load_sprite(SPRITES_DIR / nome),
                ALTURA_DESEJADA
            )

        self.caminhada = [carregar(nome) for nome in FRAME_NAMES]
        self.esquerda = carregar(SPRITE_ESQUERDA)
        self.direita = carregar(SPRITE_DIREITA)
        self.idle = carregar(SPRITE_IDLE)
        self.feliz = carregar(SPRITE_FELIZ)

        # Novos sprites de alimentação
        self.hungry = carregar(SPRITE_HUNGRY)
        self.thank_you = carregar(SPRITE_THANK_YOU)

        # Reunir todos os sprites
        todos = self.caminhada + [
            self.esquerda,              # Como os sprites podem ter larguras diferentes, 
            self.direita,               # calculamos a maior largura para reservar espaço 
            self.idle,                  # suficiente para todas as animações e manter a personagem centrada.
            self.feliz,                 
            self.hungry,                
            self.thank_you
        ]

        # Calcular a largura máxima
        self.largura = max(sprite.shape[1] for sprite in todos)

        self.indice = 0
        self.ultimo_switch = agora
        self.sprite = self.caminhada[0]

    def update(self, movimento, agora):
        estado = movimento.estado
        if estado == "TURNING":
            self.sprite = self.esquerda if movimento.direcao == -1 else self.direita
        elif estado == "HAPPY":
            self.sprite = self.feliz
        elif estado == "IDLE": #???
            ciclo = (agora - movimento.inicio_idle) % INTERVALO_PISCAR
            self.sprite = (self.idle if ciclo >= INTERVALO_PISCAR - DURACAO_PISCAR
                           else self.caminhada[0])
        elif estado == "HUNGRY":
            self.sprite = self.hungry
        elif estado == "THANK_YOU":
            self.sprite = self.thank_you
        else:
            # Alternar entre os frames da caminhada ao longo do tempo.
            if agora - self.ultimo_switch >= SWITCH_INTERVAL:
                self.indice = (self.indice + 1) % len(self.caminhada)
                self.ultimo_switch = agora
            self.sprite = self.caminhada[self.indice]
