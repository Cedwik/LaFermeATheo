# Les arbres de « La ferme de Théo », faits avec Blender (bpy). Lancer : python arbres.py [image.png]
import bpy, bmesh, math, random, sys, json
from mathutils import Matrix, Vector, Euler
bpy.ops.wm.read_factory_settings(use_empty=True)
COUL = {"tronc": (0.54, 0.35, 0.20), "tronc_sombre": (0.43, 0.27, 0.15), "tronc_saule": (0.49, 0.38, 0.25), "tronc_baobab": (0.66, 0.47, 0.31),
        "vert1": (0.25, 0.56, 0.18), "vert2": (0.34, 0.68, 0.22), "vert3": (0.49, 0.78, 0.27), "sapin1": (0.18, 0.48, 0.27), "sapin2": (0.21, 0.54, 0.30),
        "sapin3": (0.25, 0.60, 0.33), "sapin4": (0.29, 0.67, 0.38), "saule1": (0.47, 0.72, 0.27), "saule2": (0.61, 0.83, 0.37), "baobab1": (0.43, 0.70, 0.26),
        "baobab2": (0.56, 0.82, 0.35), "pomme": (0.89, 0.25, 0.18), "bouleau": (0.93, 0.92, 0.87), "bouleau_marque": (0.2, 0.19, 0.17), "bouleau1": (0.55, 0.76, 0.24), "bouleau2": (0.71, 0.85, 0.33)}
NOMS = list(COUL)
MATS = {}
for n, c in COUL.items():
    m = bpy.data.materials.new(n); m.diffuse_color = (*c, 1); m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF"); b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = 0.9
    MATS[n] = m

class Arbre:
    def __init__(self, nom, graine): self.nom = nom; self.bm = bmesh.new(); self.r = random.Random(graine)
    def _pose(self, verts, mat, m):
        vs = set(verts)
        for v in verts: v.co = m @ v.co
        for f in self.bm.faces:
            if all(v in vs for v in f.verts): f.material_index = NOMS.index(mat)
    def cone(self, mat, r1, r2, h, pos=(0, 0, 0), rot=(0, 0, 0), cotes=7, plat=1):       # un tronc de cône posé sur sa base
        g = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=cotes, radius1=r1, radius2=max(r2, 0.001), depth=h)
        self._pose(g["verts"], mat, Matrix.Translation(pos) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((plat, 1, 1, 1)) @ Matrix.Translation((0, 0, h/2)))
    def boule(self, mat, r, pos, ecrase=(1, 1, 1), bosses=0.14, fin=1, goutte=0, penche=(0, 0)):            # un paquet de feuilles à facettes
        g = bmesh.ops.create_icosphere(self.bm, subdivisions=fin, radius=1)
        for v in g["verts"]:
            v.co *= 1 + self.r.uniform(-bosses, bosses)
            if goutte: k = 1 + goutte*v.co.z; v.co.x *= k; v.co.y *= k                      # en goutte : large en haut, fin en bas
        self._pose(g["verts"], mat, Matrix.Translation(pos) @ Euler((0, penche[0], penche[1])).to_matrix().to_4x4() @ Matrix.Diagonal((r*ecrase[0], r*ecrase[1], r*ecrase[2], 1)) @ Euler((0, 0, self.r.uniform(0, 6))).to_matrix().to_4x4())
    def objet(self):
        me = bpy.data.meshes.new(self.nom)
        bmesh.ops.triangulate(self.bm, faces=self.bm.faces[:]); self.bm.to_mesh(me); self.bm.free()
        for n in NOMS: me.materials.append(MATS[n])
        o = bpy.data.objects.new(self.nom, me); bpy.context.scene.collection.objects.link(o); return o

def chene(g=1):
    a = Arbre("chene", g)
    a.cone("tronc", 0.62, 0.34, 0.9); a.cone("tronc", 0.36, 0.26, 2.6, (0, 0, 0.8))
    for k, (az, inc, l) in enumerate([(0.4, 0.75, 2.0), (2.5, 0.8, 1.9), (4.4, 0.7, 1.8)]):
        a.cone("tronc", 0.17, 0.09, l, (0, 0, 2.5), (0, inc, az), 5)
    for (x, y, z, r, m) in [(-1.5, 0.3, 4.3, 1.45, "vert1"), (1.4, -0.5, 4.4, 1.5, "vert1"), (0.1, 1.3, 4.5, 1.35, "vert1"), (-0.2, -1.2, 4.6, 1.2, "vert2"),
                            (0, 0, 5.6, 1.85, "vert2"), (-0.9, 0.5, 6.6, 1.05, "vert3"), (0.9, -0.3, 6.5, 1.0, "vert3")]:
        a.boule(m, r, (x, y, z), (1, 1, 0.82))
    return a.objet()
def sapin(g=2):
    a = Arbre("sapin", g); a.cone("tronc_sombre", 0.3, 0.2, 1.5, cotes=6)
    for i, (z, r, h) in enumerate([(1.0, 2.0, 2.6), (2.5, 1.6, 2.4), (3.9, 1.2, 2.2), (5.2, 0.8, 2.3)]):
        a.cone("sapin%d" % (i+1), r, 0, h, (a.r.uniform(-.06, .06), a.r.uniform(-.06, .06), z), (a.r.uniform(-.04, .04), a.r.uniform(-.04, .04), i*0.5), 8)
        a.cone("sapin%d" % (i+1), r*0.55, r, 0.28, (0, 0, z-0.28), (0, 0, i*0.5), 8)      # le dessous de l'étage, en jupe
    return a.objet()
def bouleau(g=3):
    a = Arbre("bouleau", g); H = 5.6; r0, r1 = 0.3, 0.12; pen = 0.07                       # un tronc blanc, fin et un peu penché, avec ses marques noires
    a.cone("bouleau", 0.42, r0, 0.35, cotes=6); a.cone("bouleau", r0, r1, H, (0, 0, 0.3), (0, pen, 0), 6)
    for z in (0.9, 1.5, 2.3, 2.9, 3.7):
        r = r0 + (r1-r0)*z/H + 0.012; l = a.r.uniform(0.07, 0.13)
        a.cone("bouleau_marque", r, r, l, (math.sin(pen)*z, 0, 0.3 + z), (0, pen, a.r.uniform(0, 6)), 6)
    for (az, z, l) in [(0.6, 3.3, 1.5), (3.4, 3.9, 1.4), (5.0, 4.5, 1.1)]:
        a.cone("bouleau", 0.09, 0.04, l, (math.sin(pen)*z, 0, 0.3 + z), (0, 0.85, az), 5)
    for (x, y, z, r, m) in [(1.0, 0.55, 4.5, 0.95, "bouleau1"), (-0.75, 0.3, 5.0, 0.9, "bouleau1"), (0.75, -0.75, 5.3, 0.85, "bouleau2"), (0.3, 0.1, 6.0, 1.15, "bouleau1"),
                            (-0.2, -0.5, 6.7, 0.8, "bouleau2"), (0.6, 0.4, 7.1, 0.7, "bouleau2"), (0.35, 0, 7.7, 0.5, "bouleau1")]:
        a.boule(m, r, (x, y, z), (0.95, 0.95, 1.1))
    return a.objet()
def baobab(g=4):
    a = Arbre("baobab", g)
    a.cone("tronc_baobab", 1.5, 1.15, 1.6, cotes=8); a.cone("tronc_baobab", 1.15, 0.8, 2.6, (0, 0, 1.6), cotes=8); a.cone("tronc_baobab", 0.8, 0.5, 0.7, (0, 0, 4.2), cotes=8)
    for k in range(5):
        az = 2*math.pi*k/5 + 0.2; l = a.r.uniform(1.5, 2.0); inc = a.r.uniform(0.8, 1.05)
        a.cone("tronc_baobab", 0.26, 0.11, l, (0.3*math.cos(az), 0.3*math.sin(az), 4.5), (0, inc, az), 5)
        d = l*math.sin(inc) + 0.45
        a.boule("baobab1" if k % 2 else "baobab2", a.r.uniform(0.85, 1.05), (d*math.cos(az), d*math.sin(az), 4.5 + l*math.cos(inc) + 0.35), (1.2, 1.2, 0.6))
    a.boule("baobab2", 1.1, (0, 0, 6.0), (1.25, 1.25, 0.6))
    return a.objet()
def pommier(g=5):
    a = Arbre("pommier", g)
    a.cone("tronc", 0.42, 0.24, 0.6); a.cone("tronc", 0.25, 0.18, 1.6, (0, 0, 0.55))
    for (x, y, z, r, m) in [(0, 0, 3.2, 1.55, "vert2"), (-0.8, 0.4, 3.9, 0.9, "vert3"), (0.8, -0.5, 3.0, 0.95, "vert1"), (0.2, 0.9, 2.9, 0.85, "vert1")]:
        a.boule(m, r, (x, y, z), (1, 1, 0.85))
    for k in range(9):
        az = a.r.uniform(0, 6.28); el = a.r.uniform(-0.5, 0.7); R = 1.62
        a.boule("pomme", 0.17, (R*math.cos(az)*math.cos(el), R*math.sin(az)*math.cos(el), 3.2 + R*0.85*math.sin(el)), bosses=0.03)
    return a.objet()

# les versions allégées, pour les grands bois de la carte (plus de mille arbres)
def chene_l():
    a = Arbre("chene_l", 11); a.cone("tronc", 0.5, 0.26, 3.2, cotes=5)
    for (x, y, z, r, m) in [(-1.3, 0.3, 4.4, 1.5, "vert1"), (1.3, -0.4, 4.5, 1.55, "vert1"), (0, 0.2, 5.6, 1.9, "vert2"), (0.5, -0.2, 6.6, 1.1, "vert3")]: a.boule(m, r, (x, y, z), (1, 1, 0.82))
    return a.objet()
def sapin_l():
    a = Arbre("sapin_l", 12); a.cone("tronc_sombre", 0.3, 0.2, 1.5, cotes=5)
    for i, (z, r, h) in enumerate([(1.0, 2.0, 2.9), (2.9, 1.45, 2.6), (4.7, 0.9, 2.8)]): a.cone("sapin%d" % (i+1), r, 0, h, (0, 0, z), (0, 0, i*0.5), 6)
    return a.objet()
def bouleau_l():
    a = Arbre("bouleau_l", 13); a.cone("bouleau", 0.32, 0.12, 5.9, (0, 0, 0), (0, 0.07, 0), 5)
    for z in (1.4, 2.8): a.cone("bouleau_marque", 0.27 - 0.03*z, 0.27 - 0.03*z, 0.12, (0.07*z, 0, z), (0, 0.07, 0), 5)
    for (x, y, z, r, m) in [(0.9, 0.4, 4.6, 1.0, "bouleau1"), (-0.6, 0, 5.2, 0.95, "bouleau1"), (0.3, 0.1, 6.2, 1.15, "bouleau2"), (0.4, 0, 7.4, 0.7, "bouleau1")]: a.boule(m, r, (x, y, z), (0.95, 0.95, 1.1))
    return a.objet()
ARBRES = [chene(), sapin(), bouleau(), baobab(), pommier()]
LEGERS = [chene_l(), sapin_l(), bouleau_l()]
for o in LEGERS: o.hide_render = True
if __name__ == "__main__":
    # l'export pour le jeu : des triangles, une couleur par triangle
    sortie = {}
    for o in ARBRES + LEGERS:
        me = o.data; P = []; C = []
        for f in me.polygons:
            for i in f.vertices: v = me.vertices[i].co; P += [round(v.x, 3), round(v.z, 3), round(-v.y, 3)]        # Blender (z en haut) → jeu (y en haut)
            C.append(f.material_index)
        sortie[o.name] = {"p": P, "c": C}; print(o.name, len(me.polygons), "triangles")
    open("modeles-arbres.js", "w").write("// Fait avec Blender par cao/arbres.py — ne pas modifier à la main\nwindow.MODELES_ARBRES = " + json.dumps({"couleurs": [[round(x, 3) for x in COUL[n]] for n in NOMS], "arbres": sortie}, separators=(",", ":")) + ";\n")
    if len(sys.argv) > 1:
        sc = bpy.context.scene
        for i, o in enumerate(ARBRES): o.location = ((i-2)*5.6, 0, 0)
        bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=60); me = bpy.data.meshes.new("sol"); bm.to_mesh(me)
        ms = bpy.data.materials.new("sol"); ms.use_nodes = True; ms.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.36, 0.66, 0.2, 1); me.materials.append(ms)
        sc.collection.objects.link(bpy.data.objects.new("sol", me))
        so = bpy.data.lights.new("soleil", "SUN"); so.energy = 2.3; so.angle = 0.05; os_ = bpy.data.objects.new("soleil", so); os_.rotation_euler = (0.85, 0.1, -0.6); sc.collection.objects.link(os_)
        w = bpy.data.worlds.new("ciel"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.62, 0.8, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.45; sc.world = w
        cam = bpy.data.cameras.new("cam"); cam.lens = 40; oc = bpy.data.objects.new("cam", cam); oc.location = (4, -36, 8); sc.collection.objects.link(oc); sc.camera = oc
        d = Vector((0, 0, 3.3)) - oc.location; oc.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 20; sc.cycles.use_denoising = False; sc.render.threads_mode = "FIXED"; sc.render.threads = 2
        sc.render.resolution_x = 1300; sc.render.resolution_y = 560; sc.view_settings.view_transform = "Standard"
        try:
            sc.render.use_freestyle = True; ls = sc.view_layers[0].freestyle_settings.linesets.new("encre"); ls.linestyle.thickness = 2.2; ls.linestyle.color = (0.1, 0.09, 0.07)
            ls.select_silhouette = True; ls.select_border = True; ls.select_crease = True; sc.view_layers[0].freestyle_settings.crease_angle = math.radians(120)
        except Exception as e: print("pas de trait")
        sc.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True)
