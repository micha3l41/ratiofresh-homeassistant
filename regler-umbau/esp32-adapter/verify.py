import json,route as r
S=json.load(open('sol.json'));own={};dg={};via=set()
for n,ps in S.items():
    par={}
    def f(a):
        while par.setdefault(a,a)!=a:a=par[a]
        return a
    for p in ps:
        p=[tuple(q) for q in p]
        for q in p:
            assert own.setdefault(q,n)==n,('kurz',q); xy=q[1:]
            if xy in r.pads: assert r.pn[xy]==n,(q,n); par[f(q)]=f((9,)+xy)
            else: assert xy not in r.blk[q[0]]
        for a,b in zip(p,p[1:]):
            par[f(a)]=f(b)
            if a[0]!=b[0]:
                assert a[1:]==b[1:]
                if a[1:] not in r.pads: via.add(a[1:])
            else:
                assert max(abs(a[1]-b[1]),abs(a[2]-b[2]))==1
                if a[1]!=b[1] and a[2]!=b[2]: k=(a[0],a[1]+b[1],a[2]+b[2]);assert dg.setdefault(k,(n,))==(n,),k
    assert len({f((9,)+t) for t in r.nets[n]})==1,n
# Gehaeuseueberlappung
B=[(n,c['body']) for n,c in r.comp.items()]
for i,(n,a) in enumerate(B):
    for m,b in B[i+1:]:
        if a[0]<b[2] and b[0]<a[2] and a[1]<b[3] and b[1]<a[3]: print('Ueberlappung',n,m)
print('OK Netze',len(S),'Pins',sum(map(len,r.nets.values())),'Seitenwechsel',len(via))
