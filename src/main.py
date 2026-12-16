# Ciclo principal: captura, deteção, interação e apresentação.

from contextlib import ExitStack
import time
import cv2
from config import WINDOW_NAME, SEGUIR_UTILIZADOR
from vision.camera import Camera
from vision.face_detection import FaceDetector
from vision.hand_detection import HandDetector
from vision.gestures import GestureRecognizer
from vision.swipe import SwipeRecognizer
from pet.pet import Mametchi
from interface.menu import Menu
from interface.scene import renderizar
from utils.log import log_gesto
from pet.feeding import Feeding
from pet.cleaning import Cleaning
from vision.body_detection import BodyDetector
from interactions.body_direction import direcao_corpo
from pet.playing import Playing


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
        cleaning = Cleaning()
        swipe = SwipeRecognizer()
        jogo = body = None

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
            if cleaning.inicio_onda is None:
                menu.update(evento, ponto, w, h)

            # 4. Atualizar o pet uma única vez e concluir a interação.
            agora = time.monotonic()
            pose = None
            if menu.visivel and menu.modo == "PLAY":
                menu.modo = None
            if menu.modo == "PLAY" and not pet.ocupado():
                if jogo is None:
                    jogo = Playing()
                if jogo.fase in ("WAIT_CENTER", "CHOOSING"):
                    if body is None:
                        body = BodyDetector()
                        recursos.callback(body.close)
                    pose = body.detect(frame, agora)
                bonus = jogo.update(agora, direcao_corpo(pose))
                if bonus is not None:
                    pet.necessidades.brincar(bonus)
                if jogo.fase == "DONE":
                    menu.modo = None
            if menu.modo != "PLAY":
                jogo = None
            em_limpeza = (menu.modo == "CLEAN" and not menu.visivel
                          and cleaning.inicio_onda is None and not pet.ocupado())
            cleaning.update(w, h, pet.higiene, menu.altura_ocupada(), em_limpeza, pinca, agora)

            coco_na_mao = cleaning.cocos.get(cleaning.coco_agarrado)
            alvo_x, boca_aberta = feeding.preparar(menu.modo, pinca, pet, rosto_x, w, h)
            pet.update(w, h, alvo_x, menu.altura_ocupada(), boca_aberta, coco_na_mao, jogo)
            if feeding.concluir(menu.modo, pet):
                menu.modo = None

            # Transportar um cocó não deve contar como um swipe.
            if em_limpeza and cleaning.coco_agarrado is None and pinca is None:
                direcao = swipe.update(mao, agora)
                if direcao:
                    log_gesto(f"CLEAN {direcao}")
                    cleaning.iniciar_onda(direcao, h, agora)
            else:
                swipe.reset()

            if cleaning.inicio_onda is not None and cleaning.avancar_onda(w, agora):
                pet.terminar_limpeza(agora)
                menu.modo = None

            # 5. Compor a cena final e os indicadores de interação.
            frame = renderizar(frame, face, rosto, hand, mao, pet, menu, ponto,
                               feeding, pinca, cleaning, jogo, pose)
            cv2.imshow(WINDOW_NAME, frame)
            # Encerrar a aplicação
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break


if __name__ == "__main__":
    main()
