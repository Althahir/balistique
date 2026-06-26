"""Module définissant la classe :class:`Simulateur`.

Le simulateur gère la collection des tirs effectués et fournit les
opérations de comparaison de leurs performances.
"""

from __future__ import annotations

import statistics

from .tir import GRAVITE_TERRESTRE, Tir


class Simulateur:
    """Gère une collection de :class:`Tir` et leur comparaison.

    :param gravite: accélération de la pesanteur utilisée pour les calculs,
        en m/s² (> 0). Par défaut, la gravité terrestre.
    :raises ValueError: si la gravité n'est pas strictement positive.
    """

    def __init__(self, gravite: float = GRAVITE_TERRESTRE) -> None:
        if gravite <= 0:
            raise ValueError("La gravité doit être strictement positive.")
        self.gravite = float(gravite)
        self.tirs: list[Tir] = []

    def ajouter_tir(self, tir: Tir) -> None:
        """Ajoute un tir à la collection.

        :param tir: le tir à enregistrer. Ses résultats sont supposés déjà
            calculés ; dans le cas contraire, ils le sont ici par sécurité.
        """
        if tir.portee == 0.0 and tir.temps_vol == 0.0 and tir.angle not in (0, 90):
            tir.calculer(self.gravite)
        self.tirs.append(tir)

    def comparer(self) -> list[Tir]:
        """Retourne les tirs triés par portée décroissante (le plus performant
        en tête). La collection interne n'est pas modifiée."""
        return sorted(self.tirs, key=lambda tir: tir.portee, reverse=True)

    def meilleur_tir(self) -> Tir | None:
        """Retourne le tir de plus grande portée, ou ``None`` si aucun tir."""
        if not self.tirs:
            return None
        return max(self.tirs, key=lambda tir: tir.portee)

    def statistiques(self) -> dict:
        """Calcule des statistiques sur les portées des tirs enregistrés.

        L'écart-type retourné est celui de la *population* (l'ensemble des
        tirs constitue la totalité des données, et non un échantillon), ce qui
        reste défini même avec un seul tir.

        :returns: dictionnaire à clés ``nombre``, ``moyenne``, ``minimum``,
            ``maximum`` et ``ecart_type``. Toutes les grandeurs valent ``0``
            lorsqu'aucun tir n'est enregistré.
        """
        portees = [tir.portee for tir in self.tirs]
        if not portees:
            return {
                "nombre": 0,
                "moyenne": 0.0,
                "minimum": 0.0,
                "maximum": 0.0,
                "ecart_type": 0.0,
            }
        return {
            "nombre": len(portees),
            "moyenne": statistics.fmean(portees),
            "minimum": min(portees),
            "maximum": max(portees),
            "ecart_type": statistics.pstdev(portees),
        }

    def vider(self) -> None:
        """Supprime tous les tirs enregistrés."""
        self.tirs.clear()

    def __len__(self) -> int:
        """Nombre de tirs enregistrés."""
        return len(self.tirs)
