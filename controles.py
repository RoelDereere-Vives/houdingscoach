import math


def afstand(punt1, punt2):
    return math.dist((punt1.x, punt1.y), (punt2.x, punt2.y))


class Controle:
    def __init__(self, naam, grens, melding):
        self.naam = naam
        self.grens = grens
        self.melding = melding

    def check(self, punten):
        return False


class AfstandControle(Controle):
    def check(self, punten):
        oogafstand = afstand(punten[2], punten[5])
        return oogafstand > self.grens


class WegkijkControle(Controle):
    def check(self, punten):
        oogafstand = afstand(punten[2], punten[5])
        return oogafstand < self.grens


class RugControle(Controle):
    def check(self, punten):
        neus = punten[0]
        links = punten[11]
        rechts = punten[12]

        schouder_y = (links.y + rechts.y) / 2
        schouderbreedte = afstand(links, rechts)
        if schouderbreedte == 0:
            return False

        # hoe hoog de neus boven de schouders zit, in "schouderbreedtes"
        hoofdhoogte = (schouder_y - neus.y) / schouderbreedte
        return hoofdhoogte < self.grens
