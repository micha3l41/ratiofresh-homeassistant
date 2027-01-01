VC=9
import heapq,json,sys,random
W,H=60,36
comp={} # name -> dict(pins={label:(c,r)}, body=(x0,y0,x1,y1), passtop)
pads={} # (c,r)->(comp,pin)
net={}  # (comp,pin)->net
def add(n,pins,body,passtop=False):
    comp[n]=dict(pins={str(k):v for k,v in pins.items()},body=body,passtop=passtop)
    for k,v in pins.items():
        assert v not in pads,(n,k,v,pads.get(v)); pads[v]=(n,str(k))
        assert 0<=v[0]<W and 0<=v[1]<H
def N(n,k,v): 
    assert str(k) in comp[n]['pins'],(n,k); net[(n,str(k))]=v
# J1
add('J1',{h:((7 if h%2 else 8),7+(h+1)//2) for h in range(1,31)},(5.7,6.2,9.3,23.8))
LEFT={1:2,5:4,11:7,13:8,15:9,17:10,19:11,21:12,27:19,29:20}
RIGHT={2:40,4:39,6:38,8:37,10:36,12:35,14:34,16:32,18:31,20:30,22:29,24:28,26:27,28:22,30:21}
SIG={2:'SENS',4:'LEDR',7:'K41',8:'MC',9:'MB',10:'MA',11:'5VA',12:'GND',19:'P2',20:'LED3',40:'RS',39:'GND',38:'E',37:'D7',36:'D6',35:'D5',34:'D4',32:'5VA',31:'GND',30:'S63',29:'S62',28:'S61',27:'P1K',22:'E2',21:'E1'}
for h,p in {**LEFT,**RIGHT}.items(): N('J1',h,SIG[p])
N('J1',23,'GND');N('J1',25,'GND')
# ESP
L_=['3V3','3V3b','RST',4,5,6,7,15,16,17,18,8,3,46,9,10,11,12,13,14,'5V','GND1']
R_=['GND2','TX','RX',1,2,42,41,40,39,38,37,36,35,0,45,48,47,21,20,19,'GND3','GND4']
d={str(k):(34,4+i) for i,k in enumerate(L_)};d.update({str(k):(44,4+i) for i,k in enumerate(R_)})
add('ESP',d,(33.5,0,44.5,27.5),True)
N('ESP','3V3','3V3');N('ESP','5V','5VE');N('ESP','GND1','GND');N('ESP','GND4','GND')
def act(n,top,chan):
    pins={10-i:(23,top+i) for i in range(10)};pins.update({11+i:(20,top+i) for i in range(10)})
    add(n,pins,(19.5,top-.5,23.5,top+9.5))
    N(n,10,'GND');N(n,1,'5VA');N(n,20,'5VA');N(n,19,'GND')
    rn='RN'+n[1]
    add(rn,{i+1:(25,top+i) for i in range(9)},(24.6,top-.5,25.4,top+8.5))
    N(rn,1,'GND')
    for i in range(8):
        a=8-i; x=chan.get(a); nn=f'{n}A{a}'
        N(n,a+1,nn);N(rn,i+2,nn)
        if x:
            g,out=x;r=f'R{g}';add(r,{'a':(27,top+1+i),'b':(31,top+1+i)},(27.6,top+.55+i,30.4,top+1.45+i))
            N(r,'a',nn);N(r,'b',f'G{g}');N('ESP',g,f'G{g}');N(n,19-a,out)
act('U2',5,{8:(4,'MA'),7:(5,'MB'),6:(6,'MC'),5:(7,'K41'),4:(15,'LEDR'),3:(16,'RS'),2:(17,'E'),1:(18,'D7')})
act('U3',16,{8:(8,'D6'),5:(9,'D5'),4:(10,'D4'),3:(11,'P1'),2:(12,'P2'),1:(13,'LED3')})
# U4
pins={i+1:(23,27+i) for i in range(8)};pins.update({16-i:(26,27+i) for i in range(8)})
add('U4',pins,(22.5,26.5,26.5,34.5));N('U4',1,'3V3');N('U4',8,'GND');N('U4',14,'GND')
for (s,a,y,g,pos) in [('S61',3,2,1,29),('S62',5,4,2,31),('S63',7,6,42,33)]:
    r='R'+s;add(r,{'a':(12,pos),'b':(16,pos)},(12.6,pos-.45,15.4,pos+.45));N(r,'a',s);N(r,'b',s+'i');N('U4',a,s+'i');N('U4',y,f'G{g}');N('ESP',g,f'G{g}')
for (s,a,y,g,pos) in [('E1',9,10,41,35),('E2',11,12,40,27)]:
    r='R'+s;add(r,{'a':(12,pos),'b':(16,pos)},(12.6,pos-.45,15.4,pos+.45));N(r,'a',s);N(r,'b',s+'i');N('U4',a,s+'i');N('U4',y,f'G{g}');N('ESP',g,f'G{g}')
# KSD Klemme
add('J4',{1:(3,30),2:(5,30)},(1.5,28.5,6.5,31.5));N('J4',1,'P1');N('J4',2,'P1K')
# Cs
def cap(n,a,b,na,nb,body): add(n,{'1':a,'2':b},body);N(n,1,na);N(n,2,nb)
cap('C2',(17,14),(17,16),'5VA','GND',(16.5,13.6,17.5,16.4))
cap('C3',(17,23),(17,25),'5VA','GND',(16.5,22.6,17.5,25.4))
cap('C4',(28,27),(28,29),'3V3','GND',(27.5,26.6,28.5,29.4))
cap('C5',(8,2),(9,2),'5VA','GND',(7.3,.8,9.7,3.2))
cap('C6',(12,2),(13,2),'5VA','GND',(11.3,.8,13.7,3.2))
# Versorgung
add('J3',{'+':(57,30),'-':(57,32)},(55.5,28.5,58.5,33.5));N('J3','+','5VIN');N('J3','-','GND')
add('D1',{'A':(54,30),'K':(50,30)},(50.8,29.5,53.2,30.5));N('D1','A','5VIN');N('D1','K','5VE')
cap('C1',(46,30),(46,32),'5VE','GND',(44,29,48,33))
cap('C7',(36,30),(36,32),'5VE','GND',(35.5,29.6,36.5,32.4))
# ADS
A=['VDD','GND','SCL','SDA','ADDR','ALRT','A0','A1','A2','A3']
add('ADS',{k:(52,8+i) for i,k in enumerate(A)},(51.3,7.3,58,17.7))
for k,v in dict(VDD='3V3',GND='GND',SCL='G47',SDA='G21',ADDR='GND',A0='AIN').items(): N('ADS',k,v)
N('ESP',47,'G47');N('ESP',21,'G21')
add('R1',{'a':(46,24),'b':(50,24)},(46.6,23.55,49.4,24.45));N('R1','a','SENS');N('R1','b','AIN')
add('R2',{'a':(52,24),'b':(56,24)},(52.6,23.55,55.4,24.45));N('R2','a','AIN');N('R2','b','GND')
cap('C8',(52,20),(54,20),'AIN','GND',(51.6,19.5,54.4,20.5))
add('D2',{'A':(48,14),'K':(48,10)},(47.5,10.6,48.5,13.4));N('D2','A','AIN');N('D2','K','3V3')
add('D3',{'A':(48,21),'K':(48,17)},(47.5,17.6,48.5,20.4));N('D3','A','GND');N('D3','K','AIN')
nets={}
for (n,k),v in net.items(): nets.setdefault(v,[]).append(comp[n]['pins'][k])
# blocked
blk=[set(),set()]
for n,c in comp.items():
    if c['passtop'] : continue
    x0,y0,x1,y1=c['body']
    for x in range(W):
        for y in range(H):
            if x0<=x<=x1 and y0<=y<=y1: blk[1].add((x,y))
for l in(0,1):
    for x in range(32,47):
        for y in range(0,4): blk[l].add((x,y))
for l in(0,1):
    for x in [*range(3),*range(W-3,W)]:
        for y in [*range(3),*range(H-3,H)]: blk[l].add((x,y))
pn={p:None for p in pads}
for (n,k),v in net.items(): pn[comp[n]['pins'][k]]=v
DIR=[(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]
def route(seed):
    random.seed(seed);hist={};use={};sol={}
    def cost(res,nt,pf):
        o=len([1 for z in use.get(res,()) if z!=nt]); return (1+hist.get(res,0))*(1+pf*o)
    order=sorted(nets,key=lambda v:(len(nets[v]),max(abs(a[0]-b[0])+abs(a[1]-b[1]) for a in nets[v] for b in nets[v])))
    pf=.6
    for it in range(140):
        for nt in order:
            for res in [r for r,s in use.items() if nt in s]: use[res].discard(nt)
            T=nets[nt];tree={(l,)+T[0] for l in(0,1)};left=set(T[1:]);edges=[];
            while left:
                D={};Q=[]
                for s in tree: D[s]=0;heapq.heappush(Q,(0,s))
                prev={};end=None;done=set()
                while Q:
                    dd,s=heapq.heappop(Q)
                    if s in done: continue
                    done.add(s);l,x,y=s
                    if (x,y) in left: end=s;break
                    for dx,dy in DIR:
                        u,v=x+dx,y+dy
                        if not(0<=u<W and 0<=v<H): continue
                        own=pn.get((u,v),0)
                        if (u,v) in pn:
                            if own!=nt: continue
                        elif (u,v) in blk[l]: continue
                        q=(l,u,v);c=(1.42 if dx and dy else 1)*cost(q,nt,pf)*(1.1 if l else 1)
                        if dx and dy: c*= (1 if not use.get((l,x+dx/2,y+dy/2),set())-{nt} else 1+pf*2+hist.get((l,x+dx/2,y+dy/2),0))
                        if dd+c<D.get(q,1e9): D[q]=dd+c;prev[q]=s;heapq.heappush(Q,(dd+c,q))
                    if (x,y) in pn or (x,y) not in blk[1-l]:
                        q=(1-l,x,y);vc=.5 if (x,y) in pn else VC*cost(q,nt,pf)
                        if dd+vc<D.get(q,1e9): D[q]=dd+vc;prev[q]=s;heapq.heappush(Q,(dd+vc,q))
                if not end: return None,nt
                left.discard(end[1:]);p=[end];s=end
                while s in prev: s=prev[s];p.append(s)
                edges.append(p[::-1])
                for s in p:
                    tree.add(s)
                    if s[1:] in pn: tree.add((1-s[0],)+s[1:])
            sol[nt]=edges
            for p in edges:
                for s in p: use.setdefault(s,set()).add(nt)
                for a,b in zip(p,p[1:]):
                    if a[0]==b[0] and a[1]!=b[1] and a[2]!=b[2]: use.setdefault((a[0],(a[1]+b[1])/2,(a[2]+b[2])/2),set()).add(nt)
        bad=[r for r,s in use.items() if len(s)>1]
        if not bad: return sol,it
        for r in bad: hist[r]=hist.get(r,0)+.6
        pf=min(pf*1.15,40)
        if it%20==0 or it==139: print(it,len(bad),sorted((r,sorted(x)) for r,x in use.items() if len(x)>1)[:14],file=sys.stderr)
    return None,len(bad)
if __name__=='__main__':
    for sd in range(1):
        s,i=route(sd);print('Ergebnis',bool(s),i)
        if s: json.dump(s,open('sol.json','w'));break
    if s:
        ln=[0,0]
        for n,e in s.items():
            for p in e:
                for a,b in zip(p,p[1:]): ln[a[0]]+=a[0]==b[0]
        print('Segmente unten/oben',ln,len(nets))
