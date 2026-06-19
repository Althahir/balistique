"""Tests unitaires de la classe :class:`Simulateur`."""

import pytest

from balistique.simulateur import Simulateur
from balistique.tir import Tir


def _tir(angle: float, vitesse: float, gravite: float = 9.81) -> Tir:
    """Fabrique un tir déjà calculé (utilitaire de test)."""
    tir = Tir(angle, vitesse)
    tir.calculer(gravite)
    return tir


def test_simulateur_vide():
    simulateur = Simulateur()
    assert len(simulateur) == 0
    assert simulateur.meilleur_tir() is None
    assert simulateur.comparer() == []


def test_ajouter_tir():
    simulateur = Simulateur()
    simulateur.ajouter_tir(_tir(45, 20))
    assert len(simulateur) == 1


def test_meilleur_tir():
    simulateur = Simulateur()
    faible = _tir(10, 20)
    fort = _tir(45, 20)
    simulateur.ajouter_tir(faible)
    simulateur.ajouter_tir(fort)
    assert simulateur.meilleur_tir() is fort


def test_comparer_tri_decroissant():
    simulateur = Simulateur()
    for angle in (10, 45, 30):
        simulateur.ajouter_tir(_tir(angle, 20))
    portees = [tir.portee for tir in simulateur.comparer()]
    assert portees == sorted(portees, reverse=True)


def test_vider():
    simulateur = Simulateur()
    simulateur.ajouter_tir(_tir(45, 20))
    simulateur.vider()
    assert len(simulateur) == 0


def test_gravite_invalide():
    with pytest.raises(ValueError):
        Simulateur(0)
