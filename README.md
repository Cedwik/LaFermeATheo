# La ferme à Théo

Petit jeu de ferme en 3D, imaginé avec Théo, jouable dans le navigateur (ordinateur, tablette, téléphone).

- **Jouer (3D)** : https://cedwik.github.io/LaFermeATheo/
- **Première version en 2D** : https://cedwik.github.io/LaFermeATheo/2d/

## Ce qu'on peut faire

- Conduire le tracteur : labourer, semer, récolter, vendre au silo.
- Changer d'outil au hangar : charrue, semoir, faucheuse, presse à ballots, remorque, bétaillère.
- La bétaillère : il faut venir avec elle au marché aux animaux de la ville ; les animaux achetés montent dedans (4 places) et on les ramène au cercle bleu de l'enclos.
- Le parc de Théo, derrière le parking agrandi de la ville : grande roue, carrousel et montagnes russes qui tournent, piscine avec un grand toboggan (on patauge dedans), plaine de jeux avec bac à sable, toboggan à cabane, anneaux et balançoire. On y entre à pied, et on marche dans un rond vert pour monter : tour de grande roue, carrousel, montagnes russes, glissade dans le grand toboggan, toboggan de la cabane, anneaux, balançoire.
- Réglages de l'atelier : temps de coupe d'un arbre, temps de repousse des arbres, vitesse de pousse des cultures.
- Jouer à plusieurs en ligne (atelier → « Jouer à plusieurs ») : un joueur crée la partie dans sa ferme et donne un code à 6 caractères, jusqu'à 4 joueurs dans la même ferme. Le chef accepte chaque arrivée. Les appareils se parlent directement (WebRTC, chiffré) ; la mise en relation passe par le service public PeerJS (0.peerjs.com). La sauvegarde d'un invité n'est jamais modifiée.
- Barre de vie des véhicules : un choc rapide abîme le tracteur ou l'abatteuse ; sous 30 % il fume et ralentit, à 0 % il est en panne. Réparation en ville, chez le marchand de machines.
- Essence : le réservoir du tracteur et de l'abatteuse baisse très lentement en roulant (un plein dure près d'une demi-heure). Deux pompes, à la sortie de la ferme et en ville : on roule dans le rond bleu pour faire le plein (25 pièces le plein complet).
- La grotte mystérieuse, au milieu de la forêt : on y entre à pied et elle lance « Le Grand Donjon » (fichiers `aventure.js` et `modeles-grotte.js`) — un jeu télévisé souterrain en 3D, trois étages avec un chef chacun, le chien de la ferme en compagnon, une taupe marchande, des succès et des spectateurs. Les modèles sont faits maison avec Blender (`cao/grotte.py`, `cao/grotte_dessins.py`). Les gemmes rapportées valent des pièces à la ferme. La progression est gardée sur l'appareil.
- Le hangar à foin (dessin de Théo), à côté de la scierie le long de la route : on dépose les ballots dans le rond rouge avec la remorque, il en garde 200. Les animaux en mangent 1 chacun par jour et donnent alors deux fois plus vite ; à pied dans le rond rouge, on revend le foin (15 pièces le ballot).
- Acheter d'autres champs, des vaches et des moutons.
- Descendre du véhicule, marcher, sauter, monter dans l'abatteuse pour couper du bois.
- Se promener dans un paysage vallonné et croiser les voitures sur la route derrière la ferme : elles s'arrêtent et klaxonnent si on bloque le passage.
- Vivre le jour et la nuit (durée réglable, phares et lampadaires) et engager des ouvriers, payés chaque matin, qui cultivent un champ ou coupent du bois tout seuls.
- Aller en ville par la route : à Théoville, on se gare sur le parking et on entre à pied dans les bâtiments. Boutiques de graines, de machines et d'animaux, agence d'intérim, agence des terrains, boulangerie, café, poste de police, mairie et hôpital.
- Suivre l'abatteuse avec un camion qui se charge de troncs, dormir à la maison pour passer la nuit, jouer en fermier ou en fermière.
- Tourner la caméra à la souris ou au doigt, zoomer à la molette ou en pinçant.

## Technique

- Une seule page `index.html`, sans serveur ni compte.
- La partie est sauvegardée dans le navigateur de l'appareil (rien n'est envoyé sur internet).
- Bibliothèque 3D : [three.js](https://threejs.org/) version 0.128.0 (licence MIT), fournie dans le dépôt (`three.min.js`), sans chargement externe.
- Les réglages faciles à changer sont dans la « zone de Théo » en haut du script.

## La grande carte

Le pays fait 1 200 × 1 000 m. Il est décrit par `carte.js` : la grande route et ses virages, la route du hameau, la rivière, le lac, le pont de pierre, les bois et le contour des 24 futurs champs. Ce fichier est fabriqué par `cao/carte.py` (Python, avec shapely et matplotlib), qui dessine aussi le plan : on agrandit ou on change la carte en modifiant ce script, pas `carte.js`. Sans `carte.js`, le jeu garde la petite carte d'avant.

## Le style dessin animé

Le fichier `style.js` donne au jeu son rendu de dessin animé : couleurs en aplats, contours à l'encre, herbe en brins qui bouge avec le vent. Il choisit seul la qualité selon l'appareil (belle sur ordinateur, moyenne sur téléphone) et l'allège si le jeu saccade. Dans l'atelier, on peut forcer une qualité, ou revenir à l'ancien style avec le bouton « Ancien style ». L'ancienne version complète du jeu est aussi gardée dans la branche `ancienne-da`.

## Crédits

- Tracteur : « Tractor » par Poly by Google, licence [CC-BY 3.0](https://creativecommons.org/licenses/by/3.0/), via [Poly Pizza](https://poly.pizza/m/5TGoA5N14c5). Modifié pour le jeu : mise à l'échelle, orientation, roues séparées pour tourner, peinture recolorable (fichier `tracteur-modele.js`).
- Arbres, buissons, souches et plantes : « Trees » par Poly by Google, licence [CC-BY 3.0](https://creativecommons.org/licenses/by/3.0/), via [Poly Pizza](https://poly.pizza/m/dTy_L-TMS2z).
- Brouette : « Wheelbarrow » par Poly by Google, licence CC-BY 3.0, via [Poly Pizza](https://poly.pizza/m/cfe3sobX4dT).
- Éolienne : « Wind turbine » par Poly by Google, licence CC-BY 3.0, via [Poly Pizza](https://poly.pizza/m/8Tke6WIyZtg).
- Ces trois modèles sont modifiés pour le jeu : objets isolés, mis à l'échelle et recentrés, hélice de l'éolienne séparée du mât pour tourner (fichier `modeles-decor.js`).
- Voitures de la route : lot « Cars Bundle » par Quaternius, domaine public (CC0), via [Poly Pizza](https://poly.pizza/bundle/Cars-Bundle-FE5IWe6OMk) (fichier `modeles-voitures.js`).
- Fermier : dessiné avec [CAO](https://github.com/Cedwik/CAO) (fichier `modele-fermier.js`, lu par `charger-cao.js`, licence MIT). Sa fourche disparaît sur les manèges.
- Fermière : dessinée avec CAO elle aussi, à partir du fermier (fichier `modele-fermiere.js` ; texte dans `cao/fermiere.txt`, écrit par `cao/fermiere.py`).
- Hangar à outils, silo, scierie et bâtiments de la ville : dessinés aussi avec CAO, en low-poly (fichier `modeles-batiments.js`). Leurs textes sont dans le dossier `cao/` ; `cao/boutiques.py` écrit celui des boutiques pour chaque taille. Pour refaire le fichier du jeu : `node outil/cao.mjs hangar.txt hangar.js` dans le dépôt CAO.
- Le reste des formes (hangar, silo, scierie, outils, abatteuse, fermière, cultures) est dessiné par le code du jeu.
- Bibliothèque PeerJS 1.5.5 (licence MIT, https://github.com/peers/peerjs), fichier `peerjs.min.js` fourni avec le jeu, version fixée.

## Les arbres

Les arbres (chêne, sapin, bouleau, baobab, pommier) sont faits avec Blender par `cao/arbres.py`, qui écrit `modeles-arbres.js`
(des triangles et une couleur par triangle). Les bois de la carte utilisent des versions allégées. Si ce fichier manque, le jeu garde ses anciens arbres.

    python cao/arbres.py            # refait modeles-arbres.js
    python cao/arbres.py image.png  # et fait une image des arbres

## Les outils et l'abatteuse

La charrue, le semoir, la faucheuse, la presse, la remorque, la bétaillère et l'abatteuse sont faits avec Blender par `cao/machines.py`,
qui écrit `modeles-machines.js` : une pièce fixe par machine, plus ses roues et ses rotors, qui tournent quand on avance.
Si ce fichier manque, le jeu garde ses machines en blocs.

    python cao/machines.py            # refait modeles-machines.js
    python cao/machines.py image.png  # et fait une image des machines

## Le bourg et le hameau

`cao/carte.py` trace aussi les rues courbes de Théoville et du hameau et place chaque bâtiment le long de la rue, façade vers elle.
Le jeu lit ces places dans `carte.js` ; les murs peuvent donc être de biais.

## Les maisons

Les trois maisons (chaumière, maison de village, longère) sont faites avec Blender par `cao/maisons.py`, qui écrit `modeles-maisons.js`.
Elles remplacent l'ancien modèle importé. `cao/maisons.py` se sert des outils de dessin de `cao/machines.py`.

    python cao/maisons.py            # refait modeles-maisons.js

## Les animaux, le camion et les arbres à couper

- La vache et le mouton sont faits avec Blender par `cao/animaux.py`, qui écrit `modeles-animaux.js` ; leurs pattes et leur tête bougent. Ils remplacent les modèles importés.
- Le camion de bois est fait avec Blender lui aussi (dans `cao/machines.py`).
- Tous les arbres du jeu se coupent avec l'abatteuse et repoussent : la forêt, les bois de la carte, les arbres de la ferme, du bourg et du hameau.
- Il n'y a plus de grange. Le grand panneau au bord de la route montre l'image choisie : à pied dans le rond violet, on la change.

## Les véhicules à acheter

Chez le marchand de machines du bourg : un quad, un pick-up, un gros tracteur (qui tire les outils) et une moissonneuse (qui récolte seule et se vide au silo).
Ils sont faits avec Blender (dans `cao/machines.py`). Le bouton 🔁, ou la touche Tab, fait passer d'un véhicule au suivant sans marcher jusqu'à lui.
Dans la bétaillère, les animaux sont à leur vraie taille : une vache prend deux places, un mouton une.

## Le parc d'attractions

La brouette, la mangeoire, la litière et les silos des champs sont faits avec Blender par `cao/ferme.py`, qui écrit `modeles-ferme.js`.
Les habitants de Théoville, l'école, l'église, les étals du marché, le bus, les jardins et les chapeaux de la garde-robe sont faits avec Blender par `cao/ville.py` (formes de `cao/propositions.py`), qui écrit `modeles-ville.js`. Tout est dessiné pour ce jeu, sans modèle importé.

Les pièces du parc sont faites avec Blender par `cao/parc.py`, qui écrit `modeles-parc.js` : carrousel et chevaux, nacelles de la grande roue, wagons, portails, transats,
et trois manèges ajoutés à l'ouest — le bateau pirate, les chaises volantes et les trampolines — plus un marchand de glaces. Le jeu les assemble et les fait bouger ;
le fermier s'assoit sur les manèges où l'on s'assoit et lève les bras sur les autres. Si ce fichier manque, le parc garde ses anciens manèges, sans les nouveaux.
