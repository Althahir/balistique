"""Module définissant la classe :class:`GestionnaireFichier`.

Cette classe regroupe, sous forme de méthodes statiques, la lecture et
l'écriture d'une liste de tirs aux formats CSV et JSON. Elle ne conserve
aucun état : elle se contente de (dé)sérialiser des objets :class:`Tir`.
"""

from __future__ import annotations

import csv
import json

from .tir import Tir

# Ordre des colonnes pour la sérialisation CSV.
CHAMPS = ["angle", "vitesse_initiale", "portee", "temps_vol", "hauteur_max"]


class GestionnaireFichier:
    """Persistance d'une liste de :class:`Tir` aux formats CSV et JSON."""

    @staticmethod
    def sauvegarder_csv(tirs: list[Tir], chemin: str) -> None:
        """Écrit les tirs dans un fichier CSV (avec ligne d'en-tête)."""
        with open(chemin, "w", newline="", encoding="utf-8") as fichier:
            redacteur = csv.DictWriter(fichier, fieldnames=CHAMPS)
            redacteur.writeheader()
            for tir in tirs:
                redacteur.writerow(tir.to_dict())

    @staticmethod
    def charger_csv(chemin: str) -> list[Tir]:
        """Lit un fichier CSV et reconstruit la liste de tirs."""
        with open(chemin, newline="", encoding="utf-8") as fichier:
            lecteur = csv.DictReader(fichier)
            return [Tir.from_dict(ligne) for ligne in lecteur]

    @staticmethod
    def sauvegarder_json(tirs: list[Tir], chemin: str) -> None:
        """Écrit les tirs dans un fichier JSON indenté et lisible."""
        donnees = [tir.to_dict() for tir in tirs]
        with open(chemin, "w", encoding="utf-8") as fichier:
            json.dump(donnees, fichier, indent=2, ensure_ascii=False)

    @staticmethod
    def charger_json(chemin: str) -> list[Tir]:
        """Lit un fichier JSON et reconstruit la liste de tirs."""
        with open(chemin, encoding="utf-8") as fichier:
            donnees = json.load(fichier)
        return [Tir.from_dict(element) for element in donnees]
