# Fabrique le texte CAO d'une boutique de la ville pour une largeur l, une profondeur p et une hauteur h (en mètres)
import sys
def f(v): return ("%.3f" % v).rstrip("0").rstrip(".")
def boutique(l, p, h):
    H = h - 0.4; a = p / 2; c = l / 4 + 0.6; wf = min(2.5, (l - 2.4) / 2 - 0.8); n = int((l - 1.2) // 1.12) | 1; ws = (l - 1.2) / n
    rouge = [(-(n - 1) / 2 + i) * ws for i in range(0, n, 2)]; blanc = [(-(n - 1) / 2 + i) * ws for i in range(1, n, 2)]
    pts = lambda xs: "[" + ",".join("(%s,0,0)" % f(x) for x in xs) + "]"
    rect = lambda x, y: "[(%s,%s),(%s,%s),(%s,%s),(%s,%s)]" % (f(-x), f(-y), f(x), f(-y), f(x), f(y), f(-x), f(y))
    fa = f(-a + .1); fc = f(-a + .14)
    L = [
     "# Boutique de la ville low-poly : %s x %s m, porte ouverte devant (-y), toit a part pour voir dedans" % (f(l), f(p)),
     'units("m")', "flat()",
     "murs = box(%s,%s,%s,at=(0,0,%s)) | shell(.4,open_top=true) | cut(box(2.4,2,2.7,at=(0,%s,1.35))) | cut(box(%s,1,1.6,at=(%s,%s,1.9))) | cut(box(%s,1,1.6,at=(%s,%s,1.9))) | color(.95,.9,.78)" % (f(l), f(p), f(H), f(H / 2), fa, f(wf), f(-c), fa, f(wf), f(c), fa),
     "soubassement = box(%s,%s,.7,at=(0,0,.35)) | shell(.48,open_top=true) | cut(box(2.4,2,2,at=(0,%s,.6))) | color(.72,.66,.56)" % (f(l + .16), f(p + .16), fa),
     "vitres = box(%s,.08,1.6,at=[(%s,%s,1.9),(%s,%s,1.9)]) | color(.62,.83,.92)" % (f(wf), f(-c), f(-a + .2), f(c), f(-a + .2)),
     "cadres = box(%s,.5,.16,at=[(%s,%s,1.06),(%s,%s,1.06),(%s,%s,2.74),(%s,%s,2.74)]) | add(box(.14,.5,1.6,at=[(%s,%s,1.9),(%s,%s,1.9)])) | color(.47,.31,.18)" % (f(wf + .3), f(-c), fc, f(c), fc, f(-c), fc, f(c), fc, f(-c), fc, f(c), fc),
     "montants_porte = box(.2,.5,2.8,at=[(-1.3,%s,1.4),(1.3,%s,1.4)]) | add(box(2.8,.5,.2,at=(0,%s,2.8))) | color(.47,.31,.18)" % (fc, fc, fc),
     "store_a = box(%s,2.2,.14,at=%s) | rot(14,0,0) | move(0,%s,3.1) | color(.84,.22,.22)" % (f(ws), pts(rouge), f(-a - .9)),
     "store_b = box(%s,2.2,.14,at=%s) | rot(14,0,0) | move(0,%s,3.1) | color(.96,.94,.88)" % (f(ws), pts(blanc), f(-a - .9)),
     "frange = box(%s,.12,.3,at=(0,%s,2.74)) | color(.68,.17,.18)" % (f(l - 1.2), f(-a - 1.95)),
     "bandeau = box(%s,.14,1.2,at=(0,%s,%s)) | color(.98,.97,.92)" % (f(min(4.8, l - 3)), f(-a - .06), f(H - .65)),
     "corniche = box(%s,%s,.25,at=(0,0,%s)) | color(.72,.66,.56)" % (f(l + .5), f(p + .5), f(H + .1)),
     "toit = loft([(%s,%s),(%s,%s),(%s,%s)]) | color(.25,.5,.77)" % (f(H + .2), rect(l / 2 + .4, a + .4), f(H + .45), rect(l / 2 + .4, a + .4), f(H + 2.5), rect(l / 2 - 1.3, .15)),
     "faitage = box(%s,.4,.2,at=(0,0,%s)) | color(.18,.38,.6)" % (f(l - 2.2), f(H + 2.52)),
     "cheminee = box(.9,.9,1.9,at=(%s,%s,%s)) | add(box(1.1,1.1,.25,at=(%s,%s,%s))) | color(.72,.33,.22)" % (f(-l / 2 + 2.1), f(a - 1.9), f(H + 1.8), f(-l / 2 + 2.1), f(a - 1.9), f(H + 2.8)),
     "caisse = box(.9,.9,.8,at=(%s,%s,.4)) | color(.7,.49,.3)" % (f(l / 2 - .9), f(-a - .8)),
     "lattes = box(.96,.96,.1,at=[(%s,%s,.2),(%s,%s,.6)]) | color(.53,.36,.21)" % (f(l / 2 - .9), f(-a - .8), f(l / 2 - .9), f(-a - .8)),
     'group("toit",["corniche","toit","faitage","cheminee"],pivot=(0,0,%s))' % f(H)]
    return "\n".join(L) + "\n"
for l, p, h in [(9, 7, 5), (10, 7, 5), (12, 8, 6), (13, 8, 5)]:
    open("boutique_%d_%d_%d.txt" % (l, p, h), "w").write(boutique(l, p, h))
