# Ciclo principal: captura, deteção, interação e apresentação.

from contextlib import ExitStack
import cv2
from config import WINDOW_NAME, SEGUIR_UTILIZADOR
from vision.camera import Camera
from vision.face_detection import FaceDetector
from vision.hand_detection import HandDetector
from vision.gestures import GestureRecognizer
from pet.pet import Mametchi
from interface.menu import Menu
from interface.scene import renderizar
from utils.log import log_gesto


def main():
    # ExitStack liberta os recursos mesmo que uma inicialização falhe
    with ExitStack() as recursos:
        recursos.callback(cv2.destroyAllWindows)
        camera = Camera()
        recursos.callback(camera.release)
        face = FaceDetector()
        recursos.callback(face.close)
        hand = HandDetector()
        recursos.callback(hand.close)
        gestures, pet, menu = GestureRecognizer(), Mametchi(), Menu()

        while True:
            # 1. Capturar um frame da webcam.
            frame = camera.read()
            if frame is None:
                break
            h, w = frame.shape[:2]

            # 2. Detetar rosto e mão na imagem original.
            rosto = face.detect(frame)
            centro = face.get_center(rosto) # Obtem as coordenadas
            rosto_x = centro[0] if centro is not None and SEGUIR_UTILIZADOR else None
            """
                centro[0] é a posição horizontal do rosto
                exige que tenha sido detetado um centro
                exige que SEGUIR_UTILIZADOR seja True
                Se alguma condição falhar, rosto_x fica com o valor None e não segue
            """
            mao = hand.detect(frame)
            pontos = hand.get_points(mao, frame)

            # 3. Interpretar e confirmar gestos.
            bruto, estavel, evento = gestures.update(pontos)
            """
            A função devolve três informações:
            bruto: gesto interpretado naquele momento.
            estavel: gesto confirmado ao longo de vários frames.
            evento: ação ou evento produzido pelo gesto.
            """

            if evento is not None:
                log_gesto(evento) # Registra um novo gesto confirmado
            # Verificar se o gesto de apontar foi confirmado
            if bruto == "POINTING" and estavel == "POINTING":
                    ponto = pontos[8] # Dedo indicador
            else:
                    ponto = None
            
            menu.update(evento, ponto, w, h)

            # 4. Atualizar o animal e desenhar a cena final.
            pet.update(w, h, rosto_x, menu.altura_ocupada())
            frame = renderizar(frame, face, rosto, hand, mao, pet, menu, ponto)
            cv2.imshow(WINDOW_NAME, frame)
            # Encerrar a aplicação
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break


if __name__ == "__main__":
    main()
