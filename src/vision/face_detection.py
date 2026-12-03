"""Deteção facial: MediaPipe Tasks, com Haar Cascade como alternativa explícita."""
import time
import cv2
import mediapipe as mp
from config import FACE_MODEL_PATH, FACE_DETECTION_CONFIDENCE

class FaceDetector:
    def __init__(self):
        self.detector = None
        self.classifier = None
        self.timestamp = -1
        if FACE_MODEL_PATH.is_file():
            options = mp.tasks.vision.FaceDetectorOptions(
                base_options=mp.tasks.BaseOptions(model_asset_path=str(FACE_MODEL_PATH)),
                running_mode=mp.tasks.vision.RunningMode.VIDEO,
                min_detection_confidence=FACE_DETECTION_CONFIDENCE)
            self.detector = mp.tasks.vision.FaceDetector.create_from_options(options)
            print("Face: MediaPipe Tasks / BlazeFace")
        else:
            print("Face: Haar Cascade (modelo BlazeFace ausente; consultar README)")
            self.classifier = cv2.CascadeClassifier(
                cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
            if self.classifier.empty():
                raise RuntimeError("Não foi possível carregar Haar Cascade")

    def detect(self, frame):
        if self.detector is not None:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            self.timestamp = max(time.monotonic_ns() // 1000000, self.timestamp + 1)
            result = self.detector.detect_for_video(image, self.timestamp)
            boxes = [(d.bounding_box.origin_x, d.bounding_box.origin_y,
                      d.bounding_box.width, d.bounding_box.height)
                     for d in result.detections]
        else:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            boxes = self.classifier.detectMultiScale(gray, scaleFactor=1.1,
                         minNeighbors=5, minSize=(60, 60))
        if len(boxes) == 0:
            return None
        x, y, w, h = map(int, max(boxes, key=lambda b: b[2]*b[3]))
        height, width = frame.shape[:2]
        x1, y1 = max(0, x), max(0, y)
        x2, y2 = min(width, x+w), min(height, y+h)
        if x2 <= x1 or y2 <= y1:
            return None
        return x1, y1, x2-x1, y2-y1

    def get_center(self, face):
        if face is None:
            return None
        x, y, w, h = face
        return x+w//2, y+h//2

    def draw(self, frame, face):
        if face is not None:
            x, y, w, h = face
            cv2.rectangle(frame, (x,y), (x+w,y+h), (0,255,0), 2)
            cv2.circle(frame, self.get_center(face), 5, (0,0,255), -1)

    def close(self):
        if self.detector is not None:
            self.detector.close()
