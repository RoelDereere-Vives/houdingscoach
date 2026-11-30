import time
import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import winsound
from controles import afstand, AfstandControle, WegkijkControle, RugControle

# neus, oren, schouders, heupen
BELANGRIJKE_PUNTEN = (0, 2, 5, 11, 12, 23, 24)


class HoudingsApp:
    def __init__(self, camera_index=0):
        self.camera = cv2.VideoCapture(camera_index)
        if not self.camera.isOpened():
            raise RuntimeError("Camera kon niet geopend worden.")
        self.actief = True
        self.frame = None
        self.fps = 0
        self.vorige_tijd = time.time()

        basis = python.BaseOptions(model_asset_path="models/pose_landmarker_lite.task")
        opties = vision.PoseLandmarkerOptions(base_options=basis,
                                              running_mode=vision.RunningMode.VIDEO)
        self.landmarker = vision.PoseLandmarker.create_from_options(opties)
        self.punten = None

        self.laatste_geluid = 0

        self.controles = [
            AfstandControle("Afstand", 0.14, "Te dicht bij het scherm!"),
            WegkijkControle("Wegkijken", 0.08, "Let op!"),
            RugControle("Rug", 0.45, "Zit rechtop!"),
        ]
        self.tellers = {}
        for controle in self.controles:
            self.tellers[controle.naam] = 0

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

        rgb = cv2.cvtColor(self.frame, cv2.COLOR_BGR2RGB)
        mp_beeld = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        resultaat = self.landmarker.detect_for_video(mp_beeld, int(time.time() * 1000))

        if resultaat.pose_landmarks:
            self.punten = resultaat.pose_landmarks[0]
        else:
            self.punten = None

    def teken(self):
        if self.frame is None:
            return

        if self.punten is not None:
            hoogte, breedte, _ = self.frame.shape
            for nummer in BELANGRIJKE_PUNTEN:
                punt = self.punten[nummer]
                x = int(punt.x * breedte)
                y = int(punt.y * hoogte)
                cv2.circle(self.frame, (x, y), 6, (0, 0, 255), -1)
            cv2.line(self.frame, (int(self.punten[11].x * breedte), int(self.punten[11].y * hoogte)),
                        (int(self.punten[12].x * breedte), int(self.punten[12].y * hoogte)), (255, 0, 0), 2)
            oogafstand = afstand(self.punten[2], self.punten[5])
            cv2.putText(self.frame, f"Oogafstand: {oogafstand:.3f}", (10, 90),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

            mag_melden = time.time() - self.laatste_geluid > 3
            probleem = False
            y = 120
            for controle in self.controles:
                if controle.check(self.punten):
                    cv2.putText(self.frame, controle.melding, (10, y),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                    y += 30
                    probleem = True
                    if mag_melden:
                        self.tellers[controle.naam] += 1

            if probleem and mag_melden:
                winsound.PlaySound("geluiden/alarm.wav", winsound.SND_FILENAME | winsound.SND_ASYNC)
                self.laatste_geluid = time.time()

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
        self.landmarker.close()
        cv2.destroyAllWindows()

        for naam in self.tellers:
            print(f"{naam}: {self.tellers[naam]} meldingen")


if __name__ == "__main__":
    try:
        app = HoudingsApp()
        app.run()
    except RuntimeError as fout:
        print(f"Fout: {fout}")