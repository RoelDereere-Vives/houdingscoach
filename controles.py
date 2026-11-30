import math


def afstand(punt1, punt2):
    return math.dist((punt1.x, punt1.y), (punt2.x, punt2.y))


def neus_schouder(punten):
    schouder_y = (punten[11].y + punten[12].y) / 2
    return schouder_y - punten[0].y


def meten(punten):
    return (afstand(punten[2], punten[5]), afstand(punten[11], punten[12]), neus_schouder(punten))


class Controle:
    def __init__(self, naam, factor, melding, profiel):
        self.naam = naam
        self.factor = factor
        self.melding = melding
        self.profiel = profiel

    def grens(self, sleutel):
        return self.profiel.waarden[sleutel] * self.factor

    def check(self, punten):
        return False


class AfstandControle(Controle):
    def check(self, punten):
        oogafstand = afstand(punten[2], punten[5])
        return oogafstand > self.grens("oogafstand")


class WegkijkControle(Controle):
    def check(self, punten):
        oogafstand = afstand(punten[2], punten[5])
        return oogafstand < self.grens("oogafstand")


class RugControle(Controle):
    def check(self, punten):
        return neus_schouder(punten) < self.grens("neus_schouder")
