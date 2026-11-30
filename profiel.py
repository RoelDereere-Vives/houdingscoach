import json
from datetime import datetime


class Profiel:
    def __init__(self, naam, bestand="profielen.json"):
        self.naam = naam
        self.bestand = bestand
        self.waarden = None

    def alle_profielen(self):
        try:
            with open(self.bestand, "r") as f:
                return json.load(f)
        except FileNotFoundError:
            return {}
        except json.JSONDecodeError:
            print(f"{self.bestand} is beschadigd, er wordt een nieuw bestand gemaakt.")
            return {}

    def laden(self):
        profielen = self.alle_profielen()
        if self.naam in profielen:
            self.waarden = profielen[self.naam]
            return True
        return False

    def opslaan(self):
        profielen = self.alle_profielen()
        profielen[self.naam] = self.waarden
        with open(self.bestand, "w") as f:
            json.dump(profielen, f, indent=4)

    def kalibratie_toevoegen(self, metingen):
        totaal_oog = 0
        totaal_schouder = 0
        totaal_neus = 0
        for oog, schouder, neus in metingen:
            totaal_oog += oog
            totaal_schouder += schouder
            totaal_neus += neus

        aantal = len(metingen)
        self.waarden = {
            "oogafstand": round(totaal_oog / aantal, 4),
            "schouderbreedte": round(totaal_schouder / aantal, 4),
            "neus_schouder": round(totaal_neus / aantal, 4),
            "datum": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }
        self.opslaan()
