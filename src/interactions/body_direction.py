"""Classificar a posição horizontal sem confundir ausência com centro."""
from config import PLAY_ZONA_CENTRAL


def direcao_corpo(pontos):
    if pontos is None:
        return None
    nariz, ombro_a, ombro_b = pontos
    centro_ombros = (ombro_a[0] + ombro_b[0]) / 2
    x = (nariz[0] + centro_ombros) / 2
    if abs(x - 0.5) <= PLAY_ZONA_CENTRAL:
        return 0
    return -1 if x < 0.5 else 1
