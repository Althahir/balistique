"""Point d'entrée du simulateur balistique.

Lance l'interface console et la boucle principale du menu.

Usage :
    python main.py
"""

from __future__ import annotations

import sys

from balistique.interface_console import InterfaceConsole
from balistique.simulateur import Simulateur


def main() -> None:
    """Initialise puis lance l'application."""
    # Affichage correct des accents, y compris sur une console Windows ancienne.
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

    interface = InterfaceConsole(Simulateur())
    interface.executer()


if __name__ == "__main__":
    main()
