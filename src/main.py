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
from pet.feeding import Feeding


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
        feeding = Feeding()

        while True:
            # 1. Capturar um frame da webcam.
            frame = camera.read()
            if frame is None:
                break
            h, w = frame.shape[:2]

            # 2. Detetar rosto e mão na imagem original.
            rosto = face.detect(frame)
            centro = face.get_center(rosto)
            # Seguir apenas se existir um centro e a opção estiver ativa.
            rosto_x = centro[0] if centro is not None and SEGUIR_UTILIZADOR else None
            mao = hand.detect(frame)
            pontos = hand.get_points(mao, frame)

            # 3. Interpretar gestos: bruto, confirmado e evento de mudança.
            bruto, estavel, evento = gestures.update(pontos)
            pinca = gestures.get_pinch(pontos, bruto, estavel)
            ponto = gestures.get_pointer(pontos, bruto, estavel)
            if evento is not None:
                log_gesto(evento)
            menu.update(evento, ponto, w, h)

            # 4. Atualizar o pet uma única vez e concluir a interação.
            alvo_x, boca_aberta = feeding.preparar(menu.modo, pinca, pet, rosto_x, w, h)
            pet.update(w, h, alvo_x, menu.altura_ocupada(), boca_aberta)
            if feeding.concluir(menu.modo, pet):
                menu.modo = None

            # 5. Compor a cena final e os indicadores de interação.
            frame = renderizar(frame, face, rosto, hand, mao, pet, menu, ponto,
                               feeding, pinca)
            cv2.imshow(WINDOW_NAME, frame)
            # Encerrar a aplicação
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break


if __name__ == "__main__":
    main()
