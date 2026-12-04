#MediaPipe TASKS
#21 landmarks

import time
import cv2
import mediapipe as mp

from config import (
    HAND_MODEL_PATH,
    MAX_HANDS,
    HAND_DETECTION_CONFIDENCE,
    HAND_TRACKING_CONFIDENCE
)


class HandDetector:

    def __init__(self):
        # Inicialização
        options = mp.tasks.vision.HandLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(
                model_asset_path=str(HAND_MODEL_PATH) # Caminho para o modelo .task
            ),
            running_mode=mp.tasks.vision.RunningMode.VIDEO, # Processamento de uma sequência de imagens
            num_hands=MAX_HANDS, # Número máximo de mãos
            min_hand_detection_confidence=HAND_DETECTION_CONFIDENCE,
            min_tracking_confidence=HAND_TRACKING_CONFIDENCE
        )

        self.detector = (
            mp.tasks.vision.HandLandmarker
            .create_from_options(options)
        )

        self.ultimo_timestamp = -1


    # ======================================
    # DETEÇÃO DA MÃO
    # ======================================

    def detect(self, frame):

        rgb = cv2.cvtColor(
            frame, cv2.COLOR_BGR2RGB
        )

        imagem = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb
        )

        timestamp = max(
            int(time.monotonic() * 1000),
            self.ultimo_timestamp + 1
        )

        self.ultimo_timestamp = timestamp

        resultado = self.detector.detect_for_video(
            imagem,
            timestamp
        )

        if resultado.hand_landmarks:
            return resultado.hand_landmarks[0]

        return None


    # ======================================
    # CONVERSÃO PARA PIXELS
    # ======================================

    def get_points(self, landmarks, frame):

        if landmarks is None:
            return []

        altura, largura = frame.shape[:2]

        return [
            (
                int(ponto.x * largura),
                int(ponto.y * altura)
            )
            for ponto in landmarks
        ]


    # ======================================
    # REPRESENTAÇÃO VISUAL
    # ======================================

    def draw(self, frame, landmarks):

        pontos = self.get_points(landmarks, frame)

        if not pontos:
            return frame

        ligacoes = [
            (0, 1), (1, 2), (2, 3), (3, 4),
            (0, 5), (5, 6), (6, 7), (7, 8),
            (5, 9), (9, 10), (10, 11), (11, 12),
            (9, 13), (13, 14), (14, 15), (15, 16),
            (13, 17), (17, 18), (18, 19), (19, 20),
            (0, 17)
        ]

        # Desenhar as ligações entre as articulações
        for inicio, fim in ligacoes:

            cv2.line(
                frame,
                pontos[inicio],
                pontos[fim],
                (0, 0, 0),
                3
            )

            cv2.line(
                frame,
                pontos[inicio],
                pontos[fim],
                (255, 255, 255),
                1
            )

        # Desenhar os 21 landmarks
        for index, ponto in enumerate(pontos):

            raio = 6 if index == 8 else 4

            # Contorno preto
            cv2.circle(frame, ponto, raio, (0, 0, 0), -1)

            # Interior branco
            cv2.circle(frame, ponto, raio - 2, (255, 255, 255), -1)


    def close(self):
        self.detector.close()