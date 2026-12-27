// « Le Grand Donjon » : le jeu de la grotte de La ferme de Théo.
// Théo tombe dans un jeu télévisé souterrain : on descend d'étage en étage, avec le chien de la ferme, sous l'œil d'une caméra volante.
// Tout est dessiné en 3D avec three.js (le même moteur que la ferme) et les modèles de modeles-grotte.js (faits avec Blender par cao/grotte.py).
// Rien ne vient du réseau ; la sauvegarde reste dans le navigateur et elle est vérifiée quand on la relit.
(function(){
"use strict";
const CLE = "donjon-theo-v1";
const num = (v, min, max, def) => (typeof v === "number" && isFinite(v)) ? Math.min(max, Math.max(min, v)) : def;
const hasard = (a, b) => a + Math.random()*(b - a), choix = l => l[Math.floor(Math.random()*l.length)];
const PRIX_GEMME = 150;                       // ce que vaut une gemme, en pièces de la ferme
const VITESSE = 3.5, DUREE_COUP = 0.32, COEURS_MAX = 8, POTIONS_MAX = 5;

/* ---------- 1. les étages ---------- */
// salles : [colonne, ligne, colonne, ligne] à creuser ; eau : pareil ; ponts et poses : "colonne,ligne,signe"
// signes : @ départ · F feu de repos · M taupe marchande · b tonneau · c caisse · x v cristaux · s stalagmite · t torche · T E B (sur un mur) torche, écran, bannière
//          C coffre · K coffre à clé · G coffre à gemme · D porte à clé · > escalier · ^ pics · 1 gluant · 2 gluant bleu · 3 gluant piquant · 4 chauve-souris
//          5 squelette · 6 araignée · 7 champignon · 8 coffre vorace · 9 le chef · m n champignons · o os · g gravats · k couchage · P panneau · p projecteur · W wagonnet · r rails
const ETAGES = [
  { nom: "La grotte aux cristaux", chef: "roi", l: 28, h: 20,
    salles: [[1,2,10,7],[12,2,19,8],[21,4,26,8],[9,11,20,16],[1,11,6,16],[22,11,26,17],[11,6,11,6],[20,6,20,6],[12,9,12,10],[7,13,8,13]],
    eau: [[14,11,16,16]], ponts: [[14,13],[15,13],[16,13]],
    poses: "3,4,@ 6,4,F 8,3,M 4,6,k 10,7,P 1,7,b 2,7,c 10,2,m 4,1,T 16,1,T 22,3,T 25,3,T 10,10,T 18,10,T 2,10,T 5,10,T 23,10,T 25,10,T 8,1,E 24,10,B 13,1,B "
      + "1,2,x 19,2,v 26,8,x 9,16,v 1,16,x 26,17,v 22,17,x 19,8,s 13,16,s 26,4,s 14,4,1 17,5,1 15,7,1 18,3,2 23,5,4 25,7,4 24,6,3 25,5,K "
      + "10,14,1 11,15,2 9,11,b 9,12,b 10,11,c 13,11,n 19,12,5 18,15,6 19,14,^ 2,12,C 5,15,8 3,14,7 5,12,1 6,16,G 4,16,o 1,11,g 21,14,D 24,13,9 24,16,> 22,11,p 26,11,p 12,5,o 17,8,m" },
  { nom: "La mine abandonnée", chef: "tisseuse", l: 30, h: 22,
    salles: [[1,2,7,7],[8,4,8,4],[9,3,22,5],[23,4,23,4],[24,2,28,8],[12,6,12,7],[9,8,16,13],[17,11,18,11],[19,10,22,15],[7,11,8,11],[1,9,6,14],[12,15,12,15],[8,16,20,20]],
    eau: [], ponts: [],
    poses: "2,3,@ 5,5,F 6,3,M 2,6,k 1,2,b 1,3,c 7,7,c 4,1,T 6,1,E 11,2,T 15,2,T 20,2,T 26,1,T 11,7,T 15,7,T 20,9,T 3,8,T 5,8,B 10,15,T 17,15,T 14,15,B "
      + "9,4,r 10,4,r 11,4,r 12,4,r 13,4,r 14,4,r 15,4,W 16,4,r 17,4,r 18,4,r 19,4,r 20,4,r 21,4,r 22,4,r 13,3,5 19,5,4 17,3,c 18,3,c 21,5,b 10,5,g "
      + "26,3,5 27,6,5 25,7,4 27,8,K 24,2,x 28,2,o 28,5,c 11,10,6 14,12,6 10,12,1 13,10,^ 13,11,^ 9,8,v 16,13,s 16,8,c 15,8,c 9,13,b "
      + "21,11,8 20,14,C 21,14,3 22,10,x 19,15,g 2,10,G 3,12,4 5,10,4 4,13,7 1,14,v 6,9,n 1,9,s 12,14,D 14,18,9 18,19,> 8,16,p 20,16,p 8,20,x 20,20,v 10,19,o 16,17,o" },
  { nom: "La champignonnière", chef: "golem", l: 30, h: 22,
    salles: [[1,14,7,19],[8,16,8,16],[9,12,18,20],[11,10,11,11],[8,3,14,9],[19,16,20,16],[21,13,28,19],[25,11,25,11],[20,2,28,10]],
    eau: [[12,15,15,17]], ponts: [],
    poses: "2,17,@ 5,15,F 6,18,M 2,15,k 1,19,m 7,14,n 3,13,T 6,13,T 5,13,E 10,11,T 14,11,T 17,11,B 9,2,T 12,2,T 22,12,T 27,12,T 22,1,T 26,1,T 24,1,B "
      + "10,13,7 16,14,7 11,19,7 17,18,3 10,17,3 14,13,1 9,12,n 18,12,m 18,20,n 9,20,m 13,19,m 16,16,n 15,12,s 12,13,o "
      + "9,4,K 13,4,5 10,7,5 12,6,4 14,8,4 11,8,^ 12,8,^ 8,3,x 14,3,v 8,9,m 14,9,g "
      + "22,14,8 23,14,C 27,18,8 26,15,6 23,18,6 28,13,G 21,19,v 28,19,x 24,16,7 21,13,b 22,13,b 28,16,c "
      + "25,12,D 24,6,9 24,3,> 20,2,p 28,2,p 20,10,x 28,10,v 21,6,m 27,7,n 22,9,o 26,4,s" }
];
const SORTES = {
  gluant:  { mod: "gluant", s: 0.8, r: 0.36, pv: 2, v: 1.3, vue: 5, saut: 1, or: 2 },
  bleu:    { mod: "gluant_bleu", s: 0.55, r: 0.26, pv: 1, v: 2.0, vue: 6, saut: 1, or: 1 },
  piquant: { mod: "gluant_piquant", s: 0.8, r: 0.36, pv: 3, v: 1.7, vue: 6, saut: 1, or: 4 },
  chauve:  { mod: "chauve_souris", s: 0.7, r: 0.28, pv: 1, v: 2.5, vue: 7, vol: 1, or: 2 },
  squelette: { mod: "squelette", s: 0.8, r: 0.3, pv: 3, v: 1.9, vue: 7, or: 5 },
  araignee: { mod: "araignee", s: 0.75, r: 0.38, pv: 2, v: 0.9, vue: 6, bond: 1, or: 4 },
  champi:  { mod: "champi", s: 0.9, r: 0.34, pv: 4, v: 0.8, vue: 5, or: 3 },
  vorace:  { mod: "vorace", s: 0.8, r: 0.38, pv: 4, v: 1.7, vue: 1.7, saut: 1, dort: 1, or: 15 },
  mini:    { mod: "araignee", s: 0.38, r: 0.2, pv: 1, v: 2.1, vue: 9, or: 1 },
  roi:     { mod: "gluant_roi", s: 1.7, r: 0.75, pv: 12, v: 1.5, vue: 30, saut: 1, chef: 1, or: 40, nom: "Le Roi Gluant" },
  tisseuse: { mod: "araignee", s: 1.9, r: 0.85, pv: 14, v: 1.0, vue: 30, bond: 1, chef: 1, or: 50, nom: "La Grande Tisseuse" },
  golem:   { mod: "golem", s: 1.45, r: 0.8, pv: 18, v: 0.95, vue: 30, chef: 1, or: 60, nom: "Le Golem de cristal" }
};
const SIGNE_MONSTRE = { "1": "gluant", "2": "bleu", "3": "piquant", "4": "chauve", "5": "squelette", "6": "araignee", "7": "champi", "8": "vorace" };
const SUCCES = {
  blop: "Premier blop", aie: "Aïe, ça pique", tonneau: "A tapé un tonneau innocent", mare: "A voulu nager dans la mare", mordu: "Le coffre mord !", taupe: "Ami des taupes",
  riche: "Les poches pleines", chien: "Bon chien !", vide: "Tape dans le vide", roi: "Roi détrôné", tisseuse: "Toile déchirée", golem: "Casse-cailloux", intact: "Même pas mal", cle: "Porte-clés"
};
const PARRAINS = [[60, "potion", "🧪 Un spectateur t'envoie une potion !"], [150, "pieces", "💰 Un parrain t'envoie 20 pièces !"], [300, "coeur", "💖 Le public t'offre un cœur en plus !"], [500, "potions", "🧪 Deux potions tombent du ciel !"], [800, "pieces2", "💰 Les parrains t'envoient 50 pièces !"]];
const PAROLES_CHIEN = ["Ouaf ! Tu as vu ? C'est MOI que la caméra filme.", "Dis à la caméra de prendre mon bon profil.", "Je sens un os… ou un squelette entier.", "Les gluants, ça a un goût de gelée à la menthe.", "On mange quand ? Les vedettes, ça mange.",
  "Mes lunettes me vont bien, hein ?", "Si tu vois un coffre avec des dents… ce n'est pas un coffre.", "Je garde tes arrières. Enfin, surtout les miens."];

/* ---------- 2. la sauvegarde ---------- */
function etatNeuf(){ return { etage: 0, pieces: 0, coeursMax: 3, epee: 1, potions: 1, gemmes: 0, spectateurs: 0, parrains: 0, succes: {}, coffres: {}, gagne: 0 }; }
function charger(){
  const e = etatNeuf();
  try {
    const d = JSON.parse(localStorage.getItem(CLE) || "null");
    if(d && typeof d === "object"){
      e.etage = Math.floor(num(d.etage, 0, ETAGES.length - 1, 0)); e.pieces = Math.floor(num(d.pieces, 0, 99999, 0)); e.coeursMax = Math.floor(num(d.coeursMax, 3, COEURS_MAX, 3));
      e.epee = Math.floor(num(d.epee, 1, 3, 1)); e.potions = Math.floor(num(d.potions, 0, POTIONS_MAX, 1)); e.gemmes = Math.floor(num(d.gemmes, 0, 99, 0));
      e.spectateurs = Math.floor(num(d.spectateurs, 0, 999999, 0)); e.parrains = Math.floor(num(d.parrains, 0, PARRAINS.length, 0)); e.gagne = Math.floor(num(d.gagne, 0, 9999, 0));
      if(d.succes && typeof d.succes === "object") for(const k in SUCCES) if(d.succes[k] === true) e.succes[k] = true;
      if(d.coffres && typeof d.coffres === "object") for(const k of Object.keys(d.coffres).slice(0, 60)) if(/^\d,\d{1,2},\d{1,2}$/.test(k) && d.coffres[k] === true) e.coffres[k] = true;
    }
  } catch(err){}
  return e;
}
let E = etatNeuf();
function sauver(){ try { localStorage.setItem(CLE, JSON.stringify(E)); } catch(err){} }

/* ---------- 3. les modèles ---------- */
let MOD = null, matiere = null, T3 = null;
function preparer(){
  if(MOD) return true;
  T3 = window.THREE; const src = window.MODELES_GROTTE;
  if(!T3 || !src || typeof src !== "object" || !Array.isArray(src.couleurs) || !src.modeles || typeof src.modeles !== "object") return false;
  const coul = src.couleurs; if(coul.length > 200 || !coul.every(c => Array.isArray(c) && c.length === 3 && c.every(v => typeof v === "number" && v >= 0 && v <= 1))) return false;
  const lueurs = new Set(Array.isArray(src.lueurs) ? src.lueurs.filter(v => Number.isInteger(v)) : []), m = {};
  for(const nom of Object.keys(src.modeles).slice(0, 120)){
    const l = src.modeles[nom]; if(!Array.isArray(l) || !l.length || l.length > 12) continue;
    const pieces = []; let bon = true;
    for(const q of l){
      if(!q || typeof q.n !== "string" || q.n.length > 20 || !Array.isArray(q.o) || q.o.length !== 3 || !Array.isArray(q.v) || !Array.isArray(q.i) || !Array.isArray(q.c)){ bon = false; break; }
      const nv = q.v.length/3, nt = q.c.length;
      if(q.v.length % 3 || q.v.length > 90000 || q.i.length !== nt*3 || nt > 30000 || !q.o.every(v => typeof v === "number" && Math.abs(v) < 40)){ bon = false; break; }
      if(!q.v.every(v => typeof v === "number" && Math.abs(v) < 40) || !q.i.every(v => Number.isInteger(v) && v >= 0 && v < nv) || !q.c.every(v => Number.isInteger(v) && v >= 0 && v < coul.length)){ bon = false; break; }
      const P = new Float32Array(nt*9), C = new Float32Array(nt*9);
      for(let t = 0; t < nt; t++){
        const c = coul[q.c[t]], f = lueurs.has(q.c[t]) ? 2.3 : 1;
        for(let k = 0; k < 3; k++){ const i = q.i[t*3 + k]*3, j = t*9 + k*3; P[j] = q.v[i]; P[j + 1] = q.v[i + 1]; P[j + 2] = q.v[i + 2]; C[j] = c[0]*f; C[j + 1] = c[1]*f; C[j + 2] = c[2]*f; }
      }
      pieces.push({ nom: q.n, o: q.o.slice(), P, C, geo: null });
    }
    if(bon) m[nom] = pieces;
  }
  if(!m.heros || !m.pave0 || !m.mur0) return false;
  MOD = m; matiere = new T3.MeshLambertMaterial({ vertexColors: true });
  return true;
}
function geoPiece(q){
  if(!q.geo){ q.geo = new T3.BufferGeometry(); q.geo.setAttribute("position", new T3.BufferAttribute(q.P, 3)); q.geo.setAttribute("color", new T3.BufferAttribute(q.C, 3)); q.geo.computeVertexNormals(); }
  return q.geo;
}
function poser(nom, taille){                  // un modèle prêt à poser : un groupe, avec ses pièces mobiles rangées par nom
  const g = new T3.Group(), l = MOD[nom]; g.userData.p = {};
  if(!l) return g;
  for(const q of l){
    const me = new T3.Mesh(geoPiece(q), matiere); me.position.fromArray(q.o); me.castShadow = true; g.add(me);
    if(q.nom !== "fixe") (g.userData.p[q.nom] = g.userData.p[q.nom] || []).push(me);
  }
  g.scale.setScalar(taille || 1); return g;
}
const tourne = (g, nom, axe, a) => { const l = g.userData.p[nom]; if(l) for(const me of l) me.rotation[axe] = a; };
function fondre(liste){                       // beaucoup de modèles immobiles fondus en une seule forme : le sol et les murs d'un étage
  let n = 0; for(const e of liste) for(const q of (MOD[e[0]] || [])) n += q.P.length;
  const P = new Float32Array(n), C = new Float32Array(n); let j = 0;
  for(const [nom, x, y, z, a, s] of liste){
    const co = Math.cos(a), si = Math.sin(a);
    for(const q of (MOD[nom] || [])){
      const p = q.P, ox = q.o[0], oy = q.o[1], oz = q.o[2];
      for(let i = 0; i < p.length; i += 3){ const px = (p[i] + ox)*s, pz = (p[i + 2] + oz)*s; P[j + i] = x + px*co + pz*si; P[j + i + 1] = y + (p[i + 1] + oy)*s; P[j + i + 2] = z - px*si + pz*co; }
      C.set(q.C, j); j += p.length;
    }
  }
  const geo = new T3.BufferGeometry(); geo.setAttribute("position", new T3.BufferAttribute(P, 3)); geo.setAttribute("color", new T3.BufferAttribute(C, 3)); geo.computeVertexNormals();
  const me = new T3.Mesh(geo, matiere); me.receiveShadow = true; return me;
}
const face = (dx, dz) => Math.atan2(-dx, -dz);        // l'angle qui tourne l'avant d'un modèle (vers z négatif) dans une direction

/* ---------- 4. l'étage en cours ---------- */
let scene = null, camera = null, soleil = null, lampe = null, lampes = [], sources = [], flammes = [];
let decor = null;                              // le groupe de tout ce qui appartient à l'étage
let G = [], L = 0, H = 0, bloc = null, choses = {}, monstres = [], butin = [], S = null;
const heros = { x: 0, z: 0, dx: 0, dz: 1, r: 0.27, coeurs: 3, inv: 0, coup: 0, tape: false, kx: 0, kz: 0, pas: 0, g: null, arc: null };
const chien = { x: 0, z: 0, a: 0, pas: 0, repos: 0, cible: null, g: null, parle: 12 }, drone = { g: null, t: 0 };
const cle = (c, r) => c + "," + r;
const caseEn = (c, r) => (r < 0 || r >= H || c < 0 || c >= L) ? "#" : G[r][c];
function solide(c, r, vol){
  const ch = caseEn(c, r);
  if(ch === "#" || ch === "D") return true;
  if(vol) return false;
  return ch === "~" || bloc[r*L + c] === 1;
}
function libre(x, z, r, vol){
  const pts = r > 0.45 ? [-r, 0, r] : [-r, r];          // les gros (les chefs) sont vérifiés en plus de points, pour ne pas enjamber un mur
  for(const a of pts) for(const b of pts) if(solide(Math.round(x + a), Math.round(z + b), vol)) return false;
  return true;
}
function bouger(e, dx, dz, vol){
  let b = false;
  if(dx){ if(libre(e.x + dx, e.z, e.r, vol)) e.x += dx; else b = true; }
  if(dz){ if(libre(e.x, e.z + dz, e.r, vol)) e.z += dz; else b = true; }
  return b;
}
function vider(){
  if(decor){ scene.remove(decor); decor.traverse(o => { if(o.userData.aJeter && o.geometry) o.geometry.dispose(); }); }
  decor = new T3.Group(); scene.add(decor); choses = {}; monstres = []; butin = []; sources = []; flammes = [];
}
function ajouter(nom, x, y, z, a, s){ const g = poser(nom, s); g.position.set(x, y, z); g.rotation.y = a || 0; decor.add(g); if(g.userData.p.flamme) flammes.push(g); return g; }
function construire(n){
  vider();
  const sp = ETAGES[n]; L = sp.l; H = sp.h; G = []; bloc = new Uint8Array(L*H);
  for(let r = 0; r < H; r++) G.push(new Array(L).fill("#"));
  for(const [a, b, c, d] of sp.salles) for(let r = b; r <= d; r++) for(let k = a; k <= c; k++) G[r][k] = ".";
  for(const [a, b, c, d] of sp.eau) for(let r = b; r <= d; r++) for(let k = a; k <= c; k++) G[r][k] = "~";
  for(const [c, r] of sp.ponts) G[r][c] = "=";
  const poses = sp.poses.trim().split(/\s+/).map(t => { const q = t.split(","); return [parseInt(q[0], 10), parseInt(q[1], 10), q[2]]; }).filter(q => q[0] > 0 && q[0] < L - 1 && q[1] > 0 && q[1] < H - 1 && q[2]);
  const vide = (c, r) => caseEn(c, r) !== "#", murs = {};
  for(const [c, r, ch] of poses){ if(ch === "D") G[r][c] = "D"; else if("TEB".includes(ch)) murs[cle(c, r)] = ch; }
  const sol = [], h4 = (c, r) => ((c*7 + r*13 + c*r) % 4)*Math.PI/2, sans = {};
  for(const [c, r, ch] of poses) if(ch === ">") sans[cle(c, r)] = 1;
  for(let r = 0; r < H; r++) for(let c = 0; c < L; c++){
    const ch = G[r][c];
    if(ch === "#"){
      let pres = false; for(let a = -1; a <= 1 && !pres; a++) for(let b = -1; b <= 1; b++) if(vide(c + a, r + b)){ pres = true; break; }
      if(!pres) continue;
      // les murs qui cacheraient le sol à la caméra (placée au sud-est) restent bas ; ceux qui portent une torche restent hauts
      const bas = !murs[cle(c, r)] && (vide(c - 1, r) || vide(c, r - 1) || vide(c - 1, r - 1) || vide(c - 2, r) || vide(c, r - 2) || vide(c - 2, r - 1) || vide(c - 1, r - 2) || vide(c - 2, r - 2));
      sol.push([(bas ? "muret" + (c*5 + r*3) % 3 : "mur" + (c*3 + r*5) % 4), c, 0, r, h4(c, r), 1]);
    } else if(ch === "~" || ch === "="){
      sol.push(["eau", c, 0, r, 0, 1]);
      if(ch === "=") sol.push(["pont", c, 0, r, (caseEn(c - 1, r) === "~" || caseEn(c + 1, r) === "~") ? Math.PI/2 : 0, 1]);
      else for(const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]){ const v = caseEn(c + a, r + b); if(v === "." || v === "D") sol.push(["bord", c, 0, r, face(a, b), 1]); }
    } else if(!sans[cle(c, r)]) sol.push(["pave" + [0, 1, 2, 3, 4, 0, 1, 3, 2, 4, 5][(c*11 + r*7 + c*r*3) % 11], c, 0, r, h4(c, r), 1]);
  }
  const fond = fondre(sol); fond.userData.aJeter = true; decor.add(fond);
  secousse = 0; S = { etage: n, cles: 0, temps: 600, chefMort: false, chef: null, touche: 0, depart: [1, 1], escalier: null, repos: 0, taupe: false, alerte: false, coupsVide: 0, morsures: 0, fini: false };
  const lumiere = (x, y, z, coul, f, d) => sources.push({ x, y, z, coul, f, d });
  for(const k in murs){                          // ce qui est accroché aux murs regarde la salle : vers le sud, sinon vers l'est
    const [c, r] = k.split(",").map(Number), d = vide(c, r + 1) ? [0, 1] : vide(c + 1, r) ? [1, 0] : null; if(!d) continue;
    const a = face(d[0], d[1]), ch = murs[k];
    if(ch === "T"){ ajouter("torche_mur", c + d[0]*0.9, -0.25, r + d[1]*0.9, a, 0.75); lumiere(c + d[0]*1.0, 1.5, r + d[1]*1.0, 0xff9a40, 1.25, 8); }
    else if(ch === "E") ajouter("ecran", c + d[0]*0.6, 1.75, r + d[1]*0.6, a, 0.7);
    else ajouter("banniere", c + d[0]*0.58, 2.35, r + d[1]*0.58, a, 0.8);
  }
  const Y = 0.15;
  for(const [c, r, ch] of poses){
    const k = cle(c, r), bloque = () => { bloc[r*L + c] = 1; };
    if(ch === "@"){ S.depart = [c, r]; }
    else if(ch === "F"){ choses[k] = { t: "feu", c, r, g: ajouter("feu", c, Y, r, 0.4, 0.8) }; bloque(); lumiere(c, 0.8, r, 0xffa040, 1.4, 9); }
    else if(ch === "M"){ choses[k] = { t: "taupe", c, r, g: ajouter("taupe", c, Y, r, Math.PI*0.85, 0.72) }; bloque(); lumiere(c + 0.3, 1.2, r + 0.3, 0xffd080, 0.7, 5); }
    else if(ch === "k") ajouter("couchage", c, Y, r, 0.5, 0.75);
    else if(ch === "P"){ ajouter("panneau", c, Y, r, Math.PI*0.8, 0.7); bloque(); }
    else if(ch === "b" || ch === "c"){ choses[k] = { t: "casse", c, r, g: ajouter(ch === "b" ? "tonneau" : "caisse", c, Y, r, h4(c, r), ch === "b" ? 0.8 : 0.9) }; bloque(); }
    else if(ch === "m") ajouter("champis", c, Y, r, h4(c, r), 0.8);
    else if(ch === "n"){ ajouter("champis_bleus", c, Y, r, h4(c, r), 0.8); lumiere(c, 0.6, r, 0x50ffe0, 0.7, 4.5); }
    else if(ch === "o") ajouter("ossements", c, Y, r, h4(c, r) + 0.6, 0.9);
    else if(ch === "g"){ ajouter("gravats", c, Y, r, h4(c, r), 0.85); bloque(); }
    else if(ch === "x" || ch === "v"){ ajouter(ch === "x" ? "cristal_bleu" : "cristal_violet", c, Y, r, h4(c, r), 0.8); bloque(); lumiere(c, 0.8, r, ch === "x" ? 0x50b8ff : 0xc070ff, 1.0, 6); }
    else if(ch === "s"){ ajouter("stalagmite", c, Y, r, h4(c, r), 0.75); bloque(); }
    else if(ch === "t"){ ajouter("torche", c, Y, r, 0, 0.75); bloque(); lumiere(c, 1.4, r, 0xff9a40, 1.2, 8); }
    else if(ch === "p"){ ajouter("projecteur", c, Y, r, face(L/2 - c, H/2 - r) + Math.PI, 0.7); bloque(); lumiere(c, 1.3, r, 0xffe0a0, 0.8, 7); }
    else if(ch === "W" || ch === "r"){ const ar = (caseEn(c - 1, r) !== "#" || caseEn(c + 1, r) !== "#") ? 0 : Math.PI/2; ajouter("rails", c, 0, r, ar, 1); if(ch === "W"){ ajouter("wagonnet", c, 0.08, r, ar, 0.7); bloque(); } }
    else if(ch === "^") choses[k] = { t: "pics", c, r, g: ajouter("pics", c, 0.12, r, 0, 1), d: (c + r) % 2 };
    else if(ch === "C" || ch === "K" || ch === "G"){ choses[k] = { t: "coffre", c, r, quoi: ch, ouvert: false, a: 0, g: ajouter("coffre", c, Y, r, Math.PI, 0.78) }; bloque(); }
    else if(ch === "D"){ const nordSud = vide(c, r - 1) && vide(c, r + 1); choses[k] = { t: "porte", c, r, g: ajouter("porte", c, 0, r, nordSud ? Math.PI : -Math.PI/2, 0.56) }; }
    else if(ch === ">"){ S.escalier = [c, r]; ajouter("escalier", c, 0.02, r, 0, 0.82); choses[k] = { t: "grille", c, r, g: ajouter("pics", c, 0.2, r, 0, 1.05) }; bloque(); lumiere(c, 0.9, r, 0x50b8ff, 0.8, 5); }
    else if(SIGNE_MONSTRE[ch]) naitre(SIGNE_MONSTRE[ch], c, r);
    else if(ch === "9") S.chef = naitre(sp.chef, c, r);
  }
  heros.x = S.depart[0]; heros.z = S.depart[1]; heros.dx = 0; heros.dz = 1; heros.coeurs = E.coeursMax; heros.inv = 1; heros.coup = 0; heros.kx = heros.kz = 0;
  chien.x = heros.x + 0.8; chien.z = heros.z + 0.3; chien.cible = null; chien.repos = 1; drone.g.position.set(heros.x - 1.4, 2.3, heros.z - 1.5);
  decor.add(heros.g); decor.add(chien.g); decor.add(drone.g);
  vue.x = heros.x; vue.z = heros.z;
}
function naitre(sorte, x, z){
  const t = SORTES[sorte], g = poser(t.mod, t.s); g.position.set(x, 0.15, z); decor.add(g);
  const m = { sorte, t, x, z, r: t.r, pv: t.pv, g, a: Math.random()*6.3, dx: 0, dz: 0, kx: 0, kz: 0, ph: Math.random(), att: hasard(1, 3), flash: 0, mort: 0, dort: !!t.dort, y: 0, coup: 0, repos: 0, ponte: 6, palier: t.pv - 3, grand: 0 };
  monstres.push(m); return m;
}
function lacher(quoi, x, z, n, extra){            // des choses à ramasser qui jaillissent : pièces, cœurs, clé, gemme, potion, boîte
  if(!libre(x, z, 0.2, false)){ const d = Math.hypot(heros.x - x, heros.z - z) || 1; x += (heros.x - x)/d*Math.min(d, 0.85); z += (heros.z - z)/d*Math.min(d, 0.85); if(!libre(x, z, 0.2, false)){ x = heros.x; z = heros.z; } }
  for(let i = 0; i < (n || 1); i++){
    const a = Math.random()*6.3, v = hasard(0.8, 2.2), nom = quoi === "boite" ? (extra && extra.mod) || "boite_bronze" : quoi;
    const g = poser(nom, quoi === "piece" ? 0.5 : quoi === "boite" ? 0.6 : 0.62); g.position.set(x, 0.3, z); decor.add(g);
    butin.push({ quoi, x, z, vx: Math.cos(a)*v, vz: Math.sin(a)*v, y: 0.3, vy: hasard(3, 5), age: 0, g, r: 0.2, extra: extra || null });
  }
}

/* ---------- 5. l'écran : cœurs, pièces, messages, boutons ---------- */
const $n = (balise, css, texte) => { const e = document.createElement(balise); if(css) e.style.cssText = css; if(texte) e.textContent = texte; return e; };
const racine = $n("div", "position:fixed;inset:0;z-index:60;display:none;touch-action:none;user-select:none;-webkit-user-select:none;font-family:system-ui,sans-serif;pointer-events:none"); racine.id = "donjon";
const feuille = document.createElement("style");
feuille.textContent = "body.donjon > *:not(#vue):not(#donjon){visibility:hidden !important} #donjon > *{pointer-events:auto} #donjon .bulle{position:absolute;background:#fffaf0;color:#2b2233;border-radius:14px;padding:6px 12px;font-size:15px;font-weight:600;box-shadow:0 2px 0 #0006}"
  + " #donjon button{font-family:inherit;cursor:pointer} #donjon .rond{position:absolute;border-radius:50%;border:4px solid #fffaf0;color:#fff;font-size:32px;display:flex;align-items:center;justify-content:center}"
  + " #donjon .panneau{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);background:#fffaf0;color:#2b2233;border-radius:18px;padding:18px;width:min(92vw,430px);max-height:86vh;overflow:auto;box-shadow:0 6px 0 #0007;display:none;text-align:center}"
  + " #donjon .panneau button{display:block;width:100%;margin:8px 0 0;padding:12px;border:0;border-radius:12px;background:#2f8f3e;color:#fff;font-size:16px;font-weight:700} #donjon .panneau button[disabled]{background:#b9b3ad} #donjon .panneau button.gris{background:#6b6478}";
const vCoeurs = $n("div", "left:8px;top:8px"), vBourse = $n("div", "right:8px;top:8px;text-align:right"), vEtage = $n("div", "left:50%;top:8px;transform:translateX(-50%);text-align:center;white-space:nowrap;font-size:13px");
const vMsg = $n("div", "left:50%;top:86px;transform:translateX(-50%);max-width:92%;text-align:center;background:#2b2233;color:#ffe9a8;display:none"), vChien = $n("div", "left:50%;bottom:170px;transform:translateX(-50%);max-width:88%;text-align:center;display:none");
const vSucces = $n("div", "left:50%;top:132px;transform:translateX(-50%);background:#f4c430;color:#2b2233;display:none;white-space:nowrap"), vChef = $n("div", "left:50%;top:48px;transform:translateX(-50%);width:min(70vw,320px);padding:4px 8px;display:none;font-size:13px;text-align:center");
const barreChef = $n("div", "height:10px;border-radius:5px;background:#d8343a;width:100%"); vChef.appendChild($n("div", "", "")); vChef.appendChild(barreChef);
for(const v of [vCoeurs, vBourse, vEtage, vMsg, vChien, vSucces, vChef]){ v.className = "bulle"; racine.appendChild(v); }
const bSortie = $n("button", "left:8px;top:48px;border:0", "☰ Menu"); bSortie.className = "bulle";
const bEpee = $n("button", "right:18px;bottom:22px;width:88px;height:88px;background:#d8343a", "⚔️"); bEpee.className = "rond"; bEpee.setAttribute("aria-label", "Coup d'épée");
const bPotion = $n("button", "right:118px;bottom:22px;width:62px;height:62px;background:#c0357f;font-size:24px", "🧪"); bPotion.className = "rond"; bPotion.setAttribute("aria-label", "Boire une potion");
const manette = $n("div", "position:absolute;left:14px;bottom:18px;width:134px;height:134px;border-radius:50%;background:#fffaf0b3;border:2px solid #fffaf0");
const pouce = $n("div", "position:absolute;left:41px;top:41px;width:52px;height:52px;border-radius:50%;background:#2f8f3e;border:3px solid #fff;pointer-events:none"); manette.appendChild(pouce);
const pAccueil = $n("div"), pBoutique = $n("div"); pAccueil.className = pBoutique.className = "panneau";
for(const v of [bSortie, bEpee, bPotion, manette, pAccueil, pBoutique]) racine.appendChild(v);
let msgT = 0, chienT = 0, succesT = 0, pause = false;
function dire(t, duree){ vMsg.textContent = "🎙️ " + t; vMsg.style.display = "block"; msgT = duree || 4.5; }
function aboyer(t){ vChien.textContent = "🐶 " + t; vChien.style.display = "block"; chienT = 4.5; }
function majHud(){
  vCoeurs.textContent = "❤️".repeat(Math.max(0, heros.coeurs)) + "🖤".repeat(Math.max(0, E.coeursMax - heros.coeurs));
  vBourse.textContent = "💰 " + E.pieces + (S && S.cles ? "  🔑 " + S.cles : "") + (E.gemmes ? "  💎 " + E.gemmes : "");
  bPotion.textContent = "🧪" + E.potions; bPotion.style.opacity = E.potions > 0 ? 1 : 0.45;
  if(S){ const s = Math.max(0, Math.ceil(S.temps)); vEtage.textContent = "Étage " + (S.etage + 1) + " · ⏳ " + Math.floor(s/60) + ":" + String(s % 60).padStart(2, "0") + " · 👁 " + E.spectateurs; }
}
function public_(n){
  E.spectateurs = Math.min(999999, E.spectateurs + n);
  while(E.parrains < PARRAINS.length && E.spectateurs >= PARRAINS[E.parrains][0]){
    const p = PARRAINS[E.parrains]; E.parrains++;
    lacher("boite", heros.x + hasard(-0.8, 0.8), heros.z + hasard(-0.8, 0.8), 1, { mod: E.parrains > 2 ? "boite_or" : "boite_argent", cadeau: p[1], texte: p[2] });
  }
}
function succes(id){
  if(E.succes[id] || !SUCCES[id]) return;
  E.succes[id] = true; vSucces.textContent = "🏆 Succès : " + SUCCES[id]; vSucces.style.display = "block"; succesT = 4; public_(20);
  lacher("boite", heros.x + hasard(-0.7, 0.7), heros.z + hasard(-0.7, 0.7), 1, { mod: "boite_bronze", cadeau: "pieces0", texte: "🎁 Une boîte de bronze : 8 pièces !" }); sauver();
}

/* ---------- 6. le héros, les coups, ce qu'on touche ---------- */
const touches = {}, cmd = { x: 0, y: 0 };
function gagner(n){ E.pieces = Math.min(99999, E.pieces + n); if(E.pieces >= 100) succes("riche"); }
function frapper(){
  if(pause || heros.coup > 0 || !S || S.fini) return;
  heros.coup = DUREE_COUP; heros.tape = false;
}
function coupPorte(){
  let touche = false;
  for(const m of monstres){
    if(m.mort) continue;
    const ex = m.x - heros.x, ez = m.z - heros.z, d = Math.hypot(ex, ez);
    if(d < 1.3 + m.r && (d < 0.6 + m.r || (ex*heros.dx + ez*heros.dz)/d > 0.2)){ blesser(m, E.epee, heros.dx, heros.dz); touche = true; }
  }
  for(const k in choses){
    const o = choses[k]; if(o.t !== "casse") continue;
    const ex = o.c - heros.x, ez = o.r - heros.z, d = Math.hypot(ex, ez);
    if(d < 1.35 && (ex*heros.dx + ez*heros.dz)/d > 0.35){ casser(o); touche = true; }
  }
  if(!touche && ++S.coupsVide >= 30) succes("vide");
}
function casser(o){
  decor.remove(o.g); bloc[o.r*L + o.c] = 0; delete choses[cle(o.c, o.r)]; succes("tonneau"); public_(1);
  const h = Math.random(); if(h < 0.18) lacher("coeur", o.c, o.r, 1); else if(h < 0.75) lacher("piece", o.c, o.r, 1 + Math.floor(Math.random()*3));
}
function blesser(m, n, dx, dz){
  if(m.mort) return;
  if(m.dort){ m.dort = false; }
  m.pv -= n; m.flash = 0.18; const f = m.t.chef ? 2.5 : 6; m.kx = dx*f; m.kz = dz*f;
  if(m.sorte === "roi" && m.pv > 0 && m.pv <= m.palier){ m.palier -= 3; naitre("bleu", m.x + hasard(-1, 1), m.z + hasard(-1, 1)); dire("Le Roi Gluant éclabousse… et ça fait des petits !"); }
  if(m.pv <= 0) mourir(m);
}
function mourir(m){
  m.mort = 0.45; lacher("piece", m.x, m.z, Math.min(12, m.t.or), null); if(m.t.or > 12) gagner(m.t.or - 12);
  if(!m.t.chef && Math.random() < 0.2) lacher("coeur", m.x, m.z, 1);
  public_(m.t.chef ? 60 : 5); if(m.t.saut && !m.t.chef) succes("blop");
  if(m.t.chef){
    S.chefMort = true; succes(m.sorte); lacher("gemme", m.x, m.z, 1); lacher("coeur", m.x, m.z, 2);
    const g = choses[cle(S.escalier[0], S.escalier[1])]; if(g){ g.ouvre = 1; bloc[g.r*L + g.c] = 0; }
    for(const o of monstres) if(o !== m && !o.mort && o.sorte === "mini") mourir(o);
    dire(m.t.nom + " est battu ! Le public est debout ! L'escalier est ouvert.", 6); aboyer("C'est grâce à moi. Tu peux le dire à la caméra.");
  }
}
function toucher(n, ox, oz){
  if(heros.inv > 0 || !S || S.fini) return;
  heros.coeurs -= n; heros.inv = 1.2; S.touche++; succes("aie");
  const d = Math.hypot(heros.x - ox, heros.z - oz) || 1; heros.kx = (heros.x - ox)/d*7; heros.kz = (heros.z - oz)/d*7; secousse = 0.25;
  if(heros.coeurs <= 0) tomber("Oh ! Plus de cœurs… Les assistants te ramènent à l'entrée de l'étage. On recommence !");
  majHud();
}
let chute = null;
function tomber(texte){ if(!chute) chute = texte; }
function relever(){ const t = chute; chute = null; construire(S.etage); dire(t, 6); aboyer("Même pas peur. On y retourne !"); majHud(); }
function boire(){
  if(pause || !S || E.potions <= 0 || heros.coeurs >= E.coeursMax) return;
  E.potions--; heros.coeurs = Math.min(E.coeursMax, heros.coeurs + 3); dire("Glou glou ! Une potion, et ça repart."); majHud();
}
function ramasser(b){
  if(b.quoi === "piece") gagner(1);
  else if(b.quoi === "coeur") heros.coeurs = Math.min(E.coeursMax, heros.coeurs + 1);
  else if(b.quoi === "cle"){ S.cles++; succes("cle"); dire("Une clé ! Elle ouvre la grande porte."); }
  else if(b.quoi === "gemme"){ E.gemmes = Math.min(99, E.gemmes + 1); dire("💎 Une gemme ! Elle vaudra " + PRIX_GEMME + " pièces à la ferme."); }
  else if(b.quoi === "potion") E.potions = Math.min(POTIONS_MAX, E.potions + 1);
  else if(b.quoi === "boite" && b.extra){
    const c = b.extra.cadeau;
    if(c === "potion") E.potions = Math.min(POTIONS_MAX, E.potions + 1); else if(c === "potions") E.potions = Math.min(POTIONS_MAX, E.potions + 2);
    else if(c === "pieces0") gagner(8); else if(c === "pieces") gagner(20); else if(c === "pieces2") gagner(50);
    else if(c === "coeur"){ if(E.coeursMax < COEURS_MAX) E.coeursMax++; heros.coeurs = E.coeursMax; }
    dire(b.extra.texte);
  }
  majHud();
}
function ouvrirCoffre(o){
  o.ouvert = true; const id = S.etage + "," + o.c + "," + o.r; public_(3);
  if(o.quoi === "K"){ lacher("cle", o.c, o.r, 1); dire("Le coffre s'ouvre… une clé !"); }
  else if(o.quoi === "G" && !E.coffres[id]){ E.coffres[id] = true; lacher("gemme", o.c, o.r, 1); lacher("piece", o.c, o.r, 5); }
  else { lacher("piece", o.c, o.r, 12); if(Math.random() < 0.4) lacher("potion", o.c, o.r, 1); }
}
function visiter(dt){                              // ce qui se passe quand on s'approche des choses
  S.taupePres = false;
  for(const k in choses){
    const o = choses[k], d = Math.hypot(o.c - heros.x, o.r - heros.z);
    if(o.t === "coffre"){ if(!o.ouvert && d < 1.05) ouvrirCoffre(o); if(o.ouvert && o.a < 1){ o.a = Math.min(1, o.a + dt*3); tourne(o.g, "couvercle", "x", 1.9*o.a); } }
    else if(o.t === "porte"){
      if(o.ouvre){ o.ouvre -= dt*1.2; o.g.position.y = -(1 - o.ouvre)*1.6; if(o.ouvre <= 0){ decor.remove(o.g); delete choses[k]; } }
      else if(d < 1.25){
        if(S.cles > 0){ S.cles--; o.ouvre = 1; G[o.r][o.c] = "."; dire("Clac ! La porte s'ouvre. Derrière, il y a le chef de l'étage…", 5); public_(10); majHud(); }
        else if(S.repos <= 0){ S.repos = 4; dire("La porte est fermée à clé. La clé est dans un coffre de cet étage."); }
      }
    }
    else if(o.t === "feu"){ if(d < 1.4 && heros.coeurs < E.coeursMax && S.repos <= 0){ S.repos = 4; heros.coeurs = E.coeursMax; sauver(); dire("Un peu de soupe au coin du feu : tous tes cœurs reviennent."); majHud(); } }
    else if(o.t === "taupe"){ if(d < 1.35){ S.taupePres = true; if(!S.taupe){ S.taupe = true; boutique(); } } }
    else if(o.t === "pics"){
      const t = (temps*0.42 + o.d*0.5) % 1, haut = t < 0.42, y = haut ? Math.min(1, t/0.06) : Math.max(0, 1 - (t - 0.42)/0.06);
      const l = o.g.userData.p.pointes; if(l) for(const me of l) me.position.y = -0.36*(1 - y);
      if(y > 0.6 && d < 0.5) toucher(1, o.c, o.r);
    }
    else if(o.t === "grille" && o.ouvre){ o.ouvre = Math.max(0.001, o.ouvre - dt); const l = o.g.userData.p.pointes; if(l) for(const me of l) me.position.y = -0.5*(1 - o.ouvre); }
  }
  if(!S.taupePres) S.taupe = false;
  if(S.chefMort && S.escalier && Math.hypot(S.escalier[0] - heros.x, S.escalier[1] - heros.z) < 0.55) finEtage();
}
function finEtage(){
  if(S.fini) return; S.fini = true;
  const prime = Math.floor(S.temps/20); gagner(prime); if(S.touche === 0) succes("intact"); public_(40);
  const dernier = S.etage >= ETAGES.length - 1; if(!dernier) E.etage = Math.max(E.etage, S.etage + 1); else E.gagne++;
  sauver(); pause = true;
  accueil(dernier ? "🏆 Tu as gagné Le Grand Donjon !" : "Étage " + (S.etage + 1) + " réussi !", (dernier ? "Le Golem est en miettes et le public scande ton nom. " : "") + "Prime de rapidité : " + prime + " pièces. Tu as " + E.spectateurs + " spectateurs.");
}

/* ---------- 7. les monstres, le chien, la caméra volante ---------- */
let temps = 0, secousse = 0;
function vivre(m, dt){
  const t = m.t, g = m.g;
  if(m.mort){ m.mort -= dt; const k = Math.max(0, m.mort/0.45); g.scale.setScalar(t.s*k); g.rotation.y += dt*14; if(m.mort <= 0){ decor.remove(g); monstres.splice(monstres.indexOf(m), 1); } return; }
  const ex = heros.x - m.x, ez = heros.z - m.z, d = Math.hypot(ex, ez) || 0.001;
  if(d > 16 && !t.chef){ return; }
  if(t.chef && !m.eveil){ if(d < 8.5 && !S.fini) m.eveil = true; else return; }      // le chef attend, immobile, qu'on entre dans sa salle : pas de bonds ni de secousses à l'autre bout de l'étage
  if(m.dort){ if(d < t.vue){ m.dort = false; succes("mordu"); dire("Attention ! Ce coffre-là a des dents !"); } else { tourne(g, "machoire", "x", 0.5); g.position.set(m.x, 0.15, m.z); g.rotation.y = Math.PI; return; } }
  const voit = d < t.vue && !S.fini; let vx = 0, vz = 0, y = 0, ecrase = 1;
  if(voit){ m.dx = ex/d; m.dz = ez/d; }
  else { m.att -= dt; if(m.att <= 0){ m.att = hasard(1, 3); if(Math.random() < 0.35){ m.dx = m.dz = 0; } else { const a = Math.random()*6.3; m.dx = Math.cos(a); m.dz = Math.sin(a); } } }
  const v = t.v*(voit ? 1 : 0.5);
  if(t.saut){                                       // les gluants (et le coffre vorace) avancent par bonds
    m.ph += dt*(voit ? 1.25 : 0.9); const p = m.ph % 1;
    if(p < 0.5){
      const gros = m.grand === 1; y = Math.sin(p/0.5*Math.PI)*(gros ? 1.6 : 0.45); vx = m.dx*v*2; vz = m.dz*v*2; ecrase = 1.12;
    } else { ecrase = 1 - 0.22*Math.sin((p - 0.5)/0.5*Math.PI); if(m.sautait && m.grand === 1){ if(d < 9) secousse = 0.3; if(d < 2.1) toucher(1, m.x, m.z); } }
    const saute = p < 0.5; if(saute && !m.sautait && t.chef) m.grand = (Math.floor(m.ph) % 4 === 3) ? 1 : 0;
    m.sautait = saute; if(t.dort) tourne(g, "machoire", "x", saute ? -0.2 : 0.55);
  } else if(t.vol){
    const s = Math.sin(temps*3 + m.ph*9); vx = (m.dx - m.dz*s*0.8)*v; vz = (m.dz + m.dx*s*0.8)*v; y = 0.25 + 0.2*Math.sin(temps*5 + m.ph*7);
    const b = Math.sin(temps*22 + m.ph*5)*0.7; tourne(g, "aileG", "z", b); tourne(g, "aileD", "z", -b);
  } else if(t.bond){                                // les araignées guettent, puis bondissent
    m.att2 = (m.att2 || 0) - dt;
    if(m.bondit > 0){ m.bondit -= dt; vx = m.bx*6.5; vz = m.bz*6.5; y = 0.25*Math.sin(Math.max(0, m.bondit)/0.42*Math.PI); }
    else { vx = m.dx*v; vz = m.dz*v; if(voit && m.att2 <= 0 && d < 5.5){ m.att2 = hasard(1.6, 2.4); m.bondit = 0.42; m.bx = m.dx; m.bz = m.dz; } }
    g.rotation.z = Math.sin(temps*18)*0.05*(Math.hypot(vx, vz) > 0.2 ? 1 : 0);
    if(m.sorte === "tisseuse"){ m.ponte -= dt; if(m.ponte <= 0){ m.ponte = 7; if(monstres.filter(o => o.sorte === "mini" && !o.mort).length < 4){ naitre("mini", m.x + hasard(-1, 1), m.z + hasard(-1, 1)); dire("La Tisseuse appelle ses petites !"); } } }
  } else if(m.sorte === "golem"){                   // le golem lève les bras… et frappe le sol
    m.repos -= dt;
    if(m.coup > 0){
      m.coup -= dt; const k = 1 - m.coup/0.9; tourne(g, "brasG", "x", -2.6*Math.min(1, k*1.3)); tourne(g, "brasD", "x", -2.6*Math.min(1, k*1.3));
      if(m.coup <= 0){ secousse = 0.4; m.repos = 2.4; if(d < 2.7) toucher(2, m.x, m.z); else dire("BOUM ! Raté ! Le golem a tapé à côté."); }
    } else {
      const b = Math.sin(temps*4)*0.35; tourne(g, "brasG", "x", b); tourne(g, "brasD", "x", -b); vx = m.dx*v; vz = m.dz*v;
      if(voit && d < 2.2 && m.repos <= 0){ m.coup = 0.9; dire("Le golem lève les bras… Sauve-toi vite !", 2); }
    }
  } else {
    vx = m.dx*v; vz = m.dz*v; const a = Math.hypot(vx, vz) > 0.1 ? Math.sin(temps*9 + m.ph*6)*0.6 : 0;
    tourne(g, "jambeG", "x", a); tourne(g, "jambeD", "x", -a); tourne(g, "brasG", "x", -a*0.7); tourne(g, "bras", "x", a*0.7 - 0.3); y = Math.abs(a)*0.06;
  }
  vx += m.kx; vz += m.kz; const am = Math.exp(-dt*7); m.kx *= am; m.kz *= am;
  const bute = bouger(m, vx*dt, vz*dt, !!t.vol); if(bute && !voit) m.att = 0;
  if(d < m.r + heros.r + 0.08 && !(t.saut && y > 0.9)) toucher(1, m.x, m.z);
  if(m.dx || m.dz){ let da = face(m.dx, m.dz) - g.rotation.y; while(da > Math.PI) da -= 2*Math.PI; while(da < -Math.PI) da += 2*Math.PI; g.rotation.y += da*Math.min(1, dt*8); }
  m.flash = Math.max(0, m.flash - dt); const f = 1 + m.flash*1.6;
  g.position.set(m.x, 0.15 + y + (t.vol ? 0.35 : 0), m.z); g.scale.set(t.s*f/Math.sqrt(ecrase), t.s*f*ecrase, t.s*f/Math.sqrt(ecrase));
}
function vieChien(dt){
  chien.repos -= dt; chien.parle -= dt;
  if(chien.parle <= 0){ chien.parle = hasard(22, 40); if(chienT <= 0) aboyer(choix(PAROLES_CHIEN)); }
  if(chien.cible && (chien.cible.mort || monstres.indexOf(chien.cible) < 0)) chien.cible = null;
  if(!chien.cible && chien.repos <= 0){ let mieux = 4; for(const m of monstres){ if(m.mort || m.dort || m.t.vol) continue; const d = Math.hypot(m.x - chien.x, m.z - chien.z); if(d < mieux && Math.hypot(m.x - heros.x, m.z - heros.z) < 6){ mieux = d; chien.cible = m; } } }
  let bx = heros.x - heros.dx*0.9 + heros.dz*0.5, bz = heros.z - heros.dz*0.9 - heros.dx*0.5, v = 4.2;
  if(chien.cible){ bx = chien.cible.x; bz = chien.cible.z; v = 5; }
  const ex = bx - chien.x, ez = bz - chien.z, d = Math.hypot(ex, ez);
  if(chien.cible && d < chien.cible.r + 0.45){ const m = chien.cible; blesser(m, 1, ex/(d || 1), ez/(d || 1)); chien.cible = null; chien.repos = 2.6; if(++S.morsures >= 8) succes("chien"); }
  let marche = false;
  if(d > (chien.cible ? 0.1 : 0.45)){
    const e = { x: chien.x, z: chien.z, r: 0.2 }; bouger(e, ex/d*v*dt*Math.min(1, d), ez/d*v*dt*Math.min(1, d), false); marche = Math.hypot(e.x - chien.x, e.z - chien.z) > 0.002; chien.x = e.x; chien.z = e.z;
    let da = face(ex, ez) - chien.a; while(da > Math.PI) da -= 2*Math.PI; while(da < -Math.PI) da += 2*Math.PI; chien.a += da*Math.min(1, dt*10);
  }
  if(Math.hypot(heros.x - chien.x, heros.z - chien.z) > 7){ chien.x = heros.x; chien.z = heros.z; }        // perdu derrière un mur : il nous retrouve
  const g = chien.g; chien.pas += dt*(marche ? 16 : 0); const a = marche ? Math.sin(chien.pas)*0.7 : 0;
  tourne(g, "patte0", "x", a); tourne(g, "patte3", "x", a); tourne(g, "patte1", "x", -a); tourne(g, "patte2", "x", -a); tourne(g, "queue", "z", Math.sin(temps*12)*0.5);
  g.position.set(chien.x, 0.15 + (marche ? Math.abs(Math.sin(chien.pas))*0.05 : 0), chien.z); g.rotation.y = chien.a;
}
function vieButin(dt){
  for(let i = butin.length - 1; i >= 0; i--){
    const b = butin[i]; b.age += dt; b.vy -= 14*dt; b.y += b.vy*dt;
    if(b.y < 0.3){ b.y = 0.3; b.vy = b.vy < -1.5 ? -b.vy*0.35 : 0; b.vx *= 0.6; b.vz *= 0.6; }
    const d = Math.hypot(heros.x - b.x, heros.z - b.z);
    if(b.age > 0.5 && d < 1.7 && b.quoi !== "boite"){ b.vx += (heros.x - b.x)/d*18*dt; b.vz += (heros.z - b.z)/d*18*dt; }
    bouger(b, b.vx*dt, b.vz*dt, false); b.g.position.set(b.x, b.y + Math.sin(temps*3 + i)*0.05, b.z); b.g.rotation.y += dt*3;
    if(b.age > 0.45 && d < 0.6){ ramasser(b); decor.remove(b.g); butin.splice(i, 1); }
  }
}
function vieHeros(dt){
  let jx = cmd.x, jy = cmd.y;
  if(touches.g) jx -= 1; if(touches.d) jx += 1; if(touches.h) jy -= 1; if(touches.b) jy += 1;
  const n = Math.hypot(jx, jy); if(n > 1){ jx /= n; jy /= n; }
  let mx = 0.7071*(jx + jy), mz = 0.7071*(-jx + jy), marche = Math.hypot(mx, mz) > 0.12;      // la manette suit l'écran : « haut » éloigne de la caméra
  if(marche && heros.coup <= 0.1){ const m = Math.hypot(mx, mz); heros.dx = mx/m; heros.dz = mz/m; }
  const lent = heros.coup > 0 ? 0.45 : 1, avant = heros.x + "," + heros.z;
  const bx = (marche ? mx*VITESSE*lent : 0) + heros.kx, bz = (marche ? mz*VITESSE*lent : 0) + heros.kz, am = Math.exp(-dt*8); heros.kx *= am; heros.kz *= am;
  const bute = bouger(heros, bx*dt, bz*dt, false);
  if(bute && marche){ const c = Math.round(heros.x + heros.dx*0.6), r = Math.round(heros.z + heros.dz*0.6); if(caseEn(c, r) === "~") succes("mare"); }
  heros.inv = Math.max(0, heros.inv - dt);
  if(heros.coup > 0){ heros.coup -= dt; if(!heros.tape && heros.coup < DUREE_COUP*0.6){ heros.tape = true; coupPorte(); } }
  const g = heros.g; heros.pas += dt*(marche ? 13 : 0); const a = marche ? Math.sin(heros.pas)*0.75 : 0, k = heros.coup > 0 ? 1 - heros.coup/DUREE_COUP : 0;
  tourne(g, "jambeG", "x", a); tourne(g, "jambeD", "x", -a); tourne(g, "brasG", "x", -a*0.5);
  tourne(g, "bras", "x", heros.coup > 0 ? -2.3 + k*3.2 : a*0.5); tourne(g, "bras", "z", heros.coup > 0 ? -0.5*Math.sin(k*Math.PI) : 0);
  let da = face(heros.dx, heros.dz) - g.rotation.y; while(da > Math.PI) da -= 2*Math.PI; while(da < -Math.PI) da += 2*Math.PI; g.rotation.y += da*Math.min(1, dt*16);
  g.position.set(heros.x, 0.15 + (marche ? Math.abs(Math.sin(heros.pas))*0.06 : 0), heros.z); g.visible = !(heros.inv > 0 && Math.floor(temps*14) % 2 === 0);
  heros.arc.visible = heros.coup > 0.05; heros.arc.material.opacity = 0.75*Math.sin(Math.min(1, k)*Math.PI); heros.arc.rotation.z = -1.1 + k*2.2;
  return avant;
}
function logique(dt){
  temps += dt; if(!S) return;
  if(!S.fini){
    S.temps -= dt; S.repos = Math.max(0, S.repos - dt);
    if(S.temps < 60 && !S.alerte){ S.alerte = true; dire("Plus qu'une minute avant que l'étage ne s'effondre ! Vite !", 6); }
    if(S.temps <= 0) tomber("Le sablier est vide : l'étage s'est effondré ! Les assistants te ramènent à l'entrée.");
  }
  vieHeros(dt); vieChien(dt);
  for(let i = monstres.length - 1; i >= 0; i--) if(monstres[i]) vivre(monstres[i], dt);
  vieButin(dt); visiter(dt);
  if(chute){ relever(); return; }
  if(S.chef && !S.chefMort){
    const d = Math.hypot(S.chef.x - heros.x, S.chef.z - heros.z);
    if(d < 9){ vChef.style.display = "block"; vChef.firstChild.textContent = S.chef.t.nom; barreChef.style.width = Math.max(0, 100*S.chef.pv/S.chef.t.pv) + "%"; if(!S.chefVu){ S.chefVu = true; dire("Mesdames et messieurs… voici " + S.chef.t.nom + " !", 5); } }
    else vChef.style.display = "none";
  } else vChef.style.display = "none";
  // la caméra volante de l'émission tourne autour du héros
  drone.t += dt; const dg = drone.g, bx = heros.x - 1.4 + Math.sin(drone.t*0.5)*0.5, bz = heros.z - 1.5 + Math.cos(drone.t*0.4)*0.4;
  dg.position.x += (bx - dg.position.x)*Math.min(1, dt*2.5); dg.position.z += (bz - dg.position.z)*Math.min(1, dt*2.5); dg.position.y = 2.3 + Math.sin(drone.t*2)*0.12;
  dg.rotation.y = face(heros.x - dg.position.x, heros.z - dg.position.z); tourne(dg, "heliceG", "y", drone.t*40); tourne(dg, "heliceD", "y", -drone.t*40);
  for(const f of flammes){ const l = f.userData.p.flamme, s = 0.85 + 0.3*Math.abs(Math.sin(temps*11 + f.position.x*3 + f.position.z)); for(const me of l) me.scale.set(1, s, 1); }
  for(const [v, t] of [[vMsg, "m"], [vChien, "c"], [vSucces, "s"]]){
    if(t === "m"){ if(msgT > 0 && (msgT -= dt) <= 0) v.style.display = "none"; } else if(t === "c"){ if(chienT > 0 && (chienT -= dt) <= 0) v.style.display = "none"; } else if(succesT > 0 && (succesT -= dt) <= 0) v.style.display = "none";
  }
  majHud();
}

/* ---------- 8. dessiner ---------- */
const vue = { x: 0, z: 0 };
let lampesT = 0;
function monterScene(){
  scene = new T3.Scene(); scene.background = new T3.Color(0x07060c); scene.fog = new T3.Fog(0x07060c, 27, 48);
  camera = new T3.PerspectiveCamera(30, 1, 0.5, 80);
  scene.add(new T3.HemisphereLight(0x9aa4ff, 0x2a2233, 0.55));
  soleil = new T3.DirectionalLight(0xbcc6ff, 0.42); soleil.castShadow = true; soleil.shadow.mapSize.set(1024, 1024);
  const o = soleil.shadow.camera; o.left = -11; o.right = 11; o.top = 11; o.bottom = -11; o.near = 1; o.far = 40; soleil.shadow.bias = -0.002; scene.add(soleil); scene.add(soleil.target);
  lampe = new T3.PointLight(0xffe2b0, 0.6, 8.5, 1.6); scene.add(lampe);
  for(let i = 0; i < 5; i++){ const l = new T3.PointLight(0xffffff, 0, 8, 1.5); lampes.push(l); scene.add(l); }
  heros.g = poser("heros", 0.74); chien.g = poser("chien", 0.62); drone.g = poser("camera", 0.8);
  heros.arc = new T3.Mesh(new T3.RingGeometry(0.75, 1.5, 12, 1, Math.PI/2 - 0.7, 1.4), new T3.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.6, side: T3.DoubleSide, depthWrite: false }));
  heros.arc.rotation.x = -Math.PI/2; heros.arc.position.y = 0.75; heros.arc.visible = false; heros.g.add(heros.arc);
}
function dessiner(dt){
  const r = rendu(); if(!r || !scene) return;
  const toile = r.domElement, l = toile.clientWidth || toile.width, h = toile.clientHeight || toile.height, forme = l/Math.max(1, h);
  vue.x += (heros.x - vue.x)*Math.min(1, dt*5); vue.z += (heros.z - vue.z)*Math.min(1, dt*5);
  const recul = forme < 1 ? 1.08 + (1 - forme)*0.55 : 1;      // écran en hauteur : on recule un peu pour voir assez large secousse = Math.max(0, secousse - dt);
  const sx = secousse > 0 ? (Math.random() - 0.5)*secousse*0.35 : 0, sz = secousse > 0 ? (Math.random() - 0.5)*secousse*0.35 : 0;
  camera.aspect = forme; camera.updateProjectionMatrix();
  camera.position.set(vue.x + 8.6*recul + sx, 12.4*recul, vue.z + 8.6*recul + sz); camera.lookAt(vue.x + sx, 0.6, vue.z + sz);
  soleil.position.set(vue.x + 7, 16, vue.z + 3); soleil.target.position.set(vue.x, 0, vue.z);
  lampe.position.set(heros.x, 1.6, heros.z);
  lampesT -= dt;
  if(lampesT <= 0){                                 // les cinq lumières les plus proches s'allument, les autres attendent
    lampesT = 0.2; const p = sources.map(s => [Math.hypot(s.x - vue.x, s.z - vue.z), s]).sort((a, b) => a[0] - b[0]);
    for(let i = 0; i < lampes.length; i++){ const q = p[i], lp = lampes[i]; if(q && q[0] < 14){ const s = q[1]; lp.position.set(s.x, s.y, s.z); lp.color.setHex(s.coul); lp.intensity = s.f; lp.distance = s.d; } else lp.intensity = 0; }
  }
  r.setRenderTarget(null); r.shadowMap.autoUpdate = true; r.render(scene, camera);
}
let moteur = null;                              // le moteur de dessin de la ferme, prêté à l'ouverture : un seul écran 3D pour les deux jeux
function rendu(){ return moteur; }

/* ---------- 9. les panneaux : l'accueil et la boutique de la taupe ---------- */
function bouton(parent, texte, action, classe, bloque){ const b = $n("button", "", texte); if(classe) b.className = classe; if(bloque) b.disabled = true; b.addEventListener("click", action); parent.appendChild(b); return b; }
function accueil(titre, texte){
  pause = true; pAccueil.textContent = ""; pAccueil.appendChild($n("h2", "margin:0 0 6px;font-size:21px", titre || "🎙️ Le Grand Donjon"));
  pAccueil.appendChild($n("p", "margin:0 0 6px;font-size:15px;line-height:1.35", texte || "Bienvenue dans le jeu télévisé le plus regardé du sous-sol ! Descends d'étage en étage avec ton chien, bats le chef de chaque étage et trouve l'escalier avant la fin du sablier."));
  pAccueil.appendChild($n("p", "margin:0;font-size:13px;color:#6b6478", "Clavier : flèches pour bouger, Espace pour l'épée, E pour une potion. 👁 " + E.spectateurs + " spectateurs · 🏆 " + Object.keys(E.succes).length + "/" + Object.keys(SUCCES).length + " succès"));
  ETAGES.forEach((e, i) => bouton(pAccueil, (i > E.etage ? "🔒 " : "") + "Étage " + (i + 1) + " : " + e.nom, () => commencer(i), "", i > E.etage));
  bouton(pAccueil, "🚪 Retour à la ferme" + (E.gemmes ? " (avec " + E.gemmes + " 💎)" : ""), () => fermer(), "gris");
  pAccueil.style.display = "block"; pBoutique.style.display = "none";
}
function commencer(n){
  n = Math.floor(num(n, 0, E.etage, 0)); pAccueil.style.display = "none"; pause = false; construire(n); vChef.style.display = "none";
  dire("Étage " + (n + 1) + " : " + ETAGES[n].nom + " ! Trouve la clé, ouvre la grande porte et bats le chef.", 6); aboyer("En avant ! Et souris, on nous regarde."); majHud();
}
function boutique(){
  pause = true; pBoutique.textContent = ""; for(const k in touches) touches[k] = false; cmd.x = cmd.y = 0;
  pBoutique.appendChild($n("h2", "margin:0 0 6px;font-size:20px", "🛒 La taupe marchande"));
  pBoutique.appendChild($n("p", "margin:0;font-size:15px", "« Bonjour ! Je ne vois rien, mais je vends de tout. » Tu as 💰 " + E.pieces + "."));
  const article = (texte, prix, possible, action) => bouton(pBoutique, texte + " — " + prix + " 💰", () => { if(E.pieces < prix || !possible) return; E.pieces -= prix; action(); succes("taupe"); sauver(); majHud(); boutique(); }, "", E.pieces < prix || !possible);
  article("🧪 Une potion (rend 3 cœurs)", 15, E.potions < POTIONS_MAX, () => { E.potions++; });
  article("💖 Un cœur en plus", 40, E.coeursMax < COEURS_MAX, () => { E.coeursMax++; heros.coeurs = E.coeursMax; });
  if(E.epee < 2) article("⚔️ L'épée de fer (tape 2 fois plus fort)", 60, true, () => { E.epee = 2; });
  else article("⚔️ L'épée d'or (tape 3 fois plus fort)", 150, E.epee < 3, () => { E.epee = 3; });
  bouton(pBoutique, "Au revoir", () => { pBoutique.style.display = "none"; pause = false; }, "gris");
  pBoutique.style.display = "block";
}

/* ---------- 10. la boucle, les touches, ouvrir et fermer ---------- */
let ouvert = false, quandFermer = null, dernier = 0, ombresAvant = true;
function boucle(t){
  if(!ouvert) return;
  const dt = Math.min(0.05, Math.max(0, (t - dernier)/1000)); dernier = t;
  try { if(!pause) logique(dt); dessiner(dt); } catch(err){ if(window.montrerPanne) window.montrerPanne("donjon : " + err.message); }
  requestAnimationFrame(boucle);
}
const TOUCHES = { ArrowLeft: "g", ArrowRight: "d", ArrowUp: "h", ArrowDown: "b", q: "g", a: "g", d: "d", z: "h", w: "h", s: "b" };
function touche(ev, appui){
  if(!ouvert) return;
  const f = TOUCHES[ev.key] || TOUCHES[(ev.key || "").toLowerCase()];
  if(f){ touches[f] = appui; } else if(appui && (ev.key === " " || ev.key === "Enter")){ if(!pause) frapper(); } else if(appui && (ev.key === "e" || ev.key === "E")) boire(); else if(appui && ev.key === "Escape"){ if(pBoutique.style.display === "block"){ pBoutique.style.display = "none"; pause = false; } else accueil(); } else return;
  ev.preventDefault(); ev.stopPropagation();
}
window.addEventListener("keydown", ev => touche(ev, true), true);
window.addEventListener("keyup", ev => touche(ev, false), true);
let doigt = null;
function viser(ev){
  const r = manette.getBoundingClientRect(); let x = (ev.clientX - r.left - 67)/46, y = (ev.clientY - r.top - 67)/46; const n = Math.hypot(x, y);
  if(n > 1){ x /= n; y /= n; }
  cmd.x = x; cmd.y = y; pouce.style.left = (41 + x*38) + "px"; pouce.style.top = (41 + y*38) + "px";
}
function relacher(){ doigt = null; cmd.x = cmd.y = 0; pouce.style.left = "41px"; pouce.style.top = "41px"; }
manette.addEventListener("pointerdown", ev => { doigt = ev.pointerId; try { manette.setPointerCapture(doigt); } catch(e){} viser(ev); ev.preventDefault(); });
manette.addEventListener("pointermove", ev => { if(ev.pointerId === doigt) viser(ev); });
manette.addEventListener("pointerup", relacher); manette.addEventListener("pointercancel", relacher);
bEpee.addEventListener("pointerdown", ev => { frapper(); ev.preventDefault(); });
bPotion.addEventListener("pointerdown", ev => { boire(); ev.preventDefault(); });
bSortie.addEventListener("click", () => accueil());

function ouvrir(apresFermeture, leMoteur){
  if(ouvert) return true;
  if(leMoteur && typeof leMoteur.render === "function" && leMoteur.domElement) moteur = leMoteur;
  if(!preparer() || !moteur) return false;
  if(!scene) monterScene();
  if(!racine.parentNode){ document.head.appendChild(feuille); document.body.appendChild(racine); }
  E = charger(); for(const k in touches) touches[k] = false; cmd.x = cmd.y = 0;
  quandFermer = typeof apresFermeture === "function" ? apresFermeture : null;
  ouvert = true; api.ouvert = true; racine.style.display = "block"; document.body.classList.add("donjon");
  construire(Math.min(E.etage, ETAGES.length - 1)); majHud(); accueil();
  dernier = performance.now(); requestAnimationFrame(boucle); return true;
}
function fermer(){
  if(!ouvert) return;
  const gain = E.gemmes*PRIX_GEMME; E.gemmes = 0; sauver();
  ouvert = false; api.ouvert = false; racine.style.display = "none"; pAccueil.style.display = "none"; pBoutique.style.display = "none"; document.body.classList.remove("donjon");
  vider(); S = null;
  const f = quandFermer; quandFermer = null; if(f) f(gain);
}
const api = { ouvrir, fermer, ouvert: false, etat: () => ({ pieces: E.pieces, coeurs: heros.coeurs, etage: E.etage, gemmes: E.gemmes, spectateurs: E.spectateurs }),
  essai: { logique, frapper, boire, commencer, heros, chien, cmd, touches, monstres: () => monstres, butin: () => butin, choses: () => choses, session: () => S, sauvegarde: () => E, grille: () => G, libre, blesser, lacher, ETAGES, SORTES,
    pause: v => { if(v !== undefined) pause = v; return pause; }, dessiner, scene: () => scene, camera: () => camera } };      // « essai » sert aux tests automatiques
window.Aventure = api;
})();
