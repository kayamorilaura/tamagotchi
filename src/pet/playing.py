"""Uma partida até três pontos. Todos os tempos usam o relógio monotónico."""
from random import choice

from config import (PLAY_ALTERNANCIAS, PLAY_INTERVALO, PLAY_RECOMPENSAS,
                    PLAY_TEMPO_CENTRO, PLAY_TEMPO_ESCOLHA)


class Playing:
    def __init__(self):
        self.acertos = self.erros = 0
        self.lado = self.escolha = None
        self.numero = None
        self.fase = "CENTERING"
        self.inicio = self.tempo = 0
        self.candidato = None
        self.desde = 0

    def mudar(self, fase, agora):
        self.fase = fase
        self.inicio = agora
        self.tempo = 0
        self.candidato = None
        self.numero = None

    def estavel(self, posicao, agora, duracao):
        if posicao != self.candidato:
            self.candidato = posicao
            self.desde = agora
        return posicao is not None and agora - self.desde >= duracao

    def update(self, agora, posicao):
        # Devolve a recompensa uma única vez, incluindo zero numa derrota por 0-3.
        tempo = self.tempo = agora - self.inicio
        if self.fase == "WAIT_CENTER":
            if self.estavel(posicao, agora, PLAY_TEMPO_CENTRO) and posicao == 0:
                self.mudar("COUNTDOWN", agora)
                self.numero = 1
        elif self.fase == "COUNTDOWN":
            if tempo < 3:
                self.numero = 1 + int(tempo)
            else:
                self.mudar("CHOOSING", agora)
                self.primeiro = choice((-1, 1))
                self.lado = self.primeiro
        elif self.fase == "CHOOSING":
            passo = int(tempo / PLAY_INTERVALO)
            pronto = self.estavel(posicao, agora, PLAY_TEMPO_ESCOLHA)
            if passo < PLAY_ALTERNANCIAS:
                self.lado = self.primeiro * (-1) ** passo
            elif pronto and posicao in (-1, 1):
                self.escolha = posicao
                self.lado = choice((-1, 1))
                self.mudar("REVEAL", agora)
            else:
                self.lado = None
        elif self.fase == "REVEAL" and tempo >= 1:
            if self.escolha == self.lado:
                self.acertos += 1
                self.mudar("WIN", agora)
            else:
                self.erros += 1
                self.mudar("LOSE", agora)
        elif self.fase in ("WIN", "LOSE") and tempo >= 1.5:
            if max(self.acertos, self.erros) == 3:
                self.mudar("GAME_OVER", agora)
                return PLAY_RECOMPENSAS[self.acertos]
            self.mudar("WAIT_CENTER", agora)
        elif self.fase == "GAME_OVER" and tempo >= 3:
            self.mudar("DONE", agora)
