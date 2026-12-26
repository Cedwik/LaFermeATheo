// Le style « dessin animé » de La ferme de Théo : couleurs en aplats, contours à l'encre, herbe en brins.
// Le fichier choisit seul la qualité selon l'appareil (ordinateur, tablette, téléphone) et la baisse si le jeu saccade.
// Sans ce fichier, le jeu marche quand même, avec son ancien rendu.
(function(){
"use strict";
const THREE = window.THREE;
if(!THREE || !THREE.MeshToonMaterial) return;
// l'ancien style reste disponible : bouton « Ancien style » de l'atelier, ou index.html?style=ancien
let ancien = /[?&]style=ancien/.test(location.search);
try { const d = JSON.parse(localStorage.getItem("ferme-theo-3d-v1")); if(d && d.reg && d.reg.qualite === "ancien") ancien = true; } catch(e){}
if(ancien) return;

/* ---------- 1. les aplats : chaque matière n'a plus que trois tons, comme un dessin ---------- */
const Lambert = THREE.MeshLambertMaterial;                    // l'ancienne matière, gardée pour l'herbe
const tons = new THREE.DataTexture(new Uint8Array([78,78,78,255, 78,78,78,255, 172,172,172,255, 255,255,255,255]), 4, 1, THREE.RGBAFormat);
tons.minFilter = tons.magFilter = THREE.NearestFilter; tons.generateMipmaps = false; tons.needsUpdate = true;
function Dessin(p){ return new THREE.MeshToonMaterial(Object.assign({ gradientMap: tons }, p || {})); }
Dessin.prototype = THREE.MeshToonMaterial.prototype;
THREE.MeshLambertMaterial = Dessin;

/* ---------- 2. la qualité selon l'appareil ---------- */
// brins : touffes d'herbe dessinées ; rayon : jusqu'où autour du joueur (mètres) ; contours : finesse de l'encre (0 = pas de contours)
const NIVEAUX = {
  haute:   { brins: 30000, rayon: 44, contours: 1,   carte: 1024, pixels: 2 },
  moyenne: { brins: 10000, rayon: 30, contours: 0.6, carte: 1024, pixels: 2 },
  legere:  { brins: 3500,  rayon: 20, contours: 0,   carte: 512,  pixels: 1.5 }
};
const ORDRE = ["haute", "moyenne", "legere"];
function appareil(){
  const ua = navigator.userAgent || "", doigt = window.matchMedia && matchMedia("(pointer: coarse)").matches;
  const petit = Math.min(screen.width || 9999, screen.height || 9999) < 900;
  if(/Android|iPhone|iPad|iPod|Mobile/i.test(ua) || (doigt && petit)) return "telephone";
  return "ordinateur";
}

let o = null, choix = "auto", nom = "haute", niveau = NIVEAUX.haute, temps = 0;
let herbe = null, herbeProg = null, herbeLoin = null, herbeLoinProg = null, carte = null, monde = null;
let cible = null, cibleProf = null, mNormale = null, quad = null, scene2 = null, camera2 = null;
const STYLE = window.STYLE = { Lambert, pret: false, niveau: "haute", appareil: appareil(), surChange: null, NIVEAUX };

/* ---------- 3. la carte du sol : où l'herbe peut pousser, et à quelle hauteur ---------- */
function hauteurSol(x, z){            // on relit le maillage du sol, pour que les brins soient posés pile dessus
  const g = o.sol.geometry, q = g.parameters, P = g.attributes.position, nx = q.widthSegments+1, nz = q.heightSegments+1;
  let u = (x - o.sol.position.x + q.width/2) / q.width * (nx-1), v = (z + q.height/2) / q.height * (nz-1);
  u = Math.max(0, Math.min(nx-1.001, u)); v = Math.max(0, Math.min(nz-1.001, v));
  const ix = Math.floor(u), iz = Math.floor(v), fx = u-ix, fz = v-iz;
  const a = P.getZ(iz*nx+ix), b = P.getZ((iz+1)*nx+ix), c = P.getZ((iz+1)*nx+ix+1), d = P.getZ(iz*nx+ix+1);
  return fx+fz <= 1 ? a + fx*(d-a) + fz*(b-a) : c + (1-fx)*(b-c) + (1-fz)*(d-c);
}
function faireCarte(){
  const q = o.sol.geometry.parameters, L = niveau.carte, H = Math.round(L * q.height / q.width);
  const x0 = o.sol.position.x - q.width/2, z0 = -q.height/2;
  monde = new THREE.Vector4(x0, z0, 1/q.width, 1/q.height);
  const moitie = new Uint16Array(L*H*4), haut = new Float32Array(L*H), demi = THREE.DataUtils.toHalfFloat;
  for(let j=0;j<H;j++) for(let i=0;i<L;i++){ const h = hauteurSol(x0 + (i+0.5)/L*q.width, z0 + (j+0.5)/H*q.height); haut[j*L+i] = h; moitie[(j*L+i)*4+1] = demi(h); }
  if(carte) carte.dispose();
  carte = new THREE.DataTexture(moitie, L, H, THREE.RGBAFormat, THREE.HalfFloatType);
  carte.minFilter = carte.magFilter = THREE.LinearFilter; carte.generateMipmaps = false; carte.needsUpdate = true;
  // une photo prise du ciel : tout ce qui est posé sur le sol (routes, champs, dalles, murs, troncs) empêche l'herbe de pousser
  const photo = new THREE.WebGLRenderTarget(L, H), vue = new THREE.OrthographicCamera(-q.width/2, q.width/2, q.height/2, -q.height/2, 1, 400);
  vue.position.set(o.sol.position.x, 200, 0); vue.up.set(0, 0, -1); vue.lookAt(o.sol.position.x, 0, 0); vue.layers.enableAll();
  const mPose = new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { uCarte: { value: carte }, uMonde: { value: monde } },
    vertexShader: "varying highp vec3 vM;\nvoid main(){ vec4 p = vec4(position, 1.0);\n#ifdef USE_INSTANCING\n p = instanceMatrix * p;\n#endif\n vec4 m = modelMatrix * p; vM = m.xyz; gl_Position = projectionMatrix * viewMatrix * m; }",
    fragmentShader: "precision highp float; uniform highp sampler2D uCarte; uniform vec4 uMonde; varying highp vec3 vM;\nvoid main(){ float h = texture2D(uCarte, (vM.xz - uMonde.xy) * uMonde.zw).g; if(vM.y > h + 1.2) discard; gl_FragColor = vec4(1.0); }" });
  const caches = [];
  const cacher = x => { if(x && x.visible){ x.visible = false; caches.push(x); } };
  cacher(o.sol); cacher(herbe); cacher(herbeLoin); (o.mobiles || []).forEach(cacher);
  o.scene.traverse(x => { if(x.isPoints || x.isLine || x.isSprite) cacher(x); });
  const fond = o.scene.background, ancienne = o.scene.overrideMaterial, couleur = new THREE.Color(), alpha = o.rendu.getClearAlpha(); o.rendu.getClearColor(couleur);
  const ombres = o.rendu.shadowMap.autoUpdate; o.rendu.shadowMap.autoUpdate = false;
  o.scene.background = null; o.scene.overrideMaterial = mPose; o.rendu.setClearColor(0x000000, 0);
  o.rendu.setRenderTarget(photo); o.rendu.clear(); o.rendu.render(o.scene, vue);
  const vu = new Uint8Array(L*H*4); o.rendu.readRenderTargetPixels(photo, 0, 0, L, H, vu);
  o.rendu.setRenderTarget(null); o.scene.background = fond; o.scene.overrideMaterial = ancienne; o.rendu.setClearColor(couleur, alpha); o.rendu.shadowMap.autoUpdate = ombres;
  caches.forEach(x => { x.visible = true; }); photo.dispose(); mPose.dispose();
  const interdit = typeof o.sansHerbe === "function" ? o.sansHerbe : null;                // par exemple : les champs que l'on cultive
  const libre = (i, j) => i>=0 && j>=0 && i<L && j<H && vu[((H-1-j)*L+i)*4+3] === 0 && !(interdit && interdit(x0 + (i+0.5)/L*q.width, z0 + (j+0.5)/H*q.height));        // la photo est à l'envers : la ligne du bas est le sud
  let total = 0;
  for(let j=0;j<H;j++) for(let i=0;i<L;i++){
    const ok = libre(i,j) && libre(i-1,j) && libre(i+1,j) && libre(i,j-1) && libre(i,j+1);     // on laisse une petite marge au bord des chemins
    moitie[(j*L+i)*4] = demi(ok ? 1 : 0); if(ok) total++;
  }
  carte.needsUpdate = true; STYLE.partHerbe = total/(L*H);
}

/* ---------- 4. l'herbe : des touffes de trois brins, seulement autour du joueur, qui bougent avec le vent ---------- */
function faireHerbe(){
  if(herbe){ o.scene.remove(herbe); herbe.geometry.dispose(); herbe.material.dispose(); herbe = null; herbeProg = null; }
  if(herbeLoin){ o.scene.remove(herbeLoin); herbeLoin.geometry.dispose(); herbeLoin.material.dispose(); herbeLoin = null; herbeLoinProg = null; }
  if(!niveau.brins || !carte) return;
  const pos = [], coul = [], norm = [], bas = [0.31, 0.53, 0.19], pointe = [0.64, 0.82, 0.34];
  for(let k=0;k<3;k++){
    const a = k*2.1 + 0.4, cx = Math.cos(a)*0.11, cz = Math.sin(a)*0.11, dx = -Math.sin(a)*0.034, dz = Math.cos(a)*0.034, h = 0.78 + k*0.11;
    pos.push(cx-dx, -0.25, cz-dz,  cx+dx, -0.25, cz+dz,  cx*2.3, h, cz*2.3);
    coul.push(...bas, ...bas, ...pointe); norm.push(0,1,0, 0,1,0, 0,1,0);
  }
  // une couche d'herbe : n touffes dans un rond de rayon R ; trou : rien en dessous de cette distance ; gros : taille des touffes
  const couche = (n, R, trou, gros, proche) => {
  const g = new THREE.InstancedBufferGeometry(), T = R*2, brin = new Float32Array(n*4);
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(norm, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(coul, 3));
  let graine = proche ? 12345 : 24680; const hasard = () => { graine = (graine*1664525 + 1013904223) >>> 0; return graine/4294967296; };     // toujours la même herbe d'une partie à l'autre
  for(let k=0;k<n;k++){ brin[k*4] = hasard()*T; brin[k*4+1] = hasard()*T; brin[k*4+2] = hasard()*6.283; brin[k*4+3] = 0.7 + hasard()*0.75; }
  g.setAttribute("aBrin", new THREE.InstancedBufferAttribute(brin, 4)); g.instanceCount = n;
  const m = new Lambert({ vertexColors: true, side: THREE.DoubleSide });
  m.onBeforeCompile = prog => {
    Object.assign(prog.uniforms, { uCentre: { value: new THREE.Vector2() }, uTuile: { value: T }, uRayon: { value: R }, uTemps: { value: 0 }, uCarte: { value: carte }, uMonde: { value: monde } });
    prog.vertexShader = "attribute vec4 aBrin; uniform vec2 uCentre; uniform float uTuile, uRayon, uTemps; uniform highp sampler2D uCarte; uniform vec4 uMonde;\n" + prog.vertexShader
      .replace("#include <color_vertex>", "#include <color_vertex>\n vColor.xyz *= 0.84 + 0.30 * fract(aBrin.z * 7.31);")
      .replace("#include <begin_vertex>", [
        "vec2 pB = mod(aBrin.xy - uCentre + 0.5 * uTuile, uTuile) - 0.5 * uTuile + uCentre;",          // la touffe se replace toute seule autour du joueur
        "vec4 cB = texture2D(uCarte, (pB - uMonde.xy) * uMonde.zw);",
        "float eB = aBrin.w * step(0.6, cB.r) * (1.0 - smoothstep(uRayon * 0.72, uRayon, distance(pB, uCentre)))" + (trou ? " * smoothstep(" + (trou*0.7).toFixed(2) + ", " + trou.toFixed(2) + ", distance(pB, uCentre))" : "") + " * " + gros.toFixed(2) + ";",
        "float sB = sin(aBrin.z), kB = cos(aBrin.z), vB = max(position.y, 0.0);",
        "vec3 lB = vec3(position.x * kB - position.z * sB, position.y, position.x * sB + position.z * kB);",
        "float oB = sin(uTemps * 1.7 + pB.x * 0.35 + pB.y * 0.27) * 0.11 + sin(uTemps * 3.1 + pB.x * 1.3) * 0.03;",   // le vent
        "lB.x += oB * vB * vB; lB.z += oB * 0.6 * vB * vB;",
        "vec3 transformed = vec3(pB.x + lB.x * eB, cB.g + lB.y * eB * 0.37, pB.y + lB.z * eB);"
      ].join("\n"));
    if(proche) herbeProg = prog; else herbeLoinProg = prog;
  };
  const me = new THREE.Mesh(g, m); me.frustumCulled = false; me.receiveShadow = true; me.layers.set(3); me.name = "herbe";
  o.scene.add(me); return me;
  };
  herbe = couche(niveau.brins, niveau.rayon, 0, 1, true);
  herbeLoin = couche(Math.round(niveau.brins*0.5), niveau.rayon*2.2, niveau.rayon*0.86, 2.3, false);      // plus loin : deux fois moins de touffes, mais plus grosses, pour que le pré ne s'arrête pas net
}
const vVue = new THREE.Vector3();
function majHerbe(){
  if(!herbe || !herbeProg) return;
  const c = o.camera; c.getWorldDirection(vVue);
  let d = niveau.rayon*0.75;                                    // on met l'herbe devant la caméra, là où l'on regarde
  if(vVue.y < -0.05) d = Math.min(d, c.position.y / -vVue.y);
  const l = Math.hypot(vVue.x, vVue.z) || 1;
  herbeProg.uniforms.uCentre.value.set(c.position.x + vVue.x/l*d*Math.min(1, l*1.2), c.position.z + vVue.z/l*d*Math.min(1, l*1.2));
  herbeProg.uniforms.uTemps.value = temps;
  if(herbeLoinProg){ herbeLoinProg.uniforms.uCentre.value.copy(herbeProg.uniforms.uCentre.value); herbeLoinProg.uniforms.uTemps.value = temps; }
}

/* ---------- 5. les contours à l'encre : on cherche les bords des objets, puis on les repasse en noir ---------- */
function faireContours(){
  mNormale = new THREE.MeshNormalMaterial({ side: THREE.DoubleSide });
  scene2 = new THREE.Scene(); camera2 = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ transparent: true, depthTest: false, depthWrite: false,
    uniforms: { tN: { value: null }, tD: { value: null }, uPas: { value: new THREE.Vector2() }, uPres: { value: 0.1 }, uLoin: { value: 300 }, uFin: { value: 115 } },
    vertexShader: "varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }",
    fragmentShader: [
      "precision highp float;",
      "uniform sampler2D tN; uniform highp sampler2D tD; uniform vec2 uPas; uniform float uPres, uLoin, uFin; varying vec2 vUv;",      // highp : sans cela, un téléphone lit la profondeur avec trop peu de précision et trace des lignes noires
      "float prof(vec2 u){ return texture2D(tD, u).x; }",
      "vec3 norm(vec2 u){ return texture2D(tN, u).xyz * 2.0 - 1.0; }",
      "void main(){",
      "  float d = prof(vUv); if(d >= 0.999999) discard;",                                   // le ciel
      "  vec2 a = vec2(uPas.x, 0.0), b = vec2(0.0, uPas.y);",
      "  float lap = abs(prof(vUv - a) + prof(vUv + a) - 2.0 * d) + abs(prof(vUv - b) + prof(vUv + b) - 2.0 * d);",
      "  float bordProf = smoothstep(0.03, 0.08, lap / max(1.0 - d, 1e-6));",              // un objet devant un autre
      "  vec3 n = norm(vUv);",
      "  float pli = max(max(1.0 - dot(n, norm(vUv - a)), 1.0 - dot(n, norm(vUv + a))), max(1.0 - dot(n, norm(vUv - b)), 1.0 - dot(n, norm(vUv + b))));",
      "  float bordPli = smoothstep(0.22, 0.5, pli);",                                       // une arête entre deux faces
      "  float z = uPres * uLoin / (uLoin - d * (uLoin - uPres));",
      "  float trait = max(bordProf, bordPli) * (1.0 - smoothstep(uFin * 0.45, uFin, z));",   // au loin, l'encre s'efface dans la brume
      "  if(trait < 0.02) discard;",
      "  gl_FragColor = vec4(0.07, 0.05, 0.04, trait * 0.9);",
      "}"].join("\n") }));
  quad.frustumCulled = false; scene2.add(quad);
}
function taillerCible(){
  const t = o.rendu.getDrawingBufferSize(new THREE.Vector2()), l = Math.max(2, Math.round(t.x*niveau.contours)), h = Math.max(2, Math.round(t.y*niveau.contours));
  if(cible && cible.width === l && cible.height === h) return;
  if(cible){ cible.dispose(); cibleProf.dispose(); }
  cible = new THREE.WebGLRenderTarget(l, h, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
  cibleProf = cible.depthTexture = new THREE.DepthTexture(l, h); cibleProf.type = THREE.UnsignedIntType;
  quad.material.uniforms.tN.value = cible.texture; quad.material.uniforms.tD.value = cibleProf; quad.material.uniforms.uPas.value.set(1/l, 1/h);
}
// ce qui est transparent ou lumineux (halos, eau, étoiles) ne doit pas recevoir d'encre : on le range à part
let tri = 9;
function trier(dt){
  tri += dt; if(tri < 1.5) return; tri = 0;
  o.scene.traverse(x => {
    if(x === herbe || x === herbeLoin || x.layers.mask !== 1) return;
    if(x.isPoints || x.isLine || x.isSprite){ x.layers.set(3); return; }
    if(!x.isMesh) return;
    const m = Array.isArray(x.material) ? x.material : [x.material];
    if(m.some(y => y && (y.transparent || y.depthWrite === false || y.blending !== THREE.NormalBlending))) x.layers.set(3);
  });
}

/* ---------- 6. dessiner une image ---------- */
const cFond = new THREE.Color();
function dessiner(dt){
  dt = dt > 0 ? Math.min(dt, 0.1) : 0; temps += dt;
  const r = o.rendu, encre = niveau.contours > 0 && quad;
  majHerbe();
  if(encre){
    trier(dt); taillerCible();
    const fond = o.scene.background, alpha = r.getClearAlpha(); r.getClearColor(cFond);
    r.shadowMap.autoUpdate = false; r.shadowMap.needsUpdate = true;          // les ombres ne sont calculées qu'une fois par image
    o.scene.background = null; o.scene.overrideMaterial = mNormale; o.camera.layers.set(0); r.setClearColor(0x8080ff, 1);
    r.setRenderTarget(cible); r.clear(); r.render(o.scene, o.camera);
    r.setRenderTarget(null); o.scene.background = fond; o.scene.overrideMaterial = null; o.camera.layers.enableAll(); r.setClearColor(cFond, alpha);
  } else r.shadowMap.autoUpdate = true;
  r.render(o.scene, o.camera);
  if(encre){
    const u = quad.material.uniforms; u.uPres.value = o.camera.near; u.uLoin.value = o.camera.far;
    const auto = r.autoClear; r.autoClear = false; r.render(scene2, camera2); r.autoClear = auto;
  }
  surveiller();
}

/* ---------- 7. si le jeu saccade, on allège tout seul (seulement en réglage « auto ») ---------- */
let vDebut = 0, vImages = 0, vDernier = 0, vLent = 0;
function surveiller(){
  const t = performance.now();
  if(choix !== "auto" || document.hidden || t - vDernier > 400){ vDebut = t; vImages = 0; vDernier = t; return; }     // onglet caché ou jeu en pause : on recommence la mesure
  vDernier = t; vImages++;
  if(t - vDebut < 3000) return;
  const ips = vImages*1000/(t - vDebut); vDebut = t; vImages = 0; STYLE.images = Math.round(ips);
  vLent = ips < 24 ? vLent+1 : 0;
  if(vLent >= 2){ vLent = 0; const k = ORDRE.indexOf(nom); if(k < ORDRE.length-1) appliquer(ORDRE[k+1]); }
}

function appliquer(n){
  nom = n; niveau = NIVEAUX[n]; STYLE.niveau = n;
  if(!o) return;
  o.rendu.setPixelRatio(Math.min(window.devicePixelRatio || 1, niveau.pixels));
  const t = o.rendu.domElement; o.rendu.setSize(t.clientWidth || window.innerWidth, t.clientHeight || window.innerHeight, false);
  if(niveau.brins && (!carte || carte.image.width !== niveau.carte)) faireCarte();
  faireHerbe();
  if(niveau.contours > 0 && !quad) faireContours();
  if(!(niveau.contours > 0)) o.rendu.shadowMap.autoUpdate = true;
  if(typeof STYLE.surChange === "function") STYLE.surChange(n);
}
STYLE.regler = function(c){        // "auto", "haute", "moyenne" ou "legere"
  choix = (c === "haute" || c === "moyenne" || c === "legere") ? c : "auto"; STYLE.choix = choix; vLent = 0;
  appliquer(choix === "auto" ? (STYLE.appareil === "telephone" ? "moyenne" : "haute") : choix);
};
STYLE.installer = function(objets, c){
  o = objets;
  if(!o.rendu.capabilities.isWebGL2){ NIVEAUX.haute = NIVEAUX.moyenne = NIVEAUX.legere = { brins: 0, rayon: 13, contours: 0, carte: 512, pixels: 2 }; }     // vieux navigateur : les aplats seulement
  o.camera.layers.enableAll();
  const force = /[?&]qualite=(haute|moyenne|legere)/.exec(location.search);      // pour essayer : index.html?qualite=legere
  try { STYLE.regler(force ? force[1] : c); STYLE.pret = true; }
  catch(e){ STYLE.pret = false; STYLE.erreur = String(e); if(herbe) o.scene.remove(herbe); if(herbeLoin) o.scene.remove(herbeLoin); o.rendu.setRenderTarget(null); o.scene.overrideMaterial = null; o.rendu.shadowMap.autoUpdate = true; }
};
STYLE.dessiner = dessiner;
STYLE.refaireCarte = function(){ if(o && STYLE.pret){ faireCarte(); if(herbeProg) herbeProg.uniforms.uCarte.value = carte; if(herbeLoinProg) herbeLoinProg.uniforms.uCarte.value = carte; } };
})();
