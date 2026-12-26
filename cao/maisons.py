# Les maisons de « La ferme de Théo », faites avec Blender (bpy). Elles remplacent le modèle importé.
# Lancer : python maisons.py [image.png]   → écrit modeles-maisons.js. La façade regarde vers z positif ; les murs font 5,8 m de côté.
import sys, math, json
import machines as M
from machines import Machine, bpy, bmesh, Vector
PLUS = {"mur_creme": (0.95, 0.90, 0.78), "mur_blanc": (0.96, 0.96, 0.93), "mur_jaune": (0.95, 0.82, 0.50), "pierre": (0.60, 0.58, 0.54), "tuile": (0.78, 0.30, 0.20), "tuile_fonce": (0.62, 0.22, 0.15),
        "ardoise": (0.30, 0.36, 0.44), "ardoise_fonce": (0.23, 0.28, 0.35), "toit_brun": (0.50, 0.33, 0.22), "toit_brun_fonce": (0.40, 0.26, 0.17), "vitre": (0.62, 0.84, 0.95), "blanc": (0.98, 0.98, 0.96),
        "porte": (0.45, 0.28, 0.15), "volet_rouge": (0.72, 0.20, 0.17), "volet_bleu": (0.20, 0.42, 0.70), "volet_vert": (0.22, 0.52, 0.30), "brique": (0.66, 0.36, 0.26), "fleur": (0.93, 0.35, 0.50), "feuille": (0.30, 0.62, 0.25)}
for n, c in PLUS.items():
    if n in M.COUL: continue
    M.COUL[n] = c; M.NOMS.append(n); m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes.get("Principled BSDF"); b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = 0.9; M.MATS[n] = m

def fenetre(m, x, y, z, volet, cote=None, l=1.0, h=1.1, fleurs=False):       # sur la façade (cote None) ou sur un mur de côté (cote = -1 ou 1)
    if cote is None:
        m.boite("blanc", l + 0.2, h + 0.2, 0.08, x, y, z); m.boite("vitre", l, h, 0.1, x, y, z + 0.02); m.boite("blanc", 0.06, h, 0.12, x, y, z + 0.02); m.boite("blanc", l, 0.06, 0.12, x, y, z + 0.02)
        for s in (-1, 1): m.boite(volet, 0.34, h + 0.1, 0.07, x + s*(l/2 + 0.3), y, z + 0.01)
        m.boite("pierre", l + 0.5, 0.1, 0.22, x, y - h/2 - 0.12, z + 0.06)
        if fleurs:
            m.boite("porte", l + 0.2, 0.2, 0.26, x, y - h/2 - 0.02, z + 0.2); m.boite("feuille", l + 0.1, 0.14, 0.2, x, y - h/2 + 0.14, z + 0.2)
            for k in range(4): m.boite("fleur", 0.14, 0.14, 0.14, x - l/2 + 0.15 + k*(l - 0.3)/3, y - h/2 + 0.25, z + 0.24)
    else:
        m.boite("blanc", 0.08, h + 0.2, l + 0.2, x, y, z); m.boite("vitre", 0.1, h, l, x + cote*0.02, y, z); m.boite("blanc", 0.12, h, 0.06, x + cote*0.02, y, z)
        for s in (-1, 1): m.boite(volet, 0.07, h + 0.1, 0.34, x + cote*0.01, y, z + s*(l/2 + 0.3))
def porte(m, x, z, h=2.05):
    m.boite("blanc", 1.3, h + 0.15, 0.08, x, h/2 + 0.07, z); m.boite("porte", 1.05, h, 0.12, x, h/2, z + 0.02); m.boite("jaune", 0.08, 0.08, 0.1, x + 0.36, 1.0, z + 0.08)
    m.boite("pierre", 1.6, 0.16, 0.7, x, 0.08, z + 0.35)
def toit(m, clair, fonce, bas, haut, demi=3.45, large=6.7, mur=None):       # deux pans, le faîtage dans la largeur, et les pignons sous le toit
    if mur: m.profil(mur, [(-2.9, bas - 0.05), (2.9, bas - 0.05), (0, haut - 0.22)], -2.9, 2.9)
    for s in (-1, 1):
        m.barre(clair, 0.2, (0, haut, 0), (0, bas - 0.25, s*demi), large=large)
        for k in range(1, 4): m.barre(fonce, 0.04, (0, haut + 0.11 - (haut - bas + 0.25)*k/4, s*demi*k/4 - s*0.25), (0, haut + 0.11 - (haut - bas + 0.25)*k/4 - 0.02, s*demi*k/4 + s*0.25), large=large + 0.02)   # des rangs de tuiles
    m.boite(fonce, large + 0.1, 0.22, 0.34, 0, haut + 0.06, 0)
def cheminee(m, x, z, bas, haut):
    m.boite("brique", 0.7, haut - bas, 0.7, x, (bas + haut)/2, z); m.boite("pierre", 0.86, 0.14, 0.86, x, haut + 0.05, z); m.boite("noir", 0.4, 0.16, 0.4, x, haut + 0.18, z)

def maison1():                        # la chaumière : un étage, murs crème, tuiles rouges, volets rouges
    m = Machine("maison1")
    m.boite("pierre", 5.96, 0.5, 5.96, 0, 0.25, 0); m.boite("mur_creme", 5.8, 2.7, 5.8, 0, 1.75, 0)
    toit(m, "tuile", "tuile_fonce", 3.1, 5.5, mur="mur_creme"); cheminee(m, 1.7, -1.0, 4.0, 6.0)
    porte(m, 0.9, 2.97); fenetre(m, -1.35, 1.8, 2.9, "volet_rouge", fleurs=True)
    fenetre(m, -2.9, 1.8, 0.3, "volet_rouge", cote=-1); fenetre(m, 2.9, 1.8, -0.4, "volet_rouge", cote=1)
    m.boite("blanc", 0.08, 0.7, 0.7, -2.92, 4.05, 0); m.boite("vitre", 0.1, 0.5, 0.5, -2.94, 4.05, 0); m.boite("blanc", 0.08, 0.7, 0.7, 2.92, 4.05, 0); m.boite("vitre", 0.1, 0.5, 0.5, 2.94, 4.05, 0)
    m.boite("porte", 0.5, 0.5, 0.5, 2.35, 0.25, 3.2); m.boite("porte", 0.4, 0.4, 0.4, 2.4, 0.7, 3.15)       # deux caisses devant
    return m
def maison2():                        # la maison de village : deux étages, murs blancs, ardoises, volets bleus
    m = Machine("maison2")
    m.boite("pierre", 5.96, 0.5, 5.96, 0, 0.25, 0); m.boite("mur_blanc", 5.8, 4.7, 5.8, 0, 2.75, 0)
    m.boite("pierre", 5.9, 0.12, 5.9, 0, 2.95, 0)
    toit(m, "ardoise", "ardoise_fonce", 5.1, 7.6, mur="mur_blanc"); cheminee(m, -1.8, 0.9, 6.0, 8.1)
    porte(m, 0, 2.97); m.barre("ardoise", 0.1, (0, 2.75, 2.95), (0, 2.45, 3.75), large=1.9)                    # un petit auvent au-dessus de la porte
    for x in (-1.85, 1.85): fenetre(m, x, 1.75, 2.9, "volet_bleu", l=0.85); fenetre(m, x, 4.05, 2.9, "volet_bleu", l=0.85, fleurs=x < 0)
    fenetre(m, 0, 4.05, 2.9, "volet_bleu", l=0.85)
    for c in (-1, 1): fenetre(m, c*2.9, 1.75, 0, "volet_bleu", cote=c); fenetre(m, c*2.9, 4.05, 0, "volet_bleu", cote=c)
    return m
def maison3():                        # la longère : basse, murs jaunes, toit brun, volets verts, une lucarne
    m = Machine("maison3")
    m.boite("pierre", 5.96, 0.7, 5.96, 0, 0.35, 0); m.boite("mur_jaune", 5.8, 2.3, 5.8, 0, 1.75, 0)
    for x in (-2.9, 2.9):
        for z in (-2.9, 2.9): m.boite("pierre", 0.5, 2.9, 0.5, x*0.985, 1.45, z*0.985)                        # des pierres d'angle
    toit(m, "toit_brun", "toit_brun_fonce", 2.9, 4.9, mur="mur_jaune"); cheminee(m, 0, -0.9, 4.0, 5.5)
    m.boite("mur_jaune", 1.5, 1.0, 1.3, -1.2, 3.95, 2.0); m.boite("blanc", 1.0, 0.8, 0.08, -1.2, 3.95, 2.66); m.boite("vitre", 0.8, 0.6, 0.1, -1.2, 3.95, 2.68)      # la lucarne
    m.boite("toit_brun_fonce", 1.9, 0.14, 1.7, -1.2, 4.52, 2.1, rx=0.12); m.boite("toit_brun", 1.6, 0.1, 1.5, -1.2, 4.62, 2.1, rx=0.12)
    porte(m, -1.2, 2.97, 1.95); fenetre(m, 1.3, 1.75, 2.9, "volet_vert", l=1.3, fleurs=True)
    fenetre(m, -2.9, 1.75, -0.6, "volet_vert", cote=-1); fenetre(m, 2.9, 1.75, 0.6, "volet_vert", cote=1)
    for k, (y, dz) in enumerate([(0.2, 0), (0.2, 0.42), (0.2, 0.84), (0.56, 0.21), (0.56, 0.63)]): m.cyl("porte", 0.2, 1.1, 2.3, y, 3.25 + dz - 0.4, cotes=6)   # un tas de bûches
    return m

MAISONS = [maison1(), maison2(), maison3()]
if __name__ == "__main__":
    sortie = {}
    for k, m in enumerate(MAISONS):
        m.objets((k - 1)*9.5, 0); pieces = []; total = 0
        for p in m.pieces:
            me = p["me"]; P = []; C = []; o = p["o"]
            for f in me.polygons:
                for i in f.vertices: v = me.vertices[i].co; P += [round(v.x - o[0], 3), round(v.z - o[1], 3), round(-v.y - o[2], 3)]
                C.append(f.material_index)
            total += len(C); pieces.append({"n": p["n"], "o": [round(x, 3) for x in o], "r": p["r"], "t": p["t"], "p": P, "c": C})
        sortie[m.nom] = pieces; print(m.nom, total, "triangles")
    open("modeles-maisons.js", "w").write("// Fait avec Blender par cao/maisons.py — ne pas modifier à la main\nwindow.MODELES_MAISONS = " + json.dumps({"couleurs": [[round(x, 3) for x in M.COUL[n]] for n in M.NOMS], "machines": sortie}, separators=(",", ":")) + ";\n")
    if len(sys.argv) > 1:
        sc = bpy.context.scene
        bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=80); me = bpy.data.meshes.new("sol"); bm.to_mesh(me)
        ms = bpy.data.materials.new("sol"); ms.use_nodes = True; ms.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.36, 0.62, 0.22, 1); me.materials.append(ms)
        sc.collection.objects.link(bpy.data.objects.new("sol", me))
        so = bpy.data.lights.new("soleil", "SUN"); so.energy = 2.4; so.angle = 0.05; os_ = bpy.data.objects.new("soleil", so); os_.rotation_euler = (0.9, 0.1, -0.5); sc.collection.objects.link(os_)
        w = bpy.data.worlds.new("ciel"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.62, 0.8, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.5; sc.world = w
        cam = bpy.data.cameras.new("cam"); cam.lens = 34; oc = bpy.data.objects.new("cam", cam); oc.location = (7, -27, 8.5); sc.collection.objects.link(oc); sc.camera = oc
        d = Vector((0, 0, 3.0)) - oc.location; oc.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 20; sc.cycles.use_denoising = False; sc.render.threads_mode = "FIXED"; sc.render.threads = 2
        sc.render.resolution_x = 1400; sc.render.resolution_y = 640; sc.view_settings.view_transform = "Standard"
        try:
            sc.render.use_freestyle = True; ls = sc.view_layers[0].freestyle_settings.linesets.new("encre"); ls.linestyle.thickness = 1.6; ls.linestyle.color = (0.1, 0.09, 0.07)
            ls.select_silhouette = True; ls.select_border = True; ls.select_crease = True; sc.view_layers[0].freestyle_settings.crease_angle = math.radians(120)
        except Exception: print("pas de trait")
        sc.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True)
