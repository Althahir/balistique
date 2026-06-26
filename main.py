"""Point d'entrée du simulateur balistique.

Lance, au choix, l'interface console (par défaut) ou l'interface graphique.

Usage :
    python main.py          # interface console (menu texte)
    python main.py --gui    # interface graphique (PyQt6)
"""

from __future__ import annotations

import sys

from balistique.simulateur import Simulateur


def main() -> None:
    """Initialise puis lance l'application selon le mode demandé."""
    # Affichage correct des accents, y compris sur une console Windows ancienne.
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

    simulateur = Simulateur()

    if "--gui" in sys.argv[1:]:
        # Import différé : l'IHM graphique ne charge PyQt6 qu'en cas de besoin.
        from balistique.interface_graphique import lancer

        lancer(simulateur)
    else:
        from balistique.interface_console import InterfaceConsole

        InterfaceConsole(simulateur).executer()


if __name__ == "__main__":
    main()
