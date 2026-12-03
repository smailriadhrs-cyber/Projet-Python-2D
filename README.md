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

# Projet-Python-2D
Développer en groupe un jeu de course de voitures en 2D pour deux joueurs sur un même clavier, combinant la physique de dérapage de Trackmania et les objets/bonus de Mario Kart.

## Sélection du circuit et navigation

- Au démarrage, le menu sélectionne **Circuit 1 - Ovale**.
- Les flèches gauche et droite du clavier permettent de choisir un circuit. La sélection revient au début après le dernier circuit, et inversement.
- **Entrée** lance une nouvelle course sur le circuit sélectionné, avec les deux voitures à leurs départs.
- **Échap** pendant une course ramène au menu en conservant la sélection.
- **Échap** dans le menu ferme le jeu.

## Commandes et affichage

- **Joueur 1 rouge** : flèches haut/bas pour accélérer et freiner/reculer, gauche/droite pour tourner.
- **Joueur 2 bleu** : **Z/S** pour accélérer et freiner/reculer, **Q/D** pour tourner.
- Le menu présente les commandes. Pendant la course, les panneaux colorés indiquent les checkpoints et les tours terminés de chaque joueur.
- Les polices sont incluses dans `assets/fonts/` avec leurs licences libres. Aucune installation de police n'est nécessaire ; la police de Pygame sert de secours si un fichier manque ou est illisible.

## Suivi des checkpoints

- Les cases `C` reliées par un côté forment une seule zone de checkpoint. Les contacts en diagonale ne regroupent pas les zones.
- Chaque joueur possède son propre suivi, affiché en haut de l'écran. Une zone ne compte qu'une fois, même si le joueur traverse plusieurs de ses cases ou y repasse.
- Les zones peuvent être traversées dans n'importe quel ordre. Une chute conserve les validations ; démarrer une nouvelle course remet les deux compteurs à zéro.

## Comptage des tours

- Chaque joueur commence avec zéro tour terminé. Entrer sur une case d'arrivée `L` valide un tour seulement si toutes les zones de checkpoint ont été traversées.
- Un tour validé remet les checkpoints de ce joueur à zéro pour le tour suivant, sans modifier ceux de l'autre joueur.
- Rester sur l'arrivée ou passer entre ses cases voisines ne compte pas plusieurs tours. Un passage avec des checkpoints manquants ne compte aucun tour et conserve les validations déjà acquises.
- Les tours terminés sont affichés sous les checkpoints. Une nouvelle course remet les deux suivis à zéro.
- Chaque circuit demande actuellement **3 tours**, réglables dans `CIRCUIT_LAPS` dans `model/circuit.py`. Ce nombre est un choix de conception.

## Fin de course

- Le premier joueur qui termine le nombre de tours requis gagne. Les commandes de conduite et la physique cessent d'évoluer à la fin de la course.
- Un panneau affiche le gagnant. Si les deux joueurs terminent dans la même mise à jour, le jeu annonce une égalité.
- Sur l’écran de résultat, **R** relance directement le même circuit : les voitures reviennent au départ, les compteurs et les chronos repartent de zéro et le décompte recommence à **3**.
- **Échap** ou **Entrée** ramène au menu en conservant le circuit sélectionné.

## Utilisation de l'IA — contribution d'Issam

Pour la sélection des circuits et le retour au menu, Issam a utilisé une IA pour expliquer l'énoncé, le code existant et Git, aider à la conception, générer du code, des commentaires et des docstrings, et effectuer des vérifications automatisées. L'IA a également aidé à rédiger cette documentation. Issam a suivi des explications progressives et vérifié manuellement le fonctionnement du menu et le lancement des circuits dans le jeu.

L'IA a également aidé à concevoir et coder le regroupement des cases de checkpoint, le suivi séparé des joueurs et son affichage, ainsi qu'à vérifier ces comportements automatiquement.

Pour le comptage des tours, l'IA a aidé à concevoir et coder la validation à l'arrivée, la remise à zéro des checkpoints et l'affichage, ainsi qu'à préparer les vérifications.

L'IA a également aidé à ajouter le nombre de tours par circuit, la détection du gagnant ou d'une égalité, l'état de fin de course et l'écran de résultat, avec des vérifications automatisées.

L'IA a ensuite aidé à revoir l'affichage du menu, des compteurs des joueurs et du résultat, à adapter les commandes et à intégrer les polices libres, avec vérification des rendus et de la navigation. Issam a également vérifié le résultat manuellement dans le jeu.

Cette déclaration concerne uniquement les contributions d'Issam et ne décrit pas les pratiques des autres membres du groupe.
