# Genera case-corpo.stl e case-coperchio.stl (mm). Uso: python3 genera-case.py
# Assi: x larghezza, y altezza (verso l'alto), z profondita (z=0 = fronte, sul piano di stampa)
import numpy as np, trimesh
from trimesh.creation import box, cylinder
def B(x0,x1,y0,y1,z0,z1):
    m=box(extents=[x1-x0,y1-y0,z1-z0]); m.apply_translation([(x0+x1)/2,(y0+y1)/2,(z0+z1)/2]); return m
def C(x,y,z0,z1,d):
    m=cylinder(radius=d/2,height=z1-z0,sections=24); m.apply_translation([x,y,(z0+z1)/2]); return m
def U(l):
    r=l[0]
    for m in l[1:]: r=r.union(m,engine='manifold')
    return r
def D(a,l):
    for m in l: a=a.difference(m,engine='manifold')
    return a
W,H,Z=96.0,150.0,34.0
SP=86.3           # tasca schermo
cy=104.0          # centro schermo in y (tasca y 60.7..147.3)
body=B(-W/2,W/2,0,H,0,Z)
cuts=[]
cuts.append(B(-SP/2,SP/2,cy-SP/2,cy+SP/2,3,Z+1))           # tasca schermo (aperta dietro)
cuts.append(B(-39,39,cy-39,cy+39,-1,4))                    # finestra 78x78 davanti
cuts.append(B(-45,45,3,57.7,3,Z+1))                        # vano elettronica
# altoparlante 36x26 nel vano, davanti
cuts.append(B(-44,-8,10,36,3,11))
# griglia altoparlante: fori 2 mm passo 4 sul davanti
for i in range(8):
    for j in range(5):
        cuts.append(C(-41+i*4.0,13+j*4.0+1,-1,4,2.0))
# microfono: foro 3.2 mm e sede 14.5 mm
cuts.append(C(37,46,-1,4,3.2)); cuts.append(C(37,46,3,7,14.5))
# passaggio cavi USB sul lato sinistro (20 x 12) e nel divisorio verso lo schermo
cuts.append(B(-W/2-1,-43,20,38,14,26))
cuts.append(B(-44,-30,56,62,10,26))
body=D(body,cuts)
# pilastri viti (foro 2.2 mm, M2/M2.5 autofilettanti)
pil=[]; holes=[]
for sx in (-1,1):
    for yy in (8,52):
        pil.append(B(sx*42-3,sx*42+3,yy-3,yy+3,3,Z)); holes.append(C(sx*42,yy,Z-10,Z+1,2.2))
body=D(U([body]+pil),holes)
body.export('case-corpo.stl')
# coperchio con due gambe triangolari (stampare con la piastra sul piano)
t=2.5
lid=B(-W/2,W/2,0,H,0,t)
legs=[]
for sx in (-1,1):
    tri=trimesh.creation.extrude_triangulation(np.array([[0,0],[55,0],[0,60]],float),np.array([[0,1,2]]),3.0)
    # tri: x=pianta(z), y=altezza, z=spessore -> ruota per mettere lo spessore su x
    tri.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[0,1,0]))
    # dopo rotazione: asse originale x -> -z, z -> x
    tri.apply_translation([sx*(W/2-1.5)-0 if False else sx*(W/2-3.0)+(-0.0),0,t])
    tri.vertices[:,2]=np.abs(tri.vertices[:,2])*-1+0   # z ora negativa
    legs.append(tri)
# costruzione semplice delle gambe con prismi per evitare ambiguita di orientamento
legs=[]
for sx in (-1,1):
    for k in range(12):
        z0=t+k*4.6; h=60*(1-(k*4.6)/55.0)
        legs.append(B(sx*(W/2-3.0)-1.5,sx*(W/2-3.0)+1.5,0,max(h,1),z0,z0+4.6))
lid=U([lid]+legs)
lid=D(lid,[C(sx*42,yy,-1,t+1,2.8) for sx in (-1,1) for yy in (8,52)])
lid.export('case-coperchio.stl')
print('corpo',body.is_watertight,body.bounds.tolist()); print('coperchio',lid.is_watertight,lid.bounds.tolist())
