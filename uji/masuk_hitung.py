import numpy as np
BR=h=open(__file__.replace('uji/masuk_hitung.py','index.html')).read().split('\n')
def tertutup(P):
    """tiap sisi dipakai dua kali = bentuk tertutup, jadi punya bagian dalam"""
    q=np.round(P.reshape(-1,3)*2000).astype(np.int64); _,i=np.unique(q,axis=0,return_inverse=True); i=i.reshape(-1,3); i=i[(i[:,0]!=i[:,1])&(i[:,1]!=i[:,2])&(i[:,0]!=i[:,2])]; e=np.sort(np.concatenate([i[:,[0,1]],i[:,[1,2]],i[:,[2,0]]]),1); _,c=np.unique(e,axis=0,return_counts=True); return len(c)>0 and (c%2==0).mean()>.97
def titik(P,r=.03):
    A,B,C=P[:,0],P[:,1],P[:,2]; L=np.max([np.linalg.norm(B-A,axis=1),np.linalg.norm(C-A,axis=1),np.linalg.norm(C-B,axis=1)],0); n=np.clip(np.ceil(L/r),1,60).astype(int); o=[P.reshape(-1,3)]
    for k in np.unique(n):
        m=n==k; u=[(i/k,j/k) for i in range(k+1) for j in range(k+1-i)]; u=np.array(u); o.append((A[m][:,None]+(B-A)[m][:,None]*u[None,:,:1]+(C-A)[m][:,None]*u[None,:,1:]).reshape(-1,3))
    o=np.concatenate(o); _,i=np.unique(np.round(o*200).astype(np.int64),axis=0,return_index=True); return o[i]
def dalam(Q,P):
    d=np.array([.8713,.3307,.3626]); d/=np.linalg.norm(d); e1=P[:,1]-P[:,0]; e2=P[:,2]-P[:,0]; pv=np.cross(d,e2); det=(e1*pv).sum(1); ok=np.abs(det)>1e-12; e1,e2,pv,det,A=e1[ok],e2[ok],pv[ok],det[ok],P[ok,0]; r=np.zeros(len(Q),bool)
    for s in range(0,len(Q),400):
        tv=Q[s:s+400,None]-A; u=(tv*pv).sum(2)/det; qv=np.cross(tv,e1); v=(qv*d).sum(2)/det; t=(qv*e2).sum(2)/det; r[s:s+400]=(((u>=0)&(v>=0)&(u+v<=1)&(t>1e-9)).sum(1)%2)==1
    return r
def jarak(Q,P):
    A,B,C=P[:,0],P[:,1],P[:,2]; o=np.full(len(Q),9.)
    n=np.cross(B-A,C-A); ln=np.linalg.norm(n,axis=1); ok=ln>1e-12; A,B,C,n=A[ok],B[ok],C[ok],n[ok]/ln[ok][:,None]
    for s in range(0,len(Q),300):
        q=Q[s:s+300,None]; h=((q-A)*n).sum(2); p=q-h[...,None]*n; i=np.ones(h.shape,bool)
        for a,b in ((A,B),(B,C),(C,A)): i&=(np.cross(b-a,p-a)*n).sum(2)>=-1e-9
        d=np.where(i,np.abs(h),9.)
        for a,b in ((A,B),(B,C),(C,A)): ab=b-a; t=np.clip(((q-a)*ab).sum(2)/np.maximum((ab*ab).sum(1),1e-12),0,1); d=np.minimum(d,np.linalg.norm(q-a-t[...,None]*ab,axis=2))
        o[s:s+300]=d.min(1)
    return o
def jalan(S,AMB,CARI=(),batas=80):
    total=0
    for k,L in enumerate(S):
        M=[]
        for o in L:
            P=np.array(o['p']).reshape(-1,3,3); M.append((o['t'],o['r'],P,P.min((0,1)),P.max((0,1)),None))
        tt=[tertutup(m[2]) for m in M]; lo=np.array([m[3] for m in M]); hi=np.array([m[4] for m in M]); H={}; Tk=[None]*len(M)
        for b in range(len(M)):
            if not tt[b]: continue
            cand=np.where(((lo<hi[b]-AMB)&(hi>lo[b]+AMB)).all(1))[0]
            for a in cand:
                if a==b or M[a][0]==M[b][0] or M[a][1]==M[b][1]: continue
                if CARI and not any(c in M[a][0] or c in M[b][0] for c in CARI): continue
                if (M[a][4]-M[a][3]).max()>14: continue
                if Tk[a] is None: Tk[a]=titik(M[a][2])
                Q=Tk[a]; m=((Q>lo[b]+AMB)&(Q<hi[b]-AMB)).all(1)
                if not m.any(): continue
                Q=Q[m]; Q=Q[dalam(Q,M[b][2])]
                if not len(Q): continue
                d=jarak(Q,M[b][2]); i=d.argmax()
                if d[i]<AMB: continue
                key=(M[a][0],M[b][0]); c=H.get(key)
                if c is None or d[i]>c[0]: H[key]=(d[i],Q[i],(c[2] if c else 0)+int((d>=AMB).sum()))
                else: H[key]=(c[0],c[1],c[2]+int((d>=AMB).sum()))
        print(f'== stasiun {k}: {len(H)} pasangan'); total+=len(H)
        for (a,b),(d,q,n) in sorted(H.items(),key=lambda x:-x[1][0])[:batas]: print('  %5.1f cm  %-28s di dalam %-28s titik %4d  di %s'%(d*100,a,b,n,np.round(q,2).tolist()))
    return total
