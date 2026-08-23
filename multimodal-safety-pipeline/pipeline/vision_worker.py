import cv2
import threading
import time
from ultralytics import YOLO
from pipeline.fusion_engine import MultimodalSafetyFusion

class VisionWorker(threading.Thread):
    def __init__(self, fusion_engine: MultimodalSafetyFusion, camera_index: int = 0):
        super().__init__(daemon=True)
        self.fusion_engine = fusion_engine
        self.camera_index = camera_index
        self.running = True
        self.model = YOLO("yolov8n.pt")

    def run(self):
        cap = cv2.VideoCapture(self.camera_index, cv2.CAP_DSHOW)
        if not cap.isOpened():
            print(f"[VisionWorker] Error: Camera index {self.camera_index} unavailable.")
            return

        while self.running:
            ret, frame = cap.read()

            if not ret:
                time.sleep(0.01)
                continue

            results = self.model(frame, verbose=False)[0]

            for box in results.boxes:
                cls_id = int(box.cls[0])
                conf = float(box.conf[0])
                label = self.model.names[cls_id]

                if label == "person" and conf > 0.65:
                    x1, y1, x2, y2 = box.xyxy[0]
                    width = float(x2 - x1)
                    height = float(y2 - y1)

                    if width > height * 1.3:
                        self.fusion_engine.push_signal(
                            "vision", "person_fall", conf
                        )

                elif label in ["scissors", "knife"] and conf > 0.50:
                    self.fusion_engine.push_signal(
                        "vision", "weapon", conf
                    )

            time.sleep(0.03)

        cap.release()

    def stop(self):
        self.running = False
