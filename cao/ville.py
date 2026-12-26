# La vie de Théoville, faite avec Blender (bpy) : habitants, école, église, étals, bus, jardins, et les chapeaux des tenues du fermier.
# Lancer : python ville.py   → écrit modeles-ville.js
import sys, math, json
import machines as M
import propositions as P
from machines import Machine, bpy, bmesh, Vector

def habitant(nom, haut="jaune", bas="jean", peau="peau", cheveux="brun", coiffe=None, t=1.0, fille=False, extra=None, bottes="bois_fonce", velo=False):
    m = Machine(nom); k = t
    def corps():
        m.cyl(haut, 0.25*k, 0.62*k, 0, 1.1*k, 0, axe="y", cotes=10, r2=0.3*k); m.cyl(peau, 0.08*k, 0.1*k, 0, 1.44*k, 0, axe="y", cotes=8)             # le buste, le cou
        m.boule(peau, 0.24*k, 0, 1.66*k, 0, 1, 1.05, 1, fin=2)
        for s in (-1, 1): m.boule("tache", 0.03*k, s*0.09*k, 1.7*k, -0.22*k)
        m.boule("rose", 0.045*k, 0, 1.62*k, -0.24*k)
        if cheveux: m.boule(cheveux, 0.255*k, 0, 1.72*k, 0.05*k, 1, 0.95, 1, fin=2)
        if fille: m.barre(cheveux, 0.11*k, (0, 1.62*k, 0.22*k), (0, 1.1*k, 0.27*k)); m.boule("rose_vif", 0.07*k, 0, 1.1*k, 0.27*k)
        if coiffe == "casquette": m.boule(haut, 0.26*k, 0, 1.78*k, 0, 1, 0.6, 1, fin=2); m.boite(haut, 0.3*k, 0.03*k, 0.24*k, 0, 1.8*k, -0.3*k)
        elif coiffe == "kepi": m.cyl("bleu_nuit", 0.23*k, 0.16*k, 0, 1.94*k, 0, axe="y", cotes=12); m.boite("bleu_nuit", 0.3*k, 0.03*k, 0.2*k, 0, 1.87*k, -0.26*k); m.boule("or", 0.04*k, 0, 1.96*k, -0.23*k)
        elif coiffe == "toque": m.cyl("blanc", 0.2*k, 0.26*k, 0, 2.02*k, 0, axe="y", cotes=12); m.boule("blanc", 0.27*k, 0, 2.18*k, 0, 1, 0.6, 1, fin=2)
        if extra == "tablier": m.boite("blanc", 0.44*k, 0.7*k, 0.03*k, 0, 0.98*k, -0.27*k)
        if extra == "ceinture": m.cyl("noir", 0.27*k, 0.07*k, 0, 0.86*k, 0, axe="y", cotes=10); m.boule("or", 0.05*k, 0.1*k, 1.28*k, -0.27*k)
        if extra == "sacoche": m.boite("bois", 0.3*k, 0.26*k, 0.12*k, 0.34*k, 0.86*k, 0.02*k); m.barre("bois", 0.04*k, (0.3*k, 0.98*k, 0), (-0.2*k, 1.4*k, 0))
        if extra == "robe": m.cyl(haut, 0.44*k, 0.5*k, 0, 0.72*k, 0, axe="y", cotes=10, r2=0.26*k)
    corps()
    if velo:                                              # le facteur : assis sur son vélo jaune, tout d'une pièce
        v = P.velo("x"); 
        for s in (-1, 1):
            m.barre(bas, 0.17, (s*0.13, 0.86, 0.1), (s*0.16, 0.5, -0.12)); m.barre(bas, 0.15, (s*0.16, 0.5, -0.12), (s*0.16, 0.2, 0.0)); m.boule(bottes, 0.11, s*0.16, 0.16, -0.05, 1, 0.8, 1.5)
            m.barre(haut, 0.13, (s*0.3, 1.34, 0), (s*0.26, 1.06, -0.4)); m.boule(peau, 0.08, s*0.25, 1.03, -0.42)
        for q in v.pieces:
            for vert in q["bm"].verts: vert.co.z -= 0.0
        m.pieces.append({"n": "velo", "o": [0, 0, 0], "r": 0, "t": 0, "bm": v.pieces[0]["bm"]})
        return m
    for s, cote in ((-1, "g"), (1, "d")):
        m.piece("jambe_" + cote, (s*0.12*k, 0.82*k, 0)); m.cyl(bas, 0.1*k, 0.66*k, s*0.12*k, 0.5*k, 0, axe="y", cotes=8); m.boule(bottes, 0.12*k, s*0.12*k, 0.1*k, -0.04*k, 1, 0.8, 1.5)
        m.piece("bras_" + cote, (s*0.31*k, 1.34*k, 0)); m.barre(haut, 0.13*k, (s*0.31*k, 1.34*k, 0), (s*0.38*k, 0.88*k, -0.03*k)); m.boule(peau, 0.08*k, s*0.385*k, 0.82*k, -0.04*k)
        if extra == "ballon" and s > 0: m.boule("rouge", 0.15*k, s*0.4*k, 0.66*k, -0.12*k, fin=2)
    m.suite(); return m
def chapeau(nom, sorte):                                  # un chapeau du fermier : l'origine est au milieu de la tête
    m = Machine(nom)
    if sorte == "casquette": m.boule("rouge", 0.28, 0, 0.1, 0, 1, 0.62, 1, fin=2); m.boite("rouge", 0.34, 0.03, 0.28, 0, 0.12, -0.33); m.boule("blanc", 0.05, 0, 0.27, 0)
    elif sorte == "capuche": m.boule("cire", 0.33, 0, 0.06, 0.09, 1, 1.02, 1, fin=2); m.boite("cire", 0.54, 0.1, 0.22, 0, 0.24, -0.18)
    elif sorte == "casque": m.boule("orange_casque", 0.31, 0, 0.1, 0, 1, 0.72, 1, fin=2); m.boite("orange_casque", 0.4, 0.03, 0.22, 0, 0.13, -0.31); m.boite("noir", 0.08, 0.16, 0.2, 0.31, 0.0, 0); m.boite("noir", 0.08, 0.16, 0.2, -0.31, 0.0, 0)
    elif sorte == "fete": m.cyl("violet", 0.2, 0.52, 0, 0.44, 0, axe="y", cotes=10, r2=0.01); m.boule("or", 0.06, 0, 0.72, 0); m.cyl("or", 0.21, 0.05, 0, 0.2, 0, axe="y", cotes=10)
    return m

MODELES = [P.ecole(), P.eglise(), P.etal("etal_rouge", "rouge", ["rouge", "jaune", "vert_pomme"]), P.etal("etal_bleu", "bleu", ["orange_casque", "blanc", "violet"]), P.bus(), P.jardin(),
           chapeau("chapeau_casquette", "casquette"), chapeau("chapeau_capuche", "capuche"), chapeau("chapeau_casque", "casque"), chapeau("chapeau_fete", "fete"),
           habitant("passant1", "vert_pomme", "jean", cheveux="blond"), habitant("passant2", "rose_vif", "bleu_nuit", cheveux="brun", extra="robe", peau="peau_brune", fille=True), habitant("passant3", "gris", "brun", cheveux="gris", coiffe="casquette"),
           habitant("passant4", "turquoise", "jean", cheveux="roux", fille=True), habitant("passant5", "rouge", "marine", cheveux="brun", peau="peau_brune", coiffe="casquette"), habitant("passant6", "violet", "gris", cheveux="blond", extra="robe", fille=True),
           habitant("boulanger", "blanc", "blanc", cheveux="brun", coiffe="toque", extra="tablier"), habitant("policier", "marine", "bleu_nuit", cheveux="brun", coiffe="kepi", extra="ceinture"),
           habitant("facteur", "jaune", "marine", cheveux="roux", coiffe="casquette", extra="sacoche", velo=True),
           habitant("enfant1", "rouge", "jean", cheveux="blond", t=0.62, extra="ballon"), habitant("enfant2", "turquoise", "rose_vif", cheveux="brun", t=0.58, fille=True, peau="peau_brune"), habitant("enfant3", "orange_casque", "jean", cheveux="roux", coiffe="casquette", t=0.66)]
if __name__ == "__main__":
    sortie = {}
    for k, m in enumerate(MODELES):
        m.objets(0, 0); pieces = []; total = 0
        for p in m.pieces:
            me = p["me"]; Pp = []; C = []; o = p["o"]
            for f in me.polygons:
                for i in f.vertices: v = me.vertices[i].co; Pp += [round(v.x - o[0], 3), round(v.z - o[1], 3), round(-v.y - o[2], 3)]
                C.append(f.material_index)
            total += len(C); pieces.append({"n": p["n"], "o": [round(q, 3) for q in o], "r": p["r"], "t": p["t"], "p": Pp, "c": C})
        sortie[m.nom] = pieces; print(m.nom, total, "triangles")
    open("modeles-ville.js", "w").write("// La vie de Théoville, faite avec Blender par cao/ville.py — ne pas modifier à la main\nwindow.MODELES_VILLE = " + json.dumps({"couleurs": [[round(x, 3) for x in M.COUL[n]] for n in M.NOMS], "machines": sortie}, separators=(",", ":")) + ";\n")
