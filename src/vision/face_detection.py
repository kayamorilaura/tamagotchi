
"""
FACE_DETECTION.PY

Responsável pela deteção facial.

Conceitos para estudar:
- Grayscale
- MediaPipe Tasks e BlazeFace
- Haar Cascade (alternativa)
- Bounding Box
- Centro do retângulo
"""

import cv2
import time
import mediapipe as mp
from config import FACE_MODEL_PATH, FACE_DETECTION_CONFIDENCE


class FaceDetector:

    def __init__(self):
        """
        Inicializar a deteção facial com MediaPipe Tasks.
        Se faltar o modelo, utilizar o classificador do OpenCV.
        """

        # Manter o Haar Cascade como alternativa para a demonstração.
        self.detector = None
        self.classifier = None
        self.ultimo_timestamp = -1

        if FACE_MODEL_PATH.is_file():
            options = mp.tasks.vision.FaceDetectorOptions(
                base_options=mp.tasks.BaseOptions(
                    model_asset_path=str(FACE_MODEL_PATH)
                ),
                running_mode=mp.tasks.vision.RunningMode.VIDEO,
                min_detection_confidence=FACE_DETECTION_CONFIDENCE
            )
            self.detector = mp.tasks.vision.FaceDetector.create_from_options(options)
            print("Detecao facial: MediaPipe Tasks / BlazeFace")
        else:
            caminho = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
            self.classifier = cv2.CascadeClassifier(caminho)
            if self.classifier.empty():
                raise RuntimeError("Nao foi possivel carregar Haar Cascade.")
            print("Modelo BlazeFace ausente; a usar Haar Cascade. Consultar README.")

    def detect(self, frame):
        # Ambos os métodos devolvem o mesmo formato (x, y, w, h).
        # Assim não é necessário alterar a lógica do Mametchi.
        if self.detector is not None:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            imagem = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            timestamp = max(int(time.monotonic() * 1000), self.ultimo_timestamp + 1)
            self.ultimo_timestamp = timestamp
            resultado = self.detector.detect_for_video(imagem, timestamp)
            if not resultado.detections:
                return None
            maior = max(resultado.detections,
                        key=lambda d: d.bounding_box.width * d.bounding_box.height)
            caixa = maior.bounding_box
            altura, largura = frame.shape[:2]
            x1 = max(0, caixa.origin_x)
            y1 = max(0, caixa.origin_y)
            x2 = min(largura, caixa.origin_x + caixa.width)
            y2 = min(altura, caixa.origin_y + caixa.height)
            if x2 <= x1 or y2 <= y1:
                return None
            return x1, y1, x2 - x1, y2 - y1

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.classifier.detectMultiScale(gray, scaleFactor=1.1,
                                               minNeighbors=5, minSize=(60, 60))
        if len(faces) == 0:
            return None
        return tuple(map(int, max(faces, key=lambda face: face[2] * face[3])))

    def close(self):
        if self.detector is not None:
            self.detector.close()


    def get_center(self, face):
        """
        Calcula o centro do retângulo facial.
        """

        if face is None:
            return None

        x, y, w, h = face

        center_x = x + w // 2
        center_y = y + h // 2

        return center_x, center_y


    def draw(self, frame, face):
        """
        Desenha a deteção facial para testes.
        Não altera a lógica do Mametchi.
        """

        if face is None:
            return

        x, y, w, h = face

        # Retângulo verde à volta do rosto
        cv2.rectangle(
            frame,
            (x, y),
            (x + w, y + h),
            (0, 255, 0),
            2
        )

        # Marcar o centro do rosto
        center = self.get_center(face)

        cv2.circle(
            frame,
            center,
            5,
            (0, 0, 255),
            -1
        )
