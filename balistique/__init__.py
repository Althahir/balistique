"""Paquet du simulateur balistique (périmètre de base).

Regroupe les classes principales de l'application :

* :class:`~balistique.tir.Tir` : un tir et ses résultats balistiques ;
* :class:`~balistique.simulateur.Simulateur` : la collection de tirs ;
* :class:`~balistique.gestionnaire_fichier.GestionnaireFichier` : la persistance ;
* :class:`~balistique.interface_console.InterfaceConsole` : l'IHM en mode texte.

L'IHM graphique (:mod:`balistique.interface_graphique`) n'est volontairement
pas importée ici : elle dépend de PyQt6 et n'est chargée qu'à la demande
(``python main.py --gui``).
"""

from .gestionnaire_fichier import GestionnaireFichier
from .interface_console import InterfaceConsole
from .simulateur import Simulateur
from .tir import Tir
from .trajectoire import points_trajectoire

__all__ = [
    "Tir",
    "Simulateur",
    "GestionnaireFichier",
    "InterfaceConsole",
    "points_trajectoire",
]
