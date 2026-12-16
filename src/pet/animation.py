"""Carregamento de sprites e escolha da imagem para cada estado."""
from math import sin, pi
from config import (
    PLAY_INTERVALO, PLAY_PASSO, PLAY_SALTO, PLAY_AVANCO,
    SPRITES_DIR, FRAME_NAMES, SPRITE_ESQUERDA, SPRITE_DIREITA,
    SPRITE_IDLE, SPRITE_FELIZ, ALTURA_DESEJADA, SWITCH_INTERVAL,
    INTERVALO_PISCAR, DURACAO_PISCAR, SPRITE_HUNGRY, SPRITE_THANK_YOU,
    INTERVALO_MASTIGACAO
)
from interface.renderer import load_sprite, resize_sprite


def expressao_triste(sprite):
    """Olhos em U nos dois passos da caminhada."""
    triste = sprite.copy()
    escala = sprite.shape[0] / 200
    preto, branco = (0, 0, 0, 255), (255, 255, 255, 255)

    # Desenhar um olho e espelhar o padrão para o outro lado do rosto.
    olho = (".....", ".....", "#...#", "#...#", ".###.")
    for inicio, lado in ((121, 1), (174, -1)):
        for linha, pixels in enumerate(olho):
            for coluna, pixel in enumerate(pixels[::lado]):
                x, y = inicio + coluna * 6, 49 + linha * 5
                triste[round(y * escala):round((y + 5) * escala),
                       round(x * escala):round((x + 6) * escala)] = preto if pixel == "#" else branco
    return triste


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
        self.caminhada_triste = [expressao_triste(passo) for passo in self.caminhada]
        self.feliz = carregar(SPRITE_FELIZ)

        # Novos sprites de alimentação
        self.hungry = carregar(SPRITE_HUNGRY)
        self.thank_you = carregar(SPRITE_THANK_YOU)

        # Estados com uma imagem fixa. Novas expressões entram neste dicionário.
        self.sprites = {
            "HAPPY": self.feliz,
            "HUNGRY": self.hungry,
            "THANK_YOU": self.thank_you,
        }

        # Reservar a maior largura para manter a personagem centrada.
        todos = self.caminhada + [self.esquerda, self.direita, self.idle]
        todos += list(self.sprites.values())

        # Calcular a largura máxima
        self.largura = max(sprite.shape[1] for sprite in todos)

        # Alternar a boca aberta com o sprite normal durante a mastigação.
        self.mastigacao = [self.hungry, self.caminhada[0]]
        self.inicio_mastigacao = agora
        self.indice = 0
        self.ultimo_switch = agora
        self.sprite = self.caminhada[0]

    @staticmethod
    def impulso(jogo):
        """Desloca??o visual sem alterar o centro l?gico da personagem."""
        if jogo.fase not in ("CHOOSING", "REVEAL") or not jogo.lado:
            return 0, 0
        if jogo.fase == "REVEAL":
            t = min(1, jogo.tempo / 0.16)
            x = PLAY_AVANCO * (1 - (1 - t)**3)
        else:
            t = (jogo.tempo % PLAY_INTERVALO) / PLAY_INTERVALO
            x = PLAY_PASSO * sin(pi * t)**0.6
        return round(jogo.lado * x), round(PLAY_SALTO * sin(pi * t))

    def jogar(self, jogo):
        if jogo.fase in ("CHOOSING", "REVEAL") and jogo.lado:
            self.sprite = self.esquerda if jogo.lado == -1 else self.direita
        elif jogo.fase == "WIN" or (jogo.fase == "GAME_OVER" and jogo.acertos == 3):
            self.sprite = self.feliz
        elif jogo.fase in ("LOSE", "GAME_OVER"):
            self.sprite = self.caminhada_triste[0]
        else:
            self.sprite = self.idle

    def update(self, movimento, agora, triste=False):
        estado = movimento.estado
        passos = self.caminhada_triste if triste else self.caminhada
        if estado == "TURNING":
            self.sprite = self.esquerda if movimento.direcao == -1 else self.direita
        elif estado == "EATING":
            # O índice depende do tempo decorrido, não da velocidade da webcam.
            indice = int((agora - self.inicio_mastigacao) / INTERVALO_MASTIGACAO)
            self.sprite = self.mastigacao[indice % len(self.mastigacao)]
        elif estado == "HAPPY" and triste:
            self.sprite = passos[0]
        elif estado in self.sprites:
            self.sprite = self.sprites[estado]
        elif estado == "IDLE":
            # Piscar no fim de cada intervalo de descanso.
            ciclo = (agora - movimento.inicio_idle) % INTERVALO_PISCAR
            self.sprite = self.idle if ciclo >= INTERVALO_PISCAR - DURACAO_PISCAR else passos[0]
        else:
            # Alternar entre os frames da caminhada ao longo do tempo.
            if agora - self.ultimo_switch >= SWITCH_INTERVAL:
                self.indice = (self.indice + 1) % len(self.caminhada)
                self.ultimo_switch = agora
            self.sprite = passos[self.indice]
