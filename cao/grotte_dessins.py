# Des dessins détaillés pour proposer le nouveau jeu de la grotte (« Le Grand Donjon »).
# Lancer : python grotte_dessins.py dossier   → grotte-salle.png, grotte-personnages.png, grotte-objets.png
import sys, math, random
import machines as M
import propositions as P
from machines import Machine, bpy, bmesh, Vector
PLUS = {"roche": (0.36, 0.34, 0.43), "roche_claire": (0.52, 0.5, 0.6), "roche_sombre": (0.2, 0.18, 0.26), "dalle": (0.5, 0.47, 0.5), "dalle2": (0.42, 0.39, 0.45), "dalle3": (0.57, 0.53, 0.52), "mousse": (0.3, 0.52, 0.28),
        "cristal_bleu": (0.25, 0.75, 1.0), "cristal_violet": (0.78, 0.45, 1.0), "eau_grotte": (0.12, 0.42, 0.72), "eau_claire": (0.4, 0.75, 0.95), "flamme": (1.0, 0.55, 0.1), "gluant": (0.36, 0.8, 0.34), "gluant_bleu": (0.3, 0.6, 0.95), "gluant_roi": (0.95, 0.5, 0.75),
        "os": (0.93, 0.91, 0.83), "chauve": (0.38, 0.26, 0.5), "chauve_clair": (0.58, 0.42, 0.68), "araignee": (0.2, 0.18, 0.25), "coeur": (0.92, 0.18, 0.25), "potion": (0.95, 0.25, 0.6), "metal": (0.74, 0.76, 0.82), "tunique": (0.2, 0.58, 0.34),
        "rouille": (0.55, 0.33, 0.2), "champi": (0.85, 0.22, 0.2), "champi_bleu": (0.3, 0.9, 0.85), "bronze": (0.72, 0.45, 0.2), "argent": (0.82, 0.84, 0.88), "nuit": (0.03, 0.03, 0.05), "taupe": (0.38, 0.31, 0.35), "gluant_feu": (1.0, 0.5, 0.18), "ecran": (0.08, 0.14, 0.3)}
for n, c in PLUS.items():
    if n in M.COUL: continue
    M.COUL[n] = c; M.NOMS.append(n); mt = bpy.data.materials.new(n); mt.use_nodes = True; b = mt.node_tree.nodes.get("Principled BSDF"); b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = 0.8; M.MATS[n] = mt
for n, f in (("cristal_bleu", 3), ("cristal_violet", 3), ("flamme", 6), ("champi_bleu", 1.5)):          # ce qui brille
    b = M.MATS[n].node_tree.nodes.get("Principled BSDF")
    for cle in ("Emission Color", "Emission"):
        if cle in b.inputs: b.inputs[cle].default_value = (*M.COUL[n], 1)
    if "Emission Strength" in b.inputs: b.inputs["Emission Strength"].default_value = f
R = random.Random(11)
PI = math.pi

class D:                                                  # un crayon qui dessine dans une machine, décalé et à l'échelle
    def __init__(s, m, x=0, y=0, z=0, t=1.0): s.m, s.x, s.y, s.z, s.t = m, x, y, z, t
    def p(s, a): return (s.x + a[0]*s.t, s.y + a[1]*s.t, s.z + a[2]*s.t)
    def boite(s, mat, sx, sy, sz, x, y, z, **k): t = s.t; s.m.boite(mat, sx*t, sy*t, sz*t, *s.p((x, y, z)), **k)
    def cyl(s, mat, r, l, x, y, z, axe="y", cotes=10, r2=None, **k): t = s.t; s.m.cyl(mat, r*t, l*t, *s.p((x, y, z)), axe=axe, cotes=cotes, r2=None if r2 is None else r2*t, **k)
    def boule(s, mat, r, x, y, z, ex=1, ey=1, ez=1, **k): s.m.boule(mat, r*s.t, *s.p((x, y, z)), ex, ey, ez, **k)
    def barre(s, mat, sec, a, b): s.m.barre(mat, sec*s.t, s.p(a), s.p(b))
    def sous(s, x=0, y=0, z=0, t=1.0): return D(s.m, s.x + x*s.t, s.y + y*s.t, s.z + z*s.t, s.t*t)

# ───────── le décor
def paves(d, n=10, trous=()):
    d.boite("roche_sombre", n + 0.5, 1.7, n + 0.5, 0, -0.87, 0)
    for i in range(n):
        for j in range(n):
            x, z = i - n/2 + 0.5, j - n/2 + 0.5
            if any(a <= x <= b and c <= z <= e for a, b, c, e in trous): continue
            k = R.random(); parts = [(0, 0, 0.94, 0.94)] if k < 0.4 else [(-0.24, 0, 0.45, 0.94), (0.24, 0, 0.45, 0.94)] if k < 0.6 else [(0, -0.24, 0.94, 0.45), (0, 0.24, 0.94, 0.45)] if k < 0.8 else [(-0.24, -0.24, 0.45, 0.45), (0.24, -0.24, 0.45, 0.45), (-0.24, 0.24, 0.45, 0.45), (0.24, 0.24, 0.45, 0.45)]
            for dx, dz, sx, sz in parts:
                h = 0.1 + R.random()*0.09; d.boite(R.choice(["dalle", "dalle", "dalle2", "dalle3"]), sx, h, sz, x + dx, h/2, z + dz, ry=(R.random() - 0.5)*0.07)
            if R.random() < 0.25: d.boite("roche_sombre", 0.3, 0.012, 0.025, x + R.random()*0.2 - 0.1, 0.105, z + R.random()*0.2 - 0.1, ry=R.random()*3)      # une fissure
            if R.random() < 0.45: d.boule(R.choice(["roche", "roche_claire"]), 0.05 + R.random()*0.05, x + R.random()*0.6 - 0.3, 0.2, z + R.random()*0.6 - 0.3, tour=R.random()*3)   # un caillou
            if R.random() < 0.12: d.boule("mousse", 0.22, x, 0.19, z, 1.3, 0.2, 1.0, tour=R.random()*3)
    for k in range(26):                                   # le bord cassé du plateau, côté spectateur
        u = -n/2 + R.random()*n; d.boule(R.choice(["roche", "roche_sombre"]), 0.4 + R.random()*0.3, u, -0.5 - R.random()*0.6, -n/2 - 0.15, tour=R.random()*3); d.boule(R.choice(["roche", "roche_sombre"]), 0.4 + R.random()*0.3, n/2 + 0.15, -0.5 - R.random()*0.6, u, tour=R.random()*3)
def paroi(d, n=10, porte=(0.5, 3.1), tunnel=(-2.9, 0.1)):
    d.boite("roche_sombre", n + 3, 5.4, 1.4, -0.7, 2.5, n/2 + 1.3); d.boite("roche_sombre", 1.4, 5.4, n + 1, -n/2 - 1.3, 2.5, 0)
    for cote in (0, 1):
        for i in range(int(n*1.6) + 2):
            u = -n/2 - 0.3 + i/1.6
            if (cote == 0 and porte[0] < u < porte[1]) or (cote == 1 and tunnel[0] < u < tunnel[1]): bas = 2.9
            else: bas = 0
            for y, r, rec in ((0.6, 0.85, 0.3), (1.9, 0.8, 0.55), (3.1, 0.85, 0.75), (4.3, 0.95, 0.5)):
                if y < bas: continue
                q = n/2 + rec + R.random()*0.2; yy = y + R.random()*0.4 - 0.2
                a = (u, yy, q) if cote == 0 else (-q, yy, u)
                d.boule(R.choice(["roche", "roche", "roche_claire", "roche_sombre"]), r*(0.8 + R.random()*0.4), *a, 1 + R.random()*0.3, 0.8 + R.random()*0.4, 1 + R.random()*0.3, tour=R.random()*3, rx=R.random()*0.6)
            if R.random() < 0.55:                          # une stalactite sous le surplomb
                l = 0.5 + R.random()*0.9; q = n/2 - 0.1 + R.random()*0.4; a = (u, 4.1 - l/2, q) if cote == 0 else (-q, 4.1 - l/2, u)
                d.cyl(R.choice(["roche_claire", "roche"]), 0.02, l, *a, cotes=6, r2=0.14 + R.random()*0.1)
            if R.random() < 0.3:                           # un petit cristal pris dans la roche
                q = n/2 + 0.05; y = 1.2 + R.random()*2; a = (u, y, q) if cote == 0 else (-q, y, u); c = R.choice(["cristal_bleu", "cristal_violet"])
                d.cyl(c, 0.07, 0.34, *a, cotes=5, r2=0.01, rx=-0.9 if cote == 0 else 0, rz=-0.9 if cote == 1 else 0.2)
def mare(d, x0, x1, z0, z1):
    d.boite("eau_grotte", x1 - x0 + 0.1, 0.04, z1 - z0 + 0.1, (x0 + x1)/2, 0.06, (z0 + z1)/2); [d.boite("eau_claire", 0.5 - k*0.1, 0.045, 0.05, x0 + 0.9 + k*0.5, 0.065, z0 + 0.6 + k*0.45, ry=0.2) for k in range(3)]
    k = x0
    while k <= x1: 
        for z in (z0, z1): d.boule(R.choice(["roche", "roche_claire", "dalle3"]), 0.2 + R.random()*0.1, k, 0.14, z, 1.2, 0.7, 1, tour=R.random()*3)
        k += 0.36
    k = z0
    while k <= z1:
        for x in (x0, x1): d.boule(R.choice(["roche", "roche_claire", "dalle3"]), 0.2 + R.random()*0.1, x, 0.14, k, 1, 0.7, 1.2, tour=R.random()*3)
        k += 0.36
    for x, z in ((x0 + 0.8, z0 + 0.9), (x0 + 1.6, z0 + 1.4)): d.boule("dalle3", 0.3, x, 0.07, z, 1, 0.3, 1, tour=R.random())
def stalagmite(d, t=1.0):
    d.cyl("roche_claire", 0.3*t, 1.3*t, 0, 0.65*t, 0, cotes=7, r2=0.03); d.cyl("roche", 0.34*t, 0.3*t, 0, 0.15*t, 0, cotes=7, r2=0.27*t); d.cyl("roche", 0.18*t, 0.7*t, 0.36*t, 0.35*t, 0.1*t, cotes=6, r2=0.02); d.cyl("roche_claire", 0.12*t, 0.4*t, -0.3*t, 0.2*t, -0.14*t, cotes=6, r2=0.02)
def cristaux(d, mat):
    for a in range(6): d.boule(R.choice(["roche_sombre", "roche"]), 0.2, 0.36*math.cos(a), 0.1, 0.3*math.sin(a), tour=a)
    for x, z, h, rz, rx in ((0, 0, 1.1, 0, 0), (0.28, 0.1, 0.7, -0.4, 0), (-0.26, 0.05, 0.8, 0.42, 0.1), (0.05, -0.26, 0.55, 0.1, 0.5), (-0.1, 0.24, 0.5, 0.2, -0.5), (0.36, -0.18, 0.36, -0.7, 0.3), (-0.4, -0.16, 0.32, 0.8, 0.3)):
        d.cyl(mat, 0.13, h*0.7, x, h*0.35 + 0.1, z, cotes=6, rz=rz, rx=rx); d.cyl(mat, 0.13, h*0.3, x - math.sin(rz)*h*0.5, 0.1 + h*0.85*math.cos(rz)*math.cos(rx), z + math.sin(rx)*h*0.5, cotes=6, r2=0.01, rz=rz, rx=rx)
def torche(d, mur=True):
    if mur: d.barre("acier", 0.06, (0, 1.5, 0.45), (0, 1.62, 0)); d.boite("acier", 0.2, 0.26, 0.06, 0, 1.5, 0.45); y = 1.62
    else: d.barre("bois_fonce", 0.09, (0, 0, 0), (0, 1.3, 0)); d.cyl("roche", 0.2, 0.12, 0, 0.06, 0, cotes=7); y = 1.3
    d.cyl("bois_fonce", 0.05, 0.4, 0, y, 0, cotes=6, r2=0.07); d.cyl("acier", 0.1, 0.1, 0, y + 0.22, 0, cotes=8, r2=0.13)
    d.boule("flamme", 0.15, 0, y + 0.4, 0, 1, 1.3, 1, fin=2); d.cyl("flamme", 0.11, 0.28, 0.02, y + 0.62, 0, cotes=6, r2=0.01); d.boule("jaune", 0.08, 0, y + 0.4, -0.05, 1, 1.4, 1)
def porte(d):
    for s in (-1, 1):
        for k in range(5): d.boite(R.choice(["roche_claire", "dalle3", "dalle"]), 0.5 if k % 2 else 0.42, 0.4, 0.55, s*0.98, 0.2 + k*0.41, 0, ry=(R.random() - 0.5)*0.08)
    for k in range(9):                                     # les pierres de la voûte
        a = PI*k/8; d.boite(R.choice(["roche_claire", "dalle3", "dalle"]) if k != 4 else "or", 0.66, 0.42, 0.55 if k != 4 else 0.6, -0.98*math.cos(a), 2.05 + 0.93*math.sin(a), 0, rz=(PI/2 - a))
    d.cyl("roche", 1.2, 0.2, 0, 2.05, 0.16, axe="z", cotes=18); d.cyl("bois_fonce", 0.8, 0.12, 0, 2.05, 0.05, axe="z", cotes=16)
    for k in range(5): d.boite("bois" if k % 2 else "brun", 0.31, 2.1 + (0.5 if k in (1, 2, 3) else 0.1) + (0.15 if k == 2 else 0), 0.12, -0.62 + k*0.31, 1.05 + (0.25 if k in (1, 2, 3) else 0.05), -0.02)
    for y in (0.45, 1.75): d.boite("acier", 1.56, 0.12, 0.05, 0, y, -0.1); [d.boule("acier_clair", 0.035, x, y, -0.13) for x in (-0.62, -0.31, 0, 0.31, 0.62)]
    d.cyl("or", 0.13, 0.03, 0.42, 1.1, -0.1, axe="z", cotes=12); d.cyl("bois", 0.085, 0.04, 0.42, 1.1, -0.1, axe="z", cotes=12); d.boite("or", 0.16, 0.24, 0.03, -0.42, 1.1, -0.1); d.boule("nuit", 0.035, -0.42, 1.13, -0.115); d.boite("nuit", 0.025, 0.08, 0.02, -0.42, 1.06, -0.115)
    d.boite("dalle3", 2.5, 0.16, 0.6, 0, 0.08, -0.5); d.boite("dalle", 2.9, 0.1, 0.5, 0, 0.05, -0.95)
def tunnel(d):                                             # l'entrée d'une galerie de mine, dans le mur de gauche (ouverte vers +x)
    d.boite("nuit", 0.5, 2.5, 2.2, -0.4, 1.25, 0)
    for z in (-1.1, 1.1): d.boite("bois_fonce", 0.26, 2.5, 0.26, 0, 1.25, z, rx=(0.05 if z > 0 else -0.05)); d.barre("bois", 0.12, (0, 1.8, z), (0, 2.45, z*0.55))
    d.boite("bois_fonce", 0.3, 0.28, 2.9, 0, 2.6, 0); d.boite("bois", 0.1, 0.5, 0.7, 0.14, 2.3, 0, rx=0.06); d.boite("rouge", 0.03, 0.36, 0.5, 0.2, 2.3, 0, rx=0.06)
    d.barre("acier", 0.03, (0.25, 2.5, 0.8), (0.25, 2.2, 0.8)); d.boite("acier", 0.2, 0.06, 0.2, 0.25, 2.2, 0.8); d.boite("flamme", 0.15, 0.22, 0.15, 0.25, 2.06, 0.8); d.boite("acier", 0.2, 0.05, 0.2, 0.25, 1.93, 0.8)
def rails(d, x0, x1, z):
    for s in (-0.36, 0.36): d.barre("acier", 0.07, (x0, 0.27, z + s), (x1, 0.27, z + s))
    x = x0 + 0.2
    while x < x1: d.boite(R.choice(["bois_fonce", "brun"]), 0.18, 0.07, 1.05, x, 0.21, z, ry=(R.random() - 0.5)*0.1); x += 0.55
    for s in (-0.4, 0.4): d.boite("bois_fonce", 0.16, 0.6, 0.16, x1 + 0.1, 0.45, z + s)
    d.boite("bois", 0.14, 0.2, 1.1, x1 + 0.08, 0.6, z); d.boite("rouge", 0.03, 0.14, 0.5, x1, 0.6, z)
def wagonnet(d):
    d.boite("acier", 1.15, 0.12, 0.8, 0, 0.42, 0); d.boite("rouille", 1.2, 0.5, 0.06, 0, 0.72, -0.4); d.boite("rouille", 1.2, 0.5, 0.06, 0, 0.72, 0.4)
    for s in (-1, 1): d.boite("rouille", 0.06, 0.5, 0.86, s*0.6, 0.72, 0, rz=-s*0.12); d.boite("acier", 0.1, 0.1, 0.3, s*0.7, 0.5, 0)
    d.boite("acier", 1.36, 0.07, 0.94, 0, 0.99, 0)
    for x in (-0.38, 0.38):
        for z in (-0.37, 0.37): d.cyl("acier_clair", 0.17, 0.08, x, 0.44, z, axe="z", cotes=10); d.cyl("nuit", 0.06, 0.1, x, 0.44, z, axe="z", cotes=8)
    for x, z, m in ((-0.3, 0, "roche"), (0.2, 0.1, "roche_claire"), (0, -0.15, "or"), (0.35, -0.1, "or"), (-0.1, 0.15, "cristal_bleu"), (-0.4, -0.15, "or")): d.boule(m, 0.2, x, 1.02, z, tour=R.random()*3)
def tonneau(d):
    d.cyl("bois", 0.27, 0.27, 0, 0.135, 0, cotes=12, r2=0.33); d.cyl("bois", 0.33, 0.27, 0, 0.4, 0, cotes=12); d.cyl("bois", 0.33, 0.27, 0, 0.665, 0, cotes=12, r2=0.27)
    for y, r in ((0.1, 0.3), (0.28, 0.34), (0.52, 0.34), (0.7, 0.3)): d.cyl("acier", r, 0.05, 0, y, 0, cotes=12)
    d.cyl("bois_fonce", 0.24, 0.02, 0, 0.805, 0, cotes=12); d.cyl("or", 0.03, 0.12, 0, 0.3, -0.36, axe="z", cotes=6); d.boite("or", 0.03, 0.09, 0.03, 0, 0.36, -0.4)
def caisse(d, t=0.6):
    d.boite("bois", t, t, t, 0, t/2, 0)
    for s in (-1, 1): d.boite("bois_fonce", t + 0.02, 0.07, 0.03, 0, t/2 + s*(t/2 - 0.035), -t/2 - 0.01); d.boite("bois_fonce", 0.07, t, 0.03, s*(t/2 - 0.035), t/2, -t/2 - 0.01); d.boite("bois_fonce", 0.03, 0.07, t + 0.02, t/2 + 0.01, t/2 + s*(t/2 - 0.035), 0); d.boite("bois_fonce", 0.03, t, 0.07, t/2 + 0.01, t/2, s*(t/2 - 0.035))
    d.boite("bois_fonce", 0.07, t*1.25, 0.025, 0, t/2, -t/2 - 0.005, rz=0.78); d.boite("bois_fonce", 0.025, t*1.25, 0.07, t/2 + 0.005, t/2, 0, rx=0.78); d.boite("bois_fonce", t + 0.02, 0.03, t + 0.02, 0, t, 0)
def sac(d):
    d.boule("creme", 0.27, 0, 0.26, 0, 1, 1.05, 0.9, tour=0.4); d.cyl("creme", 0.07, 0.14, 0, 0.56, 0, cotes=7, r2=0.11); d.cyl("bois_fonce", 0.085, 0.03, 0, 0.53, 0, cotes=7); d.boite("bois", 0.14, 0.12, 0.02, 0.02, 0.26, -0.245)
def pioche(d):
    d.barre("bois", 0.055, (0, 0, 0), (0.2, 1.0, 0.12)); d.barre("acier", 0.09, (-0.02, 1.02, 0.12), (0.42, 0.94, 0.12)); d.barre("acier", 0.065, (0.42, 0.94, 0.12), (0.6, 0.82, 0.12)); d.barre("acier", 0.045, (0.6, 0.82, 0.12), (0.7, 0.7, 0.12)); d.barre("acier", 0.065, (-0.02, 1.02, 0.12), (-0.2, 0.97, 0.12)); d.barre("acier", 0.045, (-0.2, 0.97, 0.12), (-0.32, 0.87, 0.12))
def echelle(d, h=3.3):
    for x in (-0.3, 0.3): d.barre("bois", 0.07, (x, 0.15, 0), (x, h, 0.75))
    for k in range(8): y = 0.45 + k*0.37; d.barre("bois_fonce", 0.05, (-0.3, y, 0.75*(y - 0.15)/(h - 0.15)), (0.3, y, 0.75*(y - 0.15)/(h - 0.15)))
def champignon(d, mat="champi", t=1.0):
    d.cyl("creme", 0.055*t, 0.22*t, 0, 0.11*t, 0, cotes=7, r2=0.04*t); d.boule(mat, 0.15*t, 0, 0.23*t, 0, 1, 0.65, 1, fin=2); d.cyl("creme", 0.13*t, 0.02*t, 0, 0.2*t, 0, cotes=8)
    for a in range(4): d.boule("blanc", 0.028*t, 0.09*t*math.cos(a*1.7), 0.29*t, 0.09*t*math.sin(a*1.7))
def champignons(d, mat="champi"):
    for x, z, t in ((0, 0, 1.5), (0.26, 0.1, 1.0), (-0.2, 0.16, 0.8), (0.08, -0.22, 0.65), (-0.26, -0.1, 0.5)): champignon(D(d.m, d.x + x*d.t, d.y, d.z + z*d.t, d.t), mat, t)
def ossements(d):
    d.boule("os", 0.14, 0, 0.14, 0, fin=2); d.boite("os", 0.13, 0.07, 0.1, 0, 0.04, -0.07)
    for s in (-1, 1): d.boule("nuit", 0.04, s*0.055, 0.15, -0.12)
    for a, b in (((0.25, 0.04, 0.1), (0.6, 0.04, -0.1)), ((0.2, 0.04, -0.2), (0.45, 0.04, 0.25)), ((-0.2, 0.04, 0.15), (-0.5, 0.04, -0.05))):
        d.barre("os", 0.045, a, b); d.boule("os", 0.045, *a); d.boule("os", 0.045, *b)
def toile(d, r=1.3):                                        # une toile d'araignée, dans le plan (x, y), le coin en haut à gauche
    pts = [(r*math.cos(a), -r*math.sin(a)) for a in [k*PI/2/5 for k in range(6)]]
    for x, y in pts: d.barre("blanc", 0.014, (0, 0, 0), (x, y, 0))
    for q in (0.3, 0.55, 0.8):
        for k in range(5): d.barre("blanc", 0.012, (pts[k][0]*q, pts[k][1]*q, 0), (pts[k + 1][0]*q, pts[k + 1][1]*q, 0))
def camera_volante(d):                                      # la caméra de l'émission
    d.boule("metal", 0.2, 0, 0, 0, fin=2); d.cyl("nuit", 0.11, 0.14, 0, 0, -0.2, axe="z", cotes=10); d.cyl("cristal_bleu", 0.075, 0.03, 0, 0, -0.275, axe="z", cotes=10); d.boule("coeur", 0.035, 0.1, 0.13, -0.12)
    for s in (-1, 1): d.barre("acier", 0.035, (s*0.15, 0.1, 0), (s*0.34, 0.2, 0)); d.cyl("acier_clair", 0.2, 0.015, s*0.34, 0.23, 0, cotes=10); d.cyl("acier", 0.03, 0.06, s*0.34, 0.2, 0, cotes=6)
    d.barre("acier", 0.02, (0, 0.18, 0.08), (0, 0.42, 0.12)); d.boule("coeur", 0.03, 0, 0.42, 0.12); d.boite("jaune", 0.16, 0.06, 0.02, 0, -0.1, -0.17)
def coffre(d, ouvert=False, bande="or"):
    for x in (-0.4, 0.4):
        for z in (-0.25, 0.25): d.boite("bois_fonce", 0.12, 0.08, 0.12, x, 0.04, z)
    d.boite("bois", 0.9, 0.44, 0.6, 0, 0.3, 0)
    for y in (0.22, 0.37): d.boite("bois_fonce", 0.905, 0.014, 0.605, 0, y, 0)
    for x in (-0.33, 0.33):
        d.boite(bande, 0.09, 0.46, 0.63, x, 0.3, 0)
        for y in (0.16, 0.3, 0.44): d.boule("acier_clair", 0.022, x, y, -0.32)
    for s in (-1, 1): d.cyl("acier", 0.08, 0.03, s*0.46, 0.34, 0, axe="x", cotes=8); d.cyl("bois", 0.045, 0.04, s*0.46, 0.34, 0, axe="x", cotes=8)
    d.boite(bande, 0.18, 0.2, 0.04, 0, 0.42, -0.31); d.boule("nuit", 0.03, 0, 0.44, -0.335); d.boite("nuit", 0.02, 0.06, 0.02, 0, 0.39, -0.335)
    if not ouvert:
        for y, p, h in ((0.57, 0.6, 0.1), (0.66, 0.5, 0.09), (0.735, 0.34, 0.06)):
            d.boite("bois", 0.9, h, p, 0, y, 0)
            for x in (-0.33, 0.33): d.boite(bande, 0.09, h + 0.012, p + 0.03, x, y, 0)
    elif ouvert == "vorace":                               # le coffre vorace : dessiné la gueule fermée, le couvercle s'ouvre autour de sa charnière (dans le jeu)
        for y, p, h in ((0.57, 0.6, 0.1), (0.66, 0.5, 0.09), (0.735, 0.34, 0.06)):
            d.boite("bois", 0.9, h, p, 0, y, 0)
            for x in (-0.33, 0.33): d.boite(bande, 0.09, h + 0.012, p + 0.03, x, y, 0)
        d.boite("coeur", 0.8, 0.02, 0.5, 0, 0.512, 0); d.boite("nuit", 0.82, 0.02, 0.52, 0, 0.49, 0)
        for k in range(7):
            x = -0.36 + k*0.12; d.cyl("blanc", 0.045, 0.13, x, 0.455, -0.335, cotes=4, r2=0.004); d.cyl("os", 0.004, 0.13, x + 0.06, 0.575, -0.275, cotes=4, r2=0.045)
        d.barre("rose", 0.15, (0, 0.47, -0.1), (0.06, 0.44, -0.42)); d.barre("rose", 0.13, (0.06, 0.44, -0.42), (0.12, 0.2, -0.6)); d.boule("rose", 0.085, 0.12, 0.16, -0.62)
        for s in (-1, 1): d.boule("flamme", 0.085, s*0.2, 0.72, -0.22); d.boule("nuit", 0.04, s*0.2, 0.71, -0.295); d.boite("bois_fonce", 0.2, 0.04, 0.05, s*0.2, 0.82, -0.24, rz=-s*0.4)
    else:
        d.boite("bois", 0.9, 0.56, 0.1, 0, 0.8, 0.38, rx=-0.3); d.boite("bois_fonce", 0.8, 0.46, 0.02, 0, 0.79, 0.325, rx=-0.3)
        for x in (-0.33, 0.33): d.boite(bande, 0.09, 0.58, 0.12, x, 0.8, 0.385, rx=-0.3)
        d.boite("nuit", 0.8, 0.02, 0.5, 0, 0.5, 0); d.boule("or", 0.34, 0, 0.5, 0, 1.15, 0.42, 0.75, fin=2)
        for k in range(12): a = k*2.4; d.cyl("or" if k % 3 else "jaune", 0.06, 0.02, 0.28*math.cos(a)*(0.4 + k % 3*0.3), 0.6 + (k % 4)*0.012, 0.16*math.sin(a), cotes=8, rx=(k % 5 - 2)*0.2, rz=(k % 3 - 1)*0.25)
        for x, z, m in ((0.2, -0.08, "cristal_bleu"), (-0.22, 0.02, "coeur"), (0.02, 0.1, "cristal_violet"), (-0.05, -0.14, "gluant")): d.boule(m, 0.065, x, 0.67, z)
        d.barre("metal", 0.04, (0.3, 0.6, 0.1), (0.42, 0.95, 0.2)); d.boite("or", 0.14, 0.04, 0.04, 0.33, 0.68, 0.12)
def boite_recompense(d, mat):                               # les boîtes à récompenses : bronze, argent, or
    d.boite(mat, 0.5, 0.36, 0.5, 0, 0.18, 0); d.boite(mat, 0.56, 0.12, 0.56, 0, 0.42, 0); d.boite("rouge", 0.1, 0.5, 0.58, 0, 0.245, 0); d.boite("rouge", 0.58, 0.5, 0.1, 0, 0.245, 0)
    for s in (-1, 1): d.boule("rouge", 0.1, s*0.1, 0.55, 0, 1.2, 0.8, 0.7, rz=s*0.5)
    d.boule("rouge_fonce", 0.05, 0, 0.53, 0); d.boule("blanc", 0.03, -0.18, 0.44, -0.29)
# ───────── les personnages (l'avant est vers z négatif)
def heros(d):                                               # Théo l'explorateur : casque à lampe, tunique, sac à dos, épée et bouclier
    for s in (-1, 1):
        d.boite("bois_fonce", 0.17, 0.16, 0.27, s*0.11, 0.08, -0.03); d.boite("brun", 0.19, 0.06, 0.23, s*0.11, 0.19, -0.01); d.boite("jean", 0.15, 0.3, 0.17, s*0.11, 0.36, 0)
        d.barre("tunique", 0.115, (s*0.25, 0.86, 0), (s*0.38, 0.6, -0.1)); d.boite("creme", 0.13, 0.05, 0.13, s*0.385, 0.6, -0.1, rz=s*0.4); d.boule("peau", 0.075, s*0.4, 0.53, -0.12)
        d.boule("peau", 0.05, s*0.25, 1.14, 0); d.boule("nuit", 0.036, s*0.095, 1.14, -0.235, 1, 1.25, 0.6); d.boule("blanc", 0.012, s*0.095 - 0.012, 1.155, -0.262); d.boule("rose", 0.04, s*0.16, 1.07, -0.195, 1, 0.7, 0.5)
    d.cyl("tunique", 0.26, 0.5, 0, 0.7, 0, cotes=8, r2=0.2); d.cyl("vert_fonce", 0.27, 0.05, 0, 0.47, 0, cotes=8); d.cyl("bois_fonce", 0.245, 0.07, 0, 0.6, 0, cotes=8); d.boite("or", 0.09, 0.09, 0.03, 0, 0.6, -0.235); d.boite("bois", 0.11, 0.13, 0.08, 0.17, 0.53, -0.19); d.boule("or", 0.02, 0.17, 0.55, -0.235)
    d.cyl("rouge", 0.18, 0.09, 0, 0.94, 0, cotes=8); d.boite("rouge", 0.09, 0.2, 0.04, 0.1, 0.84, -0.2, rz=-0.2)
    d.boite("bois", 0.32, 0.36, 0.17, 0, 0.72, 0.27); d.boite("bois_fonce", 0.34, 0.1, 0.19, 0, 0.86, 0.27); d.cyl("creme", 0.08, 0.4, 0, 0.98, 0.27, axe="x", cotes=8); d.boule("or", 0.025, 0, 0.82, 0.37)
    d.boule("peau", 0.25, 0, 1.14, 0, fin=2); d.boule("brun", 0.255, 0, 1.19, 0.05, 1, 0.9, 1, fin=2); d.boite("brun", 0.3, 0.06, 0.06, 0, 1.3, -0.2); d.boite("rouge_fonce", 0.09, 0.022, 0.02, 0, 1.04, -0.235)
    d.boule("jaune", 0.275, 0, 1.35, 0, 1, 0.62, 1, fin=2); d.boite("jaune", 0.36, 0.03, 0.12, 0, 1.34, -0.26); d.cyl("jaune_fonce", 0.28, 0.04, 0, 1.335, 0, cotes=12); d.cyl("acier", 0.075, 0.09, 0, 1.45, -0.23, axe="z", cotes=8); d.cyl("flamme", 0.055, 0.02, 0, 1.45, -0.285, axe="z", cotes=8)
    d.barre("metal", 0.075, (0.44, 0.62, -0.14), (0.66, 1.32, -0.2)); d.barre("blanc", 0.02, (0.45, 0.66, -0.18), (0.655, 1.28, -0.24)); d.cyl("metal", 0.04, 0.12, 0.68, 1.37, -0.205, cotes=4, r2=0.004, rz=-0.3); d.boite("or", 0.3, 0.055, 0.08, 0.43, 0.6, -0.14, rz=-0.3); d.boule("coeur", 0.03, 0.43, 0.6, -0.185); d.boule("or", 0.05, 0.385, 0.44, -0.125); d.barre("bois_fonce", 0.055, (0.39, 0.47, -0.13), (0.43, 0.6, -0.14))
    for s in (-1, 1):
        d.boite("bois", 0.17, 0.09, 0.05, s*0.11, 0.3, -0.09); d.boite("or", 0.05, 0.04, 0.02, s*0.11, 0.19, -0.13); d.boite("bois_fonce", 0.05, 0.4, 0.03, s*0.12, 0.76, -0.215, rz=s*0.12); d.boule("brun", 0.06, s*0.2, 1.24, -0.1)
    for k in range(4): d.cyl("creme", 0.1, 0.03, -0.17, 0.62 + k*0.035, 0.25, axe="x", cotes=8)          # la corde, au sac
    d.cyl("eau_claire", 0.07, 0.14, -0.2, 0.5, -0.17, cotes=8); d.cyl("bois", 0.03, 0.04, -0.2, 0.59, -0.17, cotes=6); d.barre("bois", 0.04, (0.1, 0.5, 0.38), (0.22, 1.15, 0.38)); d.barre("acier", 0.06, (0.08, 1.14, 0.38), (0.4, 1.1, 0.38))
    d.cyl("bois", 0.29, 0.05, -0.46, 0.62, -0.12, axe="x", cotes=12); d.cyl("acier", 0.31, 0.025, -0.45, 0.62, -0.12, axe="x", cotes=12); d.boule("metal", 0.085, -0.5, 0.62, -0.12); d.boite("bois_fonce", 0.02, 0.56, 0.05, -0.492, 0.62, -0.12); d.boite("bois_fonce", 0.02, 0.05, 0.56, -0.492, 0.62, -0.12)
def chien(d):                                               # le chien de la ferme, la vedette de l'émission
    d.boule("roux", 0.24, 0, 0.4, 0.1, 1, 0.95, 1.55, fin=2); d.boule("blanc", 0.19, 0, 0.36, -0.14, 1, 1, 1.1, fin=2)
    for x in (-0.13, 0.13):
        for z in (-0.18, 0.36): d.barre("roux", 0.1, (x, 0.34, z), (x, 0.06, z)); d.boule("blanc", 0.075, x, 0.05, z - 0.02, 1, 0.7, 1.2)
    d.boule("roux", 0.21, 0, 0.7, -0.33, fin=2); d.boule("blanc", 0.12, 0, 0.63, -0.5, 1, 0.85, 1.3, fin=2); d.boule("tache", 0.045, 0, 0.67, -0.645); d.boite("rose", 0.06, 0.02, 0.1, 0, 0.56, -0.58, rx=0.5)
    for s in (-1, 1): d.boule("blanc", 0.048, s*0.085, 0.76, -0.5); d.boule("tache", 0.028, s*0.085, 0.76, -0.54); d.boite("brun", 0.11, 0.2, 0.06, s*0.19, 0.74, -0.3, rz=s*0.35)
    d.barre("roux", 0.075, (0, 0.5, 0.45), (0, 0.82, 0.6)); d.boule("blanc", 0.06, 0, 0.85, 0.62)
    d.cyl("rouge", 0.165, 0.06, 0, 0.55, -0.25, axe="z", cotes=10, rx=0.5); d.boite("rouge", 0.2, 0.16, 0.03, 0, 0.47, -0.36, rz=0.78, rx=-0.3); d.boule("or", 0.045, 0, 0.44, -0.39)
    for s in (-1, 1): d.boite("nuit", 0.11, 0.07, 0.02, s*0.085, 0.76, -0.555)          # ses lunettes de vedette
    d.boite("nuit", 0.08, 0.02, 0.02, 0, 0.77, -0.555)
    d.boule("brun", 0.12, 0.1, 0.56, 0.2, 1, 0.5, 1.2); d.boule("brun", 0.09, -0.14, 0.5, 0.36, 0.6, 1, 1); d.boule("blanc", 0.06, 0, 0.88, -0.36, 0.6, 0.6, 1.6); d.boite("rose", 0.07, 0.11, 0.02, 0.02, 0.5, -0.59, rx=0.25)
    for x in (-0.13, 0.13):
        for k in (-1, 0, 1): d.boule("nuit", 0.014, x + k*0.035, 0.035, -0.29)
    d.cyl("or", 0.05, 0.015, 0, 0.44, -0.4, axe="z", cotes=5); d.boule("blanc", 0.012, -0.1, 0.785, -0.57)
def gluant(d, mat="gluant", roi=False, piquant=False):
    d.boule(mat, 0.45, 0, 0.3, 0, 1, 0.72, 1, fin=2); d.boule(mat, 0.28, 0, 0.58, 0, 1, 0.95, 1, fin=2)
    for a in range(7): d.boule(mat, 0.13, 0.45*math.cos(a*0.9 + 0.3), 0.06, 0.42*math.sin(a*0.9 + 0.3), 1.2, 0.5, 1.2)
    d.boule("blanc", 0.07, -0.16, 0.66, -0.2, 1.2, 0.8, 0.5); d.boule("blanc", 0.03, -0.24, 0.55, -0.27)
    for s in (-1, 1): d.boule("blanc", 0.1, s*0.16, 0.42, -0.36); d.boule("tache", 0.052, s*0.16, 0.41, -0.44); d.boule("blanc", 0.018, s*0.16 - 0.02, 0.44, -0.485)
    d.boite("nuit", 0.2, 0.07, 0.04, 0, 0.24, -0.43); d.boite("blanc", 0.045, 0.04, 0.02, -0.05, 0.255, -0.45); d.boite("blanc", 0.045, 0.04, 0.02, 0.06, 0.255, -0.45)
    d.cyl("os", 0.035, 0.03, 0.3, 0.3, -0.31, axe="z", cotes=6); d.boule("blanc", 0.03, 0.2, 0.92, 0.1); d.boule("blanc", 0.02, 0.28, 1.02, 0.05)
    for s in (-1, 1): d.boite("nuit", 0.12, 0.025, 0.02, s*0.16, 0.535, -0.37, rz=-s*(0.45 if piquant or roi else -0.2))
    for x, y, z, r in ((0.3, 0.5, -0.2, 0.05), (-0.34, 0.3, -0.2, 0.04), (0.1, 0.72, -0.2, 0.035), (-0.05, 0.12, -0.44, 0.03), (0.36, 0.2, 0.1, 0.05)): d.boule("blanc", r, x, y, z, 1, 1, 0.4)
    d.boite("rose", 0.08, 0.05, 0.03, 0.01, 0.2, -0.45)
    if piquant:
        for a in range(9): b = a*0.7; e = 0.5 + (a % 3)*0.35; d.cyl("os", 0.05, 0.22, 0.36*math.cos(b)*math.cos(e), 0.42 + 0.42*math.sin(e), 0.12 + 0.36*math.sin(b)*math.cos(e), cotes=5, r2=0.004, rz=-math.cos(b)*(1.3 - e), rx=math.sin(b)*(1.3 - e))
    if roi:
        d.cyl("or", 0.17, 0.1, 0, 0.87, 0, cotes=10); d.boite("rouge", 0.5, 0.5, 0.04, 0, 0.45, 0.42, rx=0.25); d.boite("blanc", 0.54, 0.08, 0.05, 0, 0.2, 0.47, rx=0.25); d.barre("or", 0.04, (0.5, 0.05, -0.1), (0.5, 0.95, -0.1)); d.boule("cristal_violet", 0.08, 0.5, 1.0, -0.1)
        for a in range(5): d.cyl("or", 0.045, 0.14, 0.15*math.cos(a*1.257), 0.98, 0.15*math.sin(a*1.257), cotes=5, r2=0.005)
        d.boule("coeur", 0.04, 0, 0.87, -0.17); d.boule("cristal_bleu", 0.03, 0.12, 0.87, -0.12); d.boule("cristal_bleu", 0.03, -0.12, 0.87, -0.12)
def squelette(d):
    for s in (-1, 1):
        d.boite("os", 0.12, 0.06, 0.22, s*0.1, 0.03, -0.04); d.barre("os", 0.06, (s*0.1, 0.06, 0), (s*0.1, 0.34, 0)); d.boule("os", 0.055, s*0.1, 0.34, 0); d.barre("os", 0.065, (s*0.1, 0.34, 0), (s*0.09, 0.62, 0))
        d.barre("os", 0.06, (s*0.24, 1.07, 0), (s*0.31, 0.82, 0)); d.boule("os", 0.05, s*0.31, 0.82, 0); d.barre("os", 0.055, (s*0.31, 0.82, 0), (s*0.33, 0.58, -0.12)); d.boule("os", 0.055, s*0.33, 0.55, -0.13); d.boule("os", 0.06, s*0.24, 1.08, 0)
        d.boule("nuit", 0.062, s*0.085, 1.33, -0.185); d.boule("cristal_bleu", 0.024, s*0.085, 1.33, -0.235)
        for y in (0.78, 0.86, 0.94, 1.02): d.boite("os", 0.035, 0.035, 0.22, s*0.165, y, -0.02)
    d.boite("os", 0.3, 0.1, 0.14, 0, 0.65, 0); d.barre("os", 0.06, (0, 0.68, 0.04), (0, 1.12, 0.04)); d.boite("os", 0.46, 0.06, 0.1, 0, 1.09, 0); d.barre("os", 0.05, (0, 1.1, 0), (0, 1.2, 0))
    for y in (0.78, 0.86, 0.94, 1.02): d.boite("os", 0.34, 0.035, 0.035, 0, y, -0.125)
    d.boite("os", 0.035, 0.3, 0.035, 0, 0.9, -0.13)
    d.boule("os", 0.22, 0, 1.33, 0, fin=2); d.boite("os", 0.2, 0.09, 0.17, 0, 1.15, -0.06); d.boite("nuit", 0.17, 0.012, 0.01, 0, 1.165, -0.15); d.boule("nuit", 0.025, 0, 1.25, -0.21)
    for x in (-0.05, 0, 0.05): d.boite("nuit", 0.01, 0.06, 0.01, x, 1.15, -0.15)
    d.boule("rouille", 0.24, 0, 1.42, 0, 1, 0.6, 1, fin=2); d.cyl("rouille", 0.25, 0.03, 0, 1.4, 0, cotes=10); d.cyl("rouille", 0.03, 0.14, 0, 1.6, 0, cotes=5, r2=0.005); d.boite("rouille", 0.05, 0.16, 0.03, 0, 1.33, -0.23)
    d.barre("rouille", 0.06, (0.34, 0.55, -0.16), (0.34, 1.25, -0.42)); d.boite("acier", 0.22, 0.045, 0.06, 0.34, 0.6, -0.18)
    for k, (x, h) in enumerate(((-0.17, 0.6), (-0.06, 0.75), (0.06, 0.55), (0.17, 0.7))): d.boite("rouge_fonce" if k % 2 else "rouge", 0.115, h, 0.02, x, 1.08 - h/2, 0.1, rx=0.1)
    d.boite("bois_fonce", 0.34, 0.06, 0.18, 0, 0.7, 0); d.boite("or", 0.07, 0.07, 0.02, 0, 0.7, -0.095); d.boite("bois", 0.1, 0.12, 0.06, -0.14, 0.62, -0.1)
    for s in (-1, 1):
        for k in (-1, 0, 1): d.barre("os", 0.018, (s*0.33 + k*0.025, 0.53, -0.14), (s*0.33 + k*0.035, 0.47, -0.17))
    for x in (-0.06, -0.02, 0.02, 0.06): d.boite("os", 0.03, 0.03, 0.02, x, 1.185, -0.16)
    d.boite("nuit", 0.012, 0.12, 0.012, 0.06, 1.44, -0.2, rz=0.5)
    d.cyl("bois_fonce", 0.24, 0.045, -0.39, 0.6, -0.14, axe="x", cotes=7); d.boule("rouille", 0.07, -0.42, 0.6, -0.14); d.boite("nuit", 0.02, 0.18, 0.03, -0.416, 0.72, -0.05, rx=0.4)
def chauve_souris(d):
    d.boule("chauve", 0.2, 0, 1.3, 0, 1, 1.15, 1, fin=2); d.boule("chauve_clair", 0.13, 0, 1.25, -0.11, 1, 1.1, 0.8, fin=2); d.boule("chauve", 0.17, 0, 1.52, -0.03, fin=2); d.boule("rose", 0.03, 0, 1.49, -0.19)
    for s in (-1, 1):
        d.cyl("chauve", 0.065, 0.2, s*0.11, 1.7, -0.02, cotes=5, r2=0.005, rz=-s*0.25); d.cyl("rose", 0.035, 0.13, s*0.11, 1.68, -0.045, cotes=5, r2=0.005, rz=-s*0.25)
        d.boule("flamme", 0.042, s*0.075, 1.55, -0.165); d.boule("nuit", 0.018, s*0.075, 1.55, -0.2); d.cyl("blanc", 0.004, 0.07, s*0.04, 1.41, -0.17, cotes=4, r2=0.02)
        e = (s*0.5, 1.66, 0.02); d.barre("chauve", 0.05, (s*0.15, 1.38, 0.02), e); d.boule("chauve", 0.04, *e)
        for f in ((s*1.0, 1.56, 0.02), (s*0.88, 1.2, 0.02), (s*0.6, 1.08, 0.02)): d.barre("chauve", 0.03, e, f)
        d.boite("chauve_clair", 0.36, 0.42, 0.012, s*0.33, 1.36, 0.045); d.boite("chauve_clair", 0.34, 0.4, 0.012, s*0.66, 1.37, 0.07, rz=-s*0.2); d.boite("chauve_clair", 0.2, 0.3, 0.012, s*0.9, 1.42, 0.095, rz=-s*0.45)
        d.barre("chauve", 0.03, (s*0.07, 1.12, 0), (s*0.08, 1.02, -0.03))
        for k in (-1, 0, 1): d.barre("rose", 0.014, (s*0.08, 1.02, -0.03), (s*0.08 + k*0.03, 0.97, -0.07))
        for x in (0.33, 0.62, 0.86): d.cyl("chauve_clair", 0.09, 0.014, s*x, 1.15, 0.05 + x*0.05, axe="z", cotes=6)
    for k in range(3): d.cyl("chauve", 0.035, 0.1, (k - 1)*0.05, 1.7, 0.0, cotes=4, r2=0.004)
    d.boule("chauve_clair", 0.09, 0, 1.4, -0.12, 1.2, 0.6, 0.8)
def araignee(d):
    d.boule("araignee", 0.3, 0, 0.38, 0.24, 1, 0.85, 1.2, fin=2); d.boule("araignee", 0.19, 0, 0.32, -0.14, fin=2); d.boule("coeur", 0.09, 0, 0.6, 0.24, 1, 0.4, 1.4)
    for s in (-1, 1):
        d.boule("coeur", 0.05, s*0.13, 0.57, 0.36, 1, 0.4, 1); d.boule("coeur", 0.05, s*0.075, 0.38, -0.3); d.boule("blanc", 0.016, s*0.075 - 0.01, 0.395, -0.345); d.boule("coeur", 0.028, s*0.15, 0.43, -0.24); d.boule("coeur", 0.022, s*0.05, 0.46, -0.27)
        d.cyl("os", 0.004, 0.1, s*0.05, 0.2, -0.31, cotes=5, r2=0.03)
        for k in range(4):
            a = (s*0.14, 0.32, -0.22 + k*0.11); b = (s*0.55, 0.66, -0.42 + k*0.27); c = (s*0.8, 0.0, -0.52 + k*0.33)
            d.barre("araignee", 0.05, a, b); d.boule("araignee", 0.045, *b); d.barre("araignee", 0.04, b, c); d.boule("roche_sombre", 0.035, c[0], 0.03, c[2])
            q = ((b[0] + c[0])/2, (b[1] + c[1])/2, (b[2] + c[2])/2); d.cyl("coeur", 0.03, 0.05, *q, cotes=5); d.barre("araignee", 0.015, q, (q[0] + s*0.07, q[1] + 0.05, q[2]))
    for k in range(3): d.boite("coeur", 0.3 - k*0.07, 0.02, 0.04, 0, 0.55 - k*0.06, 0.4 + k*0.06)
    d.barre("blanc", 0.012, (0, 0.4, 0.55), (0, 2.2, 0.6))
# ───────── les objets à ramasser
def piece_or(d): d.cyl("or", 0.2, 0.05, 0, 0.3, 0, axe="z", cotes=14); d.cyl("jaune", 0.15, 0.07, 0, 0.3, 0, axe="z", cotes=12); d.boite("or", 0.1, 0.1, 0.09, 0, 0.3, 0, rz=0.78); d.boule("blanc", 0.025, -0.08, 0.38, -0.04)
def coeur(d):
    for s in (-1, 1): d.boule("coeur", 0.14, s*0.105, 0.38, 0)
    d.cyl("coeur", 0.005, 0.3, 0, 0.2, 0, cotes=4, r2=0.21, ry=0.78); d.boule("blanc", 0.035, -0.13, 0.44, -0.1)
def cle(d):
    d.cyl("or", 0.13, 0.05, 0, 0.48, 0, axe="z", cotes=10); d.cyl("nuit", 0.065, 0.06, 0, 0.48, 0, axe="z", cotes=8); d.barre("or", 0.05, (0, 0.36, 0), (0, 0.06, 0)); d.boite("or", 0.12, 0.05, 0.05, 0.07, 0.1, 0); d.boite("or", 0.09, 0.05, 0.05, 0.055, 0.2, 0); d.boule("coeur", 0.03, 0, 0.61, 0)
def potion(d, mat="potion"):
    d.boule(mat, 0.19, 0, 0.2, 0, fin=2); d.cyl("argent", 0.065, 0.16, 0, 0.42, 0, cotes=8); d.cyl("argent", 0.085, 0.03, 0, 0.5, 0, cotes=8); d.cyl("bois", 0.06, 0.07, 0, 0.55, 0, cotes=8)
    d.boite("creme", 0.16, 0.1, 0.02, 0, 0.2, -0.185); d.boule("coeur", 0.03, 0, 0.2, -0.195); d.boule("blanc", 0.03, -0.1, 0.3, -0.12)
def lanterne(d):
    d.boite("acier", 0.22, 0.05, 0.22, 0, 0.03, 0); d.boite("flamme", 0.16, 0.22, 0.16, 0, 0.16, 0); d.boite("acier", 0.24, 0.05, 0.24, 0, 0.29, 0); d.cyl("acier", 0.06, 0.07, 0, 0.34, 0, cotes=6, r2=0.03)
    for x in (-0.09, 0.09):
        for z in (-0.09, 0.09): d.boite("acier", 0.025, 0.22, 0.025, x, 0.16, z)
    d.barre("acier", 0.02, (-0.1, 0.34, 0), (0, 0.5, 0)); d.barre("acier", 0.02, (0.1, 0.34, 0), (0, 0.5, 0))
def tarte(d):                                               # à manger dans les salles de repos
    d.cyl("bois", 0.22, 0.1, 0, 0.05, 0, cotes=12, r2=0.26); d.cyl("jaune_fonce", 0.26, 0.03, 0, 0.11, 0, cotes=12); d.cyl("rouge", 0.2, 0.03, 0, 0.125, 0, cotes=12)
    for k in range(4): d.boite("jaune_fonce", 0.4, 0.02, 0.035, 0, 0.145, -0.12 + k*0.08); d.boite("jaune_fonce", 0.035, 0.02, 0.4, -0.12 + k*0.08, 0.15, 0)
def carte(d): d.cyl("creme", 0.06, 0.5, 0, 0.1, 0, axe="x", cotes=8); d.cyl("rouge", 0.065, 0.06, 0, 0.1, 0, axe="x", cotes=8); d.boite("creme", 0.3, 0.01, 0.3, 0.05, 0.02, -0.2); d.boite("rouge", 0.08, 0.012, 0.02, 0.1, 0.03, -0.25, ry=0.78); d.boite("rouge", 0.08, 0.012, 0.02, 0.1, 0.03, -0.25, ry=-0.78)

# ───────── en plus : d'autres créatures
def champi_monstre(d):
    for s in (-1, 1): d.boule("creme", 0.11, s*0.12, 0.07, -0.03, 1, 0.7, 1.3); d.barre("creme", 0.07, (s*0.19, 0.36, 0), (s*0.34, 0.24, -0.08)); d.boule("creme", 0.06, s*0.35, 0.22, -0.09)
    d.cyl("creme", 0.23, 0.56, 0, 0.38, 0, cotes=9, r2=0.17); d.cyl("creme", 0.33, 0.04, 0, 0.66, 0, cotes=10); d.boule("champi", 0.4, 0, 0.74, 0.04, 1, 0.62, 1, fin=2, rx=-0.2)
    for k in range(7): a = k*0.9; d.boule("blanc", 0.06 + (k % 2)*0.03, 0.24*math.cos(a), 0.92 - (k % 3)*0.05, 0.04 + 0.24*math.sin(a), 1, 0.5, 1)
    for s in (-1, 1): d.boule("blanc", 0.06, s*0.085, 0.38, -0.17); d.boule("nuit", 0.032, s*0.085, 0.375, -0.215); d.boite("nuit", 0.1, 0.022, 0.02, s*0.085, 0.455, -0.19, rz=-s*0.45)
    d.boite("nuit", 0.12, 0.04, 0.02, 0, 0.26, -0.2); d.boite("blanc", 0.03, 0.03, 0.02, -0.03, 0.27, -0.21); champignon(d.sous(0.12, 0.96, 0.08), "champi_bleu", 0.7)
def golem(d):                                               # le chef de la grotte aux cristaux
    for s in (-1, 1):
        d.boite("roche", 0.32, 0.45, 0.36, s*0.26, 0.23, 0); d.boite("roche_sombre", 0.38, 0.14, 0.44, s*0.26, 0.07, -0.03); d.boule("roche", 0.3, s*0.66, 1.32, 0, tour=s); d.boite("roche_claire", 0.26, 0.6, 0.28, s*0.8, 0.86, 0, rz=s*0.12)
        d.boule("roche_sombre", 0.25, s*0.86, 0.44, -0.04, tour=s*2); d.boite("cristal_bleu", 0.09, 0.05, 0.03, s*0.1, 1.62, -0.19, rz=-s*0.25)
        d.cyl("cristal_violet", 0.1, 0.4, s*0.62, 1.62, 0.08, cotes=6, r2=0.01, rz=-s*0.4); d.cyl("cristal_violet", 0.07, 0.26, s*0.82, 1.5, 0.0, cotes=6, r2=0.01, rz=-s*0.9); d.boule("mousse", 0.16, s*0.6, 1.5, -0.12, 1.2, 0.3, 1)
        for k in range(3): d.boule("roche", 0.07, s*(0.78 + k*0.08), 0.3, -0.2, 1, 1, 1)
    d.boule("roche_claire", 0.56, 0, 1.0, 0, 1.1, 1, 0.9, tour=0.5); d.boite("roche", 0.7, 0.3, 0.5, 0, 0.56, 0); d.boite("roche", 0.4, 0.34, 0.36, 0, 1.62, -0.02); d.boite("roche_sombre", 0.44, 0.1, 0.4, 0, 1.8, -0.02); d.boite("nuit", 0.22, 0.04, 0.02, 0, 1.5, -0.2)
    d.cyl("cristal_violet", 0.17, 0.08, 0, 1.08, -0.5, axe="z", cotes=6); d.cyl("roche_sombre", 0.22, 0.06, 0, 1.08, -0.47, axe="z", cotes=6)
    for a, b in (((-0.3, 1.3, -0.48), (-0.12, 1.16, -0.52)), ((0.34, 0.9, -0.46), (0.16, 1.0, -0.52)), ((0.1, 0.8, -0.5), (-0.1, 0.66, -0.46))): d.barre("roche_sombre", 0.025, a, b)
    d.cyl("cristal_bleu", 0.1, 0.36, 0.1, 1.95, 0.05, cotes=6, r2=0.01, rz=-0.2); d.cyl("cristal_bleu", 0.07, 0.24, -0.1, 1.9, 0.0, cotes=6, r2=0.01, rz=0.3)
def taupe(d):                                               # la taupe marchande, avec sa boutique sur le dos
    d.boule("taupe", 0.38, 0, 0.45, 0, 1, 1.15, 1, fin=2); d.boule("creme", 0.27, 0, 0.36, -0.2, 1, 1.1, 0.7, fin=2); d.boule("taupe", 0.27, 0, 0.92, -0.06, fin=2)
    d.cyl("rose", 0.11, 0.26, 0, 0.87, -0.36, axe="z", cotes=7, r2=0.04); d.boule("coeur", 0.05, 0, 0.87, -0.5)
    for s in (-1, 1):
        d.boule("taupe", 0.13, s*0.16, 0.07, -0.08, 1, 0.6, 1.4); d.barre("taupe", 0.12, (s*0.32, 0.62, -0.05), (s*0.46, 0.42, -0.2)); d.boule("rose", 0.1, s*0.47, 0.4, -0.22)
        for k in (-1, 0, 1): d.cyl("creme", 0.025, 0.12, s*0.47 + k*0.05, 0.33, -0.3, axe="z", cotes=4, r2=0.004, rx=0.5)
        d.cyl("acier", 0.075, 0.02, s*0.1, 0.98, -0.3, axe="z", cotes=10); d.cyl("vitre", 0.06, 0.025, s*0.1, 0.98, -0.3, axe="z", cotes=10); d.boule("nuit", 0.022, s*0.1, 0.98, -0.315)
        for k in (-1, 0, 1): d.barre("creme", 0.012, (s*0.08, 0.85, -0.4), (s*0.3, 0.85 + k*0.05, -0.42))
    d.boite("acier", 0.06, 0.015, 0.02, 0, 0.98, -0.3)
    d.boule("rouge", 0.29, 0, 1.08, -0.04, 1, 0.6, 1, fin=2); d.cyl("rouge_fonce", 0.3, 0.04, 0, 1.07, -0.04, cotes=12); d.cyl("acier", 0.07, 0.08, 0, 1.2, -0.28, axe="z", cotes=8); d.cyl("flamme", 0.05, 0.02, 0, 1.2, -0.33, axe="z", cotes=8)
    d.boite("bleu", 0.5, 0.42, 0.03, 0, 0.42, -0.34); d.boite("jaune", 0.2, 0.14, 0.03, 0, 0.36, -0.36); d.barre("bleu", 0.04, (-0.24, 0.62, -0.3), (-0.2, 0.84, -0.1)); d.barre("bleu", 0.04, (0.24, 0.62, -0.3), (0.2, 0.84, -0.1))
    d.boite("bois", 0.7, 0.8, 0.4, 0, 0.75, 0.48); d.boite("bois_fonce", 0.74, 0.08, 0.44, 0, 1.17, 0.48); d.cyl("rouge", 0.11, 0.8, 0, 1.3, 0.48, axe="x", cotes=8); d.cyl("vert", 0.09, 0.7, 0, 1.47, 0.48, axe="x", cotes=8)
    potion(d.sous(-0.45, 0.6, 0.4, 0.6)); potion(d.sous(0.45, 0.6, 0.4, 0.6), "gluant_bleu"); d.barre("bois", 0.05, (0.3, 1.1, 0.6), (0.5, 1.95, 0.35)); d.barre("bois", 0.04, (0.5, 1.95, 0.35), (0.5, 1.9, -0.05)); lanterne(d.sous(0.5, 1.38, -0.05, 0.9))
    d.barre("bois", 0.05, (-0.3, 1.1, 0.6), (-0.42, 1.7, 0.5)); d.boite("creme", 0.36, 0.26, 0.03, -0.42, 1.75, 0.48); d.cyl("or", 0.07, 0.04, -0.42, 1.75, 0.45, axe="z", cotes=10)
    d.cyl("acier", 0.1, 0.12, -0.42, 0.85, 0.5, cotes=8, r2=0.13); d.boule("bois_fonce", 0.1, 0.36, 1.25, 0.3)
# ───────── en plus : des objets et du décor
def bombe(d):
    d.boule("nuit", 0.2, 0, 0.2, 0, fin=2); d.cyl("acier", 0.07, 0.07, 0, 0.41, 0, cotes=8); d.barre("creme", 0.03, (0, 0.43, 0), (0.08, 0.56, 0)); d.boule("flamme", 0.05, 0.09, 0.58, 0); d.boule("blanc", 0.04, -0.1, 0.28, -0.14)
    for k in range(4): a = k*1.6; d.boule("jaune", 0.015, 0.09 + 0.07*math.cos(a), 0.6 + 0.06*math.sin(a), 0)
def epee(d, lame="metal", garde="or"):
    d.barre(lame, 0.085, (0, 0.34, 0), (0, 1.0, 0)); d.cyl(lame, 0.05, 0.14, 0, 1.07, 0, cotes=4, r2=0.004); d.barre("blanc" if lame != "bois" else "bois_fonce", 0.02, (0, 0.38, -0.045), (0, 0.98, -0.045))
    d.boite(garde, 0.34, 0.06, 0.09, 0, 0.32, 0); d.boule(garde, 0.045, -0.17, 0.32, 0); d.boule(garde, 0.045, 0.17, 0.32, 0); d.barre("bois_fonce", 0.06, (0, 0.14, 0), (0, 0.3, 0)); d.boule(garde, 0.055, 0, 0.1, 0); d.boule("coeur" if garde == "or" else "cristal_bleu", 0.03, 0, 0.32, -0.05)
def bouclier(d, mat="bois", bord="acier"):
    d.cyl(mat, 0.3, 0.05, 0, 0.36, 0, axe="z", cotes=12); d.cyl(bord, 0.33, 0.03, 0, 0.36, 0.01, axe="z", cotes=12); d.boule("metal", 0.09, 0, 0.36, -0.04); d.boite(bord, 0.05, 0.58, 0.02, 0, 0.36, -0.03); d.boite(bord, 0.58, 0.05, 0.02, 0, 0.36, -0.03)
    for k in range(6): a = k*PI/3 + 0.5; d.boule("acier_clair", 0.02, 0.26*math.cos(a), 0.36 + 0.26*math.sin(a), -0.03)
def gemme(d, mat): d.cyl(mat, 0.01, 0.16, 0, 0.1, 0, cotes=6, r2=0.14); d.cyl(mat, 0.14, 0.08, 0, 0.22, 0, cotes=6, r2=0.08); d.boule("blanc", 0.02, -0.05, 0.26, -0.05)
def tresor(d):
    d.boule("or", 0.5, 0, 0.0, 0, 1.2, 0.55, 1, fin=2)
    for k in range(22): a = k*2.4; r = 0.1 + (k % 5)*0.1; d.cyl("or" if k % 3 else "jaune", 0.06, 0.02, r*math.cos(a)*1.2, 0.27 - r*0.3 + (k % 2)*0.01, r*math.sin(a), cotes=8, rx=(k % 5 - 2)*0.25, rz=(k % 3 - 1)*0.3)
    for x, z, m in ((0.3, -0.2, "cristal_bleu"), (-0.3, -0.1, "coeur"), (0.05, -0.36, "cristal_violet"), (-0.1, 0.2, "gluant")): gemme(d.sous(x, 0.1, z, 0.6), m)
    d.cyl("or", 0.04, 0.12, 0.12, 0.32, 0.05, cotes=8, r2=0.1); d.cyl("or", 0.07, 0.03, 0.12, 0.26, 0.05, cotes=8); d.barre("metal", 0.04, (-0.4, 0.05, 0.1), (-0.2, 0.6, 0.15)); d.boite("or", 0.16, 0.04, 0.04, -0.37, 0.14, 0.1); d.cyl("or", 0.1, 0.05, -0.05, 0.36, -0.02, cotes=8); d.boule("coeur", 0.03, -0.05, 0.39, -0.1)
def trophee(d):
    d.boite("bois_fonce", 0.3, 0.1, 0.3, 0, 0.05, 0); d.boite("or", 0.2, 0.03, 0.02, 0, 0.05, -0.155); d.cyl("or", 0.09, 0.05, 0, 0.125, 0, cotes=8, r2=0.04); d.cyl("or", 0.035, 0.14, 0, 0.22, 0, cotes=8); d.cyl("or", 0.06, 0.24, 0, 0.41, 0, cotes=10, r2=0.17); d.cyl("jaune", 0.15, 0.02, 0, 0.53, 0, cotes=10)
    for s in (-1, 1): d.barre("or", 0.03, (s*0.14, 0.5, 0), (s*0.24, 0.42, 0)); d.barre("or", 0.03, (s*0.24, 0.42, 0), (s*0.1, 0.33, 0))
    d.cyl("jaune", 0.07, 0.02, 0, 0.42, -0.13, axe="z", cotes=5)
def seau(d): d.cyl("acier", 0.13, 0.26, 0, 0.13, 0, cotes=10, r2=0.17); d.cyl("acier_clair", 0.175, 0.03, 0, 0.26, 0, cotes=10); d.cyl("eau_claire", 0.15, 0.02, 0, 0.255, 0, cotes=10); d.barre("acier", 0.02, (-0.17, 0.26, 0), (0, 0.44, 0)); d.barre("acier", 0.02, (0.17, 0.26, 0), (0, 0.44, 0))
def feu_de_camp(d):
    for k in range(9): a = k*PI*2/9; d.boule(R.choice(["roche", "roche_claire", "dalle3"]), 0.11, 0.38*math.cos(a), 0.06, 0.38*math.sin(a), tour=a)
    for a in (0, 1.05, 2.1): d.barre("bois_fonce", 0.09, (-0.3*math.cos(a), 0.06, -0.3*math.sin(a)), (0.3*math.cos(a), 0.14, 0.3*math.sin(a)))
    for x, z, h, m in ((0, 0, 0.5, "flamme"), (0.1, 0.05, 0.34, "flamme"), (-0.1, -0.04, 0.3, "flamme"), (0, -0.02, 0.3, "jaune")): d.cyl(m, 0.12, h, x, 0.12 + h/2, z, cotes=6, r2=0.01)
    for a in (0.5, 2.6, 4.7): d.barre("acier", 0.03, (0.5*math.cos(a), 0, 0.5*math.sin(a)), (0, 1.15, 0))
    d.barre("acier", 0.015, (0, 1.15, 0), (0, 0.95, 0)); d.boule("nuit", 0.2, 0, 0.78, 0, 1, 0.8, 1, fin=2); d.cyl("acier", 0.2, 0.03, 0, 0.86, 0, cotes=10); d.cyl("gluant", 0.17, 0.02, 0, 0.875, 0, cotes=10); d.barre("bois", 0.025, (0.05, 0.86, 0), (0.2, 1.08, 0.05))
def couchage(d): d.boite("bleu", 0.6, 0.06, 1.2, 0, 0.03, 0); d.boite("rouge", 0.62, 0.08, 0.7, 0, 0.07, -0.25); d.boule("creme", 0.17, 0, 0.1, 0.42, 1.3, 0.5, 0.8); d.cyl("rouge", 0.1, 0.62, 0, 0.14, -0.62, axe="x", cotes=8); d.boite("or", 0.2, 0.01, 0.2, 0, 0.115, -0.2, ry=0.78)
def panneau(d):
    d.barre("bois_fonce", 0.09, (0, 0, 0), (0, 1.5, 0)); d.cyl("roche", 0.16, 0.1, 0, 0.05, 0, cotes=7)
    for y, s, m in ((1.3, 1, "coeur"), (1.0, -1, "cristal_bleu"), (0.72, 1, "or")):
        d.boite("bois", 0.6, 0.2, 0.05, s*0.2, y, -0.06); d.boite("bois", 0.15, 0.15, 0.05, s*0.5, y, -0.06, rz=0.785); d.boule(m, 0.05, s*0.1, y, -0.1); d.boite("bois_fonce", 0.25, 0.03, 0.02, s*0.32, y, -0.09); d.boule("acier_clair", 0.02, 0, y, -0.1)
def ratelier(d):
    for x in (-0.6, 0.6): d.boite("bois_fonce", 0.1, 1.2, 0.1, x, 0.6, 0.15); d.boite("bois_fonce", 0.12, 0.08, 0.5, x, 0.04, 0)
    for y in (0.5, 1.1): d.boite("bois", 1.3, 0.08, 0.08, 0, y, 0.12)
    epee(d.sous(-0.4, 0.05, 0.05, 0.95), "bois", "bois_fonce"); epee(d.sous(-0.1, 0.05, 0.05, 0.95), "metal", "acier"); epee(d.sous(0.2, 0.05, 0.05, 1.0), "or", "or")
    d.barre("bois", 0.05, (0.45, 0.05, 0.02), (0.45, 1.25, 0.08)); d.boite("acier", 0.26, 0.24, 0.04, 0.55, 1.12, 0.07); d.cyl("acier", 0.12, 0.04, 0.68, 1.12, 0.07, axe="z", cotes=8)
    bouclier(d.sous(0.1, 0.0, -0.22, 0.8), "rouge", "or")
def projecteur(d):                                          # un projecteur de l'émission
    for a in (0.3, 2.4, 4.5): d.barre("acier", 0.035, (0.4*math.cos(a), 0, 0.4*math.sin(a)), (0, 1.0, 0))
    d.barre("acier", 0.05, (0, 1.0, 0), (0, 1.5, 0)); d.cyl("nuit", 0.19, 0.34, 0, 1.6, -0.05, axe="z", cotes=10, rx=0.3); d.cyl("flamme", 0.16, 0.02, 0, 1.55, -0.22, axe="z", cotes=10, rx=0.3)
    for s in (-1, 1): d.boite("nuit", 0.03, 0.3, 0.2, s*0.21, 1.55, -0.28, rx=0.3, ry=s*0.3)
    d.boite("jaune", 0.12, 0.05, 0.02, 0, 1.75, 0.02)
def ecran(d):                                               # le tableau des scores de l'émission
    d.boite("nuit", 1.9, 1.15, 0.1, 0, 0, 0); d.boite("ecran", 1.74, 1.0, 0.02, 0, 0, -0.055); d.boite("or", 1.96, 0.07, 0.14, 0, 0.6, 0); d.boite("or", 1.96, 0.07, 0.14, 0, -0.6, 0)
    d.cyl("or", 0.2, 0.03, -0.6, 0.2, -0.07, axe="z", cotes=5); d.cyl("jaune", 0.1, 0.035, -0.6, 0.2, -0.075, axe="z", cotes=5)
    for k in range(3): d.boule("coeur", 0.07, -0.78 + k*0.18, -0.25, -0.07, 1, 1, 0.4)
    for k, (l, m) in enumerate(((0.8, "gluant"), (0.55, "cristal_bleu"), (0.3, "flamme"))): d.boite(m, l, 0.1, 0.02, 0.0 + l/2, 0.3 - k*0.2, -0.07); d.boule("blanc", 0.045, -0.12, 0.3 - k*0.2, -0.07, 1, 1, 0.4)
    d.boule("coeur", 0.05, 0.75, 0.38, -0.07); d.boite("blanc", 0.5, 0.04, 0.02, 0.35, -0.3, -0.07); d.boite("blanc", 0.3, 0.04, 0.02, 0.25, -0.38, -0.07)
    for s in (-1, 1): d.cyl("acier", 0.03, 0.5, s*0.8, 0.85, 0.02, cotes=6); d.cyl("nuit", 0.09, 0.14, s*0.98, 0.4, -0.02, axe="z", cotes=8)
def banniere(d):
    d.barre("bois_fonce", 0.06, (-0.5, 0, 0), (0.5, 0, 0)); d.boule("or", 0.06, -0.52, 0, 0); d.boule("or", 0.06, 0.52, 0, 0); d.boite("rouge", 0.8, 1.2, 0.03, 0, -0.62, 0)
    for s in (-1, 1): d.boite("rouge", 0.3, 0.3, 0.03, s*0.2, -1.22, 0, rz=0.785); d.boite("or", 0.05, 1.2, 0.035, s*0.36, -0.62, -0.003)
    d.cyl("or", 0.24, 0.03, 0, -0.5, -0.02, axe="z", cotes=5); d.cyl("nuit", 0.1, 0.035, 0, -0.5, -0.025, axe="z", cotes=10); d.cyl("cristal_bleu", 0.05, 0.04, 0, -0.5, -0.03, axe="z", cotes=8)
def chaine(d, n=7):
    d.boite("acier", 0.14, 0.14, 0.06, 0, 0, 0)
    for k in range(n): d.boite("acier" if k % 2 else "acier_clair", 0.03 if k % 2 else 0.09, 0.13, 0.09 if k % 2 else 0.03, 0, -0.1 - k*0.1, -0.05)
    d.cyl("acier", 0.1, 0.04, 0, -0.16 - n*0.1, -0.05, axe="z", cotes=8); d.cyl("nuit", 0.06, 0.05, 0, -0.16 - n*0.1, -0.05, axe="z", cotes=8)
def liane(d, l=1.4):
    x = 0
    for k in range(int(l/0.2)):
        x2 = x + (R.random() - 0.5)*0.12; d.barre("mousse", 0.035, (x, -k*0.2, 0), (x2, -(k + 1)*0.2, 0)); x = x2
        if k % 2: d.boule("vert", 0.07, x + 0.07*(1 if k % 4 == 1 else -1), -(k + 1)*0.2, -0.02, 1.3, 0.5, 0.6)
def gravats(d):
    for k in range(9): a = k*2.2; r = 0.1 + (k % 3)*0.16; d.boule(R.choice(["roche", "roche_claire", "roche_sombre"]), 0.2 - (k % 3)*0.04, r*math.cos(a), 0.1 + (0.12 if k < 3 else 0), r*math.sin(a), tour=a, rx=a)
def pics(d):
    d.boite("roche_sombre", 0.9, 0.06, 0.9, 0, 0.03, 0); d.boite("acier", 0.8, 0.03, 0.8, 0, 0.07, 0)
    for i in range(3):
        for j in range(3): d.cyl("metal", 0.07, 0.36, -0.26 + i*0.26, 0.26, -0.26 + j*0.26, cotes=6, r2=0.004); d.cyl("nuit", 0.085, 0.01, -0.26 + i*0.26, 0.09, -0.26 + j*0.26, cotes=6)
def levier(d): d.boite("roche", 0.4, 0.16, 0.3, 0, 0.08, 0); d.boite("nuit", 0.28, 0.02, 0.06, 0, 0.165, 0); d.barre("acier", 0.05, (0, 0.14, 0), (0.2, 0.6, 0)); d.boule("coeur", 0.08, 0.22, 0.64, 0); d.boule("or", 0.03, -0.14, 0.17, -0.1)
def dalle_pression(d):
    d.boite("roche_sombre", 0.9, 0.06, 0.9, 0, 0.03, 0); d.boite("or", 0.7, 0.05, 0.7, 0, 0.08, 0); d.cyl("jaune", 0.2, 0.02, 0, 0.11, 0, cotes=5)
    for x in (-0.4, 0.4):
        for z in (-0.4, 0.4): d.boule("roche", 0.09, x, 0.07, z)
def cage(d):
    d.boite("acier", 0.9, 0.06, 0.9, 0, 0.03, 0); d.boite("acier", 0.9, 0.06, 0.9, 0, 1.0, 0); d.cyl("acier", 0.07, 0.14, 0, 1.1, 0, cotes=6); d.cyl("acier", 0.1, 0.03, 0, 1.2, 0, axe="z", cotes=8)
    for k in range(5):
        for x, z in ((-0.4 + k*0.2, -0.4), (-0.4 + k*0.2, 0.4), (-0.4, -0.4 + k*0.2), (0.4, -0.4 + k*0.2)): d.cyl("acier_clair", 0.02, 0.94, x, 0.52, z, cotes=5)
    d.boite("or", 0.12, 0.16, 0.04, 0, 0.5, -0.43); gluant(d.sous(0, 0.06, 0, 0.55), "gluant_bleu")
def pont(d, l=3.0):
    for k in range(int(l/0.3)): d.boite("bois" if k % 2 else "brun", 0.27, 0.07, 1.0, -l/2 + 0.15 + k*0.3, 0.3 + (R.random() - 0.5)*0.03, 0, ry=(R.random() - 0.5)*0.08)
    for z in (-0.5, 0.5):
        d.barre("bois_fonce", 0.07, (-l/2, 0.28, z), (l/2, 0.28, z))
        for x in (-l/2, l/2): d.boite("bois_fonce", 0.1, 0.7, 0.1, x, 0.5, z); d.boule("bois", 0.07, x, 0.87, z)
        d.barre("creme", 0.03, (-l/2, 0.78, z), (0, 0.62, z)); d.barre("creme", 0.03, (0, 0.62, z), (l/2, 0.78, z))
def escalier(d):                                            # l'escalier vers l'étage du dessous
    for x, z, sx, sz in ((-0.95, 0, 0.5, 2.6), (0.95, 0, 0.5, 2.6), (0, 1.25, 1.4, 0.5)): d.boite("dalle", sx, 1.0, sz, x, 0.5, z)
    d.boite("nuit", 1.4, 0.02, 2.0, 0, 0.02, 0)
    for k in range(6): d.boite("dalle3" if k % 2 else "dalle2", 1.4, 0.16, 0.4, 0, 0.92 - k*0.16, -0.95 + k*0.36)
    for s in (-1, 1): d.boite("roche_claire", 0.56, 0.12, 2.7, s*0.95, 1.06, 0); d.boite("roche_claire", 0.3, 0.5, 0.3, s*0.95, 1.36, -1.1); d.boule("cristal_bleu", 0.13, s*0.95, 1.72, -1.1)
    d.boite("roche_claire", 1.5, 0.12, 0.56, 0, 1.06, 1.25); d.boite("or", 0.5, 0.3, 0.04, 0, 1.3, 1.0); d.cyl("nuit", 0.01, 0.2, 0, 1.3, 0.97, cotes=3, r2=0.12, rx=PI)

def rendre(fichier, machines, cam, vise, lens, res, sol=(0.72, 0.7, 0.68), soleil=2.6, ciel=0.55, lampes=(), ech=40):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for m in machines: m.objets(0, 0)
    sc = bpy.context.scene
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=120); me = bpy.data.meshes.new("sol"); bm.to_mesh(me)
    ms = bpy.data.materials.new("sol"); ms.use_nodes = True; ms.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*sol, 1); me.materials.append(ms); o = bpy.data.objects.new("sol", me); o.location.z = -2.2 if lampes else -0.01; sc.collection.objects.link(o)
    so = bpy.data.lights.new("soleil", "SUN"); so.energy = soleil; so.color = (0.75, 0.8, 1) if lampes else (1, 0.95, 0.86); so.angle = 0.08; o = bpy.data.objects.new("soleil", so); o.rotation_euler = (0.7, 0.1, 2.35); sc.collection.objects.link(o)
    for k, (x, y, z, c, w) in enumerate(lampes):
        l = bpy.data.lights.new("l%d" % k, "POINT"); l.energy = w; l.color = c; l.shadow_soft_size = 0.15; o = bpy.data.objects.new("l%d" % k, l); o.location = (x, -z, y); sc.collection.objects.link(o)
    w = bpy.data.worlds.new("ciel"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.3, 0.34, 0.55, 1) if lampes else (0.6, 0.66, 0.8, 1); w.node_tree.nodes["Background"].inputs[1].default_value = ciel; sc.world = w
    c = bpy.data.cameras.new("cam"); c.lens = lens; oc = bpy.data.objects.new("cam", c); oc.location = cam; sc.collection.objects.link(oc); sc.camera = oc
    dv = Vector(vise) - oc.location; oc.rotation_euler = dv.to_track_quat("-Z", "Y").to_euler()
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = ech; sc.render.threads_mode = "FIXED"; sc.render.threads = 2; sc.cycles.max_bounces = 3
    try: sc.cycles.use_denoising = True
    except Exception: pass
    sc.render.resolution_x, sc.render.resolution_y = res; sc.view_settings.view_transform = "Standard"
    try:
        sc.render.use_freestyle = True; fs = sc.view_layers[0].freestyle_settings
        if "encre" not in fs.linesets: ls = fs.linesets.new("encre"); ls.linestyle.thickness = 1.3; ls.linestyle.color = (0.07, 0.06, 0.1); ls.select_silhouette = True; ls.select_border = True; ls.select_crease = True; fs.crease_angle = math.radians(125)
    except Exception: pass
    sc.render.filepath = fichier; bpy.ops.render.render(write_still=True)

def salle():
    m = Machine("salle"); d = D(m); N = 10
    paves(d, N, trous=[(1.0, 3.9, -4.0, -1.6)]); paroi(d, N); mare(d, 1.0, 3.9, -4.0, -1.6)
    porte(D(m, 1.8, 0, 5.05)); torche(D(m, 0.35, 0.5, 4.75)); torche(D(m, 3.25, 0.5, 4.75))
    tunnel(D(m, -5.0, 0, -1.4)); rails(d, -5.2, -1.2, -1.4); wagonnet(D(m, -3.2, 0.1, -1.4))
    for x, z, mat in ((-4.2, 4.1, "cristal_bleu"), (4.3, 0.4, "cristal_violet"), (-4.3, -4.2, "cristal_bleu")): cristaux(D(m, x, 0.1, z), mat)
    for x, z, t in ((-2.6, 4.3, 1.1), (4.3, -4.4, 0.8), (-4.4, 1.6, 0.9), (0.2, -4.4, 0.6), (4.4, 2.6, 0.7)): stalagmite(D(m, x, 0.1, z), t)
    tonneau(D(m, 3.9, 0.15, 4.3)); tonneau(D(m, 4.5, 0.15, 3.7)); caisse(D(m, 4.4, 0.15, 1.7)); caisse(D(m, 4.45, 0.75, 1.75, 0.8), 0.6); sac(D(m, 3.7, 0.15, 1.9)); sac(D(m, 4.0, 0.15, 3.4, 0.8)); pioche(D(m, 3.75, 0.15, 1.35))
    echelle(D(m, -1.2, 0, 4.3))
    for x, z in ((-2.9, 2.4), (-2.9, 3.2), (-3.7, 2.4), (-3.7, 3.2)): d.boite("dalle3", 0.84, 0.22, 0.84, x, 0.28, z, ry=(R.random() - 0.5)*0.1)
    coffre(D(m, -3.3, 0.39, 2.85, 1.15)); [d.cyl("or", 0.06, 0.02, -2.6 + k*0.13, 0.41, 2.2 + (k % 2)*0.2, cotes=8) for k in range(3)]
    champignons(D(m, 4.3, 0.15, -1.2), "champi_bleu"); champignons(D(m, -0.8, 0.15, 4.4, 0.9), "champi"); champignons(D(m, 0.6, 0.15, -3.6, 0.7), "champi_bleu"); champignons(D(m, -4.4, 0.15, 0.4, 0.8), "champi")
    ossements(D(m, 0.2, 0.17, 3.3)); toile(D(m, -4.75, 4.0, 4.9)); camera_volante(D(m, -2.2, 2.4, -0.2, 1.3))
    for k in range(14):                                       # la piste de l'émission : un cercle de dalles dorées
        a = k*PI*2/14; d.boite("or" if k % 2 else "jaune_fonce", 0.42, 0.03, 0.2, 0.3 + 1.75*math.cos(a), 0.2, -0.9 + 1.75*math.sin(a), ry=-a + PI/2)
    d.cyl("or", 0.34, 0.03, 0.3, 0.2, -0.9, cotes=5)
    pont(D(m, 2.45, -0.05, -2.8), 3.3); [d.boule("flamme", 0.08, x, 0.07, z, 1.8, 0.4, 0.8) for x, z in ((1.6, -3.5), (3.2, -2.1))]
    feu_de_camp(D(m, -3.5, 0.17, -3.2)); couchage(D(m, -2.3, 0.18, -4.1, 0.9)); seau(D(m, -4.2, 0.17, -2.6)); panneau(D(m, -0.9, 0.17, -4.4, 0.9))
    ecran(D(m, -3.2, 3.2, 4.72, 1.1)); banniere(D(m, 4.4, 3.9, 4.75, 1.1)); banniere(D(m, -0.4, 3.75, 4.8, 0.9)); chaine(D(m, -2.0, 2.6, 4.75)); chaine(D(m, 2.9, 3.6, 4.8), 4)
    for x in (-4.4, -3.6, -1.9, 0.9, 2.6, 3.7, 4.7): liane(D(m, x, 4.15, 4.72), 0.8 + R.random()*1.2)
    for x, z in ((-2.0, 4.4), (1.0, -4.5)[::1], (4.5, -0.3), (-4.5, 3.0), (4.6, 4.5), (-4.5, -4.6)): gravats(D(m, x, 0.15, z, 0.8))
    projecteur(D(m, 4.5, 0.17, -3.3, 1.1)); projecteur(D(m, -4.5, 0.17, 2.2, 1.0)); tresor(D(m, -2.6, 0.4, 2.3, 0.5)); trophee(D(m, -3.9, 0.39, 2.3, 0.8)); bombe(D(m, 3.4, 0.17, 1.6, 0.8)); epee(D(m, 4.75, 0.2, 2.5, 0.9), "metal", "acier")
    taupe(D(m, 3.3, 0.17, 0.2, 1.05)); champi_monstre(D(m, -1.6, 0.17, -2.6)); coffre(D(m, 4.3, 0.17, -2.2), "vorace"); pics(D(m, 1.6, 0.14, 1.0, 0.9)); levier(D(m, -0.6, 0.17, 3.9)); dalle_pression(D(m, -1.5, 0.12, -0.6, 0.9))
    heros(D(m, 0.1, 0.17, -1.0, 1.15)); chien(D(m, 1.25, 0.17, -0.6, 1.1)); gluant(D(m, -1.5, 0.17, 1.3)); gluant(D(m, -0.4, 0.17, 2.0, 0.65), "gluant_bleu"); squelette(D(m, 2.0, 0.17, 2.6, 1.1)); chauve_souris(D(m, 1.0, 1.1, 3.6, 1.1)); araignee(D(m, -3.7, 0.17, 0.2))
    L = [(0.35, 2.7, 4.3, (1, 0.55, 0.2), 320), (3.25, 2.7, 4.3, (1, 0.55, 0.2), 320), (-4.6, 2.0, -0.6, (1, 0.7, 0.3), 160), (-4.0, 0.9, 3.8, (0.3, 0.7, 1), 90), (4.0, 0.9, 0.3, (0.75, 0.4, 1), 90), (-4.0, 0.9, -4.0, (0.3, 0.7, 1), 90),
         (4.2, 0.6, -1.4, (0.3, 0.95, 0.9), 30), (0.1, 2.1, -1.6, (1, 0.9, 0.7), 60), (-3.5, 0.8, -3.2, (1, 0.55, 0.2), 140), (3.6, 1.9, 0.0, (1, 0.8, 0.4), 40)]
    return m, L

if __name__ == "__main__":
    Dossier = sys.argv[1]; quoi = sys.argv[2:] or ["salle", "persos", "monstres", "objets", "decor"]
    if "salle" in quoi:
        m, L = salle(); rendre(Dossier + "/grotte-salle.png", [m], (10.5, 12.0, 11.0), (-0.5, -0.4, 0.9), lens=44, res=(1500, 1000), sol=(0.03, 0.03, 0.05), soleil=0.9, ciel=0.35, lampes=L, ech=56)
    if "persos" in quoi:
        m = Machine("persos")
        heros(D(m, 1.9, 0, 0, 1.3)); chien(D(m, 0.45, 0, 0.1, 1.3)); taupe(D(m, -1.3, 0, 0.2, 1.15)); camera_volante(D(m, -2.7, 1.3, 0, 1.4))
        rendre(Dossier + "/grotte-personnages.png", [m], (0.6, 8.2, 3.6), (-0.2, -0.3, 0.95), lens=50, res=(1500, 1000), ech=36)
    if "monstres" in quoi:
        m = Machine("monstres")
        gluant(D(m, 3.2, 0, 0)); gluant(D(m, 2.2, 0, 0.1, 0.65), "gluant_bleu"); gluant(D(m, 1.1, 0, 0.1, 0.9), "gluant_feu", piquant=True); champi_monstre(D(m, -0.1, 0, 0, 1.1)); araignee(D(m, -1.7, 0, 0.2, 1.05)); coffre(D(m, -3.4, 0, 0.1, 1.15), "vorace")
        squelette(D(m, 3.0, 0, 2.6, 1.2)); chauve_souris(D(m, 1.3, 0.2, 2.6, 1.2)); gluant(D(m, -0.6, 0, 2.9, 1.4), "gluant_roi", True); golem(D(m, -3.0, 0, 3.0, 1.25))
        rendre(Dossier + "/grotte-monstres.png", [m], (2.0, 9.8, 5.2), (-0.2, -1.1, 0.9), lens=50, res=(1500, 1000), ech=36)
    if "objets" in quoi:
        m = Machine("objets")
        for k, f in enumerate((piece_or, coeur, cle, potion, lanterne, tarte, carte, bombe)): f(D(m, 3.6 - k*0.95, 0, -1.2, 1.2))
        potion(D(m, 0.35, 0, -0.75, 0.9), "gluant_bleu")
        for k, c in enumerate(("coeur", "cristal_bleu", "gluant", "cristal_violet")): gemme(D(m, -3.9 - (k % 2)*0.5, 0, -1.4 + (k//2)*0.5, 1.1), c)
        for k, (a, b) in enumerate((("bois", "bois_fonce"), ("metal", "acier"), ("or", "or"))): epee(D(m, 3.7 - k*0.6, 0, 0.8, 1.1), a, b)
        for k, (a, b) in enumerate((("bois", "acier"), ("rouge", "or"), ("cristal_bleu", "metal"))): bouclier(D(m, 1.6 - k*0.85, 0, 0.8, 1.1), a, b)
        for k, c in enumerate(("bronze", "argent", "or")): boite_recompense(D(m, -1.3 - k*0.85, 0, 0.8, 1.1), c)
        trophee(D(m, -4.0, 0, 0.8, 1.3))
        coffre(D(m, 3.4, 0, 3.0, 1.2)); coffre(D(m, 2.0, 0, 3.0, 1.2), True); tresor(D(m, 0.3, 0.1, 3.0, 1.1)); tonneau(D(m, -1.2, 0, 3.0, 1.1)); caisse(D(m, -2.2, 0, 3.0)); sac(D(m, -3.1, 0, 3.0)); seau(D(m, -3.9, 0, 3.0, 1.2))
        rendre(Dossier + "/grotte-objets.png", [m], (0.8, 10.0, 6.0), (-0.1, -0.9, 0.55), lens=46, res=(1500, 1000), ech=36)
    if "decor" in quoi:
        m = Machine("decor")
        feu_de_camp(D(m, 4.6, 0, -1.6)); couchage(D(m, 3.4, 0, -1.6)); panneau(D(m, 2.2, 0, -1.6)); levier(D(m, 1.2, 0, -1.6, 1.2)); dalle_pression(D(m, 0.0, 0, -1.6)); pics(D(m, -1.2, 0, -1.6)); champignons(D(m, -2.3, 0, -1.6), "champi"); champignons(D(m, -3.2, 0, -1.6), "champi_bleu"); ossements(D(m, -4.3, 0, -1.6, 1.2)); gravats(D(m, -5.4, 0, -1.6))
        ratelier(D(m, 4.4, 0, 0.9)); projecteur(D(m, 2.9, 0, 0.9)); cage(D(m, 1.6, 0, 0.9)); torche(D(m, 0.6, 0, 0.9), False); cristaux(D(m, -0.5, 0, 0.9), "cristal_violet"); cristaux(D(m, -1.6, 0, 0.9, 0.8), "cristal_bleu"); stalagmite(D(m, -2.7, 0, 0.9)); pioche(D(m, -3.8, 0, 0.9)); wagonnet(D(m, -5.0, 0, 0.9))
        pont(D(m, 3.9, 0, 3.8), 2.7); escalier(D(m, 1.0, 0, 4.2)); porte(D(m, -1.9, 0, 4.4)); torche(D(m, -0.45, 0.4, 4.35)); torche(D(m, -3.35, 0.4, 4.35)); ecran(D(m, -5.2, 1.5, 4.4)); banniere(D(m, -7.0, 2.4, 4.4)); chaine(D(m, 5.9, 2.0, 4.0)); liane(D(m, 6.4, 2.2, 4.0), 1.8)
        rendre(Dossier + "/grotte-decor.png", [m], (-0.4, 13.5, 8.2), (-0.4, -1.6, 0.6), lens=42, res=(1500, 1000), ech=36)
