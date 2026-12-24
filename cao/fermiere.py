# Fabrique le texte CAO de la fermière à partir du fermier détaillé (docs/exemples/fermier-fourche.txt du dépôt CAO)
import re, sys
src = open(sys.argv[1], encoding="utf8").read().split("\n")
SOCLE = re.search(r'group\("socle_",\[(.*?)\]', "\n".join(src)).group(1).replace('"', '').split(",")
ENLEVER = set(SOCLE) | {"barbe", "meches", "moustache", "ble", "epi", "plume"}
VIOLET, VIOLET_F, CLAIR = "color(.6,.3,.72)", "color(.44,.2,.56)", "color(.94,.86,.96)"
JEAN, JEAN_F = "color(.27,.4,.63)", "color(.18,.28,.47)"
ROSE, PIECE = "color(.92,.31,.55)", "color(.95,.66,.2)"
ROUX = "color(.62,.29,.12)"
COULEURS = { "chemise": VIOLET, "manche_g": VIOLET, "carreaux": VIOLET_F, "bande_g": VIOLET_F, "revers_g": CLAIR,
  "cuisse_g": JEAN, "bavette": JEAN, "bretelles": JEAN, "pantalon": JEAN, "ourlet": JEAN_F, "poche": JEAN_F,
  "foulard": ROSE, "ruban": ROSE, "genou_g": PIECE, "coude_g": PIECE, "dos_piece": PIECE,
  "cheveux": ROUX, "sourcils": ROUX, "bouche": "color(.84,.3,.36)", "joues": "color(.97,.6,.56)" }
out = []
for l in src:
    m = re.match(r"(\w+) = ", l)
    if l.startswith("group("):
        if l.startswith('group("socle_"'): continue
        for n in ENLEVER: l = l.replace('"%s",' % n, "").replace(',"%s"' % n, "")
        if l.startswith('group("tete"'): l = l.replace('"cheveux"', '"cheveux","meches_f","frange","cils","fleur","coeur_fleur"')
        out.append(l); continue
    if not m: 
        out.append("# Fermiere detaillee, low-poly : meme style que le fermier a la fourche" if l.startswith("# Fermier") else l); continue
    n = m.group(1)
    if n in ENLEVER: continue
    if n in COULEURS: l = re.sub(r"color\([^)]*\)\s*$", COULEURS[n], l)
    if n == "nez": l = l.replace("icosphere(3,subdiv=1) | scale(1,1.1,.95)", "icosphere(2.3,subdiv=1) | scale(1,1.1,.95)")
    if n == "sourcils": l = l.replace("box(5.4,2.4,1.7) | bevel(all,.4) | rot(0,9,0) | move(4.4,-9.8,62)", "box(4.6,1.5,1) | rot(0,-7,0) | move(4.3,-9.9,62.3)")
    if n == "bouche": l = l.replace("box(3.4,1,1,at=(0,-12.7,49.4))", "box(4.4,1.2,1.5,at=(0,-10.6,51)) | bevel(vertical,.4)")
    out.append(l)
    if n == "cheveux":
        out += [ "meches_f = icosphere(3.3,subdiv=1) | scale(.62,1,2.3) | move(9.9,-5.6,52.6) | mirror(x) | " + ROUX,
                 "frange = box(15,3,3,at=(0,-9.4,63)) | bevel(all,1) | " + ROUX,
                 "cils = box(4.2,1,.8,at=(4,-10.3,60.9)) | mirror(x) | color(.16,.1,.08)",
                 "tresse = tube([(0,8.6,53),(0,12.4,45),(0,13.2,36),(0,12.6,28)],r=2.7,segs=6) | add(icosphere(2.5,subdiv=0,at=(0,12.4,24.4))) | " + ROUX,
                 "noeud = box(7.4,2.6,3.2,at=(0,13,27.4)) | bevel(vertical,1) | " + ROSE,
                 "fleur = icosphere(1.5,subdiv=0) | scale(1,1,.55) | move(2.2,0,0) | radial(5,r=0) | move(9.6,-5.8,4.6) | rot(-9,0,0) | move(0,.6,64) | color(.98,.96,.9)",
                 "coeur_fleur = icosphere(1.2,subdiv=0,at=(9.6,-5.8,5)) | rot(-9,0,0) | move(0,.6,64) | color(.96,.74,.18)" ]
open(sys.argv[2], "w", encoding="utf8").write("\n".join(out))
