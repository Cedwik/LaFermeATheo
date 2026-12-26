# Les animaux de « La ferme de Théo », faits avec Blender (bpy). Ils remplacent les modèles importés.
# Lancer : python animaux.py [image.png]   → écrit modeles-animaux.js. L'animal regarde vers z négatif ; ses pattes et sa tête sont des pièces qui bougent.
import sys, math, json
import machines as M
from machines import Machine, bpy, bmesh, Vector

def tacher(m, depuis, zones, mat="tache"):         # peint en noir les facettes du pelage qui tombent dans une zone (x, y, z, rayon) : les taches épousent le corps
    for f in m.bm.faces[depuis:]:
        c = f.calc_center_median(); x, y, z = c.x, c.z, -c.y
        if any((x - a)**2 + (y - b)**2 + (z - d)**2 < r*r for a, b, d, r in zones): f.material_index = M.NOMS.index(mat)
def peau(m, mat, coupes, n=12, p=0.8, fin=1):            # une forme tendue sur des coupes en travers (z, hauteur du milieu, demi-hauteur, demi-largeur) : le corps, le cou, la tête
    def anneau(z, yc, ry, rx):
        out = []
        for k in range(n):
            a = 2*math.pi*k/n + math.pi/n; c, s_ = math.cos(a), math.sin(a)
            out.append(m.bm.verts.new((math.copysign(abs(c)**p, c)*rx, yc + math.copysign(abs(s_)**p, s_)*ry, z)))
        return out
    if fin > 1:                                      # des coupes en plus entre deux, en courbe douce : les facettes sont plus petites, les taches plus rondes
        q = [coupes[0]] + list(coupes) + [coupes[-1]]; plus = []
        for i in range(1, len(q) - 2):
            for k in range(fin):
                t = k/fin; plus.append(tuple(0.5*((2*q[i][j]) + (-q[i-1][j] + q[i+1][j])*t + (2*q[i-1][j] - 5*q[i][j] + 4*q[i+1][j] - q[i+2][j])*t*t + (-q[i-1][j] + 3*q[i][j] - 3*q[i+1][j] + q[i+2][j])*t**3) for j in range(4)))
        coupes = plus + [coupes[-1]]
    A = [anneau(*c) for c in coupes]
    for i in range(len(A) - 1):
        for k in range(n): m.bm.faces.new((A[i][k], A[i][(k+1) % n], A[i+1][(k+1) % n], A[i+1][k]))
    m.bm.faces.new(A[0][::-1]); m.bm.faces.new(A[-1])
    m._pose([v for r in A for v in r], mat, M.Matrix.Identity(4))
def vache():                                        # une vraie silhouette de vache : dos droit, poitrail profond, hanches carrées, tête longue portée en avant
    m = Machine("vache"); n = len(m.bm.faces)
    peau(m, "pelage", [(-1.02, 1.12, 0.30, 0.24), (-0.86, 1.10, 0.46, 0.36), (-0.6, 1.10, 0.52, 0.43), (-0.2, 1.13, 0.48, 0.46), (0.25, 1.11, 0.51, 0.5), (0.65, 1.12, 0.5, 0.5), (0.98, 1.17, 0.45, 0.46), (1.2, 1.2, 0.4, 0.4), (1.32, 1.22, 0.3, 0.3)], n=14, fin=3)
    m.bm.faces.ensure_lookup_table()
    tacher(m, n, [(0.5, 1.45, 0.5, 0.46), (-0.52, 1.2, 0.1, 0.4), (0.42, 0.85, -0.5, 0.36), (-0.3, 1.5, 1.1, 0.4), (0.45, 0.85, 1.05, 0.3), (-0.38, 1.5, -0.7, 0.26), (0.1, 1.62, -0.25, 0.22)])
    m.boule("rose", 1, 0, 0.62, 0.7, 0.22, 0.15, 0.28, fin=2)                                                               # le pis
    for x in (-0.09, 0.09):
        for z in (0.6, 0.8): m.cyl("rose", 0.035, 0.1, x, 0.47, z, axe="y", cotes=6)
    m.barre("pelage", 0.055, (0, 1.5, 1.3), (0, 0.85, 1.42)); m.boule("tache", 0.09, 0, 0.76, 1.43, 1, 1.6, 1)             # la queue
    m.piece("tete", (0, 1.3, -0.9)); n = len(m.bm.faces)
    peau(m, "pelage", [(-0.8, 1.26, 0.34, 0.26), (-1.05, 1.36, 0.28, 0.21), (-1.25, 1.44, 0.25, 0.2)], n=10)                # le cou, qui monte un peu
    peau(m, "pelage", [(-1.18, 1.5, 0.22, 0.2), (-1.32, 1.52, 0.26, 0.245), (-1.5, 1.49, 0.24, 0.23), (-1.72, 1.42, 0.185, 0.17), (-1.9, 1.37, 0.165, 0.175), (-2.02, 1.35, 0.14, 0.16)], n=10, fin=2)     # la tête, longue
    m.bm.faces.ensure_lookup_table(); tacher(m, n, [(0.3, 1.6, -1.42, 0.26), (-0.3, 1.35, -1.0, 0.24)]); tacher(m, n, [(0, 1.36, -2.02, 0.21)], "rose")      # une tache sur l'œil, le mufle rose
    for s in (-1, 1):
        m.boule("tache", 0.035, s*0.08, 1.38, -2.03, 1, 1.2, 0.5)                                                           # les naseaux
        m.boule("blanc_oeil", 0.075, s*0.215, 1.57, -1.5, 0.6, 1, 1); m.boule("tache", 0.042, s*0.25, 1.565, -1.53, 0.5, 1, 1)     # les yeux, sur les côtés
        m.boule("tache" if s > 0 else "pelage", 1, s*0.36, 1.6, -1.27, 0.19, 0.06, 0.1, rz=s*0.2); m.boule("rose", 1, s*0.37, 1.595, -1.3, 0.12, 0.04, 0.065, rz=s*0.2)   # les oreilles
        m.cyl("corne", 0.05, 0.2, s*0.15, 1.8, -1.3, axe="y", cotes=6, r2=0.015, rz=-s*0.6)
    m.boule("jaune", 0.085, 0, 0.92, -1.0, 1, 1.15, 1); m.boule("rouge", 0.04, 0, 1.0, -0.99)                              # la cloche
    for i, (x, z) in enumerate([(-0.27, -0.62), (0.27, -0.62), (-0.3, 0.98), (0.3, 0.98)]):
        c = "tache" if i in (1, 2) else "pelage"; ar = z > 0
        m.piece("patte", (x, 0.9, z))
        m.cyl(c, 0.085, 0.5, x, 0.68, z + (0.04 if ar else 0), axe="y", cotes=7, r2=0.15 if ar else 0.13)                   # la cuisse ou l'épaule, puis le canon, fin
        m.cyl(c, 0.06, 0.4, x, 0.3, z + (0.06 if ar else 0), axe="y", cotes=7, r2=0.08); m.cyl("sabot", 0.085, 0.12, x, 0.06, z + (0.06 if ar else 0), axe="y", cotes=7, r2=0.07)
    m.suite(); return m
def mouton():
    m = Machine("mouton")
    for (x, y, z, r, c, t) in [(0, 0.86, 0.05, 0.52, "laine", 0), (0, 0.9, -0.38, 0.44, "laine", 1), (0, 0.9, 0.45, 0.45, "laine", 2), (-0.22, 1.0, 0.1, 0.36, "laine_ombre", 3), (0.22, 1.0, -0.05, 0.36, "laine", 4),
                               (0, 1.08, 0.3, 0.33, "laine", 5), (0, 0.72, 0.1, 0.42, "laine_ombre", 6), (0, 0.95, 0.74, 0.16, "laine", 7)]: m.boule(c, r, x, y, z, 1, 0.95, 1.05, t)
    m.piece("tete", (0, 1.02, -0.6))
    m.boule("tache", 1, 0, 1.0, -0.9, 0.19, 0.2, 0.3, fin=2, rx=-0.25); m.boule("laine", 0.22, 0, 1.22, -0.72, 1.1, 0.7, 1)
    for s in (-1, 1):
        m.boule("tache", 1, s*0.26, 1.06, -0.74, 0.15, 0.05, 0.08, rz=-s*0.5); m.boule("pelage", 0.035, s*0.13, 1.06, -1.04); m.boule("tache", 0.018, s*0.14, 1.06, -1.07)
    m.boule("rose", 0.04, 0, 0.9, -1.18, 1.3, 0.8, 1)
    for i, (x, z) in enumerate([(-0.2, -0.36), (0.2, -0.36), (-0.2, 0.42), (0.2, 0.42)]):
        m.piece("patte", (x, 0.55, z)); m.cyl("tache", 0.06, 0.5, x, 0.3, z, axe="y", cotes=6); m.cyl("sabot", 0.075, 0.09, x, 0.045, z, axe="y", cotes=6)
    m.suite(); return m

ANIMAUX = [vache(), mouton()]
ECHELLE = {"vache": 0.8, "mouton": 0.62}      # à la bonne taille à côté du fermier (1,80 m) : la vache fait 1,30 m au dos, le mouton 0,85 m
if __name__ == "__main__":
    sortie = {}
    for k, m in enumerate(ANIMAUX):
        m.objets((k - 0.4)*3.2, 0); pieces = []; total = 0; e = ECHELLE[m.nom]
        for p in m.pieces:
            me = p["me"]; P = []; C = []; o = p["o"]
            for f in me.polygons:
                for i in f.vertices: v = me.vertices[i].co; P += [round((v.x - o[0])*e, 3), round((v.z - o[1])*e, 3), round((-v.y - o[2])*e, 3)]
                C.append(f.material_index)
            total += len(C); pieces.append({"n": p["n"], "o": [round(x*e, 3) for x in o], "r": p["r"], "t": p["t"], "p": P, "c": C})
        sortie[m.nom] = pieces; print(m.nom, total, "triangles,", len(pieces), "pièces")
    open("modeles-animaux.js", "w").write("// La vache et le mouton, faits avec Blender par cao/animaux.py — ne pas modifier à la main\nwindow.MODELES_ANIMAUX = " + json.dumps({"couleurs": [[round(x, 3) for x in M.COUL[n]] for n in M.NOMS], "machines": sortie}, separators=(",", ":")) + ";\n")
    if len(sys.argv) > 1:
        sc = bpy.context.scene
        bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=60); me = bpy.data.meshes.new("sol"); bm.to_mesh(me)
        ms = bpy.data.materials.new("sol"); ms.use_nodes = True; ms.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.36, 0.62, 0.22, 1); me.materials.append(ms); sc.collection.objects.link(bpy.data.objects.new("sol", me))
        so = bpy.data.lights.new("soleil", "SUN"); so.energy = 2.2; so.angle = 0.05; o = bpy.data.objects.new("soleil", so); o.rotation_euler = (0.8, 0.1, 2.5); sc.collection.objects.link(o)
        w = bpy.data.worlds.new("ciel"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.62, 0.8, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.55; sc.world = w
        cam = bpy.data.cameras.new("cam"); cam.lens = 55; oc = bpy.data.objects.new("cam", cam); oc.location = (-5.0, 6.8, 2.5); sc.collection.objects.link(oc); sc.camera = oc
        d = Vector((0.3, 0, 0.95)) - oc.location; oc.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 20; sc.cycles.use_denoising = False; sc.render.threads_mode = "FIXED"; sc.render.threads = 2
        sc.render.resolution_x = 1100; sc.render.resolution_y = 600; sc.view_settings.view_transform = "Standard"
        try:
            sc.render.use_freestyle = True; ls = sc.view_layers[0].freestyle_settings.linesets.new("encre"); ls.linestyle.thickness = 1.6; ls.linestyle.color = (0.1, 0.09, 0.07)
            ls.select_silhouette = True; ls.select_border = True; ls.select_crease = True; sc.view_layers[0].freestyle_settings.crease_angle = math.radians(120)
        except Exception: print("pas de trait")
        sc.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True)
