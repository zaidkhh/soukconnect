"""Politiques de remise : le pattern Strategy (pour aller plus loin, TP3)."""

from decimal import Decimal
from typing import Protocol

from soukconnect.outils import arrondir


class PolitiqueRemise(Protocol):
    def appliquer(self, montant: Decimal) -> Decimal:
        """Renvoie le montant après remise."""
        ...


class SansRemise:
    def appliquer(self, montant: Decimal) -> Decimal:
        return montant


class RemiseRamadan:
    TAUX = Decimal("0.15")

    def appliquer(self, montant: Decimal) -> Decimal:
        return arrondir(montant * (1 - self.TAUX))


class RemisePro:
    TAUX = Decimal("0.10")

    def appliquer(self, montant: Decimal) -> Decimal:
        return arrondir(montant * (1 - self.TAUX))
