"""Interface graphique (IHM) du simulateur, fondée sur PyQt6.

Cette interface est une alternative à :class:`~balistique.interface_console`
.InterfaceConsole : elle pilote le même :class:`~balistique.simulateur`
.Simulateur, mais offre un contrôle interactif (curseurs) et une
visualisation des trajectoires via matplotlib.

Fonctionnalités couvertes (axe « visualisation graphique » du sujet) :

* tracé des trajectoires et aperçu en temps réel pendant le réglage ;
* comparaison de plusieurs tirs sur un même graphique ;
* définition d'une cible et indication d'atteinte (avec tolérance) ;
* statistiques de portée des tirs (moyenne, min, max, écart-type) ;
* sauvegarde / chargement des tirs (réutilise GestionnaireFichier).
"""

from __future__ import annotations

import sys

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication,
    QDoubleSpinBox,
    QFileDialog,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSlider,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from .gestionnaire_fichier import GestionnaireFichier
from .simulateur import Simulateur
from .tir import Tir
from .trajectoire import points_trajectoire

# Bornes des curseurs.
ANGLE_MIN, ANGLE_MAX = 0, 90
VITESSE_MIN, VITESSE_MAX = 1, 300


class FenetrePrincipale(QMainWindow):
    """Fenêtre principale de l'IHM graphique.

    :param simulateur: le simulateur dont les tirs sont affichés et enrichis.
    """

    def __init__(self, simulateur: Simulateur) -> None:
        super().__init__()
        self.simulateur = simulateur

        self.setWindowTitle("Simulateur balistique")
        self.resize(1000, 600)

        # Disposition générale : panneau de contrôle à gauche, graphe à droite.
        central = QWidget()
        disposition = QHBoxLayout(central)
        disposition.addLayout(self._construire_controles(), stretch=0)
        disposition.addWidget(self._construire_graphe(), stretch=1)
        self.setCentralWidget(central)

        self._redessiner()

    # ------------------------------------------------------------------ #
    #  Construction de l'interface                                        #
    # ------------------------------------------------------------------ #

    def _construire_controles(self) -> QVBoxLayout:
        """Construit le panneau de gauche (curseurs, cible, boutons, table)."""
        panneau = QVBoxLayout()

        titre = QLabel("SIMULATEUR BALISTIQUE")
        titre.setStyleSheet("font-weight: bold; font-size: 16px;")
        panneau.addWidget(titre)

        # --- Curseur d'angle ---
        self.label_angle = QLabel()
        panneau.addWidget(self.label_angle)
        self.curseur_angle = QSlider(Qt.Orientation.Horizontal)
        self.curseur_angle.setRange(ANGLE_MIN, ANGLE_MAX)
        self.curseur_angle.setValue(45)
        self.curseur_angle.valueChanged.connect(self._maj_apercu)
        panneau.addWidget(self.curseur_angle)

        # --- Curseur de vitesse ---
        self.label_vitesse = QLabel()
        panneau.addWidget(self.label_vitesse)
        self.curseur_vitesse = QSlider(Qt.Orientation.Horizontal)
        self.curseur_vitesse.setRange(VITESSE_MIN, VITESSE_MAX)
        self.curseur_vitesse.setValue(80)
        self.curseur_vitesse.valueChanged.connect(self._maj_apercu)
        panneau.addWidget(self.curseur_vitesse)

        # --- Bouton de tir ---
        bouton_tirer = QPushButton("Tirer")
        bouton_tirer.clicked.connect(self._tirer)
        panneau.addWidget(bouton_tirer)

        # --- Cible ---
        panneau.addWidget(QLabel("Cible — position X (m) :"))
        self.champ_cible = QDoubleSpinBox()
        self.champ_cible.setRange(0, 100000)
        self.champ_cible.setValue(300)
        self.champ_cible.valueChanged.connect(self._redessiner)
        panneau.addWidget(self.champ_cible)

        panneau.addWidget(QLabel("Cible — tolérance ± (m) :"))
        self.champ_tolerance = QDoubleSpinBox()
        self.champ_tolerance.setRange(0, 10000)
        self.champ_tolerance.setValue(10)
        self.champ_tolerance.valueChanged.connect(self._redessiner)
        panneau.addWidget(self.champ_tolerance)

        # --- Tableau des tirs ---
        panneau.addWidget(QLabel("Tirs enregistrés :"))
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(
            ["Angle", "V0", "Portée", "Temps", "H max"]
        )
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        panneau.addWidget(self.table)

        # --- Boutons de gestion ---
        ligne_boutons = QHBoxLayout()
        for libelle, action in (
            ("Statistiques", self._afficher_statistiques),
            ("Effacer", self._effacer),
            ("Sauvegarder", self._sauvegarder),
            ("Charger", self._charger),
        ):
            bouton = QPushButton(libelle)
            bouton.clicked.connect(action)
            ligne_boutons.addWidget(bouton)
        panneau.addLayout(ligne_boutons)

        # --- Étiquette de résultat ---
        self.label_resultat = QLabel("")
        self.label_resultat.setStyleSheet("font-weight: bold;")
        panneau.addWidget(self.label_resultat)

        return panneau

    def _construire_graphe(self) -> FigureCanvasQTAgg:
        """Construit le canevas matplotlib intégré à la fenêtre."""
        figure = Figure(figsize=(6, 5))
        self.canevas = FigureCanvasQTAgg(figure)
        self.axes = figure.add_subplot(111)
        return self.canevas

    # ------------------------------------------------------------------ #
    #  Logique applicative                                                #
    # ------------------------------------------------------------------ #

    def _tir_courant(self) -> Tir:
        """Crée un :class:`Tir` à partir de la position actuelle des curseurs."""
        tir = Tir(self.curseur_angle.value(), self.curseur_vitesse.value())
        tir.calculer(self.simulateur.gravite)
        return tir

    def _tirer(self) -> None:
        """Enregistre le tir courant et met à jour l'affichage."""
        tir = self._tir_courant()
        self.simulateur.ajouter_tir(tir)
        self._maj_table()
        self._redessiner()

    def _effacer(self) -> None:
        """Vide la collection de tirs après confirmation."""
        if len(self.simulateur) == 0:
            return
        reponse = QMessageBox.question(
            self,
            "Effacer",
            "Supprimer tous les tirs enregistrés ?",
        )
        if reponse == QMessageBox.StandardButton.Yes:
            self.simulateur.vider()
            self._maj_table()
            self._redessiner()

    def _sauvegarder(self) -> None:
        """Sauvegarde les tirs dans un fichier CSV ou JSON."""
        if len(self.simulateur) == 0:
            QMessageBox.information(self, "Sauvegarde", "Aucun tir à sauvegarder.")
            return
        chemin, _ = QFileDialog.getSaveFileName(
            self, "Sauvegarder les tirs", "", "CSV (*.csv);;JSON (*.json)"
        )
        if not chemin:
            return
        try:
            if chemin.lower().endswith(".json"):
                GestionnaireFichier.sauvegarder_json(self.simulateur.tirs, chemin)
            else:
                GestionnaireFichier.sauvegarder_csv(self.simulateur.tirs, chemin)
        except OSError as erreur:
            QMessageBox.critical(self, "Erreur", f"Écriture impossible : {erreur}")
            return
        QMessageBox.information(self, "Sauvegarde", "Tirs sauvegardés.")

    def _charger(self) -> None:
        """Charge des tirs depuis un fichier CSV ou JSON."""
        chemin, _ = QFileDialog.getOpenFileName(
            self, "Charger des tirs", "", "Tirs (*.csv *.json)"
        )
        if not chemin:
            return
        try:
            if chemin.lower().endswith(".json"):
                tirs = GestionnaireFichier.charger_json(chemin)
            else:
                tirs = GestionnaireFichier.charger_csv(chemin)
        except (OSError, ValueError, KeyError) as erreur:
            QMessageBox.critical(self, "Erreur", f"Lecture impossible : {erreur}")
            return
        for tir in tirs:
            self.simulateur.ajouter_tir(tir)
        self._maj_table()
        self._redessiner()

    def _afficher_statistiques(self) -> None:
        """Affiche les statistiques de portée des tirs dans une boîte de dialogue."""
        if len(self.simulateur) == 0:
            QMessageBox.information(
                self, "Statistiques", "Aucun tir pour calculer des statistiques."
            )
            return
        stats = self.simulateur.statistiques()
        message = (
            f"Tirs : {stats['nombre']}\n"
            f"Portée moyenne : {stats['moyenne']:.2f} m\n"
            f"Portée minimale : {stats['minimum']:.2f} m\n"
            f"Portée maximale : {stats['maximum']:.2f} m\n"
            f"Écart-type : {stats['ecart_type']:.2f} m"
        )
        QMessageBox.information(self, "Statistiques (portée)", message)

    # ------------------------------------------------------------------ #
    #  Affichage                                                          #
    # ------------------------------------------------------------------ #

    def _maj_table(self) -> None:
        """Reconstruit le tableau récapitulatif des tirs."""
        self.table.setRowCount(len(self.simulateur))
        for ligne, tir in enumerate(self.simulateur.tirs):
            valeurs = (
                f"{tir.angle:.0f}°",
                f"{tir.vitesse_initiale:.0f}",
                f"{tir.portee:.1f}",
                f"{tir.temps_vol:.2f}",
                f"{tir.hauteur_max:.1f}",
            )
            for colonne, texte in enumerate(valeurs):
                self.table.setItem(ligne, colonne, QTableWidgetItem(texte))

    def _maj_apercu(self) -> None:
        """Met à jour les libellés des curseurs puis redessine (aperçu live)."""
        self.label_angle.setText(f"Angle : {self.curseur_angle.value()} °")
        self.label_vitesse.setText(f"Vitesse : {self.curseur_vitesse.value()} m/s")
        self._redessiner()

    def _redessiner(self) -> None:
        """Redessine le graphe : tirs enregistrés, aperçu, cible et impacts."""
        self.axes.clear()
        self.axes.set_xlabel("Distance x (m)")
        self.axes.set_ylabel("Altitude y (m)")
        self.axes.grid(True, linestyle=":", alpha=0.5)

        meilleur = self.simulateur.meilleur_tir()

        # Trajectoires enregistrées.
        for tir in self.simulateur.tirs:
            points = points_trajectoire(tir, self.simulateur.gravite)
            xs = [x for x, _ in points]
            ys = [y for _, y in points]
            est_meilleur = tir is meilleur
            self.axes.plot(
                xs,
                ys,
                linewidth=2.5 if est_meilleur else 1.2,
                label=(
                    f"{tir.angle:.0f}° / {tir.vitesse_initiale:.0f} m/s"
                    + (" (meilleur)" if est_meilleur else "")
                ),
            )
            self.axes.plot(xs[-1], ys[-1], "o", markersize=5)

        # Aperçu en temps réel du réglage courant (trait pointillé).
        apercu = self._tir_courant()
        points = points_trajectoire(apercu, self.simulateur.gravite)
        xs = [x for x, _ in points]
        ys = [y for _, y in points]
        self.axes.plot(xs, ys, "k--", linewidth=1.5, label="aperçu")

        # Cible et tolérance.
        cible = self.champ_cible.value()
        tol = self.champ_tolerance.value()
        self.axes.axvspan(cible - tol, cible + tol, color="green", alpha=0.15)
        self.axes.plot(cible, 0, "rX", markersize=12, label="cible")

        if self.simulateur.tirs:
            self.axes.legend(fontsize=8, loc="upper right")

        # Indication d'atteinte pour le tir courant (aperçu).
        atteinte = abs(apercu.portee - cible) <= tol
        statut = "ATTEINTE" if atteinte else "manquée"
        self.label_resultat.setText(
            f"Aperçu — portée {apercu.portee:.1f} m  ·  cible {statut}"
        )

        self.canevas.draw()


def lancer(simulateur: Simulateur | None = None) -> None:
    """Point d'entrée de l'IHM graphique.

    :param simulateur: simulateur à piloter ; un neuf est créé si ``None``.
    """
    application = QApplication.instance() or QApplication(sys.argv)
    fenetre = FenetrePrincipale(simulateur or Simulateur())
    fenetre._maj_apercu()  # initialise les libellés et le premier tracé
    fenetre.show()
    application.exec()
