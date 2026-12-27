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
// Chaque étage est tracé par le jeu, toujours pareil (un tirage au sort qui part du même nombre) : des salles sur un quadrillage, reliées par des couloirs larges de deux cases.
// Plus on descend, plus l'étage est grand : 12 salles, puis 20, puis 24. La salle du chef n'a qu'une entrée, fermée par la grande porte.
// signes : @ départ · F feu de repos · M taupe marchande · b tonneau · c caisse · x v cristaux · s stalagmite · T E B (sur un mur) torche, écran, bannière · C coffre · K coffre à clé
//          G coffre à gemme · ^ pics · * un monstre · m n champignons · o os · g gravats · k couchage · P panneau · p projecteur · W wagonnet
const PLANS = [
  { nom: "La grotte aux cristaux", chef: "roi", nx: 4, ny: 3, graine: 7, betes: ["gluant", "gluant", "gluant", "bleu", "bleu", "chauve", "piquant", "araignee", "champi"], durs: ["squelette", "piquant"], decor: ["b", "c", "s", "g"], fleurs: ["m", "n", "o"] },
  { nom: "La mine abandonnée", chef: "tisseuse", nx: 5, ny: 4, graine: 23, betes: ["squelette", "squelette", "chauve", "chauve", "araignee", "araignee", "piquant", "gluant", "bleu"], durs: ["squelette", "araignee"], decor: ["c", "c", "b", "g", "W"], fleurs: ["o", "o", "m"] },
  { nom: "La champignonnière", chef: "golem", nx: 6, ny: 4, graine: 41, betes: ["champi", "champi", "piquant", "piquant", "squelette", "araignee", "chauve", "bleu", "gluant"], durs: ["champi", "squelette", "piquant"], decor: ["s", "g", "b"], fleurs: ["m", "n", "m", "n", "o"] }
];
const CW = 12, CHH = 10, BLOQUANTS = "FMPbcgxvstpWCKG", DUREE_ETAGE = 1200;
function alea(g){ return () => { g = g + 0x6D2B79F5 | 0; let t = Math.imul(g ^ g >>> 15, 1 | g); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0)/4294967296; }; }
function tracer(n, essai){
  const sp = PLANS[n], rnd = alea(((sp.graine*977 + essai*131) ^ GRAINE) | 0), ent = k => Math.floor(rnd()*k), tire = l => l[ent(l.length)], nx = sp.nx, ny = sp.ny, N = nx*ny, K = (c, r) => c + "," + r;
  const Lg = nx*CW + 2, Hg = ny*CHH + 2, g = []; for(let r = 0; r < Hg; r++) g.push(new Array(Lg).fill("#"));
  const voisins = i => { const x = i % nx, y = Math.floor(i/nx), l = []; if(x > 0) l.push(i - 1); if(x < nx - 1) l.push(i + 1); if(y > 0) l.push(i - nx); if(y < ny - 1) l.push(i + nx); return l; };
  // 1. quelles salles sont reliées : un arbre (un seul chemin entre deux salles), puis quelques raccourcis
  const vu = new Array(N).fill(false), liens = [], pile = [ent(N)]; vu[pile[0]] = true;
  while(pile.length){ const i = pile[pile.length - 1], l = voisins(i).filter(j => !vu[j]); if(!l.length){ pile.pop(); continue; } const j = tire(l); vu[j] = true; liens.push([i, j]); pile.push(j); }
  const deg = new Array(N).fill(0); for(const [a, b] of liens){ deg[a]++; deg[b]++; }
  const feuilles = []; for(let i = 0; i < N; i++) if(deg[i] === 1) feuilles.push(i);
  const depart = tire(feuilles);
  const distances = i0 => { const d = new Array(N).fill(-1), f = [i0]; d[i0] = 0; while(f.length){ const i = f.shift(); for(const [a, b] of liens){ const j = a === i ? b : b === i ? a : -1; if(j >= 0 && d[j] < 0){ d[j] = d[i] + 1; f.push(j); } } } return d; };
  const d0 = distances(depart), seul = i => { const l = liens.find(q => q[0] === i || q[1] === i); return l[0] === i ? l[1] : l[0]; };
  const candidats = feuilles.filter(i => i !== depart && seul(i) !== i - nx).sort((a, b) => d0[b] - d0[a] || a - b);      // la salle du chef : un cul-de-sac, loin du départ, où l'on n'entre pas par le nord (l'estrade est au fond)
  if(!candidats.length || d0[candidats[0]] < 3) return null;
  const chef = candidats[0];
  for(let i = 0; i < N; i++) for(const j of [i + 1, i + nx]){
    if(j >= N || (j === i + 1 && j % nx === 0) || i === chef || j === chef || liens.some(q => (q[0] === i && q[1] === j) || (q[0] === j && q[1] === i))) continue;
    if(rnd() < 0.2) liens.push([i, j]);
  }
  const loin = distances(depart);
  // 2. les salles, chacune dans son carreau, puis les couloirs
  const salles = [];
  for(let i = 0; i < N; i++){
    const w = i === chef ? 9 : i === depart ? 7 : 5 + ent(4), h = i === chef ? 8 : i === depart ? 6 : 4 + ent(4);
    const x0 = 2 + (i % nx)*CW + ent(CW - 1 - w), y0 = 2 + Math.floor(i/nx)*CHH + ent(CHH - 1 - h), s = { i, x0, y0, x1: x0 + w - 1, y1: y0 + h - 1, w, h };
    salles.push(s); for(let r = y0; r <= s.y1; r++) for(let c = x0; c <= s.x1; c++) g[r][c] = ".";
  }
  const droits = [], couloir = [], creuse = (c, r) => { if(g[r][c] === "#"){ g[r][c] = "."; couloir.push([c, r]); } }; let porte = null;
  for(const [a0, b0] of liens){
    const horiz = Math.abs(a0 - b0) === 1, a = salles[Math.min(a0, b0)], b = salles[Math.max(a0, b0)];          // a est à l'ouest (ou au nord) de b
    const pa = horiz ? [a.y0, a.y1] : [a.x0, a.x1], pb = horiz ? [b.y0, b.y1] : [b.x0, b.x1], de = (horiz ? a.x1 : a.y1) + 1, vers = (horiz ? b.x0 : b.y0) - 1;
    const mil = horiz ? (b.i % nx)*CW : Math.floor(b.i/nx)*CHH, met = (u, v) => horiz ? creuse(u, v) : creuse(v, u);
    const lo = Math.max(pa[0], pb[0]), hi = Math.min(pa[1], pb[1]) - 1; let va, vb;
    if(hi >= lo) va = vb = lo + ent(hi - lo + 1); else { va = pa[0] + ent(pa[1] - pa[0]); vb = pb[0] + ent(pb[1] - pb[0]); }
    for(let u = de; u <= (va === vb ? vers : mil + 1); u++){ met(u, va); met(u, va + 1); }
    if(va !== vb){ for(let v = Math.min(va, vb); v <= Math.max(va, vb) + 1; v++){ met(mil, v); met(mil + 1, v); } for(let u = mil; u <= vers; u++){ met(u, vb); met(u, vb + 1); } }
    if(va === vb && vers - de >= 4 && a.i !== chef && b.i !== chef) droits.push({ horiz, de, vers, v: va });
    if(a.i === chef) porte = horiz ? [[de, va], [de, va + 1]] : [[va, de], [va + 1, de]];
    if(b.i === chef) porte = horiz ? [[vers, vb], [vers, vb + 1]] : [[vb, vers], [vb + 1, vers]];
  }
  if(!porte) return null;
  const garde = new Set(); for(const [c, r] of couloir) for(let a = -2; a <= 2; a++) for(let b = -2; b <= 2; b++) garde.add(K(c + a, r + b));     // on ne pose rien de gênant devant un couloir
  // 3. ce qu'on met dans les salles
  const poses = [], pris = new Set(), dispo = (c, r, dur) => g[r][c] === "." && !pris.has(K(c, r)) && !(dur && garde.has(K(c, r)));
  const pose = (c, r, ch, x) => { poses.push(x ? [c, r, ch, x] : [c, r, ch]); pris.add(K(c, r)); };
  const mur = (c, r, ch) => { if(g[r][c] === "#" && g[r + 1][c] === ".") poses.push([c, r, ch]); };
  const auHasard = (s, dur, bord) => {
    for(let k = 0; k < 40; k++){
      let c = s.x0 + ent(s.w), r = s.y0 + ent(s.h);
      if(bord){ const q = ent(4); if(q === 0) c = s.x0; else if(q === 1) c = s.x1; else if(q === 2) r = s.y0; else r = s.y1; }
      if(dispo(c, r, dur)) return [c, r];
    }
    return null;
  };
  const ordre = salles.filter(s => s.i !== depart && s.i !== chef).sort((a, b) => loin[b.i] - loin[a.i] || a.i - b.i);
  const sCle = ordre[0], sGemme = ordre[1], sRepos = N >= 16 ? ordre[Math.floor(ordre.length/2)] : null, tresors = new Set([ordre[3], ordre[5], ordre[8], ordre[12]].filter(Boolean).map(s => s.i)); let estr = null; const devant = [];
  const noires = new Set(ordre.filter(s => s !== sCle && s !== sGemme && s !== sRepos).filter((s, k) => k % 3 === 1).slice(0, n + 1).map(s => s.i));      // des salles où il fait noir : pas de torche au mur, pas de cristal, et un coffre pour la peine
  for(const s of salles){
    const mx = s.x0 + Math.floor(s.w/2), my = s.y0 + Math.floor(s.h/2);
    const noire = noires.has(s.i); if(!noire) for(const c of [s.x0 + 1, s.x1 - 1]) mur(c, s.y0 - 1, "T");
    if(s.i === depart){ pose(mx, my, "@"); pose(s.x0 + 1, s.y0 + 1, "F"); pose(s.x1 - 1, s.y0 + 1, "M"); pose(s.x0 + 1, s.y1, "k"); mur(mx, s.y0 - 1, "E"); const q = auHasard(s, true, true); if(q) pose(q[0], q[1], "P"); continue; }
    if(s.i === chef){
      const ex = s.x0 + 4; estr = [ex, s.y0]; for(let a = -1; a <= 1; a++) for(let b = 0; b <= 2; b++) pris.add(K(ex + a, s.y0 + b));
      pose(ex, s.y0 + 5, "*", sp.chef); mur(ex - 2, s.y0 - 1, "B"); mur(ex + 2, s.y0 - 1, "B");
      for(const [c, r, ch] of [[s.x0, s.y1, "p"], [s.x1, s.y1, "p"], [s.x0, s.y0, "x"], [s.x1, s.y0, "v"]]) if(dispo(c, r, true)) pose(c, r, ch);
      continue;
    }
    if(s.w >= 7 && s.h >= 6 && rnd() < 0.5) for(let r = s.y0 + 2; r <= s.y1 - 2; r++) for(let c = s.x0 + 2; c <= s.x1 - 2; c++){ g[r][c] = "~"; pris.add(K(c, r)); }
    const coffre = s === sCle ? "K" : s === sGemme ? "G" : (tresors.has(s.i) || noire) ? "C" : null;
    // règles : un coffre est toujours adossé au mur du fond ou au mur de gauche, et il n'y a jamais rien devant lui (la case de devant est réservée)
    const adosse = () => { for(let k = 0; k < 40; k++){ const nord = rnd() < 0.65, c = nord ? s.x0 + ent(s.w) : s.x0, r = nord ? s.y0 : s.y0 + 1 + ent(s.h - 1); if(dispo(c, r, true) && g[nord ? r - 1 : r][nord ? c : c - 1] === "#" && dispo(nord ? c : c + 1, nord ? r + 1 : r, false)) return [c, r, nord ? c : c + 1, nord ? r + 1 : r]; } return null; };
    const range = (q, ch, x) => { pose(q[0], q[1], ch, x); pris.add(K(q[2], q[3])); devant.push([q[2], q[3]]); };
    if(coffre){ const q = (dispo(mx, s.y0, true) && g[s.y0 - 1][mx] === "#" && dispo(mx, s.y0 + 1, false)) ? [mx, s.y0, mx, s.y0 + 1] : adosse(); if(!q) return null; range(q, coffre); if(coffre !== "K" && rnd() < 0.6){ const v = adosse(); if(v) range(v, "*", "vorace"); } }
    if(s === sRepos){ const q = auHasard(s, true, false); if(q) pose(q[0], q[1], "F"); }
    for(const [c, r] of [[s.x0, s.y0], [s.x1, s.y0], [s.x0, s.y1], [s.x1, s.y1]]) if(rnd() < 0.35 && !noire && dispo(c, r, true)) pose(c, r, rnd() < 0.5 ? "x" : "v");
    for(let k = 1 + ent(3); k > 0; k--){ const q = auHasard(s, true, true); if(q) pose(q[0], q[1], tire(sp.decor)); }
    for(let k = 1 + ent(3) + (n === 2 ? 2 : 0); k > 0; k--){ const q = auHasard(s, false, false); if(q){ const f = tire(sp.fleurs); pose(q[0], q[1], noire && f === "n" ? "m" : f); } }
    if(rnd() < 0.3 + n*0.15){ const q = auHasard(s, true, false); if(q) pose(q[0], q[1], "^"); }
    const nb = s === sRepos ? 0 : Math.max(1, Math.min(5, Math.round(s.w*s.h/13*(0.8 + n*0.2))));
    for(let k = 0; k < nb; k++){ const q = auHasard(s, false, false); if(q) pose(q[0], q[1], "*", (s === sCle && k === 0) ? tire(sp.durs) : tire(sp.betes)); }
  }
  { const st = ordre.slice().reverse().find(s => !noires.has(s.i)), q = st && auHasard(st, false, false); if(!q) return null; pose(q[0], q[1], "i"); }      // la torche à ramasser, dans une salle éclairée proche du départ
  // des couloirs à pics : deux rangées sur toute la largeur, qui montent l'une juste après l'autre — il faut passer au bon moment
  const pieges = droits.filter((q, k) => k % 2 === 0).slice(0, 2 + n*2), rangees = [];
  for(const q of pieges){ const m0 = Math.floor((q.de + q.vers)/2); for(let k = 0; k < 2; k++) for(const v of [q.v, q.v + 1]){ const c = q.horiz ? m0 + k : v, r = q.horiz ? v : m0 + k; if(g[r][c] === "." && !pris.has(K(c, r))){ poses.push([c, r, "^", k]); pris.add(K(c, r)); } } rangees.push(q); }
  // 4. on vérifie qu'on peut tout atteindre : porte fermée (sauf la salle du chef), puis porte ouverte
  const dur = new Set(); for(const q of poses) if(BLOQUANTS.includes(q[2])) dur.add(K(q[0], q[1]));
  const dp = poses.find(q => q[2] === "@"), quatre = [[1, 0], [-1, 0], [0, 1], [0, -1]];
  const parcours = ouverte => {
    const vus = new Set([K(dp[0], dp[1])]), f = [[dp[0], dp[1]]];
    while(f.length){ const [c, r] = f.pop(); for(const [a, b] of quatre){ const k = K(c + a, r + b), ch = g[r + b][c + a]; if(vus.has(k) || ch === "#" || ch === "~" || dur.has(k) || (!ouverte && porte.some(p => p[0] === c + a && p[1] === r + b))) continue; vus.add(k); f.push([c + a, r + b]); } }
    return vus;
  };
  const A = parcours(false), B = parcours(true), pres = (v, c, r) => quatre.some(([a, b]) => v.has(K(c + a, r + b)));
  for(const q of poses){
    if("CKGFM".includes(q[2]) && !pres(A, q[0], q[1])) return null;
    if(q[2] === "*" && !(q[3] === sp.chef ? B : A).has(K(q[0], q[1]))) return null;
    if(q[2] === "i" && !A.has(K(q[0], q[1]))) return null;
  }
  if(!B.has(K(estr[0], estr[1] + 2)) || A.has(K(estr[0], estr[1] + 2))) return null;
  for(const s of salles){ let ok = false; for(let r = s.y0; r <= s.y1 && !ok; r++) for(let c = s.x0; c <= s.x1; c++) if((s.i === chef ? B : A).has(K(c, r))){ ok = true; break; } if(!ok) return null; }
  for(const [c, r] of devant) if(g[r][c] !== "." || poses.some(q => q[0] === c && q[1] === r)) return null;      // rien devant un coffre
  return { l: Lg, h: Hg, g, poses, porte, devant, pieges: rangees.length, noires: salles.filter(s => noires.has(s.i)).map(s => ({ x0: s.x0, y0: s.y0, x1: s.x1, y1: s.y1 })), estrade: estr, depart: [dp[0], dp[1]], salles: salles.length, chef: salles[chef] };
}
let GRAINE = 0;                                   // le nombre de départ du tirage au sort : il change à chaque partie, donc le donjon n'est jamais deux fois le même
const plans = {};
function nouvelleGraine(g){ GRAINE = (g === undefined ? Math.floor(Math.random()*2147483647) : g) | 0; for(const k in plans) delete plans[k]; }
function plan(n){
  if(!plans[n]) for(let e = 0; e < 400 && !plans[n]; e++) plans[n] = tracer(n, e);
  if(!plans[n]){ const g = GRAINE; GRAINE = 0; for(let e = 0; e < 400 && !plans[n]; e++) plans[n] = tracer(n, e); GRAINE = g; }      // jamais vu à l'essai : par sûreté, on retombe sur le tracé d'origine
  return plans[n];
}
// Les quatre héros. Chacun a ses points forts et ses points faibles ; on choisit en entrant dans le donjon.
//   coeurs, epee (force du coup), armure et magie de départ · vit (vitesse) · coup (durée d'un coup : petit = rapide) · portee du coup · bouclier · esquive (chance d'éviter un coup)
//   or (pièces ramassées × or) · mana (secondes pour retrouver un point de magie) · arc (peut acheter l'arbalète) · max (jusqu'où il peut améliorer armure, santé, force, magie)
const CLASSES = {
  chevalier: { nom: "Le chevalier", dessin: "🗡️", arme: "Épée", coeurs: 4, epee: 1, armure: 2, magie: 0, vit: 0.92, coup: 1, portee: 1.3, bouclier: true, esquive: 0, or: 1, mana: 5, arc: true, max: { armure: 4, sante: 4, force: 3, magie: 0 }, t: [1, 1],
    plus: "solide : 4 cœurs, un bouclier qui pare déjà 1 coup sur 4", moins: "un peu lent, et aucune magie" },
  magicienne: { nom: "La magicienne", dessin: "🪄", arme: "Bâton", coeurs: 2, epee: 1, armure: 0, magie: 2, vit: 1, coup: 1, portee: 1.3, bouclier: false, esquive: 0, or: 1, mana: 2.5, arc: false, max: { armure: 0, sante: 3, force: 1, magie: 3 }, t: [0.9, 1.04],
    plus: "boules de feu dès le départ, et sa magie revient deux fois plus vite", moins: "fragile : 2 cœurs, pas de bouclier, bâton faible" },
  voleur: { nom: "Le voleur", dessin: "🗡️🗡️", arme: "Dagues", coeurs: 3, epee: 1, armure: 0, magie: 0, vit: 1.28, coup: 0.6, portee: 1.15, bouclier: false, esquive: 0.25, or: 1.5, mana: 5, arc: true, max: { armure: 0, sante: 3, force: 3, magie: 1 }, t: [0.92, 0.96],
    plus: "très rapide, frappe vite, esquive 1 coup sur 4, ramasse moitié plus de pièces", moins: "pas de bouclier, dagues courtes" },
  nain: { nom: "Le nain", dessin: "🔨", arme: "Marteau", coeurs: 5, epee: 3, armure: 0, magie: 0, vit: 0.74, coup: 1.7, portee: 1.75, bouclier: false, esquive: 0, or: 1, mana: 5, arc: false, max: { armure: 0, sante: 4, force: 3, magie: 0 }, t: [1.22, 0.78],
    plus: "5 cœurs, un marteau qui tape 3 fois plus fort et touche large", moins: "lent, frappe lentement, ni bouclier, ni arbalète, ni magie" }
};
const classe = () => CLASSES[E.heros] || CLASSES.chevalier;
const SORTES = {
  gluant:  { mod: "gluant", s: 0.8, r: 0.36, pv: 2, v: 1.3, vue: 5, saut: 1, or: 2 },
  bleu:    { mod: "gluant_bleu", s: 0.55, r: 0.26, pv: 1, v: 2.0, vue: 6, saut: 1, or: 1 },
  piquant: { mod: "gluant_piquant", s: 0.8, r: 0.36, pv: 3, v: 1.7, vue: 6, saut: 1, or: 4 },
  chauve:  { mod: "chauve_souris", s: 0.7, r: 0.28, pv: 1, v: 2.5, vue: 7, vol: 1, or: 2 },
  squelette: { mod: "squelette", s: 0.8, r: 0.3, pv: 3, v: 1.9, vue: 7, or: 5 },
  araignee: { mod: "araignee", s: 0.75, r: 0.38, pv: 2, v: 0.7, vue: 6, bond: 1, or: 4 },
  champi:  { mod: "champi", s: 0.9, r: 0.34, pv: 4, v: 0.8, vue: 5, or: 3 },
  vorace:  { mod: "vorace", s: 0.8, r: 0.38, pv: 4, v: 1.7, vue: 1.7, saut: 1, dort: 1, or: 15 },
  mini:    { mod: "araignee", s: 0.38, r: 0.2, pv: 1, v: 1.3, vue: 9, or: 1 },
  roi:     { mod: "gluant_roi", s: 1.7, r: 0.75, pv: 12, v: 1.5, vue: 30, saut: 1, chef: 1, or: 40, nom: "Le Roi Gluant" },
  tisseuse: { mod: "araignee", s: 1.9, r: 0.85, pv: 14, v: 0.8, vue: 30, bond: 1, chef: 1, or: 50, nom: "La Grande Tisseuse" },
  golem:   { mod: "golem", s: 1.45, r: 0.8, pv: 18, v: 0.95, vue: 30, chef: 1, or: 60, nom: "Le Golem de cristal" }
};
const SUCCES = {
  blop: "Premier blop", aie: "Aïe, ça pique", tonneau: "A tapé un tonneau innocent", mare: "A voulu nager dans la mare", mordu: "Le coffre mord !", taupe: "Ami des taupes",
  riche: "Les poches pleines", chien: "Bon chien !", vide: "Tape dans le vide", roi: "Roi détrôné", tisseuse: "Toile déchirée", golem: "Casse-cailloux", intact: "Même pas mal", cle: "Porte-clés"
};
const PARRAINS = [[60, "potion", "🧪 Un spectateur t'envoie une potion !"], [150, "pieces", "💰 Un parrain t'envoie 20 pièces !"], [300, "coeur", "💖 Le public t'offre un cœur en plus !"], [500, "potions", "🧪 Deux potions tombent du ciel !"], [800, "pieces2", "💰 Les parrains t'envoient 50 pièces !"]];
const PAROLES_CHIEN = ["Ouaf ! Tu as vu ? C'est MOI que la caméra filme.", "Dis à la caméra de prendre mon bon profil.", "Je sens un os… ou un squelette entier.", "Les gluants, ça a un goût de gelée à la menthe.", "On mange quand ? Les vedettes, ça mange.",
  "Mes lunettes me vont bien, hein ?", "Si tu vois un coffre avec des dents… ce n'est pas un coffre.", "Je garde tes arrières. Enfin, surtout les miens."];

/* ---------- 2. la sauvegarde ---------- */
function etatNeuf(){ return { etage: 0, pieces: 0, coeursMax: 3, epee: 1, potions: 1, gemmes: 0, spectateurs: 0, parrains: 0, succes: {}, coffres: {}, gagne: 0, arc: false, xp: 0, niveau: 1, armure: 0, sante: 0, force: 0, magie: 0, torche: false, main: "bouclier", heros: "" }; }
function charger(){
  const e = etatNeuf();
  try {
    const d = JSON.parse(localStorage.getItem(CLE) || "null");
    if(d && typeof d === "object"){
      e.etage = Math.floor(num(d.etage, 0, PLANS.length - 1, 0)); if(typeof d.heros === "string" && CLASSES.hasOwnProperty(d.heros)) e.heros = d.heros; e.arc = d.arc === true; e.torche = d.torche === true; e.main = (e.torche && d.main === "torche") ? "torche" : "bouclier";
      e.niveau = Math.floor(num(d.niveau, 1, 60, 1)); e.xp = Math.floor(num(d.xp, 0, 99999, 0)); e.armure = Math.floor(num(d.armure, 0, 4, 0)); e.sante = Math.floor(num(d.sante, 0, 4, 0)); e.force = Math.floor(num(d.force, 0, 3, 0)); e.magie = Math.floor(num(d.magie, 0, 3, 0)); e.pieces = Math.floor(num(d.pieces, 0, 99999, 0)); e.coeursMax = Math.floor(num(d.coeursMax, 3, COEURS_MAX, 3));
      e.epee = Math.floor(num(d.epee, 1, 5, 1)); e.potions = Math.floor(num(d.potions, 0, POTIONS_MAX, 1)); e.gemmes = Math.floor(num(d.gemmes, 0, 99, 0));
      e.spectateurs = Math.floor(num(d.spectateurs, 0, 999999, 0)); e.parrains = Math.floor(num(d.parrains, 0, PARRAINS.length, 0)); e.gagne = Math.floor(num(d.gagne, 0, 9999, 0));
      if(d.succes && typeof d.succes === "object") for(const k in SUCCES) if(d.succes[k] === true) e.succes[k] = true;
      if(d.coffres && typeof d.coffres === "object") for(const k of Object.keys(d.coffres).slice(0, 60)) if(/^\d,\d{1,3},\d{1,3}$/.test(k) && d.coffres[k] === true) e.coffres[k] = true;
    }
  } catch(err){}
  return e;
}
let E = etatNeuf();
function sauver(){ try { localStorage.setItem(CLE, JSON.stringify(E)); } catch(err){} }

/* ---------- 3. les modèles ---------- */
let MOD = null, matiere = null, matCoupe = null, uHeros = null, T3 = null;
const COUPES = { porte: 1, torche_mur: 1, banniere: 1, ecran: 1, stalagmite: 1, cristal_bleu: 1, cristal_violet: 1, projecteur: 1, panneau: 1, wagonnet: 1 };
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
  // règle : on voit toujours le héros. Les murs et le grand décor ont une matière qui s'efface dans un rond autour de lui, quand ils sont entre la caméra et lui
  uHeros = { value: new T3.Vector3(0, 0, -1000) }; matCoupe = new T3.MeshLambertMaterial({ vertexColors: true });
  matCoupe.onBeforeCompile = sh => {
    const debut = /void\s+main\s*\(\s*\)\s*\{/; if(!debut.test(sh.fragmentShader) || sh.vertexShader.indexOf("#include <project_vertex>") < 0) return;
    sh.uniforms.uHeros = uHeros;
    sh.vertexShader = "varying vec3 vVue;\n" + sh.vertexShader.replace("#include <project_vertex>", "#include <project_vertex>\n\tvVue = mvPosition.xyz;");
    sh.fragmentShader = "varying vec3 vVue;\nuniform vec3 uHeros;\n" + sh.fragmentShader.replace(debut, "void main() {\n\tif(vVue.z > uHeros.z + 0.45){ vec2 e = vVue.xy/(-vVue.z) - uHeros.xy/(-uHeros.z); if(dot(e, e) < 0.0056) discard; }");
  };
  return true;
}
function geoPiece(q){
  if(!q.geo){ q.geo = new T3.BufferGeometry(); q.geo.setAttribute("position", new T3.BufferAttribute(q.P, 3)); q.geo.setAttribute("color", new T3.BufferAttribute(q.C, 3)); q.geo.computeVertexNormals(); }
  return q.geo;
}
function poser(nom, taille, mat){                  // un modèle prêt à poser : un groupe, avec ses pièces mobiles rangées par nom
  const g = new T3.Group(), l = MOD[nom]; g.userData.p = {};
  if(!l) return g;
  for(const q of l){
    const me = new T3.Mesh(geoPiece(q), mat || matiere); me.position.fromArray(q.o); me.castShadow = true; g.add(me);
    if(q.nom !== "fixe") (g.userData.p[q.nom] = g.userData.p[q.nom] || []).push(me);
  }
  g.scale.setScalar(taille || 1); return g;
}
const tourne = (g, nom, axe, a) => { const l = g.userData.p[nom]; if(l) for(const me of l) me.rotation[axe] = a; };
function fondre(liste, mat){                       // beaucoup de modèles immobiles fondus en une seule forme : le sol et les murs d'un étage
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
  const me = new T3.Mesh(geo, mat || matiere); me.receiveShadow = true; return me;
}
const face = (dx, dz) => Math.atan2(-dx, -dz);        // l'angle qui tourne l'avant d'un modèle (vers z négatif) dans une direction

/* ---------- 4. l'étage en cours ---------- */
let scene = null, camera = null, soleil = null, lampe = null, lampes = [], sources = [], flammes = [];
let decor = null;                              // le groupe de tout ce qui appartient à l'étage
let geoBarre = null, geoBarrePleine = null, matBarre = null, matBarreFond = null;
let G = [], L = 0, H = 0, bloc = null, choses = {}, monstres = [], butin = [], fleches = [], crachats = [], proche = null, S = null, geoBoule = null, geoFil = null, matFil = null;
let hemi = null, flambeau = null, nuit = 0;
const heros = { torche: null, x: 0, z: 0, dx: 0, dz: 1, r: 0.27, coeurs: 3, inv: 0, coup: 0, tir: 0, colle: 0, toile: null, tape: false, kx: 0, kz: 0, pas: 0, g: null, arc: null, arbalete: null };
const chien = { x: 0, z: 0, a: 0, pas: 0, repos: 0, chasse: 0, cible: null, g: null, parle: 12 }, drone = { g: null, t: 0 };
const cle = (c, r) => c + "," + r;
const caseEn = (c, r) => (r < 0 || r >= H || c < 0 || c >= L) ? "#" : G[r][c];
function solide(c, r, vol, mon){
  const ch = caseEn(c, r);
  if(ch === "#" || ch === "D") return true;
  const b = bloc[r*L + c];
  if(mon && b === 2) return true;                // l'estrade est réservée au héros et à son chien
  if(vol) return false;
  return ch === "~" || b === 1;
}
function libre(x, z, r, vol, mon){
  const pts = r > 0.45 ? [-r, 0, r] : [-r, r];          // les gros (les chefs) sont vérifiés en plus de points, pour ne pas enjamber un mur
  for(const a of pts) for(const b of pts) if(solide(Math.round(x + a), Math.round(z + b), vol, mon)) return false;
  return true;
}
function bouger(e, dx, dz, vol){
  let b = false;
  if(dx){ if(libre(e.x + dx, e.z, e.r, vol, e.mon)) e.x += dx; else b = true; }
  if(dz){ if(libre(e.x, e.z + dz, e.r, vol, e.mon)) e.z += dz; else b = true; }
  return b;
}
function voitDe(x0, z0, x1, z1){                // peut-on se voir d'un point à l'autre ? Les murs et la grande porte cachent ; l'eau et les objets, non
  const d = Math.hypot(x1 - x0, z1 - z0), n = Math.ceil(d/0.3);
  for(let i = 1; i < n; i++){ const k = i/n; if(solide(Math.round(x0 + (x1 - x0)*k), Math.round(z0 + (z1 - z0)*k), true, false)) return false; }
  return true;
}
function dansSalleChef(x, z){ const q = S && S.salle; return !!q && x > q.x0 - 0.5 && x < q.x1 + 0.5 && z > q.y0 - 0.5 && z < q.y1 + 0.5; }
function hauteur(x, z){                         // le sol monte sur l'estrade du fond (une marche, puis le plateau) et descend dans son escalier
  const e = S && S.estrade; if(!e) return 0;
  const dx = Math.abs(x - e[0]), dz = z - (e[1] + 0.5);
  if(dx > 1.5 || dz > 1.42 || dz < -1.05) return 0;
  if(dz > 1.0) return 0.17;
  return (dx < 0.5 && dz < 0) ? 0.35 + dz : 0.35;
}
function vider(){
  if(decor){ scene.remove(decor); decor.traverse(o => { if(o.userData.aJeter && o.geometry) o.geometry.dispose(); }); }
  decor = new T3.Group(); scene.add(decor); choses = {}; monstres = []; butin = []; sources = []; flammes = []; fleches = []; crachats = []; proche = null; for(const lp of lampes){ lp.userData.s = null; lp.userData.cible = 0; lp.intensity = 0; }
}
function ajouter(nom, x, y, z, a, s){ const g = poser(nom, s, COUPES[nom] ? matCoupe : null); g.position.set(x, y, z); g.rotation.y = a || 0; decor.add(g); if(g.userData.p.flamme) flammes.push(g); return g; }
function construire(n){
  vider();
  const pl = plan(n); L = pl.l; H = pl.h; G = pl.g.map(l => l.slice()); bloc = new Uint8Array(L*H);
  for(const [c, r] of pl.porte) G[r][c] = "D";
  const vide = (c, r) => caseEn(c, r) !== "#", murs = {}, sans = {}, ex = pl.estrade[0], ey = pl.estrade[1];
  for(const [c, r, ch] of pl.poses) if("TEB".includes(ch)) murs[cle(c, r)] = ch;
  for(let a = -1; a <= 1; a++) for(let b = 0; b <= 1; b++){ sans[cle(ex + a, ey + b)] = 1; bloc[(ey + b)*L + ex + a] = 2; }
  for(let a = -1; a <= 1; a++) sans[cle(ex + a, ey - 1)] = 1; bloc[ey*L + ex] = 1;                       // le mur derrière l'escalier fait partie du modèle de l'estrade ; l'escalier est fermé tant que le chef est là
  const morceaux = {}, h4 = (c, r) => ((c*7 + r*13 + c*r) % 4)*Math.PI/2;
  const sol = (c, r, q) => { const k = (q[0][0] === "m" ? "m" : "s") + Math.floor(c/CW) + "," + Math.floor(r/CHH); (morceaux[k] = morceaux[k] || []).push(q); };      // le sol et les murs sont fondus par carreau : ce qui est hors de l'écran n'est pas dessiné
  for(let r = 0; r < H; r++) for(let c = 0; c < L; c++){
    const ch = G[r][c];
    if(sans[cle(c, r)]) continue;
    if(ch === "#"){
      let pres = false; for(let a = -1; a <= 1 && !pres; a++) for(let b = -1; b <= 1; b++) if(vide(c + a, r + b)){ pres = true; break; }
      if(!pres) continue;
      // les murs qui cacheraient le sol à la caméra (placée au sud-est) restent bas ; ceux qui portent une torche restent hauts
      const bas = !murs[cle(c, r)] && (vide(c - 1, r) || vide(c, r - 1) || vide(c - 1, r - 1) || vide(c - 2, r) || vide(c, r - 2) || vide(c - 2, r - 1) || vide(c - 1, r - 2) || vide(c - 2, r - 2));
      sol(c, r, [(bas ? "muret" + (c*5 + r*3) % 3 : "mur" + (c*3 + r*5) % 4), c, 0, r, h4(c, r), 1]);
    } else if(ch === "~"){
      sol(c, r, ["eau", c, 0, r, 0, 1]);
      for(const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]){ const v = caseEn(c + a, r + b); if(v === "." || v === "D") sol(c, r, ["bord", c, 0, r, face(a, b), 1]); }
    } else sol(c, r, ["pave" + [0, 1, 2, 3, 4, 0, 1, 3, 2, 4, 5][(c*11 + r*7 + c*r*3) % 11], c, 0, r, h4(c, r), 1]);
  }
  for(const k in morceaux){ const f = fondre(morceaux[k], k[0] === "m" ? matCoupe : null); f.userData.aJeter = true; decor.add(f); }      // les murs (mur, muret) à part du sol : eux seuls sont découpés devant le héros
  secousse = 0; S = { etage: n, cles: 0, temps: DUREE_ETAGE, chefMort: false, chef: null, touche: 0, depart: pl.depart, estrade: pl.estrade, salle: pl.chef, noires: pl.noires, noirVu: false, mana: E.magie*3, manaT: 0, estradeG: null, herse: 0, repos: 0, alerte: false, coupsVide: 0, morsures: 0, fini: false };
  const lumiere = (x, y, z, coul, f, d) => sources.push({ x, y, z, coul, f, d });
  for(const k in murs){                          // ce qui est accroché aux murs regarde la salle : vers le sud
    const [c, r] = k.split(",").map(Number), d = vide(c, r + 1) ? [0, 1] : vide(c + 1, r) ? [1, 0] : null; if(!d) continue;
    const a = face(d[0], d[1]), ch = murs[k];
    if(ch === "T"){ ajouter("torche_mur", c + d[0]*0.9, -0.25, r + d[1]*0.9, a, 0.75); lumiere(c + d[0]*1.0, 1.5, r + d[1]*1.0, 0xff9a40, 1.25, 8); }
    else if(ch === "E") ajouter("ecran", c + d[0]*0.6, 1.75, r + d[1]*0.6, a, 0.7);
    else ajouter("banniere", c + d[0]*0.58, 2.35, r + d[1]*0.58, a, 0.8);
  }
  const Y = 0.15, dos = (c, r) => !vide(c, r - 1) ? face(0, 1) : !vide(c - 1, r) ? face(1, 0) : !vide(c + 1, r) ? face(-1, 0) : !vide(c, r + 1) ? face(0, -1) : face(0, 1);      // un coffre tourne le dos au mur : il s'ouvre vers la salle
  for(const [c, r, ch, quoi] of pl.poses){
    const k = cle(c, r), bloque = () => { bloc[r*L + c] = 1; };
    if(ch === "F"){ choses[k] = { t: "feu", c, r, g: ajouter("feu", c, Y, r, 0.4, 0.8) }; bloque(); lumiere(c, 0.8, r, 0xffa040, 1.4, 9); }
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
    else if(ch === "p"){ ajouter("projecteur", c, Y, r, face(pl.chef.x0 + 4 - c, pl.chef.y0 + 4 - r), 0.7); bloque(); lumiere(c, 1.3, r, 0xffe0a0, 0.8, 7); }
    else if(ch === "W"){ ajouter("rails", c, 0, r, 0, 1); ajouter("wagonnet", c, 0.08, r, 0, 0.7); bloque(); }
    else if(ch === "^") choses[k] = { t: "pics", c, r, g: ajouter("pics", c, 0.12, r, 0, 1), d: quoi === undefined ? ((c + r) % 2)*0.5 : quoi*0.08, f: quoi === undefined ? 0.42 : 0.35 };      // dans un couloir, les deux rangées montent presque ensemble (une petite vague) : on attend qu'elles redescendent, puis on court
    else if(ch === "C" || ch === "K" || ch === "G"){ choses[k] = { t: "coffre", c, r, quoi: ch, ouvert: false, a: 0, g: ajouter("coffre", c, Y, r, dos(c, r), 0.78) }; bloque(); }
    else if(ch === "i"){ if(!E.torche){ const g = poser("torche_main", 1); decor.add(g); butin.push({ quoi: "torche", x: c, z: r, vx: 0, vz: 0, y: 0.3, vy: 0, age: 1, g, r: 0.2, extra: null }); lumiere(c, 0.9, r, 0xffa040, 0.9, 5); } }
    else if(ch === "*"){ const m = naitre(quoi, c, r); if(SORTES[quoi].chef) S.chef = m; if(m.dort){ m.dos = dos(c, r); m.g.rotation.y = m.dos; } }
  }
  // la grande porte (deux cases de large) et l'estrade de sortie
  const [p1, p2] = pl.porte, px = (p1[0] + p2[0])/2, pz = (p1[1] + p2[1])/2;
  choses.porte = { t: "porte", cases: pl.porte, c: px, r: pz, g: ajouter("porte", px, 0, pz, p1[1] === p2[1] ? Math.PI : -Math.PI/2, 0.86) };
  S.estradeG = ajouter("estrade", ex, 0, ey + 0.5, 0, 1); lumiere(ex, 1.6, ey + 1.2, 0x50b8ff, 0.9, 6);
  heros.x = S.depart[0]; heros.z = S.depart[1]; heros.dx = 0; heros.dz = 1; heros.coeurs = maxCoeurs(); heros.inv = 1; heros.coup = 0; heros.tir = 0; nuit = 0; majMain(); heros.colle = 0; heros.kx = heros.kz = 0;
  chien.x = heros.x + 0.8; chien.z = heros.z + 0.3; chien.cible = null; chien.repos = 1; drone.g.position.set(heros.x - 1.4, 2.3, heros.z - 1.5);
  decor.add(heros.g); decor.add(chien.g); decor.add(drone.g);
  vue.x = heros.x; vue.z = heros.z;
}
function naitre(sorte, x, z){
  const t = SORTES[sorte], g = poser(t.mod, t.s); g.position.set(x, 0.15, z); decor.add(g);
  const etage = S ? S.etage : 0, vie = t.chef ? t.pv : Math.round(t.pv*(1 + 0.5*etage));      // les chefs ont déjà chacun leur force
  const m = { sorte, t, x, z, x0: x, z0: z, mon: true, r: t.r, pvMax: vie, vif: 1 + 0.1*etage, tape: (etage === 2 && (sorte === "squelette" || sorte === "piquant" || sorte === "champi" || sorte === "vorace")) ? 2 : 1, pv: vie, g, a: Math.random()*6.3, dx: 0, dz: 0, kx: 0, kz: 0, ph: Math.random(), att: hasard(1, 3), flash: 0, mort: 0, dort: !!t.dort, y: 0, coup: 0, repos: 0, ponte: 6, palier: vie - 3, grand: 0 };
  m.barre = new T3.Group(); const fond = new T3.Mesh(geoBarre, matBarreFond), plein = new T3.Mesh(geoBarrePleine, matBarre); plein.position.set(-0.33, 0, 0.01); m.barre.add(fond); m.barre.add(plein); m.plein = plein; m.barre.visible = false; decor.add(m.barre);
  monstres.push(m); return m;
}
const HAUT_BARRE = { araignee: 0.95, chauve_souris: 2.0, golem: 2.25, champi: 1.35, squelette: 1.85, vorace: 1.2 };
function barreDeVie(m, d, y){                      // une petite barre rouge au-dessus du monstre, tournée vers la caméra : visible quand il est près ou déjà blessé
  const b = m.barre, vu = !m.mort && !m.dort && (d < 7.5 || m.pv < m.pvMax) && d < 16 && !(nuit > 0.5 && d > (E.main === "torche" ? 6.5 : 1.8)); b.visible = vu; if(!vu) return;
  b.position.set(m.x, 0.15 + y + (HAUT_BARRE[m.t.mod] || 1.15)*m.t.s + 0.2, m.z); b.quaternion.copy(camera.quaternion); m.plein.scale.x = Math.max(0.001, m.pv/m.pvMax); b.scale.setScalar(m.t.chef ? 1.8 : 1);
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
const vCoeurs = $n("div", "left:8px;top:8px"), vBourse = $n("div", "right:8px;top:8px;text-align:right"), vEtage = $n("div", "left:50%;top:8px;transform:translateX(-50%);text-align:center;white-space:nowrap;font-size:13px;font-variant-numeric:tabular-nums");
const vMsg = $n("div", "left:50%;top:86px;transform:translateX(-50%);max-width:92%;text-align:center;background:#2b2233;color:#ffe9a8;display:none"), vChien = $n("div", "left:50%;bottom:176px;transform:translateX(-50%);max-width:88%;text-align:center;display:none");
const vSucces = $n("div", "left:50%;top:182px;transform:translateX(-50%);background:#f4c430;color:#2b2233;display:none;white-space:nowrap"), vChef = $n("div", "left:50%;top:48px;transform:translateX(-50%);width:min(70vw,320px);padding:4px 8px;display:none;font-size:13px;text-align:center");
const barreChef = $n("div", "height:10px;border-radius:5px;background:#d8343a;width:100%"); vChef.appendChild($n("div", "", "")); vChef.appendChild(barreChef);
for(const v of [vCoeurs, vBourse, vEtage, vMsg, vChien, vSucces, vChef]){ v.className = "bulle"; racine.appendChild(v); }
const bSortie = $n("button", "left:8px;top:84px;border:0", "☰ Menu"); bSortie.className = "bulle";
const vNiveau = $n("div", "left:8px;top:46px;font-size:13px;white-space:nowrap"); vNiveau.className = "bulle"; racine.appendChild(vNiveau);
const bSac = $n("button", "left:8px;top:124px;border:0", "🎒 Sac"); bSac.className = "bulle";
const bMagie = $n("button", "right:112px;bottom:98px;width:60px;height:60px;background:#7a3fc0;font-size:24px;display:none", "✨"); bMagie.className = "rond"; bMagie.setAttribute("aria-label", "Boule de feu");
const bMain = $n("button", "right:190px;bottom:22px;width:56px;height:56px;background:#b06a1e;font-size:22px;display:none", "🛡️"); bMain.className = "rond"; bMain.setAttribute("aria-label", "Changer de main : bouclier ou torche");
const pNiveau = $n("div"), pSac = $n("div"); pNiveau.className = pSac.className = "panneau";
const bEpee = $n("button", "right:18px;bottom:22px;width:88px;height:88px;background:#d8343a", "⚔️"); bEpee.className = "rond"; bEpee.setAttribute("aria-label", "Coup d'épée");
const bPotion = $n("button", "right:118px;bottom:22px;width:62px;height:62px;background:#c0357f;font-size:24px", "🧪"); bPotion.className = "rond"; bPotion.setAttribute("aria-label", "Boire une potion");
const bArc = $n("button", "right:30px;bottom:122px;width:64px;height:64px;background:#2f6fb0;font-size:26px;display:none", "🏹"); bArc.className = "rond"; bArc.setAttribute("aria-label", "Tirer à l'arbalète");
const bAgir = $n("button", "left:50%;bottom:112px;transform:translateX(-50%);border:0;background:#f4c430;font-size:17px;padding:11px 20px;display:none;white-space:nowrap"); bAgir.className = "bulle";
const manette = $n("div", "position:absolute;left:14px;bottom:18px;width:134px;height:134px;border-radius:50%;background:#fffaf0b3;border:2px solid #fffaf0");
const pouce = $n("div", "position:absolute;left:41px;top:41px;width:52px;height:52px;border-radius:50%;background:#2f8f3e;border:3px solid #fff;pointer-events:none"); manette.appendChild(pouce);
const pAccueil = $n("div"), pBoutique = $n("div"); pAccueil.className = pBoutique.className = "panneau";
for(const v of [bSortie, bSac, bEpee, bPotion, bArc, bMagie, bMain, bAgir, manette, pAccueil, pBoutique, pNiveau, pSac]) racine.appendChild(v);
let msgT = 0, chienT = 0, succesT = 0, pause = false;
function dire(t, duree){ vMsg.textContent = "🎙️ " + t; vMsg.style.display = "block"; msgT = duree || 4.5; }
function aboyer(t){ vChien.textContent = "🐶 " + t; vChien.style.display = "block"; chienT = 4.5; }
function majHud(){
  vCoeurs.textContent = "❤️".repeat(Math.max(0, heros.coeurs)) + "🖤".repeat(Math.max(0, maxCoeurs() - heros.coeurs));
  vNiveau.textContent = "⭐ Niv. " + E.niveau + " · " + E.xp + "/" + seuil(E.niveau) + (E.magie ? "  ✨ " + (S ? S.mana : 0) + "/" + E.magie*3 : "");
  bMagie.style.display = E.magie ? "flex" : "none"; bMain.style.display = E.torche ? "flex" : "none"; bMain.textContent = E.main === "torche" ? "🔥" : "🛡️";
  vBourse.textContent = "💰 " + E.pieces + (S && S.cles ? "  🔑 " + S.cles : "") + (E.gemmes ? "  💎 " + E.gemmes : "");
  bPotion.textContent = "🧪" + E.potions; bPotion.style.opacity = E.potions > 0 ? 1 : 0.45; bArc.style.display = E.arc ? "flex" : "none";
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
function gagner(n){ E.pieces = Math.min(99999, E.pieces + Math.round(n*classe().or)); if(E.pieces >= 100) succes("riche"); }
function frapper(){
  if(pause || heros.coup > 0 || !S || S.fini) return;
  if(proche && !monstres.some(m => !m.mort && !m.dort && Math.hypot(m.x - heros.x, m.z - heros.z) < 2.2)){ agir(); return; }      // près d'un coffre, d'une porte, de la taupe ou du feu, le bouton de l'épée sert à ouvrir ou à parler (sauf si un monstre est tout près)
  heros.coup = DUREE_COUP*classe().coup; heros.tape = false;
}
function coupPorte(){
  let touche = false;
  for(const m of monstres){
    if(m.mort) continue;
    const ex = m.x - heros.x, ez = m.z - heros.z, d = Math.hypot(ex, ez);
    if(d < classe().portee + m.r && (d < 0.6 + m.r || (ex*heros.dx + ez*heros.dz)/d > 0.2)){ blesser(m, E.epee + E.force, heros.dx, heros.dz); touche = true; }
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
  const or = Math.round(m.t.or*(1 + 0.5*S.etage)); m.mort = 0.45; lacher("piece", m.x, m.z, Math.min(12, or), null); if(or > 12) gagner(or - 12);
  if(!m.t.chef && Math.random() < 0.2) lacher("coeur", m.x, m.z, 1);
  public_(m.t.chef ? 60 : 5); if(m.t.saut && !m.t.chef) succes("blop");
  gagnerXp(m.t.chef ? 60 + 30*S.etage : m.sorte === "mini" ? 1 : m.pvMax*3 + 2);
  if(m.t.chef){
    S.chefMort = true; succes(m.sorte); lacher("gemme", m.x, m.z, 1); lacher("coeur", m.x, m.z, 2);
    S.herse = 1; bloc[S.estrade[1]*L + S.estrade[0]] = 0;
    for(const o of monstres) if(o !== m && !o.mort && o.sorte === "mini") mourir(o);
    dire(m.t.nom + " est battu ! Le public est debout ! La grille de l'estrade s'ouvre : descends l'escalier !", 6); aboyer("C'est grâce à moi. Tu peux le dire à la caméra.");
  }
}
function toucher(n, ox, oz){
  if(heros.inv > 0 || !S || S.fini) return;
  if(Math.random() < classe().esquive){ heros.inv = 0.6; dire("💨 Esquivé ! Le coup passe à côté."); return; }
  if(classe().bouclier && E.main === "bouclier" && Math.random() < E.armure*0.12){ heros.inv = 0.6; dire("🛡️ Paré ! Ton bouclier a arrêté le coup."); return; }      // l'armure : une chance de parer, bouclier en main
  heros.coeurs -= n; heros.inv = 1.2; S.touche++; succes("aie");
  const d = Math.hypot(heros.x - ox, heros.z - oz) || 1; heros.kx = (heros.x - ox)/d*7; heros.kz = (heros.z - oz)/d*7;
  if(heros.coeurs <= 0) tomber("Oh ! Plus de cœurs… Les assistants te ramènent à l'entrée de l'étage. On recommence !");
  majHud();
}
let chute = null;
function tomber(texte){ if(!chute) chute = texte; }
function relever(){ const t = chute; chute = null; construire(S.etage); dire(t, 6); aboyer("Même pas peur. On y retourne !"); majHud(); }
const maxCoeurs = () => E.coeursMax + E.sante, seuil = n => 30 + n*25;
const AMELIORATIONS = [["armure", "🛡️ Armure", 4, "une chance de plus de parer les coups avec le bouclier"], ["sante", "💖 Santé", 4, "un cœur de plus"], ["force", "💪 Force", 3, "l'épée tape plus fort"], ["magie", "✨ Magie", 3, "la boule de feu (bouton ✨), plus forte à chaque fois"]];
let aChoisir = 0;
function gagnerXp(n){ E.xp += n; while(E.xp >= seuil(E.niveau)){ E.xp -= seuil(E.niveau); E.niveau++; aChoisir++; } }
function monterNiveau(){                           // un niveau de plus : on choisit ce qu'on améliore
  pause = true; pNiveau.textContent = ""; for(const k in touches) touches[k] = false; cmd.x = cmd.y = 0;
  pNiveau.appendChild($n("h2", "margin:0 0 6px;font-size:21px", "⭐ Niveau " + (E.niveau - aChoisir + 1) + " !")); pNiveau.appendChild($n("p", "margin:0;font-size:15px", "Le public t'acclame. Choisis ce que tu améliores :"));
  let possible = false;
  for(const [cle2, nom, max, texte] of AMELIORATIONS){ const mx = Math.min(max, classe().max[cle2]); if(mx < 1) continue; const plein = E[cle2] >= mx; if(!plein) possible = true; bouton(pNiveau, nom + " " + "●".repeat(E[cle2]) + "○".repeat(Math.max(0, mx - E[cle2])) + " — " + texte, () => choisir(cle2), "", plein); }
  if(!possible) bouton(pNiveau, "Tout est au maximum : 30 pièces à la place", () => { gagner(30); choisir(null); });
  pNiveau.style.display = "block";
}
function choisir(quoi){
  if(quoi){ E[quoi]++; if(quoi === "sante") heros.coeurs = maxCoeurs(); if(quoi === "magie" && S) S.mana = E.magie*3; }
  aChoisir = Math.max(0, aChoisir - 1); sauver(); majHud();
  if(aChoisir > 0) monterNiveau(); else { pNiveau.style.display = "none"; pause = false; }
}
function majMain(){ const l = heros.g.userData.p.bouclier; if(l) for(const me of l) me.visible = E.main !== "torche" && classe().bouclier; if(heros.torche) heros.torche.visible = E.main === "torche"; }
function changerMain(){                            // la main gauche tient le bouclier ou la torche
  if(!E.torche || pause) return;
  E.main = E.main === "torche" ? "bouclier" : "torche"; majMain(); sauver(); majHud();
  dire(E.main === "torche" ? "🔥 Torche en main : tu vois dans le noir, mais plus de bouclier ni d'arbalète." : "🛡️ Bouclier en main.", 3);
}
function magie(){                                  // la boule de feu : elle coûte un point de magie, qui revient tout seul
  if(pause || !S || S.fini || !E.magie || heros.tir > 0) return;
  if(S.mana < 1){ dire("✨ Plus de magie pour l'instant : elle revient toute seule.", 2.5); return; }
  S.mana--; heros.tir = 0.5; heros.arme = "magie"; let dx = heros.dx, dz = heros.dz, mieux = 0.82;
  for(const m of monstres){ if(m.mort) continue; const ex = m.x - heros.x, ez = m.z - heros.z, d = Math.hypot(ex, ez); if(d > 9 || d < 0.3) continue; const p = (ex*heros.dx + ez*heros.dz)/d; if(p > mieux){ mieux = p; dx = ex/d; dz = ez/d; } }
  const g = poser("boule_feu", 0.9); g.rotation.y = face(dx, dz); decor.add(g); heros.dx = dx; heros.dz = dz;
  fleches.push({ x: heros.x + dx*0.5, z: heros.z + dz*0.5, dx, dz, vie: 0.9, y: 0.8 + hauteur(heros.x, heros.z), g, feu: true });
}
function sac(){                                    // l'inventaire : ce qu'on porte et ce qu'on sait faire
  pause = true; pSac.textContent = ""; for(const k in touches) touches[k] = false; cmd.x = cmd.y = 0;
  pSac.appendChild($n("h2", "margin:0 0 6px;font-size:20px", "🎒 Ton sac"));
  const ligne = (texte, action, nom, bloque) => { const d = $n("div", "display:flex;align-items:center;gap:8px;text-align:left;padding:6px 0;border-top:1px solid #e6dfd2;font-size:15px"); d.appendChild($n("span", "flex:1", texte)); if(action){ const b = $n("button", "width:auto;margin:0;padding:8px 12px;font-size:14px", nom); if(bloque) b.disabled = true; b.addEventListener("click", action); d.appendChild(b); } pSac.appendChild(d); };
  ligne("❤️ Cœurs : " + heros.coeurs + " sur " + maxCoeurs()); ligne("⭐ Niveau " + E.niveau + " — expérience " + E.xp + " sur " + seuil(E.niveau));
  ligne("🛡️ Armure " + E.armure + "/4 (" + E.armure*12 + " % de parades) · 💪 Force " + E.force + "/3 · 💖 Santé " + E.sante + "/4 · ✨ Magie " + E.magie + "/3");
  ligne("🧪 Potions : " + E.potions, () => { boire(); sac(); }, "Boire", E.potions < 1 || heros.coeurs >= maxCoeurs());
  ligne(classe().dessin + " " + classe().nom + " — " + classe().arme + " (tape " + (E.epee + E.force) + ")");
  ligne(E.arc ? "🏹 Arbalète (tape " + (1 + Math.floor(E.force/2)) + ", à deux mains)" : "🏹 Pas encore d'arbalète (la taupe en vend)");
  if(E.torche) ligne(E.main === "torche" ? "🔥 Torche : en main" : "🔥 Torche : dans le sac", () => { pause = false; changerMain(); sac(); }, E.main === "torche" ? "Ranger" : "Prendre en main"); else ligne("🔥 Pas de torche (il y en a une quelque part dans l'étage)");
  ligne("🛡️ Bouclier : " + (E.main === "torche" ? "dans le dos" : "en main"));
  ligne("🔑 Clés : " + (S ? S.cles : 0) + " · 💎 Gemmes : " + E.gemmes + " · 💰 Pièces : " + E.pieces);
  bouton(pSac, "Fermer le sac", () => { pSac.style.display = "none"; pause = false; }, "gris"); pSac.style.display = "block";
}
function boire(){
  if(pause || !S || E.potions <= 0 || heros.coeurs >= maxCoeurs()) return;
  E.potions--; heros.coeurs = Math.min(maxCoeurs(), heros.coeurs + 3); dire("Glou glou ! Une potion, et ça repart."); majHud();
}
function ramasser(b){
  if(b.quoi === "piece") gagner(1);
  else if(b.quoi === "coeur") heros.coeurs = Math.min(maxCoeurs(), heros.coeurs + 1);
  else if(b.quoi === "torche"){ E.torche = true; sauver(); dire("🔥 Une torche ! Prends-la en main (bouton 🛡️ ou touche T) pour voir dans le noir. Elle occupe la main du bouclier.", 7); }
  else if(b.quoi === "cle"){ S.cles++; succes("cle"); dire("Une clé ! Elle ouvre la grande porte."); }
  else if(b.quoi === "gemme"){ E.gemmes = Math.min(99, E.gemmes + 1); dire("💎 Une gemme ! Elle vaudra " + PRIX_GEMME + " pièces à la ferme."); }
  else if(b.quoi === "potion") E.potions = Math.min(POTIONS_MAX, E.potions + 1);
  else if(b.quoi === "boite" && b.extra){
    const c = b.extra.cadeau;
    if(c === "potion") E.potions = Math.min(POTIONS_MAX, E.potions + 1); else if(c === "potions") E.potions = Math.min(POTIONS_MAX, E.potions + 2);
    else if(c === "pieces0") gagner(8); else if(c === "pieces") gagner(20); else if(c === "pieces2") gagner(50);
    else if(c === "coeur"){ if(E.coeursMax < COEURS_MAX) E.coeursMax++; heros.coeurs = maxCoeurs(); }
    dire(b.extra.texte);
  }
  majHud();
}
function ouvrirCoffre(o){
  o.ouvert = true; const id = S.etage + "," + o.c + "," + o.r; public_(3); bloc[o.r*L + o.c] = 1;
  if(o.quoi === "K"){ lacher("cle", o.c, o.r, 1); dire("Le coffre s'ouvre… une clé !"); }
  else if(o.quoi === "G" && !E.coffres[id]){ E.coffres[id] = true; lacher("gemme", o.c, o.r, 1); lacher("piece", o.c, o.r, 5); }
  else { lacher("piece", o.c, o.r, 12); if(Math.random() < 0.4) lacher("potion", o.c, o.r, 1); }
}
const ACTIONS = { coffre: "🖐 Ouvrir le coffre", porte: "🗝️ Ouvrir la grande porte", feu: "🔥 Se reposer au feu", taupe: "💬 Parler à la taupe" };
function visiter(dt){                              // ce qui se passe près des choses ; pour ouvrir, parler ou se reposer, il faut appuyer sur le bouton jaune (ou E)
  let mieux = null, dm = 9;
  for(const k in choses){
    const o = choses[k]; let d = Math.hypot(o.c - heros.x, o.r - heros.z);
    if(o.t === "coffre"){ if(!o.ouvert && d < 1.5 && d < dm){ mieux = o; dm = d; } if(o.ouvert && o.a < 1){ o.a = Math.min(1, o.a + dt*3); tourne(o.g, "couvercle", "x", 1.9*o.a); } }
    else if(o.t === "porte"){
      if(o.ouvre){ o.ouvre -= dt*1.0; o.g.position.y = -(1 - o.ouvre)*2.6; if(o.ouvre <= 0){ decor.remove(o.g); delete choses[k]; } }
      else { d = Math.min(...o.cases.map(q => Math.hypot(q[0] - heros.x, q[1] - heros.z))); if(d < 1.7 && d < dm){ mieux = o; dm = d; } }
    }
    else if(o.t === "feu" || o.t === "taupe"){ if(d < 1.7 && d < dm){ mieux = o; dm = d; } }
    else if(o.t === "pics"){
      const t = (temps*0.42 + o.d) % 1, haut = t < o.f, y = haut ? Math.min(1, t/0.06) : Math.max(0, 1 - (t - o.f)/0.06);
      const l = o.g.userData.p.pointes; if(l) for(const me of l) me.position.y = -0.36*(1 - y);
      if(y > 0.6 && d < 0.5) toucher(1, o.c, o.r);
    }
  }
  if(mieux !== proche){ proche = mieux; bAgir.style.display = proche ? "block" : "none"; bEpee.textContent = proche ? "🖐" : "⚔️"; if(proche) bAgir.textContent = ACTIONS[proche.t]; }
  if(S.herse > 0 && S.herse < 2){ S.herse = Math.max(0.001, S.herse - dt*0.8); const l = S.estradeG.userData.p.herse; if(l) for(const me of l){ me.position.y = -1.5*(1 - S.herse); me.visible = S.herse > 0.002; } if(S.herse <= 0.001) S.herse = 2; }
  const e = S.estrade; if(S.chefMort && Math.abs(heros.x - e[0]) < 0.5 && heros.z < e[1] + 0.12) finEtage();
}
function agir(){
  const o = proche; if(pause || !o || !S || S.fini) return;
  if(o.t === "coffre") ouvrirCoffre(o);
  else if(o.t === "porte"){
    if(S.cles > 0){ S.cles--; o.ouvre = 1; for(const q of o.cases) G[q[1]][q[0]] = "."; dire("Clac ! La grande porte s'ouvre. Derrière, il y a le chef de l'étage…", 5); public_(10); }
    else dire("La grande porte est fermée à clé. La clé est dans un coffre de cet étage.");
  }
  else if(o.t === "feu"){ heros.coeurs = maxCoeurs(); S.mana = E.magie*3; sauver(); dire("Un peu de soupe au coin du feu : tous tes cœurs sont là."); }
  else if(o.t === "taupe") boutique();
  majHud();
}
function tirer(){                                  // l'arbalète : la flèche part devant soi, ou droit sur un monstre qui est à peu près en face
  if(pause || !S || S.fini || !E.arc || heros.tir > 0) return;
  if(E.main === "torche"){ dire("🏹 Il te faut les deux mains pour l'arbalète : range d'abord la torche.", 3); return; }
  heros.tir = 0.6; heros.arme = "arc"; let dx = heros.dx, dz = heros.dz, mieux = 0.82;
  for(const m of monstres){ if(m.mort) continue; const ex = m.x - heros.x, ez = m.z - heros.z, d = Math.hypot(ex, ez); if(d > 9 || d < 0.3) continue; const p = (ex*heros.dx + ez*heros.dz)/d; if(p > mieux){ mieux = p; dx = ex/d; dz = ez/d; } }
  const g = poser("fleche", 0.9); g.rotation.y = face(dx, dz); decor.add(g); heros.dx = dx; heros.dz = dz;
  fleches.push({ x: heros.x + dx*0.5, z: heros.z + dz*0.5, dx, dz, vie: 0.85, y: 0.8 + hauteur(heros.x, heros.z), g });
}
function vieFleches(dt){
  for(let i = fleches.length - 1; i >= 0; i--){
    const f = fleches[i]; let fin = (f.vie -= dt) <= 0;
    for(let k = 0; k < 3 && !fin; k++){
      f.x += f.dx*13*dt/3; f.z += f.dz*13*dt/3;
      if(solide(Math.round(f.x), Math.round(f.z), true, false)){ fin = true; break; }
      for(const m of monstres){ if(!m.mort && Math.hypot(m.x - f.x, m.z - f.z) < m.r + 0.22){ blesser(m, f.feu ? 2 + E.magie : 1 + Math.floor(E.force/2), f.dx, f.dz); fin = true; break; } }
    }
    f.g.position.set(f.x, f.y, f.z);
    if(fin){ decor.remove(f.g); fleches.splice(i, 1); }
  }
}
function finEtage(){
  if(S.fini) return; S.fini = true;
  const prime = Math.floor(S.temps/20); gagner(prime); if(S.touche === 0) succes("intact"); public_(40);
  const dernier = S.etage >= PLANS.length - 1; if(!dernier) E.etage = Math.max(E.etage, S.etage + 1); else { E.gagne++; E.fini = true; }
  sauver(); pause = true;
  accueil(dernier ? "🏆 Tu as gagné Le Grand Donjon !" : "Étage " + (S.etage + 1) + " réussi !", (dernier ? "Le Golem est en miettes et le public scande ton nom. " : "") + "Prime de rapidité : " + prime + " pièces. Tu as " + E.spectateurs + " spectateurs.");
}

/* ---------- 7. les monstres, le chien, la caméra volante ---------- */
let temps = 0, secousse = 0;
function vivre(m, dt){
  const t = m.t, g = m.g;
  if(m.mort){ m.barre.visible = false; if(m.mort - dt <= 0) decor.remove(m.barre); m.mort -= dt; const k = Math.max(0, m.mort/0.45); g.scale.setScalar(t.s*k); g.rotation.y += dt*14; if(m.mort <= 0){ decor.remove(g); monstres.splice(monstres.indexOf(m), 1); } return; }
  const ex = heros.x - m.x, ez = heros.z - m.z, d = Math.hypot(ex, ez) || 0.001;
  if(d > 16 && !t.chef){ m.barre.visible = false; return; }
  const chezLui = t.chef && dansSalleChef(heros.x, heros.z);      // le chef ne s'occupe du héros que s'il est dans sa salle : il ne voit pas à travers les murs, lui non plus
  if(t.chef && !m.eveil){ if(chezLui && !S.fini) m.eveil = true; else return; }      // le chef attend, immobile, qu'on entre dans sa salle : pas de bonds ni de secousses à l'autre bout de l'étage
  if(m.dort){ if(d < t.vue){ m.dort = false; succes("mordu"); dire("Attention ! Ce coffre-là a des dents !"); } else { tourne(g, "machoire", "x", 0); g.position.set(m.x, 0.15, m.z); g.rotation.y = m.dos === undefined ? Math.PI : m.dos; return; } }
  m.regard = (m.regard || 0) - dt;
  if(m.regard <= 0){ m.regard = 0.25; m.vu = t.chef ? chezLui : (d < t.vue && voitDe(m.x, m.z, heros.x, heros.z)); if(m.vu) m.suit = t.chef ? 0 : 1.2; }
  m.suit = Math.max(0, (m.suit || 0) - dt);
  const voit = (m.vu || m.suit > 0) && d < t.vue + 1 && !S.fini; let vx = 0, vz = 0, y = 0, ecrase = 1;
  if(voit){ m.dx = ex/d; m.dz = ez/d; }
  else if(t.chef){ const hx = m.x0 - m.x, hz = m.z0 - m.z, hd = Math.hypot(hx, hz); if(hd > 0.6){ m.dx = hx/hd; m.dz = hz/hd; } else m.dx = m.dz = 0; }      // le héros est sorti : le chef retourne au milieu de sa salle
  else if(!t.chef){ m.att -= dt; if(m.att <= 0){ m.att = hasard(1, 3); if(Math.random() < 0.35){ m.dx = m.dz = 0; } else { const a = Math.random()*6.3; m.dx = Math.cos(a); m.dz = Math.sin(a); } } }
  const v = t.v*m.vif*(voit ? 1 : 0.5);
  if(t.saut){                                       // les gluants (et le coffre vorace) avancent par bonds
    m.ph += dt*(voit ? 1.25 : 0.9); const p = m.ph % 1;
    if(p < 0.5){
      const gros = m.grand === 1; y = Math.sin(p/0.5*Math.PI)*(gros ? 1.6 : 0.45); vx = m.dx*v*2; vz = m.dz*v*2; ecrase = 1.12;
    } else { ecrase = 1 - 0.22*Math.sin((p - 0.5)/0.5*Math.PI); if(m.sautait && m.grand === 1){ if(chezLui) secousse = 0.3; if(d < 2.1) toucher(1, m.x, m.z); } }
    const saute = p < 0.5; if(saute && !m.sautait && t.chef) m.grand = (Math.floor(m.ph) % 4 === 3) ? 1 : 0;
    m.sautait = saute; if(t.dort) tourne(g, "machoire", "x", saute ? 0.85 : 0.1 + 0.25*Math.abs(Math.sin(temps*9)));
  } else if(t.vol){
    const s = Math.sin(temps*3 + m.ph*9); vx = (m.dx - m.dz*s*0.8)*v; vz = (m.dz + m.dx*s*0.8)*v; y = 0.25 + 0.2*Math.sin(temps*5 + m.ph*7);
    const b = Math.sin(temps*22 + m.ph*5)*0.7; tourne(g, "aileG", "z", b); tourne(g, "aileD", "z", -b);
  } else if(t.bond){                                // les araignées guettent, puis bondissent
    m.att2 = (m.att2 || 0) - dt;
    m.fil = Math.max(0, (m.fil || 0) - dt);
    if(voit && m.vu && m.fil <= 0 && d < 6.5 && d > 1.2 && m.sorte !== "mini" && !(m.bondit > 0)){ m.fil = DELAI_FIL; cracher(m); }
    if(m.bondit > 0){ m.bondit -= dt; vx = m.bx*VITESSE_BOND; vz = m.bz*VITESSE_BOND; y = 0.25*Math.sin(Math.max(0, m.bondit)/0.42*Math.PI); }
    else { vx = m.dx*v; vz = m.dz*v; if(voit && m.att2 <= 0 && d < 5.5){ m.att2 = hasard(2.4, 3.4); m.bondit = 0.42; m.bx = m.dx; m.bz = m.dz; } }
    g.rotation.z = Math.sin(temps*18)*0.05*(Math.hypot(vx, vz) > 0.2 ? 1 : 0);
    if(m.sorte === "tisseuse" && voit){ m.ponte -= dt; if(m.ponte <= 0){ m.ponte = 7; if(monstres.filter(o => o.sorte === "mini" && !o.mort).length < 4){ naitre("mini", m.x + hasard(-1, 1), m.z + hasard(-1, 1)); dire("La Tisseuse appelle ses petites !"); } } }
  } else if(m.sorte === "golem"){                   // le golem lève les bras… et frappe le sol
    m.repos -= dt;
    if(m.coup > 0){
      m.coup -= dt; const k = 1 - m.coup/0.9; tourne(g, "brasG", "x", -2.6*Math.min(1, k*1.3)); tourne(g, "brasD", "x", -2.6*Math.min(1, k*1.3));
      if(m.coup <= 0){ if(chezLui) secousse = 0.4; m.repos = 2.4; if(d < 2.7) toucher(2, m.x, m.z); else dire("BOUM ! Raté ! Le golem a tapé à côté."); }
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
  if(d < m.r + heros.r + 0.08 && !(t.saut && y > 0.9)) toucher(m.tape, m.x, m.z);
  if(m.dx || m.dz){ let da = face(m.dx, m.dz) - g.rotation.y; while(da > Math.PI) da -= 2*Math.PI; while(da < -Math.PI) da += 2*Math.PI; g.rotation.y += da*Math.min(1, dt*8); }
  m.flash = Math.max(0, m.flash - dt); const f = 1 + m.flash*1.6;
  barreDeVie(m, d, y);
  g.position.set(m.x, 0.15 + y + (t.vol ? 0.35 : 0), m.z); g.scale.set(t.s*f/Math.sqrt(ecrase), t.s*f*ecrase, t.s*f/Math.sqrt(ecrase));
}
const DELAI_FIL = 20, DUREE_COLLE = 2, VITESSE_BOND = 3.6;
function cracher(m){                               // l'araignée crache un fil : s'il touche, le héros est collé sur place un moment
  const d = Math.hypot(heros.x - m.x, heros.z - m.z) || 1, b = new T3.Mesh(geoBoule, matFil), f = new T3.Mesh(geoFil, matFil); decor.add(b); decor.add(f);
  crachats.push({ x: m.x, z: m.z, dx: (heros.x - m.x)/d, dz: (heros.z - m.z)/d, vie: 1.1, m, b, f });
}
function vieCrachats(dt){
  for(let i = crachats.length - 1; i >= 0; i--){
    const c = crachats[i]; c.vie -= dt; c.x += c.dx*8*dt; c.z += c.dz*8*dt; let fin = c.vie <= 0 || c.m.mort || solide(Math.round(c.x), Math.round(c.z), true, false);
    if(!fin && Math.hypot(heros.x - c.x, heros.z - c.z) < 0.45){ fin = true; if(heros.colle <= 0){ heros.colle = DUREE_COLLE; if(!S.colleVu){ S.colleVu = true; dire("Pouah ! Un fil d'araignée : te voilà collé deux secondes !"); } } }
    c.b.position.set(c.x, 0.7, c.z); const lx = c.x - c.m.x, lz = c.z - c.m.z, l = Math.hypot(lx, lz) || 0.01;
    c.f.position.set((c.x + c.m.x)/2, 0.6, (c.z + c.m.z)/2); c.f.scale.set(1, 1, l); c.f.rotation.y = Math.atan2(lx, lz);
    if(fin){ decor.remove(c.b); decor.remove(c.f); crachats.splice(i, 1); }
  }
}
function vieChien(dt){
  chien.repos -= dt; chien.parle -= dt;
  if(chien.parle <= 0){ chien.parle = hasard(22, 40); if(chienT <= 0) aboyer(choix(PAROLES_CHIEN)); }
  if(chien.cible && (chien.cible.mort || monstres.indexOf(chien.cible) < 0)) chien.cible = null;
  if(chien.cible){ chien.chasse += dt; if(chien.chasse > 3.5 || !voitDe(chien.x, chien.z, chien.cible.x, chien.cible.z)){ chien.cible = null; chien.repos = 1.5; } }       // il ne le voit plus, ou n'arrive pas à l'attraper : il revient
  if(!chien.cible && chien.repos <= 0){
    let mieux = 4;
    for(const m of monstres){ if(m.mort || m.dort || m.t.vol) continue; const d = Math.hypot(m.x - chien.x, m.z - chien.z); if(d < mieux && Math.hypot(m.x - heros.x, m.z - heros.z) < 6 && voitDe(chien.x, chien.z, m.x, m.z)){ mieux = d; chien.cible = m; chien.chasse = 0; } }
  }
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
  g.position.set(chien.x, 0.15 + hauteur(chien.x, chien.z) + (marche ? Math.abs(Math.sin(chien.pas))*0.05 : 0), chien.z); g.rotation.y = chien.a;
}
function vieButin(dt){
  for(let i = butin.length - 1; i >= 0; i--){
    const b = butin[i]; b.age += dt; b.vy -= 14*dt; b.y += b.vy*dt;
    const bas = 0.3 + hauteur(b.x, b.z); if(b.y < bas){ b.y = bas; b.vy = b.vy < -1.5 ? -b.vy*0.35 : 0; b.vx *= 0.6; b.vz *= 0.6; }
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
  heros.colle = Math.max(0, heros.colle - dt); heros.toile.visible = heros.colle > 0; heros.toile.rotation.y += dt*2;
  let mx = 0.7071*(jx + jy), mz = 0.7071*(-jx + jy), marche = Math.hypot(mx, mz) > 0.12 && heros.colle <= 0;      // collé par un fil : on ne peut plus marcher, mais on peut encore taper      // la manette suit l'écran : « haut » éloigne de la caméra
  if(Math.hypot(mx, mz) > 0.12 && heros.coup <= 0.1){ const m = Math.hypot(mx, mz); heros.dx = mx/m; heros.dz = mz/m; }
  const lent = heros.coup > 0 ? 0.45 : 1, avant = heros.x + "," + heros.z;
  const bx = (marche ? mx*VITESSE*classe().vit*lent : 0) + heros.kx, bz = (marche ? mz*VITESSE*classe().vit*lent : 0) + heros.kz, am = Math.exp(-dt*8); heros.kx *= am; heros.kz *= am;
  const bute = bouger(heros, bx*dt, bz*dt, false);
  if(bute && marche){ const c = Math.round(heros.x + heros.dx*0.6), r = Math.round(heros.z + heros.dz*0.6); if(caseEn(c, r) === "~") succes("mare"); }
  heros.inv = Math.max(0, heros.inv - dt); heros.tir = Math.max(0, heros.tir - dt); heros.arbalete.visible = heros.tir > 0.3 && heros.arme === "arc";
  if(heros.coup > 0){ heros.coup -= dt; if(!heros.tape && heros.coup < DUREE_COUP*classe().coup*0.6){ heros.tape = true; coupPorte(); } }
  const g = heros.g; heros.pas += dt*(marche ? 13 : 0); const a = marche ? Math.sin(heros.pas)*0.75 : 0, k = heros.coup > 0 ? 1 - heros.coup/DUREE_COUP : 0;
  tourne(g, "jambeG", "x", a); tourne(g, "jambeD", "x", -a); tourne(g, "brasG", "x", E.main === "torche" ? -0.9 : -a*0.5); tourne(g, "bouclier", "x", -a*0.5);
  if(E.magie && S.mana < E.magie*3){ S.manaT += dt; if(S.manaT > classe().mana){ S.manaT = 0; S.mana++; } }
  tourne(g, "bras", "x", heros.coup > 0 ? -2.3 + k*3.2 : a*0.5); tourne(g, "bras", "z", heros.coup > 0 ? -0.5*Math.sin(k*Math.PI) : 0);
  let da = face(heros.dx, heros.dz) - g.rotation.y; while(da > Math.PI) da -= 2*Math.PI; while(da < -Math.PI) da += 2*Math.PI; g.rotation.y += da*Math.min(1, dt*16);
  g.position.set(heros.x, 0.15 + hauteur(heros.x, heros.z) + (marche ? Math.abs(Math.sin(heros.pas))*0.06 : 0), heros.z); g.visible = !(heros.inv > 0 && Math.floor(temps*14) % 2 === 0);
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
  vieButin(dt); vieFleches(dt); vieCrachats(dt); visiter(dt);
  if(chute){ relever(); return; }
  if(aChoisir > 0 && !pause && !S.fini) monterNiveau();
  if(S.chef && !S.chefMort){
    const d = Math.hypot(S.chef.x - heros.x, S.chef.z - heros.z);
    if(dansSalleChef(heros.x, heros.z)){ vChef.style.display = "block"; vChef.firstChild.textContent = S.chef.t.nom; barreChef.style.width = Math.max(0, 100*S.chef.pv/S.chef.pvMax) + "%"; if(!S.chefVu){ S.chefVu = true; dire("Mesdames et messieurs… voici " + S.chef.t.nom + " !", 5); } }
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
  hemi = new T3.HemisphereLight(0x9aa4ff, 0x2a2233, 0.55); scene.add(hemi);
  soleil = new T3.DirectionalLight(0xbcc6ff, 0.42); soleil.castShadow = true; soleil.shadow.mapSize.set(1024, 1024);
  const o = soleil.shadow.camera; o.left = -15; o.right = 15; o.top = 15; o.bottom = -15; o.near = 1; o.far = 44; soleil.shadow.bias = -0.002; scene.add(soleil); scene.add(soleil.target);
  lampe = new T3.PointLight(0xffe2b0, 0.6, 8.5, 1.6); scene.add(lampe);
  for(let i = 0; i < 5; i++){ const l = new T3.PointLight(0xffffff, 0, 8, 1.5); lampes.push(l); scene.add(l); }
  heros.g = poser("heros", 0.74); chien.g = poser("chien", 0.62); drone.g = poser("camera", 0.8);
  heros.arc = new T3.Mesh(new T3.RingGeometry(0.75, 1.5, 12, 1, Math.PI/2 - 0.7, 1.4), new T3.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.6, side: T3.DoubleSide, depthWrite: false }));
  heros.arc.rotation.x = -Math.PI/2; heros.arc.position.y = 0.75; heros.arc.visible = false; heros.g.add(heros.arc);
  geoBarre = new T3.PlaneGeometry(0.72, 0.13); geoBarrePleine = new T3.PlaneGeometry(0.66, 0.08); geoBarrePleine.translate(0.33, 0, 0);
  matBarre = new T3.MeshBasicMaterial({ color: 0xe8343a, fog: false }); matBarreFond = new T3.MeshBasicMaterial({ color: 0x1b1622, fog: false });
  geoBoule = new T3.IcosahedronGeometry(0.14, 0); geoFil = new T3.BoxGeometry(0.035, 0.035, 1); matFil = new T3.MeshBasicMaterial({ color: 0xf4f4ff });
  heros.toile = new T3.Mesh(new T3.IcosahedronGeometry(0.62, 1), new T3.MeshBasicMaterial({ color: 0xffffff, wireframe: true, transparent: true, opacity: 0.85 })); heros.toile.position.y = 0.6; heros.toile.scale.y = 1.15; heros.toile.visible = false; heros.g.add(heros.toile);
  heros.torche = poser("torche_main", 1.0); heros.torche.position.set(-0.15, -0.42, -0.1); heros.torche.rotation.x = 0.9; heros.torche.visible = false; { const l = heros.g.userData.p.brasG; if(l && l[0]) l[0].add(heros.torche); }
  flambeau = new T3.PointLight(0xffa850, 0, 9.5, 1.3); scene.add(flambeau);
  heros.arbalete = poser("arbalete", 1.1); heros.arbalete.position.set(0, 0.8, -0.5); heros.arbalete.visible = false; heros.g.add(heros.arbalete);
}
function dessiner(dt){
  const r = rendu(); if(!r || !scene) return;
  const toile = r.domElement, l = toile.clientWidth || toile.width, h = toile.clientHeight || toile.height, forme = l/Math.max(1, h);
  vue.x = heros.x; vue.z = heros.z;                // la caméra est fixée au héros : pas de retard qui varie d'une image à l'autre
  const recul = forme < 1 ? 1.08 + (1 - forme)*0.55 : 1;      // écran en hauteur : on recule un peu pour voir assez large
  secousse = Math.max(0, secousse - dt);
  const sx = secousse > 0 ? (Math.random() - 0.5)*secousse*0.35 : 0, sz = secousse > 0 ? (Math.random() - 0.5)*secousse*0.35 : 0;
  camera.aspect = forme; camera.updateProjectionMatrix();
  camera.position.set(vue.x + 8.6*recul + sx, 12.4*recul, vue.z + 8.6*recul + sz); camera.lookAt(vue.x + sx, 0.6, vue.z + sz);
  const ox = Math.round(vue.x/4)*4, oz = Math.round(vue.z/4)*4; soleil.position.set(ox + 7, 16, oz + 3); soleil.target.position.set(ox, 0, oz);      // la lumière avance par pas de 4 m : les ombres ne glissent pas avec la caméra
  lampe.position.set(heros.x, 1.6, heros.z);
  // les salles noires : tout s'éteint, sauf la torche si on la tient (et une lueur du casque, pour toujours voir le héros)
  const dansNoir = !!S && S.noires.some(q => heros.x > q.x0 - 0.6 && heros.x < q.x1 + 0.6 && heros.z > q.y0 - 0.6 && heros.z < q.y1 + 0.6);
  nuit += ((dansNoir ? 1 : 0) - nuit)*Math.min(1, dt*3); const torche = E.main === "torche";
  if(dansNoir && S && !S.noirVu && !pause){ S.noirVu = true; dire(torche ? "Il fait tout noir ici… heureusement, tu as ta torche !" : E.torche ? "Il fait tout noir ! Prends ta torche en main (bouton 🛡️ ou touche T)." : "Il fait tout noir ! Il faut trouver une torche : il y en a une dans une salle éclairée.", 6); }
  if(!dansNoir && S) S.noirVu = false;
  hemi.intensity = 0.55*(1 - 0.97*nuit); soleil.intensity = 0.42*(1 - nuit); lampe.intensity = 0.6*(1 - nuit) + 0.42*nuit; lampe.distance = 8.5 - 5.3*nuit;
  flambeau.position.set(heros.x - heros.dz*0.3, 1.5, heros.z + heros.dx*0.3); flambeau.intensity += ((torche ? 1.25 + 0.5*nuit : 0) - flambeau.intensity)*Math.min(1, dt*6);
  camera.updateMatrixWorld(); uHeros.value.set(heros.x, 0.75 + hauteur(heros.x, heros.z), heros.z).applyMatrix4(camera.matrixWorldInverse);
  lampesT -= dt;
  if(lampesT <= 0){                                 // les cinq lumières les plus proches s'allument, les autres attendent
    lampesT = 0.2; const p = sources.map(s => [Math.hypot(s.x - vue.x, s.z - vue.z), s]).sort((a, b) => a[0] - b[0]);
    const voulues = p.slice(0, lampes.length).filter(q => q[0] < 14).map(q => q[1]);
    for(const lp of lampes) if(lp.userData.s && voulues.indexOf(lp.userData.s) < 0) lp.userData.cible = 0;            // cette lumière n'est plus parmi les plus proches : elle s'éteint doucement
    for(const s of voulues){
      let lp = lampes.find(q => q.userData.s === s);
      if(!lp){ lp = lampes.find(q => !q.userData.s || (q.userData.cible === 0 && q.intensity < 0.02)); if(!lp) continue; lp.userData.s = s; lp.position.set(s.x, s.y, s.z); lp.color.setHex(s.coul); lp.distance = s.d; lp.intensity = 0; }
      lp.userData.cible = s.f;
    }
  }
  for(const lp of lampes){ const c = lp.userData.cible || 0; lp.intensity += (c*(1 - nuit) - lp.intensity)*Math.min(1, dt*4); if(c === 0 && lp.intensity < 0.02){ lp.intensity = 0; lp.userData.s = null; } }
  r.setRenderTarget(null); r.shadowMap.autoUpdate = true; r.render(scene, camera);
}
let moteur = null;                              // le moteur de dessin de la ferme, prêté à l'ouverture : un seul écran 3D pour les deux jeux
function rendu(){ return moteur; }

/* ---------- 9. les panneaux : l'accueil et la boutique de la taupe ---------- */
function bouton(parent, texte, action, classe, bloque){ const b = $n("button", "", texte); if(classe) b.className = classe; if(bloque) b.disabled = true; b.addEventListener("click", action); parent.appendChild(b); return b; }
function accueil(titre, texte){
  pause = true; pAccueil.textContent = ""; pAccueil.appendChild($n("h2", "margin:0 0 6px;font-size:21px", titre || "🎙️ Le Grand Donjon"));
  pAccueil.appendChild($n("p", "margin:0 0 6px;font-size:15px;line-height:1.35", texte || "Bienvenue dans le jeu télévisé le plus regardé du sous-sol ! Descends d'étage en étage avec ton chien, bats le chef de chaque étage et trouve l'escalier avant la fin du sablier."));
  pAccueil.appendChild($n("p", "margin:0;font-size:13px;color:#6b6478", "Clavier : flèches pour bouger, Espace pour l'épée (et pour ouvrir ou parler), P potion, F arbalète, R magie, T torche, I sac. 👁 " + E.spectateurs + " spectateurs · 🏆 " + Object.keys(E.succes).length + "/" + Object.keys(SUCCES).length + " succès"));
  if(!E.heros){
    pAccueil.appendChild($n("p", "margin:8px 0 2px;font-size:15px;font-weight:700", "Qui veux-tu jouer ? (le donjon change à chaque partie)"));
    for(const k in CLASSES){ const c = CLASSES[k], b = bouton(pAccueil, "", () => prendre(k)); b.style.textAlign = "left"; b.style.lineHeight = "1.3";
      b.appendChild($n("b", "display:block;font-size:16px", c.dessin + " " + c.nom + " — " + "❤️".repeat(c.coeurs))); b.appendChild($n("span", "display:block;font-size:13px", "👍 " + c.plus)); b.appendChild($n("span", "display:block;font-size:13px;opacity:.8", "👎 " + c.moins)); }
  } else if(E.fini) bouton(pAccueil, "🔁 Nouvelle partie (nouveau donjon, nouveau héros)", () => { nouvellePartie(); accueil(); });
  else bouton(pAccueil, "▶️ Étage " + (E.etage + 1) + " : " + PLANS[E.etage].nom, () => commencer(E.etage));
  bouton(pAccueil, "🚪 Retour à la ferme" + (E.gemmes ? " (avec " + E.gemmes + " 💎)" : ""), () => fermer(), "gris");
  pAccueil.style.display = "block"; pBoutique.style.display = "none";
}
function nouvellePartie(g){         // tout repart de zéro : nouveau tracé, plus de héros choisi ; on ne garde que les succès et le nombre de victoires
  const s = E.succes, v = E.gagne; E = etatNeuf(); E.succes = s; E.gagne = v; nouvelleGraine(g); aChoisir = 0; sauver();
}
function prendre(k){               // on a choisi son héros : il part avec ses forces et ses faiblesses
  if(!CLASSES.hasOwnProperty(k)) return; const c = CLASSES[k];
  E.heros = k; E.coeursMax = c.coeurs; E.epee = c.epee; E.armure = c.armure; E.magie = c.magie; sauver(); commencer(0);
}
function commencer(n){
  n = Math.floor(num(n, 0, E.etage, 0)); pAccueil.style.display = "none"; pause = false; construire(n); vChef.style.display = "none";
  { const c = classe(), s = 0.74; heros.g.scale.set(s*c.t[0], s*c.t[1], s*c.t[0]); majMain(); }
  dire("Étage " + (n + 1) + " : " + PLANS[n].nom + " ! Trouve la clé, ouvre la grande porte et bats le chef.", 6); aboyer("En avant ! Et souris, on nous regarde."); majHud();
}
function boutique(){
  pause = true; pBoutique.textContent = ""; for(const k in touches) touches[k] = false; cmd.x = cmd.y = 0;
  pBoutique.appendChild($n("h2", "margin:0 0 6px;font-size:20px", "🛒 La taupe marchande"));
  pBoutique.appendChild($n("p", "margin:0;font-size:15px", "« Bonjour ! Je ne vois rien, mais je vends de tout. » Tu as 💰 " + E.pieces + "."));
  const article = (texte, prix, possible, action) => bouton(pBoutique, texte + " — " + prix + " 💰", () => { if(E.pieces < prix || !possible) return; E.pieces -= prix; action(); succes("taupe"); sauver(); majHud(); boutique(); }, "", E.pieces < prix || !possible);
  article("🧪 Une potion (rend 3 cœurs)", 15, E.potions < POTIONS_MAX, () => { E.potions++; });
  article("💖 Un cœur en plus", 40, E.coeursMax < COEURS_MAX, () => { E.coeursMax++; heros.coeurs = maxCoeurs(); });
  article("⚔️ Une arme plus forte (tape +1)", 60 + (E.epee - classe().epee)*90, E.epee < classe().epee + 2, () => { E.epee++; });
  if(!E.arc && classe().arc) article("🏹 L'arbalète (touche les monstres de loin)", 80, true, () => { E.arc = true; });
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
  if(f){ touches[f] = appui; } else if(appui && (ev.key === " " || ev.key === "Enter")){ if(!pause) frapper(); } else if(appui && (ev.key === "e" || ev.key === "E")) agir(); else if(appui && (ev.key === "t" || ev.key === "T")) changerMain(); else if(appui && (ev.key === "r" || ev.key === "R")) magie(); else if(appui && (ev.key === "i" || ev.key === "I")){ if(pSac.style.display === "block"){ pSac.style.display = "none"; pause = false; } else if(!pause) sac(); } else if(appui && (ev.key === "p" || ev.key === "P")) boire(); else if(appui && (ev.key === "f" || ev.key === "F" || ev.key === "x" || ev.key === "X")) tirer(); else if(appui && ev.key === "Escape"){ if(pBoutique.style.display === "block"){ pBoutique.style.display = "none"; pause = false; } else accueil(); } else return;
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
bArc.addEventListener("pointerdown", ev => { tirer(); ev.preventDefault(); });
bMagie.addEventListener("pointerdown", ev => { magie(); ev.preventDefault(); });
bMain.addEventListener("pointerdown", ev => { changerMain(); ev.preventDefault(); });
bSac.addEventListener("click", () => { if(!pause) sac(); });
bAgir.addEventListener("pointerdown", ev => { agir(); ev.preventDefault(); });
bSortie.addEventListener("click", () => accueil());

function ouvrir(apresFermeture, leMoteur){
  if(ouvert) return true;
  if(leMoteur && typeof leMoteur.render === "function" && leMoteur.domElement) moteur = leMoteur;
  if(!preparer() || !moteur) return false;
  if(!scene) monterScene();
  if(!racine.parentNode){ document.head.appendChild(feuille); document.body.appendChild(racine); }
  E = charger(); nouvellePartie(); for(const k in touches) touches[k] = false; cmd.x = cmd.y = 0;      // chaque entrée dans le donjon est une nouvelle partie
  quandFermer = typeof apresFermeture === "function" ? apresFermeture : null;
  ouvert = true; api.ouvert = true; racine.style.display = "block"; document.body.classList.add("donjon");
  construire(Math.min(E.etage, PLANS.length - 1)); majHud(); accueil();
  dernier = performance.now(); requestAnimationFrame(boucle); return true;
}
function fermer(){
  if(!ouvert) return;
  const gain = E.gemmes*PRIX_GEMME; E.gemmes = 0; sauver();
  ouvert = false; api.ouvert = false; racine.style.display = "none"; pAccueil.style.display = "none"; pBoutique.style.display = "none"; pNiveau.style.display = "none"; pSac.style.display = "none"; aChoisir = 0; document.body.classList.remove("donjon");
  vider(); S = null;
  const f = quandFermer; quandFermer = null; if(f) f(gain);
}
const api = { ouvrir, fermer, ouvert: false, etat: () => ({ pieces: E.pieces, coeurs: heros.coeurs, etage: E.etage, gemmes: E.gemmes, spectateurs: E.spectateurs }),
  essai: { nouvellePartie, prendre, CLASSES, graine: () => GRAINE, logique, frapper, boire, commencer, heros, chien, cmd, touches, monstres: () => monstres, butin: () => butin, choses: () => choses, session: () => S, sauvegarde: () => E, grille: () => G, libre, blesser, lacher, agir, tirer, hauteur, plan, voitDe, magie, changerMain, sac, gagnerXp, choisir, nuit: () => nuit, uHeros: () => uHeros, cracher, crachats: () => crachats, PLANS, SORTES, proche: () => proche, fleches: () => fleches,
    pause: v => { if(v !== undefined) pause = v; return pause; }, dessiner, scene: () => scene, camera: () => camera } };      // « essai » sert aux tests automatiques
window.Aventure = api;
})();
