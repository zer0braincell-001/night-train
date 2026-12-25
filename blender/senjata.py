# Senapan panjang satu peluru (kokang) dan alat kejut rakitan. Memakai alat bangun, bahan, dan cara panggang yang sama dengan senapan.py.
# Sumbu three.js: y atas, moncong ke -z. Gagang keduanya sama letak dan tebalnya dengan senapan dua laras, jadi jari tidak perlu diatur ulang.
import os
SRC=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'senapan.py')).read()
exec(SRC[:SRC.index('BY=.028')])
K.update(kayu='#4d2e18',tua='#2c1b10',tembaga='#d9824c',kaca='#9fb7ae',karet='#1c1a19',keramik='#cfc7ae',label='#b99a4a',seng='#7d8482',cap='#7a1f14')
GAGANG=[((0,.004,.112),.0185,.0225),((0,-.018,.140),.0190,.0215),((0,-.045,.164),.0198,.0215)]
def bedil():
    Y=.030
    lathe([(.0072,-.020),(.0072,.0),(.0150,.002),(.0152,-.05),(.0126,-.11),(.0108,-.30),(.0094,-.60),(.0092,-.700),(.0112,-.704),(.0112,-.722),(.0088,-.726),(.0052,-.726),(.0050,-.70)],0,Y,'biru',(32,12)); lathe([(.0051,-.702),(.0001,-.7015)],0,Y,'gelap',(16,8))
    # rumah kokang: tabung terbuka di atas, dengan jalur gagang kokang
    def rumah(b,hi):
        n=22 if hi else 9; V=[]
        for z in (.004,.012,.030,.060,.082,.104):
            R=[]
            for k in range(n+1): a=math.radians(62)+(k/n)*math.radians(296-60); r=.0178; R.append(b.verts.new((r*math.sin(a),Y+r*math.cos(a),z)))
            V.append(R)
        for A,B in zip(V,V[1:]):
            for k in range(n): b.faces.new((A[k],A[k+1],B[k+1],B[k]))
        bmesh.ops.solidify(b,geom=b.faces[:],thickness=.0032)
    bm2(rumah,'baja'); lathe([(.0090,.002),(.0182,.004),(.0182,-.014),(.0150,-.018)],0,Y,'baja'); lathe([(.0186,.100),(.0186,.122),(.0150,.128),(.0110,.128)],0,Y,'baja')
    lathe([(.0100,.004),(.0001,.0035)],0,Y,'gelap',(16,8))
    # kayu: dari bawah laras sampai popor
    loft([((0,.0180,-.395),.0095,.0100,(0,1,0)),((0,.0165,-.385),.0150,.0150,(0,1,0)),((0,.0135,-.330),.0182,.0180,(0,1,0)),((0,.0100,-.220),.0232,.0215,(0,1,0)),((0,.0080,-.120),.0252,.0232,(0,1,0)),((0,.0060,-.030),.0248,.0240,(0,1,0)),((0,.0040,.050),.0238,.0235,(0,1,0)),((0,.0030,.100),.0205,.0230,(0,1,0)),((0,-.0060,.128),.0190,.0215,(0,.9,.35)),((0,-.0260,.156),.0194,.0215,(0,.8,.6)),((0,-.0400,.186),.0205,.0270,(0,.93,.36)),((0,-.0450,.225),.0215,.0370,(0,1,.12)),((0,-.0500,.290),.0225,.0460,(0,1,.05)),((0,-.0560,.352),.0225,.0540,(0,1,0))],'kayu',(36,12),2.4)
    loft([((0,-.0560,.351),.0232,.0550,(0,1,0)),((0,-.0560,.360),.0236,.0555,(0,1,0)),((0,-.0560,.366),.0215,.0530,(0,1,0))],'baja',(32,10),2.4)
    for z,w,h,y in ((-.150,.0262,.0262,.0135),(-.355,.0196,.0232,.0190)): loft([((0,y,z-.007),w,h,(0,1,0)),((0,y,z+.007),w,h,(0,1,0))],'baja',(32,12),2.5)
    for i in range(7):
        for s in (-1,1): box((s*.0236,.0050,-.205-i*.013),(.005,.013,.0026),'gelap',.0008,(0,0,s*.4),True)
    for q in range(5): ring((0,-.012-q*.0050,.132+q*.0072),.0218,.0030,'pita',(math.pi/2-.62+.1*math.sin(q*2.3)+math.pi/2,0,0),((32,8),(12,4)))
    # pelatuk dan pelindungnya
    pipe([(0,-.018,.040),(0,-.040,.046),(0,-.0545,.066),(0,-.0535,.092),(0,-.036,.112),(0,-.020,.118)],.0030,'baja',(36,10),(10,5)); pipe([(0,-.012,.078),(0,-.028,.073),(0,-.041,.068)],.0026,'kuning',(18,3),(8,4))
    # bidikan: daun belakang dengan takik, bilah depan dalam cincin
    box((0,Y+.0165,-.060),(.018,.004,.030),'baja',.001); 
    for s in (-1,1): box((s*.0058,Y+.0225,-.050),(.0052,.0105,.004),'baja',.0008)
    box((0,Y+.0130,-.706),(.0032,.016,.010),'baja',.0008); ball((0,Y+.0215,-.706),.0030,'kuning'); ring((0,Y+.0185,-.706),.0125,.0016,'baja',(0,0,0),((28,8),(12,4)))
    # tali kulit yang kendur di bawah
    ring((0,-.0085,-.300),.0085,.0018,'baja',(0,math.pi/2,0)); 
    for s,x in ((1,.0),): pipe([(x,-.017,-.300),(x+.004,-.050,-.215),(x+.006,-.078,-.080),(x+.005,-.098,.090),(x+.002,-.104,.230),(x,-.100,.290)],.0050,'kulit',(44,12),(10,5))
def kunci():                                            # batang kokang; sumbunya di titik nol, gagangnya ke kanan
    lathe([(.0001,-.006),(.0098,-.004),(.0112,.000),(.0112,.070),(.0104,.074),(.0106,.076),(.0106,.126),(.0135,.128),(.0140,.134),(.0140,.150),(.0118,.156),(.0060,.158),(.0060,.163),(.0001,.164)],0,0,'baja',(28,11)); ring((0,0,.142),.0140,.0011,'gelap',(0,0,0),((28,8),(11,4))); lathe([(.0070,-.0062),(.0001,-.0066)],0,0,'kuning',(16,8),True)
    pipe([(.006,.0,.066),(.020,-.002,.067),(.033,-.008,.068),(.043,-.018,.070)],.0046,'baja',(24,6),(12,6)); ball((.0475,-.024,.0712),.0098,'baja'); box((0,.0112,.030),(.005,.004,.046),'baja',.001)
def pelor():                                            # pantat di titik nol, ujung ke -z
    lathe([(.0001,0),(.0076,0),(.0076,-.0018),(.0064,-.0026),(.0070,-.0040),(.0068,-.0360),(.0050,-.0420),(.0048,-.0490)],0,0,'kuning',(20,9)); lathe([(.0047,-.0480),(.0046,-.0580),(.0034,-.0680),(.0010,-.0745),(.0001,-.0750)],0,0,'tembaga',(20,9))
def kelongsong():
    lathe([(.0001,0),(.0076,0),(.0076,-.0018),(.0064,-.0026),(.0070,-.0040),(.0068,-.0360),(.0050,-.0420),(.0048,-.0490)],0,0,'kuning',(20,9)); lathe([(.0047,-.0485),(.0001,-.0440)],0,0,'gelap',(16,8))
def kejut():
    # badan kayu berpelat kuningan, kumparan tembaga di tengah, dua tanduk di depan
    loft([((0,.018,.118),.0190,.0200,(0,1,0)),((0,.020,.110),.0290,.0290,(0,1,0)),((0,.021,.080),.0310,.0320,(0,1,0)),((0,.021,.018),.0310,.0320,(0,1,0)),((0,.021,.008),.0285,.0295,(0,1,0))],'kayu',(36,14),3.4)
    for z in (.104,.022): loft([((0,.021,z-.005),.0322,.0332,(0,1,0)),((0,.021,z+.005),.0322,.0332,(0,1,0))],'kuning',(36,14),3.4)
    lathe([(.0220,.010),(.0220,-.004),(.0170,-.006),(.0170,-.118),(.0225,-.120),(.0225,-.134),(.0190,-.138),(.0001,-.138)],0,.021,'karet',(32,14))
    def kump(b,hi):                                     # lilitan: satu tabung bergelombang, jelas terbaca sebagai kawat
        n=11; s=30 if hi else 14; V=[]
        for i in range(n*(6 if hi else 2)+1):
            u=i/(6 if hi else 2); r=.0238+.0016*(math.cos(u*2*math.pi) if hi else (1 if i%2==0 else -1)); z=-.010-u*(.104/n); V.append([b.verts.new((r*math.cos(k/s*6.2832),.021+r*math.sin(k/s*6.2832),z)) for k in range(s)])
        for A,B in zip(V,V[1:]):
            for k in range(s): b.faces.new((A[k],A[(k+1)%s],B[(k+1)%s],B[k]))
    bm2(kump,'tembaga')
    for s in (-1,1):
        x=s*.0135; lathe([(.0001,-.136),(.0088,-.137),(.0098,-.143),(.0070,-.147),(.0092,-.152),(.0070,-.157),(.0086,-.162),(.0050,-.168)],x,.021,'keramik',(22,10)); pipe([(x,.021,-.160),(x,.021,-.185),(x+s*.0045,.0225,-.200),(x+s*.0035,.0245,-.216),(x-s*.0020,.0255,-.228)],.0026,'kuning',(26,7),(10,5)); ball((x-s*.0022,.0256,-.2295),.0042,'tembaga')
        pipe([(s*.0290,.036,.030),(s*.0375,.044,.004),(s*.0365,.046,-.045),(s*.0300,.040,-.095),(s*.0190,.032,-.130)],.0026,'cap' if s>0 else 'karet',(36,10),(10,5)); cyl((s*.0305,.036,.034),.0050,.006,'kuning',(0,0,math.pi/2),bev=.001,seg=(16,7))
    # enam dudukan lampu di punggung alat, menghadap pemegangnya
    box((0,.0545,.064),(.044,.0045,.062),'karet',.0015)
    for i in range(6): x=(-.011,.011)[i%2]; z=.044+(i//2)*.0195; ring((x,.0570,z),.0062,.0016,'kuning',(math.pi/2,0,0),((20,8),(9,4)))
    # tabung kaca hampa di samping kiri: berpendar di permainan
    lathe([(.0001,.020),(.0070,.021),(.0078,.026),(.0078,.034)],-.0395,.010,'karet',(18,8)); lathe([(.0078,.086),(.0078,.094),(.0070,.098),(.0001,.099)],-.0395,.010,'kuning',(18,8))
    # gagang kulit, sama letaknya dengan senapan
    u=(0,.68,.73); G=GAGANG+[((0,-.074,.186),.0205,.0220),((0,-.098,.205),.0215,.0235),((0,-.106,.211),.0190,.0205)]; loft([(p,w,h,u if i else (0,.9,.43)) for i,(p,w,h) in enumerate(G)],'kulit',(32,12),2.2)
    for q in range(6): p=Vector((0,.004,.112)).lerp(Vector((0,-.106,.211)),.30+q*.105); ring(p,.0212,.0022,'tua',(math.pi/2-.84+math.pi/2,0,0),((32,8),(12,4)))
    pipe([(0,-.010,.050),(0,-.036,.054),(0,-.0505,.070),(0,-.0500,.094),(0,-.034,.113),(0,-.018,.119)],.0028,'kuning',(36,10),(10,5)); cyl((0,-.022,.082),.0050,.014,'cap',(math.pi/2-.2,0,0),bev=.0015,seg=(18,8))
    pipe([(0,-.104,.214),(.004,-.128,.226),(.018,-.150,.245),(.030,-.190,.250),(.030,-.260,.240)],.0036,'karet',(30,9),(10,5))
def baterai():                                          # sel kering: tabung seng berlabel kertas, tutup aspal, kutub karbon bertopi kuningan. Tegak, alas di y=0
    def tb(pr,c,seg=(36,13),only=None):
        def fn(b,hi):
            s=seg[0] if hi else seg[1]; V=[[b.verts.new((r*math.cos(k/s*6.2832),y,-r*math.sin(k/s*6.2832))) for k in range(s)] for r,y in pr]
            for A,B in zip(V,V[1:]):
                for k in range(s): b.faces.new((A[k],A[(k+1)%s],B[(k+1)%s],B[k]))
        bm2(fn,c,only)
    tb([(.0001,0),(.0300,0),(.0325,.003),(.0325,.014)],'seng'); tb([(.0331,.012),(.0331,.092)],'label'); tb([(.0325,.090),(.0325,.104),(.0300,.107),(.0001,.107)],'karet'); tb([(.0110,.106),(.0110,.116),(.0090,.119),(.0001,.119)],'kuning')
    tb([(.0334,.030),(.0334,.046)],'cap',only=True); tb([(.0334,.066),(.0334,.070)],'cap',only=True)
    pipe([(.024,.106,0),(.025,.118,0),(.031,.124,.004),(.036,.112,.010)],.0022,'kuning',(18,6),(8,4))
def jarum():                                            # anak panah kait yang ditembakkan alat kejut
    lathe([(.0001,.0),(.0036,.0),(.0036,-.016),(.0012,-.020),(.0010,-.034),(.0001,-.040)],0,0,'kuning',(14,7))
for n,f in (('bedil',bedil),('kunci',kunci),('pelor',pelor),('kelongsong',kelongsong),('kejut',kejut),('baterai',baterai),('jarum',jarum)): part(n,f)
exec(SRC[SRC.index('# ---------- bahan & panggang'):].replace('senapan.j','senjata.j').replace('SZ=512','SZ=768'))
