"""Module définissant la classe :class:`InterfaceConsole`.

Cette classe constitue l'IHM en mode texte : elle affiche le menu, gère les
saisies de l'utilisateur (avec validation) et orchestre les autres classes
du paquet.
"""

from __future__ import annotations

from .gestionnaire_fichier import GestionnaireFichier
from .simulateur import Simulateur
from .tir import Tir

LARGEUR = 48


class InterfaceConsole:
    """Interface utilisateur en mode console.

    :param simulateur: le simulateur piloté par l'interface.
    """

    def __init__(self, simulateur: Simulateur) -> None:
        self.simulateur = simulateur

    def executer(self) -> None:
        """Lance la boucle principale du menu jusqu'au choix « Quitter »."""
        actions = {
            "1": self._effectuer_tir,
            "2": self.afficher_comparaison,
            "3": self.afficher_statistiques,
            "4": self._sauvegarder,
            "5": self._charger,
        }
        while True:
            choix = self.afficher_menu()
            if choix == "6":
                print("\nMerci d'avoir utilisé le simulateur. À bientôt !")
                break
            action = actions.get(choix)
            if action is None:
                print("\nChoix invalide, veuillez réessayer.\n")
                continue
            action()

    def afficher_menu(self) -> str:
        """Affiche le menu principal et retourne le choix saisi."""
        print("=" * LARGEUR)
        print("   SIMULATEUR BALISTIQUE".center(LARGEUR))
        print("=" * LARGEUR)
        print(f"  Tirs enregistrés : {len(self.simulateur)}")
        print("-" * LARGEUR)
        print("  1. Effectuer un tir")
        print("  2. Comparer les tirs")
        print("  3. Afficher les statistiques")
        print("  4. Sauvegarder les tirs")
        print("  5. Charger des tirs")
        print("  6. Quitter")
        print("=" * LARGEUR)
        return input("  Votre choix : ").strip()

    def saisir_tir(self) -> Tir:
        """Demande à l'utilisateur l'angle et la vitesse, puis crée le tir."""
        angle = self._saisir_float(
            "  Angle de tir (degrés, 0 à 90) : ", mini=0, maxi=90
        )
        vitesse = self._saisir_float("  Vitesse initiale (m/s, > 0)   : ", mini_exclu=0)
        return Tir(angle, vitesse)

    def afficher_resultats(self, tir: Tir) -> None:
        """Affiche en détail les résultats d'un tir."""
        print("\n  --- Résultats du tir ---")
        print(f"  Angle             : {tir.angle:>8.1f} °")
        print(f"  Vitesse initiale  : {tir.vitesse_initiale:>8.1f} m/s")
        print(f"  Portée            : {tir.portee:>8.2f} m")
        print(f"  Temps de vol      : {tir.temps_vol:>8.2f} s")
        print(f"  Hauteur maximale  : {tir.hauteur_max:>8.2f} m\n")

    def afficher_comparaison(self) -> None:
        """Affiche un tableau comparatif des tirs, trié par portée."""
        if len(self.simulateur) == 0:
            print("\n  Aucun tir à comparer pour le moment.\n")
            return

        classement = self.simulateur.comparer()
        meilleur = self.simulateur.meilleur_tir()

        print("\n  --- Comparaison des tirs (portée décroissante) ---")
        entete = (
            f"  {'#':>2} | {'Angle':>6} | {'V0':>7} | "
            f"{'Portée':>10} | {'Temps':>7} | {'H max':>9}"
        )
        print(entete)
        print("  " + "-" * (len(entete) - 2))
        for rang, tir in enumerate(classement, start=1):
            marque = "  (meilleur)" if tir is meilleur else ""
            print(
                f"  {rang:>2} | {tir.angle:>6.1f} | {tir.vitesse_initiale:>7.1f} | "
                f"{tir.portee:>10.2f} | {tir.temps_vol:>7.2f} | "
                f"{tir.hauteur_max:>9.2f}{marque}"
            )
        print()

    def afficher_statistiques(self) -> None:
        """Affiche les statistiques de portée des tirs enregistrés."""
        if len(self.simulateur) == 0:
            print("\n  Aucun tir pour calculer des statistiques.\n")
            return

        stats = self.simulateur.statistiques()
        print("\n  --- Statistiques (portée) ---")
        print(f"  Tirs              : {stats['nombre']:>8}")
        print(f"  Portée moyenne    : {stats['moyenne']:>8.2f} m")
        print(f"  Portée minimale   : {stats['minimum']:>8.2f} m")
        print(f"  Portée maximale   : {stats['maximum']:>8.2f} m")
        print(f"  Écart-type        : {stats['ecart_type']:>8.2f} m\n")

    # ------------------------------------------------------------------ #
    #  Méthodes internes                                                  #
    # ------------------------------------------------------------------ #

    def _effectuer_tir(self) -> None:
        """Saisit, calcule, enregistre et affiche un nouveau tir."""
        tir = self.saisir_tir()
        tir.calculer(self.simulateur.gravite)
        self.simulateur.ajouter_tir(tir)
        self.afficher_resultats(tir)

    def _sauvegarder(self) -> None:
        """Sauvegarde les tirs dans un fichier CSV ou JSON."""
        if len(self.simulateur) == 0:
            print("\n  Aucun tir à sauvegarder.\n")
            return
        fmt = input("  Format (csv / json) : ").strip().lower()
        chemin = input("  Nom du fichier      : ").strip()
        try:
            if fmt == "csv":
                GestionnaireFichier.sauvegarder_csv(self.simulateur.tirs, chemin)
            elif fmt == "json":
                GestionnaireFichier.sauvegarder_json(self.simulateur.tirs, chemin)
            else:
                print("\n  Format inconnu (csv ou json attendu).\n")
                return
        except OSError as erreur:
            print(f"\n  Erreur d'écriture : {erreur}\n")
            return
        print(f"\n  {len(self.simulateur)} tir(s) sauvegardé(s) dans « {chemin} ».\n")

    def _charger(self) -> None:
        """Charge des tirs depuis un fichier CSV ou JSON."""
        fmt = input("  Format (csv / json) : ").strip().lower()
        chemin = input("  Nom du fichier      : ").strip()
        try:
            if fmt == "csv":
                tirs = GestionnaireFichier.charger_csv(chemin)
            elif fmt == "json":
                tirs = GestionnaireFichier.charger_json(chemin)
            else:
                print("\n  Format inconnu (csv ou json attendu).\n")
                return
        except (OSError, ValueError, KeyError) as erreur:
            print(f"\n  Erreur de lecture : {erreur}\n")
            return
        for tir in tirs:
            self.simulateur.ajouter_tir(tir)
        print(f"\n  {len(tirs)} tir(s) chargé(s) depuis « {chemin} ».\n")

    @staticmethod
    def _saisir_float(
        message: str,
        mini: float | None = None,
        maxi: float | None = None,
        mini_exclu: float | None = None,
    ) -> float:
        """Lit un nombre flottant au clavier en validant les bornes.

        La saisie est répétée tant qu'elle n'est pas valide. La virgule est
        acceptée comme séparateur décimal.

        :param message: invite affichée à l'utilisateur.
        :param mini: borne inférieure incluse (optionnelle).
        :param maxi: borne supérieure incluse (optionnelle).
        :param mini_exclu: borne inférieure stricte (optionnelle).
        """
        while True:
            saisie = input(message).strip().replace(",", ".")
            try:
                valeur = float(saisie)
            except ValueError:
                print("    Veuillez saisir un nombre valide.")
                continue
            if mini is not None and valeur < mini:
                print(f"    La valeur doit être supérieure ou égale à {mini}.")
                continue
            if maxi is not None and valeur > maxi:
                print(f"    La valeur doit être inférieure ou égale à {maxi}.")
                continue
            if mini_exclu is not None and valeur <= mini_exclu:
                print(f"    La valeur doit être strictement supérieure à {mini_exclu}.")
                continue
            return valeur
