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

Pour jouer, exécuter ces commandes depuis la racine du dépôt :

```powershell
cd src
..\.venv312\Scripts\python.exe -m projet_2d.main
```

## Circuits, terrains et blocs

Les chemins des modules Python ci-dessous sont relatifs à `src/projet_2d/`.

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
## Physique des voitures, dérapage et effets visuels

La dynamique des véhicules est implémentée dans `model/car.py` (constantes réglables dans `constants.py`) et reliée aux entrées clavier dans `controller/input_handler.py` et `controller/game_controller.py`.

- **Déplacement 2D et vitesse vectorielle** : chaque voiture possède un vecteur vitesse `(vx, vy)` et une orientation `angle`. L'accélération et le freinage/marche arrière tiennent compte de la `traction` du terrain courant, avec une vitesse maximale avant/arrière et des frottements de l'air proportionnels à la vitesse qui ralentissent naturellement le véhicule lorsqu'aucune touche n'est maintenue. Le sens de braquage s'inverse en marche arrière et la voiture ne pivote pas à l'arrêt.
- **Dérapage (drift) automatique** : à chaque frame, la vitesse est décomposée sur l'axe avant et l'axe latéral de la voiture afin de calculer l'angle de dérive en degrés. Lorsque cet angle dépasse le seuil `drift_threshold` du terrain à vitesse suffisante, la voiture passe en état de dérapage et sa glissade latérale diminue selon `drift_friction` (accroche rapide sur route, glisse prolongée sur terre et sur glace).
- **Interactions avec les blocs** : passer sur un bloc `boost` applique une accélération supplémentaire au-delà de la vitesse maximale normale. Tomber sur du `void` téléporte la voiture au dernier checkpoint enregistré (ou au départ) avec une vitesse nulle.
- **Collisions entre voitures** : une détection circulaire (`resolve_collision`) empêche les deux voitures de se superposer et applique un rebond élastique en fonction de leur vitesse relative.
- **Rendu des voitures et effets** : chaque voiture est dessinée procéduralement selon la couleur du joueur (roues, carrosserie, bande de course, vitres, phares et aileron). Des traces de pneus temporaires apparaissent derrière les roues arrière pendant un dérapage, les feux stop s'allument lors du freinage et une flamme s'affiche à l'arrière pendant un boost.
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
## Utilisation de l'IA — contribution de Riadh

Pour la partie physique des voitures, gestion des deux joueurs et effets visuels, Riadh a utilisé une IA afin de mieux comprendre l'énoncé du projet, l'architecture MVC du squelette de départ ainsi que les commandes et le fonctionnement de Git (branches, commits, push, pull et résolution de conflits de fusion).

L'IA a également aidé à concevoir et coder progressivement les fonctionnalités suivantes : freinage et marche arrière, déplacement 2D et frottements de l'air, système de dérapage automatique adapté aux propriétés des terrains, passage en mode deux joueurs sur un clavier, réactions aux blocs (boost et réapparition après chute dans le vide), collisions élastiques entre voitures, amélioration du sprite des véhicules et effets visuels (traces de dérapage, feux stop et flamme de boost), ainsi que les docstrings associées et la rédaction de cette section du README.

Chaque étape a été intégrée séparément, testée manuellement dans le jeu (`py main.py`), déboguée (notamment sur la gestion des vitesses et l'adaptation aux données des terrains) et ajustée au niveau des constantes de conduite par Riadh.

Cette déclaration concerne uniquement les contributions de Riadh et ne décrit pas les pratiques des autres membres du groupe.
## Utilisation de l'IA — contribution de Samir

Pour la partie circuits, gestion des terrains, blocs spéciaux et rendu graphique de la piste, Samir a utilisé une IA afin de mieux comprendre l'énoncé du projet, l'architecture MVC du squelette de départ ainsi que les commandes et le fonctionnement de Git (commits, `push`, `pull`, `checkout` et gestion de la synchronisation avec l'équipe).

L'IA a également aidé à concevoir et coder progressivement les fonctionnalités suivantes : la séparation entre les données de la piste (`RoadTile`, `Circuit`) et son affichage (`CircuitView`), la gestion des cinq types de terrains (`road`, `grass`, `dirt`, `ice`, `void`) avec leurs propriétés physiques et la gestion du hors-carte, l'ajout des blocs spéciaux (départs joueurs 1 et 2, checkpoints, ligne d'arrivée, boosts orientables) et de leurs méthodes utilitaires (`get_start_positions`, `is_boost_at_pixel`, `is_void_at_pixel`, `is_valid`), la création des trois circuits (`Ovale`, `Chicane`, `Rallye Glace`), le rendu procédural optimisé par mise en cache (textures des terrains, bordures et vibreurs de séparation, décorations sur l'herbe et chevrons de boost animés), ainsi que les docstrings associées et la rédaction des sections correspondantes du README.

Chaque étape a été intégrée séparément, testée manuellement dans le jeu (`main.py`), déboguée et ajustée par Samir (notamment sur le placement des checkpoints sur toute la largeur de la piste, la position et l'orientation des blocs de boost, ainsi que le rendu visuel des circuits).

Cette déclaration concerne uniquement les contributions de Samir et ne décrit pas les pratiques des autres membres du groupe.