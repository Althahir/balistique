"""Tests unitaires de la classe :class:`Tir`."""

import math

import pytest

from balistique.tir import Tir


def test_calcul_valeurs_de_reference():
    """Les formules balistiques doivent donner les valeurs théoriques."""
    tir = Tir(45, 20)
    tir.calculer(9.81)

    angle_rad = math.radians(45)
    assert tir.portee == pytest.approx(20**2 * math.sin(2 * angle_rad) / 9.81)
    assert tir.temps_vol == pytest.approx(2 * 20 * math.sin(angle_rad) / 9.81)
    assert tir.hauteur_max == pytest.approx(
        20**2 * math.sin(angle_rad) ** 2 / (2 * 9.81)
    )


def test_portee_maximale_a_45_degres():
    """À vitesse égale, la portée est maximale autour de 45°."""
    portees = {}
    for angle in (30, 45, 60):
        tir = Tir(angle, 30)
        tir.calculer()
        portees[angle] = tir.portee
    assert portees[45] > portees[30]
    assert portees[45] > portees[60]


def test_symetrie_angles_complementaires():
    """Deux angles complémentaires (30° et 60°) donnent la même portée."""
    petit = Tir(30, 25)
    petit.calculer()
    grand = Tir(60, 25)
    grand.calculer()
    assert petit.portee == pytest.approx(grand.portee)


@pytest.mark.parametrize("angle", [-1, 91, 180])
def test_angle_invalide(angle):
    with pytest.raises(ValueError):
        Tir(angle, 10)


@pytest.mark.parametrize("vitesse", [0, -5])
def test_vitesse_invalide(vitesse):
    with pytest.raises(ValueError):
        Tir(45, vitesse)


def test_gravite_invalide():
    tir = Tir(45, 20)
    with pytest.raises(ValueError):
        tir.calculer(0)


def test_serialisation_roundtrip():
    """to_dict puis from_dict doivent restituer un tir équivalent."""
    tir = Tir(40, 18)
    tir.calculer()
    copie = Tir.from_dict(tir.to_dict())
    assert copie.to_dict() == pytest.approx(tir.to_dict())


def test_from_dict_valeurs_textuelles():
    """from_dict doit accepter des valeurs sous forme de chaînes (cas CSV)."""
    donnees = {
        "angle": "45",
        "vitesse_initiale": "20",
        "portee": "40.77",
        "temps_vol": "2.88",
        "hauteur_max": "10.19",
    }
    tir = Tir.from_dict(donnees)
    assert tir.angle == pytest.approx(45.0)
    assert tir.portee == pytest.approx(40.77)
