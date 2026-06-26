"""Tests du module :mod:`balistique.trajectoire`."""

from __future__ import annotations

import pytest

from balistique.tir import GRAVITE_TERRESTRE, Tir
from balistique.trajectoire import points_trajectoire


def test_nombre_de_points_respecte():
    """La trajectoire contient exactement le nombre de points demandé."""
    tir = Tir(angle=45, vitesse_initiale=50)
    points = points_trajectoire(tir, nombre_points=60)
    assert len(points) == 60


def test_depart_a_l_origine_et_retour_au_sol():
    """Le premier point est l'origine et le dernier revient au sol."""
    tir = Tir(angle=30, vitesse_initiale=40)
    points = points_trajectoire(tir, nombre_points=100)
    assert points[0] == (0.0, 0.0)
    assert points[-1][1] == pytest.approx(0.0, abs=1e-9)


def test_portee_finale_coherente_avec_la_formule():
    """L'abscisse finale correspond à la portée idéale calculée par Tir."""
    tir = Tir(angle=37, vitesse_initiale=55)
    tir.calculer()
    points = points_trajectoire(tir)
    assert points[-1][0] == pytest.approx(tir.portee, rel=1e-6)


def test_hauteur_maximale_coherente_avec_la_formule():
    """Le sommet de la trajectoire correspond à la hauteur max calculée."""
    tir = Tir(angle=60, vitesse_initiale=70)
    tir.calculer()
    hauteur_atteinte = max(y for _, y in points_trajectoire(tir, nombre_points=500))
    # Tolérance liée à l'échantillonnage discret du sommet.
    assert hauteur_atteinte == pytest.approx(tir.hauteur_max, rel=1e-3)


def test_symetrie_de_la_parabole():
    """La trajectoire idéale est symétrique : le sommet est à mi-portée."""
    tir = Tir(angle=45, vitesse_initiale=50)
    points = points_trajectoire(tir, nombre_points=501)
    indice_sommet = max(range(len(points)), key=lambda i: points[i][1])
    x_sommet = points[indice_sommet][0]
    x_final = points[-1][0]
    assert x_sommet == pytest.approx(x_final / 2, rel=1e-2)


def test_angle_horizontal_reste_au_sol():
    """Un tir à 0° ne décolle pas : tous les points restent au sol."""
    tir = Tir(angle=0, vitesse_initiale=50)
    points = points_trajectoire(tir)
    assert all(y == 0.0 for _, y in points)


def test_gravite_invalide_rejetee():
    """Une gravité nulle ou négative lève une erreur."""
    tir = Tir(angle=45, vitesse_initiale=50)
    with pytest.raises(ValueError):
        points_trajectoire(tir, gravite=0)


def test_nombre_de_points_insuffisant_rejete():
    """Demander moins de deux points lève une erreur."""
    tir = Tir(angle=45, vitesse_initiale=50)
    with pytest.raises(ValueError):
        points_trajectoire(tir, nombre_points=1)


def test_independance_vis_a_vis_de_la_gravite():
    """Une gravité plus forte réduit la portée (cohérence physique)."""
    tir = Tir(angle=45, vitesse_initiale=50)
    portee_terre = points_trajectoire(tir, gravite=GRAVITE_TERRESTRE)[-1][0]
    portee_jupiter = points_trajectoire(tir, gravite=24.8)[-1][0]
    assert portee_jupiter < portee_terre
    # Vérifie aussi l'ordre de grandeur : R ∝ 1/g.
    rapport = portee_terre / portee_jupiter
    assert rapport == pytest.approx(24.8 / GRAVITE_TERRESTRE, rel=1e-6)


def test_trajectoire_jamais_sous_le_sol():
    """Aucun point n'a une altitude négative (clamp à zéro)."""
    tir = Tir(angle=80, vitesse_initiale=90)
    assert all(y >= 0.0 for _, y in points_trajectoire(tir))
    # Et la trajectoire monte bien au-dessus du sol quelque part.
    assert any(y > 0.0 for _, y in points_trajectoire(tir))
