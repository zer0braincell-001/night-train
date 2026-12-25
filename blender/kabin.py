# Interior kabin: versi rinci (paku keling, sambungan, aus di tepi) dipanggang ke versi low-poly. Sumbu three.js: y atas, -z depan.
import bpy,bmesh,math,random,json,base64,numpy as np,os,sys
from mathutils import Vector,Matrix
random.seed(4); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=sc.collection
HI,LO=[],[]
C=lambda h: tuple((int(h[i:i+2],16)/255)**2.2 for i in (1,3,5))+(1,)
K=dict(cat='#6f7f6c',atap='#83795c',besi='#4a4f4d',hitam='#26292a',kayu='#6b4527',tembaga='#a35d33',kuning='#a87c34',merah='#9c2a1b',karat='#6a3a20',lantai='#4d3a28',krem='#c9bd98',kain='#6b2f2a',kulit='#3b2a20')
def link(me,c,hi):
    o=bpy.data.objects.new('o',me); col.objects.link(o); a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',list(C(K[c]))*len(me.vertices)); (HI if hi else LO).append(o); return o
def bm2(fn,c,only=None,bev=0,smooth=True):
    for hi in ((True,False) if only is None else (only,)):
        b=bmesh.new(); fn(b,hi)
        if bev: bmesh.ops.bevel(b,geom=[e for e in b.edges if e.is_manifold and e.calc_face_angle(0)>.6],offset=bev,segments=4 if hi else 1,profile=.5,affect='EDGES',clamp_overlap=True)
        bmesh.ops.recalc_face_normals(b,faces=b.faces); me=bpy.data.meshes.new('m'); b.to_mesh(me); b.free(); me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons)); link(me,c,hi)
def M(p,r=(0,0,0),s=(1,1,1)):
    return Matrix.Translation(p)@Matrix.Rotation(r[2],4,'Z')@Matrix.Rotation(r[1],4,'Y')@Matrix.Rotation(r[0],4,'X')@Matrix.Diagonal((*s,1))
def box(p,s,c,bev=.01,r=(0,0,0),only=None): bm2(lambda b,h: bmesh.ops.create_cube(b,size=1,matrix=M(p,r,s)),c,only,bev)
def cyl(p,rad,h,c,r=(0,0,0),r2=None,bev=.004,seg=(24,9),only=None): bm2(lambda b,hi: bmesh.ops.create_cone(b,cap_ends=True,radius1=rad,radius2=r2 or rad,depth=h,segments=seg[0] if hi else seg[1],matrix=M(p,r)@Matrix.Rotation(-math.pi/2,4,'X')),c,only,min(bev,rad*.3))
def ball(p,rad,c,s=(1,1,1),only=None): bm2(lambda b,hi: bmesh.ops.create_icosphere(b,subdivisions=3 if hi else 1,radius=rad,matrix=M(p,(0,0,0),s)),c,only)
def rivet(p,n='z',rad=.0085,c='besi'): bm2(lambda b,hi: bmesh.ops.create_icosphere(b,subdivisions=2,radius=rad,matrix=M(p,(0,0,0),(1,1,.6) if n=='z' else (.6,1,1) if n=='x' else (1,.6,1))),c,True)
def pipe(pts,rad,c,n=(40,12),seg=(12,6),caps=()):
    P=[Vector(p) for p in pts]
    def path(k):
        out=[]; m=len(P)-1
        for i in range(k+1):
            t=i/k*m; j=min(int(t),m-1); f=t-j; a,b,cc,d=P[max(j-1,0)],P[j],P[j+1],P[min(j+2,m)]; out.append(.5*((2*b)+(cc-a)*f+(2*a-5*b+4*cc-d)*f*f+(3*b-a-3*cc+d)*f**3))
        return out
    def fn(b,hi):
        q=path(n[0] if hi else n[1]); s=seg[0] if hi else seg[1]; up=Vector((.13,.3,.95)).normalized(); R=[]
        for i,p in enumerate(q):
            t=(q[min(i+1,len(q)-1)]-q[max(i-1,0)]).normalized(); u=(up-t*up.dot(t)).normalized(); up=u; v=t.cross(u); R.append([b.verts.new(p+(u*math.cos(k/s*6.2832)+v*math.sin(k/s*6.2832))*rad) for k in range(s)])
        for i in range(len(R)-1):
            for k in range(s): b.faces.new((R[i][k],R[i][(k+1)%s],R[i+1][(k+1)%s],R[i+1][k]))
    bm2(fn,c)
    for q in caps: ball(q,rad*1.75,'kuning')
def ring(p,R,r,c,rot=(0,0,0),seg=((28,10),(10,5))):
    def fn(b,hi):
        A,B=seg[0] if hi else seg[1]; m=M(p,rot); V=[[b.verts.new(m@Vector(((R+r*math.cos(j/B*6.2832))*math.cos(i/A*6.2832),(R+r*math.cos(j/B*6.2832))*math.sin(i/A*6.2832),r*math.sin(j/B*6.2832)))) for j in range(B)] for i in range(A)]
        for i in range(A):
            for j in range(B): b.faces.new((V[i][j],V[(i+1)%A][j],V[(i+1)%A][(j+1)%B],V[i][(j+1)%B]))
    bm2(fn,c)
def rr(x,y,w,h,r,k): 
    out=[]
    for cx,cy,a0 in ((x+w-r,y+h-r,0),(x+r,y+h-r,1),(x+r,y+r,2),(x+w-r,y+r,3)):
        for i in range(k+1): a=(a0+i/k)*math.pi/2; out.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    return out
def loop_prism(m,loops,zs,c,closed=True):   # rangkaian lingkar bersusun: bingkai jendela
    def fn(b,hi):
        L=loops(8 if hi else 3); V=[[b.verts.new(m@Vector((x,y,z))) for x,y in l] for l,z in zip(L,zs)]; n=len(V[0])
        for i in range(len(V)-(0 if closed else 1)):
            for j in range(n): b.faces.new((V[i][j],V[i][(j+1)%n],V[(i+1)%len(V)][(j+1)%n],V[(i+1)%len(V)][j]))
    bm2(fn,c)
def wall(m,x0,y0,x1,y1,hole,c,r=.09):          # dinding berlubang
    hx,hy,hw,hh=hole
    def fn(b,hi):
        k=8 if hi else 3; inn=rr(hx,hy,hw,hh,r,k); cx,cy=hx+hw/2,hy+hh/2; out=[]
        for i,(x,y) in enumerate(inn):
            q=i//(k+1); X=x1 if q in (0,3) else x0; Y=y1 if q<2 else y0; f=(i%(k+1))/k; mid=k/2
            horiz=(q%2==0); a=i%(k+1); out.append((X,y) if (a<mid)==(q%2==0) and a!=mid else ((X,Y) if a==mid or k%2 and abs(a-mid)<.6 else (x,Y)))
        A=[b.verts.new(m@Vector((x,y,0))) for x,y in inn]; O=[b.verts.new(m@Vector((x,y,0))) for x,y in out]; D=[b.verts.new(m@Vector((x,y,-.07))) for x,y in inn]; n=len(A)
        for j in range(n):
            f=(A[j],A[(j+1)%n],O[(j+1)%n],O[j]); 
            if (O[j].co-O[(j+1)%n].co).length>1e-6: b.faces.new(f)
            else: b.faces.new((A[j],A[(j+1)%n],O[j]))
            b.faces.new((A[j],D[j],D[(j+1)%n],A[(j+1)%n]))
    bm2(fn,c,smooth=False)
def frame(m,x,y,w,h,t,d,c,r=.09):
    loop_prism(m,lambda k:[rr(x-t,y-t,w+2*t,h+2*t,r+t,k),rr(x-t*.86,y-t*.86,w+1.72*t,h+1.72*t,r+t*.86,k),rr(x-t*.3,y-t*.3,w+.6*t,h+.6*t,r+t*.3,k),rr(x+.004,y+.004,w-.008,h-.008,r,k),rr(x+.012,y+.012,w-.024,h-.024,r-.01,k)],[0,d*.75,d,d*.6,-.05],c)
XW=1.04; ZF=-1.18; I=Matrix.Identity(4); mf=Matrix.Translation((0,0,ZF)); mr=Matrix.Translation((XW,0,0))@Matrix.Rotation(-math.pi/2,4,'Y'); ml=Matrix.Translation((-XW,0,0))@Matrix.Rotation(math.pi/2,4,'Y')
# --- cangkang
wall(mf,-XW,0,XW,2.32,(-.68,1.32,1.36,.74),'cat'); frame(mf,-.68,1.32,1.36,.74,.075,.055,'hitam')
for m,s in ((mr,1),(ml,-1)):
    hx=-.86 if s>0 else .1; wall(m,-1.42 if s<0 else -1.2,0,1.2 if s<0 else 1.42,2.08,(hx,1.4,.76,.5),'cat',.12); frame(m,hx,1.4,.76,.5,.06,.045,'hitam',.12)
def arch(b,hi,z0,z1,o=0,t=0):
    n=24 if hi else 7; R=[]
    for i in range(n+1):
        a=i/n; x=-XW+2*XW*a; y=2.02+.24*math.sin(a*math.pi)**.75-o; R.append([b.verts.new((x*(1-o*.5),y,z)) for z in (z0,z1)]+([b.verts.new((x,y+t,z)) for z in (z0,z1)] if t else []))
    for p,q in zip(R,R[1:]):
        b.faces.new((p[0],q[0],q[1],p[1])); 
        if t: b.faces.new((p[0],p[2],q[2],q[0])); b.faces.new((p[1],q[1],q[3],p[3]))
bm2(lambda b,h:arch(b,h,-1.2,1.44),'atap')
for z in (-1.0,-.45,.12,.7): bm2(lambda b,h,z=z:arch(b,h,z-.03,z+.03,.045,.06),'besi')
for i in range(7): box((-.9+i*.3,.0,.12),(.285,.05,2.62),'lantai',.008)
box((0,1.1,1.44),(2.1,2.3,.05),'cat',.004)
for s in (-1,1):
    cyl((s*(XW-.045),1.15,ZF+.045),.06,2.1,'besi',bev=0); box((s*(XW-.012),1.08,.15),(.03,.07,2.5),'besi',.01); box((s*(XW-.01),.62,.15),(.04,.9,2.5),'kayu',.01)
    for i in range(9): rivet((s*(XW-.03),1.08,-1.0+i*.28),'x')
    for i in range(12): rivet((s*(XW-.004),1.95,-1.05+i*.21),'x')
for i in range(12):
    x=-.93+i*.169
    for y in (1.265,): rivet((x,y,ZF+.004))
for s in (-1,1):
    for i in range(7): rivet((s*.79,1.33+i*.12,ZF+.004)); rivet((s*.725,1.36+i*.115,ZF+.055),rad=.0095)
for i in range(11): rivet((-.62+i*.124,1.285,ZF+.05),rad=.0095)
# --- meja & kap instrumen melengkung
def prof(b,hi,pts,x0,x1,r):
    k=8 if hi else 3; Q=[]
    n=len(pts)
    for i,p in enumerate(pts):
        a,c=Vector(pts[i-1]),Vector(pts[(i+1)%n]); p=Vector(p); u,v=(a-p),(c-p); l=min(r,u.length*.45,v.length*.45); s,e=p+u.normalized()*l,p+v.normalized()*l
        for j in range(k+1): t=j/k; Q.append(s*(1-t)**2+p*2*t*(1-t)+e*t*t)
    A=[b.verts.new((x0,q[1],q[0])) for q in Q]; B=[b.verts.new((x1,q[1],q[0])) for q in Q]; m=len(Q); b.faces.new(A); b.faces.new(B[::-1])
    for i in range(m): b.faces.new((A[i],B[i],B[(i+1)%m],A[(i+1)%m]))
bm2(lambda b,h:prof(b,h,[(-1.17,.84),(-.72,.84),(-.70,.925),(-1.17,.93)],-XW,XW,.035),'kayu')
cyl((0,.885,-.71),.042,2*XW,'kulit',(0,0,math.pi/2),bev=0,seg=(20,8))
bm2(lambda b,h:prof(b,h,[(-1.17,.9),(-.93,.9),(-.915,.955),(-1.06,1.262),(-1.17,1.30)],-.31,.76,.05),'besi',bev=.02)
bm2(lambda b,h:prof(b,h,[(-1.12,1.235),(-.985,1.215),(-.955,1.235),(-1.0,1.275),(-1.13,1.315)],-.34,.79,.018),'hitam',bev=.012)
for x in (-.285,.735):
    for t in (0,.33,.66,1): rivet((x,.97+t*.235,-.925-t*.118),rad=.009,c='kuning')
bm2(lambda b,h:prof(b,h,[(-1.17,.0),(-.80,.0),(-.76,.84),(-1.17,.84)],-XW,XW,.03),'cat')
for x in (-.7,0,.7): box((x,.45,-.775),(.56,.62,.02),'besi',.008,(-.045,0,0))
# --- kolom kiri: pipa, katup, pengukur kecil, kait lentera
pipe([(-.93,2.05,-1.1),(-.93,1.75,-1.1),(-.93,1.3,-1.1),(-.93,.95,-1.1)],.024,'tembaga',caps=[(-.93,1.62,-1.1),(-.93,1.2,-1.1)])
pipe([(-.86,2.05,-1.12),(-.86,1.8,-1.12),(-.85,1.42,-1.12),(-.8,1.28,-1.11),(-.6,1.255,-1.12),(-.36,1.24,-1.1)],.013,'tembaga')
ring((-.93,1.45,-1.035),.056,.0095,'merah'); box((-.93,1.45,-1.035),(.1,.012,.01),'merah',.002); box((-.93,1.45,-1.035),(.012,.1,.01),'merah',.002); cyl((-.93,1.45,-1.065),.012,.06,'kuning',(math.pi/2,0,0))
cyl((-.835,1.63,-1.09),.062,.045,'kuning',(math.pi/2,0,0),bev=.008,seg=(28,12)); cyl((-.835,1.63,-1.065),.05,.004,'krem',(math.pi/2,0,0),bev=0,seg=(28,12)); box((-.825,1.645,-1.061),(.006,.05,.003),'merah',0,(0,0,-.6))
# --- kolom kanan: kotak sekring + kabel
box((.905,1.5,-1.135),(.18,.3,.08),'besi',.014); box((.905,1.5,-1.092),(.15,.26,.012),'cat',.006)
for i in range(3): cyl((.86+i*.045,1.56,-1.08),.014,.03,'krem',(math.pi/2,0,0)); box((.86+i*.045,1.44,-1.075),(.018,.05,.03),'hitam' if i!=1 else 'merah',.004,(.5,0,0))
for k,(x,y) in enumerate(((.85,2.05),(.89,2.05),(.94,2.05))): pipe([(x,y,-1.13),(x+.01,1.85,-1.125),(.86+k*.045,1.74,-1.12),(.86+k*.045,1.65,-1.12)],.0085,['hitam','merah','hitam'][k],n=(30,8),seg=(8,5))
pipe([(.87,1.36,-1.12),(.86,1.28,-1.1),(.83,1.12,-1.06),(.84,.94,-1.0)],.01,'hitam',n=(30,8),seg=(8,5)); pipe([(.94,1.36,-1.12),(.96,1.2,-1.08),(.94,.94,-1.02)],.01,'hitam',n=(30,8),seg=(8,5))
# --- dinding samping & atap: pipa, rel tangan, tuas, kotak alat, mantel
pipe([(-1.0,1.99,-1.05),(-.985,2.0,-.4),(-.985,2.0,.4),(-.985,2.0,1.4)],.022,'tembaga',n=(30,6)); pipe([(1.0,1.99,-1.05),(.985,2.0,-.4),(.985,2.0,1.4)],.017,'besi',n=(30,6))
pipe([(-.98,1.22,-.95),(-.95,1.24,-.85),(-.95,1.24,-.1),(-.98,1.22,.0)],.014,'kuning',n=(30,10)); pipe([(.98,1.22,-.95),(.95,1.24,-.85),(.95,1.24,-.1),(.98,1.22,.0)],.014,'kuning',n=(30,10))
for i,x in enumerate((-.28,-.2,-.12)): cyl((x,2.14,-.72+i*.02),.016,.05,'kuning'); 
pipe([(-.5,2.2,-1.1),(-.45,2.13,-.7),(-.4,2.2,-.2),(-.42,2.14,.5)],.009,'hitam',n=(40,12),seg=(8,5)); pipe([(.35,2.2,-1.1),(.42,2.1,-.75),(.4,2.19,-.2)],.007,'merah',n=(40,12),seg=(8,5))
# --- barang di meja: kaleng minyak, cangkir, kotak perkakas, kunci inggris, buku catatan
cyl((-.86,.985,-.98),.055,.11,'merah',bev=.01,seg=(20,9)); cyl((-.86,1.07,-.98),.052,.07,'merah',r2=.012,bev=.002,seg=(20,9)); pipe([(-.86,1.09,-.98),(-.84,1.15,-.97),(-.77,1.2,-.95)],.006,'besi',n=(20,5),seg=(8,4))
cyl((-.72,.965,-.83),.036,.075,'krem',bev=.005,seg=(20,9)); ring((-.68,.968,-.83),.021,.006,'krem'); cyl((-.72,1.0,-.83),.03,.004,'kulit',bev=0,seg=(16,8))
box((.86,.965,-.97),(.27,.09,.17),'merah',.012,(0,-.2,0)); box((.86,1.016,-.97),(.275,.02,.175),'merah',.008,(0,-.2,0)); pipe([(.78,1.02,-.955),(.79,1.07,-.96),(.93,1.07,-.99),(.94,1.02,-.985)],.008,'besi',n=(24,7))
box((.87,.938,-.8),(.2,.012,.026),'besi',.004,(0,.35,0)); ring((.965,.938,-.835),.021,.008,'besi',(math.pi/2,0,0)); box((-.1,.94,-.79),(.17,.022,.12),'kulit',.004,(0,.12,0)); box((-.1,.953,-.79),(.155,.006,.11),'krem',.001,(0,.12,0)); box((-.02,.962,-.77),(.09,.008,.008),'kuning',.002,(0,.7,0))
# ---------- bahan & panggang ----------
mh=bpy.data.materials.new('hi'); mh.use_nodes=True; T=mh.node_tree; N=T.nodes; N.clear()
def nd(t,**k): 
    n=N.new(t)
    for a,b in k.items(): setattr(n,a,b)
    return n
L=T.links.new; vc=nd('ShaderNodeVertexColor',layer_name='Col'); g=nd('ShaderNodeNewGeometry'); bv=nd('ShaderNodeBevel',samples=6); bv.inputs['Radius'].default_value=.011; dt=nd('ShaderNodeVectorMath',operation='DOT_PRODUCT'); L(bv.outputs[0],dt.inputs[0]); L(g.outputs['Normal'],dt.inputs[1])
def ramp(src,a,b,lo=0.,hi=1.): m=nd('ShaderNodeMapRange'); L(src,m.inputs[0]); m.inputs[1].default_value=a; m.inputs[2].default_value=b; m.inputs[3].default_value=lo; m.inputs[4].default_value=hi; return m.outputs[0]
def noi(sc_,sx=(1,1,1),d=4): t=nd('ShaderNodeVectorMath',operation='MULTIPLY'); L(g.outputs['Position'],t.inputs[0]); t.inputs[1].default_value=sx; n=nd('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc_; n.inputs['Detail'].default_value=d; L(t.outputs[0],n.inputs['Vector']); return n.outputs[0]
def mixn(f,a,b,mode='MIX'): m=nd('ShaderNodeMix',data_type='RGBA',blend_type=mode); L(f,m.inputs[0]) if not isinstance(f,float) else setattr(m.inputs[0],'default_value',f); L(a,m.inputs[6]) if not isinstance(a,tuple) else setattr(m.inputs[6],'default_value',a); L(b,m.inputs[7]) if not isinstance(b,tuple) else setattr(m.inputs[7],'default_value',b); return m.outputs[2]
def mul(a,b): m=nd('ShaderNodeMath',operation='MULTIPLY'); L(a,m.inputs[0]); L(b,m.inputs[1]); return m.outputs[0]
c=vc.outputs[0]; c=mixn(ramp(noi(3.2),.35,.7,0,.55),c,mixn(1.,c,(.42,.36,.28,1),'MULTIPLY')); c=mixn(ramp(noi(9,(1,.16,1)),.56,.72,0,.75),c,C('#4a2512')); c=mixn(ramp(noi(26),.62,.7,0,.8),c,C('#3a2316'))
edge=mul(ramp(dt.outputs['Value'],.985,.86),ramp(noi(18),.38,.6)); c=mixn(edge,c,mixn(.55,c,(.62,.56,.45,1)))
ao=nd('ShaderNodeAmbientOcclusion',samples=24); ao.inputs['Distance'].default_value=.3; p=nd('ShaderNodeMath',operation='POWER'); L(ao.outputs['AO'],p.inputs[0]); p.inputs[1].default_value=1.5; dirt=mixn(ramp(ao.outputs['AO'],.75,.25,0,.8),c,mixn(1.,c,(.35,.22,.14,1),'MULTIPLY')); s=nd('ShaderNodeVectorMath',operation='SCALE'); L(dirt,s.inputs[0]); L(ramp(p.outputs[0],0,1,.1,1.12),s.inputs['Scale']); e=nd('ShaderNodeEmission'); L(s.outputs[0],e.inputs[0]); o=nd('ShaderNodeOutputMaterial'); L(e.outputs[0],o.inputs[0])
for h in HI: h.data.materials.append(mh)
def sel(X,a): bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in X]; bpy.context.view_layer.objects.active=a
sel(HI,HI[0]); bpy.ops.object.join(); H=HI[0]; sel(LO,LO[0]); bpy.ops.object.join(); W=LO[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.uv.smart_project(angle_limit=1.1,island_margin=.002,area_weight=.0,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
# bagian yang sering dilihat (depan) dapat texel lebih banyak
SZ=1024; img=bpy.data.images.new('b',SZ,SZ); m=bpy.data.materials.new('lo'); m.use_nodes=True; ti=m.node_tree.nodes.new('ShaderNodeTexImage'); ti.image=img; m.node_tree.nodes.active=ti; W.data.materials.clear(); W.data.materials.append(m)
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=8; sel([H,W],W); bpy.ops.object.bake(type='EMIT',use_selected_to_active=True,cage_extrusion=.022,max_ray_distance=.06,margin=4,use_clear=True)
from PIL import Image
px=np.array(img.pixels[:],'f4').reshape(SZ,SZ,4)[::-1,:,:3]; Image.fromarray((np.clip(px,0,1)*255).astype('u1')).save('kabin.jpg',quality=84)
D=W.data; D.calc_loop_triangles(); uv=np.array([d.uv[:] for d in D.uv_layers[0].data]); vco=np.array([v.co[:] for v in D.vertices]); ln=np.array([n.vector[:] for n in D.corner_normals]); lv=np.array([l.vertex_index for l in D.loops]); key={};idx=[];P=[];U=[];Q=[]
for tr in D.loop_triangles:
    for l in tr.loops:
        k=(lv[l],round(uv[l][0],4),round(uv[l][1],4),*np.round(ln[l],1))
        if k not in key: key[k]=len(P); P.append(vco[lv[l]]); U.append(uv[l]); Q.append(ln[l])
        idx.append(key[k])
b=lambda a,t: base64.b64encode(np.array(a).astype(t).tobytes()).decode(); P=np.array(P); S=float(np.abs(P).max()); json.dump(dict(kabin=dict(s=S,p=b(P.ravel()/S*32767,'<i2'),u=b(np.clip(np.array(U).ravel(),0,1)*65535,'<u2'),n=b(np.array(Q).ravel()*127,'i1'),i=b(idx,'<u2'))),open('kabin.json','w'))
print('kabin tris',len(idx)//3,'verts',len(P),'json',os.path.getsize('kabin.json'),'jpg',os.path.getsize('kabin.jpg'))
