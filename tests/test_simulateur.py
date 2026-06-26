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


def test_statistiques_vide():
    simulateur = Simulateur()
    stats = simulateur.statistiques()
    assert stats == {
        "nombre": 0,
        "moyenne": 0.0,
        "minimum": 0.0,
        "maximum": 0.0,
        "ecart_type": 0.0,
    }


def test_statistiques_un_tir():
    simulateur = Simulateur()
    tir = _tir(45, 20)
    simulateur.ajouter_tir(tir)
    stats = simulateur.statistiques()
    assert stats["nombre"] == 1
    assert stats["moyenne"] == pytest.approx(tir.portee)
    assert stats["minimum"] == pytest.approx(tir.portee)
    assert stats["maximum"] == pytest.approx(tir.portee)
    # Un seul tir : aucune dispersion.
    assert stats["ecart_type"] == pytest.approx(0.0)


def test_statistiques_plusieurs_tirs():
    simulateur = Simulateur()
    tirs = [_tir(10, 20), _tir(45, 20), _tir(30, 20)]
    for tir in tirs:
        simulateur.ajouter_tir(tir)

    portees = [tir.portee for tir in tirs]
    stats = simulateur.statistiques()
    assert stats["nombre"] == 3
    assert stats["moyenne"] == pytest.approx(sum(portees) / len(portees))
    assert stats["minimum"] == pytest.approx(min(portees))
    assert stats["maximum"] == pytest.approx(max(portees))
    # Le maximum correspond au meilleur tir.
    assert stats["maximum"] == pytest.approx(simulateur.meilleur_tir().portee)
    assert stats["ecart_type"] > 0.0


def test_gravite_invalide():
    with pytest.raises(ValueError):
        Simulateur(0)
