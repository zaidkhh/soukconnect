from decimal import Decimal

from soukconnect.client import Client
from soukconnect.commande import Commande
from soukconnect.panier import Panier
from soukconnect.produit import ProduitEnStock
from soukconnect.remise import RemisePro, RemiseRamadan, SansRemise


def test_sans_remise():
    assert SansRemise().appliquer(Decimal("100")) == Decimal("100")


def test_remise_ramadan_de_15_pourcent():
    assert RemiseRamadan().appliquer(Decimal("200")) == Decimal("170.00")


def test_remise_pro_arrondie_au_centime():
    assert RemisePro().appliquer(Decimal("149.95")) == Decimal("134.96")  # 134,955 → 134,96


def test_la_commande_applique_sa_politique_de_remise():
    panier = Panier(Client("Hôtel Mogador", "achats@hotel.ma", "Essaouira", est_pro=True))
    panier.ajouter(ProduitEnStock("ARG-250", "Huile d'argan", Decimal("149.90"), 50), 10)
    commande = Commande.depuis_panier(panier, remise=RemisePro())
    assert commande.sous_total() == Decimal("1349.10")  # 1 499,00 − 10 %
    assert commande.frais_livraison() == 0
