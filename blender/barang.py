# Barang-barang kecil stasiun: versi rinci dipanggang ke low-poly. Sumbu three.js: y atas, muka ke +z, alas di y = 0. Benda mungil dibesarkan dulu (k) supaya dapat jatah tekstur, lalu dikecilkan lagi saat disimpan.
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


K.update(kayu='#6b4428',tua='#43291a',baja='#525a5c',besi='#343c3d',gelap='#0c0b0a',kuningan='#b88a3a',merah='#93291c',hijau='#1f6b45',krem='#d2c6a2',kertas='#d8ceb0',tinta='#1c2a4a',kulit='#5e3a22',bakelit='#17171a',kaca='#8fb0a4',karet='#1a1a1a',putih='#e4dcc6',biru='#36506b')
PARTS=[]; OFF=0.; SK={}
def part(n,fn,k=1.):
    global OFF
    a,b=len(HI),len(LO); fn(); T_=Matrix.Translation((OFF,0,0))@Matrix.Diagonal((k,k,k,1))
    for q in HI[a:]+LO[b:]: q.data.transform(T_)
    i=len(PARTS)
    for q in LO[b:]: at=q.data.attributes.new('part','INT','FACE'); at.data.foreach_set('value',[i]*len(q.data.polygons))
    PARTS.append((n,OFF)); SK[n]=k; OFF+=4.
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

R90=math.pi/2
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
def tlathe(prof,p,c,seg=(32,14),only=None,rot=(0,0,0)):      # putaran mengelilingi sumbu y di titik p: prof [(jari-jari, y)]
    m=M(p,rot)
    def fn(b,hi):
        s=seg[0] if hi else seg[1]; V=[[b.verts.new(m@Vector((r*math.cos(k/s*6.2832),y,r*math.sin(k/s*6.2832)))) for k in range(s)] for r,y in prof]
        for A,B in zip(V,V[1:]):
            for k in range(s): b.faces.new((A[k],A[(k+1)%s],B[(k+1)%s],B[k]))
    bm2(fn,c,only)
def telepon():
    loft([((0,.004,0),.088,.072,(0,0,1)),((0,.016,0),.090,.074,(0,0,1)),((0,.045,-.006),.076,.058,(0,0,1)),((0,.078,-.014),.054,.038,(0,0,1)),((0,.092,-.016),.050,.032,(0,0,1))],'bakelit',(36,14),3.2)
    for s in (-1,1): loft([((s*.040,.088,-.016),.012,.020,(0,0,1)),((s*.046,.104,-.016),.010,.022,(0,0,1)),((s*.050,.120,-.016),.005,.024,(0,0,1))],'bakelit',(16,7),2.5); 
    a=.56; c,s_=math.cos(a),math.sin(a); o=Vector((0,.050,.050)); n=Vector((0,s_,c)); u=Vector((0,c,-s_))
    cyl(tuple(o+n*.004),.040,.012,'kuningan',(a,0,0),bev=.003,seg=(36,16)) if False else None
    m=Matrix.Translation(o)@Matrix.Rotation(-a,4,'X')
    def disk(r,d,z,cc,sg=(36,16)): 
        def fn(b,hi): bmesh.ops.create_cone(b,cap_ends=True,radius1=r,radius2=r*.97,depth=d,segments=sg[0] if hi else sg[1],matrix=m@Matrix.Translation((0,0,z)))
        bm2(fn,cc)
    disk(.043,.010,.004,'krem'); disk(.038,.006,.011,'kuningan'); disk(.015,.004,.016,'putih',(20,9))
    for i in range(10):
        w=math.radians(60+i*27)
        def fn(b,hi,w=w): bmesh.ops.create_cone(b,cap_ends=True,radius1=.0062,radius2=.0062,depth=.004,segments=14,matrix=m@Matrix.Translation((math.cos(w)*.0275,math.sin(w)*.0275,.0136)))
        bm2(fn,'gelap',True)
    pipe([(-.082,.122,-.012),(-.066,.138,-.016),(-.030,.147,-.016),(.030,.147,-.016),(.066,.138,-.016),(.082,.122,-.012)],.0125,'bakelit',n=(40,12),seg=(16,8))
    for s in (-1,1): tlathe([(.0001,.022),(.018,.020),(.026,.010),(.029,.0),(.027,-.007),(.0001,-.008)],(s*.082,.112,-.012),'bakelit',(28,12))
    pipe([(-.060,.012,-.070),(-.090,.008,-.090),(-.120,.006,-.060),(-.135,.006,-.010),(-.118,.006,.030)],.0045,'karet',n=(40,12),seg=(8,5))
def lampuMeja():
    tlathe([(.0001,0),(.085,0),(.088,.006),(.082,.014),(.060,.020),(.030,.027),(.017,.040),(.0001,.041)],(0,0,0),'kuningan',(36,16)); tlathe([(.0095,.03),(.0095,.115),(.016,.125),(.017,.135),(.010,.146),(.0085,.16),(.0085,.305),(.013,.312),(.011,.325),(.0001,.327)],(0,0,0),'kuningan',(20,9))
    for s in (-1,1): pipe([(0,.300,0),(s*.045,.318,0),(s*.090,.335,0),(s*.105,.352,0)],.0050,'kuningan',n=(24,7),seg=(10,5)); ball((s*.106,.356,0),.010,'kuningan')
    def kap(b,hi):                      # kap hijau setengah tabung, bertebal
        A=22 if hi else 9; Lg=14 if hi else 5; V=[]
        for r in (.068,.0625):
            G=[]
            for i in range(Lg+1):
                x=(i/Lg-.5)*.250; e=1-.10*(abs(i/Lg-.5)*2)**6; G.append([b.verts.new((x,.330+math.sin(math.radians(8+t/A*164))*r*e*.92-.022,math.cos(math.radians(8+t/A*164))*r*1.12*e)) for t in range(A+1)])
            V.append(G)
        for q,G in enumerate(V):
            for i in range(Lg):
                for t in range(A): f=(G[i][t],G[i+1][t],G[i+1][t+1],G[i][t+1]); b.faces.new(f if q==0 else f[::-1])
        for t in range(A): b.faces.new((V[0][0][t],V[0][0][t+1],V[1][0][t+1],V[1][0][t])); b.faces.new((V[0][Lg][t+1],V[0][Lg][t],V[1][Lg][t],V[1][Lg][t+1]))
        for i in range(Lg): b.faces.new((V[0][i+1][0],V[0][i][0],V[1][i][0],V[1][i+1][0])); b.faces.new((V[0][i][A],V[0][i+1][A],V[1][i+1][A],V[1][i][A]))
        # tutup ujung
        for g_ in (0,Lg): c0=b.verts.new(((g_/Lg-.5)*.250,.318,0)); [b.faces.new((V[1][g_][t],V[1][g_][t+1],c0)) for t in range(A)]
    bm2(kap,'hijau'); pipe([(.050,.318,.012),(.050,.26,.014),(.050,.215,.014)],.0022,'kuningan',n=(16,4),seg=(8,4)); ball((.050,.208,.014),.0070,'kuningan')
def lampuKaca():                       # tabung lampu yang menyala, dipisah supaya bisa terang sendiri
    cyl((0,.318,0),.020,.190,'putih',(0,0,R90),bev=.006,seg=(20,9))
def mesinTik():
    loft([((0,.004,.02),.150,.155,(0,0,1)),((0,.030,.02),.152,.158,(0,0,1)),((0,.060,-.02),.145,.110,(0,0,1)),((0,.105,-.045),.132,.080,(0,0,1)),((0,.128,-.05),.122,.066,(0,0,1))],'besi',(40,14),5.)
    for r in range(4):
        for i in range(10): x=-.105+i*.0228+(r%2)*.008; z=.135-r*.030; y=.040+r*.016; cyl((x,y,z),.0085,.006,'putih',(.18,0,0),bev=.0015,seg=(14,6)); pipe([(x,y-.004,z),(x*.9,y-.018,z-.02)],.0022,'baja',n=(8,2),seg=(6,3))
    cyl((0,.150,-.055),.021,.290,'karet',(0,0,R90),bev=.002,seg=(24,10))
    for s in (-1,1): cyl((s*.160,.150,-.055),.024,.022,'bakelit',(0,0,R90),bev=.005,seg=(20,9)); box((s*.148,.140,-.055),(.012,.046,.050),'baja',.004)
    box((0,.128,-.012),(.110,.016,.030),'kuningan',.004,(.5,0,0)); pipe([(-.160,.166,-.050),(-.185,.188,-.030),(-.192,.196,.004)],.0040,'baja',n=(16,5),seg=(8,4))
    def krt(b,hi):
        k=14 if hi else 5; V=[[b.verts.new((x,.150+.190*t-.010*math.sin(t*3),-.080-.050*t*t)) for x in (-.095,.095)] for t in [i/k for i in range(k+1)]]
        for A,B in zip(V,V[1:]): b.faces.new((A[0],A[1],B[1],B[0]))
        W=[[b.verts.new((v.co.x,v.co.y,v.co.z-.003)) for v in A] for A in V]
        for A,B in zip(W,W[1:]): b.faces.new((A[1],A[0],B[0],B[1]))
    bm2(krt,'kertas')
def telegraf():
    box((0,.016,0),(.240,.032,.140),'kayu',.008); box((0,.034,0),(.215,.006,.115),'tua',.002)
    for s in (-1,1): cyl((-.060+s*.020,.068,-.012),.0155,.056,'merah',bev=.003,seg=(24,10)); cyl((-.060+s*.020,.098,-.012),.018,.006,'kuningan',bev=.0015,seg=(24,10)); cyl((-.060+s*.020,.040,-.012),.018,.006,'kuningan',bev=.0015,seg=(24,10))
    box((-.060,.108,-.012),(.080,.008,.022),'kuningan',.002); pipe([(.030,.052,.0),(.060,.060,.012),(.092,.058,.030)],.0050,'kuningan',n=(18,6),seg=(10,5)); cyl((.095,.066,.032),.016,.012,'bakelit',bev=.004,seg=(22,10)); box((.040,.046,.0),(.022,.022,.040),'kuningan',.003)
    for x,z in ((.095,-.040),(.070,-.040),(-.100,.045)): cyl((x,.046,z),.0075,.018,'kuningan',bev=.002,seg=(14,6)); ball((x,.057,z),.0065,'kuningan')
    pipe([(-.040,.040,.012),(-.010,.042,.030),(.030,.040,.028)],.0024,'hijau',n=(16,5),seg=(6,3)); pipe([(-.080,.040,-.040),(-.02,.044,-.052),(.068,.050,-.040)],.0024,'merah',n=(18,5),seg=(6,3))
def jam():                              # rumah jam dua muka, muka jamnya bidang terpisah di z = +-.062
    def rumah(b,hi):
        s=48 if hi else 20; P=[(.300,.052),(.330,.062),(.352,.058),(.362,.040),(.350,.020),(.350,-.020),(.362,-.040),(.352,-.058),(.330,-.062),(.300,-.052)]; V=[[b.verts.new((r*math.cos(k/s*6.2832),r*math.sin(k/s*6.2832),z)) for k in range(s)] for r,z in P]
        for A,B in zip(V,V[1:]):
            for k in range(s): b.faces.new((A[k],B[k],B[(k+1)%s],A[(k+1)%s]))
        for A in (V[0],V[-1]): b.faces.new(A)
    bm2(rumah,'besi'); cyl((0,.385,0),.028,.060,'kuningan',bev=.006,seg=(20,10)); pipe([(0,.40,0),(0,.62,0)],.013,'besi',n=(6,2),seg=(12,6))
    for s in (-1,1): pipe([(s*.355,0,0),(s*.41,.06,0),(s*.39,.16,0),(s*.30,.21,0)],.010,'kuningan',n=(24,8),seg=(10,5))
def genta():
    tlathe([(.018,.232),(.040,.228),(.062,.205),(.078,.150),(.092,.085),(.118,.030),(.140,.008),(.142,0),(.132,0),(.108,.030),(.082,.085),(.068,.150),(.050,.196),(.0001,.200)],(0,0,0),'kuningan',(40,16)); ring((0,.030,0),.119,.0045,'kuningan',(R90,0,0),((36,8),(16,4))); ring((0,.255,0),.024,.0070,'besi',(0,0,0),((20,8),(10,5)))
    pipe([(0,.200,0),(0,.06,0)],.0045,'besi',n=(6,2),seg=(8,5)); ball((0,.030,0),.022,'besi'); pipe([(0,.010,0),(0,-.06,0),(.004,-.26,0)],.0060,'kertas',n=(20,5),seg=(8,5)); ball((.004,-.27,0),.013,'merah')
    pipe([(.330,.165,0),(.270,.250,0),(.160,.305,0),(.050,.300,0),(0,.276,0)],.0120,'besi',n=(36,11),seg=(12,6)); pipe([(.330,.330,0),(.24,.318,0),(.16,.305,0)],.0100,'besi',n=(20,6),seg=(12,6)); ring((.235,.262,0),.026,.0060,'besi',(0,0,0),((24,8),(12,5))); box((.338,.250,0),(.016,.230,.070),'besi',.005)
def lemari():
    box((0,.06,0),(1.16,.12,.46),'tua',.01); box((0,1.06,0),(1.20,1.90,.48),'kayu',.012); box((0,2.03,.005),(1.28,.06,.54),'tua',.018); box((0,2.08,.003),(1.22,.05,.50),'kayu',.018)
    for s in (-1,1):
        box((s*.285,1.07,.247),(.545,1.78,.022),'kayu',.006)
        for y,h in ((1.50,.80),(.60,.72)): box((s*.285,y,.262),(.40,h,.012),'tua',.010); box((s*.285,y,.268),(.32,h-.08,.014),'kayu',.012)
        cyl((s*.040,1.08,.268),.017,.006,'kuningan',(R90,0,0),bev=.002,seg=(18,8)); ball((s*.040,1.08,.285),.015,'kuningan')
    for x in (-.52,.52): tlathe([(.0001,0),(.030,0),(.040,.03),(.028,.06),(.0001,.06)],(x,-.0,.18),'tua',(20,9))
def stoples():
    tlathe([(.0001,0),(.062,0),(.070,.006),(.072,.020),(.072,.135),(.064,.158),(.050,.168),(.050,.178),(.0001,.178)],(0,0,0),'kaca',(32,13)); tlathe([(.0001,.206),(.012,.205),(.016,.196),(.022,.190),(.054,.187),(.058,.180),(.058,.166),(.0001,.165)],(0,0,0),'merah',(32,13)); box((0,.080,.069),(.072,.050,.008),'kertas',.003); tlathe([(.0735,.030),(.0735,.036)],(0,0,0),'krem',(32,13),True)
def botol():
    tlathe([(.0001,0),(.034,0),(.038,.005),(.038,.150),(.034,.178),(.016,.212),(.014,.262),(.018,.264),(.018,.276),(.0001,.277)],(0,0,0),'hijau',(28,11)); box((0,.085,.0355),(.044,.062,.008),'kertas',.003); tlathe([(.0001,.300),(.011,.299),(.012,.276),(.0001,.276)],(0,0,0),'tua',(16,8))
def radio():
    def bd(b,hi):
        k=14 if hi else 5; Q=[(-.18,0)]+[(-.18+.09-.09*math.cos(t*R90),.15+.09*math.sin(t*R90)) for t in [i/k for i in range(k+1)]]+[(.09+.09*math.sin(t*R90),.15+.09*math.cos(t*R90)) for t in [i/k for i in range(k+1)]]+[(.18,0)]; A=[b.verts.new((x,y,.075)) for x,y in Q]; B=[b.verts.new((x,y,-.075)) for x,y in Q]; b.faces.new(A); b.faces.new(B[::-1]); n=len(Q); [b.faces.new((A[i],B[i],B[(i+1)%n],A[(i+1)%n])) for i in range(n)]
    bm2(bd,'kayu',bev=.005); box((-.070,.128,.076),(.155,.135,.010),'krem',.012)
    for i in range(7): box((-.070,.076+i*.0175,.083),(.150,.006,.008),'tua',.002)
    box((.092,.160,.077),(.110,.070,.010),'kuningan',.008); box((.092,.160,.083),(.094,.054,.006),'kertas',.003); box((.105,.160,.088),(.003,.050,.004),'merah',.0005)
    for x in (.062,.122): cyl((x,.072,.084),.019,.020,'bakelit',(R90,0,0),bev=.005,seg=(24,11)); box((x,.082,.097),(.003,.012,.004),'krem',.0005,only=True)
    for x in (-.14,.14): cyl((x,-.004,0),.015,.010,'karet',bev=.002,seg=(14,7))
def pigura():                          # lubang gambar 1,00 x 0,70; gambarnya bidang terpisah di z = .022
    loop_prism(Matrix.Identity(4),lambda k:[rr(-.590,-.440,1.18,.88,.030,k),rr(-.585,-.435,1.17,.87,.030,k),rr(-.560,-.410,1.12,.82,.026,k),rr(-.535,-.385,1.07,.77,.020,k),rr(-.515,-.365,1.03,.73,.014,k),rr(-.500,-.350,1.00,.70,.010,k)],[0,.030,.044,.036,.042,.012],'kuningan',False) ; box((0,0,.004),(1.10,.80,.010),'tua',.002)
    for sx in (-1,1):
        for sy in (-1,1): ball((sx*.548,sy*.398,.040),.026,'kuningan',(1,1,.6))
    pipe([(-.30,.43,.01),(0,.62,.005),(.30,.43,.01)],.0045,'besi',n=(20,6),seg=(6,3))
def buku():
    for i,(w,h,d,c,r) in enumerate([(.225,.040,.165,'merah',.05),(.205,.032,.150,'hijau',-.12),(.180,.028,.130,'biru',.22)]):
        y=sum([.040,.032,.028][:i]); m=r
        for dy in (-1,1): box((0,y+h/2+dy*(h/2-.002),0),(w,.004,d),c,.0015,(0,m,0))
        box((-.004*math.cos(m),y+h/2,.004*math.sin(m)),(w-.014,h-.007,d-.010),'kertas',.001,(0,m,0)); q=Matrix.Rotation(m,4,'Y')@Vector((-w/2+.002,0,0)); cyl((q.x,y+h/2,q.z),h/2,d,c,(R90,0,0) if False else (R90,m,0),bev=.001,seg=(16,7)) 
def alatTulis():
    for i in range(6): box((.0+.004*math.sin(i*2.1),.002+i*.0022,.0+.004*math.cos(i*1.7)),(.210,.0016,.290),'kertas',.0004,(0,.05*math.sin(i*2.7),0),only=None if i in (0,5) else True)
    tlathe([(.0001,0),(.024,0),(.027,.006),(.027,.030),(.014,.040),(.013,.050),(.016,.052),(.010,.053),(.0001,.030)],(.155,0,-.070),'tinta',(24,11)); pipe([(.150,.046,-.066),(.168,.110,-.098),(.186,.178,-.128)],.0032,'tua',n=(14,4),seg=(8,4)); cyl((.150,.012,.040),.019,.024,'merah',bev=.003,seg=(20,9)); tlathe([(.0001,.080),(.012,.078),(.015,.066),(.009,.050),(.011,.024),(.0001,.024)],(.150,0,.040),'tua',(18,8))
def lentera():
    tlathe([(.0001,0),(.070,0),(.074,.006),(.074,.036),(.062,.046),(.040,.052),(.0001,.052)],(0,0,0),'merah',(32,13)); tlathe([(.044,.205),(.052,.212),(.050,.228),(.030,.250),(.034,.262),(.020,.280),(.0001,.284)],(0,0,0),'merah',(28,12)); tlathe([(.038,.052),(.052,.085),(.056,.125),(.050,.170),(.040,.206)],(0,0,0),'kaca',(28,12))
    for a in range(4): w=a*R90+.785; pipe([(math.cos(w)*.066,.040,math.sin(w)*.066),(math.cos(w)*.071,.125,math.sin(w)*.071),(math.cos(w)*.050,.215,math.sin(w)*.050)],.0040,'besi',n=(18,5),seg=(8,4))
    ring((0,.125,0),.068,.0030,'besi',(R90,0,0),((32,6),(14,4))); pipe([(-.066,.205,0),(-.080,.290,0),(-.045,.355,0),(0,.372,0),(.045,.355,0),(.080,.290,0),(.066,.205,0)],.0036,'besi',n=(40,13),seg=(8,4))
def timbangan():
    box((0,.05,.06),(.62,.10,.72),'besi',.020); box((0,.112,.10),(.54,.026,.56),'kayu',.008); tlathe([(.055,.10),(.040,.16),(.034,.30),(.034,.98),(.050,1.02),(.0001,1.03)],(0,0,-.25),'merah',(24,11)); box((0,1.06,-.22),(.56,.050,.040),'kuningan',.008); box((.10,1.075,-.190),(.050,.085,.050),'besi',.010)
    for i in range(11): box((-.24+i*.044,1.062,-.198),(.003,.034 if i%5==0 else .020,.003),'gelap',.0003,only=True)
    pipe([(.255,1.05,-.22),(.262,.92,-.22),(.262,.86,-.22)],.0050,'besi',n=(12,4),seg=(8,4)); tlathe([(.0001,0),(.044,0),(.044,.016),(.0001,.016)],(.262,.835,-.22),'besi',(20,10)); tlathe([(.0001,0),(.034,0),(.034,.014),(.0001,.014)],(.262,.852,-.22),'kuningan',(20,10))
    for x in (-.24,.24):
        for z in (-.22,.34): cyl((x,.020,z),.034,.024,'karet',(0,0,R90),bev=.004,seg=(18,8))
def ember():
    tlathe([(.0001,.008),(.088,.008),(.092,0),(.098,.004),(.140,.262),(.146,.270),(.143,.276),(.134,.268),(.094,.018),(.0001,.018)],(0,0,0),'merah',(36,14)); ring((0,.271,0),.142,.0050,'besi',(R90,0,0),((36,8),(14,4))); ring((0,.140,0),.119,.0035,'merah',(R90,0,0),((36,6),(14,4))); pipe([(-.143,.255,0),(-.128,.36,.02),(-.06,.425,.03),(.06,.425,.03),(.128,.36,.02),(.143,.255,0)],.0042,'besi',n=(36,12),seg=(8,4)); cyl((0,.427,.031),.011,.080,'kayu',(0,0,R90),bev=.003,seg=(14,7)); tlathe([(.0001,.19),(.125,.19),(.10,.205),(.04,.222),(.0001,.226)],(0,0,0),'krem',(24,10))
def koper():
    box((0,.185,0),(.54,.37,.17),'kulit',.034); 
    for z in (-1,1):
        for sx in (-1,1):
            for sy in (-1,1): box((sx*.236,.185+sy*.152,z*.064),(.080,.078,.052),'tua',.020)
    box((0,.185,.0),(.548,.010,.176),'tua',.003); box((0,.232,.0),(.544,.006,.174),'kuningan',.002)
    for x in (-.150,.150): box((x,.185,0),(.036,.378,.180),'tua',.008); box((x,.245,.092),(.050,.044,.010),'kuningan',.004); box((x,.245,.097),(.026,.024,.006),'tua',.002)
    pipe([(-.065,.372,0),(-.060,.405,0),(-.030,.420,0),(.030,.420,0),(.060,.405,0),(.065,.372,0)],.0105,'tua',n=(28,9),seg=(12,6))
    for x in (-.068,.068): box((x,.374,0),(.034,.014,.034),'kuningan',.004)
def cangkir():
    tlathe([(.0001,.006),(.034,.004),(.038,.0),(.041,.006),(.043,.074),(.0455,.078),(.043,.081),(.040,.075),(.037,.012),(.0001,.012)],(0,0,0),'putih',(32,13)); tlathe([(.0001,.060),(.040,.060)],(0,0,0),'tua',(24,10)); tlathe([(.0432,.074),(.0462,.078),(.0432,.082),(.0405,.078),(.0432,.074)],(0,0,0),'biru',(32,13)); pipe([(.040,.066,0),(.066,.064,0),(.072,.040,0),(.058,.020,0),(.040,.020,0)],.0048,'putih',n=(26,8),seg=(10,5))
def tuas():                             # tuas sinyal; poros di y = 0
    loft([((0,-.05,0),.016,.032,(0,0,1)),((0,.30,0),.014,.026,(0,0,1)),((0,.92,0),.011,.018,(0,0,1))],'krem',(20,8),4.); tlathe([(.0001,.90),(.014,.90),(.019,.94),(.017,1.02),(.020,1.09),(.017,1.115),(.0001,1.12)],(0,0,0),'baja',(22,10)); pipe([(0,.80,.022),(0,.88,.050),(0,1.00,.052),(0,1.06,.040)],.0058,'baja',n=(26,8),seg=(10,5)); pipe([(0,.80,.022),(0,.45,.030),(0,.12,.036)],.0042,'baja',n=(14,3),seg=(8,4)); box((0,.60,.022),(.052,.070,.008),'kuningan',.003); box((0,.60,.027),(.040,.056,.004),'putih',.001); cyl((0,0,0),.034,.052,'besi',(0,0,R90),bev=.006,seg=(24,10))
def kendi():
    tlathe([(.0001,0),(.050,0),(.055,.008),(.095,.070),(.098,.110),(.070,.160),(.030,.190),(.026,.230),(.038,.250),(.036,.256),(.0001,.250)],(0,0,0),'merah',(32,13)); pipe([(.080,.125,0),(.120,.155,0),(.140,.200,0)],.0110,'merah',n=(18,6),seg=(12,6))
for n,f,k in (('telepon',telepon,3.2),('lampuMeja',lampuMeja,2.4),('lampuKaca',lampuKaca,1.2),('mesinTik',mesinTik,2.4),('telegraf',telegraf,3.),('jam',jam,1.0),('genta',genta,1.8),('lemari',lemari,.72),('stoples',stoples,2.6),('botol',botol,2.4),('radio',radio,2.2),('pigura',pigura,.9),('buku',buku,2.6),('alatTulis',alatTulis,2.2),('lentera',lentera,2.2),('timbangan',timbangan,.8),('ember',ember,1.7),('koper',koper,1.5),('cangkir',cangkir,4.),('tuas',tuas,1.),('kendi',kendi,2.4)): part(n,f,k)
# ---------- bahan & panggang ----------
mh=bpy.data.materials.new('hi'); mh.use_nodes=True; T=mh.node_tree; N=T.nodes; N.clear()
def nd(t,**k): 
    n=N.new(t)
    for a,b in k.items(): setattr(n,a,b)
    return n
L=T.links.new; vc=nd('ShaderNodeVertexColor',layer_name='Col'); g=nd('ShaderNodeNewGeometry'); bv=nd('ShaderNodeBevel',samples=6); bv.inputs['Radius'].default_value=.008; dt=nd('ShaderNodeVectorMath',operation='DOT_PRODUCT'); L(bv.outputs[0],dt.inputs[0]); L(g.outputs['Normal'],dt.inputs[1])
def ramp(src,a,b,lo=0.,hi=1.): m=nd('ShaderNodeMapRange'); L(src,m.inputs[0]); m.inputs[1].default_value=a; m.inputs[2].default_value=b; m.inputs[3].default_value=lo; m.inputs[4].default_value=hi; return m.outputs[0]
def noi(sc_,sx=(1,1,1),d=4): t=nd('ShaderNodeVectorMath',operation='MULTIPLY'); L(g.outputs['Position'],t.inputs[0]); t.inputs[1].default_value=sx; n=nd('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc_; n.inputs['Detail'].default_value=d; L(t.outputs[0],n.inputs['Vector']); return n.outputs[0]
def mixn(f,a,b,mode='MIX'): m=nd('ShaderNodeMix',data_type='RGBA',blend_type=mode); L(f,m.inputs[0]) if not isinstance(f,float) else setattr(m.inputs[0],'default_value',f); L(a,m.inputs[6]) if not isinstance(a,tuple) else setattr(m.inputs[6],'default_value',a); L(b,m.inputs[7]) if not isinstance(b,tuple) else setattr(m.inputs[7],'default_value',b); return m.outputs[2]
def mul(a,b): m=nd('ShaderNodeMath',operation='MULTIPLY'); L(a,m.inputs[0]); L(b,m.inputs[1]); return m.outputs[0]
c=vc.outputs[0]; c=mixn(ramp(noi(5),.35,.7,0,.55),c,mixn(1.,c,(.42,.36,.28,1),'MULTIPLY')); c=mixn(ramp(noi(11,(1,.18,1)),.62,.76,0,.42),c,C('#4a2512')); c=mixn(ramp(noi(34),.62,.7,0,.8),c,C('#3a2316'))
edge=mul(ramp(dt.outputs['Value'],.985,.86),ramp(noi(22),.38,.6)); c=mixn(edge,c,mixn(.55,c,(.62,.56,.45,1)))
ao=nd('ShaderNodeAmbientOcclusion',samples=24); ao.inputs['Distance'].default_value=.10; p=nd('ShaderNodeMath',operation='POWER'); L(ao.outputs['AO'],p.inputs[0]); p.inputs[1].default_value=1.5; dirt=mixn(ramp(ao.outputs['AO'],.75,.25,0,.8),c,mixn(1.,c,(.35,.22,.14,1),'MULTIPLY')); s=nd('ShaderNodeVectorMath',operation='SCALE'); L(dirt,s.inputs[0]); L(ramp(p.outputs[0],0,1,.1,1.12),s.inputs['Scale']); e=nd('ShaderNodeEmission'); L(s.outputs[0],e.inputs[0]); o=nd('ShaderNodeOutputMaterial'); L(e.outputs[0],o.inputs[0])

for h in HI: h.data.materials.append(mh)
def sel(X,a): bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in X]; bpy.context.view_layer.objects.active=a
sel(HI,HI[0]); bpy.ops.object.join(); H=HI[0]; sel(LO,LO[0]); bpy.ops.object.join(); W=LO[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.uv.smart_project(angle_limit=1.1,island_margin=.0025,area_weight=.0,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
SZ=1024; img=bpy.data.images.new('b',SZ,SZ); m=bpy.data.materials.new('lo'); m.use_nodes=True; ti=m.node_tree.nodes.new('ShaderNodeTexImage'); ti.image=img; m.node_tree.nodes.active=ti; W.data.materials.clear(); W.data.materials.append(m)
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=16; sel([H,W],W); bpy.ops.object.bake(type='EMIT',use_selected_to_active=True,cage_extrusion=.020,max_ray_distance=.05,margin=3,use_clear=True)
from PIL import Image
px=np.array(img.pixels[:],'f4').reshape(SZ,SZ,4)[::-1,:,:3]; Image.fromarray((np.clip(px,0,1)*255).astype('u1')).save('barang.jpg',quality=82)
D=W.data; D.calc_loop_triangles(); uv=np.array([d.uv[:] for d in D.uv_layers[0].data]); vco=np.array([v.co[:] for v in D.vertices]); ln=np.array([n.vector[:] for n in D.corner_normals]); lv=np.array([l.vertex_index for l in D.loops]); pa=np.array([d.value for d in D.attributes['part'].data]); out={}
for i,(n,ox) in enumerate(PARTS):
    key={};idx=[];P=[];U=[];Q=[]
    for tr in D.loop_triangles:
        if pa[tr.polygon_index]!=i: continue
        for l in tr.loops:
            k=(lv[l],round(uv[l][0],4),round(uv[l][1],4),*np.round(ln[l],1))
            if k not in key: key[k]=len(P); P.append(vco[lv[l]]-np.array([ox,0,0])); U.append(uv[l]); Q.append(ln[l])
            idx.append(key[k])
    b=lambda a,t: base64.b64encode(np.array(a).astype(t).tobytes()).decode(); P=np.array(P)/SK[n]; S=float(np.abs(P).max()); out[n]=dict(s=S,p=b(P.ravel()/S*32767,'<i2'),u=b(np.clip(np.array(U).ravel(),0,1)*65535,'<u2'),n=b(np.array(Q).ravel()*127,'i1'),i=b(idx,'<u2')); print(n,'tris',len(idx)//3)
json.dump(out,open('barang.json','w')); print('json',os.path.getsize('barang.json'),'jpg',os.path.getsize('barang.jpg'))
