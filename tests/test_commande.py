import re
from decimal import Decimal

import pytest

from soukconnect.client import Client
from soukconnect.commande import Commande, StatutCommande
from soukconnect.exceptions import PanierVide, StockInsuffisant, TransitionInterdite
from soukconnect.paiement import PaiementLivraison
from soukconnect.panier import Panier
from soukconnect.produit import Produit, ProduitEnStock

YOUSSEF = Client("Youssef Alaoui", "youssef@example.ma", "Casablanca")


def huile(stock: int = 10) -> Produit:
    return ProduitEnStock("ARG-250", "Huile d'argan 250 ml", Decimal("149.90"), stock)


def tapis(stock: int = 2) -> Produit:
    return ProduitEnStock("TAP-01", "Tapis Azilal 2 × 1 m", Decimal("1200.00"), stock)


def commande_de(*achats: tuple[Produit, int]) -> Commande:
    panier = Panier(YOUSSEF)
    for produit, quantite in achats:
        panier.ajouter(produit, quantite)
    return Commande.depuis_panier(panier)


def test_le_numero_suit_le_format_sc():
    assert re.fullmatch(r"SC-\d{4,}", commande_de((huile(), 1)).numero)


def test_deux_commandes_ont_des_numeros_differents():
    assert commande_de((huile(), 1)).numero != commande_de((huile(), 1)).numero


def test_commander_reserve_le_stock_et_vide_le_panier():
    produit = huile(stock=10)
    panier = Panier(YOUSSEF)
    panier.ajouter(produit, 3)
    commande = Commande.depuis_panier(panier)
    assert produit.stock == 7
    assert panier.est_vide()
    assert commande.statut is StatutCommande.EN_ATTENTE


def test_un_panier_vide_ne_donne_pas_de_commande():
    with pytest.raises(PanierVide):
        Commande.depuis_panier(Panier(YOUSSEF))


def test_reservation_tout_ou_rien():
    produit_ok, produit_rare = huile(stock=10), tapis(stock=1)
    panier = Panier(YOUSSEF)
    panier.ajouter(produit_ok, 2)
    panier.ajouter(produit_rare, 1)
    produit_rare.reserver(1)  # un autre client prend le dernier tapis entre-temps
    with pytest.raises(StockInsuffisant):
        Commande.depuis_panier(panier)
    assert produit_ok.stock == 10  # la réservation de l'huile a été défaite


def test_le_prix_est_fige_a_la_commande():
    produit = huile()
    commande = commande_de((produit, 2))
    produit.prix = Decimal("199.00")  # Fatima change son prix après la commande
    assert commande.sous_total() == Decimal("299.80")


def test_frais_de_livraison_sous_le_seuil():
    commande = commande_de((huile(), 1))  # 149,90 DH
    assert commande.frais_livraison() == Decimal("35")
    assert commande.total() == Decimal("184.90")


def test_livraison_gratuite_au_dela_de_500():
    commande = commande_de((tapis(), 1))  # 1 200 DH
    assert commande.frais_livraison() == Decimal("0")


def test_cycle_de_vie_normal():
    commande = commande_de((huile(), 1))
    commande.payer(PaiementLivraison())
    commande.expedier()
    commande.livrer()
    assert commande.statut is StatutCommande.LIVREE
    assert len(commande.historique) == 4


def test_on_ne_peut_pas_expedier_une_commande_non_payee():
    commande = commande_de((huile(), 1))
    with pytest.raises(TransitionInterdite):
        commande.expedier()


def test_on_ne_peut_pas_annuler_une_commande_expediee():
    commande = commande_de((huile(), 1))
    commande.payer(PaiementLivraison())
    commande.expedier()
    with pytest.raises(TransitionInterdite):
        commande.annuler()


def test_annuler_remet_le_stock():
    produit = huile(stock=10)
    commande = commande_de((produit, 4))
    commande.annuler()
    assert produit.stock == 10
    assert commande.statut is StatutCommande.ANNULEE
