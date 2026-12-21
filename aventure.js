// L'aventure de Théo — un tout petit essai de jeu de rôle en vue isométrique.
// On y entre par la grotte de la ferme. Tout est dessiné sur un seul « canvas », sans bibliothèque.
// La progression (pièces, coffre, monstres vaincus, place du héros) est gardée sur l'appareil.
(function(){
"use strict";

/* ================= ZONE DE THÉO : la carte et les réglages ================= */
// # = mur de roche   . = sol   ~ = eau   C = coffre   S = sortie vers la ferme
const PLAN = [
  "############",
  "#....#.....#",
  "#....#..~~.#",
  "#.......~~.#",
  "#....#.....#",
  "###.####.###",
  "#..........#",
  "#..~~......#",
  "#..~~...C..#",
  "#..........#",
  "#S.........#",
  "############"
];
const DEPART = { x: 3.5, y: 9.5 };                      // où le héros apparaît
const MONSTRES = [ { x: 8.5, y: 3.5 }, { x: 2.5, y: 2.5 }, { x: 7.5, y: 6.5 } ];   // les gluants
const VITESSE = 3.2;            // cases par seconde du héros
const VITESSE_GLUANT = 1.1;     // cases par seconde des gluants
const COEURS = 3;               // vies du héros
const VIE_GLUANT = 2;           // coups d'épée pour battre un gluant
const PIECES_COFFRE = 10, PIECES_GLUANT = 2;
/* ============================================================================ */

const CLE = "aventure-theo-v1", N = PLAN.length, TW = 32, TH = 16;
const caseEn = (x, y) => (y < 0 || y >= N || x < 0 || x >= N) ? "#" : PLAN[y][x];
const bloque = c => c === "#" || c === "~" || c === "C";

/* ---------- la sauvegarde ---------- */
function etatNeuf(){ return { pieces: 0, coeurs: COEURS, coffre: false, vaincus: MONSTRES.map(() => false), x: DEPART.x, y: DEPART.y }; }
function charger(){
  const s = etatNeuf();
  try{
    const d = JSON.parse(localStorage.getItem(CLE) || "null");
    if(d && typeof d === "object"){
      const nb = (v, min, max, sinon) => (typeof v === "number" && isFinite(v) && v >= min && v <= max) ? v : sinon;
      s.pieces = Math.floor(nb(d.pieces, 0, 1e6, 0)); s.coeurs = Math.floor(nb(d.coeurs, 1, COEURS, COEURS));
      s.coffre = d.coffre === true;
      if(Array.isArray(d.vaincus)) s.vaincus = MONSTRES.map((m, i) => d.vaincus[i] === true);
      const x = nb(d.x, 0, N, DEPART.x), y = nb(d.y, 0, N, DEPART.y);
      if(!bloque(caseEn(Math.floor(x), Math.floor(y)))){ s.x = x; s.y = y; }       // jamais dans un mur
    }
  }catch(e){}
  return s;
}
function sauver(){ try{ localStorage.setItem(CLE, JSON.stringify(E)); }catch(e){} }

/* ---------- l'écran ---------- */
const racine = document.createElement("div");
racine.id = "aventure";
racine.style.cssText = "position:fixed;inset:0;z-index:60;background:#15131a;display:none;touch-action:none;user-select:none;-webkit-user-select:none;font-family:system-ui,sans-serif";
const toile = document.createElement("canvas"); toile.style.cssText = "position:absolute;inset:0;width:100%;height:100%";
const style = "position:absolute;background:#fffaf0e6;color:#33291c;border-radius:14px;padding:6px 12px;font-size:16px;font-weight:700";
const vCoeurs = document.createElement("div"); vCoeurs.style.cssText = style + ";left:8px;top:8px";
const vPieces = document.createElement("div"); vPieces.style.cssText = style + ";right:8px;top:8px";
const vMsg = document.createElement("div"); vMsg.style.cssText = style + ";left:50%;top:52px;transform:translateX(-50%);font-size:15px;font-weight:600;max-width:90%;text-align:center";
const bSortie = document.createElement("button"); bSortie.textContent = "🚪 Retour à la ferme";
bSortie.style.cssText = style + ";left:50%;top:8px;transform:translateX(-50%);border:0;cursor:pointer";
const bEpee = document.createElement("button"); bEpee.textContent = "⚔️"; bEpee.setAttribute("aria-label", "Coup d'épée");
bEpee.style.cssText = "position:absolute;right:18px;bottom:22px;width:84px;height:84px;border-radius:50%;border:4px solid #fffaf0;background:#d8343a;font-size:34px;cursor:pointer";
const manette = document.createElement("div");
manette.style.cssText = "position:absolute;left:14px;bottom:18px;width:130px;height:130px;border-radius:50%;background:#fffaf0b3;border:2px solid #fffaf0";
const pouce = document.createElement("div");
pouce.style.cssText = "position:absolute;left:39px;top:39px;width:52px;height:52px;border-radius:50%;background:#2f8f3e;border:3px solid #fff";
manette.append(pouce); racine.append(toile, vCoeurs, vPieces, bSortie, vMsg, bEpee, manette);
const g = toile.getContext("2d");

/* ---------- l'état du jeu ---------- */
let E = etatNeuf(), ouvert = false, dernier = 0, temps = 0, quandFermer = null;
const heros = { fx: 0, fy: -1, coup: 0, repos: 0, intouchable: 0 };
let gluants = [];
const cmd = { x: 0, y: 0 }, touches = {};
let msgFin = 0;
function dire(t){ vMsg.textContent = t; vMsg.style.display = "block"; msgFin = temps + 3.5; }
function majHud(){ vCoeurs.textContent = "❤️".repeat(E.coeurs) + "🖤".repeat(COEURS - E.coeurs); vPieces.textContent = "💰 " + E.pieces; }
function poserGluants(){ gluants = MONSTRES.map((m, i) => ({ i, x: m.x, y: m.y, vie: VIE_GLUANT, recul: 0, rx: 0, ry: 0, mort: E.vaincus[i] })); }

/* ---------- les déplacements ---------- */
function libre(x, y, r){            // la place est-elle libre pour un rond de rayon r ?
  for(const [dx, dy] of [[-r,-r],[r,-r],[-r,r],[r,r]]) if(bloque(caseEn(Math.floor(x+dx), Math.floor(y+dy)))) return false;
  return true;
}
function bouger(o, dx, dy, r){      // on glisse le long des murs : un axe après l'autre
  if(libre(o.x + dx, o.y, r)) o.x += dx;
  if(libre(o.x, o.y + dy, r)) o.y += dy;
}
function frapper(){
  if(heros.repos > 0) return;
  heros.repos = 0.35; heros.coup = 0.16;
  for(const m of gluants){
    if(m.mort) continue;
    const dx = m.x - E.x, dy = m.y - E.y, d = Math.hypot(dx, dy);
    if(d > 1.25 || (d > 0.3 && (dx*heros.fx + dy*heros.fy)/d < 0.15)) continue;
    m.vie--; m.recul = 0.2; m.rx = d > 0.01 ? dx/d : heros.fx; m.ry = d > 0.01 ? dy/d : heros.fy;
    if(m.vie <= 0){
      m.mort = true; E.vaincus[m.i] = true; E.pieces += PIECES_GLUANT; majHud(); sauver();
      dire(E.vaincus.every(v => v) ? "Bravo ! Il n'y a plus un seul gluant dans la grotte. +" + PIECES_GLUANT + " 💰" : "Gluant vaincu ! +" + PIECES_GLUANT + " 💰");
    }
  }
  if(!E.coffre){                    // un coup d'épée près du coffre l'ouvre
    for(let y=0;y<N;y++) for(let x=0;x<N;x++) if(PLAN[y][x] === "C" && Math.hypot(x+0.5-E.x, y+0.5-E.y) < 1.3){
      E.coffre = true; E.pieces += PIECES_COFFRE; majHud(); sauver(); dire("Le coffre s'ouvre ! +" + PIECES_COFFRE + " 💰");
    }
  }
}
function avancer(dt){
  temps += dt;
  if(msgFin && temps > msgFin){ vMsg.style.display = "none"; msgFin = 0; }
  let ix = cmd.x, iy = cmd.y;
  if(touches.g) ix -= 1; if(touches.d) ix += 1; if(touches.h) iy -= 1; if(touches.b) iy += 1;
  const n = Math.hypot(ix, iy);
  if(n > 0.15){
    ix /= Math.max(1, n); iy /= Math.max(1, n);
    let wx = ix + iy, wy = iy - ix; const w = Math.hypot(wx, wy);     // l'écran est tourné d'un quart : haut de l'écran = fond de la grotte
    wx /= w; wy /= w; heros.fx = wx; heros.fy = wy;
    const pas = VITESSE*Math.min(1, n)*dt;
    bouger(E, wx*pas, wy*pas, 0.28);
  }
  heros.repos = Math.max(0, heros.repos - dt); heros.coup = Math.max(0, heros.coup - dt); heros.intouchable = Math.max(0, heros.intouchable - dt);
  for(const m of gluants){
    if(m.mort) continue;
    if(m.recul > 0){ m.recul -= dt; bouger(m, m.rx*5*dt, m.ry*5*dt, 0.3); continue; }
    const dx = E.x - m.x, dy = E.y - m.y, d = Math.hypot(dx, dy);
    if(d < 5 && d > 0.05) bouger(m, dx/d*VITESSE_GLUANT*dt, dy/d*VITESSE_GLUANT*dt, 0.3);
    if(d < 0.6 && heros.intouchable <= 0){
      E.coeurs--; heros.intouchable = 1.2; bouger(E, dx/(d||1)*0.6, dy/(d||1)*0.6, 0.28);
      if(E.coeurs <= 0){ E.coeurs = COEURS; E.x = DEPART.x; E.y = DEPART.y; dire("Aïe ! Tu te réveilles à l'entrée de la grotte, en pleine forme."); }
      else dire("Aïe ! Un gluant t'a touché.");
      majHud(); sauver();
    }
  }
  if(caseEn(Math.floor(E.x), Math.floor(E.y)) === "S") fermer();
}

/* ---------- le dessin ---------- */
let ech = 1, ox = 0, oy = 0;
const P = (x, y, z) => [ox + (x - y)*TW/2*ech, oy + (x + y)*TH/2*ech - (z || 0)*ech];
function poly(pts, couleur){ g.beginPath(); g.moveTo(pts[0][0], pts[0][1]); for(let i=1;i<pts.length;i++) g.lineTo(pts[i][0], pts[i][1]); g.closePath(); g.fillStyle = couleur; g.fill(); }
function cube(x, y, l, p, h, dessus, gauche, droite){
  poly([P(x,y+p,0), P(x+l,y+p,0), P(x+l,y+p,h), P(x,y+p,h)], gauche);
  poly([P(x+l,y,0), P(x+l,y+p,0), P(x+l,y+p,h), P(x+l,y,h)], droite);
  poly([P(x,y,h), P(x+l,y,h), P(x+l,y+p,h), P(x,y+p,h)], dessus);
}
function ombre(x, y, r){ const c = P(x, y); g.beginPath(); g.ellipse(c[0], c[1], r*ech, r*0.45*ech, 0, 0, 7); g.fillStyle = "rgba(0,0,0,0.3)"; g.fill(); }
function dessinerHeros(){
  const c = P(E.x, E.y), s = ech, clignote = heros.intouchable > 0 && Math.floor(temps*12) % 2;
  ombre(E.x, E.y, 9);
  if(clignote) return;
  const rond = (x, y, r, f) => { g.beginPath(); g.arc(c[0]+x*s, c[1]+y*s, r*s, 0, 7); g.fillStyle = f; g.fill(); };
  g.fillStyle = "#2f6fd0"; g.fillRect(c[0]-6*s, c[1]-17*s, 12*s, 16*s);                    // la tunique
  g.fillStyle = "#e24b4a"; g.fillRect(c[0]-6*s, c[1]-17*s, 12*s, 4*s);                     // l'écharpe
  rond(0, -23, 7, "#f2c9a0");
  g.beginPath(); g.arc(c[0], c[1]-24*s, 7.6*s, Math.PI, 0); g.fillStyle = "#2f6fd0"; g.fill();   // la capuche
  const vers = heros.fx - heros.fy;                                                         // de quel côté de l'écran il regarde
  if(heros.fx + heros.fy > -0.2){ rond(-2.4 + vers*1.5, -22, 1.1, "#2b2622"); rond(2.4 + vers*1.5, -22, 1.1, "#2b2622"); }
  const a = Math.atan2((heros.fx + heros.fy)*TH/2, (heros.fx - heros.fy)*TW/2);             // l'épée pointe là où il regarde
  const long = heros.coup > 0 ? 20 : 12, bx = c[0] + Math.cos(a)*7*s, by = c[1] - 11*s + Math.sin(a)*5*s;
  g.strokeStyle = "#dfe6ee"; g.lineWidth = 3*s; g.lineCap = "round";
  g.beginPath(); g.moveTo(bx, by); g.lineTo(bx + Math.cos(a)*long*s, by + Math.sin(a)*long*s); g.stroke();
  if(heros.coup > 0){ g.strokeStyle = "rgba(255,255,255,0.7)"; g.lineWidth = 2*s; g.beginPath(); g.arc(c[0], c[1]-11*s, 24*s, a-0.7, a+0.7); g.stroke(); }
}
function dessinerGluant(m){
  const c = P(m.x, m.y), s = ech, saut = Math.abs(Math.sin(temps*5 + m.i))*3;
  ombre(m.x, m.y, 10);
  g.beginPath(); g.ellipse(c[0], c[1]-(8+saut)*s, 11*s, (10 - saut*0.5)*s, 0, 0, 7); g.fillStyle = m.recul > 0 ? "#e9d6ff" : "#9a5fd0"; g.fill();
  for(const dx of [-4, 4]){
    g.beginPath(); g.arc(c[0]+dx*s, c[1]-(10+saut)*s, 2.6*s, 0, 7); g.fillStyle = "#fff"; g.fill();
    g.beginPath(); g.arc(c[0]+(dx+0.6)*s, c[1]-(9.5+saut)*s, 1.2*s, 0, 7); g.fillStyle = "#2b2622"; g.fill();
  }
  g.fillStyle = "#2b2622"; g.fillRect(c[0]-13*s, c[1]-(28+saut)*s, 26*s, 5*s);
  g.fillStyle = "#e24b4a"; g.fillRect(c[0]-12*s, c[1]-(27+saut)*s, 24*s*m.vie/VIE_GLUANT, 3*s);
}
function dessiner(){
  const l = toile.clientWidth, h = toile.clientHeight, dpr = Math.min(2, window.devicePixelRatio || 1);
  if(toile.width !== Math.round(l*dpr) || toile.height !== Math.round(h*dpr)){ toile.width = Math.round(l*dpr); toile.height = Math.round(h*dpr); }
  g.setTransform(dpr, 0, 0, dpr, 0, 0);
  g.fillStyle = "#15131a"; g.fillRect(0, 0, l, h);
  ech = Math.max(0.6, Math.min(l/(N*TW + 30), (h - 70)/(N*TH + 70)));
  ox = l/2; oy = Math.max(96, (h - N*TH*ech)/2 + 20);
  for(let y=0;y<N;y++) for(let x=0;x<N;x++){              // d'abord tout le sol
    const c = PLAN[y][x];
    if(c === "~"){ poly([P(x,y), P(x+1,y), P(x+1,y+1), P(x,y+1)], (x+y)%2 ? "#2f7fb8" : "#3a8cc6");
      const p = P(x+0.5, y+0.5); g.strokeStyle = "rgba(255,255,255,0.35)"; g.lineWidth = 1.5; g.beginPath(); g.arc(p[0] + Math.sin(temps*2 + x)*3*ech, p[1], 4*ech, Math.PI*1.1, Math.PI*1.9); g.stroke(); }
    else if(c === "S") poly([P(x,y), P(x+1,y), P(x+1,y+1), P(x,y+1)], Math.floor(temps*2)%2 ? "#f6d04d" : "#e8b93a");
    else if(c !== "#") poly([P(x,y), P(x+1,y), P(x+1,y+1), P(x,y+1)], (x+y)%2 ? "#6f6a78" : "#77727f");
  }
  const choses = [];                                        // puis tout ce qui a du volume, du fond vers l'avant
  for(let y=0;y<N;y++) for(let x=0;x<N;x++){
    const c = PLAN[y][x];
    if(c === "#"){ const bas = x === N-1 || y === N-1; choses.push([x + y + 1, () => cube(x, y, 1, 1, bas ? 7 : 30, "#5a5466", "#463f52", "#3b3546")]); }
    if(c === "C") choses.push([x + y + 1, () => { cube(x+0.2, y+0.2, 0.6, 0.6, 9, E.coffre ? "#4a3a22" : "#d99a3a", "#b9792b", "#9c6423"); if(!E.coffre){ const p = P(x+0.8, y+0.5, 6); g.fillStyle = "#f6d04d"; g.fillRect(p[0]-2*ech, p[1]-2*ech, 3*ech, 4*ech); } }]);
  }
  for(const [tx, ty] of [[3, 1], [9, 1], [1, 6]]) choses.push([tx + ty - 0.4, () => {      // les torches accrochées aux murs
    const p = P(tx + 0.5, ty + 0.02, 20), f = 3 + Math.sin(temps*11 + tx)*0.8;
    g.fillStyle = "#6b4a2b"; g.fillRect(p[0]-1.5*ech, p[1], 3*ech, 9*ech);
    g.beginPath(); g.arc(p[0], p[1]-2*ech, (f+3)*ech, 0, 7); g.fillStyle = "rgba(255,170,60,0.25)"; g.fill();
    g.beginPath(); g.arc(p[0], p[1]-2*ech, f*ech, 0, 7); g.fillStyle = "#ffb13d"; g.fill();
  }]);
  for(const m of gluants) if(!m.mort) choses.push([m.x + m.y, () => dessinerGluant(m)]);
  choses.push([E.x + E.y, dessinerHeros]);
  choses.sort((a, b) => a[0] - b[0]);
  for(const c of choses) c[1]();
}

/* ---------- la boucle ---------- */
function boucle(t){
  if(!ouvert) return;
  const dt = Math.min(0.05, Math.max(0, (t - dernier)/1000)); dernier = t;
  avancer(dt);
  if(ouvert){ dessiner(); requestAnimationFrame(boucle); }
}

/* ---------- les commandes ---------- */
const FLECHES = { ArrowLeft: "g", ArrowRight: "d", ArrowUp: "h", ArrowDown: "b", q: "g", a: "g", d: "d", z: "h", w: "h", s: "b", Q: "g", A: "g", D: "d", Z: "h", W: "h", S: "b" };
function touche(ev, appui){
  if(!ouvert) return;
  ev.stopImmediatePropagation();                            // la ferme ne doit pas réagir pendant l'aventure
  const f = FLECHES[ev.key];
  if(f){ touches[f] = appui; ev.preventDefault(); }
  else if(appui && (ev.key === " " || ev.key === "Enter")){ frapper(); ev.preventDefault(); }
  else if(appui && ev.key === "Escape") fermer();
}
window.addEventListener("keydown", ev => touche(ev, true), true);
window.addEventListener("keyup", ev => touche(ev, false), true);
let doigt = null;
function viser(ev){
  const r = manette.getBoundingClientRect(); let x = (ev.clientX - r.left - 65)/45, y = (ev.clientY - r.top - 65)/45; const n = Math.hypot(x, y);
  if(n > 1){ x /= n; y /= n; }
  cmd.x = x; cmd.y = y; pouce.style.left = (39 + x*38) + "px"; pouce.style.top = (39 + y*38) + "px";
}
function lacher(){ doigt = null; cmd.x = cmd.y = 0; pouce.style.left = "39px"; pouce.style.top = "39px"; }
manette.addEventListener("pointerdown", ev => { doigt = ev.pointerId; try{ manette.setPointerCapture(doigt); }catch(e){} viser(ev); ev.preventDefault(); });
manette.addEventListener("pointermove", ev => { if(ev.pointerId === doigt) viser(ev); });
manette.addEventListener("pointerup", lacher); manette.addEventListener("pointercancel", lacher);
bEpee.addEventListener("pointerdown", ev => { frapper(); ev.preventDefault(); });
bSortie.addEventListener("click", () => fermer());

/* ---------- entrer et sortir ---------- */
function ouvrir(apresFermeture){
  if(ouvert) return;
  if(!racine.parentNode) document.body.appendChild(racine);
  E = charger();
  if(E.vaincus.every(v => v)) E.vaincus = MONSTRES.map(() => false);        // la grotte était vide : les gluants sont revenus
  E.x = DEPART.x; E.y = DEPART.y;                                           // on entre toujours par la porte
  poserGluants(); heros.fx = 0; heros.fy = -1; heros.coup = heros.repos = heros.intouchable = 0;
  for(const k in touches) touches[k] = false; cmd.x = cmd.y = 0;
  quandFermer = typeof apresFermeture === "function" ? apresFermeture : null;
  ouvert = true; api.ouvert = true; racine.style.display = "block"; majHud();
  dire("Bats les gluants à l'épée et ouvre le coffre. La case dorée ramène à la ferme.");
  dernier = performance.now(); requestAnimationFrame(boucle);
}
function fermer(){
  if(!ouvert) return;
  ouvert = false; api.ouvert = false; racine.style.display = "none"; sauver();
  const f = quandFermer; quandFermer = null; if(f) f(E.pieces);
}
const api = { ouvrir, fermer, ouvert: false, etat: () => ({ pieces: E.pieces, coeurs: E.coeurs, coffre: E.coffre, vaincus: E.vaincus.slice(), x: E.x, y: E.y }),
  essai: { avancer, frapper, gluants: () => gluants, heros, cmd, placer: (x, y) => { if(libre(x, y, 0.28)){ E.x = x; E.y = y; } } } };      // « essai » sert aux tests automatiques
window.Aventure = api;
})();
