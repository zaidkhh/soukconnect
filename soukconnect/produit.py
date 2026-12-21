"""Les produits vendus par les coopératives : une hiérarchie de classes."""

from __future__ import annotations

import re
from abc import ABC, abstractmethod
from decimal import Decimal

from soukconnect.cooperative import Cooperative
from soukconnect.exceptions import QuantiteInvalide, StockInsuffisant
from soukconnect.outils import arrondir

MOTIF_SKU = re.compile(r"^[A-Z]{3}-[0-9]{2,4}$")  # ex. ARG-250, TAP-01
DELAI_EXPEDITION_JOURS = 3  # préparation + transport, en jours


def verifier_quantite(quantite: int) -> None:
    """Refuse toute quantité qui n'est pas un entier strictement positif."""
    if isinstance(quantite, bool) or not isinstance(quantite, int) or quantite <= 0:
        raise QuantiteInvalide(f"Quantité invalide : {quantite!r}")


class Produit(ABC):
    """Ce que tous les produits ont en commun. Classe abstraite : jamais instanciée seule.

    Par défaut, un produit est toujours disponible et n'a pas de stock à gérer ;
    ProduitEnStock redéfinit ce comportement.
    """

    def __init__(self, sku: str, nom: str, prix: Decimal, cooperative: Cooperative | None = None):
        if not MOTIF_SKU.match(sku):
            raise ValueError(f"SKU invalide : {sku!r} (attendu : ABC-123)")
        self._sku = sku
        self.nom = nom
        self.prix = prix
        self._cooperative = cooperative

    # --- Propriétés communes -----------------------------------------------------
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
    def cooperative(self) -> Cooperative | None:
        return self._cooperative

    # --- Ce que chaque sous-classe DOIT définir ------------------------------------
    @property
    @abstractmethod
    def poids_kg(self) -> Decimal:
        """Poids à expédier, en kilogrammes (0 si rien à expédier)."""

    @abstractmethod
    def delai_livraison_jours(self) -> int:
        """Nombre de jours avant que le client reçoive le produit."""

    # --- Comportement par défaut, redéfinissable ----------------------------------
    def est_disponible(self, quantite: int = 1) -> bool:
        return True

    def verifier_disponibilite(self, quantite: int) -> None:
        """Lève StockInsuffisant si la quantité ne peut pas être servie."""
        if not self.est_disponible(quantite):
            raise StockInsuffisant(self.sku, quantite, 0)

    def reserver(self, quantite: int) -> None:
        verifier_quantite(quantite)
        self.verifier_disponibilite(quantite)

    def liberer(self, quantite: int) -> None:
        verifier_quantite(quantite)

    def valeur_stock(self) -> Decimal:
        return Decimal("0")

    # --- Méthodes spéciales ----------------------------------------------------------
    def __eq__(self, autre: object) -> bool:
        return isinstance(autre, Produit) and self._sku == autre._sku

    def __hash__(self) -> int:
        return hash(self._sku)

    def __repr__(self) -> str:
        return f"{type(self).__name__}(sku={self._sku!r}, nom={self._nom!r})"


class ProduitEnStock(Produit):
    """Produit fabriqué à l'avance et stocké : huile d'argan, tajine, babouches…

    Invariant protégé par l'encapsulation : le stock n'est jamais négatif.
    """

    def __init__(
        self,
        sku: str,
        nom: str,
        prix: Decimal,
        stock: int = 0,
        cooperative: Cooperative | None = None,
        poids_kg: Decimal = Decimal("1"),
    ):
        super().__init__(sku, nom, prix, cooperative)
        if isinstance(stock, bool) or not isinstance(stock, int) or stock < 0:
            raise ValueError("Le stock initial doit être un entier positif ou nul")
        if poids_kg <= 0:
            raise ValueError("Un produit physique a un poids strictement positif")
        self._stock = stock
        self._poids_kg = poids_kg

    @property
    def stock(self) -> int:
        return self._stock

    @property
    def poids_kg(self) -> Decimal:
        return self._poids_kg

    def delai_livraison_jours(self) -> int:
        return DELAI_EXPEDITION_JOURS

    def est_disponible(self, quantite: int = 1) -> bool:
        return quantite <= self._stock

    def verifier_disponibilite(self, quantite: int) -> None:
        if not self.est_disponible(quantite):
            raise StockInsuffisant(self.sku, quantite, self._stock)

    def reserver(self, quantite: int) -> None:
        super().reserver(quantite)  # valide la quantité et la disponibilité
        self._stock -= quantite

    def liberer(self, quantite: int) -> None:
        super().liberer(quantite)
        self._stock += quantite

    def reapprovisionner(self, quantite: int) -> None:
        verifier_quantite(quantite)
        self._stock += quantite

    def valeur_stock(self) -> Decimal:
        return self.prix * self._stock

    def __repr__(self) -> str:
        return (
            f"ProduitEnStock(sku={self.sku!r}, nom={self.nom!r}, "
            f"prix=Decimal('{self.prix}'), stock={self._stock})"
        )


class ProduitSurMesure(Produit):
    """Produit fabriqué à la commande : toujours disponible, sans stock."""

    def __init__(
        self,
        sku: str,
        nom: str,
        prix: Decimal,
        delai_fabrication_jours: int,
        poids_kg: Decimal,
        cooperative: Cooperative | None = None,
    ):
        super().__init__(sku, nom, prix, cooperative)
        if delai_fabrication_jours < 1:
            raise ValueError("Le délai de fabrication est d'au moins un jour")
        if poids_kg <= 0:
            raise ValueError("Un produit physique a un poids strictement positif")
        self._delai_fabrication_jours = delai_fabrication_jours
        self._poids_kg = poids_kg

    @property
    def poids_kg(self) -> Decimal:
        return self._poids_kg

    def delai_livraison_jours(self) -> int:
        return self._delai_fabrication_jours + DELAI_EXPEDITION_JOURS


class ProduitNumerique(Produit):
    """Produit numérique : rien à expédier."""

    @property
    def poids_kg(self) -> Decimal:
        return Decimal("0")

    def delai_livraison_jours(self) -> int:
        return 0
