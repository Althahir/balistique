"""Calcul des points de la trajectoire d'un :class:`~balistique.tir.Tir`.

Pour le périmètre actuel, le modèle physique est le tir *idéal* (gravité
constante, sans résistance de l'air). La position du projectile au cours du
temps s'exprime alors analytiquement :

* ``x(t) = v · cos(θ) · t``
* ``y(t) = v · sin(θ) · t − ½ · g · t²``

Ce module reste volontairement découplé de l'interface graphique : il ne
produit que des données (liste de points), ce qui le rend testable et
réutilisable par un futur modèle physique réaliste.
"""

from __future__ import annotations

import math

from .tir import GRAVITE_TERRESTRE, Tir


def points_trajectoire(
    tir: Tir,
    gravite: float = GRAVITE_TERRESTRE,
    nombre_points: int = 100,
) -> list[tuple[float, float]]:
    """Retourne les points ``(x, y)`` de la trajectoire d'un tir.

    Les points sont régulièrement répartis dans le temps, du départ
    (``t = 0``) jusqu'au retour au sol (``y = 0``).

    :param tir: le tir dont on veut la trajectoire.
    :param gravite: accélération de la pesanteur en m/s² (> 0).
    :param nombre_points: nombre de points échantillonnés (>= 2).
    :raises ValueError: si ``gravite`` ou ``nombre_points`` sont invalides.
    :return: liste de couples ``(x, y)``, le premier étant ``(0.0, 0.0)``.
    """
    if gravite <= 0:
        raise ValueError("La gravité doit être strictement positive.")
    if nombre_points < 2:
        raise ValueError("Il faut au moins deux points pour une trajectoire.")

    angle_rad = math.radians(tir.angle)
    vitesse = tir.vitesse_initiale

    # Temps de vol total (retour à l'altitude de départ).
    temps_vol = 2 * vitesse * math.sin(angle_rad) / gravite

    vx = vitesse * math.cos(angle_rad)
    vy = vitesse * math.sin(angle_rad)

    points: list[tuple[float, float]] = []
    for i in range(nombre_points):
        t = temps_vol * i / (nombre_points - 1)
        x = vx * t
        y = vy * t - 0.5 * gravite * t**2
        # On évite un infime y négatif au dernier point (erreur d'arrondi).
        points.append((x, max(0.0, y)))
    return points
