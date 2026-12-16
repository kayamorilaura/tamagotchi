"""Necessidades do animal virtual e respetivos registos."""
from config import (
    MODO_DEMONSTRACAO, DURACAO_NECESSIDADES_HORAS,
    DURACAO_DEMONSTRACAO_SEGUNDOS, TAXA_SACIEDADE,
    TAXA_HIGIENE, TAXA_FELICIDADE, INTERVALO_LOG_NECESSIDADES,
)
from utils.log import log_necessidades


class Needs:
    def __init__(self, agora):
        self.saciedade = self.higiene = self.felicidade = 100.0
        self.ultimo_log = agora

    def limpar(self):
        self.higiene = 100.0

    def brincar(self, bonus):
        self.felicidade = min(100, self.felicidade + bonus)

    def alimentar(self, quantidade=25):
        self.saciedade = min(100, self.saciedade + quantidade)

    def update(self, dt, agora):
        # Diminuir proporcionalmente ao tempo, não ao número de frames.
        duracao = (DURACAO_DEMONSTRACAO_SEGUNDOS if MODO_DEMONSTRACAO
                   else DURACAO_NECESSIDADES_HORAS * 3600)
        perda = 100 / duracao * dt
        self.saciedade = max(0, self.saciedade - perda * TAXA_SACIEDADE)
        self.higiene = max(0, self.higiene - perda * TAXA_HIGIENE)
        self.felicidade = max(0, self.felicidade - perda * TAXA_FELICIDADE)
        if agora - self.ultimo_log >= INTERVALO_LOG_NECESSIDADES:
            log_necessidades(self.saciedade, self.higiene, self.felicidade)
            self.ultimo_log = agora
