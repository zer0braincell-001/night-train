# Senapan dua laras (gergajian): versi rinci dipanggang ke low-poly. Sumbu three.js: y atas, moncong ke -z, titik nol di pasak engsel. Meter sungguhan.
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

K.update(kayu='#4a2f1e',baja='#4b5052',biru='#3a4145',gelap='#0a0908',pita='#4a4334',merah='#a3271a',kuning='#c4923c')
PARTS=[]; OFF=0.
def part(n,fn):
    global OFF
    a,b=len(HI),len(LO); fn(); o=Vector((OFF,0,0))
    for q in HI[a:]+LO[b:]: q.data.transform(Matrix.Translation(o))
    i=len(PARTS)
    for q in LO[b:]: at=q.data.attributes.new('part','INT','FACE'); at.data.foreach_set('value',[i]*len(q.data.polygons))
    PARTS.append((n,OFF)); OFF+=1.
def lathe(prof,x,y,c,seg=(32,12),only=None):          # prof: [(jari-jari, z)] mengelilingi sumbu z di (x,y)
    def fn(b,hi):
        s=seg[0] if hi else seg[1]; V=[[b.verts.new((x+r*math.cos(k/s*6.2832),y+r*math.sin(k/s*6.2832),z)) for k in range(s)] for r,z in prof]
        for A,B in zip(V,V[1:]):
            for k in range(s): b.faces.new((A[k],A[(k+1)%s],B[(k+1)%s],B[k]))
    bm2(fn,c,only)
def loft(S,c,seg=(28,10),pw=2.):                       # S: [(titik tengah, setengah lebar x, setengah tinggi, arah atas)], penampang superelips
    def fn(b,hi):
        s=seg[0] if hi else seg[1]; V=[]
        for p,w,h,u in S:
            p,u=Vector(p),Vector(u).normalized(); R=[]
            for k in range(s):
                a=k/s*6.2832; ca,sa=math.cos(a),math.sin(a); R.append(b.verts.new(p+Vector((1,0,0))*w*math.copysign(abs(ca)**(2/pw),ca)+u*h*math.copysign(abs(sa)**(2/pw),sa)))
            V.append(R)
        for A,B in zip(V,V[1:]):
            for k in range(s): b.faces.new((A[k],A[(k+1)%s],B[(k+1)%s],B[k]))
        b.faces.new(V[0]); b.faces.new(V[-1][::-1])
    bm2(fn,c)
BY=.028
def laras():
    for s in (-1,1):
        x=s*.0148; lathe([(.0098,.010),(.0098,.036),(.0162,.038),(.0166,.030),(.0160,-.03),(.0140,-.16),(.0128,-.33),(.0126,-.452),(.0132,-.456),(.0132,-.466),(.0126,-.468),(.0098,-.468),(.0096,-.44)],x,BY,'biru',(32,12))
        lathe([(.0099,.011),(.0001,.0108)],x,BY,'gelap',(16,8)); lathe([(.0097,-.441),(.0001,-.4405)],x,BY,'gelap',(16,8))
    box((0,BY+.0125,-.215),(.0085,.006,.50),'biru',.001); box((0,BY-.0115,-.35),(.010,.006,.23),'biru',.001)
    ball((0,BY+.0185,-.456),.0036,'kuning')
    loft([((0,.011,-.022),.0225,.018,(0,1,0)),((0,.0095,-.045),.0262,.0225,(0,1,0)),((0,.0080,-.110),.0285,.0245,(0,1,0)),((0,.0090,-.180),.0268,.0225,(0,1,0)),((0,.0135,-.228),.0215,.0165,(0,1,0)),((0,.019,-.244),.0135,.0090,(0,1,0))],'kayu',(32,12),2.3)
    for i in range(9):                                 # alur pegangan
        for s in (-1,1): box((s*.0262,.0035,-.066-i*.0135),(.006,.0150,.0030),'gelap',.0008,(0,0,s*.45),True)
    box((0,-.006,.004),(.016,.026,.040),'baja',.002); rivet((0,-.0170,-.125),'y',.0055,'baja')
    box((0,.0175,.0345),(.012,.010,.008),'baja',.0015)
def badan():
    loft([((0,.016,.0395),.0305,.0335,(0,1,0)),((0,.016,.060),.0300,.0340,(0,1,0)),((0,.013,.085),.0255,.0310,(0,1,0)),((0,.009,.108),.0195,.0250,(0,1,0)),((0,.002,.128),.0165,.0220,(0,.95,.25))],'baja',(32,12),3.)
    box((0,-.010,.012),(.044,.018,.064),'baja',.003); cyl((0,0,0),.0075,.053,'baja',(0,0,math.pi/2),bev=.0015,seg=(20,8))
    for s in (-1,1):
        ball((s*.0148,BY,.047),.0172,'baja',(1,1,.85)); cyl((s*.0315,.012,.070),.0052,.004,'kuning',(0,0,math.pi/2),bev=.0008,seg=(16,6),only=True); cyl((s*.0315,.000,.050),.0042,.004,'gelap',(0,0,math.pi/2),bev=.0008,seg=(16,6),only=True)
        for q in range(7): a=q/7*6.28; ball((s*.0305,.014+.013*math.cos(a),.072+.018*math.sin(a)),.0014,'gelap',only=True)
    box((0,.0475,.098),(.010,.005,.036),'baja',.0015); box((.004,.0510,.114),(.017,.006,.010),'baja',.002)
    pipe([(0,-.018,.040),(0,-.040,.046),(0,-.0545,.066),(0,-.0535,.092),(0,-.036,.112),(0,-.020,.118)],.0030,'baja',(36,10),(10,5))
    for z in (.064,.084): pipe([(0,-.012,z+.004),(0,-.028,z-.001),(0,-.041,z-.006)],.0026,'kuning',(18,3),(8,4))
    G=[((0,.004,.112),.0185,.0225),((0,-.018,.140),.0190,.0215),((0,-.045,.164),.0198,.0215),((0,-.074,.186),.0208,.0225),((0,-.098,.205),.0228,.0250),((0,-.108,.213),.0205,.0225)]; u=(0,.68,.73)
    loft([(p,w,h,u if i else (0,.9,.43)) for i,(p,w,h) in enumerate(G)],'kayu',(32,12),2.2)
    for q in range(7):                                 # lilitan kain di gagang
        t=.30+q*.062; p=Vector((0,.004,.112)).lerp(Vector((0,-.108,.213)),t); ring(p,.0218,.0032,'pita',(math.pi/2-.84+.12*math.sin(q*2.1)+math.pi/2,0,0),((32,8),(12,4)))
def palu():                                            # satu pelatuk luar; porosnya di titik nol
    pipe([(0,0,0),(0,.010,.004),(0,.018,.002),(0,.023,.008),(0,.024,.013)],.0034,'baja',(24,5),(10,5)); cyl((0,0,0),.0062,.007,'baja',(0,0,math.pi/2),bev=.001,seg=(16,7)); box((0,.018,-.003),(.007,.007,.008),'baja',.0015)
def selongsong():                                      # pantat di titik nol, badan ke -z
    lathe([(.0001,0),(.0112,0),(.0112,-.0022),(.0099,-.0028),(.0100,-.0165),(.0095,-.0168)],0,0,'kuning',(24,9)); lathe([(.0095,-.0160),(.0095,-.0600),(.0070,-.0635),(.0001,-.0628)],0,0,'merah',(24,9)); lathe([(.0001,.0004),(.0034,.0004),(.0036,-.0002)],0,0,'tembaga',(16,6),True)
for n,f in (('laras',laras),('badan',badan),('palu',palu),('selongsong',selongsong)): part(n,f)
# ---------- bahan & panggang ----------
mh=bpy.data.materials.new('hi'); mh.use_nodes=True; T=mh.node_tree; N=T.nodes; N.clear()
def nd(t,**k): 
    n=N.new(t)
    for a,b in k.items(): setattr(n,a,b)
    return n
L=T.links.new; vc=nd('ShaderNodeVertexColor',layer_name='Col'); g=nd('ShaderNodeNewGeometry'); bv=nd('ShaderNodeBevel',samples=6); bv.inputs['Radius'].default_value=.0028; dt=nd('ShaderNodeVectorMath',operation='DOT_PRODUCT'); L(bv.outputs[0],dt.inputs[0]); L(g.outputs['Normal'],dt.inputs[1])
def ramp(src,a,b,lo=0.,hi=1.): m=nd('ShaderNodeMapRange'); L(src,m.inputs[0]); m.inputs[1].default_value=a; m.inputs[2].default_value=b; m.inputs[3].default_value=lo; m.inputs[4].default_value=hi; return m.outputs[0]
def noi(sc_,sx=(1,1,1),d=4): t=nd('ShaderNodeVectorMath',operation='MULTIPLY'); L(g.outputs['Position'],t.inputs[0]); t.inputs[1].default_value=sx; n=nd('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc_; n.inputs['Detail'].default_value=d; L(t.outputs[0],n.inputs['Vector']); return n.outputs[0]
def mixn(f,a,b,mode='MIX'): m=nd('ShaderNodeMix',data_type='RGBA',blend_type=mode); L(f,m.inputs[0]) if not isinstance(f,float) else setattr(m.inputs[0],'default_value',f); L(a,m.inputs[6]) if not isinstance(a,tuple) else setattr(m.inputs[6],'default_value',a); L(b,m.inputs[7]) if not isinstance(b,tuple) else setattr(m.inputs[7],'default_value',b); return m.outputs[2]
def mul(a,b): m=nd('ShaderNodeMath',operation='MULTIPLY'); L(a,m.inputs[0]); L(b,m.inputs[1]); return m.outputs[0]
c=vc.outputs[0]; c=mixn(ramp(noi(14),.35,.7,0,.55),c,mixn(1.,c,(.42,.36,.28,1),'MULTIPLY')); c=mixn(ramp(noi(38,(1,1,.10)),.60,.74,0,.6),c,C('#4a2512')); c=mixn(ramp(noi(120),.62,.7,0,.8),c,C('#3a2316'))
edge=mul(ramp(dt.outputs['Value'],.985,.86),ramp(noi(70),.38,.6)); c=mixn(edge,c,mixn(.55,c,(.62,.56,.45,1)))
ao=nd('ShaderNodeAmbientOcclusion',samples=24); ao.inputs['Distance'].default_value=.02; p=nd('ShaderNodeMath',operation='POWER'); L(ao.outputs['AO'],p.inputs[0]); p.inputs[1].default_value=1.5; dirt=mixn(ramp(ao.outputs['AO'],.75,.25,0,.8),c,mixn(1.,c,(.35,.22,.14,1),'MULTIPLY')); s=nd('ShaderNodeVectorMath',operation='SCALE'); L(dirt,s.inputs[0]); L(ramp(p.outputs[0],0,1,.1,1.12),s.inputs['Scale']); e=nd('ShaderNodeEmission'); L(s.outputs[0],e.inputs[0]); o=nd('ShaderNodeOutputMaterial'); L(e.outputs[0],o.inputs[0])

for h in HI: h.data.materials.append(mh)
def sel(X,a): bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in X]; bpy.context.view_layer.objects.active=a
sel(HI,HI[0]); bpy.ops.object.join(); H=HI[0]; sel(LO,LO[0]); bpy.ops.object.join(); W=LO[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.uv.smart_project(angle_limit=1.1,island_margin=.004,area_weight=.0,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
SZ=512; img=bpy.data.images.new('b',SZ,SZ); m=bpy.data.materials.new('lo'); m.use_nodes=True; ti=m.node_tree.nodes.new('ShaderNodeTexImage'); ti.image=img; m.node_tree.nodes.active=ti; W.data.materials.clear(); W.data.materials.append(m)
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=16; sel([H,W],W); bpy.ops.object.bake(type='EMIT',use_selected_to_active=True,cage_extrusion=.004,max_ray_distance=.011,margin=3,use_clear=True)
from PIL import Image
px=np.array(img.pixels[:],'f4').reshape(SZ,SZ,4)[::-1,:,:3]; Image.fromarray((np.clip(px,0,1)*255).astype('u1')).save('senapan.jpg',quality=86)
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
json.dump(out,open('senapan.json','w')); print('json',os.path.getsize('senapan.json'),'jpg',os.path.getsize('senapan.jpg'))
