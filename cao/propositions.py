# Des dessins pour proposer : tenues du fermier et de la fermière, habitants de la ville, nouveaux bâtiments de Théoville.
# Lancer : python propositions.py dossier   → écrit trois images
import sys, math
import machines as M
import maisons as MA
from machines import Machine, bpy, bmesh, Vector
PLUS = {"peau": (0.96, 0.78, 0.62), "peau_brune": (0.62, 0.42, 0.28), "jean": (0.25, 0.4, 0.62), "paille_chapeau": (0.93, 0.8, 0.42), "cire": (0.98, 0.82, 0.1), "orange_casque": (0.95, 0.5, 0.1), "violet": (0.56, 0.31, 0.77),
        "roux": (0.72, 0.36, 0.14), "brun": (0.32, 0.2, 0.12), "blond": (0.9, 0.74, 0.36), "gris": (0.6, 0.6, 0.62), "rose_vif": (0.92, 0.36, 0.56), "blanc": (0.98, 0.98, 0.96), "bleu_nuit": (0.12, 0.16, 0.36), "marine": (0.16, 0.24, 0.5),
        "vert_pomme": (0.5, 0.75, 0.3), "turquoise": (0.2, 0.7, 0.7), "pierre": (0.72, 0.7, 0.66), "ardoise": (0.3, 0.33, 0.4), "tuile": (0.78, 0.33, 0.2), "mur_ecole": (0.95, 0.86, 0.62), "or": (0.95, 0.76, 0.2), "herbe_jardin": (0.42, 0.7, 0.3), "haie": (0.2, 0.5, 0.24)}
for n, c in PLUS.items():
    if n in M.COUL: continue
    M.COUL[n] = c; M.NOMS.append(n); m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes.get("Principled BSDF"); b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = 0.85; M.MATS[n] = m

def perso(nom, haut="jaune", bas="jean", peau="peau", cheveux="brun", coiffe="paille", t=1.0, fille=False, extra=None, bottes="bois_fonce"):
    m = Machine(nom); k = t
    for s in (-1, 1):
        m.boite(bas, 0.2*k, 0.62*k, 0.24*k, s*0.13*k, 0.5*k, 0); m.boite(bottes, 0.22*k, 0.22*k, 0.34*k, s*0.13*k, 0.11*k, -0.04*k)        # les jambes, les bottes
        m.barre(haut, 0.14*k, (s*0.33*k, 1.3*k, 0), (s*0.42*k, 0.86*k, -0.05*k)); m.boule(peau, 0.085*k, s*0.43*k, 0.8*k, -0.06*k)            # les bras, les mains
    m.boite(haut, 0.56*k, 0.62*k, 0.34*k, 0, 1.08*k, 0)                                                                                           # le buste
    if extra == "salopette":
        m.boite(bas, 0.58*k, 0.3*k, 0.36*k, 0, 0.9*k, 0); m.boite(bas, 0.36*k, 0.3*k, 0.03*k, 0, 1.18*k, -0.18*k)
        for s in (-1, 1): m.boite(bas, 0.07*k, 0.36*k, 0.37*k, s*0.16*k, 1.25*k, 0)
    m.boule(peau, 0.25*k, 0, 1.62*k, 0, 1, 1.05, 1, fin=2)                                                                                        # la tête
    for s in (-1, 1): m.boule("tache", 0.03*k, s*0.09*k, 1.66*k, -0.23*k)
    m.boule("rose", 0.045*k, 0, 1.58*k, -0.25*k)
    if cheveux: m.boule(cheveux, 0.265*k, 0, 1.68*k, 0.05*k, 1, 0.95, 1, fin=2)
    if fille:
        m.barre(cheveux, 0.12*k, (0, 1.6*k, 0.22*k), (0, 1.05*k, 0.28*k)); m.boule("rose_vif", 0.07*k, 0, 1.05*k, 0.28*k)                         # la tresse, son nœud
    if coiffe == "paille": m.cyl("paille_chapeau", 0.46*k, 0.04*k, 0, 1.82*k, 0, axe="y", cotes=14); m.cyl("paille_chapeau", 0.24*k, 0.2*k, 0, 1.92*k, 0, axe="y", cotes=12); m.cyl("rouge" if not fille else "rose_vif", 0.25*k, 0.06*k, 0, 1.86*k, 0, axe="y", cotes=12)
    elif coiffe == "casquette": m.boule(haut, 0.27*k, 0, 1.74*k, 0, 1, 0.6, 1, fin=2); m.boite(haut, 0.3*k, 0.03*k, 0.26*k, 0, 1.76*k, -0.3*k)
    elif coiffe == "casque": m.boule("orange_casque", 0.29*k, 0, 1.74*k, 0, 1, 0.7, 1, fin=2); m.boite("orange_casque", 0.36*k, 0.03*k, 0.2*k, 0, 1.76*k, -0.28*k); m.boite("vitre", 0.34*k, 0.2*k, 0.02*k, 0, 1.62*k, -0.3*k)
    elif coiffe == "capuche": m.boule("cire", 0.3*k, 0, 1.7*k, 0.1*k, 1, 1.02, 1, fin=2); m.boite("cire", 0.5*k, 0.1*k, 0.2*k, 0, 1.86*k, -0.16*k)
    elif coiffe == "kepi": m.cyl("bleu_nuit", 0.24*k, 0.16*k, 0, 1.9*k, 0, axe="y", cotes=12); m.boite("bleu_nuit", 0.3*k, 0.03*k, 0.2*k, 0, 1.83*k, -0.26*k); m.boule("or", 0.04*k, 0, 1.92*k, -0.24*k)
    elif coiffe == "toque": m.cyl("blanc", 0.2*k, 0.26*k, 0, 1.98*k, 0, axe="y", cotes=12); m.boule("blanc", 0.27*k, 0, 2.14*k, 0, 1, 0.6, 1, fin=2)
    elif coiffe == "fete": m.cyl("violet", 0.2*k, 0.5*k, 0, 2.1*k, 0, axe="y", cotes=10, r2=0.01); m.boule("or", 0.06*k, 0, 2.37*k, 0)
    if extra == "tablier": m.boite("blanc", 0.5*k, 0.75*k, 0.03*k, 0, 0.92*k, -0.19*k)
    if extra == "ceinture": m.boite("noir", 0.58*k, 0.07*k, 0.36*k, 0, 0.84*k, 0); m.boule("or", 0.05*k, 0.12*k, 1.25*k, -0.18*k)
    if extra == "sacoche": m.boite("bois", 0.3*k, 0.26*k, 0.12*k, 0.36*k, 0.82*k, 0.02*k); m.barre("bois", 0.04*k, (0.3*k, 0.94*k, 0), (-0.2*k, 1.36*k, 0))
    if extra == "noeud": m.boite("rouge", 0.2*k, 0.09*k, 0.04*k, 0, 1.34*k, -0.18*k)
    if extra == "robe": m.cyl(haut, 0.42*k, 0.5*k, 0, 0.72*k, 0, axe="y", cotes=10, r2=0.28*k)
    if extra == "ballon": m.boule("rouge", 0.16*k, 0.45*k, 0.2*k, -0.3*k, fin=2)
    return m
def velo(nom):
    m = Machine(nom)
    for z in (-0.55, 0.55): m.cyl("noir", 0.34, 0.05, 0, 0.34, z, cotes=14); m.cyl("acier_clair", 0.28, 0.06, 0, 0.34, z, cotes=10)
    m.barre("jaune", 0.05, (0, 0.34, 0.55), (0, 0.8, 0.15)); m.barre("jaune", 0.05, (0, 0.8, 0.15), (0, 0.85, -0.4)); m.barre("jaune", 0.05, (0, 0.34, -0.55), (0, 1.0, -0.42)); m.barre("jaune", 0.05, (0, 0.34, 0), (0, 0.8, 0.15)); m.barre("jaune", 0.05, (0, 0.34, 0), (0, 0.85, -0.4))
    m.boite("noir", 0.14, 0.05, 0.26, 0, 0.9, 0.2); m.boite("acier", 0.5, 0.04, 0.04, 0, 1.02, -0.42); m.boite("jaune", 0.36, 0.26, 0.3, 0, 0.8, 0.62)
    return m
def etal(nom, toile, fruits):
    m = Machine(nom)
    m.boite("bois", 2.4, 0.1, 1.1, 0, 0.9, 0)
    for x in (-1.1, 1.1):
        for z in (-0.5, 0.5): m.boite("bois_fonce", 0.08, 2.3 if z > 0 else 2.0, 0.08, x, 1.15 if z > 0 else 1.0, z)
    for k in range(6): m.boite(toile if k % 2 else "blanc", 0.42, 0.04, 1.5, -1.05 + k*0.42, 2.22, -0.1, rx=0.22)
    for k in range(3): m.boite("bois_fonce", 0.6, 0.14, 0.5, -0.75 + k*0.75, 1.02, -0.1)
    for k in range(3):
        for j in range(5): m.boule(fruits[k], 0.09, -0.95 + k*0.75 + (j % 3)*0.18, 1.14, -0.2 + (j // 3)*0.2)
    return m
def ecole():
    m = Machine("ecole")
    m.boite("pierre", 12.4, 0.4, 7.4, 0, 0.2, 0); m.boite("mur_ecole", 12, 3.4, 7, 0, 2.1, 0)
    MA_toit(m, 12.6, 7.6, 3.8, 2.0, "tuile"); m.boite("porte", 1.4, 2.2, 0.1, 0, 1.5, -3.52); m.boite("blanc", 3.2, 0.7, 0.1, 0, 3.3, -3.54)
    for x in (-4.4, -2.6, 2.6, 4.4): m.boite("blanc", 1.3, 1.5, 0.08, x, 2.2, -3.52); m.boite("vitre", 1.1, 1.3, 0.1, x, 2.2, -3.54)
    m.boite("mur_ecole", 1.4, 2.2, 1.4, 0, 6.2, -2.4); m.cyl("tuile", 1.2, 1.2, 0, 7.9, -2.4, axe="y", cotes=4, r2=0.05, ry=0.785); m.boule("or", 0.3, 0, 6.4, -3.15, 1, 1, 0.3)       # le clocheton, sa cloche
    m.cyl("acier_clair", 0.05, 4.5, 4.8, 2.6, -5.5, axe="y", cotes=6); m.boite("rouge", 0.9, 0.55, 0.03, 5.25, 4.5, -5.5)                                                  # le mât du drapeau
    return m
def MA_toit(m, l, p, y, h, mat):                          # un toit à deux pentes, le faîte selon x
    A = [(-l/2, y, -p/2), (l/2, y, -p/2), (l/2, y, p/2), (-l/2, y, p/2), (-l/2, y + h, 0), (l/2, y + h, 0)]
    V = [m.bm.verts.new(q) for q in A]
    for f in ((0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)): m.bm.faces.new([V[i] for i in f])
    m._pose(V, mat, M.Matrix.Identity(4))
def eglise():
    m = Machine("eglise")
    m.boite("pierre", 7, 5, 12, 0, 2.5, 1.5); MA_toit2(m, 7.4, 12.4, 5, 3.2, 1.5, "ardoise")
    m.boite("pierre", 3.6, 11, 3.6, 0, 5.5, -5.4); m.cyl("ardoise", 2.7, 5.5, 0, 13.7, -5.4, axe="y", cotes=4, r2=0.05, ry=0.785); m.boite("or", 0.1, 1.0, 0.1, 0, 16.9, -5.4); m.boite("or", 0.6, 0.1, 0.1, 0, 17.0, -5.4)
    m.boite("porte", 1.6, 2.8, 0.1, 0, 1.4, -7.22); m.cyl("blanc", 0.8, 0.1, 0, 7.6, -7.22, axe="z", cotes=14); m.boite("tache", 0.06, 0.7, 0.12, 0, 7.75, -7.24); m.boite("tache", 0.45, 0.06, 0.12, 0.15, 7.6, -7.24)   # l'horloge
    for z in (-1.5, 1.5, 4.5):
        for s in (-1, 1): m.boite("vitre", 0.1, 2.4, 0.9, s*3.52, 2.9, z)
    for s in (-1, 1): m.boite("tache", 0.9, 1.4, 0.1, s*0.0, 9.6, -7.22 if s < 0 else -3.58)
    return m
def MA_toit2(m, l, p, y, h, zc, mat):                     # un toit à deux pentes, le faîte selon z
    A = [(-l/2, y, zc - p/2), (l/2, y, zc - p/2), (l/2, y, zc + p/2), (-l/2, y, zc + p/2), (0, y + h, zc - p/2), (0, y + h, zc + p/2)]
    V = [m.bm.verts.new(q) for q in A]
    for f in ((0, 4, 5, 3), (1, 2, 5, 4), (0, 1, 4), (3, 5, 2), (0, 3, 2, 1)): m.bm.faces.new([V[i] for i in f])
    m._pose(V, mat, M.Matrix.Identity(4))
def bus():
    m = Machine("bus")
    m.boite("jaune", 2.4, 2.3, 7.6, 0, 1.75, 0); m.boite("blanc", 2.42, 0.5, 7.62, 0, 2.95, 0); m.boite("noir", 2.3, 0.3, 0.1, 0, 0.8, -3.82)
    for k in range(5):
        for s in (-1, 1): m.boite("vitre", 0.06, 0.8, 1.05, s*1.21, 2.25, -2.6 + k*1.3)
    m.boite("vitre", 2.1, 1.0, 0.06, 0, 2.2, -3.81); m.boite("rouge", 1.4, 0.3, 0.06, 0, 3.0, -3.83)
    for s in (-1, 1): m.boite("phare", 0.36, 0.2, 0.06, s*0.8, 1.0, -3.83); m.boite("feu", 0.3, 0.2, 0.06, s*0.85, 1.0, 3.83)
    for x, z in ((-1.1, -2.4), (1.1, -2.4), (-1.1, 2.4), (1.1, 2.4)): m.cyl("noir", 0.5, 0.36, x, 0.5, z, cotes=12); m.cyl("acier_clair", 0.26, 0.38, x, 0.5, z, cotes=8)
    return m
def jardin():                                             # une maison de quartier avec son jardin, sa haie et sa boîte aux lettres
    m = Machine("jardin")
    m.boite("herbe_jardin", 13, 0.08, 13, 0, 0.04, 0)
    for s in (-1, 1): m.boite("haie", 0.6, 1.0, 13, s*6.4, 0.5, 0)
    m.boite("haie", 13, 1.0, 0.6, 0, 0.5, 6.4); m.boite("haie", 4.6, 1.0, 0.6, -4.2, 0.5, -6.4); m.boite("haie", 4.6, 1.0, 0.6, 4.2, 0.5, -6.4)
    m.boite("pierre", 1.4, 0.06, 5.2, 0, 0.1, -3.9)
    m.boite("bois_fonce", 0.1, 1.0, 0.1, 1.4, 0.5, -6.6); m.boite("rouge", 0.3, 0.24, 0.42, 1.4, 1.05, -6.6)
    for x, z, c in ((-3.8, -3.6, "rouge"), (-3.2, -4.3, "jaune"), (-4.4, -4.4, "rose_vif"), (3.6, -4.0, "violet"), (4.3, -3.4, "jaune")): m.boule(c, 0.16, x, 0.34, z); m.boite("vert_fonce", 0.04, 0.3, 0.04, x, 0.18, z)
    m.cyl("bois_fonce", 0.16, 1.6, 4.0, 0.8, 3.6, axe="y", cotes=8); m.boule("vert_pomme", 1.3, 4.0, 2.4, 3.6, fin=2)
    return m

def rendre(fichier, pieces, cam, vise, lens=35, sol=(0.8, 0.78, 0.7), res=(1500, 760)):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for m, x, z, y in pieces:
        for o in m.objets(x, z): o.location.z = y
    sc = bpy.context.scene
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=120); me = bpy.data.meshes.new("sol"); bm.to_mesh(me)
    ms = bpy.data.materials.new("sol"); ms.use_nodes = True; ms.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*sol, 1); me.materials.append(ms); sc.collection.objects.link(bpy.data.objects.new("sol", me))
    so = bpy.data.lights.new("soleil", "SUN"); so.energy = 2.4; so.angle = 0.05; o = bpy.data.objects.new("soleil", so); o.rotation_euler = (0.9, 0.1, 2.7); sc.collection.objects.link(o)
    w = bpy.data.worlds.new("ciel"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.62, 0.8, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.75; sc.world = w
    c = bpy.data.cameras.new("cam"); c.lens = lens; oc = bpy.data.objects.new("cam", c); oc.location = cam; sc.collection.objects.link(oc); sc.camera = oc
    d = Vector(vise) - oc.location; oc.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 18; sc.cycles.use_denoising = False; sc.render.threads_mode = "FIXED"; sc.render.threads = 2
    sc.render.resolution_x, sc.render.resolution_y = res; sc.view_settings.view_transform = "Standard"
    try:
        sc.render.use_freestyle = True; fs = sc.view_layers[0].freestyle_settings
        if "encre" not in fs.linesets: ls = fs.linesets.new("encre"); ls.linestyle.thickness = 1.5; ls.linestyle.color = (0.1, 0.09, 0.07); ls.select_silhouette = True; ls.select_border = True; ls.select_crease = True; fs.crease_angle = math.radians(120)
    except Exception: pass
    sc.render.filepath = fichier; bpy.ops.render.render(write_still=True)

if __name__ == "__main__":
    D = sys.argv[1]
    tenues = [perso("f1", "jaune", "vert_fonce", extra="salopette"), perso("f2", "rouge", "jean", coiffe="casquette", extra="salopette"), perso("f3", "cire", "cire", coiffe="capuche", bottes="vert_fonce"),
              perso("f4", "rouge_fonce", "jean", coiffe="casque", cheveux=None), perso("f5", "violet", "bleu_nuit", coiffe="fete", extra="noeud"),
              perso("g1", "violet", "jean", cheveux="roux", fille=True, extra="salopette"), perso("g2", "turquoise", "jean", cheveux="roux", coiffe="casquette", fille=True, extra="salopette"), perso("g3", "cire", "cire", cheveux="roux", coiffe="capuche", fille=True, bottes="rose_vif"),
              perso("g4", "rouge_fonce", "jean", cheveux="roux", coiffe="casque", fille=True), perso("g5", "rose_vif", "rose_vif", cheveux="roux", coiffe="fete", fille=True, extra="robe")]
    rendre(D + "/tenues.png", [(p, -4.4 + (i % 5)*2.2, -1.2 if i < 5 else 1.6, 0) for i, p in enumerate(tenues)], (0, 13.5, 4.2), (0, 0, 1.1), lens=42, res=(1500, 800))
    gens = [perso("h1", "vert_pomme", "jean", cheveux="blond", coiffe=None), perso("h2", "rose_vif", "bleu_nuit", cheveux="brun", coiffe=None, extra="robe", peau="peau_brune"), perso("h3", "gris", "brun", cheveux="gris", coiffe="casquette"),
            perso("h4", "blanc", "blanc", cheveux="brun", coiffe="toque", extra="tablier"), perso("h5", "marine", "bleu_nuit", cheveux="brun", coiffe="kepi", extra="ceinture"), perso("h6", "jaune", "marine", cheveux="roux", coiffe="casquette", extra="sacoche"),
            perso("e1", "rouge", "jean", cheveux="blond", coiffe=None, t=0.62, extra="ballon"), perso("e2", "turquoise", "rose_vif", cheveux="brun", coiffe=None, t=0.58, fille=True, peau="peau_brune"), perso("e3", "orange_casque", "jean", cheveux="roux", coiffe="casquette", t=0.66)]
    rendre(D + "/habitants.png", [(p, -6.6 + i*1.7, 0, 0) for i, p in enumerate(gens[:6])] + [(velo("v"), 3.3, -1.3, 0)] + [(p, -3 + i*1.6, -2.6, 0) for i, p in enumerate(gens[6:])], (0, 15, 4.6), (-1, 0, 0.9), lens=42, res=(1500, 760))
    ville = [(ecole(), -15, 6, 0), (eglise(), 4, 8, 0), (bus(), -6, -7, 0), (etal("e1", "rouge", ["rouge", "jaune", "vert_pomme"]), 7, -6, 0), (etal("e2", "bleu", ["orange_casque", "blanc", "violet"]), 10.5, -6, 0), (jardin(), 22, 4, 0), (MA.maison1(), 22, 5, 0),
             (perso("p1", "vert_pomme", "jean", cheveux="blond", coiffe=None), 8, -8, 0), (perso("p2", "blanc", "blanc", coiffe="toque", extra="tablier"), 10.5, -4.9, 0), (perso("p3", "rouge", "jean", cheveux="blond", coiffe=None, t=0.62), -11, -3, 0), (perso("p4", "turquoise", "rose_vif", coiffe=None, t=0.58, fille=True), -12.5, -2.4, 0)]
    rendre(D + "/ville.png", ville, (2, 44, 20), (3, 0, 3), lens=40, sol=(0.74, 0.72, 0.66), res=(1600, 800))
