"""Composição da cena: os desenhos não alteram a imagem usada na inferência."""
import cv2
from config import DEBUG_FACE, DEBUG_HAND
from interface.renderer import aplicar_lcd, draw_lcd_hud


def renderizar(frame, face, rosto, hand, mao, pet, menu, ponto):
    frame = aplicar_lcd(frame)
    if DEBUG_FACE:
        face.draw(frame, rosto)
    frame = pet.draw(frame)
    frame = menu.draw(frame)
    frame = draw_lcd_hud(frame, pet, menu)
    # Desenhar a mão no fim para que os pontos não fiquem tapados pelo menu.
    if DEBUG_HAND:
        hand.draw(frame, mao)
    if menu.visivel and ponto is not None:
        cv2.circle(frame, ponto, 12, (40, 60, 40), 2)
        cv2.circle(frame, ponto, 3, (255, 255, 255), -1)
    return frame
