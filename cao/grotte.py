# Les modèles du « Grand Donjon » (le jeu de la grotte de « La ferme de Théo »), faits avec Blender (bpy).
# Lancer : python grotte.py   → écrit modeles-grotte.js
# Les formes sont décrites dans grotte_dessins.py (qui sert aussi à faire les planches de dessins).
import json, math, random
import machines as M
import grotte_dessins as G
from machines import Machine, Vector
D = G.D; PI = math.pi

class DP(D):                                              # un crayon qui range chaque forme dans une pièce mobile, d'après une règle (matière, x, y, z) → nom
    def __init__(s, m, regle, pivots):
        D.__init__(s, m); s.regle = regle; s.pivots = pivots; s.faites = {}
    def vers(s, mat, x, y, z):
        n = s.regle(mat, x, y, z)
        if not n: s.m.suite(); return
        if n not in s.faites: s.m.piece(n, s.pivots[n]); s.faites[n] = s.m.pieces[-1]
        p = s.faites[n]; s.m.bm = p["bm"]; s.m.pivot = Vector(p["o"])
    def boite(s, mat, sx, sy, sz, x, y, z, **k): s.vers(mat, x, y, z); D.boite(s, mat, sx, sy, sz, x, y, z, **k)
    def cyl(s, mat, r, l, x, y, z, axe="y", cotes=10, r2=None, **k): s.vers(mat, x, y, z); D.cyl(s, mat, r, l, x, y, z, axe, cotes, r2, **k)
    def boule(s, mat, r, x, y, z, ex=1, ey=1, ez=1, **k): s.vers(mat, x, y, z); D.boule(s, mat, r, x, y, z, ex, ey, ez, **k)
    def barre(s, mat, sec, a, b): s.vers(mat, (a[0] + b[0])/2, (a[1] + b[1])/2, (a[2] + b[2])/2); D.barre(s, mat, sec, a, b)
    def sous(s, x=0, y=0, z=0, t=1.0): s.m.suite(); return D(s.m, x, y, z, t)

def fait(nom, f, *a, regle=None, pivots=None, **k):
    m = Machine(nom); f(DP(m, regle, pivots) if regle else D(m), *a, **k); m.suite(); return m
FEU = lambda mat, x, y, z: "flamme" if mat in ("flamme", "jaune") else None

# ───────── les cases du sol et des murs
def pave(d, k):
    R = random.Random(k*7 + 1); d.boite("roche_sombre", 1.0, 0.06, 1.0, 0, 0.03, 0)
    parts = [[(0, 0, 0.95, 0.95)], [(-0.245, 0, 0.46, 0.95), (0.245, 0, 0.46, 0.95)], [(0, -0.245, 0.95, 0.46), (0, 0.245, 0.95, 0.46)], [(-0.245, -0.245, 0.46, 0.46), (0.245, -0.245, 0.46, 0.46), (-0.245, 0.245, 0.46, 0.46), (0.245, 0.245, 0.46, 0.46)],
             [(-0.245, 0, 0.46, 0.95), (0.245, -0.245, 0.46, 0.46), (0.245, 0.245, 0.46, 0.46)], [(0, 0, 0.95, 0.95)]][k]
    for dx, dz, sx, sz in parts:
        h = 0.11 + R.random()*0.05; d.boite(R.choice(["dalle", "dalle", "dalle2", "dalle3"]), sx, h, sz, dx, h/2, dz, ry=(R.random() - 0.5)*0.05)
    if k in (0, 4): d.boite("roche_sombre", 0.3, 0.012, 0.025, 0.1, 0.165, -0.1, ry=R.random()*3)
    if k in (1, 3, 5): d.boule(R.choice(["roche", "roche_claire"]), 0.06, R.random()*0.5 - 0.25, 0.17, R.random()*0.5 - 0.25, tour=R.random()*3)
    if k == 5: d.boule("mousse", 0.22, 0.1, 0.16, 0.1, 1.3, 0.2, 1.0, tour=1)
def mur(d, k, haut=2.7):
    R = random.Random(k*13 + 5); d.boite("roche_sombre", 1.02, haut, 1.02, 0, haut/2, 0)
    n = 3 if haut > 1 else 1
    for e in range(n):
        y = (0.5 + e*1.0) if haut > 1 else 0.28; r = 0.6 if haut > 1 else 0.36
        d.boule(R.choice(["roche", "roche", "roche_claire"]), r, (R.random() - 0.5)*0.3, y + (R.random() - 0.5)*0.2, (R.random() - 0.5)*0.3, 1.05 + R.random()*0.2, 0.85 + R.random()*0.3, 1.05 + R.random()*0.2, tour=R.random()*3, rx=R.random()*0.5)
        a = R.random()*6.3; d.boule(R.choice(["roche", "roche_sombre", "roche_claire"]), r*0.6, 0.36*math.cos(a), y + 0.45*(1 if haut > 1 else 0.3), 0.36*math.sin(a), tour=R.random()*3)
    if haut > 1: d.boule(R.choice(["roche", "roche_claire"]), 0.5, (R.random() - 0.5)*0.3, haut + 0.1, (R.random() - 0.5)*0.3, 1.2, 0.7, 1.2, tour=R.random()*3)
    else:
        for q in range(2): a = R.random()*6.3; d.boule(R.choice(["roche", "roche_claire"]), 0.26, 0.3*math.cos(a), 0.42, 0.3*math.sin(a), tour=a)
def eau(d): d.boite("eau_grotte", 1.0, 0.05, 1.0, 0, 0.035, 0); d.boite("eau_claire", 0.34, 0.052, 0.045, -0.1, 0.036, 0.15, ry=0.2); d.boite("eau_claire", 0.22, 0.052, 0.04, 0.2, 0.036, -0.2, ry=0.2)
def bord(d):                                               # les pierres du bord de l'eau, le long du côté z = -0,5
    R = random.Random(3)
    for x in (-0.34, 0, 0.34): d.boule(R.choice(["roche", "roche_claire", "dalle3"]), 0.2, x, 0.13, -0.5, 1.1, 0.7, 0.9, tour=R.random()*3)
def pont(d):
    for k in range(3): d.boite("bois" if k % 2 else "brun", 0.31, 0.07, 0.94, -0.33 + k*0.33, 0.19 + (k % 2)*0.01, 0, ry=(k - 1)*0.03)
    for z in (-0.44, 0.44): d.boite("bois_fonce", 1.0, 0.1, 0.09, 0, 0.14, z)
def rails(d):
    for z in (-0.3, 0.3): d.boite("acier", 1.0, 0.06, 0.06, 0, 0.215, z)
    for x in (-0.25, 0.25): d.boite("bois_fonce", 0.16, 0.05, 0.9, x, 0.175, 0, ry=x*0.2)
def escalier(d):                                           # un trou dans le sol, avec des marches qui descendent vers le fond
    for x, z, sx, sz in ((-0.62, 0, 0.24, 1.48), (0.62, 0, 0.24, 1.48), (0, 0.62, 1.0, 0.24)): d.boite("roche_sombre", sx, 1.5, sz, x, -0.6, z); d.boite("roche_claire", sx + 0.04, 0.14, sz + 0.04, x, 0.2, z)
    d.boite("nuit", 1.0, 0.02, 1.2, 0, -1.3, 0)
    for k in range(6): d.boite("dalle3" if k % 2 else "dalle2", 1.0, 0.16, 0.24, 0, 0.06 - k*0.2, -0.5 + k*0.2); d.boite("roche_sombre", 1.0, 1.2, 0.2, 0, -0.62 - k*0.2, -0.5 + k*0.2)
    for s in (-1, 1): d.boite("roche_claire", 0.26, 0.5, 0.26, s*0.62, 0.45, -0.62); d.cyl("cristal_bleu", 0.1, 0.28, s*0.62, 0.84, -0.62, cotes=6, r2=0.01)
    d.boite("or", 0.4, 0.26, 0.04, 0, 0.42, 0.52); d.cyl("nuit", 0.01, 0.16, 0, 0.42, 0.495, cotes=3, r2=0.1, rx=PI)

def estrade(d):                                            # la sortie de l'étage : une estrade au fond de la salle, une marche, puis l'escalier qui descend sous le mur (le nord est vers z négatif)
    R = random.Random(9)
    for x, z, sx, sz in ((-1.0, 0, 1.0, 2.0), (1.0, 0, 1.0, 2.0), (0, 0.5, 1.0, 1.0)): d.boite("dalle", sx, 0.42, sz, x, 0.21, z); d.boite("roche_claire", sx, 0.08, sz, x, 0.46, z)
    for x in (-0.5, 0.5): d.boite("roche_sombre", 0.02, 0.012, 1.0, x, 0.502, 0.5)
    for x in (-1.0, 1.0): d.boite("roche_sombre", 1.0, 0.012, 0.02, x, 0.502, 0.0)
    d.boite("or", 3.04, 0.07, 0.07, 0, 0.47, 1.0); d.boite("dalle3", 3.0, 0.3, 0.42, 0, 0.17, 1.21); d.boite("roche_claire", 3.04, 0.04, 0.46, 0, 0.32, 1.21)
    for s in (-1, 1):
        d.boite("roche_sombre", 0.06, 1.9, 2.0, s*0.53, -0.96, -1.0); d.boite("roche_sombre", 1.02, 2.9, 1.0, s*1.02, 1.45, -1.5); d.boite("roche_claire", 0.26, 1.5, 0.2, s*0.62, 1.25, -0.98)      # le mur de chaque côté du passage fait partie du modèle : aucun rocher ne dépasse dans l'ouverture
        d.boite("roche_claire", 0.2, 0.55, 0.2, s*1.38, 0.77, 0.86); d.cyl("cristal_bleu", 0.1, 0.3, s*1.38, 1.2, 0.86, cotes=6, r2=0.01)
        for x, y, z, r in ((1.2, 0.95, -1.12, 0.42), (1.15, 2.0, -1.15, 0.45), (1.1, 2.95, -1.4, 0.5), (1.45, 1.45, -1.2, 0.36)): d.boule(R.choice(["roche", "roche_claire", "roche"]), r, s*x, y, z, tour=R.random()*3, rx=R.random())
    d.boite("roche_sombre", 1.02, 0.9, 1.0, 0, 2.45, -1.5); d.boite("roche_claire", 1.5, 0.3, 0.26, 0, 2.12, -0.98); d.boite("or", 0.4, 0.34, 0.3, 0, 2.12, -0.98); d.boule("roche", 0.5, 0, 2.95, -1.5, tour=1)
    d.boite("nuit", 1.0, 0.04, 2.0, 0, -1.9, -1.0); d.boite("nuit", 1.0, 4.0, 0.06, 0, 0.0, -1.97); d.boite("roche_sombre", 1.0, 0.06, 1.0, 0, 1.98, -1.5)
    for k in range(9): d.boite("dalle3" if k % 2 else "dalle2", 1.0, 0.7, 0.2, 0, 0.5 - (k + 1)*0.2 - 0.35, -0.1 - k*0.2)
    for x in (-0.4, -0.2, 0, 0.2, 0.4): d.cyl("acier_clair", 0.035, 1.1, x, 1.05, 0.03, cotes=6); d.cyl("acier_clair", 0.05, 0.12, x, 1.66, 0.03, cotes=5, r2=0.004)
    for y in (0.75, 1.4): d.boite("acier_clair", 0.96, 0.06, 0.05, 0, y, 0.03)
def torche_main(d):                                        # la torche qu'on tient à la main (et qu'on trouve par terre)
    d.barre("bois_fonce", 0.055, (0, 0, 0), (0, 0.5, 0)); d.cyl("acier", 0.07, 0.08, 0, 0.5, 0, cotes=7, r2=0.09); d.boule("flamme", 0.11, 0, 0.64, 0, 1, 1.35, 1, fin=2); d.cyl("flamme", 0.08, 0.2, 0.01, 0.8, 0, cotes=6, r2=0.008); d.boule("jaune", 0.06, 0, 0.63, -0.03, 1, 1.3, 1)
def boule_feu(d):
    d.boule("flamme", 0.2, 0, 0, 0, fin=2); d.boule("jaune", 0.13, 0, 0, -0.08); d.cyl("flamme", 0.14, 0.4, 0, 0, 0.26, axe="z", cotes=6, r2=0.01)
def fleche(d):
    d.barre("bois", 0.035, (0, 0, 0.3), (0, 0, -0.26)); d.boule("metal", 0.05, 0, 0, -0.31, 1, 1, 2.2); d.boite("rouge", 0.13, 0.012, 0.13, 0, 0, 0.27); d.boite("rouge", 0.012, 0.13, 0.13, 0, 0, 0.27)
def arbalete(d):
    d.boite("bois_fonce", 0.07, 0.07, 0.62, 0, 0, 0); d.boite("bois", 0.09, 0.15, 0.1, 0, -0.09, 0.2); d.boite("acier", 0.1, 0.05, 0.06, 0, 0.02, -0.3)
    for s in (-1, 1): d.barre("acier", 0.045, (0, 0, -0.29), (s*0.2, 0, -0.24)); d.barre("acier", 0.04, (s*0.2, 0, -0.24), (s*0.34, 0, -0.1)); d.barre("creme", 0.015, (s*0.34, 0, -0.1), (0, 0.03, 0.06))
    d.barre("bois", 0.03, (0, 0.05, 0.06), (0, 0.05, -0.36)); d.boule("metal", 0.04, 0, 0.05, -0.38, 1, 1, 1.8)

HEROS = dict(regle=lambda mat, x, y, z: ("jambeG" if x < 0 else "jambeD") if (y < 0.45 and abs(x) < 0.25) else "bras" if x > 0.3 else "bouclier" if x < -0.43 else "brasG" if x < -0.3 else None,
             pivots={"jambeG": (-0.11, 0.5, 0), "jambeD": (0.11, 0.5, 0), "bras": (0.25, 0.86, 0), "brasG": (-0.25, 0.86, 0), "bouclier": (-0.25, 0.86, 0)})
CHIEN = dict(regle=lambda mat, x, y, z: "queue" if (z > 0.44 and y > 0.45) else ("patte%d" % ((0 if x < 0 else 1) + (0 if z < 0.1 else 2))) if y < 0.3 else None,
             pivots={"queue": (0, 0.5, 0.45), "patte0": (-0.13, 0.34, -0.18), "patte1": (0.13, 0.34, -0.18), "patte2": (-0.13, 0.34, 0.36), "patte3": (0.13, 0.34, 0.36)})
CHAUVE = dict(regle=lambda mat, x, y, z: ("aileG" if x < 0 else "aileD") if (abs(x) > 0.14 and y > 1.1) else None, pivots={"aileG": (-0.15, 1.38, 0.02), "aileD": (0.15, 1.38, 0.02)})
GOLEM = dict(regle=lambda mat, x, y, z: ("brasG" if x < 0 else "brasD") if abs(x) > 0.55 else None, pivots={"brasG": (-0.6, 1.3, 0), "brasD": (0.6, 1.3, 0)})
SQUEL = dict(regle=lambda mat, x, y, z: ("brasG" if x < 0 else "bras") if abs(x) > 0.26 else ("jambeG" if x < 0 else "jambeD") if y < 0.6 else None,
             pivots={"brasG": (-0.24, 1.07, 0), "bras": (0.24, 1.07, 0), "jambeG": (-0.09, 0.62, 0), "jambeD": (0.09, 0.62, 0)})
CAMERA = dict(regle=lambda mat, x, y, z: ("heliceG" if x < 0 else "heliceD") if (y > 0.215 and abs(x) > 0.2 and mat == "acier_clair") else None, pivots={"heliceG": (-0.34, 0.23, 0), "heliceD": (0.34, 0.23, 0)})
COFFRE = dict(regle=lambda mat, x, y, z: "couvercle" if y > 0.5 else None, pivots={"couvercle": (0, 0.52, 0.3)})
VORACE = dict(regle=lambda mat, x, y, z: "machoire" if (y > 0.5 and mat != "blanc") else None, pivots={"machoire": (0, 0.52, 0.3)})
PICS = dict(regle=lambda mat, x, y, z: "pointes" if mat == "metal" else None, pivots={"pointes": (0, 0, 0)})

MODELES = [fait("pave%d" % k, pave, k) for k in range(6)] + [fait("mur%d" % k, mur, k) for k in range(4)] + [fait("muret%d" % k, mur, k + 7, 0.36) for k in range(3)] + [
    fait("eau", eau), fait("bord", bord), fait("pont", pont), fait("rails", rails), fait("estrade", estrade, regle=lambda mat, x, y, z: "herse" if mat == "acier_clair" else None, pivots={"herse": (0, 0, 0)}), fait("fleche", fleche), fait("arbalete", arbalete), fait("torche_main", torche_main), fait("boule_feu", boule_feu),
    fait("porte", G.porte), fait("torche_mur", G.torche, True, regle=FEU, pivots={"flamme": (0, 1.9, 0)}), fait("torche", G.torche, False, regle=FEU, pivots={"flamme": (0, 1.58, 0)}),
    fait("cristal_bleu", G.cristaux, "cristal_bleu"), fait("cristal_violet", G.cristaux, "cristal_violet"), fait("stalagmite", G.stalagmite), fait("tonneau", G.tonneau), fait("caisse", G.caisse), fait("sac", G.sac),
    fait("champis", G.champignons, "champi"), fait("champis_bleus", G.champignons, "champi_bleu"), fait("ossements", G.ossements), fait("gravats", G.gravats), fait("feu", G.feu_de_camp, regle=FEU, pivots={"flamme": (0, 0.14, 0)}),
    fait("couchage", G.couchage), fait("panneau", G.panneau), fait("projecteur", G.projecteur), fait("ecran", G.ecran), fait("banniere", G.banniere), fait("wagonnet", G.wagonnet), fait("pics", G.pics, **PICS),
    fait("coffre", G.coffre, **COFFRE), fait("piece", G.piece_or), fait("coeur", G.coeur), fait("cle", G.cle), fait("potion", G.potion), fait("gemme", G.gemme, "cristal_bleu"), fait("trophee", G.trophee),
    fait("boite_bronze", G.boite_recompense, "bronze"), fait("boite_argent", G.boite_recompense, "argent"), fait("boite_or", G.boite_recompense, "or"),
    fait("heros", G.heros, **HEROS), fait("chien", G.chien, **CHIEN), fait("taupe", G.taupe), fait("camera", G.camera_volante, **CAMERA),
    fait("gluant", G.gluant), fait("gluant_bleu", G.gluant, "gluant_bleu"), fait("gluant_piquant", G.gluant, "gluant_feu", piquant=True), fait("gluant_roi", G.gluant, "gluant_roi", True),
    fait("squelette", G.squelette, **SQUEL), fait("chauve_souris", G.chauve_souris, **CHAUVE), fait("araignee", G.araignee), fait("champi", G.champi_monstre), fait("vorace", G.coffre, "vorace", **VORACE), fait("golem", G.golem, **GOLEM)]

if __name__ == "__main__":
    sortie = {}; tout = 0
    for m in MODELES:
        m.objets(0, 0); pieces = []; total = 0
        for p in m.pieces:
            me = p["me"]; o = p["o"]; vus = {}; V = []; I = []; C = []
            for f in me.polygons:
                for i in f.vertices:
                    v = me.vertices[i].co; cle = (round(v.x - o[0], 3), round(v.z - o[1], 3), round(-v.y - o[2], 3))
                    if cle not in vus: vus[cle] = len(vus); V += cle
                    I.append(vus[cle])
                C.append(f.material_index)
            if not C: continue
            total += len(C); pieces.append({"n": p["n"], "o": [round(q, 3) for q in o], "v": V, "i": I, "c": C})
        sortie[m.nom] = pieces; tout += total; print(m.nom, total, "triangles", [p["n"] for p in pieces][1:])
    print(tout, "triangles en tout")
    LUEURS = ["cristal_bleu", "cristal_violet", "flamme", "champi_bleu"]
    open("modeles-grotte.js", "w").write("// Les modèles du Grand Donjon, faits avec Blender par cao/grotte.py — ne pas modifier à la main\nwindow.MODELES_GROTTE = " + json.dumps({"couleurs": [[round(x, 3) for x in M.COUL[n]] for n in M.NOMS], "lueurs": [M.NOMS.index(n) for n in LUEURS], "modeles": sortie}, separators=(",", ":")) + ";\n")
