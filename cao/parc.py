# Le parc d'attractions de « La ferme de Théo », fait avec Blender (bpy) : les pièces des manèges, que le jeu assemble et fait bouger.
# Lancer : python parc.py [image.png]   → écrit modeles-parc.js
import sys, math, json
import machines as M
from machines import Machine, bpy, bmesh, Vector
PLUS = {"violet": (0.56, 0.31, 0.77), "orange": (0.94, 0.54, 0.14), "or": (0.95, 0.76, 0.2), "blanc": (0.98, 0.98, 0.96), "robe_brune": (0.6, 0.4, 0.24), "crin": (0.25, 0.18, 0.12),
        "eau": (0.25, 0.7, 0.9), "glace_fraise": (0.96, 0.6, 0.7), "glace_vanille": (0.98, 0.93, 0.7), "gaufre": (0.85, 0.62, 0.32), "pierre_parc": (0.8, 0.78, 0.72), "toile": (0.2, 0.22, 0.26)}
for n, c in PLUS.items():
    if n in M.COUL: continue
    M.COUL[n] = c; M.NOMS.append(n); m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes.get("Principled BSDF"); b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = 0.85; M.MATS[n] = m
TEINTES = ["rouge", "jaune", "bleu", "vert", "violet", "orange"]

def cheval(nom, robe):                                   # un cheval de carrousel : il regarde vers z négatif, sa barre dorée le traverse
    m = Machine(nom)
    m.boule(robe, 1, 0, 0, 0.05, 0.27, 0.3, 0.62, fin=2)                                                  # le corps
    m.boule(robe, 1, 0, 0.38, -0.55, 0.15, 0.36, 0.2, fin=2, rx=0.5); m.boule(robe, 1, 0, 0.68, -0.82, 0.14, 0.16, 0.3, fin=2, rx=-0.35)     # l'encolure, la tête
    for s in (-1, 1):
        m.boule(robe, 1, s*0.09, 0.86, -0.68, 0.04, 0.09, 0.04); m.boule("tache", 0.03, s*0.12, 0.72, -0.9)                       # les oreilles, les yeux
        m.barre(robe, 0.1, (s*0.14, -0.15, -0.38), (s*0.14, -0.6, -0.62)); m.barre(robe, 0.09, (s*0.14, -0.6, -0.62), (s*0.14, -0.85, -0.4)); m.boule("or", 0.07, s*0.14, -0.88, -0.38)     # les pattes avant, repliées : il galope
        m.barre(robe, 0.11, (s*0.14, -0.15, 0.48), (s*0.14, -0.62, 0.72)); m.barre(robe, 0.09, (s*0.14, -0.62, 0.72), (s*0.14, -0.9, 0.95)); m.boule("or", 0.07, s*0.14, -0.93, 0.98)
    for k in range(5): m.boule("crin", 0.09, 0, 0.72 - k*0.11, -0.52 + k*0.06, 0.5, 1, 1)                                         # la crinière
    m.barre("crin", 0.1, (0, 0.18, 0.62), (0, -0.25, 0.95)); m.boule("crin", 0.1, 0, -0.32, 0.98, 0.7, 1.4, 0.7)                   # la queue
    m.boite("rouge", 0.58, 0.07, 0.62, 0, 0.3, 0.08); m.boite("or", 0.6, 0.05, 0.1, 0, 0.3, -0.25); m.boite("or", 0.6, 0.05, 0.1, 0, 0.3, 0.4)     # la selle
    m.boule("rouge", 0.14, 0, 0.36, 0.38, 1.6, 0.7, 0.6); m.boite("bleu", 0.3, 0.035, 0.035, 0, 0.62, -1.06); m.barre("bleu", 0.03, (0.15, 0.62, -1.06), (0.2, 0.4, -0.5)); m.barre("bleu", 0.03, (-0.15, 0.62, -1.06), (-0.2, 0.4, -0.5))
    m.cyl("or", 0.045, 3.0, 0, 0.9, -0.18, axe="y", cotes=6)
    return m
def carrousel():                                         # tout ce qui tourne, sauf les chevaux : le plateau, le mât, le chapiteau rayé
    m = Machine("carrousel")
    m.cyl("rouge", 5.2, 0.4, 0, 0.2, 0, axe="y", cotes=20); m.cyl("or", 5.3, 0.1, 0, 0.42, 0, axe="y", cotes=20); m.cyl("creme", 4.9, 0.06, 0, 0.47, 0, axe="y", cotes=20)
    m.cyl("creme", 0.7, 4.3, 0, 2.6, 0, axe="y", cotes=10)
    for k in range(5): m.cyl("rouge" if k % 2 else "or", 0.76, 0.22, 0, 1.0 + k*0.85, 0, axe="y", cotes=10)
    N = 16
    for k in range(N):                                                                                       # le chapiteau : des quartiers rouges et crème
        a0, a1 = 2*math.pi*k/N, 2*math.pi*(k+1)/N; c = "rouge" if k % 2 else "creme"
        P = [m.bm.verts.new((0, 6.9, 0)), m.bm.verts.new((math.cos(a0)*5.7, 4.9, math.sin(a0)*5.7)), m.bm.verts.new((math.cos(a1)*5.7, 4.9, math.sin(a1)*5.7))]
        Q = [m.bm.verts.new((math.cos(a0)*5.7, 4.25, math.sin(a0)*5.7)), m.bm.verts.new((math.cos(a1)*5.7, 4.25, math.sin(a1)*5.7))]
        m.bm.faces.new((P[0], P[2], P[1])); m.bm.faces.new((P[1], P[2], Q[1], Q[0])); m._pose(P + Q, "rouge" if k % 2 == 0 else "creme", M.Matrix.Identity(4))
        am = (a0 + a1)/2; m.boule("or", 0.16, math.cos(a0)*5.75, 4.2, math.sin(a0)*5.75); m.boule("phare", 0.11, math.cos(am)*5.74, 4.6, math.sin(am)*5.74)
    m.cyl("creme", 5.6, 0.12, 0, 4.86, 0, axe="y", cotes=16); m.boule("or", 0.42, 0, 7.15, 0); m.cyl("or", 0.05, 0.9, 0, 7.8, 0, axe="y", cotes=5); m.boite("rouge", 0.5, 0.3, 0.03, 0.27, 8.0, 0)
    return m
def nacelle(nom, teinte):                                # une nacelle de grande roue : elle pend sous son axe (y = 0), le plancher est à y = -1,95
    m = Machine(nom)
    m.profil(teinte, [(-0.95, -2.0), (-1.05, -1.15), (-0.95, -1.05), (0.95, -1.05), (1.05, -1.15), (0.95, -2.0)], -0.85, 0.85)
    m.boite("creme", 1.5, 0.5, 1.7, 0, -1.28, 0); m.boite("toile", 1.4, 0.06, 1.6, 0, -1.9, 0)                # le creux, où l'on s'assoit
    for z in (-0.6, 0.6): m.boite("or", 1.4, 0.1, 0.42, 0, -1.5, z)
    for x in (-0.8, 0.8):
        for z in (-0.9, 0.9): m.boite("acier_clair", 0.07, 1.0, 0.07, x, -0.6, z)
    m.cyl(teinte, 1.5, 0.6, 0, -0.05, 0, axe="y", cotes=10, r2=0.1); m.cyl("creme", 1.55, 0.1, 0, -0.38, 0, axe="y", cotes=10); m.boule("or", 0.16, 0, 0.3, 0)     # le toit en parasol
    return m
def wagon(nom, teinte):                                  # un wagon de montagnes russes : il roule vers z négatif, posé sur le rail (y = 0)
    m = Machine(nom)
    m.profil(teinte, [(-1.05, 0.25), (-0.95, 0.75), (-0.45, 1.0), (-0.3, 0.6), (0.75, 0.6), (0.85, 1.25), (0.95, 1.25), (0.95, 0.25)], -0.6, 0.6)
    m.boite("toile", 1.0, 0.12, 0.9, 0, 0.62, 0.25); m.boite("or", 1.24, 0.1, 1.9, 0, 0.3, -0.05); m.boite("acier_clair", 1.1, 0.06, 0.06, 0, 1.0, -0.25)       # le siège, la barre qu'on tient
    for s in (-1, 1):
        m.barre("acier_clair", 0.05, (s*0.52, 0.7, -0.25), (s*0.52, 1.0, -0.25)); m.boule("phare", 0.1, s*0.3, 0.6, -1.06)
        for z in (-0.6, 0.6): m.cyl("noir", 0.17, 0.12, s*0.66, 0.12, z, cotes=8)
    return m
def portail():                                           # l'entrée : deux tours rayées et une arche ; le nom est posé dessus par le jeu
    m = Machine("portail")
    for s in (-1, 1):
        for k in range(5): m.cyl("rouge" if k % 2 else "creme", 0.55, 1.0, s*3.6, 0.5 + k, 0, axe="y", cotes=8)
        m.cyl("bleu", 0.85, 1.3, s*3.6, 5.65, 0, axe="y", cotes=8, r2=0.02); m.boule("or", 0.16, s*3.6, 6.4, 0); m.cyl("or", 0.62, 0.14, s*3.6, 5.0, 0, axe="y", cotes=8)
    m.boite("jaune", 7.8, 2.4, 0.4, 0, 5.2, 0); m.boite("rouge", 8.0, 0.2, 0.5, 0, 6.45, 0); m.boite("rouge", 8.0, 0.2, 0.5, 0, 3.95, 0)
    for k in range(9): m.boule("phare", 0.13, -3.2 + k*0.8, 6.62, 0)
    return m
def stand_glaces():                                      # le marchand de glaces, avec son grand cornet sur le toit
    m = Machine("stand_glaces")
    m.boite("creme", 3.2, 1.1, 2.2, 0, 0.55, 0); m.boite("rose", 3.3, 0.12, 2.3, 0, 1.14, 0)
    for x in (-1.5, 1.5):
        for z in (-1.0, 1.0): m.boite("blanc", 0.12, 1.5, 0.12, x, 1.9, z)
    for k in range(8): m.boite("rose" if k % 2 else "blanc", 0.42, 0.1, 2.9, -1.47 + k*0.42, 2.72, 0.1, rx=0.14)        # le store rayé
    m.boite("blanc", 3.4, 0.3, 0.06, 0, 2.52, 1.52)
    m.cyl("gaufre", 0.5, 1.5, 0, 3.6, 0, axe="y", cotes=8, r2=0.03, rx=math.pi); m.boule("glace_fraise", 0.6, 0, 4.6, 0, 1, 0.9, 1, fin=2); m.boule("glace_vanille", 0.5, 0, 5.3, 0, 1, 0.9, 1, fin=2); m.boule("rouge", 0.16, 0, 5.85, 0)
    for k, c in enumerate(("glace_fraise", "glace_vanille", "gaufre")): m.cyl(c, 0.2, 0.3, -0.9 + k*0.9, 1.3, 0.5, axe="y", cotes=8)
    return m
def chaises_mat():                                       # les chaises volantes : le socle et le mât, qui ne bougent pas
    m = Machine("chaises_mat")
    m.cyl("bleu", 3.2, 0.5, 0, 0.25, 0, axe="y", cotes=12); m.cyl("or", 3.3, 0.1, 0, 0.52, 0, axe="y", cotes=12)
    for k in range(7): m.cyl("rouge" if k % 2 else "creme", 0.6, 1.0, 0, 1.0 + k, 0, axe="y", cotes=8)
    return m
def chaises_haut():                                      # la couronne qui tourne, au sommet (y = 0 à sa base)
    m = Machine("chaises_haut")
    m.cyl("rouge", 5.2, 0.5, 0, 0.25, 0, axe="y", cotes=12); m.cyl("or", 5.3, 0.14, 0, 0.0, 0, axe="y", cotes=12)
    N = 12
    for k in range(N):
        a0, a1 = 2*math.pi*k/N, 2*math.pi*(k+1)/N
        P = [m.bm.verts.new((0, 2.6, 0)), m.bm.verts.new((math.cos(a0)*5.2, 0.5, math.sin(a0)*5.2)), m.bm.verts.new((math.cos(a1)*5.2, 0.5, math.sin(a1)*5.2))]
        m.bm.faces.new((P[0], P[2], P[1])); m._pose(P, "jaune" if k % 2 else "bleu", M.Matrix.Identity(4))
        m.boule("phare", 0.14, math.cos(a0)*5.3, 0.25, math.sin(a0)*5.3)
    m.boule("or", 0.4, 0, 2.8, 0)
    return m
def chaise_volante(nom="chaise_volante", teinte="rouge"):     # une chaise : elle pend sous son attache (y = 0), l'assise est à y = -3,6, le dossier du côté z positif
    m = Machine(nom)
    for s in (-1, 1):
        m.barre("acier_clair", 0.04, (s*0.35, 0, 0), (s*0.52, -3.1, 0.4)); m.barre("acier_clair", 0.04, (s*0.35, 0, 0), (s*0.52, -3.5, -0.4))
        m.boite(teinte, 0.08, 0.34, 0.9, s*0.52, -3.42, 0); m.boite("acier_clair", 0.06, 0.06, 0.9, s*0.52, -3.2, 0)                 # les accoudoirs
    m.boite(teinte, 1.05, 0.1, 0.9, 0, -3.62, 0); m.boite(teinte, 1.05, 0.95, 0.1, 0, -3.15, 0.42, rx=0.12); m.boite("or", 1.07, 0.1, 0.12, 0, -2.68, 0.48)      # l'assise, le dossier
    m.boite("acier_clair", 1.1, 0.05, 0.05, 0, -3.25, -0.45)                                                                         # la barre de sécurité
    return m
def anneau(m, mat, pts, x0, x1):                         # une coupe en travers du bateau (dans le plan y, z), reliée à la suivante
    return [m.bm.verts.new((x0, y, z)) for z, y in pts]
def bateau_portique():                                   # le bateau pirate : le portique, avec l'axe à 9 m de haut
    m = Machine("bateau_portique")
    for s in (-1, 1):
        for c in (-1, 1): m.barre("bleu", 0.38, (c*4.2, 0, s*2.6), (0, 9.0, s*2.3)); m.boite("acier", 1.2, 0.3, 1.2, c*4.2, 0.15, s*2.6)
        m.boule("or", 0.45, 0, 9.0, s*2.45)
    m.cyl("acier", 0.26, 5.2, 0, 9.0, 0, axe="z", cotes=8)
    m.boite("bois", 12, 0.3, 3.2, 0, 0.9, 4.6); m.boite("bois_fonce", 12, 0.12, 0.12, 0, 2.0, 6.1)       # le quai d'embarquement et sa rambarde
    for x in (-5.8, -2.9, 0, 2.9, 5.8): m.boite("bois_fonce", 0.14, 1.0, 0.14, x, 1.5, 6.1); m.boite("bois_fonce", 0.3, 0.9, 0.3, x, 0.45, 4.6)
    return m
def bateau_coque():                                      # la coque, qui se balance : elle pend sous l'axe (y = 0). L'avant est vers x négatif.
    m = Machine("bateau_coque")
    for s in (-1, 1): m.barre("acier", 0.24, (0, 0, s*1.15), (0, -5.8, s*1.15))
    # la coque : des coupes en travers, de la proue à la poupe (x, demi-largeur, hauteur du bord, hauteur de la quille)
    C = [(-6.6, 0.06, -5.0, -5.3), (-5.6, 0.75, -5.45, -6.6), (-4.0, 1.3, -5.75, -7.3), (-2.0, 1.55, -5.9, -7.6), (0, 1.6, -5.95, -7.7), (2.0, 1.55, -5.9, -7.6), (4.0, 1.3, -5.75, -7.3), (5.6, 0.8, -5.4, -6.6), (6.5, 0.1, -4.9, -5.3)]
    A = []
    for x, l, bord, quille in C:
        r = []
        for k in range(9):
            a = math.pi*k/8; r.append(m.bm.verts.new((x, bord + (quille - bord)*math.sin(a)**0.8, -l*math.cos(a))))
        A.append(r)
    for i in range(len(A) - 1):
        for k in range(8): m.bm.faces.new((A[i][k], A[i+1][k], A[i+1][k+1], A[i][k+1]))
    m._pose([v for r in A for v in r], "bois_fonce", M.Matrix.Identity(4))
    for i in range(len(C) - 1):                                                                             # le pont, le bord rouge et le liseré doré
        (x0, l0, b0, q0), (x1, l1, b1, q1) = C[i], C[i+1]
        P = [m.bm.verts.new((x0, b0 - 0.55, -l0*0.93)), m.bm.verts.new((x0, b0 - 0.55, l0*0.93)), m.bm.verts.new((x1, b1 - 0.55, l1*0.93)), m.bm.verts.new((x1, b1 - 0.55, -l1*0.93))]
        m.bm.faces.new(P); m._pose(P, "bois", M.Matrix.Identity(4))
        for s in (-1, 1):
            m.barre("rouge", 0.2, (x0, b0 + 0.05, s*l0), (x1, b1 + 0.05, s*l1), large=0.16); m.barre("or", 0.08, (x0, b0 - 0.2, s*(l0 + 0.03)), (x1, b1 - 0.2, s*(l1 + 0.03)), large=0.06)
    for x in (-3.6, -1.8, 1.8, 3.6): m.boite("rouge", 0.55, 0.42, 2.5, x, -6.28, 0); m.boite("or", 0.6, 0.06, 2.55, x, -6.05, 0)       # les bancs
    for s in (-1, 1):
        for k, x in enumerate((-3.8, -2.3, -0.8, 0.8, 2.3, 3.8)): m.cyl(("jaune", "bleu", "blanc")[k % 3], 0.34, 0.08, x, -6.45, s*(1.52 if abs(x) < 3 else 1.36), axe="z", cotes=8)      # les boucliers
    m.barre("bois_fonce", 0.34, (-6.3, -5.3, 0), (-7.5, -3.5, 0)); m.boule("or", 0.55, -7.75, -3.2, 0, 1.3, 1, 0.85, fin=2)                                                                    # la figure de proue
    for s in (-1, 1): m.boule("blanc", 0.12, -8.05, -3.05, s*0.3); m.boule("tache", 0.06, -8.14, -3.05, s*0.31); m.cyl("or", 0.1, 0.5, -7.5, -2.75, s*0.3, axe="y", cotes=5, r2=0.01)
    m.cyl("rouge", 0.2, 0.5, -8.35, -3.35, 0, axe="x", cotes=6, r2=0.02)
    m.barre("bois_fonce", 0.26, (6.2, -5.3, 0), (6.9, -2.6, 0)); m.boite("toile", 0.06, 1.3, 1.9, 7.0, -1.9, 0.95); m.boule("blanc", 0.3, 7.06, -1.85, 0.95, 0.25, 1, 1)                        # le drapeau noir
    return m
def trampoline():
    m = Machine("trampoline")
    m.cyl("bleu", 2.4, 0.22, 0, 0.75, 0, axe="y", cotes=12); m.cyl("toile", 2.0, 0.24, 0, 0.76, 0, axe="y", cotes=12)
    for k in range(6):
        a = k*math.pi/3; m.barre("acier_clair", 0.1, (math.cos(a)*2.2, 0.7, math.sin(a)*2.2), (math.cos(a)*2.5, 0, math.sin(a)*2.5))
        m.boite("jaune", 0.5, 0.06, 0.5, math.cos(a + 0.52)*2.2, 0.88, math.sin(a + 0.52)*2.2)
    return m
def transat(nom, teinte):                                # un transat et son parasol, au bord de la piscine
    m = Machine(nom)
    m.boite("blanc", 0.9, 0.08, 1.5, 0, 0.36, 0.3); m.boite("blanc", 0.9, 0.08, 0.9, 0, 0.62, -0.75, rx=-0.7); m.boite(teinte, 0.8, 0.06, 1.4, 0, 0.42, 0.3); m.boite(teinte, 0.8, 0.06, 0.8, 0, 0.68, -0.74, rx=-0.7)
    for x in (-0.38, 0.38):
        for z in (-0.3, 0.9): m.boite("blanc", 0.07, 0.34, 0.07, x, 0.17, z)
    m.cyl("acier_clair", 0.05, 2.6, 1.1, 1.3, -0.6, axe="y", cotes=6)
    for k in range(8):
        a0, a1 = 2*math.pi*k/8, 2*math.pi*(k+1)/8
        P = [m.bm.verts.new((1.1, 2.9, -0.6)), m.bm.verts.new((1.1 + math.cos(a0)*1.6, 2.35, -0.6 + math.sin(a0)*1.6)), m.bm.verts.new((1.1 + math.cos(a1)*1.6, 2.35, -0.6 + math.sin(a1)*1.6))]
        m.bm.faces.new((P[0], P[2], P[1])); m._pose(P, teinte if k % 2 else "blanc", M.Matrix.Identity(4))
    return m

# ----- le grand toboggan de la piscine : une tour avec son escalier, et une gouttière jaune et orange qui descend en spirale jusque dans l'eau -----
def chemin_toboggan():                                   # la ligne que suit le fermier : le milieu de la gouttière (repère : le pied de la tour)
    P = [Vector((0.9, 11.05, 0.8)), Vector((1.7, 11.03, 0.8)), Vector((2.5, 11.0, 0.8)), Vector((3.2, 10.95, 0.8))]
    N = 150; R = 5.2
    for k in range(N + 1):
        t = k/N; a = -math.pi/2 + t*5*math.pi; P.append(Vector((3.8 + math.cos(a)*R, 10.9 - 8.3*t, 6.0 + math.sin(a)*R)))
    A, B, C, D = P[-1], Vector((0.6, 2.25, 11.2)), Vector((-3.6, 0.9, 12.3)), Vector((-6.6, 0.5, 13.2))        # la fin : une courbe douce jusque dans l'eau
    for k in range(1, 25):
        t = k/24; u = 1 - t; P.append(A*u**3 + B*3*u*u*t + C*3*u*t*t + D*t**3)
    return P
def toboggan_piscine():
    m = Machine("toboggan_piscine"); P = chemin_toboggan(); n = len(P); RI, RE = 0.85, 0.93; haut = Vector((0, 1, 0))
    def cadre(i):
        T = (P[min(i+1, n-1)] - P[max(i-1, 0)]).normalized(); S = T.cross(haut).normalized(); return S, S.cross(T).normalized()
    def troncon(i0, i1, mat, ouverture):                 # un bout de gouttière : un volume fermé, plus ou moins ouvert vers le haut
        K = 10; angs = [-ouverture + 2*ouverture*j/K for j in range(K + 1)]; ferme = ouverture > 3.1
        ext = []; inte = []
        for i in range(i0, i1 + 1):
            S, Nn = cadre(i)
            ext.append([m.bm.verts.new(P[i] + (S*math.sin(a) - Nn*math.cos(a))*RE) for a in angs]); inte.append([m.bm.verts.new(P[i] + (S*math.sin(a) - Nn*math.cos(a))*RI) for a in angs])
        for r in range(len(ext) - 1):
            for j in range(K):
                m.bm.faces.new((ext[r][j], ext[r][j+1], ext[r+1][j+1], ext[r+1][j])); m.bm.faces.new((inte[r][j+1], inte[r][j], inte[r+1][j], inte[r+1][j+1]))
            if not ferme:
                for j in (0, K): m.bm.faces.new((ext[r][j], inte[r][j], inte[r+1][j], ext[r+1][j]) if j == 0 else (inte[r][j], ext[r][j], ext[r+1][j], inte[r+1][j]))
        for r in (0, len(ext) - 1):
            for j in range(K): m.bm.faces.new((ext[r][j], inte[r][j], inte[r][j+1], ext[r][j+1]))
        m._pose([v for l in ext + inte for v in l], mat, M.Matrix.Identity(4))
    PAS = 5; k = 0
    for i0 in range(0, n - 1, PAS):
        i1 = min(n - 1, i0 + PAS); troncon(i0, i1, "jaune" if k % 2 == 0 else "orange", 3.1416 if i0 < 20 else (2.5 if i0 < 30 else 1.95)); k += 1      # le départ est un tube fermé
    eau = []                                                # l'eau qui coule au fond
    for i in range(0, n):
        S, Nn = cadre(i); eau.append([m.bm.verts.new(P[i] + (S*math.sin(a) - Nn*math.cos(a))*(RI - 0.04)) for a in (-0.6, -0.2, 0.2, 0.6)])
    for r in range(n - 1):
        for j in range(3): m.bm.faces.new((eau[r][j+1], eau[r][j], eau[r+1][j], eau[r+1][j+1]))
    m._pose([v for l in eau for v in l], "eau", M.Matrix.Identity(4))
    # le mât du milieu et ses bras, les poteaux de la fin
    m.cyl("bleu", 0.38, 11.6, 3.8, 5.8, 6.0, axe="y", cotes=10); m.boule("or", 0.5, 3.8, 11.8, 6.0); m.cyl("pierre_parc", 0.9, 0.3, 3.8, 0.15, 6.0, axe="y", cotes=10)
    for i in range(12, n - 26, 15):
        q = P[i]; m.barre("bleu", 0.14, (3.8, q.y - 1.25, 6.0), (q.x, q.y - 0.98, q.z)); m.boite("bleu", 0.5, 0.12, 0.5, q.x, q.y - 0.98, q.z)
    for i in (n - 20, n - 11):
        q = P[i]; m.boite("bleu", 0.22, q.y - 0.9, 0.22, q.x, (q.y - 0.9)/2, q.z); m.boite("bleu", 1.5, 0.14, 0.3, q.x, q.y - 0.95, q.z)
    # la tour : quatre poteaux, des croisillons, la plate-forme, les garde-corps, le toit
    H = 10.6
    for sx in (-1.6, 1.6):
        for sz in (-1.6, 1.6): m.boite("bleu", 0.3, H + 2.7, 0.3, sx, (H + 2.7)/2, sz)
    for y0 in (0.4, 3.8, 7.2):
        for sx in (-1.6, 1.6): m.barre("acier_clair", 0.1, (sx, y0, -1.6), (sx, y0 + 3.2, 1.6)); m.barre("acier_clair", 0.1, (sx, y0 + 3.2, -1.6), (sx, y0, 1.6))
        m.barre("acier_clair", 0.1, (-1.6, y0, 1.6), (1.6, y0 + 3.2, 1.6)); m.barre("acier_clair", 0.1, (-1.6, y0 + 3.2, 1.6), (1.6, y0, 1.6))
    m.boite("bois", 3.7, 0.3, 3.7, 0, H - 0.15, 0)
    for y in (H + 0.55, H + 1.1):
        m.boite("blanc", 3.5, 0.1, 0.1, 0, y, 1.6); m.boite("blanc", 0.1, 0.1, 3.5, -1.6, y, 0); m.boite("blanc", 0.1, 0.1, 1.5, 1.6, y, -0.9); m.boite("blanc", 1.9, 0.1, 0.1, 0.65, y, -1.6)
    m.cyl("rouge", 3.0, 2.0, 0, H + 3.7, 0, axe="y", cotes=4, r2=0.06, ry=math.pi/4); m.boule("or", 0.26, 0, H + 4.85, 0); m.cyl("or", 0.04, 1.2, 0, H + 5.5, 0, axe="y", cotes=5); m.boite("rouge", 0.7, 0.4, 0.03, 0.37, H + 5.85, 0)
    m.boite("bleu", 3.5, 0.2, 0.2, 0, H + 2.65, 1.6); m.boite("bleu", 3.5, 0.2, 0.2, 0, H + 2.65, -1.6); m.boite("bleu", 0.2, 0.2, 3.5, 1.6, H + 2.65, 0); m.boite("bleu", 0.2, 0.2, 3.5, -1.6, H + 2.65, 0)
    # l'escalier en zigzag, côté nord : quatre volées, de vraies marches, des paliers, une rampe
    V = 4; dh = H/V
    for v in range(V):
        s = 1 if v % 2 == 0 else -1; y0 = v*dh; zc = -2.15 if v % 2 == 0 else -3.05
        for k in range(9):
            t = (k + 0.5)/9; m.boite("bois", 0.3, 0.07, 0.8, -s*1.35 + s*2.7*t, y0 + dh*(k + 1)/9.6, zc)
        for dz in (-0.4, 0.4): m.barre("acier", 0.1, (-s*1.5, y0 + 0.05, zc + dz), (s*1.5, y0 + dh - 0.05, zc + dz))
        m.barre("blanc", 0.07, (-s*1.5, y0 + 1.0, zc - 0.42 if v % 2 else zc + 0.42), (s*1.5, y0 + dh + 0.95, zc - 0.42 if v % 2 else zc + 0.42))
        m.boite("bois", 0.9, 0.1, 1.8, s*1.95, y0 + dh, -2.6)                                             # le palier, au bout de la volée
        m.boite("bleu", 0.14, y0 + dh, 0.14, s*2.3, (y0 + dh)/2, -3.4); m.boite("bleu", 0.14, y0 + dh, 0.14, s*2.3, (y0 + dh)/2, -1.8)
    m.boite("bois", 1.0, 0.1, 1.0, -1.95 + 0.5, H - 0.05, -2.15)
    return m
PIECES = [cheval("cheval_blanc", "blanc"), cheval("cheval_brun", "robe_brune"), carrousel()] + [nacelle("nacelle_" + t, t) for t in TEINTES] + [wagon("wagon_" + t, t) for t in TEINTES[:4]] \
       + [portail(), stand_glaces(), chaises_mat(), chaises_haut(), chaise_volante(), chaise_volante("chaise_volante_bleu", "bleu"), bateau_portique(), bateau_coque(), trampoline()] + [transat("transat_" + t, t) for t in ("rouge", "bleu", "vert")] + [toboggan_piscine()]
if __name__ == "__main__":
    sortie = {}; OU = {"cheval_blanc": (-9, 1.0, 6), "cheval_brun": (-7.4, 1.0, 6), "carrousel": (-8, 0, 0), "nacelle_rouge": (-1.5, 2.0, 6.5), "nacelle_bleu": (1, 2.0, 6.5), "wagon_jaune": (3.5, 0, 7), "wagon_vert": (5.6, 0, 7),
                       "portail": (0, 0, 13), "stand_glaces": (9, 0, 11), "chaises_mat": (3, 0, -1), "chaises_haut": (3, 7.5, -1), "bateau_portique": (16, 0, -2), "bateau_coque": (16, 9.0, -2), "trampoline": (10, 0, 6), "transat_bleu": (14.5, 0, 9)}
    for m in PIECES:
        vu = m.nom in OU; x, y, z = OU.get(m.nom, (200, 0, 200)); obs = m.objets(x, z)
        for o in obs: o.location.z = y; o.hide_render = not vu
        pieces = []; total = 0
        for p in m.pieces:
            me = p["me"]; P = []; C = []; o = p["o"]
            for f in me.polygons:
                for i in f.vertices: v = me.vertices[i].co; P += [round(v.x - o[0], 3), round(v.z - o[1], 3), round(-v.y - o[2], 3)]
                C.append(f.material_index)
            total += len(C); pieces.append({"n": p["n"], "o": [round(q, 3) for q in o], "r": p["r"], "t": p["t"], "p": P, "c": C})
        sortie[m.nom] = pieces; print(m.nom, total, "triangles")
    # dans l'image : dix chaises autour de la couronne
    for k in range(10):
        a = k*math.pi/5; c = chaise_volante("c", "bleu" if k % 2 else "rouge"); obs = c.objets(3 + math.cos(a)*4.4, -1 + math.sin(a)*4.4)
        for o in obs: o.location.z = 7.55
    open("modeles-parc.js", "w").write("// Le parc d'attractions, fait avec Blender par cao/parc.py — ne pas modifier à la main\nwindow.MODELES_PARC = " + json.dumps({"couleurs": [[round(x, 3) for x in M.COUL[n]] for n in M.NOMS], "machines": sortie, "chemins": {"toboggan_piscine": [[round(c, 2) for c in q] for q in chemin_toboggan()]}}, separators=(",", ":")) + ";\n")
    if len(sys.argv) > 1:
        sc = bpy.context.scene
        bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=90); me = bpy.data.meshes.new("sol"); bm.to_mesh(me)
        ms = bpy.data.materials.new("sol"); ms.use_nodes = True; ms.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.78, 0.74, 0.6, 1); me.materials.append(ms); sc.collection.objects.link(bpy.data.objects.new("sol", me))
        so = bpy.data.lights.new("soleil", "SUN"); so.energy = 2.3; so.angle = 0.05; o = bpy.data.objects.new("soleil", so); o.rotation_euler = (0.8, 0.1, 0.5); sc.collection.objects.link(o)
        w = bpy.data.worlds.new("ciel"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.62, 0.8, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.55; sc.world = w
        cam = bpy.data.cameras.new("cam"); cam.lens = 38; oc = bpy.data.objects.new("cam", cam); oc.location = (5, -42, 17); sc.collection.objects.link(oc); sc.camera = oc
        d = Vector((4, -3, 4.2)) - oc.location; oc.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 18; sc.cycles.use_denoising = False; sc.render.threads_mode = "FIXED"; sc.render.threads = 2
        sc.render.resolution_x = 1600; sc.render.resolution_y = 800; sc.view_settings.view_transform = "Standard"
        try:
            sc.render.use_freestyle = True; ls = sc.view_layers[0].freestyle_settings.linesets.new("encre"); ls.linestyle.thickness = 1.4; ls.linestyle.color = (0.1, 0.09, 0.07)
            ls.select_silhouette = True; ls.select_border = True; ls.select_crease = True; sc.view_layers[0].freestyle_settings.crease_angle = math.radians(120)
        except Exception: print("pas de trait")
        sc.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True)
