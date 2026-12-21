"""Les moyens de paiement : un contrat commun, plusieurs implémentations."""

from __future__ import annotations

import itertools
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal
from typing import Protocol

from soukconnect.exceptions import PaiementRefuse
from soukconnect.outils import formater_prix


@dataclass(frozen=True)
class RecuPaiement:
    """Trace d'un paiement. encaisse=False : l'argent sera reçu plus tard."""

    moyen: str
    montant: Decimal
    reference: str
    encaisse: bool


class MoyenPaiement(ABC):
    """Le contrat : tout moyen de paiement sait payer un montant."""

    libelle = "Moyen de paiement"

    @abstractmethod
    def payer(self, montant: Decimal) -> RecuPaiement:
        """Débite le montant ou lève PaiementRefuse."""

    @staticmethod
    def _verifier_montant(montant: Decimal) -> None:
        if montant <= 0:
            raise ValueError("Le montant à payer doit être strictement positif")


# --- La passerelle bancaire : une dépendance externe, cachée derrière une interface ---
class PasserelleBancaire(Protocol):
    def debiter(self, jeton: str, montant: Decimal) -> str:
        """Débite la carte représentée par le jeton ; renvoie la référence de transaction."""
        ...


class PasserelleSimulee:
    """Fausse passerelle pour le développement et la démonstration."""

    def __init__(self, plafond: Decimal = Decimal("20000")):
        self._plafond = plafond
        self._numeros = itertools.count(1)
        self.operations: list[tuple[str, Decimal]] = []

    def debiter(self, jeton: str, montant: Decimal) -> str:
        if montant > self._plafond:
            raise PaiementRefuse("Paiement refusé par la banque : plafond dépassé")
        self.operations.append((jeton, montant))
        return f"TX-{next(self._numeros):06d}"


def numero_carte_valide(numero: str) -> bool:
    """Algorithme de Luhn : détecte les fautes de frappe dans un numéro de carte."""
    chiffres = numero.replace(" ", "")
    if not chiffres.isdigit() or not 13 <= len(chiffres) <= 19:
        return False
    total = 0
    for position, caractere in enumerate(reversed(chiffres)):
        chiffre = int(caractere)
        if position % 2 == 1:  # un chiffre sur deux, en partant de la droite
            chiffre *= 2
            if chiffre > 9:
                chiffre -= 9
        total += chiffre
    return total % 10 == 0


# --- Les implémentations ---------------------------------------------------------------
class PaiementCarte(MoyenPaiement):
    libelle = "Carte bancaire"

    def __init__(self, numero_carte: str, passerelle: PasserelleBancaire):
        if not numero_carte_valide(numero_carte):
            raise ValueError("Numéro de carte invalide")
        self._fin = numero_carte.replace(" ", "")[-4:]  # jamais le numéro complet
        self._jeton = f"tok-{self._fin}"
        self._passerelle = passerelle

    def payer(self, montant: Decimal) -> RecuPaiement:
        self._verifier_montant(montant)
        reference = self._passerelle.debiter(self._jeton, montant)
        return RecuPaiement(self.libelle, montant, reference, encaisse=True)

    def __repr__(self) -> str:
        return f"PaiementCarte(**** {self._fin})"


class PaiementVirement(MoyenPaiement):
    libelle = "Virement bancaire"
    _references = itertools.count(1)

    def payer(self, montant: Decimal) -> RecuPaiement:
        self._verifier_montant(montant)
        reference = f"VIR-{next(self._references):06d}"
        return RecuPaiement(self.libelle, montant, reference, encaisse=False)


class PaiementLivraison(MoyenPaiement):
    libelle = "Paiement à la livraison"
    PLAFOND = Decimal("3000")

    def payer(self, montant: Decimal) -> RecuPaiement:
        self._verifier_montant(montant)
        if montant > self.PLAFOND:
            raise PaiementRefuse(f"Plafond dépassé : {formater_prix(self.PLAFOND)} maximum")
        reference = "À encaisser par le livreur"
        return RecuPaiement(self.libelle, montant, reference, encaisse=False)


class PaiementMobile(MoyenPaiement):
    """Ajouté en fin de TP3 : une classe de plus, aucune modification de Commande."""

    libelle = "Paiement mobile"
    _references = itertools.count(1)

    def __init__(self, telephone: str):
        numero = telephone.replace(" ", "")
        if not re.fullmatch(r"0[67][0-9]{8}", numero):
            raise ValueError("Numéro de mobile marocain attendu : 06… ou 07…")
        self._telephone = numero

    def payer(self, montant: Decimal) -> RecuPaiement:
        self._verifier_montant(montant)
        reference = f"MOB-{next(self._references):06d}"
        return RecuPaiement(self.libelle, montant, reference, encaisse=True)
