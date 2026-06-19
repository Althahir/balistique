"""Tests unitaires de la classe :class:`GestionnaireFichier`."""

import pytest

from balistique.gestionnaire_fichier import GestionnaireFichier
from balistique.tir import Tir


def _tirs() -> list[Tir]:
    """Fabrique une petite liste de tirs calculés (utilitaire de test)."""
    premier = Tir(45, 20)
    premier.calculer()
    second = Tir(30, 25)
    second.calculer()
    return [premier, second]


def test_csv_aller_retour(tmp_path):
    """Sauvegarde puis relecture CSV doivent préserver les données."""
    chemin = str(tmp_path / "tirs.csv")
    GestionnaireFichier.sauvegarder_csv(_tirs(), chemin)
    charges = GestionnaireFichier.charger_csv(chemin)

    assert len(charges) == 2
    assert charges[0].to_dict() == pytest.approx(_tirs()[0].to_dict())


def test_json_aller_retour(tmp_path):
    """Sauvegarde puis relecture JSON doivent préserver les données."""
    chemin = str(tmp_path / "tirs.json")
    GestionnaireFichier.sauvegarder_json(_tirs(), chemin)
    charges = GestionnaireFichier.charger_json(chemin)

    assert len(charges) == 2
    assert charges[1].to_dict() == pytest.approx(_tirs()[1].to_dict())


def test_charger_csv_fichier_absent(tmp_path):
    with pytest.raises(OSError):
        GestionnaireFichier.charger_csv(str(tmp_path / "inexistant.csv"))
