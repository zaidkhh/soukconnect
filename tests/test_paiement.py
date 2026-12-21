from decimal import Decimal

import pytest

from soukconnect.client import Client
from soukconnect.commande import Commande, StatutCommande
from soukconnect.exceptions import PaiementRefuse, TransitionInterdite
from soukconnect.paiement import (
    MoyenPaiement,
    PaiementCarte,
    PaiementLivraison,
    PaiementMobile,
    PaiementVirement,
    PasserelleSimulee,
    numero_carte_valide,
)
from soukconnect.panier import Panier
from soukconnect.produit import ProduitEnStock

CARTE_DE_TEST = "4111 1111 1111 1111"  # numéro de test classique, valide selon Luhn


def commande_de(prix: str) -> Commande:
    produit = ProduitEnStock("TAP-01", "Tapis", Decimal(prix), 10)
    panier = Panier(Client("Youssef", "youssef@example.ma", "Casablanca"))
    panier.ajouter(produit)
    return Commande.depuis_panier(panier)


@pytest.mark.parametrize(
    "numero, attendu",
    [(CARTE_DE_TEST, True), ("4111 1111 1111 1112", False), ("1234", False), ("abcd", False)],
)
def test_algorithme_de_luhn(numero, attendu):
    assert numero_carte_valide(numero) is attendu


def test_une_carte_invalide_est_refusee_des_la_creation():
    with pytest.raises(ValueError):
        PaiementCarte("4111 1111 1111 1112", PasserelleSimulee())


def test_la_carte_debite_la_passerelle_du_bon_montant():
    passerelle = PasserelleSimulee()
    recu = PaiementCarte(CARTE_DE_TEST, passerelle).payer(Decimal("184.90"))
    assert passerelle.operations == [("tok-1111", Decimal("184.90"))]
    assert recu.encaisse


def test_le_numero_complet_n_est_jamais_conserve():
    carte = PaiementCarte(CARTE_DE_TEST, PasserelleSimulee())
    assert "4111 1111 1111" not in repr(carte)
    assert "1111111111111111" not in str(vars(carte))


def test_paiement_a_la_livraison_plafonne():
    with pytest.raises(PaiementRefuse):
        PaiementLivraison().payer(Decimal("3000.01"))


def test_un_virement_reste_a_encaisser():
    assert not PaiementVirement().payer(Decimal("500")).encaisse


def test_paiement_mobile_numero_marocain():
    assert PaiementMobile("06 12 34 56 78").payer(Decimal("100")).reference.startswith("MOB-")
    with pytest.raises(ValueError):
        PaiementMobile("05 12 34 56 78")


def moyens_de_paiement() -> list[MoyenPaiement]:
    return [
        PaiementCarte(CARTE_DE_TEST, PasserelleSimulee()),
        PaiementVirement(),
        PaiementLivraison(),
        PaiementMobile("0612345678"),
    ]


@pytest.mark.parametrize("moyen", moyens_de_paiement(), ids=lambda m: type(m).__name__)
def test_polymorphisme_la_commande_accepte_tout_moyen(moyen):
    commande = commande_de("1200")
    recu = commande.payer(moyen)
    assert commande.statut is StatutCommande.PAYEE
    assert recu.montant == commande.total()
    assert commande.recu is recu


def test_un_paiement_refuse_laisse_la_commande_en_attente():
    commande = commande_de("3500")
    with pytest.raises(PaiementRefuse):
        commande.payer(PaiementLivraison())
    assert commande.statut is StatutCommande.EN_ATTENTE


def test_on_ne_debite_pas_deux_fois():
    passerelle = PasserelleSimulee()
    carte = PaiementCarte(CARTE_DE_TEST, passerelle)
    commande = commande_de("200")
    commande.payer(carte)
    with pytest.raises(TransitionInterdite):
        commande.payer(carte)
    assert len(passerelle.operations) == 1
