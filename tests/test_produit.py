from decimal import Decimal

import pytest

from soukconnect.cooperative import Cooperative
from soukconnect.exceptions import QuantiteInvalide, StockInsuffisant
from soukconnect.produit import Produit, ProduitEnStock


def creer_huile(stock: int = 10) -> Produit:
    cooperative = Cooperative("Coopérative Argan Mogador", "Essaouira")
    return ProduitEnStock("ARG-250", "Huile d'argan 250 ml", Decimal("149.90"), stock, cooperative)


def test_un_produit_garde_ses_attributs():
    huile = creer_huile()
    assert huile.sku == "ARG-250"
    assert huile.prix == Decimal("149.90")
    assert huile.stock == 10


@pytest.mark.parametrize("sku", ["arg-250", "ARG250", "AR-250", "ARG-1", ""])
def test_un_sku_mal_forme_est_refuse(sku):
    with pytest.raises(ValueError):
        ProduitEnStock(sku, "Huile", Decimal("10"))


def test_un_prix_negatif_ou_nul_est_refuse():
    with pytest.raises(ValueError):
        ProduitEnStock("ARG-250", "Huile", Decimal("0"))


def test_un_prix_en_float_est_refuse():
    with pytest.raises(TypeError):
        ProduitEnStock("ARG-250", "Huile", 149.90)


def test_reserver_diminue_le_stock():
    huile = creer_huile(stock=10)
    huile.reserver(3)
    assert huile.stock == 7


def test_le_stock_ne_devient_jamais_negatif():
    huile = creer_huile(stock=2)
    with pytest.raises(StockInsuffisant):
        huile.reserver(3)
    assert huile.stock == 2  # rien n'a bougé


@pytest.mark.parametrize("quantite", [0, -1, 2.5, "3", True])
def test_une_quantite_invalide_est_refusee(quantite):
    with pytest.raises(QuantiteInvalide):
        creer_huile().reserver(quantite)


def test_liberer_remet_en_stock():
    huile = creer_huile(stock=5)
    huile.reserver(5)
    huile.liberer(2)
    assert huile.stock == 2


def test_deux_produits_de_meme_sku_sont_egaux():
    assert creer_huile() == creer_huile(stock=99)


def test_la_cooperative_publie_ses_produits():
    huile = creer_huile()
    huile.cooperative.publier(huile)
    assert huile in huile.cooperative.produits
    with pytest.raises(ValueError):
        huile.cooperative.publier(huile)  # même SKU deux fois


def test_valeur_du_stock_de_la_cooperative():
    huile = creer_huile(stock=10)
    huile.cooperative.publier(huile)
    assert huile.cooperative.valeur_stock() == Decimal("1499.00")
