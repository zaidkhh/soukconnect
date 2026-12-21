"""Scénario de démonstration : python -m soukconnect.demo"""

from decimal import Decimal

from soukconnect.client import Client
from soukconnect.commande import Commande
from soukconnect.cooperative import Cooperative
from soukconnect.outils import formater_prix
from soukconnect.paiement import PaiementLivraison
from soukconnect.panier import Panier
from soukconnect.produit import ProduitEnStock


def main() -> None:
    # Fatima publie deux produits de sa coopérative
    mogador = Cooperative("Coopérative Argan Mogador", "Essaouira")
    huile = ProduitEnStock("ARG-250", "Huile d'argan 250 ml", Decimal("149.90"), 20, mogador)
    amlou = ProduitEnStock("ARG-310", "Amlou aux amandes 300 g", Decimal("89.00"), 12, mogador)
    mogador.publier(huile)
    mogador.publier(amlou)

    # Youssef remplit son panier puis commande
    youssef = Client("Youssef Alaoui", "youssef@example.ma", "Casablanca")
    panier = Panier(youssef)
    panier.ajouter(huile, 2)
    panier.ajouter(amlou)
    commande = Commande.depuis_panier(panier)
    commande.payer(PaiementLivraison())

    print(f"Commande {commande.numero} — {commande.statut.value}")
    for ligne in commande.lignes:
        print(f"  {ligne.quantite} × {ligne.produit.nom} : {formater_prix(ligne.sous_total())}")
    print(f"  Livraison : {formater_prix(commande.frais_livraison())}")
    print(f"  Total     : {formater_prix(commande.total())}")
    print(f"Stock restant d'huile : {huile.stock}")


if __name__ == "__main__":
    main()
