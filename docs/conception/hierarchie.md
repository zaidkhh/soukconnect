# Héritage et interfaces (TP3)

```mermaid
classDiagram
    class Produit {
        <<abstract>>
        +sku: str
        +prix: Decimal
        +poids_kg()* Decimal
        +delai_livraison_jours()* int
        +est_disponible(quantite) bool
        +reserver(quantite)
        +valeur_stock() Decimal
    }
    class ProduitEnStock {
        -stock: int
        +reapprovisionner(quantite)
    }
    class ProduitSurMesure {
        -delai_fabrication_jours: int
    }
    class ProduitNumerique
    Produit <|-- ProduitEnStock
    Produit <|-- ProduitSurMesure
    Produit <|-- ProduitNumerique

    class MoyenPaiement {
        <<interface>>
        +payer(montant)* RecuPaiement
    }
    class PaiementCarte
    class PaiementVirement
    class PaiementLivraison
    class PaiementMobile
    MoyenPaiement <|.. PaiementCarte
    MoyenPaiement <|.. PaiementVirement
    MoyenPaiement <|.. PaiementLivraison
    MoyenPaiement <|.. PaiementMobile
    PaiementCarte --> PasserelleBancaire : dépend d'une abstraction
    Commande --> MoyenPaiement : payer(moyen)
```

## Décisions

- `Produit` est abstraite : chaque sous-classe décide de son poids et de son délai.
- Liskov : un `ProduitNumerique` pèse 0 kg au lieu de lever une erreur ; le calcul des frais de livraison fonctionne pour tous les produits sans `isinstance`.
- `Commande.payer(moyen)` ne connaît que `MoyenPaiement` : ajouter `PaiementMobile` n'a demandé aucune modification de `Commande` (ouvert/fermé).
- `PaiementCarte` reçoit sa passerelle en paramètre (inversion des dépendances) : on la remplace par `PasserelleSimulee` dans les tests.