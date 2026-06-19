"""Paquet du simulateur balistique (périmètre de base).

Regroupe les classes principales de l'application :

* :class:`~balistique.tir.Tir` : un tir et ses résultats balistiques ;
* :class:`~balistique.simulateur.Simulateur` : la collection de tirs ;
* :class:`~balistique.gestionnaire_fichier.GestionnaireFichier` : la persistance ;
* :class:`~balistique.interface_console.InterfaceConsole` : l'IHM en mode texte.
"""

from .gestionnaire_fichier import GestionnaireFichier
from .interface_console import InterfaceConsole
from .simulateur import Simulateur
from .tir import Tir

__all__ = ["Tir", "Simulateur", "GestionnaireFichier", "InterfaceConsole"]
