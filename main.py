import time
import cv2


class HoudingsApp:
    def __init__(self, camera_index=0):
        self.camera = cv2.VideoCapture(camera_index)
        if not self.camera.isOpened():
            raise RuntimeError("Camera kon niet geopend worden.")
        self.actief = True
        self.frame = None
        self.fps = 0
        self.vorige_tijd = time.time()

    def invoer(self):
        toets = cv2.waitKey(1) & 0xFF
        if toets == ord("q"):
            self.actief = False

    def update(self):
        gelukt, frame = self.camera.read()
        if not gelukt:
            self.actief = False
            return
        self.frame = cv2.flip(frame, 1)

        nu = time.time()
        self.fps = 1 / (nu - self.vorige_tijd)
        self.vorige_tijd = nu

    def teken(self):
        if self.frame is None:
            return
        cv2.putText(self.frame, f"FPS: {self.fps:.0f}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(self.frame, "Druk q om te stoppen", (10, 60),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.imshow("Houdingscoach", self.frame)

    def run(self):
        while self.actief:
            self.update()
            self.teken()
            self.invoer()
        self.camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    try:
        app = HoudingsApp()
        app.run()
    except RuntimeError as fout:
        print(f"Fout: {fout}")