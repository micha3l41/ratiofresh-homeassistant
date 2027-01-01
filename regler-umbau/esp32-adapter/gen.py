import html
def T(x,y,s,a='start',z=13,w=400,c=''): return f'<text x="{x}" y="{y}" text-anchor="{a}" font-size="{z}" font-weight="{w}" {c}>{html.escape(s)}</text>'
def L(*p): return '<polyline points="'+' '.join(f'{x},{y}' for x,y in p)+'"/>'
def R(x,y,w,h,f='var(--part)'): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{f}"/>'
def dot(x,y): return f'<circle cx="{x}" cy="{y}" r="3" fill="currentColor"/>'
def gnd(x,y): return L((x-7,y),(x+7,y))+L((x-4,y+4),(x+4,y+4))+L((x-1.5,y+8),(x+1.5,y+8))
def svg(w,h,b,l): return f'<div class="scroll"><svg viewBox="0 0 {w} {h}" role="img" aria-label="{l}"><g fill="none" stroke="currentColor" stroke-width="1.5">{b[0]}</g><g fill="currentColor">{b[1]}</g></svg></div>'
def act(name,rows,note):
    g=t='';P=74;y0=74;H=y0+P*8+30
    g+=R(330,28,130,H-50,'var(--chip)');t+=T(395,50,name,'middle',15,700)
    for i,r in enumerate(rows):
        y=y0+i*P+8
        pa=2+i;pb=18-i
        t+=T(336,y+4,f'{pa}')+T(360,y+4,f'A{i+1}')+T(454,y+4,f'{pb}','end')+T(430,y+4,f'B{i+1}','end')
        if not r:
            g+=L((330,y),(250,y),(250,y+10))+R(242,y+10,16,28)+L((250,y+38),(250,y+44))+gnd(250,y+44);t+=T(470,y+4,'frei')+T(264,y+29,'10 kΩ',z=12);continue
        io,pic,fn,x=r
        g+=L((92,y),(130,y))+R(130,y-8,60,16)+L((190,y),(330,y))+L((250,y),(250,y+10))+R(242,y+10,16,28)+L((250,y+38),(250,y+44))+gnd(250,y+44)+dot(250,y)
        t+=T(86,y+5,f'GPIO {io}','end',14,700)+T(160,y+4,'1 kΩ','middle',12)+T(264,y+29,'10 kΩ',z=12)
        if x: g+=L((460,y),(480,y))+R(480,y-11,80,22)+L((560,y),(580,y)); t+=T(520,y+4,'KSD301','middle',12)+T(520,y+25,'Öffner','middle',12)
        else: g+=L((460,y),(580,y))
        t+=T(588,y+1,f'PIC {pic}',z=14,w=700)+T(588,y+18,fn,z=12)
    t+=T(395,H-32,'1, 20 an 5V_A','middle',12)+T(395,H-46,'10, 19 an GND','middle',12)
    return svg(730,H,(g,t),note)
U2=[(18,37,'LCD D7',0),(17,38,'LCD E',0),(16,40,'LCD RS',0),(15,4,'rote LED',0),(7,7,'Relais K41',0),(6,8,'CD4051 C',0),(5,9,'CD4051 B',0),(4,10,'CD4051 A',0)]
U3=[(13,20,'grüne LED 3',0),(12,19,'Pumpe 2 Zirkulation',0),(11,27,'Pumpe 1 Warmwasser',1),(10,34,'LCD D4',0),(9,35,'LCD D5',0),None,None,(8,36,'LCD D6',0)]
def hc():
    g=t='';rows=[(28,'Taste S61',3,2,1),(29,'Taste S62',5,4,2),(30,'Taste S63',7,6,42),(21,'Klemme E1',9,10,41),(22,'Klemme E2',11,12,40)]
    g+=R(330,28,130,340,'var(--chip)');t+=T(395,50,'U4 CD74HC4050E','middle',13,700)
    for i,(p,f,a,yy,io) in enumerate(rows):
        y=84+i*44
        g+=L((130,y),(190,y))+R(190,y-8,60,16)+L((250,y),(330,y))+L((460,y),(580,y))
        t+=T(122,y-1,f'PIC {p}','end',14,700)+T(122,y+15,f,'end',12)+T(220,y+4,'1 kΩ','middle',12)+T(336,y+4,str(a))+T(360,y+4,f'{i+1}A')+T(454,y+4,str(yy),'end')+T(430,y+4,f'{i+1}Y','end')+T(588,y+5,f'GPIO {io}',z=14,w=700)
    y=304;g+=L((330,y),(300,y),(300,y+10))+gnd(300,y+10);t+=T(336,y+4,'14')+T(360,y+4,'6A')+T(454,y+4,'15','end')+T(430,y+4,'6Y','end')+T(470,y+4,'frei')
    t+=T(395,336,'1 an 3V3','middle',12)+T(395,352,'8 an GND','middle',12)
    return svg(730,385,(g,t),'Tasten und Klemmen E1 und E2 über U4 an den ESP32')
def ads():
    g=t='';y=130
    t+=T(86,y+5,'PIC 2','end',14,700)+T(86,y+22,'Fühler','end',12)
    g+=L((92,y),(120,y))+R(120,y-8,70,16)+L((190,y),(480,y));t+=T(155,y+4,'100 kΩ','middle',12)
    g+=dot(230,y)+L((230,y),(230,y+20))+R(222,y+20,16,40)+L((230,y+60),(230,y+72))+gnd(230,y+72);t+=T(214,y+45,'100 kΩ','end',12)
    g+=dot(300,y)+L((300,y),(300,y+36))+L((288,y+36),(312,y+36))+L((288,y+43),(312,y+43))+L((300,y+43),(300,y+72))+gnd(300,y+72);t+=T(318,y+45,'100 nF',z=12)
    def dio(x,yt): return f'<polygon points="{x-8},{yt+16} {x+8},{yt+16} {x},{yt+2}" fill="currentColor"/>'+L((x-8,yt+2),(x+8,yt+2))
    g+=dot(380,y)+L((380,y),(380,y-26))+dio(380,y-44)+L((380,y-42),(380,y-66));t+=T(380,y-72,'3V3','middle',14,700)+T(394,y-32,'BAT43',z=12)
    g+=L((380,y),(380,y+28))+dio(380,y+28)+L((380,y+44),(380,y+72))+gnd(380,y+72);t+=T(394,y+42,'BAT43',z=12)
    g+=R(480,40,120,190,'var(--chip)');t+=T(540,62,'ADS1115','middle',15,700)+T(486,y+4,'A0')
    for k,(n,to) in enumerate([('VDD','3V3'),('SDA','GPIO 21'),('SCL','GPIO 47'),('GND','GND'),('ADDR','GND')]):
        yy=88+k*30;g+=L((600,yy),(630,yy));t+=T(594,yy+4,n,'end')+T(636,yy+5,to,z=14,w=700)
    return svg(730,250,(g,t),'Fühlersignal über Spannungsteiler an den ADS1115')
def pwr():
    g=t='';y=60
    t+=T(20,y-14,'Steckernetzteil 5 V / 2 A',z=14,w=700)+T(20,y+5,'+')
    g+=L((34,y),(210,y))+f'<polygon points="210,{y-9} 210,{y+9} 228,{y}" fill="currentColor"/>'+L((228,y-9),(228,y+9))+L((228,y),(500,y));t+=T(219,y-16,'1N5819','middle',12)
    for x,n in((310,'470 µF'),(400,'100 nF')):
        g+=dot(x,y)+L((x,y),(x,y+24))+L((x-12,y+24),(x+12,y+24))+L((x-12,y+31),(x+12,y+31))+L((x,y+31),(x,y+50))+gnd(x,y+50);t+=T(x+17,y+33,n,z=12)
    t+=T(296,y+20,'+','end',13)+T(508,y+5,'ESP32 Pin 5V',z=14,w=700)
    y=190
    t+=T(20,y-14,'PIC 11 und 32',z=14,w=700);g+=L((20,y),(500,y))
    for x,n in((220,'2 × 10 µF'),(370,'2 × 100 nF')):
        g+=dot(x,y)+L((x,y),(x,y+24))+L((x-12,y+24),(x+12,y+24))+L((x-12,y+31),(x+12,y+31))+L((x,y+31),(x,y+50))+gnd(x,y+50);t+=T(x+17,y+33,n,z=12)
    t+=T(206,y+20,'+','end',13)+T(508,y+5,'5V_A: nur U2, U3',z=14,w=700)
    y=300
    t+=T(20,y-14,'PIC 12 und 31, Netzteil minus, PIC 39 (LCD R/W)',z=14,w=700);g+=L((20,y),(500,y),(500,y+10))+gnd(500,y+10);t+=T(516,y+5,'gemeinsame GND',z=14,w=700)
    y=355
    t+=T(20,y-14,'ESP32 Pin 3V3',z=14,w=700);g+=L((20,y),(500,y));t+=T(508,y+5,'U4 und ADS1115',z=14,w=700)+T(220,y+18,'je 100 nF direkt am Baustein nach GND',z=12)
    return svg(730,385,(g,t),'Versorgung: ESP32 aus eigenem Netzteil, U2 und U3 aus der Reglerplatine')

# --- Steckplatine: Spalten 0..6 (DIP 0/6, Wanne 2/3), Reihen 1..20, Wanne Reihe 2..16
LEFT={1:2,5:4,11:7,13:8,15:9,17:10,19:11,21:12,27:19,29:20}
RIGHT={2:40,4:39,6:38,8:37,10:36,12:35,14:34,16:32,18:31,20:30,22:29,24:28,26:27,28:22,30:21}
MAP={**LEFT,**RIGHT}
NET={2:('Fühlersignal','100 kΩ zum ADS1115 A0'),40:('LCD RS','U3 Pin 17'),39:('LCD R/W','GND'),38:('LCD E','U3 Pin 18'),4:('rote LED','U2 Pin 15'),37:('LCD D7','U3 Pin 13'),36:('LCD D6','U3 Pin 14'),7:('Relais K41','U2 Pin 16'),35:('LCD D5','U3 Pin 15'),8:('CD4051 C','U2 Pin 11'),34:('LCD D4','U3 Pin 16'),9:('CD4051 B','U2 Pin 12'),32:('5V_A','5V_A'),10:('CD4051 A','U2 Pin 13'),31:('GND','GND'),11:('5V_A','5V_A'),30:('Taste S63','1 kΩ zu U4 Pin 7'),12:('GND','GND'),29:('Taste S62','1 kΩ zu U4 Pin 5'),28:('Taste S61','1 kΩ zu U4 Pin 3'),27:('Pumpe 1 Warmwasser','KSD301, dann U2 Pin 18'),19:('Pumpe 2 Zirkulation','U2 Pin 17'),22:('Klemme E2','1 kΩ zu U4 Pin 11'),20:('grüne LED 3','U2 Pin 14'),21:('Klemme E1','1 kΩ zu U4 Pin 9')}
for nm,rr in(('U2',U2),('U3',U3)):
    for i,q in enumerate(rr):
        if q: NET[q[1]]=(NET[q[1]][0],('KSD301, dann ' if q[3] else '')+f'{nm} Pin {18-i}')
def hp(h): return (2 if h%2 else 3,(h+1)//2+1)
def dp(p): return (0,p) if p<=20 else (6,41-p)
def path(h):
    (x,r),(X,R_)=hp(h),dp(MAP[h])
    if r==R_: return [(x,r),(X,R_)]
    if h in(27,28): c=1 if h==27 else 4; return [(x,r),(c,r),(c,R_),(X,R_)]
    if h in(29,30): return [(x,r),(x,R_),(X,R_)]
    return [(x,r),(4,r),(5,R_),(X,R_)]
WIRES={h:path(h) for h in MAP}; WIRES[99]=[(2,12),(2,14)]
def check():
    def pts(p):
        o=[]
        for (a,b),(c,d) in zip(p,p[1:]):
            for i in range(201): o.append((a+(c-a)*i/200,b+(d-b)*i/200))
        return o
    P_={h:pts(p) for h,p in WIRES.items()};best=9
    ks=list(P_)
    for i,a in enumerate(ks):
        for b in ks[i+1:]:
            if {a,b}=={21,99}: continue
            m=min(((x-u)**2+(y-v)**2)**.5 for x,y in P_[a] for u,v in P_[b]);best=min(best,m)
    assert len(set(MAP.values()))==25
    pads={('h',h):hp(h) for h in range(1,31)};pads.update({('p',p):dp(p) for p in range(1,41)})
    pm=9
    for h,q in P_.items():
        own=[('h',h),('p',MAP.get(h))] if h!=99 else [('h',21),('h',23),('h',25)]
        for k,(u,v) in pads.items():
            if k not in own: pm=min(pm,min(((x-u)**2+(y-v)**2)**.5 for x,y in q))
    print('Abstand Draht-Draht',round(best,2),'Draht-fremder Pad',round(pm,2));assert best>.6 and pm>.6
check()
def board(under):
    S=30;ox=230;oy=30;g=t='';W=700
    X=lambda c: ox+(6-c if under else c)*S+S
    Y=lambda r: oy+r*S
    g+=f'<rect x="{ox-S*.5}" y="{oy-S*.5}" width="{9*S}" height="{22*S}" fill="var(--part)"/>'
    for r in range(0,22):
        for c in range(-1,8):
            if 0<=X(c)-ox<=8*S: g+=f'<circle cx="{X(c)}" cy="{Y(r)}" r="2" stroke-width=".6" opacity=".55"/>'
    if under:
        for h,p in WIRES.items():
            col='var(--w)' if MAP.get(h) in(11,32) else 'currentColor'
            sw=4 if h==99 or MAP.get(h) in(11,12,31,32,39) else 2.2
            g+='<polyline stroke-width="%s" stroke="%s" points="%s"/>'%(sw,col,' '.join(f'{X(c)},{Y(r)}' for c,r in p))
    else: g+=f'<rect x="{X(2)-1.25*S}" y="{Y(2)-1.7*S}" width="{3.5*S}" height="{17.4*S}" fill="none" stroke-width="2.5"/>'+f'<rect x="{X(2)-1.25*S-5}" y="{Y(9)-20}" width="10" height="40" fill="var(--part)"/>'
    for p in range(1,41):
        c,r=dp(p);u=p in NET
        g+=f'<circle cx="{X(c)}" cy="{Y(r)}" r="11" fill="{"var(--chip)" if u else "var(--part)"}"/>';t+=T(X(c),Y(r)+4,str(p),'middle',12,700 if u else 400)
        left=(c==0)!=under
        if u:t+=T(X(c)+(-54 if left else 54),Y(r)+5,NET[p][0],'end' if left else 'start',14)
    for h in range(1,31):
        c,r=hp(h);u=h in MAP or h in(23,25)
        g+=f'<rect x="{X(c)-11}" y="{Y(r)-10}" width="22" height="20" fill="{"var(--hd)" if u else "var(--part)"}"/>';t+=T(X(c),Y(r)+4,str(h),'middle',12,700 if u else 400)
    return svg(W,22*S+40,(g,t),'Steckplatine von '+('unten mit Brücken' if under else 'oben'))
def rows():
    o=''
    for h in range(1,31):
        if h in MAP: p=MAP[h];a,b=NET[p];o+=f'<tr><td><b>{h}</b><td>{p}<td>{a}<td>{b}'
        elif h in(23,25): o+=f'<tr><td><b>{h}</b><td>mit 21<td>zusätzliche GND<td>GND'
        else: o+=f'<tr><td>{h}<td>–<td>frei<td>–'
    return o
STECK=f'''<h2>6. Steckplatine für den PIC-Sockel</h2><p>Lochraster, 9 × 22 Löcher (etwa 23 × 56 mm), durchkontaktiert. Runde Felder sind PIC-Pins, eckige sind Pins des Wannensteckers. Gelb und blau markierte Pins sind belegt.</p>
<h3>Ansicht von oben (Bauteilseite)</h3><p>PIC-Pin 1 liegt oben links. Die Aussparung des Wannensteckers zeigt zur Seite von PIC 1 bis 20.</p>{board(False)}
<h3>Ansicht von unten (hier liegen die Brücken)</h3><p>Spiegelverkehrt: PIC-Pin 1 liegt jetzt oben rechts. Dicke Linien führen 5 V (rot) oder GND. Keine Brücke kreuzt eine andere.</p>{board(True)}
<h3>Reihenfolge beim Löten</h3><ol><li>Platine zuschneiden und oben „PIC 1“ markieren.</li><li>25 Brückendrähte von unten in die PIC-Löcher stecken, dünn und isoliert (etwa 0,25 mm, für 5 V und GND bis 0,4 mm). Sie teilen sich das Loch mit dem Pin der Stiftleiste.</li><li>Beide Präzisions-Stiftleisten von unten einsetzen und dabei in einen losen IC-Sockel stecken. Pin und Draht gemeinsam von <b>oben</b> verlöten.</li><li>Erst jetzt den Wannenstecker von oben einsetzen und die freien Drahtenden unten an seine Pins löten.</li><li>Wannenstecker 21, 23 und 25 unten miteinander verbinden (GND).</li><li>Alle 25 Verbindungen durchklingeln, danach jeden Pin gegen seine Nachbarn auf Kurzschluss prüfen.</li></ol>
<h3>Belegung des Wannensteckers, gleich auf beiden Platinen</h3><table><thead><tr><th>Wanne<th>PIC<th>Signal<th>Ziel auf der Hauptplatine</thead><tbody>{rows()}</tbody></table>'''

# --- Hauptplatine
import json,route as RT
SOL=json.load(open('sol.json'))
VAL={'J1':'Wanne 2×15','ESP':'ESP32-S3 auf 2 × 22 Buchsenleiste','U2':'74ACT245','U3':'74ACT245','U4':'CD74HC4050E','RN2':'9-polig, 8 × 10 kΩ, Pin 1 gemeinsam','RN3':'9-polig, 8 × 10 kΩ, Pin 1 gemeinsam','J4':'Schraubklemme KSD301','J3':'Schraubklemme 5 V','D1':'1N5819','C1':'470 µF','C2':'100 nF','C3':'100 nF','C4':'100 nF','C7':'100 nF','C8':'100 nF','C5':'10 µF','C6':'10 µF','R1':'100 kΩ','R2':'100 kΩ','D2':'BAT43','D3':'BAT43','ADS':'ADS1115-Modul'}
def nn(n):
    return {'5VA':'5V_A','5VE':'5V ESP','5VIN':'5V Netzteil','SENS':'Fühlersignal','AIN':'ADS A0','P1':'Pumpe 1 vor KSD','P1K':'Pumpe 1 nach KSD','P2':'Pumpe 2','LEDR':'rote LED','LED3':'grüne LED 3','MA':'CD4051 A','MB':'CD4051 B','MC':'CD4051 C','RS':'LCD RS','E':'LCD E','G21':'SDA','G47':'SCL'}.get(n,'LCD '+n if re.fullmatch('D[4-7]',n) else 'GPIO '+n[1:] if re.fullmatch(r'G\d+',n) else n[:-1]+' hinter 1 kΩ' if n[-1]=='i' else 'Eingang '+n[:2]+' '+n[2:] if re.fullmatch(r'U\dA\d',n) else n)
import re
def big(mode):
    S=20;ox=34;oy=34;W_=RT.W*S+ox*2;H_=RT.H*S+oy*2-10;mir=mode=='unten';g=t=''
    X=lambda c:ox+((RT.W-1-c) if mir else c)*S+S/2
    Y=lambda r:oy+r*S+S/2
    g+=f'<rect x="{ox}" y="{oy}" width="{RT.W*S}" height="{RT.H*S}" fill="var(--part)"/>'
    dots=''.join(f'M{X(c)-1} {Y(r)}h2' for c in range(RT.W) for r in range(RT.H));g+=f'<path d="{dots}" opacity=".5"/>'
    for c in range(RT.W):
        if (c+1)%5==0 or c==0: t+=T(X(c),oy-8,str(c+1),'middle',12)
    for r in range(RT.H):
        if (r+1)%5==0 or r==0: t+=T(ox-8,Y(r)+4,str(r+1),'end',12)+T(ox+RT.W*S+8,Y(r)+4,str(r+1),'start',12)
    for n,c in RT.comp.items():
        x0,y0,x1,y1=c['body'];a,b=sorted((X(x0),X(x1)));g+=f'<rect x="{a}" y="{Y(y0)}" width="{b-a}" height="{Y(y1)-Y(y0)}" fill="{"var(--chip)" if mode=="top" else "none"}" opacity="{1 if mode=="top" else .35}"/>'
        if mode=='top' and n[0] in 'RDC' and len(c['pins'])==2:
            for q in c['pins'].values():
                mx,my=(x0+x1)/2,(y0+y1)/2;qx=min(max(q[0],x0),x1);qy=min(max(q[1],y0),y1);g+=L((X(qx),Y(qy)),(X(q[0]),Y(q[1])))
    vias=set()
    if mode!='top':
        lay=0 if mir else 1
        for n,ps in SOL.items():
            col={'GND':'var(--gn)','5VA':'var(--w)','5VE':'var(--w)','5VIN':'var(--w)','3V3':'var(--or)'}.get(n,'var(--sg)')
            for p in ps:
                cur=[]
                for a,b in zip(p,p[1:]+[[9,0,0]]):
                    if a[0]==lay: cur.append(a)
                    if a[0]!=b[0]:
                        if len(cur)>1: g+=f'<polyline stroke="{col}" stroke-width="{4 if n in("GND","5VA","5VE","5VIN","3V3") else 2.6}" stroke-linejoin="round" points="'+' '.join(f'{X(q[1])},{Y(q[2])}' for q in cur)+'"/>'
                        cur=[]
                        if b[0]!=9 and (a[1],a[2]) not in RT.pads: vias.add((a[1],a[2]))
    for (c,r),(n,k) in RT.pads.items():
        one=k in('+','K','3V3','VDD') or (k=='1' and n!='ESP')
        u=(n,k) in RT.net
        g+=(f'<rect x="{X(c)-5}" y="{Y(r)-5}" width="10" height="10" fill="{"currentColor" if u else "var(--part)"}"/>' if one else f'<circle cx="{X(c)}" cy="{Y(r)}" r="5" fill="{"currentColor" if u else "var(--part)"}"/>')
    for c,r in vias: g+=f'<circle cx="{X(c)}" cy="{Y(r)}" r="6" fill="var(--chip)"/>'
    def lab(c,r,s,a='middle',z=13,w=700): return T(X(c),Y(r)+4,s,a,z,w)
    C=RT.comp
    if mode=='top':
        for n,q in (('U2',(21.5,9.5)),('U3',(21.5,20.5)),('U4',(24.5,30.5)),('J1',(7.5,6.9)),('ADS',(56.3,16)),('J4',(4,29.2)),('J3',(57,31)),('C1',(45,31)),('ESP',(39,13))): t+=lab(*q,{'ESP':'ESP32-S3','ADS':'ADS1115'}.get(n,n),z=18 if n in('ESP','U2','U3','U4') else 13)
        t+=lab(39,1.2,'Antenne')+lab(39,26.6,'USB')+lab(25,3.9,'RN2')+lab(25,14.9,'RN3')
        for k in C['ESP']['pins']:
            c,r=C['ESP']['pins'][k];nm={'GND1':'GND','GND2':'GND','GND3':'GND','GND4':'GND','3V3b':'3V3'}.get(k,k);t+=lab(c+(.6 if c==34 else -.6),r,nm,'start' if c==34 else 'end',11,400)
        for k,(c,r) in C['ADS']['pins'].items(): t+=lab(c+.7,r,k,'start',11,400) if k not in('ADDR',) else lab(c+.7,r,k,'start',11,400)
        for n in C:
            if (n[0]=='R' and n[1]!='N') or n in('D1','D2','D3'):
                x0,y0,x1,y1=C[n]['body'];t+=lab((x0+x1)/2,(y0+y1)/2,n,z=11)
            elif n in('C2','C3','C4','C7'): x0,y0,x1,y1=C[n]['body'];t+=lab(x0-.3,(y0+y1)/2,n,'end',11)
            elif n in('C5','C6','C8'): x0,y0,x1,y1=C[n]['body'];t+=lab((x0+x1)/2,y1+.6,n,z=11)
        for h in (1,2,29,30): c,r=C['J1']['pins'][str(h)];t+=lab(c+(-.6 if h%2 else .6),r,str(h),'end' if h%2 else 'start',11)
    else:
        for n,q in (('U2',(21.5,9.5)),('U3',(21.5,20.5)),('U4',(24.5,30.5)),('ESP',(39,2)),('J1',(7.5,24.7)),('ADS',(55.5,18.5)),('J3',(57,28)),('J4',(4,27.9))): t+=T(X(q[0]),Y(q[1])+5,{'ESP':'ESP32-S3'}.get(n,n),'middle',15,700,'opacity=".6"')
    return f'<div class="scroll"><svg style="min-width:1100px" viewBox="0 0 {W_} {H_}" role="img" aria-label="Hauptplatine {mode}"><g fill="none" stroke="currentColor" stroke-width="1.5">{g}</g><g fill="currentColor">{t}</g></svg></div>'
def place():
    o=''
    for n,c in RT.comp.items():
        v=VAL.get(n,'1 kΩ');ps=list(c['pins'].items());f=lambda q:f'Sp. {q[0]+1}, R. {q[1]+1}'
        if n in('D1','D2','D3'): a='A: '+f(c['pins']['A'])+'; K (Ring): '+f(c['pins']['K'])
        elif len(ps)==2: a=('+: ' if n in('C1','C5','C6','J3') else '')+f(ps[0][1])+' und '+f(ps[1][1])
        elif n=='ESP': a='links oben 3V3: '+f(c['pins']['3V3'])+'; rechts oben GND: '+f(c['pins']['GND2'])
        elif n=='ADS': a='VDD: '+f(c['pins']['VDD'])+', Modul nach rechts'
        else: a='Pin 1: '+f(c['pins']['1'])
        o+=f'<tr><td><b>{n}</b><td>{v}<td>{a}'
    return o
def netl():
    o='';pn={}
    for (n,k),v in RT.net.items(): pn.setdefault(v,[]).append(f'ESP {"GPIO "+k if k.isdigit() else {"GND1":"GND links","GND4":"GND rechts unten","3V3":"3V3 links oben"}.get(k,k)}' if n=='ESP' else n+(' links' if k=='a' else ' rechts' if k=='b' else ' plus' if k=='+' else ' minus' if k=='-' else '-'+k))
    for v,l in pn.items(): o+=f'<tr><td><b>{html.escape(nn(v))}</b><td>{", ".join(l)}'
    return o
MAIN=f'''<h2>7. Hauptplatine 100 × 160 mm</h2><p>Querformat, 60 Spalten × 36 Reihen benutzt (152 × 91 mm). Zähle zuerst die Löcher deiner Platine. Spalten zählen in der Ansicht von oben von links nach rechts, Reihen von oben nach unten. Der Plan gilt für 25,4 mm Abstand zwischen den beiden ESP32-Pinreihen (11 Löcher, das erste und letzte mitgezählt).</p>
<h3>Bestückung von oben</h3><p>Quadratische Punkte sind Pin 1, Plus, Kathode oder der erste Modulpin. U2 und U3 sitzen mit der Kerbe nach unten, U4 mit der Kerbe nach oben. Pin 1 der Netzwerke RN2 und RN3 liegt oben.</p>{big('top')}
<h3>Drähte auf der Unterseite</h3><p>Spiegelverkehrt, die Spaltennummern laufen mit. Rot: 5 V, Orange: 3,3 V, Grau: GND. Gelbe Punkte: Der Draht geht durch das Loch auf die Oberseite.</p>{big('unten')}
<h3>Drähte auf der Oberseite</h3><p>Nicht spiegelverkehrt. Diese Drähte vor Sockeln und Buchsenleisten verlegen.</p>{big('oben')}
<p>Alle Drähte isoliert verlegen. Auf keiner Seite kreuzen sich zwei Drähte. Unter und neben der Antenne bleibt die Platine frei von Drähten.</p>
<h3>Bauteile und Positionen</h3><p>Sp. = Spalte, R. = Reihe in der Ansicht von oben. U2 und U3 haben Pin 1 rechts unten.</p><table><thead><tr><th>Teil<th>Wert<th>Lage</thead><tbody>{place()}</tbody></table>
<h3>Verbindungsliste zum Abhaken und Durchklingeln</h3><p>Bei Kondensatoren ist Anschluss 1 der quadratische Punkt.</p><table><thead><tr><th>Netz<th>Diese Pins sind verbunden</thead><tbody>{netl()}</tbody></table>'''
page=f'''<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Ratiofresh ESP32-Adapter</title>
<meta name="claude:search" content="Schaltplan einer Adapterplatine, die den PIC18F4520 im Regler MDSL0729 der Frischwasserstation Ratiofresh 250 durch einen ESP32-S3 ersetzt. Teilschaltpläne mit Pinnummern, Lochrasterpläne für Steckplatine und Hauptplatine, Aufbauhinweise und Prüfschritte.">
<style>:root{{color-scheme:light dark;--bg:light-dark(#fff,#12181d);--ink:light-dark(#14202b,#e8eef2);--chip:light-dark(#ffd84a,#6b5600);--hd:light-dark(#9fd0f5,#1f5278);--sg:light-dark(#0b62a8,#6cc0ff);--gn:light-dark(#7a828a,#9aa3ab);--or:light-dark(#d97a00,#ffae42);--part:light-dark(#fff,#12181d);--w:light-dark(#c62f14,#ff8a6e)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif}}
main{{max-width:860px;margin:auto;padding:24px 16px 48px}}h1{{font-size:32px;line-height:1.1;margin:0 0 12px}}h2{{font-size:21px;margin:40px 0 6px;line-height:1.25}}p{{margin:6px 0 12px;max-width:68ch}}li{{margin:6px 0}}
.scroll{{overflow-x:auto}}svg{{display:block;width:100%;min-width:640px;height:auto;font-family:inherit}}table{{border-collapse:collapse;width:100%;font-size:15px}}td,th{{text-align:left;padding:7px 8px 7px 0;border-bottom:1px solid #8886;vertical-align:top}}h3{{font-size:17px;margin:26px 0 4px}}.w{{border:2px solid var(--w);padding:12px 16px}}</style></head><body><main>
<h1>Ratiofresh 250: ESP32-Adapter</h1>
<p>Entwurf 3, 1. Januar 2027. Ersetzt den PIC18F4520 auf der Platine novatec MDSL0729 V2.0 durch ein ESP32-S3-DevKitC-1 N16R8. „PIC 27“ meint den Sockelpin 27. Die Schaltung ist noch nicht aufgebaut oder erprobt.</p>
<div class="w"><strong>Vor dem ersten Anschließen</strong><br>Netz ab und prüfen, dass L und N keinen Durchgang zu PIC 12 (GND) haben. Keine 230 V auf die Lochrasterplatine führen. USB und Steckernetzteil nie gleichzeitig anschließen, denn der 5V-Pin kann mit USB verbunden sein. Mit dem PC nur flashen, wenn der Adapter vom Regler getrennt ist.</div>
<h2>1. Fühlerauswahl, Relais, rote LED, Display</h2><p>Die 10-kΩ-Widerstände halten beim Booten alle Ausgänge aus. Auf der Hauptplatine sind es zwei Widerstandsnetzwerke (RN2, RN3).</p>{act('U2 74ACT245',U2,'U2 steuert CD4051, Relais, rote LED und Display')}
<h2>2. Pumpen, grüne LED 3, Display</h2><p>Der KSD301 sitzt am Warmwasserrohr und trennt Pumpe 1 unabhängig von der Software. PIC 39 (R/W) liegt fest auf GND, das Display wird nur beschrieben.</p>{act('U3 74ACT245',U3,'U3 steuert Pumpen, grüne LED 3 und Display')}
<h2>3. Tasten und Klemmen</h2><p>Die Pull-ups liegen nach den Fotos vermutlich auf den Originalplatinen. Ohne Tastendruck müssen an PIC 28 bis 30 etwa 5 V anliegen, ebenso in Ruhe an PIC 21 und 22. Fehlen sie, kommt je 10 kΩ nach 5V_A dazu.</p>{hc()}
<h2>4. Temperaturfühler</h2><p>Der Teiler halbiert das Signal, damit der ADS1115 mit 3,3 V laufen kann. So bleibt auch der I²C-Bus bei 3,3 V.</p>{ads()}
<h2>5. Versorgung</h2><p>5V_A kommt aus dem Regler und versorgt nur U2 und U3. Sie darf nicht mit dem 5-V-Netzteil verbunden werden.</p>{pwr()}
<h2>Offen bleiben</h2><p>PIC 1, 3, 5, 6, 13 bis 18, 23 bis 26 und 33. Das alte EEPROM und die serielle Schnittstelle werden nicht mehr benutzt.</p>
{STECK}
{MAIN}
<h2>Aufbau und Prüfung</h2><ol><li>Steckplatine, 30-poliges Flachbandkabel und Hauptplatine zusammen durchklingeln: vom PIC-Pin bis zum Ziel in der Tabelle oben.</li><li>Ohne ICs und ESP32 auf Kurzschluss prüfen: 5V_A, 5 V und 3V3 jeweils gegen GND und gegeneinander.</li><li>Nur den ESP32 mit dem Steckernetzteil versorgen und 3,3 V an U4 und am ADS1115 messen.</li><li>ESP32 im Reset (EN auf GND), 5V_A aus einem Labornetzteil: Alle Ausgänge von U2 und U3 müssen auf 0 V liegen.</li><li>Erst dann in den PIC-Sockel stecken, Displayplatine angeschlossen, Pumpenstecker zunächst abgezogen. Display, Tasten und Fühler testen.</li><li>Pumpe 2 zuerst in Betrieb nehmen, Pumpe 1 zuletzt und unter Aufsicht.</li></ol>
</main></body></html>'''
open('schaltplan.html','w').write(page)
