# Les objets de la ferme de « La ferme de Théo », faits avec Blender (bpy) : la brouette, la mangeoire, le silo des champs.
# Lancer : python ferme.py [image.png]   → écrit modeles-ferme.js
import sys, math, json
import machines as M
from machines import Machine, bpy, bmesh, Vector
PLUS = {"foin": (0.5, 0.68, 0.29), "paille": (0.89, 0.77, 0.32), "tole": (0.72, 0.76, 0.8), "tole_ombre": (0.55, 0.6, 0.65)}
for n, c in PLUS.items():
    if n in M.COUL: continue
    M.COUL[n] = c; M.NOMS.append(n); m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes.get("Principled BSDF"); b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = 0.85; M.MATS[n] = m

def brouette():                                          # elle roule vers z négatif ; le fermier la tient par les poignées, en z = 0,85
    m = Machine("brouette")
    # la caisse : évasée, plus haute devant
    def cote(y0, y1, la0, la1, z0, z1, z2, z3):          # un anneau de la caisse (bas → haut)
        return [(-la0, y0, z0), (la0, y0, z0), (la0, y0, z1), (-la0, y0, z1)], [(-la1, y1, z2), (la1, y1, z2), (la1, y1, z3), (-la1, y1, z3)]
    # un seul volume fermé (dehors, rebord, dedans) : ainsi l'intérieur se voit dans le jeu
    bas, haut = cote(0.5, 0.92, 0.26, 0.44, -0.78, -0.1, -1.08, 0.12); bas2, haut2 = cote(0.56, 0.92, 0.22, 0.4, -0.74, -0.14, -1.03, 0.07)
    A = [m.bm.verts.new(p) for p in bas]; B = [m.bm.verts.new(p) for p in haut]; B2 = [m.bm.verts.new(p) for p in haut2]; A2 = [m.bm.verts.new(p) for p in bas2]
    m.bm.faces.new(A[::-1]); dedans = [m.bm.faces.new(A2)]
    for i in range(4):
        j = (i+1) % 4
        m.bm.faces.new((A[i], A[j], B[j], B[i])); m.bm.faces.new((B[i], B[j], B2[j], B2[i])); dedans.append(m.bm.faces.new((B2[i], B2[j], A2[j], A2[i])))
    m._pose(A + B + B2 + A2, "rouge", M.Matrix.Identity(4))
    for f in dedans: f.material_index = M.NOMS.index("rouge_fonce")
    for s in (-1, 1):
        m.barre("bois", 0.07, (s*0.3, 0.74, 0.95), (s*0.26, 0.46, -0.3)); m.barre("acier", 0.06, (s*0.26, 0.46, -0.3), (s*0.09, 0.26, -1.12))      # les bras, la fourche
        m.cyl("noir", 0.05, 0.24, s*0.3, 0.75, 0.86, axe="z", cotes=6)                                                                       # les poignées
        m.barre("acier", 0.06, (s*0.27, 0.5, -0.1), (s*0.3, 0.03, 0.02)); m.boite("acier", 0.1, 0.05, 0.22, s*0.3, 0.025, 0.02)                 # les pieds
    m.boite("acier", 0.6, 0.05, 0.05, 0, 0.3, 0.0); m.boite("acier", 0.56, 0.06, 0.06, 0, 0.46, -0.45)
    m.piece("roue", (0, 0.26, -1.12), rayon=0.26)
    m.cyl("noir", 0.26, 0.13, 0, 0.26, -1.12, cotes=12); m.cyl("jaune", 0.15, 0.16, 0, 0.26, -1.12, cotes=8)
    for k in range(4): m.boite("noir", 0.08, 0.05, 0.05, 0.05, 0.26 + math.cos(k*1.571)*0.24, -1.12 + math.sin(k*1.571)*0.24)
    m.suite(); return m
def ballot_brouette(nom, mat):                           # un petit ballot carré, comme on en met dans la brouette
    m = Machine(nom); m.boite(mat, 0.52, 0.3, 0.34, 0, 0.15, 0)
    for z in (-0.09, 0.09): m.boite("bois_fonce", 0.535, 0.31, 0.025, 0, 0.15, z)
    return m
def mangeoire():                                         # le râtelier à foin de l'enclos : long de 4 m (selon x)
    m = Machine("mangeoire")
    for x in (-1.9, 1.9):
        for z in (-0.5, 0.5): m.boite("bois_fonce", 0.14, 1.5, 0.14, x, 0.75, z)
        m.boite("bois_fonce", 0.14, 0.12, 1.14, x, 1.5, 0)
    m.boite("bois", 4.0, 0.1, 1.1, 0, 0.42, 0)                                                   # le fond de l'auge
    for z in (-0.55, 0.55): m.boite("bois", 4.0, 0.34, 0.08, 0, 0.56, z)
    for x in (-1.96, 1.96): m.boite("bois", 0.08, 0.34, 1.1, x, 0.56, 0)
    for z, s in ((-0.5, -1), (0.5, 1)):                                                            # le râtelier : des barreaux en V
        m.boite("bois_fonce", 3.9, 0.08, 0.08, 0, 1.45, z)
        for k in range(14): x = -1.7 + k*3.4/13; m.barre("bois", 0.05, (x, 1.45, z), (x, 0.74, s*0.12))
    for z, y in ((-0.72, 2.0), (0.72, 2.0)): pass
    m.boite("rouge_fonce", 4.4, 0.08, 0.95, 0, 1.92, -0.4, rx=-0.45); m.boite("rouge_fonce", 4.4, 0.08, 0.95, 0, 1.92, 0.4, rx=0.45)     # le petit toit
    for x in (-1.9, 1.9): m.boite("bois_fonce", 0.12, 0.5, 0.12, x, 1.75, 0)
    return m
def foin_mangeoire(nom, mat):                            # le foin dans le râtelier (le jeu le montre quand il y en a)
    m = Machine(nom)
    for k in range(7): m.boule(mat, 0.36, -1.5 + k*0.5, 1.02 + (k % 2)*0.06, (k % 3 - 1)*0.07, 1.1, 0.75, 0.85, tour=k*0.9)
    return m
def litiere():                                           # la paille étalée par terre dans l'enclos
    m = Machine("litiere"); import random; random.seed(4)
    for k in range(22):
        a = random.random()*6.28; r = random.random()**0.5*3.2
        m.boule("paille", 0.75 + random.random()*0.5, math.cos(a)*r, 0.03, math.sin(a)*r*0.75, 1, 0.1, 0.8, tour=a)
    return m
def silo():                                              # le silo des champs : une cuve de tôle sur quatre pieds, avec sa goulotte (vers z négatif)
    m = Machine("silo_champ")
    for k in range(6): m.cyl("tole" if k % 2 else "tole_ombre", 2.3, 1.0, 0, 3.6 + k*1.0, 0, axe="y", cotes=16)
    m.cyl("tole_ombre", 2.3, 1.7, 0, 9.95, 0, axe="y", cotes=16, r2=0.5); m.cyl("rouge", 0.55, 0.3, 0, 10.9, 0, axe="y", cotes=10)            # le toit
    m.cyl("tole_ombre", 0.5, 2.0, 0, 2.1, 0, axe="y", cotes=12, r2=2.3)                                                                        # le cône du bas
    for a in range(4):
        x, z = math.cos(a*1.571 + 0.785)*1.95, math.sin(a*1.571 + 0.785)*1.95
        m.boite("acier", 0.22, 3.6, 0.22, x, 1.8, z)
    for a in range(4):
        x0, z0 = math.cos(a*1.571 + 0.785)*1.95, math.sin(a*1.571 + 0.785)*1.95; x1, z1 = math.cos((a+1)*1.571 + 0.785)*1.95, math.sin((a+1)*1.571 + 0.785)*1.95
        m.barre("acier", 0.1, (x0, 0.5, z0), (x1, 2.8, z1)); m.barre("acier", 0.1, (x0, 2.8, z0), (x1, 0.5, z1))
    m.barre("jaune", 0.5, (0, 1.3, -0.2), (0, 2.4, -3.6)); m.boite("jaune_fonce", 0.7, 0.5, 0.7, 0, 2.5, -3.7)                                   # la goulotte
    m.barre("acier", 0.08, (2.33, 0.2, 0.3), (2.33, 9.0, 0.3)); m.barre("acier", 0.08, (2.33, 0.2, -0.3), (2.33, 9.0, -0.3))                  # l'échelle
    for k in range(14): m.boite("acier", 0.06, 0.06, 0.6, 2.33, 0.6 + k*0.62, 0)
    m.boite("vert", 1.6, 0.9, 0.06, 0, 6.3, -2.32); m.boite("creme", 1.3, 0.6, 0.07, 0, 6.3, -2.33)                                            # la plaque
    return m

MODELES = [brouette(), ballot_brouette("ballot_foin", "foin"), ballot_brouette("ballot_paille", "paille"), mangeoire(), foin_mangeoire("foin_mangeoire", "foin"), litiere(), silo()]
if __name__ == "__main__":
    sortie = {}; OU = {"brouette": (-3.6, -1.0), "ballot_foin": (-3.6, -1.0), "ballot_paille": (-2.2, -2.6), "mangeoire": (1.5, 0), "foin_mangeoire": (1.5, 0), "litiere": (1.5, -2.6), "silo_champ": (8, 3)}
    for m in MODELES:
        x, z = OU[m.nom]; obs = m.objets(x, z); pieces = []; total = 0
        if m.nom == "ballot_foin":
            for o in obs: o.location = (-3.6, 1.0 + 0.45, 0.58)      # dans la brouette, pour l'image
        for p in m.pieces:
            me = p["me"]; P = []; C = []; o = p["o"]
            for f in me.polygons:
                for i in f.vertices: v = me.vertices[i].co; P += [round(v.x - o[0], 3), round(v.z - o[1], 3), round(-v.y - o[2], 3)]
                C.append(f.material_index)
            total += len(C); pieces.append({"n": p["n"], "o": [round(q, 3) for q in o], "r": p["r"], "t": p["t"], "p": P, "c": C})
        sortie[m.nom] = pieces; print(m.nom, total, "triangles")
    open("modeles-ferme.js", "w").write("// Les objets de la ferme, faits avec Blender par cao/ferme.py — ne pas modifier à la main\nwindow.MODELES_FERME = " + json.dumps({"couleurs": [[round(x, 3) for x in M.COUL[n]] for n in M.NOMS], "machines": sortie}, separators=(",", ":")) + ";\n")
    if len(sys.argv) > 1:
        sc = bpy.context.scene
        bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=60); me = bpy.data.meshes.new("sol"); bm.to_mesh(me)
        ms = bpy.data.materials.new("sol"); ms.use_nodes = True; ms.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.36, 0.62, 0.22, 1); me.materials.append(ms); sc.collection.objects.link(bpy.data.objects.new("sol", me))
        so = bpy.data.lights.new("soleil", "SUN"); so.energy = 2.4; so.angle = 0.05; o = bpy.data.objects.new("soleil", so); o.rotation_euler = (0.8, 0.1, 0.6); sc.collection.objects.link(o)
        w = bpy.data.worlds.new("ciel"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.62, 0.8, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.55; sc.world = w
        cam = bpy.data.cameras.new("cam"); cam.lens = 30; oc = bpy.data.objects.new("cam", cam); oc.location = (-7.5, 15.5, 6.5); sc.collection.objects.link(oc); sc.camera = oc
        d = Vector((2.0, -1, 4.0)) - oc.location; oc.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 18; sc.cycles.use_denoising = False; sc.render.threads_mode = "FIXED"; sc.render.threads = 2
        sc.render.resolution_x = 1400; sc.render.resolution_y = 800; sc.view_settings.view_transform = "Standard"
        try:
            sc.render.use_freestyle = True; ls = sc.view_layers[0].freestyle_settings.linesets.new("encre"); ls.linestyle.thickness = 1.5; ls.linestyle.color = (0.1, 0.09, 0.07)
            ls.select_silhouette = True; ls.select_border = True; ls.select_crease = True; sc.view_layers[0].freestyle_settings.crease_angle = math.radians(120)
        except Exception: print("pas de trait")
        sc.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True)
