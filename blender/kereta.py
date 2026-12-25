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
        L=loops(6 if hi else 1); V=[[b.verts.new(m@Vector((x,y,z))) for x,y in l] for l,z in zip(L,zs)]; n=len(V[0])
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

K.update(marun='#5e2620',hijau='#33493c',abu='#4b5250',pucat='#a89a74',jingga='#8f4a1e',gelap='#120d0c')
PARTS=[]; OFF=0.
def part(n,fn):
    global OFF
    a,b=len(HI),len(LO); fn(); o=Vector((OFF,0,0))
    for q in HI[a:]+LO[b:]: q.data.transform(Matrix.Translation(o))
    i=len(PARTS)
    for q in LO[b:]: at=q.data.attributes.new('part','INT','FACE'); at.data.foreach_set('value',[i]*len(q.data.polygons))
    PARTS.append((n,OFF)); OFF+=6.
def body(pts,z0,z1,c,r=.12):       # penampang (x,y) ditarik sepanjang z
    def fn(b,hi):
        n=len(pts); Q=[]
        for i,p in enumerate(pts):
            a,cc=Vector(pts[i-1]),Vector(pts[(i+1)%n]); p=Vector(p); u,v=(a-p),(cc-p); l=min(r,u.length*.45,v.length*.45); s,e=p+u.normalized()*l,p+v.normalized()*l; k=5 if hi else 2
            for j in range(k+1): t=j/k; Q.append(s*(1-t)**2+p*2*t*(1-t)+e*t*t)
        A=[b.verts.new((q[0],q[1],z0)) for q in Q]; B=[b.verts.new((q[0],q[1],z1)) for q in Q]; b.faces.new(A); b.faces.new(B[::-1])
        for i in range(len(Q)): b.faces.new((A[i],B[i],B[(i+1)%len(Q)],A[(i+1)%len(Q)]))
    bm2(fn,c)
def under(L,bog):
    box((0,.86,0),(2.3,.16,L),'hitam',.01)
    for z in bog:
        for s in (-1,1):
            box((s*.86,.52,z),(.12,.24,1.9),'besi',.02)
            for w in (-.62,.62): cyl((s*.72,.42,z+w),.42,.1,'karat',(0,0,math.pi/2),seg=(24,10)); cyl((s*.9,.42,z+w),.1,.1,'besi',(0,0,math.pi/2),seg=(12,6))
    for e in (-1,1):
        for s in (-1,1): cyl((s*.75,.98,e*(L/2+.12)),.13,.24,'besi',(math.pi/2,0,0),seg=(16,8))
    for s in (-1,1): box((s*.95,.62,0),(.5,.34,1.7),'besi',.02)
SEC=[(-1.3,.92),(1.3,.92),(1.36,2.72),(1.05,3.2),(.45,3.42),(-.45,3.42),(-1.05,3.2),(-1.36,2.72)]
WZ=[-4.0+i*1.6 for i in range(6)]
def coach(hole):
    def f():
        body(SEC,-5.8,5.8,'marun'); under(11.4,(-4.0,4.0))
        for s in (-1,1):
            m=Matrix.Translation((s*1.335,0,0))@Matrix.Rotation(s*math.pi/2,4,'Y')
            box((s*1.345,1.62,0),(.035,.06,11.5),'pucat',.006); box((s*1.36,2.66,0),(.04,.05,11.6),'pucat',.006); box((s*1.325,1.05,0),(.04,.08,11.6),'hitam',.006)
            for i,z in enumerate(WZ):
                if hole and i in (2,3): continue
                frame(m,-s*z-.55,1.76,1.1,.78,.06,.045,'hitam',.07)
            for z in (-5.2,5.2): box((s*1.34,1.85,z),(.05,1.75,.72),'hijau',.015); box((s*1.38,1.75,z+.26),(.04,.16,.04),'kuning',.005); box((s*1.3,.74,z),(.4,.05,.62),'besi',.01)
            for i in range(24): rivet((s*1.352,1.16,-5.6+i*.487),'x',.022); rivet((s*1.368,2.6,-5.6+i*.487),'x',.018)
            if hole:
                for q in range(15):    # lembar logam sobek melengkung keluar
                    a=q/15*2*math.pi; ry=2.02+.62*math.sin(a)*(1+.18*math.sin(q*2.3)); rz=-.0+1.35*math.cos(a)*(1+.15*math.sin(q*3.7)); L=.28+.2*abs(math.sin(q*1.9))
                    def pet(b,hi,a=a,ry=ry,rz=rz,L=L):
                        t=Vector((0,math.cos(a)*.62,-math.sin(a)*1.35)).normalized()*.24; o=Vector((0,math.sin(a),math.cos(a))); p=Vector((s*1.36,ry,rz)); k=5 if hi else 3; R=[]
                        for i in range(k+1): u=i/k; c=p-o*(.1-.1*u)+Vector((s*L*math.sin(u*1.5),0,0))+o*L*.8*u*u; w=1-u*.92; R.append((b.verts.new(c+t*w),b.verts.new(c-t*w)))
                        for x,y in zip(R,R[1:]): b.faces.new((x[0],x[1],y[1],y[0]))
                    bm2(pet,'marun')
                def hol(b,hi):
                    V=[b.verts.new((s*1.375,2.02+.6*math.sin(q/22*6.2832)*(1+.16*math.sin(q*2.1)),1.3*math.cos(q/22*6.2832)*(1+.12*math.sin(q*3.3)))) for q in range(22)]; b.faces.new(V)
                bm2(hol,'gelap',smooth=False)
        for z in (-3.6,-1.2,1.2,3.6): box((0,3.46,z),(.5,.14,.7),'abu',.03)
        for e in (-1,1): box((0,2.0,e*5.82),(.9,2.0,.08),'hitam',.02)
    return f
def lok():
    body([(-1.3,.92),(1.3,.92),(1.36,2.9),(1.0,3.35),(-1.0,3.35),(-1.36,2.9)],-5.4,5.2,'hijau',.16); under(10.8,(-3.6,3.6)); box((0,1.15,5.3),(2.7,.55,.3),'jingga',.06)
    m=Matrix.Translation((0,0,5.2)); frame(m,-1.1,2.05,.95,.72,.06,.05,'hitam',.08); frame(m,.15,2.05,.95,.72,.06,.05,'hitam',.08); box((0,1.72,5.23),(2.5,.1,.04),'pucat',.008)
    for x in (-.85,.85): cyl((x,1.45,5.32),.2,.16,'besi',(math.pi/2,0,0),bev=.02,seg=(24,10))
    for s in (-1,1):
        mm=Matrix.Translation((s*1.335,0,0))@Matrix.Rotation(s*math.pi/2,4,'Y'); frame(mm,-s*4.2-.45,1.95,.9,.75,.06,.045,'hitam',.07); box((s*1.35,1.62,0),(.035,.07,10.4),'pucat',.006)
        for i in range(5):
            for q in range(6): box((s*1.35,1.95+q*.13,-3.6+i*1.35),(.05,.05,1.05),'besi',.008,(0,0,s*.4))
        for i in range(22): rivet((s*1.35,1.12,-5.2+i*.49),'x',.022)
    cyl((0,3.45,-1.5),.42,.2,'besi',seg=(24,10)); cyl((0,3.45,-3.3),.42,.2,'besi',seg=(24,10)); box((0,3.42,1.8),(.6,.2,1.2),'abu',.03)
def barang():
    body([(-1.25,.92),(1.25,.92),(1.25,2.95),(.7,3.3),(-.7,3.3),(-1.25,2.95)],-5.2,5.2,'jingga',.06); under(10.2,(-3.5,3.5))
    for s in (-1,1):
        for i in range(17): box((s*1.27,1.95,-4.9+i*.61),(.05,1.95,.06),'karat',.008)
        box((s*1.32,1.9,.1),(.06,1.9,2.5),'kayu',.015); box((s*1.35,2.88,.1),(.06,.08,4.6),'besi',.01); box((s*1.37,1.8,1.1),(.05,.5,.05),'kuning',.008)
def tangki():
    under(9.8,(-3.4,3.4)); cyl((0,2.05,0),1.12,9.2,'abu',(math.pi/2,0,0),bev=.16,seg=(32,14)); cyl((0,3.2,0),.34,.3,'besi',seg=(20,9)); box((0,3.2,1.5),(.5,.05,2.6),'besi',.01)
    for z in (-3.6,-1.2,1.2,3.6): cyl((0,2.05,z),1.15,.08,'karat',(math.pi/2,0,0),bev=.01,seg=(32,14))
    for s in (-1,1): box((s*.95,1.1,0),(.12,.3,9.0),'karat',.01)
for n,f in (('gerbong',coach(False)),('jebol',coach(True)),('lok',lok),('barang',barang),('tangki',tangki)): part(n,f)
# ---------- bahan & panggang ----------
mh=bpy.data.materials.new('hi'); mh.use_nodes=True; T=mh.node_tree; N=T.nodes; N.clear()
def nd(t,**k): 
    n=N.new(t)
    for a,b in k.items(): setattr(n,a,b)
    return n
L=T.links.new; vc=nd('ShaderNodeVertexColor',layer_name='Col'); g=nd('ShaderNodeNewGeometry'); bv=nd('ShaderNodeBevel',samples=6); bv.inputs['Radius'].default_value=.035; dt=nd('ShaderNodeVectorMath',operation='DOT_PRODUCT'); L(bv.outputs[0],dt.inputs[0]); L(g.outputs['Normal'],dt.inputs[1])
def ramp(src,a,b,lo=0.,hi=1.): m=nd('ShaderNodeMapRange'); L(src,m.inputs[0]); m.inputs[1].default_value=a; m.inputs[2].default_value=b; m.inputs[3].default_value=lo; m.inputs[4].default_value=hi; return m.outputs[0]
def noi(sc_,sx=(1,1,1),d=4): t=nd('ShaderNodeVectorMath',operation='MULTIPLY'); L(g.outputs['Position'],t.inputs[0]); t.inputs[1].default_value=sx; n=nd('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc_; n.inputs['Detail'].default_value=d; L(t.outputs[0],n.inputs['Vector']); return n.outputs[0]
def mixn(f,a,b,mode='MIX'): m=nd('ShaderNodeMix',data_type='RGBA',blend_type=mode); L(f,m.inputs[0]) if not isinstance(f,float) else setattr(m.inputs[0],'default_value',f); L(a,m.inputs[6]) if not isinstance(a,tuple) else setattr(m.inputs[6],'default_value',a); L(b,m.inputs[7]) if not isinstance(b,tuple) else setattr(m.inputs[7],'default_value',b); return m.outputs[2]
def mul(a,b): m=nd('ShaderNodeMath',operation='MULTIPLY'); L(a,m.inputs[0]); L(b,m.inputs[1]); return m.outputs[0]
c=vc.outputs[0]; c=mixn(ramp(noi(.9),.35,.7,0,.55),c,mixn(1.,c,(.42,.36,.28,1),'MULTIPLY')); c=mixn(ramp(noi(2.6,(1,.14,1)),.56,.72,0,.75),c,C('#4a2512')); c=mixn(ramp(noi(8),.62,.7,0,.8),c,C('#3a2316'))
edge=mul(ramp(dt.outputs['Value'],.985,.86),ramp(noi(5),.38,.6)); c=mixn(edge,c,mixn(.55,c,(.62,.56,.45,1)))
ao=nd('ShaderNodeAmbientOcclusion',samples=24); ao.inputs['Distance'].default_value=.7; p=nd('ShaderNodeMath',operation='POWER'); L(ao.outputs['AO'],p.inputs[0]); p.inputs[1].default_value=1.5; dirt=mixn(ramp(ao.outputs['AO'],.75,.25,0,.8),c,mixn(1.,c,(.35,.22,.14,1),'MULTIPLY')); s=nd('ShaderNodeVectorMath',operation='SCALE'); L(dirt,s.inputs[0]); L(ramp(p.outputs[0],0,1,.1,1.12),s.inputs['Scale']); e=nd('ShaderNodeEmission'); L(s.outputs[0],e.inputs[0]); o=nd('ShaderNodeOutputMaterial'); L(e.outputs[0],o.inputs[0])

for h in HI: h.data.materials.append(mh)
def sel(X,a): bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in X]; bpy.context.view_layer.objects.active=a
sel(HI,HI[0]); bpy.ops.object.join(); H=HI[0]; sel(LO,LO[0]); bpy.ops.object.join(); W=LO[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.uv.smart_project(angle_limit=1.1,island_margin=.0015,area_weight=.0,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
SZ=1024; img=bpy.data.images.new('b',SZ,SZ); m=bpy.data.materials.new('lo'); m.use_nodes=True; ti=m.node_tree.nodes.new('ShaderNodeTexImage'); ti.image=img; m.node_tree.nodes.active=ti; W.data.materials.clear(); W.data.materials.append(m)
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=6; sel([H,W],W); bpy.ops.object.bake(type='EMIT',use_selected_to_active=True,cage_extrusion=.05,max_ray_distance=.14,margin=3,use_clear=True)
from PIL import Image
px=np.array(img.pixels[:],'f4').reshape(SZ,SZ,4)[::-1,:,:3]; Image.fromarray((np.clip(px,0,1)*255).astype('u1')).save('kereta.jpg',quality=80)
D=W.data; D.calc_loop_triangles(); uv=np.array([d.uv[:] for d in D.uv_layers[0].data]); vco=np.array([v.co[:] for v in D.vertices]); ln=np.array([n.vector[:] for n in D.corner_normals]); lv=np.array([l.vertex_index for l in D.loops]); pa=np.array([d.value for d in D.attributes['part'].data]); out={}
for i,(n,ox) in enumerate(PARTS):
    key={};idx=[];P=[];U=[];Q=[]
    for tr in D.loop_triangles:
        if pa[tr.polygon_index]!=i: continue
        for l in tr.loops:
            k=(lv[l],round(uv[l][0],4),round(uv[l][1],4),*np.round(ln[l],1))
            if k not in key: key[k]=len(P); P.append(vco[lv[l]]-np.array([ox,0,0])); U.append(uv[l]); Q.append(ln[l])
            idx.append(key[k])
    b=lambda a,t: base64.b64encode(np.array(a).astype(t).tobytes()).decode(); P=np.array(P); S=float(np.abs(P).max()); out[n]=dict(s=S,p=b(P.ravel()/S*32767,'<i2'),u=b(np.clip(np.array(U).ravel(),0,1)*65535,'<u2'),n=b(np.array(Q).ravel()*127,'i1'),i=b(idx,'<u2')); print(n,'tris',len(idx)//3)
json.dump(out,open('kereta.json','w')); print('json',os.path.getsize('kereta.json'),'jpg',os.path.getsize('kereta.jpg'))
