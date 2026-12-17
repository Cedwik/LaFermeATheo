# La ferme à Théo

Petit jeu de ferme en 3D, imaginé avec Théo, jouable dans le navigateur (ordinateur, tablette, téléphone).

- **Jouer (3D)** : https://cedwik.github.io/LaFermeATheo/
- **Première version en 2D** : https://cedwik.github.io/LaFermeATheo/2d/

## Ce qu'on peut faire

- Conduire le tracteur : labourer, semer, récolter, vendre au silo.
- Changer d'outil au hangar : charrue, semoir, faucheuse, presse à ballots, remorque.
- Acheter d'autres champs, des vaches et des moutons.
- Descendre du véhicule, marcher, sauter, monter dans l'abatteuse pour couper du bois.
- Tourner la caméra à la souris ou au doigt, zoomer à la molette ou en pinçant.

## Technique

- Une seule page `index.html`, sans serveur ni compte.
- La partie est sauvegardée dans le navigateur de l'appareil (rien n'est envoyé sur internet).
- Bibliothèque 3D : [three.js](https://threejs.org/) version 0.128.0 (licence MIT), fournie dans le dépôt (`three.min.js`), sans chargement externe.
- Les réglages faciles à changer sont dans la « zone de Théo » en haut du script.

## Crédits

- Tracteur : « Tractor » par Poly by Google, licence [CC-BY 3.0](https://creativecommons.org/licenses/by/3.0/), via [Poly Pizza](https://poly.pizza/m/5TGoA5N14c5). Modifié pour le jeu : mise à l'échelle, orientation, roues séparées pour tourner, peinture recolorable (fichier `tracteur-modele.js`).
- Arbres, buissons, souches et plantes : « Trees » par Poly by Google, licence [CC-BY 3.0](https://creativecommons.org/licenses/by/3.0/), via [Poly Pizza](https://poly.pizza/m/dTy_L-TMS2z).
- Brouette : « Wheelbarrow » par Poly by Google, licence CC-BY 3.0, via [Poly Pizza](https://poly.pizza/m/cfe3sobX4dT).
- Éolienne : « Wind turbine » par Poly by Google, licence CC-BY 3.0, via [Poly Pizza](https://poly.pizza/m/8Tke6WIyZtg).
- Ces trois modèles sont modifiés pour le jeu : objets isolés, mis à l'échelle et recentrés, hélice de l'éolienne séparée du mât pour tourner (fichier `modeles-decor.js`).
- Tout le reste des formes (bâtiments, animaux, arbres, outils) est dessiné par le code du jeu.
