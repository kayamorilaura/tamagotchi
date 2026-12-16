#Composição da cena: os desenhos não alteram a imagem usada na inferência.
import cv2
from config import DEBUG_FACE, DEBUG_HAND
from interface.renderer import aplicar_lcd, draw_lcd_hud
from interface.play import desenhar_jogo


def renderizar(frame, face, rosto, hand, mao, pet, menu, ponto,
               feeding=None, pinca=None, cleaning=None, jogo=None, pose=None):
    if jogo is None:
        frame = aplicar_lcd(frame)
    if DEBUG_FACE:
        face.draw(frame, rosto)
    if jogo is not None:
        desenhar_jogo(frame, jogo, pet.y, pose)
    frame = pet.draw(frame)
    if cleaning is not None:
        cleaning.draw(frame)
    frame = menu.draw(frame)
    frame = draw_lcd_hud(frame, pet, menu)
    # Desenhar a mão no fim para que os pontos não fiquem tapados pelo menu.
    if DEBUG_HAND and jogo is None:
        hand.draw(frame, mao)
    if menu.visivel and ponto is not None:
        cv2.circle(frame, ponto, 12, (40, 60, 40), 2)
        cv2.circle(frame, ponto, 3, (255, 255, 255), -1)
    # A comida e a pinça são desenhadas depois da cena, como no ciclo original.
    if feeding is not None and menu.modo == "FEED":
        frame = feeding.draw(frame)
    if pinca is not None and jogo is None:
        cv2.circle(frame, pinca, 12, (0, 255, 0), 2)
    return frame
