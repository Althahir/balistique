"""Module définissant la classe :class:`Tir`.

Le modèle physique retenu pour le périmètre de base est le tir balistique
*idéal* : on néglige la résistance de l'air et on considère une gravité
constante. Les grandeurs calculées (portée, temps de vol, hauteur maximale)
découlent alors directement de l'angle de tir et de la vitesse initiale.
"""

from __future__ import annotations

import math

# Valeur de la gravité terrestre au niveau de la mer, en m/s².
GRAVITE_TERRESTRE = 9.81


class Tir:
    """Représente un tir de projectile ainsi que ses résultats balistiques.

    :param angle: angle de tir en degrés, compris entre 0 et 90 inclus.
    :param vitesse_initiale: vitesse initiale du projectile en m/s (> 0).
    :raises ValueError: si l'angle ou la vitesse sont hors des bornes valides.
    """

    def __init__(self, angle: float, vitesse_initiale: float) -> None:
        if not 0 <= angle <= 90:
            raise ValueError("L'angle doit être compris entre 0 et 90 degrés.")
        if vitesse_initiale <= 0:
            raise ValueError("La vitesse initiale doit être strictement positive.")

        self.angle = float(angle)
        self.vitesse_initiale = float(vitesse_initiale)

        # Résultats, initialisés à zéro et renseignés par calculer().
        self.portee = 0.0
        self.temps_vol = 0.0
        self.hauteur_max = 0.0

    def calculer(self, gravite: float = GRAVITE_TERRESTRE) -> None:
        """Calcule la portée, le temps de vol et la hauteur maximale.

        Les résultats sont stockés dans les attributs de l'instance.

        Formules (tir idéal, sans frottement) :

        * portée      : ``R = v² · sin(2·θ) / g``
        * temps de vol: ``T = 2·v · sin(θ) / g``
        * hauteur max : ``H = v² · sin²(θ) / (2·g)``

        :param gravite: accélération de la pesanteur en m/s² (> 0).
        :raises ValueError: si la gravité n'est pas strictement positive.
        """
        if gravite <= 0:
            raise ValueError("La gravité doit être strictement positive.")

        angle_rad = math.radians(self.angle)
        vitesse = self.vitesse_initiale

        self.portee = vitesse**2 * math.sin(2 * angle_rad) / gravite
        self.temps_vol = 2 * vitesse * math.sin(angle_rad) / gravite
        self.hauteur_max = vitesse**2 * math.sin(angle_rad) ** 2 / (2 * gravite)

    def to_dict(self) -> dict:
        """Sérialise le tir sous forme de dictionnaire (pour CSV/JSON)."""
        return {
            "angle": self.angle,
            "vitesse_initiale": self.vitesse_initiale,
            "portee": self.portee,
            "temps_vol": self.temps_vol,
            "hauteur_max": self.hauteur_max,
        }

    @classmethod
    def from_dict(cls, donnees: dict) -> "Tir":
        """Reconstruit un :class:`Tir` à partir d'un dictionnaire.

        Les résultats déjà calculés sont restaurés s'ils sont présents,
        ce qui évite d'avoir à relancer :meth:`calculer` après un chargement.

        :param donnees: dictionnaire issu de :meth:`to_dict` (valeurs pouvant
            être des chaînes, comme c'est le cas après lecture d'un CSV).
        """
        tir = cls(float(donnees["angle"]), float(donnees["vitesse_initiale"]))
        tir.portee = float(donnees.get("portee", 0.0) or 0.0)
        tir.temps_vol = float(donnees.get("temps_vol", 0.0) or 0.0)
        tir.hauteur_max = float(donnees.get("hauteur_max", 0.0) or 0.0)
        return tir

    def __str__(self) -> str:
        """Représentation lisible, destinée à l'affichage utilisateur."""
        return (
            f"Tir(angle={self.angle:.1f}°, v0={self.vitesse_initiale:.1f} m/s) "
            f"→ portée={self.portee:.2f} m, "
            f"temps={self.temps_vol:.2f} s, "
            f"hauteur max={self.hauteur_max:.2f} m"
        )

    def __repr__(self) -> str:
        """Représentation technique, utile au débogage."""
        return (
            f"Tir(angle={self.angle!r}, "
            f"vitesse_initiale={self.vitesse_initiale!r})"
        )
