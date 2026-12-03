
"""
MAIN.PY

Responsável pela coordenação dos módulos
do Tamagotchi Interativo.
"""

import cv2
import time

from config import (
    WINDOW_NAME,
    DEBUG_FACE,
    DEBUG_HAND,
    SEGUIR_UTILIZADOR,
    MENU_HOLD_SECONDS,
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
from interface.renderer import draw_label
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
    alvo = None
    inicio_alvo = None
    modo = None
    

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
            # ======================================
            # 5. ATUALIZAR O MAMETCHI
            # ======================================

            mametchi.update(
                frame_w,
                frame_h,
                rosto_x,
                espaco_menu=menu.altura_ocupada()
            )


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

            # A ponta do indicador (landmark 8) seleciona por permanência.
            # Perder o gesto ou sair da região cancela o temporizador.
            atual = (menu.detectar_botao(*pontos[8])
                     if menu.visivel and gesto == "POINTING"
                     and ultimo_gesto == "POINTING" and len(pontos) == 21 else None)
            agora = time.monotonic()
            if atual != alvo:
                alvo = atual
                inicio_alvo = agora if alvo is not None else None
            progresso = 0.0
            if alvo is not None and inicio_alvo is not None:
                progresso = min(1.0, (agora-inicio_alvo)/MENU_HOLD_SECONDS)
                if progresso >= 1.0:
                    modo = alvo
                    menu.selecionar(modo)
                    menu.fechar()
                    alvo = None
                    inicio_alvo = None
                    progresso = 0.0
            frame = menu.draw(frame, alvo=alvo, progresso=progresso)
            if modo is not None:
                cv2.putText(frame, modo + " (selecionado)", (10, 55),
                            cv2.FONT_HERSHEY_SIMPLEX, .6, (30,30,30), 2)

            draw_label(
                frame,
                f"Mametchi: {mametchi.estado}"
            )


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

        detector.close()
        hand_detector.close()

        camera.release()

        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
