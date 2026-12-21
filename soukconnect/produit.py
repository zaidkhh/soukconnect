"""Le produit vendu par une coopérative."""

from __future__ import annotations

import re
from decimal import Decimal

from soukconnect.cooperative import Cooperative
from soukconnect.exceptions import QuantiteInvalide, StockInsuffisant
from soukconnect.outils import arrondir

MOTIF_SKU = re.compile(r"^[A-Z]{3}-[0-9]{2,4}$")  # ex. ARG-250, TAP-01


def verifier_quantite(quantite: int) -> None:
    """Refuse toute quantité qui n'est pas un entier strictement positif."""
    if isinstance(quantite, bool) or not isinstance(quantite, int) or quantite <= 0:
        raise QuantiteInvalide(f"Quantité invalide : {quantite!r}")


class Produit:
    """Un article du catalogue.

    Invariant protégé par l'encapsulation : le stock n'est jamais négatif.
    Il ne se modifie que par reserver(), liberer() et reapprovisionner().
    """

    def __init__(
        self,
        sku: str,
        nom: str,
        prix: Decimal,
        stock: int = 0,
        cooperative: Cooperative | None = None,
    ):
        if not MOTIF_SKU.match(sku):
            raise ValueError(f"SKU invalide : {sku!r} (attendu : ABC-123)")
        if isinstance(stock, bool) or not isinstance(stock, int) or stock < 0:
            raise ValueError("Le stock initial doit être un entier positif ou nul")
        self._sku = sku
        self.nom = nom  # passe par le setter, donc par la validation
        self.prix = prix
        self._stock = stock
        self._cooperative = cooperative

    # --- Propriétés ------------------------------------------------------------
    @property
    def sku(self) -> str:
        return self._sku

    @property
    def nom(self) -> str:
        return self._nom

    @nom.setter
    def nom(self, valeur: str) -> None:
        if not valeur or not valeur.strip():
            raise ValueError("Le nom du produit est obligatoire")
        self._nom = valeur.strip()

    @property
    def prix(self) -> Decimal:
        return self._prix

    @prix.setter
    def prix(self, valeur: Decimal) -> None:
        if not isinstance(valeur, Decimal):
            raise TypeError("Le prix doit être un Decimal, par exemple Decimal('149.90')")
        if valeur <= 0:
            raise ValueError("Le prix doit être strictement positif")
        self._prix = arrondir(valeur)

    @property
    def stock(self) -> int:
        return self._stock

    @property
    def cooperative(self) -> Cooperative | None:
        return self._cooperative

    # --- Comportement métier -----------------------------------------------------
    def est_disponible(self, quantite: int = 1) -> bool:
        return quantite <= self._stock

    def verifier_disponibilite(self, quantite: int) -> None:
        """Lève StockInsuffisant si la quantité ne peut pas être servie."""
        if not self.est_disponible(quantite):
            raise StockInsuffisant(self._sku, quantite, self._stock)

    def reserver(self, quantite: int) -> None:
        """Retire du stock la quantité commandée ; refuse un stock négatif."""
        verifier_quantite(quantite)
        self.verifier_disponibilite(quantite)
        self._stock -= quantite

    def liberer(self, quantite: int) -> None:
        """Remet en stock une quantité réservée (commande annulée)."""
        verifier_quantite(quantite)
        self._stock += quantite

    def reapprovisionner(self, quantite: int) -> None:
        """La coopérative ajoute des articles fabriqués."""
        verifier_quantite(quantite)
        self._stock += quantite

    # --- Méthodes spéciales --------------------------------------------------------
    def __eq__(self, autre: object) -> bool:
        return isinstance(autre, Produit) and self._sku == autre._sku

    def __hash__(self) -> int:
        return hash(self._sku)

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}(sku={self._sku!r}, nom={self._nom!r}, "
            f"prix=Decimal('{self._prix}'), stock={self._stock})"
        )
