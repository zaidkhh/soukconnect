from decimal import Decimal

import pytest

from soukconnect.client import Client
from soukconnect.exceptions import QuantiteInvalide, StockInsuffisant
from soukconnect.panier import Panier
from soukconnect.produit import Produit, ProduitEnStock


def nouveau_panier() -> Panier:
    return Panier(Client("Youssef Alaoui", "youssef@example.ma", "Casablanca"))


def huile(stock: int = 10) -> Produit:
    return ProduitEnStock("ARG-250", "Huile d'argan 250 ml", Decimal("149.90"), stock)


def tajine(stock: int = 5) -> Produit:
    return ProduitEnStock("POT-12", "Tajine de Safi", Decimal("220.00"), stock)


def test_un_panier_neuf_est_vide():
    panier = nouveau_panier()
    assert panier.est_vide()
    assert panier.sous_total() == Decimal("0")


def test_ajouter_un_produit():
    panier = nouveau_panier()
    panier.ajouter(huile(), 2)
    assert panier.nombre_articles() == 2
    assert panier.sous_total() == Decimal("299.80")


def test_ajouter_deux_fois_le_meme_produit_cumule_la_quantite():
    panier, produit = nouveau_panier(), huile()
    panier.ajouter(produit, 1)
    panier.ajouter(produit, 2)
    assert len(panier.lignes) == 1
    assert panier.quantite_de(produit) == 3


def test_on_ne_peut_pas_depasser_le_stock():
    panier, produit = nouveau_panier(), huile(stock=3)
    panier.ajouter(produit, 2)
    with pytest.raises(StockInsuffisant):
        panier.ajouter(produit, 2)  # 4 > 3
    assert panier.quantite_de(produit) == 2


def test_une_quantite_nulle_est_refusee():
    with pytest.raises(QuantiteInvalide):
        nouveau_panier().ajouter(huile(), 0)


def test_le_panier_ne_reserve_pas_le_stock():
    panier, produit = nouveau_panier(), huile(stock=10)
    panier.ajouter(produit, 4)
    assert produit.stock == 10


def test_retirer_une_partie_puis_tout():
    panier, produit = nouveau_panier(), huile()
    panier.ajouter(produit, 3)
    panier.retirer(produit, 1)
    assert panier.quantite_de(produit) == 2
    panier.retirer(produit)
    assert panier.est_vide()


def test_retirer_un_produit_absent_leve_une_erreur():
    with pytest.raises(KeyError):
        nouveau_panier().retirer(huile())


def test_changer_la_quantite():
    panier, produit = nouveau_panier(), tajine(stock=5)
    panier.ajouter(produit, 1)
    panier.changer_quantite(produit, 4)
    assert panier.quantite_de(produit) == 4
    with pytest.raises(StockInsuffisant):
        panier.changer_quantite(produit, 6)


def test_sous_total_de_plusieurs_lignes():
    panier = nouveau_panier()
    panier.ajouter(huile(), 2)  # 299,80
    panier.ajouter(tajine(), 1)  # 220,00
    assert panier.sous_total() == Decimal("519.80")
