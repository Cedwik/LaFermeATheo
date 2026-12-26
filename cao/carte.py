# Plan de la grande carte de La ferme de Théo : 1 200 x 1 000 m. Écrit carte.json (les données du futur jeu) et carte.png (le dessin).
import json, math, random
import numpy as np
from shapely.geometry import Point, Polygon, LineString, MultiPoint, box
from shapely.ops import voronoi_diagram, unary_union
from scipy.interpolate import splprep, splev
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as Poly, Rectangle
random.seed(7); np.random.seed(7)
L, H = 1200, 1000
def courbe(pts, n=200, s=0):
    p = np.array(pts, float); tck, _ = splprep([p[:,0], p[:,1]], s=s, k=min(3, len(p)-1)); u = np.linspace(0, 1, n)
    x, y = splev(u, tck); return list(zip(x, y))
def tache(cx, cz, r, n=14, bosse=0.28):          # une forme arrondie irrégulière (bois, lac)
    a0 = random.random()*6.28; pts = []
    for k in range(n):
        a = a0 + k*6.283/n; rr = r*(1 + random.uniform(-bosse, bosse)); pts.append((cx + math.cos(a)*rr*1.15, cz + math.sin(a)*rr*0.9))
    return Polygon(courbe(pts + [pts[0]], 80)).buffer(0)
def lisse(pts, pas=12):            # une courbe qui passe par tous les points (Catmull-Rom), découpée en petits bouts de « pas » mètres
    p = [pts[0]] + list(pts) + [pts[-1]]; out = []
    for i in range(1, len(p)-2):
        p0, p1, p2, p3 = map(np.array, (p[i-1], p[i], p[i+1], p[i+2])); n = max(2, int(np.linalg.norm(p2-p1)/pas))
        for k in range(n):
            t = k/n; out.append(tuple(0.5*((2*p1) + (-p0+p2)*t + (2*p0-5*p1+4*p2-p3)*t*t + (-p0+3*p1-3*p2+p3)*t**3)))
    out.append(tuple(pts[-1])); return out
monde = box(-L/2, -H/2, L/2, H/2)
route = LineString(lisse([(-600,124),(-500,112),(-400,92),(-310,66),(-262,58),(-240,58),(-216,58),(-100,58),(0,58),(124,58),(150,58),(170,58),(230,66),(320,50),(410,2),(500,-50),(600,-72)]))
route_nord = LineString(lisse([(196,61),(222,-30),(206,-150),(262,-262),(330,-336),(352,-500)]))
riviere = LineString(lisse([(130,-500),(64,-410),(-50,-346),(-160,-262),(-246,-170),(-330,-70),(-462,-26),(-600,24)]))
lac = tache(-250, -168, 46, bosse=0.2)
ferme = box(-52, 12, 84, 52)                         # la cour, le hangar, la maison, l'enclos
bourg = tache(-345, 150, 92, bosse=0.16); hameau = tache(322, -330, 48, bosse=0.15); parc = tache(-190, 190, 50, bosse=0.12)
bois = [tache(150, -62, 92), tache(-440, -372, 112), tache(430, 300, 118), tache(-110, 356, 62), tache(500, -330, 70), tache(40, 250, 44)]
interdit = unary_union([route.buffer(15), route_nord.buffer(13), riviere.buffer(24), lac.buffer(16), ferme.buffer(58), bourg.buffer(22), hameau.buffer(20), parc.buffer(16)] + [b.buffer(12) for b in bois])
libre = monde.buffer(-26).difference(interdit)
# des graines de champs sur une grille bousculée, puis un partage du terrain entre elles
graines = []
for i in range(-6, 7):
    for j in range(-5, 6):
        p = Point(i*104 + random.uniform(-26, 26) + (j % 2)*40, j*100 + random.uniform(-24, 24))
        if libre.contains(p) and p.distance(interdit) > 30: graines.append(p)
cellules = voronoi_diagram(MultiPoint(graines), envelope=monde)
champs = []
for c in cellules.geoms:
    g = [p for p in graines if c.contains(p)]
    if not g: continue
    p = g[0]; nord = p.y < -40 or abs(p.x) > 330                      # au nord et aux bouts de la carte : les collines (C) ; ailleurs le bocage (B)
    forme = c.intersection(p.buffer(random.uniform(62, 88))).intersection(libre)
    if forme.geom_type != "Polygon": forme = max(getattr(forme, "geoms", [forme]), key=lambda q: q.area) if not forme.is_empty else forme
    if forme.is_empty: continue
    if nord: forme = forme.buffer(-22).buffer(16)                       # arrondi
    else: forme = forme.buffer(-7).simplify(9)                           # anguleux, avec la place d'une haie
    if forme.geom_type != "Polygon" or forme.area < 3200: continue
    champs.append({"forme": forme, "type": "C" if nord else "B", "d": p.distance(Point(10, 30))})
champs.sort(key=lambda c: c["d"]); champs = champs[:24]
# le champ de la maison, juste devant la ferme, là où étaient les quatre premiers champs : c'est le champ offert au départ
maison = Polygon([(-46,-40),(-10,-43),(13,-37),(15,-6),(12,12),(-20,13),(-47,10),(-49,-16)]).buffer(-4).buffer(4)
champs.insert(0, {"forme": maison, "type": "C", "d": 0})
for n, c in enumerate(champs):
    c["n"] = n + 1; a = c["forme"].area; c["aire"] = round(a)
    c["prix"] = 0 if n == 0 else int(round((a/9)*(0.55 + c["d"]/900)/50.0)*50)       # plus grand et plus loin = plus cher
chemins = unary_union([c["forme"] for c in champs]).buffer(9).difference(interdit.buffer(-6))
# un pont de pierre sur la rivière, en travers du courant
d = riviere.project(Point(-105, -305)); a, b = riviere.interpolate(d-4), riviere.interpolate(d+4); m = riviere.interpolate(d)
pont = {"x": round(m.x, 1), "z": round(m.y, 1), "cap": round(math.atan2(b.x-a.x, b.y-a.y) + math.pi/2, 3), "long": 36, "large": 8}
json.dump({"largeur": L, "hauteur": H, "pont": pont,
  "route": [[round(x,1), round(z,1)] for x, z in route.coords], "route_nord": [[round(x,1), round(z,1)] for x, z in route_nord.coords],
  "riviere": [[round(x,1), round(z,1)] for x, z in riviere.coords], "lac": [[round(x,1), round(z,1)] for x, z in lac.simplify(0.3).exterior.coords],
  "lac_eau": [[round(x,1), round(z,1)] for x, z in lac.buffer(9).simplify(0.4).exterior.coords],
  "bois": [[[round(x,1), round(z,1)] for x, z in b.simplify(2).exterior.coords] for b in bois],
  "bourg": [round(bourg.centroid.x), round(bourg.centroid.y)], "hameau": [round(hameau.centroid.x), round(hameau.centroid.y)],
  "champs": [{"n": c["n"], "type": c["type"], "aire": c["aire"], "prix": c["prix"], "bord": [[round(x,1), round(z,1)] for x, z in c["forme"].simplify(1.2).exterior.coords]} for c in champs]},
  open("carte.json", "w"), ensure_ascii=False)
# ----- le dessin -----
fig, ax = plt.subplots(figsize=(12, 10.6), dpi=110); ax.set_facecolor("#86b85a")
des = lambda g, **k: ax.add_patch(Poly(np.array(g.exterior.coords), closed=True, **k))
for b in bois: des(b, fc="#3f7d3c", ec="#2c5c2b", lw=1.2)
for g in (chemins.geoms if hasattr(chemins, "geoms") else [chemins]): des(g, fc="#c9a877", ec="none", alpha=.85)
x, z = riviere.xy; ax.plot(x, z, color="#5aa9dc", lw=9, solid_capstyle="round"); des(lac, fc="#5aa9dc", ec="#3d86b6", lw=1)
for r, l in ((route, 6), (route_nord, 4.5)): x, z = r.xy; ax.plot(x, z, color="#55585d", lw=l, solid_capstyle="round"); ax.plot(x, z, color="#f2efe4", lw=.7, ls=(0, (6, 6)))
des(bourg, fc="#d9d2c3", ec="#8b8477", lw=1.2); des(hameau, fc="#d9d2c3", ec="#8b8477", lw=1.2); des(parc, fc="#f3c4d8", ec="#c7789c", lw=1.2)
for k in range(26):                                   # des maisons le long de rues courbes
    a = k*2.4; r = 18 + (k*37 % 62); px, pz = bourg.centroid.x + math.cos(a)*r*1.1, bourg.centroid.y + math.sin(a)*r*.85
    ax.add_patch(Rectangle((px-5, pz-4), 10, 8, angle=math.degrees(a), fc=["#c8553d", "#3f7fc4", "#5f9a4a", "#d9a441"][k % 4], ec="#4a3320", lw=.5))
for k in range(8):
    a = k*0.8; px, pz = hameau.centroid.x + math.cos(a)*26, hameau.centroid.y + math.sin(a)*22
    ax.add_patch(Rectangle((px-5, pz-4), 10, 8, angle=math.degrees(a), fc=["#c8553d", "#5f9a4a"][k % 2], ec="#4a3320", lw=.5))
tons = {"B": ["#b06a41", "#e2c24f", "#8a4a2c", "#c9d27a"], "C": ["#a4613b", "#e7cc5c", "#7f452a", "#b9cf6f"]}
for c in champs:
    f = c["forme"]; des(f, fc=tons[c["type"]][c["n"] % 4], ec="#4a2d18" if c["type"] == "C" else "#2f6a33", lw=1.1 if c["type"] == "C" else 2.2)
    ax.text(f.representative_point().x, f.representative_point().y - 6, str(c["n"]), ha="center", va="center", fontsize=11, weight="bold", color="#2a1a0e")
    ax.text(f.representative_point().x, f.representative_point().y + 12, "offert" if c["prix"] == 0 else f'{c["prix"]} p.', ha="center", va="center", fontsize=6.5, color="#2a1a0e")
des(ferme, fc="#c98a5c", ec="#6b3a1e", lw=1.5); ax.add_patch(Rectangle((-13, 34), 26, 9, fc="#963626", ec="#4a2d18", lw=.6))
et = lambda x, z, t, **k: ax.text(x, z, t, ha="center", va="center", fontsize=k.pop("s", 10), weight="bold", color=k.pop("c", "#1d2a14"), bbox=dict(boxstyle="round,pad=0.25", fc="#fffaf0", ec="#8b8477", lw=.6), **k)
et(16, -2, "LA FERME"); et(bourg.centroid.x, bourg.centroid.y - 104, "THÉOVILLE (le bourg)"); et(hameau.centroid.x, hameau.centroid.y - 62, "le hameau"); et(parc.centroid.x, parc.centroid.y, "parc\nde Théo", s=8)
et(150, -62, "forêt de l'abatteuse", s=8); et(-440, -372, "bois du nord", s=8); et(430, 300, "grand bois", s=8); et(-250, -168, "lac", s=8, c="#14405e"); et(-20, -384, "rivière", s=8, c="#14405e")
ax.add_patch(Rectangle((-300, -200), 520, 400, fill=False, ec="#b0252b", lw=1.6, ls=(0, (7, 5)))); ax.text(-296, -206, "la carte d'aujourd'hui", color="#b0252b", fontsize=9, weight="bold")
ax.plot([400, 500], [455, 455], color="#111", lw=3); ax.text(450, 440, "100 m", ha="center", fontsize=9, weight="bold")
ax.annotate("N", xy=(545, -470), xytext=(545, -420), ha="center", fontsize=12, weight="bold", arrowprops=dict(arrowstyle="-|>", color="#111", lw=2))
ax.set_xlim(-L/2, L/2); ax.set_ylim(H/2, -H/2); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
ax.set_title("La ferme de Théo — projet de grande carte (1 200 × 1 000 m, 24 champs)", fontsize=14, weight="bold")
plt.tight_layout(); plt.savefig("carte.png")
open("carte.js", "w", encoding="utf8").write("// La grande carte de La ferme de Théo : routes, rivière, lac, bois et champs. Fabriquée par cao/carte.py : ne pas modifier à la main.\nwindow.CARTE = " + open("carte.json", encoding="utf8").read() + ";\n")
print(len(graines), "graines,", len(champs), "champs ; B:", sum(c["type"] == "B" for c in champs), "C:", sum(c["type"] == "C" for c in champs), "; aires", min(c["aire"] for c in champs), "à", max(c["aire"] for c in champs), "m² ; total", sum(c["aire"] for c in champs), "; prix", [c["prix"] for c in champs])
