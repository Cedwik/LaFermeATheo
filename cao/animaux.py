# Les animaux de « La ferme de Théo », faits avec Blender (bpy). Ils remplacent les modèles importés.
# Lancer : python animaux.py [image.png]   → écrit modeles-animaux.js. L'animal regarde vers z négatif ; ses pattes et sa tête sont des pièces qui bougent.
import sys, math, json
import machines as M
from machines import Machine, bpy, bmesh, Vector

def tacher(m, depuis, zones, mat="tache"):         # peint en noir les facettes du pelage qui tombent dans une zone (x, y, z, rayon) : les taches épousent le corps
    for f in m.bm.faces[depuis:]:
        c = f.calc_center_median(); x, y, z = c.x, c.z, -c.y
        if any((x - a)**2 + (y - b)**2 + (z - d)**2 < r*r for a, b, d, r in zones): f.material_index = M.NOMS.index(mat)
def vache():
    m = Machine("vache"); n = len(m.bm.faces)
    m.boule("pelage", 1, 0, 1.16, 0.18, 0.6, 0.55, 1.12, fin=3)                                                            # un gros corps en tonneau
    m.boule("pelage", 1, 0, 1.3, -0.85, 0.4, 0.42, 0.5, fin=2, rx=0.3)                                                     # le cou, large
    m.bm.faces.ensure_lookup_table()
    tacher(m, n, [(0.5, 1.45, 0.75, 0.52), (-0.55, 1.2, 0.25, 0.42), (0.45, 1.0, -0.35, 0.4), (-0.2, 1.6, 1.15, 0.4), (-0.35, 1.5, -0.75, 0.3), (0.1, 0.75, 1.0, 0.3)])
    m.boule("rose", 1, 0, 0.66, 0.72, 0.25, 0.16, 0.3, fin=2)                                                              # le pis
    for x in (-0.1, 0.1):
        for z in (0.62, 0.84): m.cyl("rose", 0.04, 0.12, x, 0.5, z, axe="y", cotes=6)
    m.barre("pelage", 0.06, (0, 1.45, 1.25), (0, 0.8, 1.42)); m.boule("tache", 0.1, 0, 0.72, 1.44, 1, 1.5, 1)             # la queue
    m.boule("jaune", 0.1, 0, 0.9, -1.12, 1, 1.15, 1); m.boule("rouge", 0.05, 0, 1.0, -1.1)          # le collier et la cloche
    m.piece("tete", (0, 1.42, -1.08)); n = len(m.bm.faces)
    m.boule("pelage", 1, 0, 1.52, -1.4, 0.34, 0.33, 0.42, fin=3, rx=-0.15)                                                 # une grosse tête
    m.bm.faces.ensure_lookup_table(); tacher(m, n, [(0.3, 1.66, -1.38, 0.27), (-0.34, 1.5, -1.12, 0.2)])
    m.boule("rose", 1, 0, 1.38, -1.75, 0.3, 0.2, 0.2, fin=2)                                                               # le mufle rose, bien large
    for s in (-1, 1):
        m.boule("tache", 0.04, s*0.12, 1.4, -1.94, 1, 1.2, 0.6)                                                            # les naseaux
        m.boule("blanc_oeil", 0.1, s*0.265, 1.64, -1.6, 0.8, 1, 0.8); m.boule("tache", 0.052, s*0.31, 1.63, -1.66, 0.7, 1, 0.7)    # de grands yeux
        m.boule("tache" if s > 0 else "pelage", 1, s*0.46, 1.66, -1.2, 0.2, 0.07, 0.12, rz=s*0.25); m.boule("rose", 1, s*0.47, 1.655, -1.23, 0.13, 0.05, 0.08, rz=s*0.25)   # les oreilles, sur les côtés
        m.cyl("corne", 0.06, 0.2, s*0.18, 1.9, -1.26, axe="y", cotes=6, r2=0.02, rz=-s*0.45)                               # de petites cornes
    m.boule("pelage", 1, 0, 1.84, -1.3, 0.16, 0.08, 0.14)                                                                  # la houppette
    for i, (x, z) in enumerate([(-0.32, -0.52), (0.32, -0.52), (-0.32, 0.86), (0.32, 0.86)]):
        m.piece("patte", (x, 0.82, z)); m.cyl("tache" if i in (1, 2) else "pelage", 0.11, 0.72, x, 0.48, z, axe="y", cotes=8, r2=0.15); m.cyl("sabot", 0.13, 0.14, x, 0.07, z, axe="y", cotes=8)   # des pattes courtes et solides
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
if __name__ == "__main__":
    sortie = {}
    for k, m in enumerate(ANIMAUX):
        m.objets((k - 0.4)*3.2, 0); pieces = []; total = 0
        for p in m.pieces:
            me = p["me"]; P = []; C = []; o = p["o"]
            for f in me.polygons:
                for i in f.vertices: v = me.vertices[i].co; P += [round(v.x - o[0], 3), round(v.z - o[1], 3), round(-v.y - o[2], 3)]
                C.append(f.material_index)
            total += len(C); pieces.append({"n": p["n"], "o": [round(x, 3) for x in o], "r": p["r"], "t": p["t"], "p": P, "c": C})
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
