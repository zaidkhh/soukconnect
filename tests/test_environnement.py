"""Premiers tests : l'environnement est prêt et le paquet s'importe."""

import sys
from decimal import Decimal

import soukconnect
from soukconnect.outils import formater_prix


def test_version_de_python_suffisante():
    assert sys.version_info >= (3, 12)


def test_le_paquet_a_une_version():
    assert soukconnect.__version__ == "0.1.0"


def test_formater_prix_en_dirhams():
    assert formater_prix(Decimal("149.9")) == "149,90 DH"


def test_formater_prix_avec_separateur_de_milliers():
    assert formater_prix(Decimal("1249.5")) == "1 249,50 DH"
