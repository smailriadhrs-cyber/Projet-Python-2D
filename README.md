# Course 2D

Jeu de course Python/Pygame pour deux joueurs sur le même clavier, inspiré de Trackmania et de Mario Kart. Pour gagner, il faut valider tous les checkpoints à chaque tour et terminer le nombre de tours prévu par le circuit.

## Installer et lancer le jeu sous Windows

Prérequis : Git et Python 3.12 avec le lanceur Windows `py`. La version de Pygame utilisée pour les essais est la 2.6.1.

Dans PowerShell, pour récupérer le projet et installer ses dépendances la première fois :

```powershell
git clone https://github.com/smailriadhrs-cyber/Projet-Python-2D.git
cd Projet-Python-2D
py -3.12 -m venv .venv312
.\.venv312\Scripts\python.exe -m pip install -r requirements.txt
```

Pour jouer, lancer cette commande depuis le dossier du projet :

```powershell
.\.venv312\Scripts\python.exe main.py
```

## Circuits, terrains et blocs

Les circuits sont représentés par des grilles 2D de 16×12 cases (`model/circuit.py`, `model/road_tile.py`) avec rendu procédural mis en cache (`view/circuit_view.py`).

### Circuits disponibles
- **Circuit 1 - Ovale** : circuit rapide idéal pour prendre en main les voitures.
- **Circuit 2 - Chicane** : virages techniques combinant route, herbe, terre et glace.
- **Circuit 3 - Rallye Glace** : tracé exigeant avec boosts menant vers une grande zone glacée et une section terre.

### Terrains et propriétés physiques
| Symbole | Terrain | Traction | Seuil de dérapage (°) | Frottement de dérapage |
| :---: | :--- | :---: | :---: | :---: |
| `R` | Route (`road`) | 1.00 | 25.0 | 0.85 |
| `G` | Herbe (`grass`) | 0.75 | 15.0 | 0.60 |
| `D` | Terre (`dirt`) | 0.65 | 10.0 | 0.40 |
| `I` | Glace (`ice`) | 0.30 | 3.0 | 0.05 |
| `V` | Vide (`void`) | 0.00 | 0.0 | 0.00 |

### Blocs spéciaux
- `1` / `2` : emplacements de départ des joueurs 1 et 2 (`get_start_positions()`).
- `L` : ligne d'arrivée (`finish`).
- `C` : checkpoints (`checkpoint`).
- `B` : dalles de boost (`boost`, `is_boost_at_pixel()`).

## Sélection du circuit et navigation

- Au démarrage, le menu sélectionne **Circuit 1 - Ovale**.
- Les flèches gauche et droite du clavier permettent de choisir un circuit. La sélection revient au début après le dernier circuit, et inversement.
- **Entrée** lance une nouvelle course sur le circuit sélectionné, avec les deux voitures à leurs départs.
- **Échap** pendant une course ramène au menu en conservant la sélection.
- **Échap** dans le menu ferme le jeu.

## Commandes et affichage

- **Joueur 1 rouge** : **Z ou W** pour accélérer, **S** pour freiner ou reculer, **Q ou A** pour tourner à gauche et **D** pour tourner à droite.
- **Joueur 2 bleu** : flèche **haut** pour accélérer, **bas** pour freiner ou reculer, **gauche** et **droite** pour tourner.
- Les voitures restent immobiles pendant **3, 2, 1**. Au **GO!**, les commandes deviennent actives et les chronomètres démarrent.
- Le panneau de chaque joueur présente **PASSAGES**, **TOURS** et **CHRONO** côte à côte. À chaque tour validé, un damier accompagne brièvement le temps du tour terminé.
- Les polices sont incluses dans `assets/fonts/` avec leurs licences libres. Aucune installation de police n'est nécessaire ; la police de Pygame sert de secours si un fichier manque ou est illisible.

## Suivi des checkpoints

- Les cases `C` reliées par un côté forment une seule zone de checkpoint. Les contacts en diagonale ne regroupent pas les zones.
- Chaque joueur possède son propre suivi, affiché en haut de l'écran. Une zone ne compte qu'une fois, même si le joueur traverse plusieurs de ses cases ou y repasse.
- Les zones peuvent être traversées dans n'importe quel ordre. Une chute conserve les validations ; démarrer une nouvelle course remet les deux compteurs à zéro.

## Comptage des tours

- Chaque joueur commence avec zéro tour terminé. Entrer sur une case d'arrivée `L` valide un tour seulement si toutes les zones de checkpoint ont été traversées.
- Un tour validé remet les checkpoints de ce joueur à zéro pour le tour suivant, sans modifier ceux de l'autre joueur.
- Rester sur l'arrivée ou passer entre ses cases voisines ne compte pas plusieurs tours. Un passage avec des checkpoints manquants ne compte aucun tour et conserve les validations déjà acquises.
- Après un tour validé, une chute ramène la voiture à la ligne d’arrivée jusqu’au prochain checkpoint. Une nouvelle course remet les deux suivis à zéro.
- Chaque circuit demande actuellement **3 tours**, réglables dans `CIRCUIT_LAPS` dans `model/circuit.py`. Ce nombre est un choix de conception.

## Fin de course

- Le premier joueur qui termine le nombre de tours requis gagne. Les commandes de conduite et la physique cessent d'évoluer à la fin de la course.
- Le panneau de résultat affiche le gagnant et son temps total depuis le GO. Si les deux joueurs terminent dans la même mise à jour, le jeu annonce une égalité.
- Sur l’écran de résultat, **R** relance directement le même circuit : les voitures reviennent au départ, les compteurs et les chronos repartent de zéro et le décompte recommence à **3**.
- **Échap** ou **Entrée** ramène au menu en conservant le circuit sélectionné.

## Utilisation de l'IA — contribution d'Issam

Pour la sélection des circuits et le retour au menu, Issam a utilisé une IA pour expliquer l'énoncé, le code existant et Git, aider à la conception, générer du code, des commentaires et des docstrings, et effectuer des vérifications automatisées. L'IA a également aidé à rédiger cette documentation. Issam a suivi des explications progressives et vérifié manuellement le fonctionnement du menu et le lancement des circuits dans le jeu.

L'IA a également aidé à concevoir et coder le regroupement des cases de checkpoint, le suivi séparé des joueurs et son affichage, ainsi qu'à vérifier ces comportements automatiquement.

Pour le comptage des tours, l'IA a aidé à concevoir et coder la validation à l'arrivée, la remise à zéro des checkpoints et l'affichage, ainsi qu'à préparer les vérifications.

L'IA a également aidé à ajouter le nombre de tours par circuit, la détection du gagnant ou d'une égalité, l'état de fin de course et l'écran de résultat, avec des vérifications automatisées.

L'IA a ensuite aidé à revoir l'affichage du menu, des compteurs des joueurs et du résultat, à adapter les commandes et à intégrer les polices libres, avec vérification des rendus et de la navigation. Issam a également vérifié le résultat manuellement dans le jeu.

Issam a utilisé l’IA pour concevoir, coder et vérifier le décompte de départ, les chronomètres, le damier de fin de tour et la revanche. Elle a aussi servi au débogage du point de retour après une chute et à la vérification des espacements et de la lisibilité du bandeau.

Cette déclaration concerne uniquement les contributions d'Issam et ne décrit pas les pratiques des autres membres du groupe.
