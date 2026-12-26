# Les outils du tracteur et l'abatteuse de « La ferme de Théo », faits avec Blender (bpy).
# Lancer : python machines.py [image.png]   → écrit modeles-machines.js (et une image si on donne un nom)
# On dessine dans le repère du jeu : x vers la droite, y vers le haut, z vers l'arrière (l'attelage est en z = 0).
import bpy, bmesh, math, sys, json
from mathutils import Matrix, Vector, Euler
bpy.ops.wm.read_factory_settings(use_empty=True)
COUL = {"acier": (0.30, 0.35, 0.40), "acier_clair": (0.62, 0.66, 0.70), "noir": (0.10, 0.10, 0.11), "rouge": (0.80, 0.20, 0.15), "rouge_fonce": (0.56, 0.15, 0.11),
        "jaune": (0.96, 0.74, 0.10), "jaune_fonce": (0.80, 0.58, 0.05), "vert": (0.18, 0.60, 0.30), "vert_fonce": (0.12, 0.44, 0.22), "bois": (0.62, 0.43, 0.24),
        "bois_fonce": (0.48, 0.32, 0.17), "creme": (0.93, 0.90, 0.82), "bleu": (0.16, 0.42, 0.78), "feu": (0.95, 0.25, 0.2), "phare": (1.0, 0.95, 0.7), "bleu_fonce": (0.10, 0.28, 0.56), "vitre": (0.62, 0.84, 0.95),
        "pelage": (0.97, 0.96, 0.92), "tache": (0.16, 0.15, 0.15), "rose": (0.95, 0.66, 0.70), "laine": (0.96, 0.94, 0.87), "laine_ombre": (0.88, 0.85, 0.76), "corne": (0.90, 0.85, 0.72), "sabot": (0.27, 0.22, 0.19), "blanc_oeil": (1.0, 1.0, 1.0)}
NOMS = list(COUL); MATS = {}
for n, c in COUL.items():
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes.get("Principled BSDF"); b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = 0.85; MATS[n] = m
VERS_BLENDER = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))      # jeu (x, y, z) → Blender (x, -z, y)
AXES = {"z": Matrix.Identity(4), "x": Euler((0, math.pi/2, 0)).to_matrix().to_4x4(), "y": Euler((-math.pi/2, 0, 0)).to_matrix().to_4x4()}

class Machine:
    def __init__(self, nom): self.nom = nom; self.pieces = []; self.piece("fixe")
    def piece(self, nom, pivot=(0, 0, 0), rayon=0, tours=0):      # ce qui suit va dans cette pièce ; roue : tourne selon la route ; rotor : tourne quand on avance
        self.bm = bmesh.new(); self.pivot = Vector(pivot); self.pieces.append({"n": nom, "o": list(pivot), "r": rayon, "t": tours, "bm": self.bm})
    def _pose(self, verts, mat, m):
        vs = set(verts)
        for v in verts: v.co = VERS_BLENDER @ (m @ v.co)
        for f in self.bm.faces:
            if all(v in vs for v in f.verts): f.material_index = NOMS.index(mat)
    def boite(self, mat, sx, sy, sz, x, y, z, rx=0, ry=0, rz=0):
        g = bmesh.ops.create_cube(self.bm, size=1)
        self._pose(g["verts"], mat, Matrix.Translation((x, y, z)) @ Euler((rx, ry, rz)).to_matrix().to_4x4() @ Matrix.Diagonal((sx, sy, sz, 1)))
    def cyl(self, mat, r, l, x, y, z, axe="x", cotes=10, r2=None, rx=0, ry=0, rz=0):
        g = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=cotes, radius1=r, radius2=r if r2 is None else max(r2, 0.001), depth=l)
        self._pose(g["verts"], mat, Matrix.Translation((x, y, z)) @ Euler((rx, ry, rz)).to_matrix().to_4x4() @ AXES[axe])
    def boule(self, mat, r, x, y, z, ex=1, ey=1, ez=1, tour=0, fin=1, rx=0, rz=0):      # une boule à facettes, qu'on peut étirer et pencher
        g = bmesh.ops.create_icosphere(self.bm, subdivisions=fin, radius=1)
        self._pose(g["verts"], mat, Matrix.Translation((x, y, z)) @ Euler((rx, tour, rz)).to_matrix().to_4x4() @ Matrix.Diagonal((r*ex, r*ey, r*ez, 1)))
    def barre(self, mat, section, a, b, large=None):                     # une barre droite du point a au point b
        a, b = Vector(a), Vector(b); d = b - a; q = Vector((0, 0, 1)).rotation_difference(d.normalized())
        g = bmesh.ops.create_cube(self.bm, size=1)
        self._pose(g["verts"], mat, Matrix.Translation((a + b)/2) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((large or section, section, d.length, 1)))
    def profil(self, mat, pts, x0, x1):                                  # une forme dessinée de côté (z, y), épaisse de x0 à x1
        A = [self.bm.verts.new((x0, y, z)) for z, y in pts]; B = [self.bm.verts.new((x1, y, z)) for z, y in pts]; n = len(pts)
        self.bm.faces.new(A); self.bm.faces.new(B[::-1])
        for i in range(n): self.bm.faces.new((A[i], B[i], B[(i+1) % n], A[(i+1) % n]))
        self._pose(A + B, mat, Matrix.Identity(4))
    def roue(self, x, z, r, l, jante="jaune", nom="roue"):               # une roue qui tourne : le pneu, la jante, le moyeu
        self.piece(nom, (x, r, z), rayon=r); s = 1 if x >= 0 else -1
        self.cyl("noir", r, l, x, r, z, cotes=12); self.cyl(jante, r*0.58, l + 0.06, x, r, z, cotes=8); self.cyl("acier", r*0.2, l + 0.14, x, r, z, cotes=6)
        for k in range(4): self.boite("noir", l*0.5, r*0.16, r*0.16, x + s*l*0.3, r + math.cos(k*1.571)*r*0.92, z + math.sin(k*1.571)*r*0.92)     # des crampons : on voit la roue tourner
        self.suite()
    def suite(self): self.bm = self.pieces[0]["bm"]; self.pivot = Vector((0, 0, 0))
    def attelage(self, y=0.85, large=1.5):                                # le triangle d'attelage, à l'avant
        self.boite("acier", 0.22, 0.22, 0.9, 0, y, 0.45); self.boite("acier", large, 0.14, 0.14, 0, y - 0.2, 0.85)
        for s in (-1, 1): self.barre("acier", 0.1, (s*large/2, y - 0.2, 0.85), (0, y + 0.55, 0.85))
    def objets(self, dx=0, dz=0):
        out = []
        for p in self.pieces:
            bmesh.ops.recalc_face_normals(p["bm"], faces=p["bm"].faces[:]); bmesh.ops.triangulate(p["bm"], faces=p["bm"].faces[:])
            # chaque volume fermé regarde vers l'extérieur : sinon le jeu, qui ne dessine que l'endroit des faces, montrerait l'intérieur
            bm = p["bm"]; vus = set()
            for f0 in bm.faces[:]:
                if f0 in vus: continue
                ile = []; pile = [f0]; vus.add(f0)
                while pile:
                    f = pile.pop(); ile.append(f)
                    for e in f.edges:
                        for g in e.link_faces:
                            if g not in vus: vus.add(g); pile.append(g)
                if all(e.is_manifold for f in ile for e in f.edges) and sum(f.verts[0].co.dot(f.verts[1].co.cross(f.verts[2].co)) for f in ile) < 0: bmesh.ops.reverse_faces(bm, faces=ile)
            me = bpy.data.meshes.new(self.nom + "." + p["n"]); p["bm"].to_mesh(me)
            for n in NOMS: me.materials.append(MATS[n])
            o = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(o); o.location = (dx, -dz, 0); p["me"] = me; out.append(o)
        return out

def charrue():
    m = Machine("charrue"); m.attelage()
    b = 0.36; m.boite("acier", 5.9, 0.26, 0.26, 0, 1.0, 2.1, ry=b)                         # la grande poutre, en biais
    m.barre("acier", 0.16, (0, 0.85, 0.9), (0, 1.0, 2.1)); m.barre("acier", 0.1, (0, 1.4, 0.85), (0, 1.1, 2.1))
    for i in range(6):
        t = -2.5 + i; x = t*math.cos(b); z = 2.1 - t*math.sin(b)
        m.boite("acier", 0.12, 0.8, 0.22, x, 0.6, z + 0.2)                                   # l'étançon
        m.boite("rouge", 0.09, 0.62, 1.05, x + 0.14, 0.4, z + 0.62, rx=0, ry=0.5, rz=0.3)    # le versoir, qui retourne la terre
        m.boite("acier_clair", 0.1, 0.12, 0.5, x - 0.05, 0.1, z + 0.3, ry=0.5)               # le soc
        m.cyl("acier_clair", 0.27, 0.05, x - 0.12, 0.3, z - 0.35, cotes=10)                  # le coutre rond
        m.boite("acier", 0.07, 0.6, 0.07, x - 0.12, 0.62, z - 0.25, rx=-0.3)
    m.barre("acier", 0.12, (2.35, 1.0, 1.2), (2.9, 0.5, 2.7)); m.roue(2.95, 2.75, 0.46, 0.24)
    return m
def semoir():
    m = Machine("semoir"); m.attelage()
    m.boite("acier", 6.0, 0.2, 0.26, 0, 0.7, 1.1); m.barre("acier", 0.16, (0, 0.85, 0.9), (0, 0.8, 1.2))
    m.profil("jaune", [(0.75, 1.8), (2.0, 1.8), (1.7, 0.95), (1.0, 0.95)], -2.9, 2.9)       # la trémie à graines
    m.boite("noir", 5.7, 0.04, 1.1, 0, 1.81, 1.375)                                            # le fond de la trémie, ouverte : on voit les graines
    for z in (0.78, 1.97): m.boite("jaune", 5.92, 0.34, 0.07, 0, 1.95, z)
    for s in (-1, 1): m.boite("jaune", 0.07, 0.34, 1.26, s*2.925, 1.95, 1.375)
    m.boite("bleu", 5.92, 0.09, 1.2, 0, 2.62, 2.2, rx=-1.2)                                    # le couvercle, relevé vers l'arrière
    for s in (-1, 1): m.boite("jaune_fonce", 0.08, 0.95, 1.3, s*2.94, 1.38, 1.37)
    for i in range(13):
        x = -2.7 + i*0.45
        m.barre("noir", 0.07, (x, 0.95, 1.5), (x, 0.3, 2.0)); m.boite("acier", 0.05, 0.42, 0.05, x, 0.24, 2.6, rx=0.6)
    m.boite("acier", 5.7, 0.06, 0.5, 0, 0.98, 2.35)                                           # la passerelle
    for x in (-2.8, -1.4, 0, 1.4, 2.8): m.boite("acier", 0.06, 0.62, 0.06, x, 1.3, 2.58)
    m.boite("acier", 5.7, 0.06, 0.06, 0, 1.62, 2.58); m.boite("acier", 5.7, 0.08, 0.08, 0, 0.45, 2.5)
    m.piece("rotor", (0, 0.26, 2.05), rayon=0.26)                                             # la rangée de disques qui ouvrent le sillon
    for i in range(13):
        x = -2.7 + i*0.45; m.cyl("acier_clair", 0.26, 0.05, x, 0.26, 2.05, cotes=8); m.boite("acier", 0.07, 0.1, 0.5, x, 0.26, 2.05)
    m.suite(); m.roue(-3.2, 1.2, 0.5, 0.26); m.roue(3.2, 1.2, 0.5, 0.26)
    return m
def faucheuse():
    m = Machine("faucheuse"); m.attelage()
    m.boite("vert_fonce", 0.7, 0.55, 0.7, 0, 0.95, 1.05); m.barre("acier", 0.16, (0, 0.85, 0.5), (0, 0.9, 1.1))
    m.boite("vert", 6.2, 0.12, 1.45, 0, 0.26, 1.85); m.boite("vert", 6.2, 1.05, 0.12, 0, 0.8, 1.16)       # la table et le fond
    m.boite("vert_fonce", 6.2, 0.1, 0.3, 0, 1.36, 1.25)
    for x in (-1.2, 1.2): m.boite("vert_fonce", 0.14, 0.6, 0.14, x, 1.14, 1.0)                 # la benne à grain, au-dessus de l'attelage : ouverte, on voit la récolte
    m.boite("vert_fonce", 3.3, 0.08, 1.3, 0, 1.44, 1.0); m.boite("noir", 3.05, 0.04, 1.1, 0, 1.5, 1.0)
    for z in (0.39, 1.61): m.boite("vert", 3.3, 0.8, 0.08, 0, 1.84, z)
    for s in (-1, 1): m.boite("vert", 0.08, 0.8, 1.3, s*1.61, 1.84, 1.0)
    m.boite("jaune", 3.34, 0.07, 0.1, 0, 2.26, 0.39); m.boite("jaune", 3.34, 0.07, 0.1, 0, 2.26, 1.61)
    for s in (-1, 1):
        m.profil("vert_fonce", [(1.1, 0.2), (1.1, 1.4), (1.7, 1.4), (3.0, 0.2)], s*3.1 - 0.06, s*3.1 + 0.06)   # les diviseurs, en pointe
        m.barre("acier", 0.1, (s*3.0, 1.35, 1.25), (s*3.0, 1.1, 2.3))
    m.cyl("jaune", 0.27, 5.9, 0, 0.62, 1.55, cotes=8)                                       # la vis qui ramène la récolte au milieu
    for i in range(12): m.boite("jaune_fonce", 0.05, 0.72, 0.06, -2.75 + i*0.5, 0.62, 1.55, rx=i*0.9)
    m.boite("acier_clair", 6.2, 0.05, 0.22, 0, 0.21, 2.62)                                    # la barre de coupe et ses dents
    for i in range(21): m.boite("jaune", 0.12, 0.04, 0.2, -3.0 + i*0.3, 0.22, 2.78, ry=0.785)
    m.piece("rotor", (0, 1.1, 2.3), tours=3.2)                                                # le rabatteur : il tourne et couche les tiges vers la table
    m.cyl("acier", 0.08, 5.9, 0, 1.1, 2.3, cotes=6)
    for s in (-1, 1): m.cyl("rouge_fonce", 0.62, 0.06, s*2.92, 1.1, 2.3, cotes=5)
    for k in range(5):
        a = k*2*math.pi/5; y = 1.1 + math.cos(a)*0.58; z = 2.3 + math.sin(a)*0.58
        m.boite("rouge", 5.8, 0.08, 0.08, 0, y, z)
        for i in range(9): m.barre("acier_clair", 0.035, (-2.6 + i*0.65, y, z), (-2.6 + i*0.65, 1.1 + math.cos(a)*0.84, 2.3 + math.sin(a)*0.84))
    m.suite(); m.roue(-2.3, 1.45, 0.3, 0.2, "vert_fonce"); m.roue(2.3, 1.45, 0.3, 0.2, "vert_fonce")
    return m
def presse():
    m = Machine("presse")
    m.boite("acier", 0.2, 0.2, 1.5, 0, 0.8, 0.7); m.barre("acier", 0.14, (0, 0.8, 1.0), (0, 1.1, 1.5))
    m.boite("rouge", 2.0, 1.25, 1.2, 0, 1.3, 1.75)                                            # l'avant, où la paille entre
    def coque(mat, d0, d1, r0=1.02, r1=1.15, demi=1.0):       # un morceau de la chambre ronde (angles en degrés : 0 = l'arrière, 90 = le dessus, 180 = l'avant)
        K = 10; A = []; B = []
        for j in range(K + 1):
            f = math.radians(d0 + (d1 - d0)*j/K); c, si = math.cos(f), math.sin(f)
            A.append([m.bm.verts.new((x, 1.6 + si*r1, 2.75 + c*r1)) for x in (-demi, demi)] + [m.bm.verts.new((x, 1.6 + si*r0, 2.75 + c*r0)) for x in (demi, -demi)])
        for j in range(K):
            for q in range(4): m.bm.faces.new((A[j][q], A[j][(q+1) % 4], A[j+1][(q+1) % 4], A[j+1][q]))
        m.bm.faces.new(A[0][::-1]); m.bm.faces.new(A[K])
        m._pose([v for l in A for v in l], mat, Matrix.Identity(4))
    coque("rouge", 88, 292)                                                                    # la moitié avant de la chambre, fixe
    for s in (-1, 1): m.cyl("rouge_fonce", 0.92, 0.08, s*1.02, 1.6, 2.75, cotes=12); m.cyl("jaune", 0.2, 0.1, s*1.06, 1.6, 2.75, cotes=6)
    m.boite("rouge_fonce", 2.04, 0.16, 0.5, 0, 2.72, 2.55)
    m.piece("capot", (0, 2.75, 2.75))                                                          # la porte arrière : elle se lève pour laisser sortir le ballot
    coque("rouge", -68, 88); m.boite("rouge_fonce", 2.04, 1.0, 0.1, 0, 1.45, 3.93, rx=-0.1)
    for s in (-1, 1): m.boite("feu", 0.22, 0.14, 0.05, s*0.8, 1.2, 3.99); m.barre("acier_clair", 0.07, (s*1.06, 2.6, 2.9), (s*1.06, 1.3, 3.75))
    m.suite()
    m.boite("creme", 1.7, 0.34, 0.55, 0, 2.08, 1.6); m.boite("noir", 1.72, 0.08, 0.57, 0, 2.08, 1.6)                          # le rouleau de filet
    m.boite("acier", 2.3, 0.14, 0.14, 0, 0.62, 2.55)
    m.piece("rotor", (0, 0.42, 1.2), tours=5)                                                 # le ramasseur : ses dents attrapent la paille au sol
    m.cyl("jaune", 0.26, 2.2, 0, 0.42, 1.2, cotes=6)
    for k in range(6):
        a = k*math.pi/3
        for i in range(8): m.barre("acier_clair", 0.035, (-0.95 + i*0.27, 0.42 + math.cos(a)*0.2, 1.2 + math.sin(a)*0.2), (-0.95 + i*0.27, 0.42 + math.cos(a)*0.44, 1.2 + math.sin(a)*0.44))
    m.suite(); m.roue(-1.25, 2.55, 0.56, 0.32); m.roue(1.25, 2.55, 0.56, 0.32)
    return m
def remorque():
    m = Machine("remorque")
    m.boite("acier", 0.2, 0.2, 1.0, 0, 0.8, 0.5)
    for s in (-1, 1): m.barre("acier", 0.12, (0, 0.8, 0.2), (s*0.7, 0.86, 1.0)); m.boite("acier", 0.14, 0.2, 3.5, s*0.7, 0.86, 2.3)
    m.boite("bois", 2.4, 0.14, 3.72, 0, 1.05, 2.25)                                           # le plancher
    for s in (-1, 1):
        m.boite("vert", 0.1, 0.58, 3.72, s*1.2, 1.42, 2.25); m.boite("vert_fonce", 0.12, 0.06, 3.72, s*1.2, 1.42, 2.25); m.boite("vert_fonce", 0.14, 0.08, 3.76, s*1.2, 1.73, 2.25)
        for z in (0.42, 1.65, 2.85, 4.08): m.boite("acier", 0.13, 0.86, 0.13, s*1.22, 1.38, z)
        m.boite("acier", 0.4, 0.06, 1.4, s*1.33, 1.2, 2.6); m.boite("feu", 0.2, 0.14, 0.05, s*0.9, 0.92, 4.14)
    m.boite("vert", 2.4, 0.9, 0.1, 0, 1.58, 0.42); m.boite("vert_fonce", 2.44, 0.08, 0.14, 0, 2.05, 0.42); m.boite("vert", 2.4, 0.5, 0.1, 0, 1.38, 4.08)
    for x in (-0.8, 0, 0.8): m.boite("acier", 0.08, 0.7, 0.08, x, 2.4, 0.42)                  # la ridelle avant, pour retenir les ballots
    m.boite("acier", 1.8, 0.08, 0.08, 0, 2.75, 0.42)
    m.roue(-1.33, 2.6, 0.56, 0.3, "vert_fonce"); m.roue(1.33, 2.6, 0.56, 0.3, "vert_fonce")
    return m
def betaillere():
    m = Machine("betaillere")
    m.boite("acier", 0.2, 0.2, 1.0, 0, 0.8, 0.5)
    for s in (-1, 1): m.barre("acier", 0.12, (0, 0.8, 0.2), (s*0.7, 0.86, 1.0)); m.boite("acier", 0.14, 0.2, 4.0, s*0.7, 0.86, 2.55)
    m.boite("bois", 2.4, 0.14, 4.2, 0, 1.05, 2.5)
    for s in (-1, 1):
        m.boite("rouge", 0.1, 0.5, 4.2, s*1.2, 1.37, 2.5)                                    # le bas plein, puis des planches avec des jours pour voir les animaux
        for h in (1.85, 2.28): m.boite("rouge", 0.08, 0.2, 4.2, s*1.2, h, 2.5)
        for z in (0.45, 1.8, 3.2, 4.55): m.boite("acier", 0.13, 1.6, 0.13, s*1.2, 1.92, z)
        m.boite("creme", 0.8, 0.1, 4.5, s*0.92, 2.72, 2.5, rz=-s*0.28)
        m.boite("acier", 0.42, 0.06, 2.5, s*1.36, 1.14, 2.55); m.boite("feu", 0.2, 0.14, 0.05, s*0.9, 0.9, 4.62)
        m.barre("acier", 0.07, (s*1.15, 1.1, 4.6), (s*1.15, 0.2, 5.85))                      # les bords de la rampe
    m.boite("rouge", 2.4, 1.5, 0.1, 0, 1.87, 0.45); m.boite("creme", 2.42, 0.3, 0.12, 0, 2.0, 0.45)
    m.boite("creme", 1.2, 0.1, 4.5, 0, 2.83, 2.5)                                             # le toit, un peu bombé
    m.boite("bois", 2.2, 0.1, 1.55, 0, 0.62, 5.2, rx=0.55)                                    # la rampe pour monter
    for k in range(4): m.boite("bois_fonce", 2.1, 0.06, 0.08, 0, 0.95 - k*0.19, 4.72 + k*0.31, rx=0.55)
    for s in (-1, 1):
        for z in (2.0, 3.12): m.roue(s*1.36, z, 0.5, 0.28, "rouge_fonce")
    return m
def abatteuse():                                                                               # l'avant est vers z négatif
    m = Machine("abatteuse")
    m.boite("acier", 1.5, 0.55, 4.5, 0, 1.05, 0.6)                                            # le châssis
    m.boite("jaune", 1.72, 0.5, 1.56, 0, 1.56, 0.9)                                           # le bas de la cabine
    for x in (-0.76, 0.76):
        for z in (0.2, 1.6): m.boite("jaune", 0.13, 1.66, 0.13, x, 2.62, z)
    m.boite("jaune", 1.84, 0.14, 1.74, 0, 3.5, 0.9); m.boite("jaune_fonce", 1.9, 0.06, 1.8, 0, 3.41, 0.9)
    for x in (-0.55, 0.55): m.boite("phare", 0.3, 0.16, 0.12, x, 3.66, 0.12); m.boite("noir", 0.36, 0.2, 0.1, x, 3.66, 0.2)
    for x in (-0.5, 0, 0.5): m.boite("noir", 0.05, 1.5, 0.05, x, 2.62, 0.1)                  # la grille qui protège la vitre
    m.boite("jaune", 1.62, 1.05, 1.3, 0, 1.85, 2.35)                                          # le capot du moteur
    m.boite("noir", 1.3, 0.62, 0.06, 0, 1.85, 3.02)
    for k in range(4): m.boite("jaune_fonce", 1.3, 0.05, 0.08, 0, 1.62 + k*0.16, 3.04)
    m.cyl("noir", 0.07, 0.8, 0.55, 2.75, 2.2, axe="y", cotes=6); m.boite("feu", 0.2, 0.14, 0.05, -0.6, 1.5, 3.02); m.boite("feu", 0.2, 0.14, 0.05, 0.6, 1.5, 3.02)
    for k in range(3): m.boite("acier", 0.5, 0.05, 0.22, -1.0, 0.75 + k*0.38, 0.75)          # le marchepied
    m.boite("jaune", 1.62, 0.5, 1.7, 0, 1.52, -0.8)                                           # l'avant, sous la grue
    # la grue, en quatre pièces articulées que le jeu emboîte : la tourelle pivote, les deux bras se lèvent, la tête pend au bout
    m.piece("tourelle", (0, 1.95, -0.8))
    m.cyl("acier", 0.3, 0.5, 0, 1.95, -0.8, axe="y", cotes=8); m.cyl("noir", 0.2, 1.0, 0, 2.6, -0.8, axe="y", cotes=8)
    m.piece("bras1", (0, 2.9, -0.7))
    m.barre("noir", 0.3, (0, 2.9, -0.7), (0, 3.75, -2.1)); m.barre("acier_clair", 0.1, (0, 2.55, -1.0), (0, 3.3, -1.55)); m.cyl("acier", 0.2, 0.36, 0, 3.75, -2.1, cotes=8)
    m.piece("bras2", (0, 3.75, -2.1))
    m.barre("noir", 0.24, (0, 3.75, -2.1), (0, 2.25, -3.2)); m.barre("acier_clair", 0.09, (0, 3.35, -1.95), (0, 2.85, -2.9))
    m.piece("tete", (0, 2.2, -3.2))
    m.cyl("acier", 0.12, 0.3, 0, 2.2, -3.2, axe="y", cotes=6)
    m.boite("rouge", 0.95, 1.2, 0.5, 0, 1.5, -3.2)                                            # la tête d'abattage
    for s in (-1, 1):
        m.boite("rouge_fonce", 0.14, 0.42, 0.6, s*0.5, 1.75, -3.6, ry=s*0.35); m.boite("rouge_fonce", 0.14, 0.42, 0.6, s*0.5, 1.15, -3.6, ry=s*0.35)   # les bras qui serrent le tronc
        m.cyl("noir", 0.17, 0.5, s*0.27, 1.45, -3.5, axe="y", cotes=8)                       # les rouleaux
    m.boite("acier_clair", 0.07, 0.1, 0.95, 0.25, 0.82, -3.55); m.boite("jaune", 0.3, 0.2, 0.3, 0.25, 0.85, -3.1)       # la scie
    m.suite()
    for i, (x, z) in enumerate([(-1.05, 1.3), (1.05, 1.3), (-1.05, -0.2), (1.05, -0.2), (-1.05, -1.4), (1.05, -1.4)]): m.roue(x, z, 0.7, 0.5, "jaune", "roue")
    return m

def camion():                                                                                  # le camion de bois : l'avant est vers z négatif
    m = Machine("camion")
    m.boite("acier", 1.0, 0.32, 7.9, 0, 0.95, 0.35)
    for z in (-1.0, 0.6, 2.3, 4.0): m.boite("acier", 2.2, 0.2, 0.2, 0, 0.95, z)
    m.profil("bleu", [(-3.95, 1.0), (-3.95, 1.9), (-2.95, 2.0), (-2.65, 3.05), (-1.4, 3.05), (-1.4, 1.0)], -1.15, 1.15)      # le capot et la cabine
    m.barre("vitre", 0.06, (0, 2.08, -2.96), (0, 2.92, -2.72), large=2.0)                         # le pare-brise, penché
    for s in (-1, 1):
        m.boite("vitre", 0.06, 0.7, 0.85, s*1.16, 2.5, -2.02); m.boite("bleu_fonce", 0.07, 0.9, 0.06, s*1.17, 1.6, -1.95); m.boite("noir", 0.1, 0.34, 0.2, s*1.34, 2.55, -2.75)
        m.boite("bleu_fonce", 0.5, 0.14, 1.5, s*1.2, 1.32, -2.5); m.boite("bleu_fonce", 0.5, 0.5, 0.12, s*1.2, 1.1, -3.25, rx=0.5); m.boite("bleu_fonce", 0.5, 0.5, 0.12, s*1.2, 1.1, -1.75, rx=-0.5)   # l'aile
        m.boite("phare", 0.36, 0.26, 0.08, s*0.82, 1.55, -3.98); m.boite("acier_clair", 0.42, 0.32, 0.06, s*0.82, 1.55, -3.95)
        m.cyl("acier_clair", 0.08, 2.5, s*0.98, 2.4, -1.22, axe="y", cotes=6); m.cyl("noir", 0.1, 0.2, s*0.98, 3.7, -1.22, axe="y", cotes=6)      # les deux cheminées
        m.cyl("acier_clair", 0.3, 1.1, s*0.9, 0.9, -0.3, axe="z", cotes=8)                         # les réservoirs
        m.boite("feu", 0.3, 0.16, 0.06, s*0.9, 1.0, 4.3); m.boite("noir", 0.6, 0.6, 0.05, s*1.15, 0.6, 3.85)
        m.boite("phare", 0.2, 0.1, 0.2, s*0.6, 3.12, -2.4)
    m.boite("noir", 1.5, 0.62, 0.06, 0, 1.45, -3.97)
    for k in range(5): m.boite("acier_clair", 0.07, 0.6, 0.06, -0.56 + k*0.28, 1.45, -4.0)
    m.boite("acier_clair", 2.5, 0.26, 0.22, 0, 0.85, -4.02); m.boite("bleu_fonce", 2.34, 0.08, 1.7, 0, 3.09, -2.02)
    m.boite("bois", 2.5, 0.16, 5.3, 0, 1.24, 1.7)                                                  # le plateau
    for z in (-0.2, 1.7, 3.6):
        m.boite("acier", 2.66, 0.2, 0.26, 0, 1.4, z)
        for s in (-1, 1): m.boite("acier", 0.14, 1.9, 0.14, s*1.26, 2.3, z); m.boite("jaune", 0.16, 0.22, 0.16, s*1.26, 3.22, z)      # les ranchers qui tiennent les troncs
    for x in (-1.2, -0.6, 0, 0.6, 1.2): m.boite("acier", 0.1, 1.9, 0.1, x, 2.25, -0.95)           # la grille derrière la cabine
    for y in (1.4, 2.25, 3.15): m.boite("acier", 2.5, 0.1, 0.12, 0, y, -0.95)
    for i, (x, z, l) in enumerate([(-1.15, -2.5, 0.42), (1.15, -2.5, 0.42), (-1.12, 1.6, 0.55), (1.12, 1.6, 0.55), (-1.12, 3.0, 0.55), (1.12, 3.0, 0.55)]): m.roue(x, z, 0.6, l, "acier_clair")
    return m
# ----- les véhicules à acheter : l'avant est vers z négatif -----
def quad():
    m = Machine("quad")
    m.boite("acier", 0.5, 0.22, 1.7, 0, 0.5, 0.05)
    m.profil("rouge", [(-1.0, 0.62), (-0.95, 0.9), (-0.45, 1.02), (-0.2, 0.92), (0.75, 0.86), (0.95, 0.7), (0.9, 0.55), (-0.9, 0.5)], -0.3, 0.3)     # le carénage
    m.boite("noir", 0.42, 0.14, 0.85, 0, 0.94, 0.3); m.boite("noir", 0.5, 0.05, 0.4, 0, 0.9, 0.85)                                                   # la selle, le porte-bagages
    for s in (-1, 1):
        m.boite("rouge_fonce", 0.34, 0.08, 0.62, s*0.5, 0.72, -0.62, rx=0.12); m.boite("rouge_fonce", 0.34, 0.08, 0.62, s*0.5, 0.72, 0.62, rx=-0.12)  # les garde-boue
        m.boite("noir", 0.14, 0.06, 0.3, s*0.38, 0.42, 0.1); m.boite("phare", 0.14, 0.1, 0.06, s*0.14, 0.86, -0.99)
        m.cyl("noir", 0.035, 0.22, s*0.36, 1.2, -0.38, cotes=6)
    m.barre("acier", 0.06, (0, 0.95, -0.5), (0, 1.2, -0.38)); m.boite("acier", 0.62, 0.05, 0.05, 0, 1.2, -0.38)                                      # le guidon
    for x, z in ((-0.5, -0.62), (0.5, -0.62), (-0.5, 0.62), (0.5, 0.62)): m.roue(x, z, 0.32, 0.26, "acier_clair")
    return m
def pickup():
    m = Machine("pickup")
    m.profil("bleu", [(-2.45, 0.5), (-2.45, 0.98), (-0.95, 1.08), (-0.95, 0.5)], -0.95, 0.95)                                                         # le capot
    m.boite("bleu", 1.9, 0.62, 1.7, 0, 0.81, -0.1); m.boite("bleu", 1.9, 0.12, 1.9, 0, 0.56, 1.65)                                                   # le bas de la cabine, le fond de la benne
    for s in (-1, 1):
        m.boite("bleu", 0.1, 0.55, 1.9, s*0.9, 0.86, 1.65); m.boite("bleu_fonce", 0.12, 0.06, 1.9, s*0.9, 1.15, 1.65)                                # les côtés de la benne
        m.barre("bleu", 0.1, (s*0.88, 1.1, -0.92), (s*0.82, 2.28, -0.5)); m.boite("bleu", 0.1, 1.18, 0.1, s*0.84, 1.69, 0.7)                         # les montants : on voit le conducteur
        m.boite("phare", 0.34, 0.16, 0.06, s*0.66, 0.86, -2.46); m.boite("feu", 0.2, 0.3, 0.05, s*0.8, 0.9, 2.61)
        m.boite("noir", 0.08, 0.14, 0.2, s*1.04, 1.25, -0.8)
        m.boite("bleu_fonce", 0.14, 0.1, 0.9, s*0.98, 0.78, -1.75); m.boite("bleu_fonce", 0.14, 0.1, 0.9, s*0.98, 0.78, 1.7)
    m.boite("bleu", 1.9, 0.55, 0.1, 0, 0.86, 2.55); m.boite("bleu", 1.9, 0.6, 0.08, 0, 0.9, 0.74)                                                    # le hayon, le dos de la cabine
    m.boite("bleu_fonce", 1.84, 0.09, 1.36, 0, 2.32, 0.1)                                                                                           # le toit
    m.boite("noir", 1.3, 0.3, 0.06, 0, 0.78, -2.47); m.boite("acier_clair", 2.0, 0.2, 0.18, 0, 0.5, -2.48); m.boite("acier_clair", 2.0, 0.2, 0.18, 0, 0.5, 2.6)
    m.boite("noir", 1.5, 0.4, 0.5, 0, 0.72, 0.42)                                                                                                    # la banquette
    for x, z in ((-0.92, -1.75), (0.92, -1.75), (-0.92, 1.7), (0.92, 1.7)): m.roue(x, z, 0.42, 0.3, "acier_clair")
    return m
def gros_tracteur():
    m = Machine("gros_tracteur")
    m.boite("acier", 1.0, 0.5, 4.6, 0, 1.15, -0.4)
    m.profil("rouge", [(-3.1, 1.15), (-3.1, 2.15), (-2.9, 2.3), (-0.75, 2.4), (-0.75, 1.15)], -0.62, 0.62)                                           # le long capot
    m.boite("noir", 0.95, 0.75, 0.06, 0, 1.75, -3.12)
    for k in range(5): m.boite("acier_clair", 0.9, 0.05, 0.05, 0, 1.45 + k*0.15, -3.15)
    for s in (-1, 1):
        m.boite("phare", 0.22, 0.2, 0.06, s*0.42, 2.12, -3.13); m.boite("rouge_fonce", 0.06, 0.5, 1.6, s*0.63, 1.8, -1.9)
        m.boite("rouge", 0.12, 1.5, 0.12, s*0.78, 3.05, -0.72); m.boite("rouge", 0.12, 1.5, 0.12, s*0.78, 3.05, 0.9)                                 # les montants de la cabine
        m.boite("rouge", 0.7, 0.14, 1.9, s*1.2, 2.2, 0.85, rz=0); m.boite("rouge", 0.7, 0.7, 0.14, s*1.2, 1.9, -0.1, rx=0.6); m.boite("rouge", 0.7, 0.7, 0.14, s*1.2, 1.9, 1.8, rx=-0.6)   # les ailes arrière
        m.boite("feu", 0.2, 0.14, 0.06, s*1.2, 2.0, 2.08); m.boite("phare", 0.2, 0.12, 0.14, s*0.6, 3.92, -0.85)
        m.boite("acier", 0.5, 0.06, 0.24, s*1.0, 1.0, -0.5); m.boite("acier", 0.5, 0.06, 0.24, s*1.0, 1.4, -0.42)                                    # le marchepied
    m.boite("rouge", 1.7, 0.5, 1.75, 0, 1.55, 0.1); m.boite("rouge_fonce", 1.8, 0.14, 1.9, 0, 3.86, 0.1); m.boite("noir", 1.0, 0.5, 0.5, 0, 2.0, 0.75)   # le plancher, le toit, le siège
    m.cyl("noir", 0.08, 1.5, 0.5, 3.0, -1.2, axe="y", cotes=6); m.cyl("acier_clair", 0.1, 0.12, 0.5, 3.8, -1.2, axe="y", cotes=6)                   # l'échappement
    for k in range(4): m.boite("acier", 1.2, 0.5, 0.14, 0, 1.2, -3.25 - k*0.16)                                                                      # les masses à l'avant
    m.boite("acier", 0.3, 0.3, 0.6, 0, 0.95, 2.2); m.boite("acier", 1.4, 0.12, 0.12, 0, 1.0, 2.45)                                                   # l'attelage
    for x, z, r, l in ((-1.05, -2.2, 0.72, 0.5), (1.05, -2.2, 0.72, 0.5), (-1.15, 0.85, 1.05, 0.68), (1.15, 0.85, 1.05, 0.68)): m.roue(x, z, r, l, "jaune")
    return m
def moissonneuse():
    m = Machine("moissonneuse")
    m.boite("acier", 1.6, 0.5, 5.4, 0, 1.2, 0.9)
    m.boite("jaune", 3.0, 2.0, 3.9, 0, 2.5, 1.55); m.boite("jaune_fonce", 3.06, 0.14, 3.96, 0, 3.55, 1.55)                                            # le gros corps : la trémie à grain
    m.profil("jaune", [(3.5, 1.5), (3.5, 3.2), (4.3, 2.6), (4.3, 1.7)], -1.3, 1.3); m.boite("noir", 2.2, 0.8, 0.06, 0, 2.35, 4.32)                   # l'arrière, qui rejette la paille
    m.boite("jaune", 2.2, 0.5, 1.5, 0, 1.75, -1.1)                                                                                                   # sous la cabine
    for s in (-1, 1):
        m.boite("jaune", 0.12, 1.85, 0.12, s*1.02, 2.93, -1.78); m.boite("jaune", 0.12, 1.85, 0.12, s*1.02, 2.93, -0.42)
        m.boite("phare", 0.3, 0.14, 0.12, s*0.7, 4.02, -1.8); m.boite("feu", 0.24, 0.16, 0.06, s*1.1, 2.0, 4.33)
        m.boite("vert_fonce", 0.1, 0.9, 2.2, s*1.52, 2.3, 1.4); m.barre("acier", 0.14, (s*0.9, 1.3, -1.9), (s*1.4, 0.75, -3.2))                      # une trappe sur le côté, les bras de la coupe
        m.profil("vert_fonce", [(-3.2, 0.2), (-3.2, 1.4), (-3.8, 1.4), (-5.1, 0.2)], s*3.1 - 0.06, s*3.1 + 0.06)                                     # les diviseurs, en pointe
    m.boite("jaune_fonce", 2.3, 0.14, 1.7, 0, 3.92, -1.1); m.boite("noir", 1.0, 0.5, 0.5, 0, 2.2, -0.75)                                             # le toit de la cabine, le siège
    m.barre("jaune", 0.3, (1.4, 3.4, 0.5), (3.6, 3.9, -0.6)); m.cyl("jaune_fonce", 0.2, 0.5, 3.75, 3.75, -0.7, axe="y", cotes=8)                    # le tuyau pour vider le grain
    m.profil("vert", [(-1.9, 0.9), (-1.9, 1.7), (-3.3, 1.0), (-3.3, 0.3)], -0.7, 0.7)                                                               # le convoyeur qui monte la récolte
    m.boite("vert", 6.2, 0.12, 1.45, 0, 0.26, -3.95); m.boite("vert", 6.2, 1.05, 0.12, 0, 0.8, -3.26); m.boite("vert_fonce", 6.2, 0.1, 0.3, 0, 1.36, -3.35)   # la coupe : la table et le fond
    m.cyl("jaune", 0.27, 5.9, 0, 0.62, -3.65, cotes=8)
    for i in range(12): m.boite("jaune_fonce", 0.05, 0.72, 0.06, -2.75 + i*0.5, 0.62, -3.65, rx=i*0.9)
    m.boite("acier_clair", 6.2, 0.05, 0.22, 0, 0.21, -4.72)
    for i in range(21): m.boite("jaune", 0.12, 0.04, 0.2, -3.0 + i*0.3, 0.22, -4.88, ry=0.785)
    for s in (-1, 1): m.barre("acier", 0.1, (s*3.0, 1.35, -3.35), (s*3.0, 1.1, -4.4))
    m.piece("rotor", (0, 1.1, -4.4), tours=-3.2)                                                                                                     # le rabatteur
    m.cyl("acier", 0.08, 5.9, 0, 1.1, -4.4, cotes=6)
    for s in (-1, 1): m.cyl("rouge_fonce", 0.62, 0.06, s*2.92, 1.1, -4.4, cotes=5)
    for k in range(5):
        a = k*2*math.pi/5; y = 1.1 + math.cos(a)*0.58; z = -4.4 + math.sin(a)*0.58
        m.boite("rouge", 5.8, 0.08, 0.08, 0, y, z)
        for i in range(9): m.barre("acier_clair", 0.035, (-2.6 + i*0.65, y, z), (-2.6 + i*0.65, 1.1 + math.cos(a)*0.84, -4.4 + math.sin(a)*0.84))
    m.suite()
    for x, z, r, l in ((-1.45, -1.0, 1.0, 0.7), (1.45, -1.0, 1.0, 0.7), (-1.2, 3.0, 0.62, 0.45), (1.2, 3.0, 0.62, 0.45)): m.roue(x, z, r, l, "vert_fonce")
    return m
MACHINES = [camion(), quad(), pickup(), gros_tracteur(), moissonneuse(), charrue(), semoir(), faucheuse(), presse(), remorque(), betaillere(), abatteuse()]
if __name__ == "__main__":
    sortie = {}; PLACES = [(0, -9), (-9, 20), (-4, 20), (2, 20), (10, 21), (-8.5, 0), (-0.5, 0), (7.5, 0), (-9, 8.5), (-4, 8.5), (1, 8.5), (7.5, 8.5)]
    for k, m in enumerate(MACHINES):
        m.objets(*PLACES[k]); pieces = []; total = 0
        for p in m.pieces:
            me = p["me"]; P = []; C = []; o = p["o"]
            for f in me.polygons:
                for i in f.vertices: v = me.vertices[i].co; P += [round(v.x - o[0], 3), round(v.z - o[1], 3), round(-v.y - o[2], 3)]
                C.append(f.material_index)
            total += len(C); pieces.append({"n": p["n"], "o": [round(x, 3) for x in o], "r": p["r"], "t": p["t"], "p": P, "c": C})
            for ob in bpy.data.objects:
                if ob.data is me and p["n"] != "fixe": pass
        sortie[m.nom] = pieces; print(m.nom, total, "triangles,", len(pieces), "pièces")
    open("modeles-machines.js", "w").write("// Fait avec Blender par cao/machines.py — ne pas modifier à la main\nwindow.MODELES_MACHINES = " + json.dumps({"couleurs": [[round(x, 3) for x in COUL[n]] for n in NOMS], "machines": sortie}, separators=(",", ":")) + ";\n")
    if len(sys.argv) > 1:
        sc = bpy.context.scene
        bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=80); me = bpy.data.meshes.new("sol"); bm.to_mesh(me)
        ms = bpy.data.materials.new("sol"); ms.use_nodes = True; ms.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.36, 0.62, 0.22, 1); me.materials.append(ms)
        sc.collection.objects.link(bpy.data.objects.new("sol", me))
        so = bpy.data.lights.new("soleil", "SUN"); so.energy = 2.4; so.angle = 0.05; os_ = bpy.data.objects.new("soleil", so); os_.rotation_euler = (0.8, 0.15, 0.7); sc.collection.objects.link(os_)
        w = bpy.data.worlds.new("ciel"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.62, 0.8, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.5; sc.world = w
        cam = bpy.data.cameras.new("cam"); cam.lens = 50; oc = bpy.data.objects.new("cam", cam); oc.location = (13, -31, 12); sc.collection.objects.link(oc); sc.camera = oc
        d = Vector((-0.5, -6.5, 0.6)) - oc.location; oc.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 20; sc.cycles.use_denoising = False; sc.render.threads_mode = "FIXED"; sc.render.threads = 2
        sc.render.resolution_x = 1500; sc.render.resolution_y = 860; sc.view_settings.view_transform = "Standard"
        try:
            sc.render.use_freestyle = True; ls = sc.view_layers[0].freestyle_settings.linesets.new("encre"); ls.linestyle.thickness = 1.6; ls.linestyle.color = (0.1, 0.09, 0.07)
            ls.select_silhouette = True; ls.select_border = True; ls.select_crease = True; sc.view_layers[0].freestyle_settings.crease_angle = math.radians(120)
        except Exception: print("pas de trait")
        sc.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True)
