
"""
MAIN.PY

Responsável pela coordenação dos módulos
do Tamagotchi Interativo.
"""

import cv2

from config import (
    WINDOW_NAME,
    DEBUG_FACE,
    DEBUG_HAND,
    SEGUIR_UTILIZADOR,
    GESTURE_STABLE_FRAMES
)

# VISAO COMPUTACIONAL
from vision.camera import Camera
from vision.face_detection import FaceDetector
from vision.hand_detection import HandDetector
from vision.gestures import GestureRecognizer

# PERSONAGEM
from pet.pet import Mametchi

# INTERFACE
from interface.renderer import aplicar_lcd, draw_lcd_hud
from interface.menu import Menu

# LOGS
from utils.log import log_gesto


def main():

    # ======================================
    # INICIALIZAR OS COMPONENTES
    # ======================================

    mametchi = Mametchi()

    detector = FaceDetector()
    hand_detector = HandDetector()
    gesture_recognizer = GestureRecognizer()

    menu = Menu()
    camera = Camera()

    ultimo_gesto = "NONE"
    gesto_candidato = "NONE"
    contador_frames = 0
    

    try:

        while True:

            # ======================================
            # 1. CAPTURAR A WEBCAM
            # ======================================

            frame = camera.read()

            if frame is None:
                break

            frame_h, frame_w = frame.shape[:2]


            # ======================================
            # 2. DETETAR O ROSTO DO UTILIZADOR
            # ======================================

            rosto = detector.detect(frame)

            centro = detector.get_center(rosto)

            rosto_x = (
                centro[0]
                if centro is not None and SEGUIR_UTILIZADOR
                else None
            )


            # ======================================
            # 3. DETETAR A MAO DO UTILIZADOR
            # ======================================

            mao = hand_detector.detect(frame)

            pontos = hand_detector.get_points(
                mao,
                frame
            )


            # ======================================
            # 4. RECONHECER E VALIDAR OS GESTOS
            # ======================================

            gesto = gesture_recognizer.reconhecer(pontos)

            # Verificar se o gesto se mantém
            # em fotogramas consecutivos

            if gesto == gesto_candidato:
                contador_frames += 1
            else:
                gesto_candidato = gesto
                contador_frames = 1

            # Aceitar apenas gestos estáveis

            if contador_frames >= GESTURE_STABLE_FRAMES:

                if gesto_candidato != ultimo_gesto:

                    ultimo_gesto = gesto_candidato

                    log_gesto(ultimo_gesto)

                    # Executar a ação apenas quando
                    # um novo gesto é confirmado

                    if ultimo_gesto == "FIST":
                        menu.abrir()

                    elif ultimo_gesto == "OPEN_HAND":
                        menu.fechar()
            # A seleção utiliza a ponta do indicador (landmark 8).
            # Se o gesto ou a posição mudar, a contagem é cancelada.
            ponto = pontos[8] if gesto == "POINTING" and ultimo_gesto == "POINTING" else None
            menu.atualizar_selecao(ponto, frame_w, frame_h)


            # ======================================
            # 5. ATUALIZAR O MAMETCHI
            # ======================================

            mametchi.update(
                frame_w,
                frame_h,
                rosto_x,
                espaco_menu=menu.altura_ocupada()
            )


            # Aplicar o filtro apenas após a deteção da face e da mão.
            frame = aplicar_lcd(frame)

            # ======================================
            # 6. MOSTRAR AS DETECOES
            # ======================================

            if DEBUG_FACE:

                detector.draw(frame, rosto)

            if DEBUG_HAND:

                hand_detector.draw(frame, mao)


            # ======================================
            # 7. DESENHAR A INTERFACE
            # ======================================

            frame = mametchi.draw(frame)

            frame = menu.draw(frame)
            frame = draw_lcd_hud(frame, mametchi, menu)

            # Mostrar a ponta do indicador por cima do menu.
            # O cursor continua visível mesmo com o debug desligado.
            if menu.visivel and gesto == "POINTING" and len(pontos) == 21:
                cv2.circle(frame, pontos[8], 7, (255, 255, 255), -1)
                cv2.circle(frame, pontos[8], 7, (0, 0, 0), 2)



            # ======================================
            # 8. APRESENTAR A IMAGEM FINAL
            # ======================================

            cv2.imshow(WINDOW_NAME, frame)


            # ======================================
            # 9. INTERACOES TEMPORARIAS POR TECLADO
            # ======================================

            key = cv2.waitKey(1) & 0xFF

            # Encerrar a aplicacao
            if key == ord("q"):

                break

            # Abrir ou fechar o menu
            elif key == ord("m"):

                menu.toggle()

            # Selecionar FEED
            elif key == ord("1"):

                menu.selecionar("FEED")

            # Selecionar CLEAN
            elif key == ord("2"):

                menu.selecionar("CLEAN")

            # Selecionar PLAY
            elif key == ord("3"):

                menu.selecionar("PLAY")


    finally:

        # Libertar os recursos da aplicacao

        hand_detector.close()
        detector.close()

        camera.release()

        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
