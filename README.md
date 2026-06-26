# Simulateur balistique

Projet de TP **UML et POO** — simulation du tir d'un projectile depuis un canon
et calcul de sa portée en fonction de l'angle et de la vitesse initiale
(périmètre de base, modèle physique idéal sans résistance de l'air).

## Fonctionnalités (périmètre de base)

- Saisie de l'angle de tir (°) et de la vitesse initiale (m/s)
- Calcul de la **portée**, du **temps de vol** et de la **hauteur maximale**
- Affichage des résultats
- Simulation de plusieurs tirs et **comparaison** de leurs performances
- **Statistiques** sur les tirs (portée moyenne, minimale, maximale, écart-type)
- **Sauvegarde / chargement** des tirs aux formats **CSV** et **JSON**
- **Interface graphique** (PyQt6) : curseurs interactifs (angle, vitesse) avec
  **aperçu en temps réel**, tracé et comparaison des trajectoires, **cible** et
  indication d'atteinte

## Modèle physique

Tir idéal (gravité constante `g = 9.81 m/s²`, frottements négligés) :

| Grandeur        | Formule                         |
| --------------- | ------------------------------- |
| Portée          | `R = v² · sin(2·θ) / g`         |
| Temps de vol    | `T = 2·v · sin(θ) / g`          |
| Hauteur maximale| `H = v² · sin²(θ) / (2·g)`      |

## Structure du projet

```
balistique/                 Paquet principal (une classe par module)
  tir.py                    Tir : un tir et ses résultats
  simulateur.py             Simulateur : collection et comparaison des tirs
  gestionnaire_fichier.py   GestionnaireFichier : persistance CSV / JSON
  trajectoire.py            Calcul des points (x, y) d'une trajectoire
  interface_console.py      InterfaceConsole : IHM en mode texte
  interface_graphique.py    FenetrePrincipale : IHM graphique (PyQt6)
tests/                      Tests unitaires (pytest)
conception/                 Diagrammes UML (.puml et .pdf)
main.py                     Point d'entrée de l'application
```

## Prérequis

- Python 3.10 ou supérieur
- Pour l'IHM graphique : PyQt6 et matplotlib (voir `requirements.txt`)

## Lancement

```bash
python main.py          # interface console (menu texte)
python main.py --gui    # interface graphique (PyQt6)
```

## Tests

Installer les dépendances de développement puis lancer la suite de tests :

```bash
pip install -r requirements.txt
pytest
```
