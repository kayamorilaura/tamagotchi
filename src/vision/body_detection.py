"""Deteção de pose corporal para o modo PLAY."""
import cv2
import mediapipe as mp

from config import (
    MAX_POSES,
    POSE_MODEL_PATH,
    POSE_DETECTION_CONFIDENCE,
    POSE_PRESENCE_CONFIDENCE,
    POSE_TRACKING_CONFIDENCE,
)


class BodyDetector:
    def __init__(self):
        options = mp.tasks.vision.PoseLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(model_asset_path=str(POSE_MODEL_PATH)),
            running_mode=mp.tasks.vision.RunningMode.VIDEO,
            num_poses=MAX_POSES,
            min_pose_detection_confidence=POSE_DETECTION_CONFIDENCE,
            min_pose_presence_confidence=POSE_PRESENCE_CONFIDENCE,
            min_tracking_confidence=POSE_TRACKING_CONFIDENCE,
        )
        self.detector = mp.tasks.vision.PoseLandmarker.create_from_options(options)
        self.ultimo_timestamp = -1

    def detect(self, frame, agora):
        imagem = mp.Image(image_format=mp.ImageFormat.SRGB,
                          data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        self.ultimo_timestamp = max(int(agora * 1000), self.ultimo_timestamp + 1)
        poses = self.detector.detect_for_video(imagem, self.ultimo_timestamp).pose_landmarks
        if not poses:
            return None
        # Nariz e ombros em coordenadas normalizadas da imagem já espelhada.
        pontos = [poses[0][i] for i in (0, 11, 12)]
        if any(p.visibility < 0.5 or p.presence < 0.5 for p in pontos):
            return None
        return [(p.x, p.y) for p in pontos]

    def close(self):
        self.detector.close()
