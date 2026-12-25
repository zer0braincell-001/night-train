# Memahat (SDF) -> Blender: decimate, UV, bake detail+AO ke tekstur 256px. Koordinat three.js (y ke atas, +z menghadap pemain).
import numpy as np, bpy, bmesh, sys, json, base64, math
from skimage.measure import marching_cubes
rng=np.random.default_rng(5)
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def ell(P,c,r): q=(P-np.array(c))/np.array(r); l=np.linalg.norm(q,axis=-1); g=np.linalg.norm(q/np.array(r),axis=-1)+1e-6; return l*(l-1)/g
def cap(P,a,b,ra,rb):
    a,b=np.array(a,float),np.array(b,float); d=b-a; t=np.clip(((P-a)@d)/(d@d),0,1); return np.linalg.norm(P-a-t[...,None]*d,axis=-1)-(ra+(rb-ra)*t)
PERM=rng.random((32,32,32))
def noise(P,f):
    q=P*f; i=np.floor(q).astype(int); u=q-i; u=u*u*(3-2*u); r=0
    for dx in (0,1):
        for dy in (0,1):
            for dz in (0,1): r=r+PERM[(i[...,0]+dx)%32,(i[...,1]+dy)%32,(i[...,2]+dz)%32]*(u[...,0] if dx else 1-u[...,0])*(u[...,1] if dy else 1-u[...,1])*(u[...,2] if dz else 1-u[...,2])
    return r-.5
def fbm(P,f): return noise(P,f)+.5*noise(P+7.3,f*2.1)+.25*noise(P+3.1,f*4.3)
def mesh(f,lo,hi,h):
    ax=[np.arange(l,u+h,h) for l,u in zip(lo,hi)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1); V=np.concatenate([f(s) for s in np.array_split(G,12)],0)
    v,t,_,_=marching_cubes(V,0,spacing=(h,)*3); return v+np.array([a[0] for a in ax]),t
C=lambda h: np.array([int(h[i:i+2],16)/255 for i in (1,3,5)])**2.2
mixc=lambda a,b,k: a*(1-k[:,None])+b*k[:,None]
ss=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def horn(base,d,side,L,r,curve,n,seg):      # tanduk/gigi melengkung
    base,d,side=[np.array(x,float) for x in (base,d,side)]; d/=np.linalg.norm(d); side/=np.linalg.norm(side); w=np.cross(d,side); w/=np.linalg.norm(w); side=np.cross(w,d); V=[];T=[]
    for i in range(n):
        q=i/n; c=base+d*L*q+side*curve*q*q*L; rr=r*(1-q)**.75
        for k in range(seg): a=k/seg*2*math.pi; V.append(c+(side*math.cos(a)+w*math.sin(a))*rr)
    V.append(base+d*L+side*curve*L); m=len(V)-1
    for i in range(n-1):
        for k in range(seg): a,b=i*seg+k,i*seg+(k+1)%seg; T+= [[a,b,b+seg],[a,b+seg,a+seg]]
    for k in range(seg): T.append([(n-1)*seg+k,(n-1)*seg+(k+1)%seg,m])
    return np.array(V),np.array(T)
def box(c,size,R): 
    s=np.array(size)/2; V=np.array([[x,y,z] for x in (-1,1) for y in (-1,1) for z in (-1,1)])*s@R.T+np.array(c); return V,np.array([[0,1,3],[0,3,2],[4,6,7],[4,7,5],[0,4,5],[0,5,1],[2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,5,7],[1,7,3]])
def rot(rx,ry,rz):
    a,b,c=[(math.cos(t),math.sin(t)) for t in (rx,ry,rz)]; return np.array([[c[0],-c[1],0],[c[1],c[0],0],[0,0,1]])@np.array([[b[0],0,b[1]],[0,1,0],[-b[1],0,b[0]]])@np.array([[1,0,0],[0,a[0],-a[1]],[0,a[1],a[0]]])
def join(L): V=[];T=[];n=0
def cat(L):
    V,T,n=[],[],0
    for v,t in L: V.append(v); T.append(t+n); n+=len(v)
    return np.concatenate(V),np.concatenate(T)
parts={}  # nama -> (hiV,hiT,hiC, lowV|None, lowT, target_tris)
BONE,BONED=C('#e2d3a6'),C('#6b4426')
def hornpart(name,specs):
    H=cat([horn(*s,14,14) for s in specs]); Lw=cat([horn(*s,4,5) for s in specs]); q=np.concatenate([np.repeat(np.arange(14)/14,14).tolist()+[1.] for _ in specs]); k=np.clip(q*1.7,0,1); parts[name]=(H[0],H[1],mixc(np.tile(BONED,(len(q),1)),np.tile(BONE,(len(q),1)),k),Lw[0],Lw[1],0)
which=sys.argv[-1]
if which=='palang':
    CAV=(.0,1.5,.62); CR=(.33,.86,.5)
    def torso(P):
        W=.09*np.stack([noise(P+k,1.7) for k in (1.3,4.1,8.7)],-1)*2; P0=P; P=P+W; d=ell(P,(0,1.78,-.12),(.84,.84,.54)); d=smin(d,ell(P,(-.36,2.34,-.3),(.72,.58,.58)),.2); d=smin(d,ell(P,(.08,1.02,-.02),(.52,.46,.42)),.22);
        for a,b,r in [((-.95,2.0,.05),(-.35,.95,.3),.1),((.95,2.05,.05),(.42,.9,.28),.12),((-.8,2.3,.12),(-.42,1.5,.36),.09),((.75,2.35,.1),(.4,1.7,.38),.09),((-.7,1.3,-.1),(-.3,.8,.25),.08),((.62,1.35,-.1),(.35,.8,.25),.08)]: d=smin(d,cap(P,a,b,r,r*.7),.045)
        for c,r in [((-.62,2.55,.12),.15),((-.86,2.32,.2),.1),((.72,1.5,.22),.13),((.6,1.28,.3),.08),((-.5,1.12,.34),.11),((-.18,2.62,.12),.1)]: d=smin(d,np.linalg.norm(P-np.array(c),axis=-1)-r,.04)
        d=smin(d,ell(P,(.82,2.08,-.05),(.42,.4,.4)),.2); d=smin(d,ell(P,(-.86,1.9,-.05),(.36,.36,.36)),.2)
        d=smin(d,ell(P,(0,.86,-.14),(.6,.26,.4)),.12)
        for i in range(9): y=2.72-i*.2; d=smin(d,ell(P,(-.28+.03*i,y-.05,-.72+.02*abs(i-3)),(.09,.075,.13)),.05)
        cv=ell(P,CAV,CR); th=np.arctan2((P[...,1]-CAV[1])/CR[1],(P[...,0])/CR[0]); lip=np.exp(-(cv/.1)**2); flank=ss(.55,.95,np.abs(P0[...,0])+.15*P0[...,1])
        d=d-lip*.055-lip*.03*np.sin(th*17+2*np.sin(th*3)); d=smax(d,-cv,.05)
        fold=np.abs(noise(P*np.array([1,.45,1]),5.5)); rd=np.abs(noise(P*np.array([1.6,.6,1.6])+2.2,4)); return d+.09*fbm(P0,2.1)-.1*np.clip(.16-fold,0,1)-.08*np.clip(.12-rd,0,1)+.02*fbm(P0,11)
    v,t=mesh(torso,(-1.4,-.02,-1.25),(1.45,3.2,.95),.02); cv=ell(v,CAV,CR); n1=fbm(v,2.2); n2=np.abs(noise(v,7)); skin=np.tile(C('#8d7a68'),(len(v),1))
    skin=mixc(skin,np.tile(C('#6f5a62'),(len(v),1)),ss(.0,.45,n1)); skin=mixc(skin,np.tile(C('#a9967c'),(len(v),1)),ss(.05,.5,-n1)*.8); skin=mixc(skin,np.tile(C('#6a2a26'),(len(v),1)),ss(.045,.0,n2)*.75); skin=mixc(skin,np.tile(C('#93342a'),(len(v),1)),ss(.2,.02,cv)*.95); skin=mixc(skin,np.tile(C('#3a0706'),(len(v),1)),ss(.0,-.02,-(.62-v[:,2])+.25)*(cv<.03)); skin=mixc(skin,np.tile(C('#2a2420'),(len(v),1)),ss(.5,.0,v[:,1])*.7)
    parts['torso']=(v,t,skin,None,None,2300)
    def leg(a,b,c,r1,r2):
        def f(P):
            d=np.linalg.norm(P-np.array(a),axis=-1)-r1*1.12; d=smin(d,cap(P,a,b,r1,r2),.06); d=smin(d,cap(P,b,c,r2*.95,r2*.8),.05); d=smin(d,ell(P,np.array(b)+[0,.02,.05],(r2*1.15,)*3),.05); d=smin(d,ell(P,(c[0],.06,c[2]+.1),(r2*1.3,.09,r2*1.9)),.05)
            for k in range(3): d=smin(d,ell(P,(c[0]+(k-1)*r2*.8,.04,c[2]+.12+r2*1.7),(r2*.36,.045,r2*.7)),.025)
            return d+.05*fbm(P,3.4)-.08*np.clip(.15-np.abs(noise(P*np.array([1.5,.5,1.5]),6)),0,1)
        return f
    for nm,a,b,c,r1,r2 in [('kakiL',(-.42,.86,-.08),(-.58,.44,.16),(-.54,.06,.0),.25,.13),('kakiR',(.46,.86,-.08),(.62,.46,.14),(.56,.06,-.02),.27,.14),('kakiB',(.04,.88,-.36),(.14,.44,-.62),(.06,.06,-.72),.23,.12)]:
        q=np.array([a,b,c]); v,t=mesh(leg(a,b,c,r1,r2),q.min(0)-[.42,.09,.42],q.max(0)+[.42,.42,.5],.018); k=np.tile(C('#8d7a68'),(len(v),1)); k=mixc(k,np.tile(C('#6f5a62'),(len(v),1)),ss(0,.45,fbm(v,2.2))); k=mixc(k,np.tile(C('#6a2a26'),(len(v),1)),ss(.045,0,np.abs(noise(v,8)))*.8); k=mixc(k,np.tile(C('#2a2420'),(len(v),1)),ss(.5,.0,v[:,1])*.75); parts[nm]=(v,t,k,None,None,360)
    def arm(sh,el,wr,hf,r):
        def f(P):
            d=cap(P,sh,el,r*.9,r*.5); d=smin(d,cap(P,el,wr,r*.62,r*.42),.07); d=smin(d,cap(P,el,np.array(el)+[.16*np.sign(sh[0]),.2,-.1],r*.62,.03),.09); m=(np.array(sh)+np.array(el))/2; d=smin(d,ell(P,m+[0,.1,.03],(r*1.15,r*.8,r)),.1); d=smin(d,ell(P,hf,(r*1.15,r*.75,r*1.3)),.1)
            for k in range(4): a0=np.array((hf[0]+(k-1.5)*r*.62,.17,hf[2]+r*.7)); a1=np.array((hf[0]+(k-1.5)*r*1.0,.2-.02*k,hf[2]+r*1.7)); d=smin(d,cap(P,a0,a1,r*.3,r*.2),.03); d=smin(d,cap(P,a1,a1+[(k-1.5)*.03,-.17,.16],r*.2,.012),.02)
            return d+.05*fbm(P,3.4)-.09*np.clip(.15-np.abs(noise(P*np.array([1.5,.5,1.5]),6)),0,1)+.012*fbm(P,13)
        return f
    for nm,sh,el,wr,hf,r in [('armR',(.82,2.08,-.05),(1.62,1.5,.12),(1.72,.36,.42),(1.74,.14,.5),.3),('armL',(-.86,1.9,-.05),(-1.5,1.62,.3),(-1.42,.34,.72),(-1.42,.13,.8),.25)]:
        a=np.array([sh,el,wr,hf]); v,t=mesh(arm(sh,el,wr,hf,r),a.min(0)-[.5,.25,.5],a.max(0)+[.5,.6,.85],.018); n1=fbm(v,2.2); k=np.tile(C('#8d7a68'),(len(v),1)); k=mixc(k,np.tile(C('#6f5a62'),(len(v),1)),ss(0,.45,n1)); k=mixc(k,np.tile(C('#6a2a26'),(len(v),1)),ss(.045,0,np.abs(noise(v,8)))*.8); k=mixc(k,np.tile(C('#4a2420'),(len(v),1)),ss(.75,.05,v[:,1])*.9); parts[nm]=(v,t,k,None,None,640)
    H0=np.array((.42,2.16,1.0))
    def head(P):
        d=cap(P,(-.3,2.62,-.05),(-.12,2.86,.42),.2,.13); d=smin(d,cap(P,(-.12,2.86,.42),(.3,2.72,.82),.13,.095),.08); d=smin(d,cap(P,(.3,2.72,.82),H0+[0,.2,-.02],.1,.085),.06); d=smin(d,ell(P,H0+[0,.1,0],(.2,.23,.22)),.06); d=smin(d,ell(P,H0+[.02,-.13,.05],(.13,.2,.14)),.05)
        for i in range(6): q=i/5; c=np.array((-.3,2.75,-.02))*(1-q)+np.array((.2,2.86,.72))*q; d=smin(d,ell(P,c+[0,.1-.12*abs(q-.45),-.02],(.05,.07,.05)),.05)
        for s in (-1,1): d=smax(d,-ell(P,H0+[s*.085,.09,.2],(.055,.07,.09)),.02)
        d=smax(d,-ell(P,H0+[.02,-.16,.18],(.075,.16,.13)),.02); return d+.018*fbm(P,7)-.012*(.25-np.abs(noise(P,16)))
    v,t=mesh(head,(-.65,1.75,-.4),(.8,3.25,1.4),.013); k=np.tile(C('#a59582'),(len(v),1)); k=mixc(k,np.tile(C('#6f5a62'),(len(v),1)),ss(0,.4,fbm(v,5))); q=np.minimum.reduce([ell(v,H0+[s*.085,.09,.2],(.055,.07,.09)) for s in (-1,1)]+[ell(v,H0+[.02,-.16,.18],(.075,.16,.13))]); k=mixc(k,np.tile(C('#5b1713'),(len(v),1)),ss(.05,.01,q)); k=mixc(k,np.tile(C('#050202'),(len(v),1)),ss(.012,.0,q)); parts['kepala']=(v,t,k,None,None,620)
    for nm,s in (('ribL',-1),('ribR',1)):
        sp=[]
        for i in range(8):
            q=(i+.5)/8*2-1; y=CAV[1]+q*CR[1]*.9; x=s*CR[0]*math.sqrt(max(.05,1-(q*.9)**2))*1.02; L=(.34+.12*math.cos(q*1.5))*(1+.22*math.sin(i*2.7+s)); sp.append(((x*1.12,y,.4+.05*math.cos(q)),(-s*.45,-.12*q+.1*math.sin(i*1.9),.85),(-s,0,-.1),L,.043,.75))
        hornpart(nm,sp)
    sp=[((.42+.02+.055*math.cos(a),2.16-.15+.12*math.sin(a),1.17),(-math.cos(a)*.5,-math.sin(a)*.5,.6),(-math.cos(a),-math.sin(a),0),.07,.013,.3) for a in np.arange(12)/12*2*math.pi]; hornpart('gigi',sp)
    iron=[box((-.75,2.75,-.5),(.1,1.25,.12),rot(-.5,.2,.55)),box((.35,2.75,-.55),(.09,1.05,.1),rot(-.65,0,-.35)),box((-.1,2.2,-.95),(.24,.14,1.0),rot(.55,.3,.1)),box((1.0,2.45,-.2),(.05,.6,.05),rot(-.2,0,-.5)),box((-1.02,2.2,-.2),(.05,.55,.05),rot(.1,0,.6))]; v,t=cat(iron); parts['besi']=(v,t,np.repeat([C('#6d3a20'),C('#5a4334'),C('#4e3826'),C('#6d3a20'),C('#6d3a20')],8,0),v,t,0)
elif which=='tangan':
    # Tangan kanan, telapak ke bawah: jari ke -Z, jempol di -X, pergelangan di titik nol. Panjang ruas mengikuti data rontgen tangan dewasa.
    RK=json.load(open('rangka.json')); nrm=lambda a: np.array(a,float)/np.linalg.norm(a)
    CH=[]
    for q,sp,L in zip(RK['mcp'],RK['splay'],RK['L']):
        a=math.radians(sp); d=np.array((math.sin(a),-.045,-math.cos(a))); d/=np.linalg.norm(d); P0=[np.array(q)]; 
        for l in L: P0.append(P0[-1]+d*l)
        CH.append((P0,d,nrm(np.array((0,1,0))-d*d[1])))
    td=nrm(RK['tdir']); TP=[np.array(RK['cmc'])]
    for l in RK['tL']: TP.append(TP[-1]+td*l)
    tu=nrm(np.array(RK['tup'])-td*(np.array(RK['tup'])@td))
    RAD=[(.0108,.0101,.0092,.0079),(.0111,.0104,.0094,.0081),(.0106,.0099,.0090,.0078),(.0095,.0088,.0081,.0070)]; TR=(.0150,.0128,.0118,.0088)
    WR=[(-.0150,.0005,-.004),(-.0045,.0025,-.004),(.0070,.0015,-.004),(.0170,-.0015,-.004)]
    def oval(P,a,b,ra,rb,up,fl):       # kapsul pipih: tebal lebih kecil daripada lebar
        a,b=np.array(a),np.array(b); d=b-a; t=np.clip(((P-a)@d)/(d@d),0,1); q=P-a-t[...,None]*d; h=q@up; q=q+up*(h/fl-h)[...,None]; return (np.linalg.norm(q,axis=-1)-(ra+(rb-ra)*t))*fl
    def finger(P,Pt,R,up,k0=1.):
        d=nrm(Pt[3]-Pt[0]); q=oval(P,Pt[0],Pt[1],R[0],R[1]*.97,up,.96); q=smin(q,oval(P,Pt[1],Pt[2],R[1]*.97,R[2],up,.95),.0035); q=smin(q,oval(P,Pt[2],Pt[3]-d*R[3]*.85,R[2],R[3],up,.88),.003)
        for J,r,e in ((Pt[1],R[1],1.),(Pt[2],R[2],.8)):
            q=smin(q,ell(P,J+up*r*.20,(r*.95,r*.86,r*1.05)),.003)                      # buku jari
            for o in (-1.5,0,1.5): q=q+.00055*np.exp(-(((P-J)@d-o*.0021)/.0007)**2)*np.clip(((P-J)@up)/r,0,1)*e      # kerut di atas sendi
            q=q+.0011*np.exp(-(((P-J)@d)/.0013)**2)*np.clip(-((P-J)@up)/r,0,1)          # lipatan di sisi dalam
        for A,B,r in ((Pt[0],Pt[1],R[0]),(Pt[1],Pt[2],R[1]),(Pt[2],Pt[3],R[3]*1.18)): c=A*.44+B*.56; q=smin(q,ell(P,c-up*r*.32,(r*.94,r*.84,np.linalg.norm(B-A)*.40)),.004)   # bantalan daging
        n=Pt[3]-d*R[3]*1.05+up*R[3]*.62; Xx=np.cross(up,d); L=np.stack([(P-n)@Xx,(P-n)@up,(P-n)@d],-1); nail=ell(L,(0,0,0),(R[3]*.74,.0016,R[3]*1.02)); q=smin(q,nail,.0008); q=smax(q,-(np.abs(nail-.0009)-.0004)-(L[...,1]<-.0005)*1.,.0006) if k0 else q
        return q
    NAILS=[]
    for (Pt,d,up),R in zip(CH,RAD): NAILS.append((Pt[3]-d*R[3]*1.05+up*R[3]*.62,np.cross(up,d),up,d,R[3]))
    NAILS.append((TP[3]-td*TR[3]*1.05+tu*TR[3]*.62,np.cross(tu,td),tu,td,TR[3]))
    GX=.52      # sarung tangan tanpa jari: menutup sampai sekitar setengah ruas pertama
    def along(P,A,B): d=B-A; return ((P-A)@d)/(d@d)
    def hand(P):
        m=np.full(P.shape[:-1],9.)
        for (Pt,d,up),w,r in zip(CH,WR,((.0125,.0118),(.0130,.0122),(.0122,.0116),(.0112,.0106))): m=smin(m,oval(P,w,Pt[0]+np.array((0,-.0025,.003)),r[0],r[1],np.array((0,1.,0)),1.),.010)
        m=smin(m,ell(P,(-.0215,-.0135,-.040),(.0165,.0125,.029)),.010); m=smin(m,ell(P,(.0235,-.0125,-.038),(.0125,.0115,.031)),.010); m=smin(m,ell(P,(.002,-.0125,-.078),(.036,.0085,.0125)),.008)
        m=smax(m,-ell(P,(.002,-.0330,-.052),(.014,.0165,.024)),.008)
        for (Pt,d,up),r in zip(CH,(.0098,.0104,.0096,.0086)): m=smin(m,ell(P,Pt[0]+np.array((0,.0052,.0015)),(r*.86,r*.70,r*1.0)),.0045)      # kepala tulang telapak
        for (Pt,d,up),w in zip(CH,WR): m=smin(m,cap(P,np.array(w)+[0,.0125,-.012],Pt[0]+np.array((0,.0118,.010)),.0014,.0017),.0045)            # urat
        m=smin(m,np.where(P[...,2]>-.03,(np.sqrt((P[...,0]/.0290)**2+((P[...,1]-.0005)/.0205)**2)-1)*.0205,9.)+np.clip(P[...,2]-.055,0,1)*3,.012); m=np.maximum(m,P[...,2]-.056)
        th=finger(P,TP,TR,tu); m=smin(m,th,.009); web=cap(P,TP[1]*.62+TP[0]*.38,CH[0][0][0]*.62+np.array((-.012,-.006,-.050))*.38,.0085,.0065); m=smin(m,web,.012)
        fs=[finger(P,Pt,R,up) for (Pt,d,up),R in zip(CH,RAD)]; f=fs[0]
        for q in fs[1:]: f=np.minimum(f,q)
        d=smin(m,f,.0055)
        # sarung tangan sedikit lebih tebal, dengan kelim
        g=np.full(P.shape[:-1],1.); lab=np.argmin(np.stack(fs+[th],-1),-1)
        for i,((Pt,_,_),q) in enumerate(zip(CH,fs)): g=np.where((lab==i)&(q<.012),along(P,Pt[0],Pt[1]),g)
        g=np.where((lab==4)&(th<.012)&(P[...,0]<-.026),along(P,TP[1],TP[2]),g); isf=np.where((lab<4)&(P[...,2]>-.062),0.,1.); g=np.where(isf*(np.minimum(f,th)<.012)>0,g,0.)
        d=d-.0013*ss(GX+.03,GX-.03,g)-.0011*np.exp(-((g-GX+.05)/.045)**2)-.0016*np.exp(-((P[...,2]-.028)/.0022)**2)
        return d+.0006*fbm(P,70)
    v,t=mesh(hand,(-.108,-.042,-.200),(.075,.036,.060),.00165); fs=np.stack([finger(v,Pt,R,up,0) for (Pt,d,up),R in zip(CH,RAD)]+[finger(v,TP,TR,tu,0)],-1); lab=np.argmin(fs,-1); near=fs.min(-1)
    g=np.zeros(len(v)); s_=np.zeros(len(v))
    for i,Pt in enumerate([c[0] for c in CH]): w=(lab==i)&(v[:,2]<-.062); g[w]=along(v[w],Pt[0],Pt[1])
    w=(lab==4)&(near<.004)&(v[:,0]<-.026); g[w]=along(v[w],TP[1],TP[2]); skin=(g>GX)
    k=np.tile(C('#a5734f'),(len(v),1)); k=mixc(k,np.tile(C('#8a5238'),(len(v),1)),ss(0,.4,fbm(v,45))*.7); k=mixc(k,np.tile(C('#c08e6a'),(len(v),1)),ss(.1,.45,-fbm(v,30))*.5); k=mixc(k,np.tile(C('#1c1613'),(len(v),1)),ss(.12,.42,fbm(v+3,36))*.55)
    for (Pt,d,up),R in list(zip(CH,RAD))+[((TP,td,tu),TR)]:
        for J,r in ((Pt[1],R[1]),(Pt[2],R[2])): k=mixc(k,np.tile(C('#8f4a38'),(len(v),1)),np.exp(-(np.linalg.norm(v-J-up*r,axis=1)/.0075)**2)*.65)
        w=np.exp(-(np.linalg.norm(v-Pt[3],axis=1)/.010)**2); k=mixc(k,np.tile(C('#a8604a'),(len(v),1)),w*.45)
    for n,X,Y,Z,r in NAILS:
        L=np.stack([(v-n)@X,(v-n)@Y,(v-n)@Z],-1); e=np.sqrt((L[:,0]/(r*.74))**2+(L[:,2]/(r*1.02))**2); up_=L[:,1]>-.0012; near_n=np.abs(L[:,1])<.005; k=mixc(k,np.tile(C('#4a2a20'),(len(v),1)),ss(1.28,1.05,e)*up_*near_n*.8); k=mixc(k,np.tile(C('#cfa58c'),(len(v),1)),ss(1.04,.9,e)*up_*near_n); k=mixc(k,np.tile(C('#2a1f18'),(len(v),1)),ss(.80,.98,L[:,2]/(r*1.02))*(e<1.05)*up_*near_n*.7)
    lt=np.tile(C('#5d4129'),(len(v),1)); lt=mixc(lt,np.tile(C('#33241a'),(len(v),1)),ss(0,.4,fbm(v,34))); lt=mixc(lt,np.tile(C('#8a6844'),(len(v),1)),ss(.0075,.0125,v[:,1])*ss(.15,-.1,fbm(v,60))*.6); lt=mixc(lt,np.tile(C('#17120f'),(len(v),1)),ss(-.012,-.02,v[:,1])*.6); lt=mixc(lt,np.tile(C('#1b1410'),(len(v),1)),np.exp(-((g-GX+.05)/.05)**2)*.75); lt=mixc(lt,np.tile(C('#241a14'),(len(v),1)),(np.abs(v[:,2]-.028)<.0035)*.9)
    k=np.where(skin[:,None],k,lt); parts['tanganR']=(v,t,k,None,None,2100)
    def ln_(P):
        z=np.clip(P[...,2],0,1); R=.044+.034*z**.8; th=np.arctan2(P[...,1],P[...,0]); d=np.hypot(P[...,0],P[...,1])-R-.0045*np.sin(z*46+2.2*np.sin(th*2))*(1-z*.6)-.003*np.sin(th*5+z*9); d=smin(np.maximum(d*.9,np.maximum(-P[...,2],P[...,2]-1)),np.hypot(np.hypot(P[...,0],P[...,1])-.046,P[...,2]-.03)-.012,.012); return smax(d,-np.maximum(np.hypot(P[...,0],P[...,1])-.037,P[...,2]-.05),.006)+.003*fbm(P*np.array([1,1,.5]),22)
    v,t=mesh(ln_,(-.11,-.11,-.02),(.11,.11,1.02),.0062); k=np.tile(C('#34424c'),(len(v),1)); k=mixc(k,np.tile(C('#1d2429'),(len(v),1)),ss(0,.4,fbm(v*np.array([1,1,.5]),10))); k=mixc(k,np.tile(C('#5a6a70'),(len(v),1)),ss(.1,.5,-fbm(v,26))*.5); k=mixc(k,np.tile(C('#15120f'),(len(v),1)),ss(.35,.0,v[:,2])*.55); parts['lengan']=(v+np.array([3.,0,0]),t,k,None,None,360)
elif which=='toko':
    HD=np.array((0,.66,.06))
    def pj(P):
        d=ell(P,(0,.12,-.1),(.5,.42,.26)); d=smin(d,ell(P,(0,.36,-.06),(.4,.2,.22)),.1); hood=ell(P,HD,(.215,.27,.24)); hood=smin(hood,ell(P,HD+[.02,.25,-.12],(.09,.12,.15)),.1); d=smin(d,hood,.09); d=smax(d,-ell(P,HD+[0,-.03,.2],(.135,.18,.2)),.03)
        for s in (-1,1):
            d=smin(d,cap(P,(s*.4,.36,-.08),(s*.5,.09,.14),.13,.12),.07); d=smin(d,cap(P,(s*.5,.09,.14),(s*.05,.125,.34),.118,.128),.05)
        th=np.arctan2(P[...,0],P[...,2]+.1); d=d+.022*np.sin(th*13+3*np.sin(P[...,1]*6))*ss(.55,.1,P[...,1])+.03*fbm(P,5)-.05*np.clip(.14-np.abs(noise(P*np.array([1.6,.5,1.6]),8)),0,1); cuff=np.abs(P[...,0]+.012*np.sin(P[...,1]*40))-.008; d=smax(d,-np.maximum(cuff,np.maximum(.27-P[...,2],P[...,1]-.27)),.018); return np.maximum(d,-.25-P[...,1])
    FG=[(-.045,.108,.0150),(-.0155,.122,.0155),(.0145,.113,.0148),(.042,.086,.0128)]
    def hand(sd):
        W=np.array((sd*.3,.052,.36)); an=-sd*.16; ca,sa=math.cos(an),math.sin(an); loc=lambda x,y,z: W+np.array((sd*x*ca+z*sa,y,-sd*x*sa+z*ca)); nails=[]; F=[]
        for i,(x,L,r) in enumerate(FG):
            sp=(i-1.4)*.055; k=loc(x,.012,.098-.006*abs(i-1.2)); a=loc(x+sp*L*.45,.020-.003*i,.098+L*.44); b=loc(x+sp*L*.8,-.006,.098+L*.77); c=loc(x+sp*L,-.036,.098+L*.97); F.append((k,a,b,c,r)); nails.append((b*.22+c*.78+np.array((0,r*.62,.003)),r))
        T=[loc(-.052,-.006,.03),loc(-.088,-.004,.072),loc(-.094,-.018,.108),loc(-.086,-.034,.136)]; nails.append((T[2]*.3+T[3]*.7+np.array((0,.0105,0)),.0155))
        def f(P):
            d=cap(P,loc(0,.004,-.045),loc(0,.006,0),.036,.036); pm_=ell(P,loc(0,-.004,.056),(.062,.026,.066)); d=smin(d,pm_,.03); fd=np.full(P.shape[:-1],9.)
            for k,a,b,c,r in F:
                q=cap(P,loc(0,0,.03)*.25+k*.75,k,r*.8,r*1.12); q=smin(q,cap(P,k,a,r*1.05,r*.9),.006); q=smin(q,cap(P,a,b,r*.92,r*.82),.005); q=smin(q,cap(P,b,c,r*.82,r*.66),.005)
                for J,e in ((k,1.22),(a,1.08),(b,.93)): q=smin(q,np.linalg.norm(P-J-np.array((0,.0015,0)),axis=-1)-r*e*.93,.004)
                fd=np.minimum(fd,q)
            d=smin(d,fd,.012); th=smin(cap(P,T[0],T[1],.021,.0165),cap(P,T[1],T[2],.0165,.0145),.006); th=smin(th,cap(P,T[2],T[3],.0145,.0095),.005); d=smin(d,th,.016)
            for i,(x,L,r) in enumerate(FG): d=smin(d,cap(P,loc(x*.5,.021,.01),loc(x,.026,.09),.0035,.004),.007)   # urat
            for n,r in nails: d=smin(d,ell(P,n,(r*.62,.0032,r*.95)),.0015)
            return d+.0016*fbm(P,60)
        c=loc(0,0,.06); v,t=mesh(f,(c[0]-.15,-.02,.2),(c[0]+.15,.13,.63),.0036); k=np.tile(C('#b08a72'),(len(v),1)); k=mixc(k,np.tile(C('#8a5f52'),(len(v),1)),ss(0,.4,fbm(v,24))); k=mixc(k,np.tile(C('#6d5a62'),(len(v),1)),ss(.0,.4,-fbm(v,17))*.5)
        for q in F:
            for J in q[1:3]: k=mixc(k,np.tile(C('#96564a'),(len(v),1)),np.exp(-(np.linalg.norm(v-J,axis=1)/.011)**2)*.7)
        for n,r in nails: e=np.linalg.norm((v-n)/np.array((r*.72,.006,r*1.05)),axis=1); k=mixc(k,np.tile(C('#5e4038'),(len(v),1)),ss(1.35,1.1,e)*.8); k=mixc(k,np.tile(C('#bfa084'),(len(v),1)),ss(1.05,.9,e))
        return v,t,k
    v,t=mesh(pj,(-.75,-.27,-.42),(.75,1.12,.62),.011); fc=ell(v,HD+[0,-.03,.2],(.135,.18,.2)); k=np.tile(C('#3d4a45'),(len(v),1)); k=mixc(k,np.tile(C('#5b5138'),(len(v),1)),ss(0,.4,fbm(v,4))); k=mixc(k,np.tile(C('#1d2422'),(len(v),1)),ss(0,.4,-fbm(v,9))); k=mixc(k,np.tile(C('#020202'),(len(v),1)),ss(.02,.0,fc)*(v[:,2]<HD[2]+.2)); parts['penjual']=(v,t,k,None,None,1100)
    pass
    E=cat([(np.array(o[0]),o[1]) for o in [horn((s*.052,.655,.105),(0,0,1),(1,0,0),.022,.016,0,3,6) for s in (-1,1)]]); parts['mata']=(E[0],E[1],np.tile(C('#f4e7b0'),(len(E[0]),1)),E[0],E[1],0)
    def kr(P):
        r=np.hypot(P[...,0],P[...,2]*1.12); th=np.arctan2(P[...,2],P[...,0]); y=P[...,1]; R=.17*(1-.28*np.clip((y-.14)/.16,0,1)**2)+.018*np.sin(th*5+1); d=np.maximum(r-R,np.maximum(-y,y-.29))*.8; d=smin(d,np.hypot(r-.128,y-.29)-.026,.02); d=smax(d,-(np.hypot(r,(y-.33)*1.3)-.112),.012); return d+.016*fbm(P,9)-.03*np.clip(.13-np.abs(noise(P*np.array([1,.6,1]),13)),0,1)
    v,t=mesh(kr,(-.24,-.03,-.24),(.24,.36,.24),.006); k=np.tile(C('#93754a'),(len(v),1)); k=mixc(k,np.tile(C('#4a3420'),(len(v),1)),ss(0,.4,fbm(v,12))); k=mixc(k,np.tile(C('#5a2018'),(len(v),1)),(np.abs(v[:,1]-.15)<.022)*.85); k=mixc(k,np.tile(C('#17130f'),(len(v),1)),ss(.12,.09,np.hypot(v[:,0],v[:,2]))*(v[:,1]>.12)); parts['karung']=(v+np.array([3.,0,0]),t,k,None,None,420)
elif which=='jubah':
    # bagian bawah penjual: jubah panjang sampai lantai (permintaan pemilik), tepinya terlipat di tanah. Disambung di bawah 'penjual' (toko); lantai di y = -.84.
    def rok(P):
        x,y,z=P[...,0],P[...,1],P[...,2]+.09; th=np.arctan2(x,z); u=np.clip((.06-y)/.90,0,1); jt=ss(-.70,-.84,y); a=.440+.035*u+.075*u**3+.045*jt; b=.232+.045*u+.055*u**3+.040*jt
        lip=(.006+.026*ss(.0,.75,u))*np.sin(th*9+1.6*np.sin(y*3.2)+1.2*np.sin(th*2+.6))+.012*u*np.sin(th*19+2*np.sin(y*4)); r=np.sqrt((x/a)**2+(z/b)**2); d=(r-1)*np.minimum(a,b)*.9-lip+.012*fbm(P,5)-.016*jt*np.sin(th*7+y*40)
        return smax(np.maximum(d,-.842-y),y-.05,.06)
    v,t=mesh(rok,(-.70,-.86,-.56),(.70,.08,.42),.0105); y=v[:,1]; k=np.tile(C('#3d4a45'),(len(v),1)); k=mixc(k,np.tile(C('#5b5138'),(len(v),1)),ss(0,.4,fbm(v,4))); k=mixc(k,np.tile(C('#1d2422'),(len(v),1)),ss(0,.4,-fbm(v,9))); k=mixc(k,np.tile(C('#4a3b28'),(len(v),1)),ss(-.52,-.82,y+.10*fbm(v,6))*.75); parts['rok']=(v,t,k,None,None,1500)
elif which=='darat':
    # Monster darat: kurus, tungkai panjang, rusuk dan punggung menonjol. 'tubuh' satu kulit utuh dalam pose bentang (lihat TULANG_M di game). Kepala dan rahang berengsel di titik nol.
    from numpy import sin,cos,pi
    SH,EL,WR=np.array((.225,1.640,-.040)),np.array((.545,1.180,-.055)),np.array((.760,.620,-.020)); HP,KN,AN=np.array((.095,1.030,-.005)),np.array((.150,.560,.040)),np.array((.165,.095,-.050)); HD=lambda a: np.array(a,float)/np.linalg.norm(a)
    fd=HD(WR-EL); FING=[]
    for q,(sp,L) in enumerate([(-.42,.27),(-.16,.33),(.10,.32),(.36,.27)]):       # empat jari panjang bercakar
        side=np.array((.30,.10,.95)); side=HD(side-fd*(side@fd)); d=HD(fd+side*sp); a=WR+fd*.095+side*sp*.105; b=a+d*L*.40; c=b+HD(d+np.array((-.10,-.05,0)))*L*.34; e=c+HD(d+np.array((-.32,-.12,0)))*L*.36; FING.append((a,b,c,e))
    th0=WR+fd*.035+np.array((-.01,0,.045)); FING.append((th0,th0+np.array((-.015,-.055,.060)),th0+np.array((-.03,-.125,.085)),th0+np.array((-.06,-.190,.085))))
    def dkulit(v,darah=0):
        k=np.tile(C('#8b6654'),(len(v),1)); k=mixc(k,np.tile(C('#46302f'),(len(v),1)),ss(-.05,.42,fbm(v,5))*.9); k=mixc(k,np.tile(C('#b08a6e'),(len(v),1)),ss(.10,.5,-fbm(v,6))*.65); k=mixc(k,np.tile(C('#5a1a16'),(len(v),1)),ss(.045,0,np.abs(noise(v,13)))*.75); return mixc(k,np.tile(C('#6d120e'),(len(v),1)),np.clip(darah,0,1)*np.ones(len(v)))
    def tubuh(P):
        W=.014*np.stack([noise(P+k,4) for k in (1.3,4.1,8.7)],-1)*2; P0=P; P=P+W; X=P.copy(); X[...,0]=np.abs(P[...,0])
        d=ell(P,(0,1.045,-.015),(.120,.085,.085)); d=smin(d,cap(P,(0,1.09,-.01),(0,1.32,-.005),.066,.080),.05); d=smin(d,ell(P,(0,1.500,-.030),(.150,.200,.115)),.06); d=smin(d,cap(X,(.105,1.075,.035),(.075,1.030,.060),.026,.022),.03)
        for i in range(8):                                   # rusuk melingkar dari punggung ke dada
            y=1.650-i*.043; w=.150*math.sqrt(max(.05,1-((y-.030-1.5)/.215)**2)); u_=.115*math.sqrt(max(.05,1-((y-.072-1.5)/.215)**2)); d=smin(d,cap(X,(.030,y,-.135),(w*1.0,y-.030,-.050),.0150,.0160),.016); d=smin(d,cap(X,(w*1.0,y-.030,-.050),(.045+.006*i,y-.072,-.030+u_*.93),.0160,.0135),.016)
        d=smax(d,-ell(P,(0,1.235,.110),(.085,.090,.060)),.05)
        d=smin(d,cap(X,(.015,1.665,.055),(.215,1.668,-.030),.017,.020),.020); d=smin(d,ell(X,SH,(.052,.055,.052)),.035); d=smin(d,cap(X,(.115,1.62,-.125),(.150,1.46,-.135),.030,.018),.03)
        for i in range(17): q=i/16; y=1.03+q*.70; z=-.106-.044*math.sin(max(0,(q-.12))*3.3)+.02*max(0,q-.86)*5; d=smin(d,ell(P,(0,y,z),(.017,.017,.030)),.016)
        d=smin(d,cap(P,(0,1.65,-.060),(0,1.790,-.055),.050,.040),.035); d=smin(d,cap(X,(.030,1.69,.020),(.036,1.790,-.020),.012,.011),.016)
        d=smin(d,cap(X,SH,EL,.042,.027),.022); d=smin(d,ell(X,SH*.62+EL*.38,(.040,.075,.040)),.03); d=smin(d,np.linalg.norm(X-EL,axis=-1)-.036,.018); d=smin(d,cap(X,EL,EL+np.array((.015,.030,-.055)),.022,.006),.014); d=smin(d,cap(X,EL,WR,.031,.020),.016); d=smin(d,ell(X,EL*.74+WR*.26,(.036,.085,.036)),.026); d=smin(d,np.linalg.norm(X-WR,axis=-1)-.026,.014)
        d=smin(d,cap(X,WR,WR+fd*.095,.027,.031),.016)
        for a,b,c,e in FING: d=smin(d,cap(X,a,b,.0155,.0130),.010); d=smin(d,np.linalg.norm(X-b,axis=-1)-.0165,.006); d=smin(d,cap(X,b,c,.0130,.0115),.006); d=smin(d,np.linalg.norm(X-c,axis=-1)-.0145,.006); d=smin(d,cap(X,c,e,.0120,.0045),.005)
        d=smin(d,cap(X,HP,KN,.068,.038),.035); d=smin(d,ell(X,HP*.66+KN*.34+np.array((.006,0,.008)),(.056,.140,.062)),.035); d=smin(d,ell(X,KN+np.array((0,.004,.012)),(.041,.050,.043)),.02); d=smin(d,cap(X,KN,AN,.034,.022),.018); d=smin(d,ell(X,KN*.68+AN*.32+np.array((0,0,-.022)),(.032,.105,.034)),.026); d=smin(d,np.linalg.norm(X-AN,axis=-1)-.030,.014)
        d=smin(d,cap(X,AN+np.array((0,-.02,-.045)),AN+np.array((.004,-.058,.080)),.026,.024),.02)
        for q in range(4): o=AN+np.array(((q-1.5)*.023,-.062,.085)); t1=o+np.array(((q-1.5)*.020,.010,.065)); t2=t1+np.array(((q-1.5)*.010,-.028,.060)); d=smin(d,cap(X,o,t1,.0165,.0130),.012); d=smin(d,cap(X,t1,t2,.0125,.0045),.006)
        return d+.011*fbm(P0,9)-.013*np.clip(.13-np.abs(noise(P0*np.array([1.5,.5,1.5]),14)),0,1)
    v,t=mesh(tubuh,(-1.02,-.01,-.30),(1.02,1.90,.27),.0088); X=np.abs(v[:,0]); uj=ss(.62,.30,v[:,1])*(X>.62)+ss(.12,.02,v[:,1])*(X<.4)*.7; k=dkulit(v,uj*.85+ss(.1,.4,fbm(v+2,4))*ss(1.35,1.6,v[:,1])*(v[:,2]>-.02)*.55); k=mixc(k,np.tile(C('#1b1213'),(len(v),1)),ss(.40,.20,v[:,1])*(X>.62)*.8+ss(.06,.0,v[:,1])*(X<.4)*.8); k=mixc(k,np.tile(C('#241a1c'),(len(v),1)),ss(-.06,-.15,v[:,2])*ss(1.0,1.2,v[:,1])*(X<.2)*.55)
    pg=ss(1.10+.0,1.055,v[:,1]+.03*noise(v,18))*ss(.60,.68,v[:,1]+.06*noise(v+3,14))*(X<.32); k=mixc(k,np.tile(C('#2b2a2e'),(len(v),1)),pg*.94); k=mixc(k,np.tile(C('#121214'),(len(v),1)),pg*ss(0,.4,fbm(v,12))*.7); parts['tubuh']=(v,t,k,None,None,6000)
    def kepala(P):
        W=.014*np.stack([noise(P+k,5) for k in (2.3,5.1,9.7)],-1)*2; P0=P; P=P+W; X=P.copy(); X[...,0]=np.abs(P[...,0]); d=ell(P,(0,.135,.030),(.112,.115,.175)); d=smin(d,ell(P,(0,.165,-.110),(.085,.090,.150)),.07); d=smin(d,ell(P,(0,.075,.165),(.095,.075,.155)),.05); d=smin(d,ell(P,(0,.02,-.035),(.070,.075,.075)),.05); d=smin(d,ell(X,(.092,.060,.075),(.036,.030,.100)),.03)
        d=smax(d,-ell(P,(0,-.040,.155),(.100,.088,.225)),.018); d=smax(d,-ell(X,(.055,.140,.175),(.030,.020,.045)),.018); d=smax(d,-ell(X,(.016,.115,.300),(.007,.016,.030)),.006)
        for i in range(9): z=.18-i*.045; d=smin(d,ell(P,(0,.232-.0016*(i-3)**2,z),(.012,.016,.018)),.016)
        for i in range(5): d=smin(d,cap(X,(.040,.21-.008*i,.12-i*.06),(.104,.085,.10-i*.045),.006,.004),.012)
        gum=np.exp(-((P0[...,1]-.030)/.013)**2)*(P[...,2]>.0); return d+.010*fbm(P0,11)-.006*np.abs(np.sin(np.arctan2(P0[...,0],P0[...,2]-.05)*21))*gum
    v,t=mesh(kepala,(-.17,-.13,-.30),(.17,.30,.36),.0062); inn=ell(v,(0,-.040,.155),(.108,.096,.234)); X=np.abs(v[:,0]); k=dkulit(v,ss(.070,.018,v[:,1])*.9*ss(-.05,.05,v[:,2])); k=mixc(k,np.tile(C('#4a0709'),(len(v),1)),ss(.006,-.008,inn)*.95); k=mixc(k,np.tile(C('#060203'),(len(v),1)),ss(1.25,.85,np.sqrt(((X-.055)/.030)**2+((v[:,1]-.140)/.022)**2))*(v[:,2]>.12)); parts['kepala']=(v,t,k,None,None,1200)
    def rahang(P):
        W=.012*np.stack([noise(P+k,5) for k in (3.3,6.1,1.7)],-1)*2; P0=P; P=P+W; X=P.copy(); X[...,0]=np.abs(P[...,0]); d=ell(P,(0,-.058,.135),(.098,.052,.190)); d=smin(d,cap(X,(.080,.020,-.030),(.084,-.045,.05),.024,.028),.03); d=smin(d,ell(P,(0,-.085,.235),(.050,.040,.070)),.04); d=smax(d,-ell(P,(0,-.008,.145),(.076,.055,.175)),.014); lid=ell(P,(.006,-.050,.17),(.030,.015,.130)); d=smin(d,lid,.010); return d+.009*fbm(P0,12)
    v,t=mesh(rahang,(-.14,-.16,-.09),(.14,.07,.36),.0058); inn=ell(v,(0,-.008,.145),(.085,.064,.185)); k=dkulit(v,ss(-.085,-.025,v[:,1])*.9); k=mixc(k,np.tile(C('#a8342c'),(len(v),1)),ss(.01,-.006,inn)*.9); k=mixc(k,np.tile(C('#3a0608'),(len(v),1)),ss(.0,-.02,inn)*ss(0,.4,fbm(v,12))*.7); parts['rahang']=(v,t,k,None,None,700)
elif which=='seruduk':
    # Penyeruduk: dua kaki tebal bertumpu di ujung jari, badan condong ke depan, lengannya tinggal puntung. Dahinya lempeng tulang yang tumbuh menutupi mata. Pose rangka: TULANG_S di game. Kepala dan rahang berengsel di titik nol.
    from numpy import sin,cos,pi
    HP,KN,AN,TO=np.array((.165,1.000,-.420)),np.array((.255,.610,-.070)),np.array((.245,.265,-.430)),np.array((.255,.055,-.250))
    def skulit(v,darah=0):
        k=np.tile(C('#74595a'),(len(v),1)); k=mixc(k,np.tile(C('#33262b'),(len(v),1)),ss(-.05,.42,fbm(v,4.5))*.92); k=mixc(k,np.tile(C('#a3897a'),(len(v),1)),ss(.10,.5,-fbm(v,6))*.6); k=mixc(k,np.tile(C('#5a1a16'),(len(v),1)),ss(.04,0,np.abs(noise(v,12)))*.65); return mixc(k,np.tile(C('#6d120e'),(len(v),1)),np.clip(darah,0,1)*np.ones(len(v)))
    def tulang(v):
        k=np.tile(C('#b7a27c'),(len(v),1)); k=mixc(k,np.tile(C('#6e5a3e'),(len(v),1)),ss(-.05,.4,fbm(v,8))*.8); k=mixc(k,np.tile(C('#d6c7a2'),(len(v),1)),ss(.12,.5,-fbm(v+2,7))*.6); return mixc(k,np.tile(C('#1d1310'),(len(v),1)),ss(.030,.004,np.abs(noise(v*np.array([1.4,.8,1.]),10)))*.95)
    def duri(X,P):                                        # duri punggung: ruas tulang yang mencuat dari kulit
        d=np.full(P.shape[:-1],9.)
        for i in range(9): q=i/8; z=.34-q*.80; y=1.475-.02*i-.27*max(0,q-.45)**1.3*2; L=.150*math.sin(.35+q*2.5)+.03; d=np.minimum(d,cap(P,(0,y-.05,z),(0,y+L,z-.05-L*.55),.030,.005))
        return d
    def tubuh(P):
        W=.016*np.stack([noise(P+k,4) for k in (1.3,4.1,8.7)],-1)*2; P0=P; P=P+W; X=P.copy(); X[...,0]=np.abs(P[...,0])
        d=ell(P,(0,1.020,-.420),(.185,.165,.190)); d=smin(d,ell(P,(0,1.085,-.170),(.130,.145,.240)),.08); d=smin(d,ell(P,(0,1.205,.140),(.275,.265,.300)),.09); d=smin(d,ell(P,(0,1.350,.060),(.190,.150,.260)),.08); d=smin(d,cap(P,(0,1.17,.30),(0,1.125,.500),.170,.130),.07)
        for i in range(6): z=.300-i*.090; w=.262-.010*(i-2)**2*.7; d=smin(d,cap(X,(.05,1.43-.02*i,z-.05),(w,1.22,z),.020,.024),.022); d=smin(d,cap(X,(w,1.22,z),(.09,.985+.018*i,z+.045),.024,.017),.020)       # rusuk menekan kulit
        d=smin(d,ell(X,(.265,1.240,.215),(.085,.095,.090)),.05); d=smin(d,cap(X,(.300,1.215,.225),(.375,1.050,.270),.058,.036),.035); d=smin(d,cap(X,(.375,1.050,.270),(.385,.985,.300),.030,.012),.018)       # puntung lengan
        for i in range(4): a=i*1.4; d=smin(d,cap(X,(.380,1.02,.285),(.390+.03*math.sin(a),.90-.02*i,.310+.03*math.cos(a)),.009,.003),.008)
        d=smin(d,duri(X,P),.022)
        d=smin(d,cap(X,HP,KN,.125,.066),.05); d=smin(d,ell(X,HP*.62+KN*.38+np.array((.018,.02,-.02)),(.105,.185,.125)),.05); d=smin(d,ell(X,KN+np.array((0,.006,.018)),(.062,.070,.064)),.03); d=smin(d,cap(X,KN,AN,.060,.034),.03); d=smin(d,ell(X,KN*.66+AN*.34+np.array((0,-.012,-.040)),(.052,.120,.075)),.035); d=smin(d,ell(X,AN+np.array((0,.012,-.022)),(.036,.045,.044)),.02)
        d=smin(d,cap(X,AN,TO,.036,.046),.024)
        for q in range(3): o=TO+np.array(((q-1)*.034,.0,.02)); t1=o+np.array(((q-1)*.042,.004,.105)); t2=t1+np.array(((q-1)*.018,-.030,.095)); d=smin(d,cap(X,o,t1,.032,.026),.018); d=smin(d,cap(X,t1,t2,.024,.007),.010)
        d=smin(d,cap(X,TO+np.array((0,.01,-.02)),TO+np.array((0,-.030,-.110)),.022,.007),.016)
        return d+.012*fbm(P0,8)-.015*np.clip(.13-np.abs(noise(P0*np.array([1.4,.6,1.2]),13)),0,1)
    v,t=mesh(tubuh,(-.52,-.02,-.72),(.52,1.72,.68),.0100); X=np.abs(v[:,0]); V2=v.copy(); V2[:,0]=X; pt=np.linalg.norm(V2-np.array((.385,.98,.30)),axis=1); k=skulit(v,ss(.16,.05,pt)*.95+ss(.10,.02,v[:,1])*.7+ss(.1,.4,fbm(v+2,4))*ss(.25,.5,v[:,2])*.6); k=mixc(k,np.tile(C('#1b1213'),(len(v),1)),ss(.12,.03,v[:,1])*.75); db=duri(V2,v); k=mixc(k,tulang(v),ss(.020,.004,db)*ss(1.40,1.50,v[:,1]+.25*ss(.0,-.45,v[:,2]))); parts['tubuh']=(v,t,k,None,None,5600)
    # Lempeng dahi: tengkorak-tengkorak korban yang menyatu jadi satu palu tulang. Tiap tengkorak: pusat, putaran, ukuran
    TK=[((-.098,.275,.150),(-.25,-.38,.22),1.02),((.104,.215,.175),(-.10,.36,-.16),1.08),((-.050,.085,.215),(.10,-.12,.06),1.0),((.030,.385,.040),(-.75,.10,-.12),.95),((.205,.075,.090),(.05,.95,-.10),.84),((-.215,.110,.075),(.05,-1.0,.12),.88)]
    def lokal(P,q): c,r,sc=q; return ((P-np.array(c))@rot(*r))/sc
    def muka(P):                                          # lubang mata, hidung, dan sela gigi tiap tengkorak
        d=np.full(P.shape[:-1],9.)
        for q in TK:
            L=lokal(P,q); A=L.copy(); A[...,0]=np.abs(L[...,0]); e=ell(A,(.040,.008,.088),(.027,.024,.040)); e=np.minimum(e,ell(A,(.008,-.034,.100),(.011,.018,.030))); d=np.minimum(d,e*q[2])
        return d
    def lempeng(P,X):
        d=ell(P,(0,.180,.040),(.205,.235,.130))
        for q in TK: L=lokal(P,q); e=ell(L,(0,.022,0),(.092,.100,.098)); A=L.copy(); A[...,0]=np.abs(L[...,0]); e=smin(e,ell(L,(0,-.060,.050),(.050,.042,.050)),.02); e=smin(e,ell(A,(.056,-.020,.062),(.024,.020,.030)),.015); e=smin(e,cap(A,(.012,.036,.090),(.062,.034,.070),.012,.010),.012); d=smin(d,e*q[2],.022)
        for a,b,r in [((-.17,.33,.02),(-.27,.42,-.10),.040),((.17,.31,.02),(.25,.33,-.11),.046),((.02,.45,-.04),(.00,.53,-.19),.045),((-.10,.02,.23),(-.13,-.075,.275),.026),((.10,.03,.24),(.125,-.050,.290),.028),((.22,.00,.10),(.25,-.10,.13),.024),((-.23,.02,.09),(-.265,-.085,.11),.024)]: d=smin(d,cap(P,a,b,r,.007),.02)      # serpihan tulang
        return smax(d,-muka(P),.008)
    def kepala(P):
        W=.010*np.stack([noise(P+k,6) for k in (2.3,5.1,9.7)],-1)*2; P0=P; P=P+W; X=P.copy(); X[...,0]=np.abs(P[...,0]); d=ell(P,(0,.070,-.060),(.165,.175,.210)); d=smin(d,ell(P,(0,-.015,.130),(.135,.075,.180)),.05); d=smin(d,lempeng(P,X),.014); d=smax(d,-ell(P,(0,-.090,.160),(.122,.082,.235)),.014)
        return d+.010*fbm(P0,11)-.012*np.clip(.10-np.abs(noise(P0*np.array([1.4,.8,1.]),11)),0,1)*(P[...,1]>.03)
    v,t=mesh(kepala,(-.36,-.17,-.33),(.36,.57,.38),.0070); X=v.copy(); X[:,0]=np.abs(v[:,0]); W=.010*np.stack([noise(v+k,6) for k in (2.3,5.1,9.7)],-1)*2; dl=lempeng(v+W,X); inn=ell(v,(0,-.090,.160),(.129,.090,.243)); k=mixc(skulit(v,ss(.02,-.05,v[:,1])*.8),tulang(v),ss(.020,.004,dl)); k=mixc(k,np.tile(C('#4c0f0b'),(len(v),1)),ss(.02,.36,fbm(v+4,5))*ss(.05,.20,v[:,2])*.85); k=mixc(k,np.tile(C('#4a0709'),(len(v),1)),ss(.006,-.008,inn)*.95); k=mixc(k,np.tile(C('#070304'),(len(v),1)),ss(.022,.004,muka(v+W))); parts['kepala']=(v,t,k,None,None,2300)
    def rahang(P):
        W=.012*np.stack([noise(P+k,5) for k in (3.3,6.1,1.7)],-1)*2; P0=P; P=P+W; X=P.copy(); X[...,0]=np.abs(P[...,0]); d=ell(P,(0,-.095,.150),(.128,.052,.215)); d=smin(d,cap(X,(.118,.010,-.070),(.110,-.080,.05),.030,.034),.03); d=smin(d,ell(P,(0,-.125,.300),(.075,.036,.070)),.04); d=smax(d,-ell(P,(0,-.040,.165),(.098,.056,.200)),.014); d=smin(d,ell(P,(.012,-.082,.180),(.040,.020,.160)),.010); return d+.010*fbm(P0,12)
    v,t=mesh(rahang,(-.18,-.20,-.14),(.18,.07,.41),.0068); inn=ell(v,(0,-.040,.165),(.106,.064,.209)); k=skulit(v,ss(-.12,-.05,v[:,1])*.9); k=mixc(k,np.tile(C('#7d1d18'),(len(v),1)),ss(.01,-.006,inn)*.9); k=mixc(k,np.tile(C('#2a0406'),(len(v),1)),ss(.0,-.02,inn)*ss(0,.4,fbm(v,12))*.8); parts['rahang']=(v,t,k,None,None,700)
elif which=='kelelawar':
    # Tiga kelelawar. Badan menghadap +z, pusat di titik nol. Sayapnya dibuat di game (lentur, lihat sayap() di kelelawar.js). A sonar, B asam (kantung terpisah supaya bisa menggembung), C penukik.
    from numpy import sin,cos,pi
    ab=lambda P: np.concatenate([np.abs(P[...,:1]),P[...,1:]],-1)
    def bulu(v,gelap='#241a1c',terang='#5f463b'):
        k=np.tile(C(gelap),(len(v),1)); k=mixc(k,np.tile(C(terang),(len(v),1)),ss(-.05,.35,noise(v*np.array([1.,1.,.28]),46)+.6*noise(v,13))); return mixc(k,np.tile(C('#0f0b0d'),(len(v),1)),ss(0,.4,fbm(v,9))*.7)
    def cakar(X,a,b,c,r): return smin(cap(X,a,b,r,r*.8),cap(X,b,c,r*.75,.0015),.004)
    def sonar(P):
        W=.007*np.stack([noise(P+k,9) for k in (1.3,4.1,8.7)],-1)*2; P0=P; P=P+W; X=ab(P)
        d=ell(P,(0,-.005,-.055),(.072,.070,.125)); d=smin(d,ell(X,(.045,.030,-.010),(.040,.038,.055)),.03); d=smin(d,ell(P,(0,.015,.055),(.078,.076,.075)),.04)
        r=np.hypot(P[...,0],P[...,1]-.015); z=P[...,2]; R=.052+.95*np.clip(z-.06,0,1)**1.12; d=smin(d,np.maximum(np.abs(r-R)-.010,np.maximum(z-.170,.05-z)),.02)       # corong mulut
        d=smax(d,-np.maximum(r-(R-.012),.035-z),.006); d=d-.0045*np.maximum(0,sin(z*210))*(np.abs(r-R)<.03)*(z>.055)
        for a,b in (((.050,.060,.045),(.135,.235,.020)),): d=smin(d,cap(X,a,b,.030,.010),.02)       # telinga raksasa
        q=(X-np.array((.098,.155,.032))); u=q@np.array((.43,.90,-.08)); w=q@np.array((.90,-.43,.02)); e=np.sqrt((u/.115)**2+(w/.060)**2)-1; d=smin(d,np.maximum(e*.055,np.abs(q[...,2]+.10*(w**2)*10-.010*0)-.0065),.012)
        for i in range(3): d=smin(d,cap(X,np.array((.030+i*.013,-.050,-.150)),np.array((.032+i*.020,-.085,-.195)),.0070,.0015),.006)
        return d+.006*fbm(P0,20)
    v,t=mesh(sonar,(-.20,-.16,-.23),(.20,.30,.21),.0056); r=np.hypot(v[:,0],v[:,1]-.015); R=.052+.95*np.clip(v[:,2]-.06,0,1)**1.12; k=bulu(v); dl=ss(.004,-.006,r-R)*ss(.03,.05,v[:,2]); k=mixc(k,np.tile(C('#8d2a24'),(len(v),1)),dl); k=mixc(k,np.tile(C('#18040a'),(len(v),1)),ss(.075,.03,r)*ss(.03,.05,v[:,2])*ss(.12,.05,v[:,2])); k=mixc(k,np.tile(C('#b0625a'),(len(v),1)),ss(.145,.170,v[:,2])*.7); tl=ss(.09,.13,v[:,1])*ss(.05,.07,np.abs(v[:,0])); k=mixc(k,np.tile(C('#7a4a44'),(len(v),1)),tl*.85); k=mixc(k,np.tile(C('#3a1518'),(len(v),1)),tl*ss(.05,0,np.abs(noise(v,26)))*.8); parts['sonar']=(v,t,k,None,None,1100)
    def asam(P):
        W=.007*np.stack([noise(P+k,9) for k in (2.3,5.1,9.7)],-1)*2; P0=P; P=P+W; X=ab(P); d=ell(P,(0,.025,-.030),(.066,.055,.105)); d=smin(d,ell(X,(.044,.040,.0),(.036,.032,.050)),.03); d=smin(d,ell(P,(0,.048,.095),(.055,.052,.058)),.03); d=smin(d,ell(P,(0,.022,.135),(.036,.026,.034)),.02)
        d=smin(d,cap(P,(.040,.080,.070),(.066,.098,.040),.016,.007),.012); d=smin(d,cap(P,(-.040,.080,.070),(-.078,.120,.020),.015,.004),.012); d=smin(d,ell(P,(0,.012,.135),(.044,.034,.045)),.02); d=smax(d,-ell(X,(.029,.066,.132),(.0085,.0080,.014)),.004); d=smax(d,-ell(P,(0,.006,.160),(.035,.024,.052)),.005)
        for i in range(5): d=smin(d,cap(X,(.010,.100-.004*i,.09-.035*i),(.046,.082,.075-.035*i),.0050,.0030),.008)
        for i in range(3): d=smin(d,cap(X,np.array((.026+i*.012,-.010,-.125)),np.array((.028+i*.019,-.040,-.175)),.0066,.0015),.006)
        return d+.006*fbm(P0,20)
    v,t=mesh(asam,(-.13,-.08,-.21),(.13,.18,.20),.0052); X=ab(v); k=bulu(v,'#2a2020','#6b5446'); k=mixc(k,np.tile(C('#8d7a3a'),(len(v),1)),ss(1.5,.9,np.sqrt(((X[:,0]-.029)/.012)**2+((v[:,1]-.066)/.011)**2))*(v[:,2]>.10)); k=mixc(k,np.tile(C('#070405'),(len(v),1)),ss(.75,.4,np.sqrt(((X[:,0]-.029)/.0085)**2+((v[:,1]-.066)/.008)**2))*(v[:,2]>.10)); k=mixc(k,np.tile(C('#4a0c0c'),(len(v),1)),ss(.075,.035,np.hypot(v[:,0],v[:,1]-.008))*(v[:,2]>.10)*.9); k=mixc(k,np.tile(C('#0c0204'),(len(v),1)),ss(1.0,.7,np.sqrt((v[:,0]/.035)**2+((v[:,1]-.006)/.024)**2+((v[:,2]-.160)/.052)**2))); parts['asam']=(v,t,k,None,None,900)
    def kantung(P):
        W=.018*np.stack([noise(P+k,7) for k in (1.3,6.1,3.7)],-1)*2; P0=P; P=P+W; d=ell(P,(0,-.085,-.005),(.108,.098,.122)); d=smin(d,ell(P,(.045,-.135,.035),(.058,.052,.058)),.03); d=smin(d,ell(P,(-.052,-.120,-.040),(.056,.054,.060)),.03); d=smin(d,ell(P,(.010,-.150,-.045),(.050,.040,.050)),.03)
        for c,r in BIS: d=smin(d,np.linalg.norm(P0-np.array(c),axis=-1)-r,.008)
        return d-.010*np.clip(.10-np.abs(noise(P0,10)),0,1)
    r_=np.random.default_rng(11); BIS=[]
    for i in range(26): a=r_.random()*6.283; h=r_.uniform(-.9,.35); q=math.sqrt(1-h*h); BIS.append(((.104*q*math.cos(a),-.090+.094*h,-.005+.118*q*math.sin(a)),r_.uniform(.012,.027)))
    v,t=mesh(kantung,(-.18,-.24,-.18),(.18,.05,.17),.0062); ur=ss(.045,.004,np.abs(noise(v,10))); bs=np.min([np.linalg.norm(v-np.array(c),axis=1)/r for c,r in BIS],0); k=np.tile(C('#551510'),(len(v),1)); k=mixc(k,np.tile(C('#2b0a0c'),(len(v),1)),ss(-.05,.4,fbm(v,8))*.8); k=mixc(k,np.tile(C('#1c0508'),(len(v),1)),ur*.9); k=mixc(k,np.tile(C('#8f7f2c'),(len(v),1)),ss(1.35,1.0,bs)*.9); k=mixc(k,np.tile(C('#cfc06a'),(len(v),1)),ss(1.06,.98,bs)*ss(.0,.3,noise(v+3,30)+.2)*.8); parts['kantung']=(v,t,k,None,None,1000)
    def tukik(P):
        W=.006*np.stack([noise(P+k,9) for k in (3.3,7.1,1.7)],-1)*2; P0=P; P=P+W; X=ab(P); d=ell(P,(0,0,-.075),(.052,.050,.150)); d=smin(d,ell(X,(.038,.018,-.010),(.034,.032,.060)),.03); d=smin(d,cap(P,(0,.010,.02),(0,.024,.120),.040,.034),.03); d=smin(d,ell(P,(0,.030,.150),(.040,.038,.055)),.02)
        d=smin(d,cap(P,(0,.028,.170),(0,.004,.400),.025,.0025),.012); d=smin(d,cap(P,(0,.002,.160),(0,-.030,.330),.015,.0025),.010); d=smin(d,cap(P,(0,.060,.130),(0,.092,.010),.013,.003),.012)       # paruh tulang dan jambul
        d=smin(d,cap(X,(.026,.055,.120),(.060,.105,.075),.014,.003),.012); d=smax(d,-ell(X,(.030,.042,.170),(.013,.011,.018)),.004)
        d=smin(d,cap(X,(.030,-.030,-.120),(.042,-.090,-.085),.013,.009),.012)
        for i in range(3): o=np.array((.030+i*.012,-.092,-.080)); d=smin(d,cakar(X,o,o+np.array(((i-1)*.012,-.022,.045)),o+np.array(((i-1)*.018,-.070,.062)),.0085),.005)
        return d+.005*fbm(P0,20)
    v,t=mesh(tukik,(-.12,-.20,-.25),(.12,.14,.42),.0052); X=ab(v); k=bulu(v,'#1c1618','#4d3d3b'); tb=np.clip(ss(.165,.200,v[:,2])+ss(-.105,-.125,v[:,1]),0,1); bn=np.tile(C('#b9a57c'),(len(v),1)); bn=mixc(bn,np.tile(C('#6b5438'),(len(v),1)),ss(-.05,.4,fbm(v,14))*.8); bn=mixc(bn,np.tile(C('#5c120d'),(len(v),1)),ss(.29,.38,v[:,2])*.85); k=k*(1-tb[:,None])+bn*tb[:,None]; k=mixc(k,np.tile(C('#c8451c'),(len(v),1)),ss(1.3,.8,np.sqrt(((X[:,0]-.030)/.013)**2+((v[:,1]-.042)/.011)**2+((v[:,2]-.170)/.018)**2))); parts['tukik']=(v,t,k,None,None,1100)
elif which=='tungkai':
    # Kaki pemain untuk menendang dan saat diobati. paha: pinggul di titik nol, lutut di y = -.43. betis: lutut di titik nol, sol sepatu di y = -.50, ujung sepatu +z.
    from numpy import sin,cos,pi
    def kain(v):
        k=np.tile(C('#3d3730'),(len(v),1)); k=mixc(k,np.tile(C('#24201d'),(len(v),1)),ss(-.05,.4,fbm(v,8))*.8); k=mixc(k,np.tile(C('#5a5044'),(len(v),1)),ss(.12,.5,-fbm(v,11))*.6); return mixc(k,np.tile(C('#171412'),(len(v),1)),ss(.2,.45,fbm(v+5,4))*.6)
    def paha(P):
        W=.010*np.stack([noise(P+k,6) for k in (1.3,4.1,8.7)],-1)*2; P0=P; P=P+W; d=cap(P,(0,.04,0),(0,-.43,0),.098,.074); y=P0[...,1]; return d+.006*sin(y*70+7*noise(P0,6))*(ss(-.30,-.42,y)+.25)+.005*fbm(P0,13)
    v,t=mesh(paha,(-.13,-.54,-.13),(.13,.17,.13),.0078); k=kain(v); k=mixc(k,np.tile(C('#16130f'),(len(v),1)),(np.abs(v[:,2])<.004)*(v[:,0]>0)*.8); parts['paha']=(v,t,k,None,None,700)
    def betis(P):
        W=.009*np.stack([noise(P+k,6) for k in (2.3,5.1,9.7)],-1)*2; P0=P; P=P+W; y=P0[...,1]; d=cap(P,(0,.01,0),(0,-.30,-.004),.076,.066); d=smin(d,ell(P,(0,-.13,-.026),(.064,.110,.064)),.03); d=d+.007*sin(y*88+6*noise(P0,6))*(ss(-.10,.0,y)+ss(-.22,-.33,y)*1.3); ck=np.maximum(np.abs(np.hypot(P[...,0],P[...,2]+.004)-.070)-.010,np.maximum(y+.29,-.345-y)); d=smin(d,ck,.012)
        b=cap(P0,(0,-.30,-.004),(0,-.425,-.006),.058,.053); b=smin(b,ell(P0,(0,-.440,-.030),(.051,.052,.060)),.03); b=smin(b,cap(P0,(0,-.435,.02),(0,-.462,.120),.048,.040),.04); b=smin(b,ell(P0,(0,-.458,.140),(.052,.040,.068)),.03); b=smax(b,-.490-y,.004)
        for i in range(6): q=i/5; yy=-.345-.092*q; zz=.052+.012*q+max(0,q-.6)*.14; b=smin(b,cap(np.concatenate([np.abs(P0[...,:1]),P0[...,1:]],-1),(0,yy,zz+.004),(.030,yy+.010,zz-.012),.0045,.0045),.003)
        b=smin(b,cap(P0,(-.036,-.452,.098),(.036,-.452,.098),.006,.006),.010)
        X0,Z0=P0[...,0],P0[...,2]; w=.050+.012*ss(.02,.12,Z0)-.010*ss(-.02,.03,Z0)*ss(.07,.03,Z0); s_=np.maximum(np.sqrt((X0/w)**2+(np.maximum(np.abs(Z0-.062)-.085,0)/.058)**2)*.055-.055,np.maximum(y+.484,-.512-y+.014*((Z0>.0)&(Z0<.040)))); b=np.minimum(b,s_); return np.minimum(d,b)+.003*fbm(P0,16)
    v,t=mesh(betis,(-.12,-.53,-.13),(.12,.10,.24),.0062); y=v[:,1]; k=kain(v); kl=np.tile(C('#2b211a'),(len(v),1)); kl=mixc(kl,np.tile(C('#4a3a2b'),(len(v),1)),ss(.05,.45,-fbm(v,9))*.8); kl=mixc(kl,np.tile(C('#120e0b'),(len(v),1)),ss(.0,.4,fbm(v+2,7))*.7); kl=mixc(kl,np.tile(C('#6a5a44'),(len(v),1)),ss(.13,.20,v[:,2])*.5); bt=ss(-.340,-.350,y); k=k*(1-bt[:,None])+kl*bt[:,None]; k=mixc(k,np.tile(C('#0d0b0a'),(len(v),1)),ss(-.480,-.486,y)); k=mixc(k,np.tile(C('#8a7a58'),(len(v),1)),(np.abs(v[:,0])<.031)*(v[:,2]>.045)*(y<-.348)*(y>-.445)*ss(.55,.8,np.abs(np.sin((y+.345)/.092*5*pi/1.0+.6)))*.7); k=mixc(k,np.tile(C('#6b5c46'),(len(v),1)),ss(.15,.45,fbm(v+7,10))*ss(-.42,-.50,y)*.6); parts['betis']=(v,t,k,None,None,1500)
elif which=='orang':
    # Penumpang: pakaian dan badan dalam pose bentang ringan, digerakkan rangka (TULANG_O di game). Atasan netral supaya bisa diwarnai. Kepala dipahat 2x lebih besar.
    SH,EL,WR=np.array((.172,1.355,-.012)),np.array((.290,1.095,-.022)),np.array((.372,.850,.012)); HP,KN,AN=np.array((.085,.905,0)),np.array((.098,.490,.018)),np.array((.100,.085,-.022))
    def atasan(P):
        W=.010*np.stack([noise(P+k,5) for k in (1.3,4.1,8.7)],-1)*2; P0=P; P=P+W; X=P.copy(); X[...,0]=np.abs(P[...,0]); d=ell(P,(0,1.215,-.010),(.166,.200,.112)); d=smin(d,cap(X,(0,1.375,-.012),(.150,1.355,-.014),.066,.060),.05); d=smin(d,ell(P,(0,1.02,-.004),(.148,.130,.108)),.06)
        y=np.clip((1.02-P[...,1])/.17,0,1); R=np.hypot(P[...,0]/(.152+.016*y),P[...,2]/(.112+.014*y))-1; d=smin(d,np.maximum(R*.12,np.maximum(P[...,1]-1.04,.845-P[...,1])),.025); d=smax(d,-np.maximum(np.hypot(P[...,0]/.150,P[...,2]/.108)-1,P[...,1]-.875)*1.0,.004)
        th=np.arctan2(P[...,0],P[...,2]); d=d+.005*np.sin(th*9+3*noise(P0,4))*y
        ar=smin(cap(X,SH,EL,.058,.045),cap(X,EL,WR-np.array((.004,-.012,0)),.045,.037),.02); fold=.004*np.sin((X[...,1])*95+6*noise(P0,7))*np.exp(-(np.linalg.norm(X-EL,axis=-1)/.09)**2); d=smin(d,ar+fold,.026)
        d=smin(d,cap(X,(.012,1.12,.112),(.058,1.395,.062),.010,.018),.010); d=np.where(np.abs(P[...,0])<.005,d+.005*(P[...,2]>0)*(P[...,1]<1.14),d); d=smin(d,np.maximum(np.abs(np.hypot(P[...,0]*1.0,P[...,2]+.004)-.064)-.011,np.abs(P[...,1]-1.425)-.022),.012)
        return d+.005*fbm(P0,12)-.009*np.clip(.12-np.abs(noise(P0*np.array([1.7,.6,1.7]),11)),0,1)
    v,t=mesh(atasan,(-.44,.83,-.20),(.44,1.47,.20),.0064); k=np.tile(C('#c9c6bc'),(len(v),1)); k=mixc(k,np.tile(C('#8f8b80'),(len(v),1)),ss(0,.4,fbm(v,8))*.7); k=mixc(k,np.tile(C('#77705f'),(len(v),1)),ss(.93,.85,v[:,1])*.5)
    for y in (1.09,1.01,.93): k=mixc(k,np.tile(C('#2a2620'),(len(v),1)),ss(.011,.007,np.hypot(v[:,0]-.020,v[:,1]-y))*(v[:,2]>0))
    k=mixc(k,np.tile(C('#4a463e'),(len(v),1)),(np.abs(v[:,0])<.004)*(v[:,2]>0)*(v[:,1]<1.14)*.8); kr_=(np.abs(v[:,0])<.050*np.clip((v[:,1]-1.12)/.27,0,1))*(v[:,2]>.03)*(v[:,1]>1.12)*(v[:,1]<1.41); k=mixc(k,np.tile(C('#e8e2d0'),(len(v),1)),kr_*.9); parts['atasan']=(v,t,k,None,None,1500)
    def tng(P):
        X=P.copy(); X[...,0]=np.abs(P[...,0]); f=np.array((.24,-.95,.15)); f/=np.linalg.norm(f); s_=np.array((-.05,.14,.98)); s_/=np.linalg.norm(s_); d=cap(X,WR-f*.02,WR+f*.030,.021,.026); d=smin(d,ell(X,WR+f*.048,(.021,.038,.034)),.012)
        for q in range(4): o=(q-1.5); a=WR+f*.078+s_*o*.0165; b=a+f*(.038-.004*abs(o))+s_*o*.002; c=b+f*(.034-.005*abs(o))+np.array((-.010,0,0)); d=smin(d,cap(X,a,b,.0100,.0092),.005); d=smin(d,cap(X,b,c,.0092,.0074),.004)
        a=WR+f*.025+s_*.024; b=a+f*.034+s_*.020; return smin(d,smin(cap(X,a,b,.0115,.0100),cap(X,b,b+f*.030+s_*.004,.0098,.0078),.004),.008)+.0012*fbm(P,60)
    v,t=mesh(tng,(-.46,.66,-.07),(.46,.89,.09),.0042); k=np.tile(C('#a97c5c'),(len(v),1)); k=mixc(k,np.tile(C('#7d5540'),(len(v),1)),ss(0,.4,fbm(v,40))*.7); parts['tangan']=(v,t,k,None,None,760)
    def sepatu(X): d=ell(X,AN+np.array((.002,-.045,.055)),(.042,.036,.118)); d=smin(d,cap(X,AN,AN+np.array((0,-.03,0)),.040,.044),.02); return np.maximum(d,-X[...,1]+.004)
    def bawahan(P):
        P0=P; X=P.copy(); X[...,0]=np.abs(P[...,0]); d=ell(P,(0,.905,-.004),(.112,.085,.086)); lg=smin(cap(X,HP*.86+KN*.14,KN,.074,.060),cap(X,KN,AN+np.array((0,.03,.004)),.060,.052),.03); fold=.005*np.sin(P0[...,1]*88+7*noise(P0,7))*(np.exp(-((P0[...,1]-.49)/.08)**2)+np.exp(-((P0[...,1]-.15)/.06)**2)); d=smin(d,lg+fold,.035); d=np.minimum(d,sepatu(X)); return d+.004*fbm(P0,12)
    v,t=mesh(bawahan,(-.23,.0,-.16),(.23,1.02,.21),.0066); k=np.tile(C('#3a3b42'),(len(v),1)); k=mixc(k,np.tile(C('#222228'),(len(v),1)),ss(0,.4,fbm(v,9))); k=mixc(k,np.tile(C('#241710'),(len(v),1)),ss(.082,.070,v[:,1])); k=mixc(k,np.tile(C('#5a4030'),(len(v),1)),(np.abs(v[:,1]-.985)<.014)*.9); parts['bawahan']=(v,t,k,None,None,1100)
    # sisa kulit setelah penyamar keluar: jas kempis dan wajah yang tinggal selembar
    def kain(P):
        P0=P; f=np.abs(noise(P*np.array([1,.3,1]),6.5)); f2=np.abs(noise(P*np.array([1,.3,1])+4.2,13)); h=.085+.085*np.clip(.5-f*2.6,0,1)+.035*np.clip(.4-f2*2.4,0,1); r_=np.hypot(P[...,0]/.36,(P[...,2])/.46); th=np.arctan2(P[...,0],P[...,2]); r_=r_*(1+.10*np.sin(th*5+1)+.06*np.sin(th*11)); d=np.maximum(P[...,1]-h*np.sqrt(np.clip(1-r_**2,0,1))-.004,(r_-1)*.3); d=np.maximum(d*.55,-P[...,1])
        for a,b,c in [((.24,.035,.12),(.50,.030,.02),(.66,.026,.24)),((-.24,.035,.14),(-.52,.03,.24),(-.56,.024,.50))]:
            e=smin(cap(P,a,b,.075,.062),cap(P,b,c,.062,.050),.03); e=np.maximum((np.abs(P[...,1])-.0)*0+e+.0,-P[...,1]); q=P.copy(); q[...,1]=q[...,1]*1.9; e2=smin(cap(q,a,b,.075,.062),cap(q,b,c,.062,.050),.03)*.6+.006*np.sin((P[...,0]+P[...,2])*60); d=smin(d,np.maximum(e2,-P[...,1]),.03)
        return smax(d,-ell(P,(0,.10,-.02),(.060,.09,.26)),.02)
    v,t=mesh(kain,(-.72,-.01,-.56),(.78,.24,.62),.0085); k=np.tile(C('#c9c6bc'),(len(v),1)); k=mixc(k,np.tile(C('#77705f'),(len(v),1)),ss(0,.35,fbm(v,8))*.8); lb=ell(v,(0,.10,-.02),(.085,.11,.30)); k=mixc(k,np.tile(C('#5a0d0b'),(len(v),1)),ss(.05,-.005,lb)); k=mixc(k,np.tile(C('#3a0808'),(len(v),1)),ss(.05,.3,fbm(v+5,5))*.8); parts['sisaKain']=(v,t,k,None,None,900)
    def kulitw(P):
        P0=P; X=P.copy(); X[...,0]=np.abs(P[...,0]-.02); q=P-np.array((.02,0,0)); r_=np.hypot(q[...,0]/(.135+.02*np.sin(q[...,2]*25)),q[...,2]/.185); h=.040+.022*np.sin(q[...,0]*38+2)+.016*np.sin(q[...,2]*31)+.02*noise(P0,12); d=np.maximum(np.abs(P[...,1]-h*np.sqrt(np.clip(1.15-r_**2,0,1)))-.009,(r_-1)*.13)
        d=smin(d,ell(P,(.02,.060,.005),(.022,.020,.045)),.02); d=smax(d,-(np.hypot((X[...,0]-.058)/1.25,(P[...,2]-.045))-.024),.006); d=smax(d,-(np.hypot((P[...,0]-.02)/2.0,(P[...,2]+.085)/1.3)-.026),.006); return np.maximum(d,-P[...,1])
    v,t=mesh(kulitw,(-.20,-.01,-.24),(.24,.14,.24),.0045); k=np.tile(C('#b98c6a'),(len(v),1)); k=mixc(k,np.tile(C('#8a5f4a'),(len(v),1)),ss(0,.4,fbm(v,16))*.8); X=np.abs(v[:,0]-.02); lbg=np.minimum(np.hypot((X-.058)/1.25,v[:,2]-.045)-.024,np.hypot((v[:,0]-.02)/2,(v[:,2]+.085)/1.3)-.026); k=mixc(k,np.tile(C('#5a0d0b'),(len(v),1)),ss(.018,.002,lbg)); r_=np.hypot((v[:,0]-.02)/.135,v[:,2]/.185); k=mixc(k,np.tile(C('#6d120e'),(len(v),1)),ss(.80,.98,r_)*.9); k=mixc(k,np.tile(C('#1a120e'),(len(v),1)),ss(.095,.13,v[:,2]+.02*noise(v,20))*.95); parts['sisaKulit']=(v,t,k,None,None,520)
    def rok(P):
        P0=P; X=P.copy(); X[...,0]=np.abs(P[...,0]); y=np.clip((1.0-P[...,1])/.62,0,1); th=np.arctan2(P[...,0],P[...,2]); r_=np.hypot(P[...,0]/(.136+.070*y),P[...,2]/(.104+.082*y))-1; d=np.maximum(r_*.13+.010*np.sin(th*12+2*noise(P0,3))*y,np.maximum(P[...,1]-1.01,.375-P[...,1])); d=smin(d,ell(P,(0,.94,0),(.138,.08,.104)),.03); d=np.minimum(d,cap(X,KN,AN,.046,.032)); return np.minimum(d,sepatu(X))+.003*fbm(P0,13)
    v,t=mesh(rok,(-.24,.0,-.22),(.24,1.03,.23),.0068); k=np.tile(C('#6b3a34'),(len(v),1)); k=mixc(k,np.tile(C('#3d2020'),(len(v),1)),ss(0,.4,fbm(v,8))*.8); bt=np.abs(np.sin(v[:,1]*52)*np.sin(np.arctan2(v[:,0],v[:,2])*14)); k=mixc(k,np.tile(C('#c09a5a'),(len(v),1)),ss(.72,.86,bt)*(v[:,1]>.38)*.7); k=mixc(k,np.tile(C('#a5785a'),(len(v),1)),(v[:,1]<.372)*1.); k=mixc(k,np.tile(C('#1d1410'),(len(v),1)),ss(.082,.070,v[:,1])); parts['rok']=(v,t,k,None,None,1000)
    EYE=(.066,.255,.150)
    def kp(tipe):
        def rambut(P,X):
            if tipe=='A': return smax(ell(P,(0,.315,-.025),(.178,.215,.205)),-ell(P,(0,.17,.20),(.21,.20,.20)),.02)
            if tipe=='B': return smin(smax(ell(P,(0,.300,-.030),(.188,.225,.215)),-ell(P,(0,.17,.19),(.150,.215,.17)),.02),np.linalg.norm(P-np.array((0,.40,-.235)),axis=-1)-.085,.03)
            return smin(ell(P,(0,.415,-.01),(.205,.075,.225)),ell(P,(0,.375,.200),(.130,.016,.115)),.015)
        def f(P):
            W=.006*np.stack([noise(P+k+len(tipe),8) for k in (1.3,4.1,8.7)],-1)*2; P0=P; P=P+W; X=P.copy(); X[...,0]=np.abs(P[...,0]); tua=tipe=='C'
            d=ell(P,(0,.300,-.02),(.158,.195,.185)); d=smin(d,ell(P,(0,.165,.045),(.112 if tipe!='A' else .122,.150,.125)),.06); d=smin(d,ell(P,(0,.055,.095),(.050,.035,.055)),.04); d=smin(d,ell(X,(.095,.195,.090),(.045,.035,.050)),.03)
            d=smax(d,-ell(X,(.066,.258,.205),(.046,.026,.048)),.025); d=smin(d,ell(X,(.062,.300,.142),(.056,.014,.028)),.02); d=smin(d,np.linalg.norm(X-np.array(EYE),axis=-1)-.0290,.004)          # rongga, alis, bola mata
            for s in (-1,1): d=smin(d,ell(X,(.066,.255+s*.026,.166),(.038,.009,.022)),.006)                                              # kelopak
            d=smin(d,cap(P,(0,.270,.160),(0,.190,.212),.018,.026),.018); d=smin(d,ell(X,(.024,.182,.190),(.017,.014,.020)),.010); d=smin(d,ell(X,(.180,.235,-.005),(.018,.052,.034)),.012)
            d=smin(d,ell(P,(0,.128,.155),(.048,.010,.020)),.008); d=smin(d,ell(P,(0,.106,.152),(.042,.012,.020)),.008); d=smax(d,-ell(P,(0,.117,.175),(.050,.0035,.022)),.004); d=smin(d,cap(P,(0,.08,-.02),(0,-.09,-.04),.092,.098),.04)
            if tua: d=d+.004*np.sin(P0[...,1]*170+9*np.abs(P0[...,0])*6)*(P[...,2]>.05)*(P[...,1]>.30)-.010*np.exp(-((X[...,0]-.070-.35*(.18-P[...,1]))/.010)**2)*(P[...,1]<.19)*(P[...,1]>.08)*(P[...,2]>.05)*-1
            return smin(d,rambut(P,X)+(.0022*np.sin(P0[...,0]*110+12*noise(P0,6)) if tipe!='C' else .002*fbm(P0,20)),.005)
        return f,rambut
    for nm,kl in (('A','#a87a58'),('B','#b98c6a'),('C','#9a7050')):
        f,rb=kp(nm); v,t=mesh(f,(-.26,-.19,-.36),(.26,.55,.34),.0075); X=v.copy(); X[:,0]=np.abs(v[:,0]); k=np.tile(C(kl),(len(v),1)); k=mixc(k,np.tile(C('#7a5038'),(len(v),1)),ss(0,.42,fbm(v,8))*.6); k=mixc(k,np.tile(C('#b5654c'),(len(v),1)),np.exp(-(np.linalg.norm(X-np.array((.09,.175,.13)),axis=1)/.045)**2)*.4+np.exp(-(np.linalg.norm(v-np.array((0,.19,.215)),axis=1)/.03)**2)*.35)
        k=mixc(k,np.tile(C('#4a2c22'),(len(v),1)),np.exp(-(np.linalg.norm((X-np.array((.066,.228,.165)))/np.array((1.5,.8,1)),axis=1)/.022)**2)*.6); k=mixc(k,np.tile(C('#8a4238'),(len(v),1)),np.exp(-(((v[:,1]-.117)/.018)**2+(v[:,0]/.046)**4))*(v[:,2]>.12)*.75); k=mixc(k,np.tile(C('#2a100c'),(len(v),1)),np.exp(-(((v[:,1]-.117)/.0045)**2+(v[:,0]/.050)**6))*(v[:,2]>.12))
        e=np.linalg.norm(X-np.array(EYE),axis=1); em_=(e<.0315)&(np.abs(v[:,1]-.255)<.0185)&(v[:,2]>.150); k[em_]=C('#d9d2bf'); r2=np.hypot(X[:,0]-.064,v[:,1]-.255); k[em_&(r2<.0145)]=C('#2a1a10'); k[em_&(r2<.006)]=C('#050303'); k=mixc(k,np.tile(C('#1a100c'),(len(v),1)),np.exp(-(((v[:,1]-.275)/.0045)**2+((X[:,0]-.066)/.036)**6))*(v[:,2]>.12)*.95); al=np.exp(-(((v[:,1]-.306-.10*(X[:,0]-.06)*-1)/.0085)**2+((X[:,0]-.066)/.044)**6))*(v[:,2]>.10); k=mixc(k,np.tile(C('#1c130e' if nm!='C' else '#8a857c'),(len(v),1)),al*.9)
        h=rb(v,X); hr=ss(.016,.009,h)*(1-ss(.004,.012,h)*(v[:,1]<.22)*(nm!='B')); k=mixc(k,np.tile(C({'A':'#17120f','B':'#1d1512','C':'#4a4a3e'}[nm]),(len(v),1)),hr); k=mixc(k,np.tile(C({'A':'#352a22','B':'#3d2c22','C':'#2f2f28'}[nm]),(len(v),1)),hr*ss(0,.4,noise(v*np.array([3,1,3]),11)))
        if nm=='A': k=mixc(k,np.tile(C('#4a3a30'),(len(v),1)),ss(.14,.10,v[:,1])*ss(.06,.10,v[:,2])*.45)
        if nm=='C': k=mixc(k,np.tile(C('#a8a298'),(len(v),1)),(np.exp(-(((v[:,1]-.146)/.012)**2+(v[:,0]/.055)**4))*(v[:,2]>.13))*.85)
        parts['kepala'+nm]=(v,t,k,None,None,1000)
elif which=='maut':
    # Aset jumpscare Palang: wajah berahang lepas, bola mata, gigi, urat pipi, dan tenggorokan (dibuat 1/4 ukuran, dibesarkan di game). +z menghadap pemain.
    def muka(P):
        W=.012*np.stack([noise(P+k,7) for k in (1.3,4.1,8.7)],-1)*2; P0=P; P=P+W; X=P.copy(); X[...,0]=np.abs(P[...,0])
        d=ell(P,(0,.165,-.105),(.150,.205,.20)); d=smin(d,ell(P,(0,.055,.005),(.128,.19,.130)),.08); d=smin(d,ell(X,(.100,-.006,.050),(.036,.026,.066)),.04); d=smin(d,ell(P,(0,-.045,.070),(.080,.062,.085)),.045)
        d=smin(d,cap(P,(0,.24,-.2),(.02,.60,-.55),.10,.12),.09)          # alis dan leher
        d=smax(d,-ell(X,(.182,.09,.03),(.050,.12,.10)),.05); d=smax(d,-ell(X,(.128,-.070,.06),(.050,.060,.09)),.035)             # pelipis dan pipi cekung
        L=X-np.array((.060,.078,.130)); c_,s_=math.cos(.30),math.sin(.30); Q=np.stack([L[...,0]*c_+L[...,1]*s_,-L[...,0]*s_+L[...,1]*c_,L[...,2]],-1); d=smax(d,-ell(Q,(0,0,0),(.041,.067,.105)),.014)
        d=smax(d,-ell(X,(.016,-.004,.172),(.010,.026,.045)),.008); d=smax(d,-ell(P,(0,-.125,.05),(.072,.060,.120)),.018)          # hidung hilang, langit-langit mulut
        r=np.hypot(Q[...,0]/.8,Q[...,1]); fold=np.sin(r*330+4*noise(P0,14))*np.exp(-((r-.075)/.022)**2)*(P[...,2]>.03)
        lip=np.exp(-((P0[...,1]+.088)/.012)**2)*(P[...,2]>.05); d=d-.0022*fold+.004*np.sin(P0[...,0]*420+5*noise(P0,20))*lip
        for i in range(7): q=i/6; d=smin(d,np.linalg.norm(P-np.array((.02*q,.40+.20*q-.02,-.22-.33*q-.055)),axis=-1)-.036,.03)
        return d+.010*fbm(P0,16)-.014*np.clip(.13-np.abs(noise(P0*np.array([1,.45,1]),24)),0,1)
    def eyeq(v): X=np.abs(v[:,0]); a,b=X-.060,v[:,1]-.078; c_,s_=math.cos(.30),math.sin(.30); return np.hypot((a*c_+b*s_)/.044,(-a*s_+b*c_)/.070)
    def kulit(v,merah): 
        k=np.tile(C('#b3a28c'),(len(v),1)); k=mixc(k,np.tile(C('#77616a'),(len(v),1)),ss(0,.42,fbm(v,11))*.9); k=mixc(k,np.tile(C('#d0c0a2'),(len(v),1)),ss(.08,.5,-fbm(v,9))*.7); k=mixc(k,np.tile(C('#6a2320'),(len(v),1)),ss(.05,.0,np.abs(noise(v,26)))*.6); return mixc(k,np.tile(C('#7d1f19'),(len(v),1)),np.clip(merah,0,1))
    v,t=mesh(muka,(-.26,-.14,-.80),(.26,.80,.24),.0062); e=eyeq(v); fr=v[:,2]>.02; k=kulit(v,ss(-.045,-.092,v[:,1])*.95*(v[:,2]>-.06)+ss(1.65,.95,e)*fr*.75); k=mixc(k,np.tile(C('#080203'),(len(v),1)),ss(1.08,.80,e)*fr*(v[:,2]<.128)); k=mixc(k,np.tile(C('#1a0606'),(len(v),1)),ss(.018,.010,np.hypot(np.abs(v[:,0])-.016,(v[:,1]+.004)*.42))*(v[:,2]>.08)); k=mixc(k,np.tile(C('#2a0605'),(len(v),1)),ss(-.088,-.075,v[:,1])*0+ss(.0,-.02,ell(v,(0,-.125,.05),(.080,.070,.128)))*.9)
    for s in (-1,1):     # darah meleleh dari mata
        for q in range(4): x=s*(.045+.014*q); k=mixc(k,np.tile(C('#4a0a0a'),(len(v),1)),ss(.0065,.002,np.abs(v[:,0]-x-.006*np.sin(v[:,1]*60+q)))*ss(.05,.02,v[:,1])*ss(-.10+.02*(q%3),-.05,v[:,1])*fr*.9)
    parts['muka']=(v,t,k,None,None,2500)
    def rahang(P):
        W=.010*np.stack([noise(P+k,8) for k in (2.3,5.1,9.7)],-1)*2; P0=P; P=P+W; X=P.copy(); X[...,0]=np.abs(P[...,0]); A=[(.118,-.030,-.080),(.112,-.130,-.040),(.092,-.195,.030),(.048,-.225,.105),(0,-.232,.128)]; d=np.full(P.shape[:-1],9.)
        for a,b,r in zip(A,A[1:],(.026,.031,.033,.034)): d=smin(d,cap(X,a,b,r,r*1.03),.025)
        d=smin(d,ell(P,(0,-.215,.03),(.085,.022,.10)),.03); d=smin(d,ell(X,(.045,-.255,.10),(.03,.035,.035)),.03); lid=ell(P,(.008,-.172,.055),(.036,.026,.095)); lid=smax(lid,-cap(P,(.008,-.142,-.03),(.008,-.142,.16),.006,.004),.01); d=smin(d,lid,.012)
        return d+.009*fbm(P0,17)-.012*np.clip(.13-np.abs(noise(P0*np.array([1,.5,1]),24)),0,1)
    v,t=mesh(rahang,(-.19,-.32,-.15),(.19,.03,.21),.0055); inn=ss(-.225,-.200,v[:,1])*(np.abs(v[:,0])<.088)*(v[:,2]<.135)*(v[:,2]>-.06); k=kulit(v,ss(-.215,-.190,v[:,1])*ss(-.03,.02,v[:,2])*.9); k=mixc(k,np.tile(C('#9a2f2a'),(len(v),1)),inn*.9); k=mixc(k,np.tile(C('#3a0808'),(len(v),1)),inn*ss(0,.4,fbm(v,20))*.7); parts['rahang']=(v,t,k,None,None,1300)
    E0=.0235
    def bola(P): return np.linalg.norm(P,axis=-1)-E0
    v,t=mesh(bola,(-.03,)*3,(.03,)*3,.0016); r=np.hypot(v[:,0],v[:,1]); f=v[:,2]>0; k=np.tile(C('#cfc4a4'),(len(v),1)); th=np.arctan2(v[:,1],v[:,0]); k=mixc(k,np.tile(C('#a02a20'),(len(v),1)),ss(.10,.0,np.abs(np.sin(th*7+2.5*np.sin(r*160))))*ss(.006,.018,r)*.9); k=mixc(k,np.tile(C('#8f8a6a'),(len(v),1)),ss(.0082,.0072,r)*f); k=mixc(k,np.tile(C('#3a2a10'),(len(v),1)),np.exp(-((r-.0076)/.0009)**2)*f); k=mixc(k,np.tile(C('#020101'),(len(v),1)),ss(.0032,.0024,r)*f); parts['bola']=(v,t,k,None,None,170)
    def urat(P): y=P[...,1]; return np.hypot(P[...,0]-.004*np.sin(y*30),P[...,2]+.003*np.cos(y*23))-(.006+.011*(np.abs(y-.1)/.1)**2.2)+.004*fbm(P*np.array([1,.3,1]),40)+np.clip(np.abs(y-.1)-.1,0,1)*4
    v,t=mesh(urat,(-.03,-.01,-.03),(.03,.21,.03),.0026); k=np.tile(C('#a8403a'),(len(v),1)); k=mixc(k,np.tile(C('#5a1212'),(len(v),1)),ss(0,.4,fbm(v*np.array([1,.3,1]),40))); parts['urat']=(v,t,k,None,None,90)
    hornpart('gigi',[((0,-.012,0),(0,1,0),(0,0,1),.112,.0150,.26)])
    # tenggorokan: permukaan putar yang dilipat; bibir mekar ke luar, menyempit ke -z
    PR=np.array([(.420,-.10),(.385,-.015),(.330,.012),(.285,-.010),(.250,-.055),(.228,-.110),(.200,-.170),(.182,-.235),(.150,-.300),(.128,-.360),(.092,-.420),(.050,-.465),(.004,-.480)])
    def cor(nu,nv):
        U,Vv=np.meshgrid(np.arange(nu)/nu*2*math.pi,np.linspace(0,1,nv),indexing='ij'); a=np.linspace(0,1,len(PR)); R=np.interp(Vv,a,PR[:,0]); Z=np.interp(Vv,a,PR[:,1]); c,s=np.cos(U),np.sin(U); B=np.stack([c*R,s*R,Z],-1)
        f=.012*np.sin(U*11+3*np.sin(Vv*9)+2*np.sin(U*3))*ss(0,.2,Vv)+.014*np.sin(Vv*42+1.6*np.sin(U*4)+np.sin(U*7))*ss(.12,.3,Vv)+.040*fbm(B,13)+.012*fbm(B,46); R2=np.maximum(R-f*np.clip(R/.16,0,1),.002); B=np.stack([c*R2,s*R2*.96,Z+f*.5],-1)
        i=np.arange(nu)[:,None]*nv+np.arange(nv-1)[None]; j=((np.arange(nu)+1)%nu)[:,None]*nv+np.arange(nv-1)[None]; T=np.concatenate([np.stack([i,j,j+1],-1).reshape(-1,3),np.stack([i,j+1,i+1],-1).reshape(-1,3)]); return B.reshape(-1,3),T,f.reshape(-1),Vv.reshape(-1)
    v,t,f,q=cor(520,360); lv_,lt_,_,_=cor(40,27); k=np.tile(C('#a02a22'),(len(v),1)); k=mixc(k,np.tile(C('#d8695a'),(len(v),1)),ss(.004,.026,f)*.85); k=mixc(k,np.tile(C('#4a0a12'),(len(v),1)),ss(.004,-.022,f)*.9); k=mixc(k,np.tile(C('#6b2a4a'),(len(v),1)),ss(.05,0,np.abs(noise(v,30)))*.55); k=mixc(k,np.tile(C('#8d7a68'),(len(v),1)),ss(.13,.03,q)*.9); k=k*(1-.82*ss(.45,1.,q))[:,None]; parts['corong']=(v,t,k,lv_,lt_,0)
elif which=='ferrox':
    # Bos: daging hangus yang tumbuh di bangkai lokomotif. Tiap bagian punya titik nol di sendinya sendiri; +z = arah hadapnya, lengan menjuntai ke -y. Satuan meter.
    V1=lambda *a: np.array(a,float); DG,JL,DR,AB,AR=[C(c) for c in ('#5a463e','#211917','#8a2c1e','#93806c','#d0581e')]
    def daging(v,cel=5.,ar=None):
        n1=fbm(v,1.3); k=np.tile(DG,(len(v),1)); k=mixc(k,np.tile(JL,(len(v),1)),ss(-.05,.4,n1)); k=mixc(k,np.tile(AB,(len(v),1)),ss(.1,.55,-n1)*.7); k=mixc(k,np.tile(DR,(len(v),1)),ss(.05,.0,np.abs(noise(v*np.array([1.4,.6,1.4]),cel*.8)))*.85); return mixc(k,np.tile(JL*.5,(len(v),1)),ss(.03,0,np.abs(noise(v+4.1,cel*2.2)))*.6)
    kasar=lambda P: .07*fbm(P,1.7)-.13*np.clip(.15-np.abs(noise(P*np.array([1.4,.5,1.4]),3.2)),0,1)-.07*np.clip(.12-np.abs(noise(P+2.2,6.)),0,1)+.016*fbm(P,9)
    TG=V1(0,-.2,1.02); TR=(.60,.74,.62)
    def badan(P):
        W=.12*np.stack([noise(P+k,1.1) for k in (1.3,4.1,8.7)],-1)*2; Q=P+W; d=ell(Q,(0,.05,-.05),(1.45,1.35,1.02)); d=smin(d,ell(Q,(0,.95,-.35),(1.5,.72,.85)),.3)
        for s_ in (-1,1):
            d=smin(d,ell(Q,(s_*1.45,.85,-.05),(.72,.68,.66)),.28); d=smin(d,cap(Q,(s_*.25,1.35,.35),(s_*1.5,1.05,.25),.16,.2),.12)
            for i in range(5): y=.62-i*.36; d=smin(d,cap(Q,(s_*1.32,y+.12,.15),(s_*.60,y-.10,.98-.05*i),.13,.085),.055)          # rusuk memeluk tungku
            for i in range(4): d=smin(d,cap(Q,(s_*(.2+.1*i),1.3-.1*i,-.7),(s_*(.42+.14*i),-1.5,-.62),.1,.07),.07)
        d=smin(d,cap(Q,(0,1.1,.1),(0,1.75,.62),.62,.44),.25); d=smin(d,cap(Q,(0,-1.0,-.12),(0,-1.75,-.28),.90,.66),.35); d=smin(d,ell(Q,(0,-1.98,-.30),(.80,.46,.56)),.25); d=smin(d,ell(Q,(.60,-2.02,-.28),(.48,.50,.50)),.2); d=smin(d,ell(Q,(-.60,-2.02,-.28),(.48,.50,.50)),.2)
        for i in range(8): y=1.5-i*.46; d=smin(d,ell(Q,(.05*math.sin(i*2),y,-1.05+.05*abs(i-3)),(.13,.17,.24)),.08)                           # tulang punggung
        for i in range(6): d=smin(d,cap(Q,(-.6+.2*i,-.9,.62),(-.42+.17*i,-2.0,.16),.085,.05),.05)
        cv=ell(Q,TG,TR); lip=np.exp(-(cv/.12)**2); return smax(d-lip*.10+kasar(P),-cv,.06)
    v,t=mesh(badan,(-2.5,-2.85,-1.6),(2.5,2.4,1.6),.036); cv=ell(v,TG,TR); k=daging(v); k=mixc(k,np.tile(AR,(len(v),1)),ss(.30,.03,cv)*.85); k=mixc(k,np.tile(C('#2a0b05'),(len(v),1)),ss(.03,-.04,cv)); k=mixc(k,np.tile(JL,(len(v),1)),ss(-1.4,-3.0,v[:,1])*.8); parts['badan']=(v,t,k,None,None,2600)
    def leher(P):
        d=cap(P,(0,0,0),(0,.72,.72),.46,.32); d=smin(d,ell(P,(0,.0,.0),(.5,.46,.5)),.15)
        for s_ in (-1,1): d=smin(d,cap(P,(s_*.30,-.1,.18),(s_*.16,.62,.92),.14,.09),.06); d=smin(d,cap(P,(s_*.2,.1,-.3),(s_*.12,.95,.5),.12,.09),.06)
        for i in range(5): d=smin(d,ell(P,(0,.18+.19*i,-.40+.24*i),(.09,.15,.12)),.06)
        return d+kasar(P)*.8
    v,t=mesh(leher,(-.8,-.7,-.8),(.8,1.5,1.4),.024); parts['leher']=(v,t,daging(v,7),None,None,620)
    LM=V1(0,.33,.50); LD=V1(0,.35,.94)/np.linalg.norm([.35,.94])
    def kepala(P):
        d=ell(P,(0,.12,.05),(.47,.43,.56)); d=smin(d,cap(P,(0,.12,.35),(0,-.02,1.28),.34,.20),.16); d=smin(d,ell(P,(0,.02,1.30),(.25,.17,.20)),.08)
        for s_ in (-1,1):
            d=smin(d,cap(P,(s_*.36,.16,.62),(s_*.42,-.02,-.05),.11,.15),.07); d=smin(d,cap(P,(s_*.22,.36,.72),(s_*.40,.40,.18),.09,.12),.07); d=smin(d,cap(P,(s_*.17,.10,.7),(s_*.13,.08,1.3),.09,.07),.05)
            d=smax(d,-ell(P,(s_*.40,.13,.56),(.12,.10,.15)),.03); d=smax(d,-ell(P,(s_*.10,.10,1.47),(.05,.06,.09)),.02)
        q=P-LM; h=q@LD; r=np.linalg.norm(q-h[...,None]*LD,axis=-1); d=smin(d,np.maximum(r-.33,np.abs(h-.02)-.17),.06); d=smax(d,-np.maximum(r-.235,-(h-.02)),.02)          # rumah lampu di dahi
        d=smax(d,-ell(P,(0,-.26,.95),(.17,.14,.62)),.04); return d+kasar(P)*.42-.012*(.25-np.abs(noise(P,11)))
    v,t=mesh(kepala,(-.75,-.55,-.65),(.75,.85,1.7),.019); k=daging(v,8); k=mixc(k,np.tile(C('#b9a88a'),(len(v),1)),ss(-.05,.35,fbm(v,3)+.25)*.62); r=np.linalg.norm((v-LM)-((v-LM)@LD)[:,None]*LD,axis=1); k=mixc(k,np.tile(C('#5b3a20'),(len(v),1)),((r<.36)&(((v-LM)@LD)>-.12))*.9)
    for s_ in (-1,1): k=mixc(k,np.tile(C('#080303'),(len(v),1)),ss(.05,-.01,ell(v,(s_*.40,.13,.56),(.12,.10,.15))))
    k=mixc(k,np.tile(C('#3a0c08'),(len(v),1)),ss(.06,-.01,ell(v,(0,-.26,.95),(.17,.14,.62)))); parts['kepala']=(v,t,k,None,None,1300)
    def rahang(P):
        d=smin(cap(P,(0,-.06,.1),(0,-.14,1.0),.16,.11),ell(P,(0,-.12,1.08),(.17,.10,.13)),.07)
        for s_ in (-1,1): d=smin(d,cap(P,(s_*.36,.06,-.02),(s_*.30,-.10,.45),.12,.10),.06); d=smin(d,cap(P,(s_*.30,-.10,.45),(s_*.08,-.13,1.12),.10,.08),.06)
        return d+kasar(P)*.4
    v,t=mesh(rahang,(-.62,-.45,-.3),(.62,.35,1.4),.018); parts['rahang']=(v,t,mixc(daging(v,8),np.tile(DR,(len(v),1)),ss(-.08,.05,v[:,1])*.6),None,None,520)
    def pipa(a,b,ra,rb,n=9,tutup=True):
        a,b=V1(*a),V1(*b); d=(b-a)/np.linalg.norm(b-a); u=np.cross(d,V1(0,1,.01) if abs(d[1])<.9 else V1(1,0,0)); u/=np.linalg.norm(u); w=np.cross(d,u); V=[p+(u*math.cos(i/n*2*math.pi)+w*math.sin(i/n*2*math.pi))*r for p,r in ((a,ra),(b,rb)) for i in range(n)]; T=[]
        for i in range(n): j=(i+1)%n; T+=[[i,j,n+j],[i,n+j,n+i]]
        if tutup: V+=[a,b]; T+=[[2*n,(i+1)%n,i] for i in range(n)]+[[2*n+1,n+i,n+(i+1)%n] for i in range(n)]
        return np.array(V),np.array(T)
    def besi(nama,L,w=('#6d3a20','#4a4442','#5a4334')): v,t=cat(L); q=np.concatenate([np.repeat([C(w[i%len(w)])],len(l[0]),0) for i,l in enumerate(L)]); parts[nama]=(v,t,q,v,t,0)
    L=[]                                                     # besi di badan: cincin tungku, cerobong, pelat ketel, rel patah
    for i in range(14): a,b=i/14*2*math.pi,(i+1)/14*2*math.pi; L.append(pipa((.70*math.cos(a),-.2+.84*math.sin(a),1.06-.12*math.cos(a)**2),(.70*math.cos(b),-.2+.84*math.sin(b),1.06-.12*math.cos(b)**2),.075,.075,6,False))
    L+=[pipa((.62,1.0,-.72),(.86,2.55,-1.02),.25,.23,11),pipa((.86,2.55,-1.02),(.92,2.95,-1.10),.24,.46,11,False),pipa((.84,2.42,-1.0),(.85,2.50,-1.01),.31,.31,11),pipa((-.72,.9,-.8),(-.95,1.75,-1.05),.17,.16,9),pipa((-.95,1.75,-1.05),(-.97,1.85,-1.07),.23,.23,9)]
    for x,y,z,rx,ry,rz,l in ((-.25,1.6,-1.0,-.7,.1,.25,2.6),(.2,.7,-1.2,-.95,-.2,-.35,2.2),(-1.2,.7,-.9,-.6,.5,.8,1.9),(1.35,.55,-.85,-.75,-.4,-.75,1.7),(0,-.4,-1.2,-1.1,.2,.1,1.6)): R=rot(rx,ry,rz); c=V1(x,y,z)+R@V1(0,l/2-.3,0); L+=[box(c,(.05,l,.17),R),box(c+R@V1(0,0,.09),(.13,l,.045),R),box(c+R@V1(0,0,-.09),(.19,l,.03),R)]
    for s_,y in ((-1,.95),(1,.55),(-1,-.35)): L.append(box((s_*1.02,y,-.70),(.75,.62,.05),rot(.1,s_*.75,.2*s_)))
    besi('besi',L); hornpart('gigi',[((s_*(.22-.10*(i/6)),-.12-.02*(i/6),.52+i*.13),(s_*.10,-1,.12),(0,0,1),.20+.09*(i%3==1),.034,.15) for s_ in (-1,1) for i in range(7)]+[((x,-.13,1.44),(0,-1,.25),(0,0,1),.30,.036,.1) for x in (-.09,.09)])
    L=[]                                                     # rahang bawah = penyapu rel lokomotif
    for s_ in (-1,1):
        for i in range(6): q=i/5; x=s_*(.40-.36*q); z=.20+1.12*q; L.append(pipa((x,-.06,z-.06),(x*1.55,-.46,z+.22),.030,.034,6))
        L.append(pipa((s_*.62,-.46,.42),(s_*.06,-.46,1.54),.040,.040,6)); L.append(pipa((s_*.42,-.05,.12),(s_*.04,-.05,1.28),.036,.036,6))
    besi('pilot',L,('#5a4334','#7a3a1c','#4a4442'))
    L=[]
    for s_ in (-1,1): p=[V1(s_*.30,.38,.10),V1(s_*.62,.78,-.18),V1(s_*.86,1.30,-.20),V1(s_*.80,1.78,.06)]; L+=[pipa(p[i],p[i+1],.085-.018*i,.067-.018*i,7) for i in range(3)]
    besi('tanduk',L,('#6d3a20','#5a4334'))
    def lenA(P):
        d=cap(P,(0,.05,0),(0,-2.0,0),.46,.30); d=smin(d,ell(P,(.05,-.55,.14),(.42,.62,.40)),.14); d=smin(d,ell(P,(-.02,-1.15,-.18),(.32,.55,.32)),.12); d=smin(d,ell(P,(0,-2.02,-.02),(.36,.34,.38)),.1)
        for s_ in (-1,1): d=smin(d,cap(P,(s_*.3,-.2,.2),(s_*.18,-1.8,.22),.09,.06),.05)
        return d+kasar(P)
    v,t=mesh(lenA,(-.85,-2.6,-.85),(.85,.75,.85),.028); parts['lenA']=(v,t,daging(v),None,None,640)
    def lenB(P):
        d=cap(P,(0,0,0),(0,-2.05,.0),.34,.20); d=smin(d,ell(P,(.04,-.55,.06),(.38,.62,.34)),.12); d=smin(d,cap(P,(0,.05,-.2),(0,.42,-.42),.17,.04),.08)
        for s_ in (-1,0,1): d=smin(d,cap(P,(s_*.2,-.3,.2),(s_*.10,-2.0,.12),.075,.05),.04)
        return d+kasar(P)*.8
    v,t=mesh(lenB,(-.7,-2.45,-.75),(.7,.75,.7),.024); parts['lenB']=(v,t,mixc(daging(v,6),np.tile(JL,(len(v),1)),ss(-.9,-2.0,v[:,1])*.75),None,None,560)
    besi('gelang',[pipa((0,-1.05,0),(0,-1.30,0),.34,.33,10,False),pipa((0,-1.62,0),(0,-1.80,0),.29,.28,10,False),box((.36,-1.18,.1),(.10,.5,.14),rot(0,.2,.1))])
    JR=[((-.30,-.22,.10),(-.46,-.52,.46),(-.52,-.60,1.02)),((-.10,-.26,.14),(-.16,-.56,.62),(-.18,-.62,1.26)),((.11,-.26,.14),(.18,-.56,.60),(.20,-.62,1.22)),((.31,-.22,.08),(.48,-.52,.42),(.56,-.60,.94)),((.34,-.12,-.10),(.60,-.44,-.16),(.80,-.60,.12))]
    def tangan(P):
        d=smin(cap(P,(0,.05,0),(0,-.22,.05),.22,.30),ell(P,(0,-.30,.12),(.42,.22,.40)),.1)
        for a,b,c in JR: d=smin(d,cap(P,a,b,.14,.10),.06); d=smin(d,cap(P,b,c,.105,.07),.03); d=smin(d,ell(P,b,(.125,)*3),.03)
        return d+kasar(P)*.55
    v,t=mesh(tangan,(-.85,-.85,-.5),(1.05,.4,1.5),.020); parts['tangan']=(v,t,mixc(daging(v,8),np.tile(JL,(len(v),1)),ss(.3,1.1,v[:,2])*.8),None,None,900)
    hornpart('cakar',[(np.array(c)+[0,.02,-.05],(c[0]*.12,-.10,1),(0,-1,0),.52,.075,.55) for _,_,c in JR])
    # kaki: paha 1,75, betis 1,65, telapak bercakar (sendi mata kaki di titik nol, alas di -.36)
    def paha(P):
        d=cap(P,(0,.05,0),(0,-1.75,.02),.54,.30); d=smin(d,ell(P,(.03,-.50,.18),(.44,.70,.42)),.14); d=smin(d,ell(P,(0,-.62,-.24),(.36,.66,.34)),.12); d=smin(d,ell(P,(0,-1.77,.08),(.34,.33,.35)),.1)
        for s_ in (-1,1): d=smin(d,cap(P,(s_*.32,-.15,.18),(s_*.17,-1.6,.26),.10,.06),.05)
        return d+kasar(P)
    v,t=mesh(paha,(-.9,-2.35,-.95),(.9,.75,.95),.028); parts['paha']=(v,t,daging(v),None,None,620)
    def betis(P):
        d=cap(P,(0,0,0),(0,-1.65,0),.33,.19); d=smin(d,ell(P,(0,-.48,-.16),(.34,.56,.34)),.12)
        for s_ in (-1,0,1): d=smin(d,cap(P,(s_*.18,-.3,.2),(s_*.09,-1.6,.12),.075,.05),.04)
        return d+kasar(P)*.8
    v,t=mesh(betis,(-.7,-2.05,-.75),(.7,.55,.7),.024); parts['betis']=(v,t,mixc(daging(v,6),np.tile(JL,(len(v),1)),ss(-.7,-1.6,v[:,1])*.75),None,None,460)
    besi('gelangK',[pipa((0,-1.10,0),(0,-1.34,0),.31,.29,10,False),box((-.31,-1.2,.08),(.09,.46,.13),rot(0,-.2,.1))])
    JK=[((-.24,-.14,.16),(-.36,-.20,.62),(-.44,-.27,1.02)),((0,-.12,.20),(0,-.17,.72),(0,-.27,1.20)),((.24,-.14,.16),(.36,-.20,.62),(.44,-.27,1.02)),((0,-.10,-.14),(0,-.18,-.42),(0,-.27,-.62))]
    def kaki(P):
        d=smin(cap(P,(0,.10,0),(0,-.12,.02),.21,.27),ell(P,(0,-.18,.18),(.36,.19,.42)),.1)
        for a_,b_,c_ in JK: d=smin(d,cap(P,a_,b_,.16,.13),.06); d=smin(d,cap(P,b_,c_,.13,.08),.03)
        return smax(d+kasar(P)*.5,-(P[...,1]+.36),.04)
    v,t=mesh(kaki,(-.85,-.6,-1.0),(.85,.55,1.55),.020); parts['kaki']=(v,t,mixc(daging(v,8),np.tile(JL,(len(v),1)),ss(.2,1.0,np.abs(v[:,2]))*.8),None,None,560)
    hornpart('kuku',[(np.array(c)+[0,.02,-.05*np.sign(c[2])],(c[0]*.12,-.16,float(np.sign(c[2]))),(0,-1,0),.40,.080,.5) for _,_,c in JK])
    def inti(P): d=ell(P,(0,0,0),(.40,.46,.38)); d=smin(d,cap(P,(.05,.3,0),(.16,.66,-.1),.13,.08),.08); d=smin(d,cap(P,(-.12,.28,.05),(-.3,.6,-.05),.10,.06),.07); return d+.05*fbm(P,3.2)-.12*np.clip(.16-np.abs(noise(P,5.)),0,1)
    v,t=mesh(inti,(-.65,-.7,-.6),(.65,.9,.6),.016); q=np.abs(noise(v,5.)); k=np.tile(C('#e06a1c'),(len(v),1)); k=mixc(k,np.tile(C('#ffd58a'),(len(v),1)),ss(.05,0,q)); k=mixc(k,np.tile(C('#8a1c0c'),(len(v),1)),ss(.0,.45,fbm(v,3.2))*.8); parts['inti']=(v,t,k,None,None,420)
else:
    lum=[(math.cos(a)*r,math.sin(a)*r*.92,-.03+.03*math.sin(a*3),R) for a,r,R in [(i*.62+.2*math.sin(i*4),.155+.05*math.sin(i*2.3),.1+.035*math.sin(i*5.1)) for i in range(10)]]
    eyes=[(math.cos(a)*r,math.sin(a)*r,.075+.02*math.sin(a*5),R) for a,r,R in [(.5,.235,.03),(.85,.25,.021),(1.9,.24,.034),(2.7,.25,.02),(3.05,.225,.027),(4.1,.24,.024),(5.0,.245,.032),(5.35,.26,.018)]]
    def body(P):
        d=ell(P,(0,0,-.05),(.22,.21,.13)); 
        for x,y,z,R in lum: d=smin(d,ell(P,(x,y,z),(R,R,R*.85)),.045)
        for x,y,z,R in eyes: d=smin(d,np.linalg.norm(P-np.array((x,y,z-.012)),axis=-1)-R*1.35,.02)
        r=np.hypot(P[...,0],P[...,1]); th=np.arctan2(P[...,1],P[...,0]); tor=np.hypot(r-.142,(P[...,2]-.075)*.8)-.034-.011*np.sin(th*19+3*np.sin(th*2)); d=smin(d,tor,.03); d=smax(d,-(np.hypot(r,(P[...,2]-.16)*.75)-.122),.02)
        d=d+.02*fbm(P,11)-.02*(.25-np.abs(noise(P,20)))
        for x,y,z,R in eyes: d=np.minimum(d,np.linalg.norm(P-np.array((x,y,z+R*.35)),axis=-1)-R)
        return d
    v,t=mesh(body,(-.42,-.42,-.24),(.42,.42,.2),.0065); r=np.hypot(v[:,0],v[:,1]); k=np.tile(C('#a3201a'),(len(v),1)); k=mixc(k,np.tile(C('#5a0d12'),(len(v),1)),ss(0,.4,fbm(v,9))); k=mixc(k,np.tile(C('#d8574a'),(len(v),1)),ss(.1,.5,-fbm(v,9))*.8); k=mixc(k,np.tile(C('#2c0508'),(len(v),1)),ss(.04,0,np.abs(noise(v,24)))*.6); k=mixc(k,np.tile(C('#e08a78'),(len(v),1)),np.exp(-((r-.142)/.026)**2)*(v[:,2]>.05)*.8); k=mixc(k,np.tile(C('#090103'),(len(v),1)),ss(.122,.1,r)*(v[:,2]>-.12))
    for x,y,z,R in eyes: q=np.linalg.norm(v-np.array((x,y,z+R*.35)),axis=1); w=(q<R*1.03); k[w]=C('#e9dfc4'); k[w&(np.hypot(v[:,0]-x,(v[:,1]-y)*.6)<R*.3)&(v[:,2]>z+R*.6)]=C('#120204')
    parts['badan']=(v,t,k,None,None,1100)
    def ten(P):
        y=np.clip(P[...,1],0,1); rad=.058*(1-y)**.8+.006; x,z=P[...,0],P[...,2]; d=np.hypot(x,z)-rad*(1+.1*np.sin(y*70)*(1-y)); d=np.maximum(d,np.maximum(-P[...,1],P[...,1]-1))
        for i in range(13):
            u=.05+i*.07; R=.058*(1-u)**.8+.006
            for s in (-1,1): c=np.array((s*R*.48,u,R*.86)); q=P-c; rr=np.hypot(q[...,0],q[...,1]); d=smin(d,np.hypot(rr-R*.27,q[...,2])-R*.13,.004)
        return d+.004*fbm(P*np.array([1,.5,1]),26)
    v,t=mesh(ten,(-.08,-.02,-.08),(.08,1.02,.085),.0042); k=np.tile(C('#8f1a18'),(len(v),1)); R=.058*(1-np.clip(v[:,1],0,1))**.8+.006; k=mixc(k,np.tile(C('#4a0a10'),(len(v),1)),ss(0,.4,fbm(v*np.array([1,.4,1]),18))); k=mixc(k,np.tile(C('#d98a78'),(len(v),1)),ss(.35,.95,v[:,2]/R)*.85); parts['tentakel']=(v,t,k,None,None,260)
    hornpart('taring',[((0,0,0),(0,1,0),(0,0,1),.085,.0165,.28)])
# ---------- Blender ----------
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=sc.collection
def obj(n,v,t,c=None):
    m=bpy.data.meshes.new(n); m.from_pydata(v.tolist(),[],t.tolist()); m.update(); o=bpy.data.objects.new(n,m); col.objects.link(o)
    if c is not None: a=m.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.concatenate([c,np.ones((len(c),1))],1).astype('f4').ravel())
    b=bmesh.new(); b.from_mesh(m); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(m); b.free(); return o
GESER={n:np.array([(8. if which=='ferrox' else 3.)*(i+1),0,0]) for i,n in enumerate(parts)} if which in ('maut','darat','orang','seruduk','kelelawar','tungkai','jubah','ferrox') else {n:np.array([3.,0,0]) for n in ('karung','lengan')}
mh=bpy.data.materials.new('hi'); mh.use_nodes=True; N=mh.node_tree.nodes; Lk=mh.node_tree.links; N.clear()
A=N.new('ShaderNodeVertexColor'); A.layer_name='Col'; ao=N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=.45 if which in ('palang','ferrox') else .09 if which=='gumpal' else .014 if which=='tangan' else .05 if which in ('maut','kelelawar') else .09 if which in ('darat','orang','seruduk','tungkai','jubah') else .16; ao.samples=24; geo=N.new('ShaderNodeNewGeometry')
cr=N.new('ShaderNodeMapRange'); cr.inputs[1].default_value=.44; cr.inputs[2].default_value=.56; cr.inputs[3].default_value=.45; cr.inputs[4].default_value=1.65
m1=N.new('ShaderNodeVectorMath'); m1.operation='SCALE'; m2=N.new('ShaderNodeVectorMath'); m2.operation='SCALE'; pw=N.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=1.35; em=N.new('ShaderNodeEmission'); ou=N.new('ShaderNodeOutputMaterial')
Lk.new(A.outputs[0],m1.inputs[0]); Lk.new(geo.outputs['Pointiness'],cr.inputs[0]); Lk.new(cr.outputs[0],m1.inputs['Scale']); Lk.new(m1.outputs[0],m2.inputs[0]); Lk.new(ao.outputs['AO'],pw.inputs[0]); Lk.new(pw.outputs[0],m2.inputs['Scale']); Lk.new(m2.outputs[0],em.inputs[0]); Lk.new(em.outputs[0],ou.inputs[0])
hi=[];lo=[];names=list(parts)
for i,n in enumerate(names):
    v,t,c,lv,lt,tg=parts[n]
    if which in ('maut','darat','orang','seruduk','kelelawar','tungkai','jubah','ferrox'): v=v+GESER[n]; lv=lv if lv is None else lv+GESER[n]
    h=obj(n+'_h',v,t,c); h.data.materials.append(mh); h.data.polygons.foreach_set('use_smooth',[n not in ('besi','pilot','tanduk','gelang','gelangK')]*len(h.data.polygons)); hi.append(h); print(n,'hi',len(t),end=' ')
    if lv is not None: l=obj(n,lv,lt)
    else:
        l=obj(n,v,t); d=l.modifiers.new('d','DECIMATE'); d.ratio=tg/len(t); d.use_collapse_triangulate=True; bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(l.evaluated_get(bpy.context.evaluated_depsgraph_get())); l.modifiers.clear(); l.data=me
    l.data.polygons.foreach_set('use_smooth',[n not in ('besi','pilot','tanduk','gelang','gelangK')]*len(l.data.polygons)); a=l.data.attributes.new('part','INT','FACE'); a.data.foreach_set('value',[i]*len(l.data.polygons)); print('lo',len(l.data.polygons)); lo.append(l)
def sel(L,act): 
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active=act
sel(lo,lo[0]); bpy.ops.object.join(); L=lo[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.006,area_weight=.2,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
SZ=int(sys.argv[-2]); img=bpy.data.images.new('b',SZ*2,SZ*2); ml=bpy.data.materials.new('lo'); ml.use_nodes=True; ti=ml.node_tree.nodes.new('ShaderNodeTexImage'); ti.image=img; ml.node_tree.nodes.active=ti; L.data.materials.clear(); L.data.materials.append(ml)
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=6; sel(hi+[L],L); ce=.075 if which=='ferrox' else .06 if which=='palang' else .012 if which=='gumpal' else .0035 if which=='tangan' else .016 if which=='maut' else .009 if which in ('kelelawar','tungkai') else .024 if which=='jubah' else .013 if which=='seruduk' else .011 if which=='darat' else .009 if which=='orang' else .02
bpy.ops.object.bake(type='EMIT',use_selected_to_active=True,cage_extrusion=ce,max_ray_distance=ce*2.4,margin=6,use_clear=True)
px=np.array(img.pixels[:],'f4').reshape(SZ*2,SZ*2,4)[::-1,:,:3]; px=px.reshape(SZ,2,SZ,2,3).mean((1,3)); 
if which=='jubah':      # texel yang luput dari sorotan (hitam pekat) diisi warna kain terdekat
    from scipy.ndimage import distance_transform_edt
    b_=px.max(-1)<.055; print('texel diisi',b_.mean()); px=px[tuple(distance_transform_edt(b_,return_distances=False,return_indices=True))]
from PIL import Image
Image.fromarray((np.clip(px,0,1)*255).astype('u1')).save(f'{which}.png')
M=L.data; M.calc_loop_triangles(); uv=np.array([d.uv[:] for d in M.uv_layers[0].data]); pa=np.array([d.value for d in M.attributes['part'].data]); vco=np.array([v.co[:] for v in M.vertices]); ln=np.array([n.vector[:] for n in M.corner_normals]); lv=np.array([l.vertex_index for l in M.loops]); out={}
for i,n in enumerate(names):
    ls=np.array([l for tr in M.loop_triangles if pa[tr.polygon_index]==i for l in tr.loops]); key={};idx=[];P=[];U=[];Nn=[]
    for l in ls:
        k=(lv[l],round(uv[l][0],4),round(uv[l][1],4),*np.round(ln[l],1))
        if k not in key: key[k]=len(P); P.append(vco[lv[l]]); U.append(uv[l]); Nn.append(ln[l])
        idx.append(key[k])
    b=lambda a,t: base64.b64encode(np.array(a).astype(t).tobytes()).decode(); P=np.array(P)-GESER.get(n,0); s=float(np.abs(P).max()); out[n]=dict(s=s,p=b(P.ravel()/s*32767,'<i2'),u=b(np.clip(np.array(U).ravel(),0,1)*65535,'<u2'),n=b(np.array(Nn).ravel()*127,'i1'),i=b(idx,'<u2')); print(n,'verts',len(P),'tris',len(idx)//3)
json.dump(out,open(f'{which}.json','w')); 
import os; print(which,os.path.getsize(f'{which}.json'),'byte json',os.path.getsize(f'{which}.png'),'byte png')
