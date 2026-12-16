"""Placar, zonas de escolha e contagem do PLAY no visor LCD."""
from math import sin, pi
import cv2
import numpy as np
from config import DEBUG_POSE
from interface.renderer import painel_transparente


PRETO, BRANCO = (0, 0, 0), (255, 255, 255)
DIGITOS = {
    1: ("0001100", "0011100", "0111100", "0111100", "0001100",
        "0001100", "0001100", "0111110", "0111110"),
    2: ("0111110", "1111111", "1100011", "0000111", "0001110",
        "0011100", "0111000", "1111111", "1111111"),
    3: ("0111110", "1111111", "1100011", "0000111", "0011110",
        "0000111", "1100011", "1111111", "0111110"),
}


def contagem(frame, jogo, topo_pet):
    meio = frame.shape[1] // 2
    px = max(2, min(8, (topo_pet - 112) // 12))
    salto = round(2 * px * sin(pi * min(1, (jogo.tempo % 1) / 0.42)))
    topo = topo_pet - 10 * px - salto
    # Contorno comum a todos os blocos, seguido do preenchimento preto.
    for margem, cor in ((max(2, px // 2), BRANCO), (0, PRETO)):
        for i, linha in enumerate(DIGITOS[jogo.numero]):
            for j, valor in enumerate(linha):
                if valor == "1":
                    x, y = meio - 7 * px // 2 + j * px, topo + i * px
                    cv2.rectangle(frame, (x-margem, y-margem),
                                  (x+px-1+margem, y+px-1+margem), cor, -1)
    for d in (-1, 1):
        x, y = meio + d * 6 * px, topo + (4 - d * 2) * px
        for cor, espessura in ((PRETO, 4), (BRANCO, 2)):
            cv2.line(frame, (x-px, y), (x+px, y), cor, espessura)
            cv2.line(frame, (x, y-px), (x, y+px), cor, espessura)


def zona(frame, d, ativo, tempo):
    h, w = frame.shape[:2]
    x1, x2 = (14, w//2-6) if d < 0 else (w//2+6, w-14)
    y1, y2 = 116, h-14
    r = 16
    pulso = sin(tempo * 6)
    alpha = 0.44 + 0.06 * pulso if ativo else 0.08
    # Guardar apenas os cantos para arredondar a ?rea transl?cida.
    cantos = []
    for x in (x1, x2-r):
        for y in (y1, y2-r):
            roi = frame[y:y+r, x:x+r]
            cantos.append((roi, roi.copy(), (r if x == x1 else 0, r if y == y1 else 0)))
    painel_transparente(frame, x1, y1, x2, y2, BRANCO, alpha)
    for roi, original, centro in cantos:
        # Repor s? os p?xeis exteriores ao arco.
        mask = np.full(roi.shape[:2], 255, np.uint8)
        cv2.circle(mask, centro, r, 0, -1)
        cv2.copyTo(original, mask, roi)

    pontos = []
    for centro, angulo in (((x1+r, y1+r), 180), ((x2-r, y1+r), 270),
                           ((x2-r, y2-r), 0), ((x1+r, y2-r), 90)):
        pontos.extend(cv2.ellipse2Poly(centro, (r, r), 0, angulo, angulo+90, 10))
    borda = [np.array(pontos)]
    if ativo:
        cv2.polylines(frame, borda, True, PRETO, 6, cv2.LINE_AA)
    cv2.polylines(frame, borda, True, BRANCO, 4 if ativo else 1, cv2.LINE_AA)
    x, y = (x1+x2)//2, y1 + 44
    raio = 26 if ativo else 17
    for cor, largura in ((BRANCO, 11), (PRETO, 6)):
        cv2.arrowedLine(frame, (x-raio*d, y), (x+raio*d, y), cor, largura,
                        cv2.LINE_AA, tipLength=0.46)


def desenhar_jogo(frame, jogo, topo_pet, pose):
    w = frame.shape[1]
    meio = w // 2
    if DEBUG_POSE and pose:
        for x, y in pose:
            cv2.circle(frame, (round(x*w), round(y*frame.shape[0])), 5, PRETO, -1)
    if jogo.numero:
        contagem(frame, jogo, topo_pet)

    mensagens = {
        "CENTERING": "PREPARAR",
        "WAIT_CENTER": "VOLTA AO CENTRO" if pose else "MOSTRA ROSTO E OMBROS",
        "COUNTDOWN": "PREPARA-TE",
        "CHOOSING": "ESCOLHE UM LADO" if pose else "MOSTRA ROSTO E OMBROS",
        "REVEAL": "ESQUERDA" if jogo.lado == -1 else "DIREITA",
        "WIN": "ACERTASTE!",
        "LOSE": "FALHASTE!",
        "GAME_OVER": "GANHASTE!" if jogo.acertos == 3 else "PERDESTE!",
    }
    if jogo.fase in ("CHOOSING", "REVEAL"):
        lado = jogo.escolha if jogo.fase == "REVEAL" else jogo.candidato
        for d in (-1, 1):
            zona(frame, d, lado == d, jogo.tempo)

    painel_transparente(frame, 7, 72, w-7, 104, BRANCO, 0.88)
    fonte = cv2.FONT_HERSHEY_SIMPLEX
    escala = min(0.52, w / 1050)
    for texto, x in ((f"TU {jogo.acertos}", w//9), (mensagens[jogo.fase], meio),
                     (f"PET {jogo.erros}", w-w//9)):
        largura = cv2.getTextSize(texto, fonte, escala, 1)[0][0]
        cv2.putText(frame, texto, (x-largura//2, 94), fonte, escala, PRETO, 1, cv2.LINE_AA)
