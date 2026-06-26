"""Tests automatisés de l'IHM graphique (:mod:`balistique.interface_graphique`).

Ces tests s'exécutent **sans affichage réel** grâce à la plateforme Qt
« offscreen » : aucune fenêtre n'apparaît à l'écran. Si PyQt6 ou matplotlib
ne sont pas installés (environnement minimal), tout le module est
automatiquement ignoré (``pytest.importorskip``).

Les boîtes de dialogue modales (confirmation, sélection de fichier) sont
bloquantes : on les remplace par des doublures via ``monkeypatch`` afin que
les tests restent entièrement automatiques.
"""

from __future__ import annotations

import os

# La plateforme offscreen doit être sélectionnée AVANT toute QApplication.
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402

# Ignore proprement ces tests si les dépendances graphiques sont absentes.
pytest.importorskip("PyQt6")
matplotlib = pytest.importorskip("matplotlib")
matplotlib.use("Agg")

from PyQt6.QtWidgets import (  # noqa: E402
    QApplication,
    QFileDialog,
    QMessageBox,
)

from balistique.interface_graphique import FenetrePrincipale  # noqa: E402
from balistique.simulateur import Simulateur  # noqa: E402


@pytest.fixture(scope="session")
def app():
    """QApplication unique partagée par toute la session de test."""
    application = QApplication.instance() or QApplication([])
    yield application


@pytest.fixture
def fenetre(app):
    """Fenêtre fraîche pilotant un simulateur initialement vide."""
    fen = FenetrePrincipale(Simulateur())
    fen._maj_apercu()
    return fen


def test_fenetre_demarre_vide(fenetre):
    """À l'ouverture : aucun tir, tableau vide, titre correct."""
    assert len(fenetre.simulateur) == 0
    assert fenetre.table.rowCount() == 0
    assert fenetre.windowTitle() == "Simulateur balistique"


def test_curseurs_mettent_a_jour_les_libelles(fenetre):
    """Déplacer un curseur met à jour le libellé associé (aperçu live)."""
    fenetre.curseur_angle.setValue(30)
    fenetre.curseur_vitesse.setValue(120)
    assert "30" in fenetre.label_angle.text()
    assert "120" in fenetre.label_vitesse.text()


def test_tirer_enregistre_et_remplit_le_tableau(fenetre):
    """Le bouton Tirer ajoute un tir au simulateur et une ligne au tableau."""
    fenetre.curseur_angle.setValue(45)
    fenetre.curseur_vitesse.setValue(80)
    fenetre._tirer()
    assert len(fenetre.simulateur) == 1
    assert fenetre.table.rowCount() == 1
    # La première colonne affiche l'angle saisi.
    assert "45" in fenetre.table.item(0, 0).text()


def test_comparaison_met_en_evidence_le_meilleur(fenetre):
    """Avec plusieurs tirs, le meilleur (portée max) est bien identifié."""
    fenetre.curseur_vitesse.setValue(100)
    fenetre.curseur_angle.setValue(45)  # portée maximale à 45°
    fenetre._tirer()
    fenetre.curseur_angle.setValue(20)
    fenetre._tirer()
    meilleur = fenetre.simulateur.meilleur_tir()
    assert meilleur is not None
    assert meilleur.angle == pytest.approx(45.0)


def test_cible_atteinte(fenetre):
    """Si la portée tombe dans la tolérance, le verdict est « atteinte »."""
    fenetre.curseur_angle.setValue(45)
    fenetre.curseur_vitesse.setValue(80)
    portee = fenetre._tir_courant().portee
    fenetre.champ_cible.setValue(portee)  # cible exactement sur la portée
    fenetre.champ_tolerance.setValue(5)
    assert "ATTEINTE" in fenetre.label_resultat.text()


def test_cible_manquee(fenetre):
    """Si la portée est hors tolérance, le verdict est « manquée »."""
    fenetre.curseur_angle.setValue(45)
    fenetre.curseur_vitesse.setValue(80)
    fenetre.champ_cible.setValue(1.0)  # cible volontairement très proche
    fenetre.champ_tolerance.setValue(1.0)
    assert "manquée" in fenetre.label_resultat.text()


def test_statistiques_sans_tir(fenetre, monkeypatch):
    """Sans tir, la boîte de statistiques signale l'absence de données."""
    captures = {}
    monkeypatch.setattr(
        QMessageBox,
        "information",
        lambda parent, titre, message, *a, **k: captures.update(message=message),
    )
    fenetre._afficher_statistiques()
    assert "Aucun tir" in captures["message"]


def test_statistiques_affiche_les_grandeurs(fenetre, monkeypatch):
    """Avec des tirs, la boîte récapitule nombre, moyenne, min, max et écart-type."""
    captures = {}
    monkeypatch.setattr(
        QMessageBox,
        "information",
        lambda parent, titre, message, *a, **k: captures.update(message=message),
    )
    fenetre.curseur_vitesse.setValue(100)
    fenetre.curseur_angle.setValue(45)
    fenetre._tirer()
    fenetre.curseur_angle.setValue(30)
    fenetre._tirer()

    fenetre._afficher_statistiques()
    message = captures["message"]
    assert "Tirs : 2" in message
    for libelle in ("moyenne", "minimale", "maximale", "Écart-type"):
        assert libelle in message


def test_effacer_vide_apres_confirmation(fenetre, monkeypatch):
    """Effacer supprime tous les tirs lorsque l'utilisateur confirme."""
    fenetre._tirer()
    assert len(fenetre.simulateur) == 1
    # On simule un clic sur « Oui » dans la boîte de confirmation.
    monkeypatch.setattr(
        QMessageBox,
        "question",
        lambda *a, **k: QMessageBox.StandardButton.Yes,
    )
    fenetre._effacer()
    assert len(fenetre.simulateur) == 0
    assert fenetre.table.rowCount() == 0


def test_sauvegarder_puis_charger(app, monkeypatch, tmp_path):
    """Aller-retour complet : sauvegarde JSON depuis l'IHM puis rechargement."""
    chemin = tmp_path / "tirs.json"

    # Doublures des dialogues bloquants.
    monkeypatch.setattr(
        QFileDialog, "getSaveFileName", lambda *a, **k: (str(chemin), "")
    )
    monkeypatch.setattr(
        QFileDialog, "getOpenFileName", lambda *a, **k: (str(chemin), "")
    )
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)

    # Fenêtre source : deux tirs, puis sauvegarde.
    source = FenetrePrincipale(Simulateur())
    source._maj_apercu()
    source.curseur_angle.setValue(40)
    source._tirer()
    source.curseur_angle.setValue(50)
    source._tirer()
    source._sauvegarder()
    assert chemin.exists()

    # Fenêtre cible (simulateur vide) : chargement depuis le même fichier.
    cible = FenetrePrincipale(Simulateur())
    cible._maj_apercu()
    cible._charger()
    assert len(cible.simulateur) == 2
    assert cible.table.rowCount() == 2
