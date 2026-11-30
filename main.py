import time
import math
import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import winsound
from controles import meten, AfstandControle, WegkijkControle, RugControle
from profiel import Profiel

# neus, ogen, schouders, heupen
BELANGRIJKE_PUNTEN = (0, 2, 5, 11, 12, 23, 24)
KALIBRATIE_DUUR = 3


class HoudingsApp:
    def __init__(self, naam, camera_index=0):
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

        self.profiel = Profiel(naam)
        if self.profiel.laden():
            print(f"Profiel van {naam} geladen.")
        else:
            print(f"Geen profiel voor {naam}. Ga goed zitten en druk op k om te kalibreren.")

        self.kalibreren = False
        self.kalibratie_start = 0
        self.metingen = []
        self.klaar_tijd = 0

        self.controles = [
            AfstandControle("Afstand", 1.3, "Te dicht bij het scherm!", self.profiel),
            WegkijkControle("Wegkijken", 0.6, "Let op!", self.profiel),
            RugControle("Rug", 0.7, "Zit rechtop!", self.profiel),
        ]
        self.tellers = {}
        for controle in self.controles:
            self.tellers[controle.naam] = 0

    def invoer(self):
        toets = cv2.waitKey(1) & 0xFF
        if toets == ord("q"):
            self.actief = False
        if toets == ord("k") and not self.kalibreren:
            self.kalibreren = True
            self.kalibratie_start = time.time()
            self.metingen = []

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

        if self.kalibreren:
            if self.punten is not None:
                self.metingen.append(meten(self.punten))
            if time.time() - self.kalibratie_start >= KALIBRATIE_DUUR:
                self.kalibreren = False
                if len(self.metingen) > 0:
                    self.profiel.kalibratie_toevoegen(self.metingen)
                    self.klaar_tijd = time.time()
                    print(f"Kalibratie klaar: {self.profiel.waarden}")
                else:
                    print("Niemand gezien tijdens de kalibratie, probeer opnieuw.")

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

        if self.kalibreren:
            over = math.ceil(KALIBRATIE_DUUR - (time.time() - self.kalibratie_start))
            cv2.putText(self.frame, f"Kalibratie: blijf goed zitten... {over}", (10, 90),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        elif self.profiel.waarden is None:
            cv2.putText(self.frame, "Druk k om te kalibreren", (10, 90),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        elif self.punten is not None:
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

        if time.time() - self.klaar_tijd < 2:
            cv2.putText(self.frame, "Kalibratie klaar!", (10, 90),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        cv2.putText(self.frame, f"FPS: {self.fps:.0f}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(self.frame, "q = stoppen, k = kalibreren", (10, 60),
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
        naam = input("Wat is je naam? ").strip()
        app = HoudingsApp(naam)
        app.run()
    except RuntimeError as fout:
        print(f"Fout: {fout}")