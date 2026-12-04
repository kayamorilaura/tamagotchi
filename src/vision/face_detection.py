# BlazeFace - Deteção e centro do rosto

import cv2
import time
import mediapipe as mp

from config import FACE_MODEL_PATH, FACE_DETECTION_CONFIDENCE


class FaceDetector:

    def __init__(self):

        # Verificar se o modelo está disponível
        if not FACE_MODEL_PATH.is_file():
            raise FileNotFoundError(
                "Modelo BlazeFace não encontrado."
            )

        self.ultimo_timestamp = -1

        # Configurar o modelo para processar vídeo
        options = mp.tasks.vision.FaceDetectorOptions(
            base_options=mp.tasks.BaseOptions(
                model_asset_path=str(FACE_MODEL_PATH)
            ),
            running_mode=mp.tasks.vision.RunningMode.VIDEO,
            min_detection_confidence=FACE_DETECTION_CONFIDENCE
        )

        # Criar o detetor facial
        self.detector = (
            mp.tasks.vision.FaceDetector
            .create_from_options(options)
        )

    def detect(self, frame):

        # OpenCV utiliza BGR e MediaPipe utiliza RGB
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        imagem = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb
        )

        # Tempo atual em milissegundos
        timestamp = int(time.monotonic() * 1000)

        # Garantir timestamps crescentes
        if timestamp <= self.ultimo_timestamp:
            timestamp = self.ultimo_timestamp + 1

        self.ultimo_timestamp = timestamp

        # Executar a deteção facial
        resultado = self.detector.detect_for_video(
            imagem, timestamp
        )

        # Procurar o rosto com a maior área
        maior_area = 0
        caixa = None

        for deteccao in resultado.detections:

            rosto = deteccao.bounding_box
            area = rosto.width * rosto.height

            if area > maior_area:
                maior_area = area
                caixa = rosto

        # Nenhum rosto válido encontrado
        if caixa is None:
            return None

        # Dimensões da imagem
        altura, largura = frame.shape[:2]

        # Clipping: limitar o retângulo à imagem
        x1 = max(0, caixa.origin_x)
        y1 = max(0, caixa.origin_y)

        x2 = min(largura, caixa.origin_x + caixa.width)
        y2 = min(altura, caixa.origin_y + caixa.height)

        # Verificar se o retângulo é válido
        if x2 <= x1 or y2 <= y1:
            return None

        # Posição, largura e altura do rosto
        return x1, y1, x2 - x1, y2 - y1

    def get_center(self, face):

        # Calcular o centro da bounding box
        if face is None:
            return None

        x, y, w, h = face

        center_x = x + w // 2
        center_y = y + h // 2

        return center_x, center_y

    def draw(self, frame, face):

        # Representação visual para testes
        if face is None:
            return

        x, y, w, h = face

        # Retângulo do rosto
        cv2.rectangle(
            frame, (x, y), (x + w, y + h),
            (0, 255, 0), 2
        )

        # Centro do rosto
        center = self.get_center(face)

        cv2.circle(
            frame, center, 5,
            (0, 0, 255), -1
        )

    def close(self):

        # Libertar os recursos do modelo
        self.detector.close()