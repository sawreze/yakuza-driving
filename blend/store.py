import sys,random,math,os
sys.path.insert(0,'./blend')
from lib import *
import lib,cv2,bpy
TW,TH=32.,4.
s=Scene(TW,TH);r=random.Random(77)
def E(n,c,e): s.mat(n,c,emit=e)
s.mat('conc',(.3,.29,.27),.8,bump=1,dirt=.5);s.mat('tileg',(.16,.2,.19),.4,pat=(-.15,.15,.005,(.3,.3,.28),(.2,.25,.23)),dirt=.3);s.mat('tilew',(.55,.53,.48),.4,pat=(.2,.1,.005,(.3,.29,.27),(.62,.6,.55)),dirt=.35);s.mat('brk',(.3,.1,.06),.8,pat=(.24,.08,.008,(.3,.27,.24),(.4,.15,.09)),dirt=.35)
s.mat('wood',(.2,.095,.04),.6,dirt=.3,jit=.25);s.mat('woodd',(.075,.036,.018),.6,dirt=.2,jit=.2);s.mat('woodl',(.42,.25,.12),.6,dirt=.2,jit=.2)
s.mat('alu',(.45,.46,.47),.35,dirt=.15);s.mat('blk',(.025,.025,.028),.5,dirt=0);s.mat('wht',(.68,.67,.63),.6,dirt=.25);s.mat('steel',(.24,.25,.26),.4,dirt=.3);s.mat('shut',(.4,.41,.42),.45,dirt=.6);s.mat('shutb',(.2,.28,.34),.45,dirt=.6);s.mat('kick',(.12,.12,.125),.5,dirt=.5)
s.mat('paper',(.72,.7,.62),.8,dirt=0);s.mat('red',(.5,.03,.025),.6,dirt=.15);s.mat('navy',(.03,.05,.14),.8,dirt=.1);s.mat('grn',(.03,.16,.08),.7,dirt=.15);s.mat('yel',(.75,.5,.04),.6,dirt=.1);s.mat('leaf',(.05,.17,.045),.7,dirt=0,jit=.35);s.mat('pot',(.32,.13,.07),.8);s.mat('ac',(.6,.6,.57),.5,dirt=.4);s.mat('acd',(.05,.05,.055),.6,dirt=0)
for n,c in dict(g1=(.9,.1,.32),g2=(.08,.62,.7),g3=(.85,.62,.08)).items(): s.mat(n,c,.6,dirt=.2)
E('eW',(1,.97,.9),1.0);E('eC',(.86,.95,1),.95);E('eA',(1,.6,.26),.95);E('eA2',(1,.46,.15),.6);E('eR',(1,.05,.03),1.5);E('eG',(.05,.75,.25),1.1);E('eB',(.06,.3,1),1.3);E('eP',(1,.08,.42),1.6);E('eV',(.42,.1,1),1.4);E('eY',(1,.72,.08),1.3);E('eO',(1,.3,.03),1.4);E('eCy',(.05,.85,1),1.4);E('eL',(1,.92,.75),6);E('eLan',(1,.12,.04),1.7);E('eDim',(.45,.2,.5),.35);E('eO2',(1,.55,.2),.55);E('eK',(.02,.02,.022),.001)
def b(m,x0,x1,y0,y1,z0,z1): s.bx(m,x0,x1,y0,y1,z0,z1)
def pane(x0,x1,y0,y1,em,n,m='alu',tr=None,t=.05):
    b(em,x0,x1,y0,y1,-.12,-.1)
    for a in (x0,x1-t): b(m,a,a+t,y0,y1,-.1,.02)
    for a in (y0,y1-t): b(m,x0,x1,a,a+t,-.1,.02)
    for i in range(1,n): x=x0+(x1-x0)*i/n;b(m,x-t/2,x+t/2,y0,y1,-.1,0)
    if tr: b(m,x0,x1,tr-t/2,tr+t/2,-.1,0)
def fascia(x0,x1,em,txt,tm,y0=3.02,y1=3.82,z=.18,size=.78,side=None):
    b('steel',x0,x1,y0-.05,y1+.05,0,z);b(em,x0+.05,x1-.05,y0,y1,z,z+.02);c=(x0+x1)/2;s.text(tm,txt,c,(y0+y1)/2-.02,size,z+.05,.05,(x1-x0)*.8)
    if side: [s.text(tm,side,q,(y0+y1)/2,.2,z+.05,.03,1.) for q in (x0+.6,x1-.6)] if x1-x0>4.4 else None
def board(x0,x1,mat,txt,tm,y0=3.0,y1=3.82,size=.8):   # wooden board with spotlights
    b(mat,x0,x1,y0,y1,0,.14);b('woodd',x0,x1,y0-.04,y0,0,.2);b('woodd',x0,x1,y1,y1+.05,0,.24);s.text(tm,txt,(x0+x1)/2,(y0+y1)/2-.02,size,.17,.06,(x1-x0)*.72)
    n=max(2,int((x1-x0)/1.3))
    for i in range(n): x=x0+(x1-x0)*(i+.5)/n;s.cyl('blk',(x,y1+.1,.1),(x,y1+.1,.62),.018);s.cyl('blk',(x,y1+.12,.6),(x,y1-.02,.5),.06,12,.09);s.cyl('eL',(x,y1-.02,.5),(x,y1-.03,.495),.075,12)
def noren(cx,w,y,mat,ch,h=.75):
    n=max(3,int(w/.42));q=w/n;s.cyl('woodl',(cx-w/2-.15,y,.24),(cx+w/2+.15,y,.24),.025)
    for i in range(n):
        x0=cx-w/2+i*q;p=r.random()*6;s.grid(mat,x0+.012,x0+q-.012,y-h,y,lambda x,yy:.24+.03*math.sin(x*17+p)*(y-yy)/h,10,5)
    for i,c in enumerate(ch): s.text('paper',c,cx-w/2+w*(i+.5)/len(ch),y-h*.5,min(.42,h*.55),.295,.006)
def lantern(x,y,ch='酒',R=.2,h=.62):
    pr=None;N=9
    for i in range(N): 
        t0,t1=i/N,(i+1)/N;f=lambda t:R*(.62+.38*math.sin(math.pi*min(1,max(0,t))));s.cyl('eLan',(x,y+t0*h,.36),(x,y+t1*h,.36),f(t0),18,f(t1))
        s.cyl('red',(x,y+t1*h-.006,.36),(x,y+t1*h+.006,.36),f(t1)+.006,18)
    s.cyl('blk',(x,y-.05,.36),(x,y,.36),R*.6,16);s.cyl('blk',(x,y+h,.36),(x,y+h+.05,.36),R*.6,16);s.text('blk',ch,x,y+h/2,R*1.15,.36+R+.012,.006)
def plant(x,big=False):
    k=1.5 if big else 1;s.cyl('pot',(x,0,.42),(x,.34*k,.42),.13*k,14,.17*k)
    for i in range(46):
        a=r.random()*6.28;e=r.random()*1.3;L=(.22+.3*r.random())*k;p=(x+math.cos(a)*L*.5,.36*k+math.sin(e)*L*1.5,.42+math.sin(a)*L*.4);s.cyl('leaf',p,(p[0]+math.cos(a)*.16,p[1]+.07,p[2]+math.sin(a)*.1),.05*k,5,.004)
def aframe(x,ch): b('woodd',x-.27,x+.27,.05,.95,.45,.5);b('blk',x-.23,x+.23,.12,.9,.5,.505);s.text('eW',ch[0],x,.78,.13,.507,.004,.42);[b('paper',x-.18,x-.18+r.uniform(.18,.34),.62-i*.085,.635-i*.085,.505,.509) for i in range(6)];b(r.choice(['yel','red']),x-.18,x+.18,.14,.17,.505,.51)
def stand(x,em,ch,h=1.35): b('blk',x-.22,x+.22,0,.12,.3,.65);b('steel',x-.21,x+.21,.12,h,.34,.6);b(em,x-.185,x+.185,.16,h-.04,.6,.605);s.text('eK' if em in('eY','eW') else 'eW',[c for c in ch],x,(h+.12)/2,min(.3,1/len(ch)),.62,.008,.32,True)
def posters(x0,x1,y0,y1,n,ws=.5):
    for i in range(n):
        w=ws*r.uniform(.8,1.15);h=w*1.35;x=x0+(x1-x0-w)*(i+.2+.5*r.random())/n;y=r.uniform(y0,max(y0,y1-h));m=r.choice(['eY','eR','eW','eCy','eP','eO']);dz=i*.004;s.oz=dz;b(m,x,x+w,y,y+h,-.095+dz,-.088+dz);s.text('eK' if m in('eY','eW','eCy') else 'eW',r.choice(['新台','特価','%OFF','入荷','限定','100円','増台','SALE']),x+w/2,y+h*.72,.24,-.084+dz,.002,w*.85)
        for k in range(3): b('blk' if m!='eR' else 'paper',x+.05,x+w*r.uniform(.5,.9),y+h*(.12+.13*k),y+h*(.17+.13*k),-.088+dz,-.086+dz)
def menu(x,y,w,h): # photo menu
    b('blk',x,x+w,y,y+h,.01,.05);n=int(w/.2);m=int(h/.24)
    for i in range(n):
        for j in range(m): X=x+w*(i+.5)/n;Y=y+h*(j+.55)/m;s.cyl('eW',(X,Y,.05),(X,Y,.056),.07,14);s.cyl(r.choice(['eO','eY','eA2','eR']),(X,Y,.056),(X,Y,.06),.05,12);b('paper',X-.06,X+.06,Y-.105,Y-.085,.05,.055)
def goods(x0,x1,y0,rows,em): # shelf fronts seen through film-covered glass: only colour blocks
    for j in range(rows):
        y=y0+j*.36;b('alu',x0,x1,y-.02,y,-.095,-.07);x=x0+.03
        while x<x1-.12: w=r.uniform(.07,.13);h=r.uniform(.17,.29);b(r.choice(['g1','g2','g3','wht','navy','grn','red','yel']),x,x+w*.9,y,y+h,-.095,-.075);x+=w
def acu(x,y): b('ac',x,x+.8,y,y+.56,0,.3);s.cyl('acd',(x+.29,y+.28,.27),(x+.29,y+.28,.302),.225,24);[s.cyl('ac' if i%2==0 else 'acd',(x+.29,y+.28,.3),(x+.29,y+.28,.306+.002*i),.21-.04*i,24) for i in range(5)];b('acd',x+.58,x+.74,y+.1,y+.46,.29,.302)
def meterbox(x): b('steel',x,x+.32,1.2,1.65,0,.14);b('eW',x+.08,x+.24,1.42,1.54,.14,.145);s.cyl('steel',(x+.16,0,.06),(x+.16,1.2,.06),.025);s.cyl('steel',(x+.16,1.65,.06),(x+.16,4,.06),.025)
def konbini(x0,x1,nm,em,bd):
    b('wht',x0,x1,0,TH,-.4,-.13);fascia(x0,x1,'eW',nm,em,3.0,3.75);b(em,x0+.05,x1-.05,2.96,3.12,.2,.215);b(bd,x0+.05,x1-.05,3.66,3.74,.2,.215);m=x0+(x1-x0)*.58
    pane(x0+.1,m,.35,2.85,'eC',3);goods(x0+.18,m-.08,.42,3,'eC');posters(x0+.2,m,1.65,2.75,3);b(em,x0+.1,m,1.5,1.6,-.09,-.08);b('kick',x0,m,0,.35,-.13,.04)
    pane(m+.1,x1-.1,0,2.85,'eC',2,tr=2.3);b('paper',m+.3,m+.55,1.2,1.5,-.095,-.09);b(em,m+.1,x1-.1,1.05,1.12,-.09,-.08);s.text(em,'自動',(m+x1)/2,1.4,.13,-.08,.004);b('blk',x0+.25,x0+.75,.0,.8,.3,.6);b('grn',x0+.25,x0+.75,.8,.9,.3,.62);b('navy',x0+.85,x0+1.35,0,.8,.3,.6);b('alu',x0+.85,x0+1.35,.8,.9,.3,.62)
def ramen(x0,x1,nm,mat='red',ch='麺処',tm='eY'):
    b('woodd',x0,x1,0,TH,-.4,-.13);board(x0,x1,mat,nm,tm);c=x0+(x1-x0)*.62;w=min(1.9,(x1-x0)*.42)
    b('wood',x0,x1,0,.7,-.13,0);[b('woodd',q,q+.02,0,.7,0,.01) for q in np.arange(x0,c-w/2,.16)];pane(c-w/2,c+w/2,0,2.45,'eA',2,'wood',None,.07)
    for i in range(1,10): b('wood',c-w/2,c+w/2,.25+i*.22,.268+i*.22,-.1,-.05)
    for i in range(9): b('wood',c-w/2+w*i/8-.01,c-w/2+w*i/8+.01,0,2.45,-.1,-.05)
    noren(c,w+.2,2.62,mat if mat!='red' else 'red',ch);pane(x0+.12,c-w/2-.12,.95,2.35,'eA2',2,'wood');menu(x0+.2,1.05,min(1.1,c-w/2-x0-.4),.75);lantern(x0+.3,2.05,ch[0]);lantern(x1-.3,2.05,ch[-1]);aframe(x1-.42 if x1-c>w/2+.6 else x0+.6,'本日');stand(x0+.32,'eR','ラーメン' if mat=='red' else '営業中',1.3)
def bar(x0,x1,nm,sub):
    b('brk',x0,x1,0,TH,-.4,0);b('blk',x0,x1,2.95,3.85,0,.12);s.text('eP',nm,(x0+x1)/2,3.42,.8,.2,.05,(x1-x0)*.75);b('eV',x0+.1,x1-.1,2.98,3.01,.12,.16);b('eV',x0+.1,x1-.1,3.79,3.82,.12,.16);c=x0+(x1-x0)*.4
    b('woodd',c-.55,c+.55,0,2.3,0,.05);b('wood',c-.47,c+.47,0,2.2,.02,.06);[b('woodd',c-.36,c+.36,.25+k*.62,.75+k*.62,.05,.075) for k in range(3)];b('eA2',c-.12,c+.12,1.55,1.85,.075,.08);s.cyl('yel',(c+.38,1.0,.06),(c+.38,1.0,.13),.035);s.cyl('eL',(c,2.52,.18),(c,2.6,.18),.07);b('blk',c-.7,c+.7,2.62,2.7,0,.5)
    q=c+.95
    if x1-q>.9: pane(q,x1-.3,1.1,2.3,'eDim',2,'blk');s.text('eCy',sub,(q+x1-.3)/2,1.95,.22,0,.02,x1-q-.5);s.text('eP','♪',(q+x1-.3)/2,1.45,.4,0,.02);[b('blk',q,x1-.3,1.15+k*.09,1.17+k*.09,-.09,-.07) for k in range(12)]
    stand(x0+.35,'eV',nm[:4],1.4);plant(x1-.35)
def shutter(x0,x1,t,g,mat='shut'):
    b('conc',x0,x1,0,TH,-.4,-.1);b('steel',x0+.05,x1-.05,2.95,3.45,-.1,.2);y=.06
    while y<2.92: s.grid(mat,x0+.12,x1-.12,y,y+.075,lambda xx,yy:-.05+.022*math.sin((yy-y)/.075*math.pi),1,4);y+=.075
    b('steel',x0+.05,x0+.14,0,2.95,-.1,.03);b('steel',x1-.14,x1-.05,0,2.95,-.1,.03);b('blk',x0+.12,x1-.12,0,.06,-.06,.0);b('steel',(x0+x1)/2-.2,(x0+x1)/2+.2,.5,.6,-.05,-.01)
    s.text(g,t,(x0+x1)/2,1.45,1.05,-.018,.004,(x1-x0)*.8);b('paper',x0+.4,x0+.7,1.9,2.3,-.02,-.012);acu(x0+.4,3.42) ;meterbox(x1-.42) if False else None
def apparel(x0,x1,nm):
    b('wht',x0,x1,0,TH,-.4,-.13);b('blk',x0,x1,2.95,3.85,-.1,.1);s.text('eW',nm,(x0+x1)/2,3.4,.66,.16,.05,(x1-x0)*.7);pane(x0+.1,x1-.1,.25,2.75,'eW',3,'blk')
    for i in range(3): X0=x0+.16+i*(x1-x0-.2)/3;s.grid('wht',X0,X0+(x1-x0-.35)/3,.3,1.95,lambda x,y:-.07+.018*math.sin(x*30),40,2)
    b('kick',x0,x1,0,.25,-.13,.05);b('red',x0+.5,x0+1.3,1.0,2.1,-.045,-.035);s.text('eW','SALE',x0+.9,1.7,.27,-.03,.004);s.text('eW','70%',x0+.9,1.3,.27,-.03,.004)
    for k in range(9): a=x0+.1+(x1-x0-.2)*k/9;s.g[('blk','wht')[k%2]][0].extend([(a,2.9,0),(a+(x1-x0-.2)/9,2.9,0),(a+(x1-x0-.2)/9,2.45,.75),(a,2.45,.75)]);n=len(s.g[('blk','wht')[k%2]][0]);s.g[('blk','wht')[k%2]][1].append((n-4,n-3,n-2,n-1)[::-1])
    plant(x0+.4,1);plant(x1-.4,1)
def pachinko(x0,x1):
    b('tilew',x0,x1,0,TH,-.4,-.13);b('red',x0,x1,2.9,3.9,-.1,.15);s.text('eY','パチンコ',(x0+x1)/2,3.42,.95,.22,.07,(x1-x0)*.8)
    n=int((x1-x0)/.16)
    for i in range(n+1):
        for y in (2.96,3.84): s.cyl(('eY','eW')[i%2],(x0+(x1-x0)*i/n,y,.15),(x0+(x1-x0)*i/n,y,.19),.035,8)
    m=x0+(x1-x0)*.5;pane(x0+.1,m-.05,.4,2.75,'eP',2);posters(x0+.15,m-.1,.5,2.7,4,.55);posters(x0+.15,m-.1,.5,1.6,3,.5);pane(m+.05,x1-.1,0,2.75,'eO2',2,tr=2.35);posters(m+.1,x1-.15,.3,1.2,3,.4);s.text('eK','本日開店',(m+x1)/2,2.05,.3,-.08,.004,(x1-m)*.8);s.text('eK','10:00',(m+x1)/2,1.6,.26,-.08,.004);b('kick',x0,m,0,.4,-.13,.05)
    for q in (x0+.3,): b('eO',q-.17,q+.17,.5,2.3,.45,.46);s.text('eW',list('新台入替'),q,1.4,.32,.47,.006,.3,True);s.cyl('steel',(q-.2,0,.45),(q-.2,2.45,.45),.015)
def drug(x0,x1):
    konbini(x0,x1,'くすり','eR','eY');[b(r.choice(['eY','eW']),x0+.3+k*.42,x0+.62+k*.42,2.35,2.8,.1,.105) for k in range(4)];b('alu',x0+1.6,x0+2.5,0,.75,.35,.8);x=x0+1.62
    while x<x0+2.4: b(r.choice(['g1','g2','g3','grn','wht']),x,x+.1,.75,.95,.4,.7);x+=.115
def cafe(x0,x1):
    b('tileg',x0,x1,0,TH,-.4,-.13);board(x0,x1,'woodd','珈琲 喫茶','eA',3.0,3.8,.72);m=x0+(x1-x0)*.62;pane(x0+.2,m-.1,.85,2.5,'eA',2,'woodd',2.05,.07);s.grid('paper',x0+.28,m-.18,1.55,2.02,lambda x,y:-.06+.015*math.sin(x*38),60,2);b('woodd',x0+.1,m,.75,.85,-.05,.2);pane(m+.1,x1-.3,0,2.45,'eA',1,'woodd',None,.12);[b('woodd',m+.1,x1-.3,y,y+.04,-.1,-.03) for y in (.8,1.4,2.0)];s.text('paper','OPEN',(m+x1)/2-.1,1.7,.14,0,.01)
    for k in range(8):
        a=x0+.1+(m-x0)*k/8;d=(m-x0)/8;M=('grn','paper')[k%2];V,F=s.g[M];n=len(V);V.extend([(a,2.92,0),(a+d,2.92,0),(a+d,2.5,.8),(a,2.5,.8),(a+d,2.34,.8),(a,2.34,.8)]);F.extend([(n+3,n+2,n+1,n),(n+5,n+4,n+2,n+3)])
    plant(x0+.3);plant(m+.02);aframe(x1-.35,'珈琲');s.text('eA','☕',x1-.25,2.2,.01,0,.001)
x=0
SH=[(3.5,lambda a,c:konbini(a,c,'コンビニ','eG','eB')),(3.1,lambda a,c:ramen(a,c,'らーめん 龍')),(2.9,lambda a,c:bar(a,c,'BAR 夜','カラオケ')),(2.9,lambda a,c:shutter(a,c,'TOKYO','g1')),(3.3,lambda a,c:apparel(a,c,'古着 SHIBUYA')),(3.7,pachinko),(3.4,lambda a,c:ramen(a,c,'居酒屋 鳥八','navy','酒処','eA')),(2.7,lambda a,c:shutter(a,c,'NEO雨','g2','shutb')),(3.2,drug),(3.3,cafe)]
for w,f in SH:
    f(x+.14,x+w-.14);b('conc',x,x+.14,0,TH,-.4,.12);b('conc',x+w-.14,x+w,0,TH,-.4,.12);b('conc',x,x+w,3.93,TH,-.3,.1);x+=w
print('width',x)
s.build(False)
for o in bpy.context.scene.collection.objects: o.visible_shadow=True
Q=float(os.environ.get('Q','1'));RX,RY=int(4096*Q),int(512*Q)
s.render('/tmp/store.exr',RX,RY,int(os.environ.get('SM','96')),(.05,.045,.06),True,.5,3)
d=load('/tmp/store.exr');G=lambda t,cs:np.stack([d['ViewLayer.'+t+'.'+q] for q in cs],-1)
al=G('Diffuse Color','RGB');ao=np.clip(d['ViewLayer.Ambient Occlusion.R'],0,1)[...,None];n=G('Normal','XYZ');n/=np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-4);cb=G('Combined','RGB')
o='./bld/';W8=lambda a:(np.clip(a,0,1)*255+.5).astype(np.uint8)[...,::-1]
cv2.imwrite(o+'s_a.webp',W8(srgb(al*(.25+.75*ao**1.3))),[cv2.IMWRITE_WEBP_QUALITY,90]);cv2.imwrite(o+'s_b.webp',W8(n*.5+.5),[cv2.IMWRITE_WEBP_QUALITY,88]);cv2.imwrite(o+'s_e.webp',W8(srgb(np.maximum(cb-.004,0)/(1+.25*cb))),[cv2.IMWRITE_WEBP_QUALITY,92])
print('STORE',[os.path.getsize(o+f's_{q}.webp') for q in 'abe'])
