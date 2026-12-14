"""Reconhecimento do movimento lateral do pulso no modo CLEAN."""
from collections import deque
from utils.log import logger

from config import (
    SWIPE_DESLOCAMENTO_MIN, SWIPE_VARIACAO_VERTICAL_MAX, SWIPE_PASSO_MAX,
    SWIPE_DIRECIONALIDADE_MIN, SWIPE_AMOSTRAS_MIN, SWIPE_DURACAO_MIN,
    SWIPE_DURACAO_MAX, SWIPE_INTERVALO_MAX, SWIPE_PAUSA,
    SWIPE_TOLERANCIA_REPOUSO, DEBUG_SWIPE,
)


class SwipeRecognizer:
    def __init__(self):
        self.historico = deque()
        self.proximo_log = 0.0
        self.aguarda_pausa = False

    def diagnostico(self, agora, motivo):
        if DEBUG_SWIPE and agora >= self.proximo_log:
            logger.debug("CLEAN | %s", motivo)
            self.proximo_log = agora + 1.0

    def reset(self):
        self.historico.clear()
        self.aguarda_pausa = False

    def update(self, mao, agora):
        """Devolve a direção uma única vez por movimento contínuo."""
        if self.historico and agora - self.historico[-1][0] > SWIPE_INTERVALO_MAX:
            self.diagnostico(agora, "Deteção interrompida ou intervalo entre frames demasiado longo")
            self.reset()
        if not mao:
            return None

        # O landmark 0 já vem normalizado pelo Hand Landmarker.
        x, y = mao[0].x, mao[0].y
        if self.historico and abs(x - self.historico[-1][1]) > SWIPE_PASSO_MAX:
            self.diagnostico(agora, "Salto brusco do pulso")
            self.historico.clear()
        self.historico.append((agora, x, y))

        # Após um swipe, esperar que o pulso estabilize antes de aceitar outro.
        if self.aguarda_pausa:
            while abs(x - self.historico[0][1]) > SWIPE_TOLERANCIA_REPOUSO:
                self.historico.popleft()
            if agora - self.historico[0][0] >= SWIPE_PAUSA:
                self.reset()
            return None

        while agora - self.historico[0][0] > SWIPE_DURACAO_MAX:
            self.historico.popleft()
        if len(self.historico) < SWIPE_AMOSTRAS_MIN:
            return None

        # Procurar o início do movimento de trás para a frente. Assim, levantar
        # a mão ou mudar de direção antes do swipe não invalida a trajetória.
        anterior = x
        percurso = 0.0
        minimo_y = maximo_y = y
        maior_deslocamento = 0.0
        motivo = "a acompanhar o pulso"
        for quantidade, (inicio, x_inicial, altura) in enumerate(reversed(self.historico), 1):
            percurso += abs(anterior - x_inicial)
            anterior = x_inicial
            minimo_y = min(minimo_y, altura)
            maximo_y = max(maximo_y, altura)
            if maximo_y - minimo_y > SWIPE_VARIACAO_VERTICAL_MAX:
                motivo = "desvio vertical excessivo"
                break

            deslocamento = x - x_inicial
            maior_deslocamento = max(maior_deslocamento, abs(deslocamento))
            if abs(deslocamento) < SWIPE_DESLOCAMENTO_MIN:
                continue
            if quantidade < SWIPE_AMOSTRAS_MIN or agora - inicio < SWIPE_DURACAO_MIN:
                motivo = "movimento curto em tempo ou amostras"
                continue
            if abs(deslocamento) / percurso >= SWIPE_DIRECIONALIDADE_MIN:
                self.historico.clear()
                self.historico.append((agora, x, y))
                self.aguarda_pausa = True
                return "SWIPE_RIGHT" if deslocamento > 0 else "SWIPE_LEFT"
            motivo = "demasiados recuos"

        if maior_deslocamento >= 0.07 or maximo_y - minimo_y > SWIPE_VARIACAO_VERTICAL_MAX:
            self.diagnostico(agora, f"{motivo} | horizontal: {maior_deslocamento:.0%} (mínimo {SWIPE_DESLOCAMENTO_MIN:.0%})")
        return None
