import sys,json,random,math,os
sys.path.insert(0,'./blend')
from lib import *
import cv2
S=None
CUR=['cu_w','cu_b','cu_g','cu_y','cu_d']
def common(s,frame=(.42,.43,.45)):
    s.mat('frame',frame,.4,dirt=.1,bevel=.008); s.mat('dark',(.015,.016,.02),.8,idx=1,dirt=0); s.mat('room',(.035,.036,.042),.8,idx=1,dirt=0)
    for k,c in zip(CUR,((.62,.6,.56),(.42,.5,.58),(.4,.46,.38),(.62,.5,.32),(.2,.17,.2))): s.mat(k,c,.9,idx=1,dirt=0,bevel=.002)
    s.mat('blind',(.55,.55,.53),.6,idx=1,dirt=0,bevel=.002); s.mat('poster',(.75,.12,.1),.6,idx=1,dirt=0); s.mat('posterw',(.8,.8,.78),.6,idx=1,dirt=0)
    s.mat('ac',(.62,.62,.59),.5,dirt=.5); s.mat('acd',(.06,.06,.065),.6,dirt=0); s.mat('pipe',(.45,.44,.42),.5,dirt=.5); s.mat('steel',(.28,.29,.3),.45,dirt=.4); s.mat('rust',(.2,.1,.055),.8,dirt=.4)
def inside(s,r,x0,x1,y0,y1,res=True,z=-.2):
    """what you see behind the glass: dark room, curtains, blinds"""
    s.bx('room',x0,x1,y0,y1,z-.4,z-.3); s.bx('dark',x0,x1,y0,y0+(y1-y0)*r.uniform(.15,.3),z-.3,z-.22)
    q=r.random(); w=x1-x0
    def cur(a,b,m):
        ph=r.random()*6; s.grid(m,a,b,y0,y1,lambda x,y:z-.06+.028*math.sin(x*34+ph+.5*math.sin(x*9))*(1-.3*(y-y0)/(y1-y0)),max(8,int((b-a)*40)),4)
    if res:
        m=r.choice(CUR)
        if q<.3: cur(x0,x1,m)
        elif q<.62: a=r.uniform(.14,.36);cur(x0,x0+w*a,m);cur(x1-w*r.uniform(.14,.36),x1,m)
        elif q<.75: cur(x0,x0+w*r.uniform(.45,.62),m)
        elif q<.86: t=y1-(y1-y0)*r.uniform(.3,.8);s.bx('cu_w',x0,x1,t,y1,z-.08,z-.06)
    else:
        if q<.62:
            b=y1-(y1-y0)*r.choice([.25,.45,.45,.7,1.]);y=y1-.03
            while y>b: s.bx('blind',x0+.01,x1-.01,y-.02,y+.012,z-.06,z-.045);y-=.05
        elif q<.7: s.bx('cu_w',x0,x1,y1-(y1-y0)*r.uniform(.3,.6),y1,z-.07,z-.06)
        elif q<.76: s.bx('posterw',x0+.1,x0+.55,y0+.2,y0+.8,z-.06,z-.05)
def frame(s,x0,x1,y0,y1,vs=(),hs=(),t=.045,m='frame',z0=-.2,z1=-.1):
    for a in (x0,x1-t): s.bx(m,a,a+t,y0,y1,z0,z1)
    for a in (y0,y1-t): s.bx(m,x0,x1,a,a+t,z0,z1)
    for v in vs: s.bx(m,v-t/2,v+t/2,y0,y1,z0,z1-.02)
    for h in hs: s.bx(m,x0,x1,h-t/2,h+t/2,z0,z1-.02)
def hole(s,m,x0,x1,y0,y1,z=0):
    """a wall cell with a real opening"""
    if x0>0: s.bx(m,0,x0,0,H,-.4,z,True)
    if x1<W: s.bx(m,x1,W,0,H,-.4,z,True)
    if y0>0: s.bx(m,x0,x1,0,y0,-.4,z,True)
    if y1<H: s.bx(m,x0,x1,y1,H,-.4,z,True)
def ac(s,x,y,r):
    s.bx('ac',x,x+.78,y,y+.56,0,.3);s.cyl('acd',(x+.29,y+.28,.27),(x+.29,y+.28,.302),.225,28)
    for i in range(5): s.cyl('ac',(x+.29,y+.28,.30),(x+.29,y+.28,.306+.002*i),.21-.04*i,28) if i%2==0 else s.cyl('acd',(x+.29,y+.28,.30),(x+.29,y+.28,.306+.002*i),.21-.04*i,28)
    for i in range(6): s.bx('acd',x+.58,x+.74,y+.1+.06*i,y+.12+.06*i,.29,.302)
    for a in (.08,.62): s.bx('steel',x+a,x+a+.05,y-.06,y,0,.32)
    s.cyl('pipe',(x+.86,y+.1,.05),(x+.86,y+1.3,.05),.03);s.cyl('pipe',(x+.76,y+.12,.06),(x+.86,y+.12,.05),.03)
def vent(s,x,y): s.cyl('steel',(x,y,0),(x,y,.09),.085,20);[s.bx('acd',x-.06,x+.06,y-.045+.03*i,y-.03+.03*i,.08,.094) for i in range(4)]
def down(s,x): # drain pipe
    s.cyl('pipe',(x,0,.07),(x,H,.07),.05);[s.bx('steel',x-.075,x+.075,y,y+.035,0,.13) for y in (.5,2.2)]
def st_office(s,i,j,r):
    hole(s,'wall',.3,2.1,.95,2.8); inside(s,r,.3,2.1,.95,2.8,False); frame(s,.3,2.1,.95,2.8,(1.2,),(2.35,))
    s.bx('trim',.22,2.18,.86,.95,-.3,.08,True);s.bx('trim',.22,2.18,2.8,2.87,-.1,.05,True)
    s.bx('groove',0,W,3.36,H,-.3,.004);s.bx('groove',-.012,.012,0,H,-.3,.004)
    if i%4==0: down(s,.12)
def st_ribbon(s,i,j,r):
    s.bx('wall',0,W,0,.92,-.4,0,True);s.bx('wall',0,W,2.88,H,-.4,0,True);inside(s,r,0,W,.92,2.88,False)
    for x in (.0,1.2): s.bx('frame',x-.03,x+.03,.92,2.88,-.2,-.03)
    s.bx('frame',W-.03,W,.92,2.88,-.2,-.03);frame(s,0,W,.92,2.88,(),(2.4,),.05)
    s.bx('trim',0,W,.86,.95,-.2,.1,True);s.bx('trim',0,W,2.86,2.93,-.2,.14,True)
    for x in (0,.8,1.6): s.bx('groove',x-.006,x+.006,0,.86,-.1,.003)
    s.bx('groove',0,W,.42,.432,-.1,.003)
    if r.random()<.18:
        for k in range(9): s.bx('steel',1.3,2.2,2.95+k*.045,2.97+k*.045,0,.03)
def st_louver(s,i,j,r):
    hole(s,'wall',.12,2.28,.45,3.05); inside(s,r,.12,2.28,.45,3.05,False); frame(s,.12,2.28,.45,3.05,(.84,1.56),(),.05)
    for x in (.06,.48,.9,1.5,1.92,2.34): s.bx('trim',x-.035,x+.035,.3,3.2,-.05,.22,x in (.06,.9,1.5,2.34))
    s.bx('trim',0,W,3.2,3.32,-.1,.24,True);s.bx('groove',0,W,.2,.215,-.1,.003)
def st_mansion(s,i,j,r):
    hole(s,'wall',.32,2.08,.12,2.3); inside(s,r,.32,2.08,.12,2.3,True); frame(s,.32,2.08,.12,2.3,(1.2,),(),.055)
    s.bx('frame',.24,.32,.04,2.38,-.1,.03);s.bx('frame',2.08,2.16,.04,2.38,-.1,.03);s.bx('frame',.24,2.16,2.3,2.4,-.1,.05)
    vent(s,.5,2.8);s.bx('trim',0,W,3.2,H,-.2,.12,True)
    if i%4==3: down(s,2.3)
    if r.random()<.5: s.bx('ac',1.3,2.05,2.55,2.62,0,.02);s.cyl('pipe',(2.2,.1,.05),(2.2,2.6,.05),.028)
def st_flat(s,i,j,r):
    a=(i%2==0); x0,x1=(.4,2.2) if a else (.2,1.3); y0,y1=(1.0,2.45) if a else (1.25,2.35)
    s.bx('wall',0,x0,0,H,-.4,0);s.bx('wall',x1,W,0,H,-.4,0);s.bx('wall',x0,x1,0,y0,-.4,0);s.bx('wall',x0,x1,y1,H,-.4,0)
    if s.rec: s.relief+=[[0,.2,0,H,0],[2.2,W,0,H,0],[.2,2.2,0,1.0,0],[.2,2.2,2.45,H,0]]
    inside(s,r,x0,x1,y0,y1,True);frame(s,x0,x1,y0,y1,((x0+x1)/2,),(),.05);s.bx('trim',x0-.07,x1+.07,y0-.08,y0,-.2,.09,a);s.bx('trim',x0-.05,x1+.05,y1,y1+.05,-.2,.11,a)
    if a:
        for k in range(11): s.bx('steel',x0+.05+k*.17,x0+.066+k*.17,y0,y0+.55,.1,.115)
        s.bx('steel',x0,x1,y0+.55,y0+.585,.09,.125);s.bx('steel',x0,x1,y0+.06,y0+.085,.09,.125)
    else:
        for k in range(10): s.bx('frame',x0+.04+k*.11,x0+.06+k*.11,y0,y1,.02,.045)
        ac(s,1.45,.5+.0*r.random(),r) if r.random()<.75 else vent(s,1.8,2.2)
        vent(s,1.75,2.75)
    s.bx('trim',0,W,3.24,3.36,-.2,.05,True)
def st_stone(s,i,j,r):
    hole(s,'wall',.25,2.15,.3,2.75); inside(s,r,.25,2.15,.3,2.75,True); frame(s,.25,2.15,.3,2.75,(1.2,),(2.25,),.06)
    s.bx('trim',.15,.25,.2,2.85,-.1,.07,True);s.bx('trim',2.15,2.25,.2,2.85,-.1,.07,True);s.bx('trim',.15,2.25,2.75,2.88,-.1,.1,True);s.bx('trim',.1,2.3,.18,.3,-.1,.14,True)
    for k in range(4): s.bx('steel',.25,2.15,.55+k*.2,.575+k*.2,.03,.05)
    s.bx('trim',0,W,3.15,3.36,-.1,.08,True)
def cw(s,i,j,r,sp,mw,mz,hz,step=1.2,cap=None):
    s.bx('span',0,W,0,sp,-.4,-.12);inside(s,r,0,W,sp,H-.02,False,-.2);k=0
    x=0
    while x<=W+.01: s.bx('frame',max(0,x-mw/2),min(W,x+mw/2),0,H,-.2,mz,True);x+=step
    for y in (0,sp): s.bx('frame',0,W,y-.03 if y else 0,y+.035,-.2,hz,y>0)
    if cap: s.bx('trim',0,W,0,.14,-.1,cap,True)
def st_blue(s,i,j,r): cw(s,i,j,r,.85,.07,.02,-.02)
def st_bronze(s,i,j,r):
    cw(s,i,j,r,.7,.06,0,.0,.8);[s.bx('trim',x-.03,x+.03,0,H,-.1,.3,True) for x in (.03,1.2,2.37)]
def st_black(s,i,j,r): cw(s,i,j,r,.6,.05,-.03,-.02,1.2,.26)
def st_brick(s,i,j,r):
    hole(s,'wall',.55,1.85,.95,2.7); inside(s,r,.55,1.85,.95,2.7,r.random()<.5); frame(s,.55,1.85,.95,2.7,(1.2,),(1.55,2.15),.05)
    s.bx('trim',.42,1.98,.82,.95,-.2,.11,True);s.bx('trim',.42,1.98,2.7,2.95,-.2,.05,True);s.bx('trim',1.1,1.3,2.68,3.0,-.2,.09)
    s.bx('trim',0,W,3.2,3.28,-.2,.08,True);s.bx('trim',0,W,3.28,H,-.2,.13,True);s.bx('wall',0,.2,0,3.2,-.1,.07,True);s.bx('wall',2.2,W,0,3.2,-.1,.07,True)
    if i%4==1 and r.random()<.6: ac(s,.8,.12,r)
def st_zakkyo(s,i,j,r):
    big=(i%4 in (0,1)); x0,x1=(.15,2.25);y0,y1=(.95,2.6)
    hole(s,'wall',x0,x1,y0,y1); inside(s,r,x0,x1,y0,y1,False); frame(s,x0,x1,y0,y1,(.85,1.55),(),.05); s.bx('trim',x0-.05,x1+.05,y0-.07,y0,-.2,.07,True)
    q=r.random()
    if i%4==2: ac(s,.3,.16,r)
    if i%4==3: 
        s.bx('steel',.2,.75,0,H,0,.28);[s.bx('groove',.2,.75,y,y+.02,0,.285) for y in (.02,1.7,3.38)]; s.cyl('pipe',(1.0,0,.05),(1.0,.9,.05),.03); s.cyl('pipe',(1.1,0,.04),(1.1,.9,.04),.02)
    if i%4==1 and j%2==0:
        for k,t in enumerate('テナント'): s.bx('posterw',.35+k*.45,.75+k*.45,1.75,2.2,-.3,-.255);s.text('poster',t,.55+k*.45,1.975,.36,-.25,.01)
    elif q<.25: s.bx('poster',.3,1.0,1.0,1.9,-.3,-.255);s.text('posterw',r.choice(['酒','麺','占','税','歯']),.65,1.45,.6,-.25,.01)
    s.bx('groove',0,W,3.37,H,-.1,.004); s.bx('rust',x0+.1,x0+.14,y0-.3,y0-.07,-.01,.002)
def st_metal(s,i,j,r):
    hole(s,'wall',.5,1.9,.8,2.6)
    for k in range(20):
        x=.06+k*.12
        if .46<x<1.94: s.bx('wall',x-.03,x+.03,0,.72,-.1,.035);s.bx('wall',x-.03,x+.03,2.7,3.25,-.1,.035)
        else: s.bx('wall',x-.03,x+.03,0,3.25,-.1,.035)
    inside(s,r,.5,1.9,.8,2.6,r.random()<.5); frame(s,.5,1.9,.8,2.6,(1.2,),(),.05); s.bx('trim',.42,1.98,.72,.8,-.1,.12,True);s.bx('trim',.42,1.98,2.6,2.7,-.1,.16,True);s.bx('trim',.42,.5,.8,2.6,-.1,.08,True);s.bx('trim',1.9,1.98,.8,2.6,-.1,.08,True);s.bx('trim',0,W,3.25,3.38,-.1,.1,True)
    if i%4==2: ac(s,.8,.08,r)
g=(.03,.03,.032)
ST=[ # name, fn, wall kwargs, trim colour, frame colour
 ('office',st_office,dict(col=(.36,.36,.345),bump=1,dirt=.5),(.46,.46,.44),(.4,.41,.42)),
 ('ribbon',st_ribbon,dict(col=(.46,.48,.5),rough=.4,dirt=.3),(.55,.56,.58),(.3,.31,.33)),
 ('louver',st_louver,dict(col=(.5,.49,.46),dirt=.25),(.68,.67,.64),(.12,.12,.13)),
 ('mansion',st_mansion,dict(col=(.56,.54,.49),pat=(.096,.05,.004,(.32,.31,.29),(.62,.6,.55)),dirt=.35),(.5,.49,.46),(.5,.5,.5)),
 ('flat',st_flat,dict(col=(.33,.15,.09),pat=(.12,.068,.005,(.24,.2,.17),(.41,.2,.12)),dirt=.35),(.42,.37,.31),(.42,.4,.38)),
 ('stone',st_stone,dict(col=(.5,.42,.31),pat=(.6,.34,.006,(.28,.24,.19),(.58,.5,.39)),bump=.6,dirt=.35),(.6,.54,.44),(.1,.09,.08)),
 ('blue',st_blue,dict(col=(.3,.3,.3)),(.5,.52,.55),(.34,.37,.4)),
 ('bronze',st_bronze,dict(col=(.3,.3,.3)),(.3,.2,.12),(.12,.09,.07)),
 ('black',st_black,dict(col=(.3,.3,.3)),(.62,.62,.62),(.05,.052,.058)),
 ('brick',st_brick,dict(col=(.3,.095,.055),pat=(.24,.085,.009,(.36,.32,.28),(.42,.15,.085)),bump=1,dirt=.4),(.55,.5,.42),(.09,.1,.09)),
 ('zakkyo',st_zakkyo,dict(col=(.4,.38,.34),bump=1.4,dirt=.75,jit=.2),(.36,.34,.31),(.36,.37,.38)),
 ('metal',st_metal,dict(col=(.13,.16,.19),rough=.45,dirt=.35),(.3,.31,.33),(.1,.1,.11)),
]
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
    out='./bld'; SZ=1024
    for k in [int(q) for q in a]:
        nm,fn,wk,tr,fr=ST[k]; s=Scene(W*4,H*4); r=random.Random(100+k); common(s,fr); wk=dict(wk); s.mat('wall',wk.pop('col'),**wk); s.mat('trim',tr,.6,dirt=.3); s.mat('groove',g,.9,dirt=0,bevel=.001)
        s.mat('span',{6:(.05,.085,.12),7:(.07,.05,.035),8:(.018,.02,.026)}.get(k,(.1,.1,.1)),.2,idx=2,dirt=.1)
        for j in range(4):
            for i in range(4): s.ox,s.oy=i*W,j*H; s.rec=(i==0 and j==0); fn(s,i,j,r)
        s.build(); p=f'/tmp/f{k}.exr'; (os.environ.get('SKIP') or s.render(p,1024,1448,24))
        d=load(p); key=lambda t:[c for c in d if t in c]
        G=lambda t,cs:np.stack([d[[c for c in d if t in c and c.endswith('.'+q)][0]] for q in cs],-1)
        alb=G('Diffuse Color','RGB') if key('Diffuse Color') else G('DiffCol','RGB'); nrm=G('Normal','XYZ'); aoK=key('Ambient Occlusion') or [c for c in d if '.AO.' in c]; ao=d[aoK[0]]; ix=d[(key('Object Index') or key('IndexOB'))[0]]
        rs=lambda im:cv2.resize(im,(SZ,SZ),interpolation=cv2.INTER_AREA)
        nn=nrm/np.maximum(np.linalg.norm(nrm,axis=-1,keepdims=True),1e-4); m1=(np.abs(ix-1)<.5)*1.+(np.abs(ix-2)<.5)*.45; nn=np.where((m1>.2)[...,None],np.array([0,0,1.]),nn)
        aoc=np.clip(ao,0,1)**1.5; al=alb*np.where(m1>.9,.35+.65*aoc,.25+.75*aoc)[...,None]
        A=(srgb(rs(al))*255+.5).astype(np.uint8); n2=rs(nn.astype(np.float32)); B=np.stack([n2[...,0]*.5+.5,n2[...,1]*.5+.5,rs(m1.astype(np.float32))],-1); B=(np.clip(B,0,1)*255+.5).astype(np.uint8)
        cv2.imwrite(f'{out}/f{k}_a.webp',A[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,88]);cv2.imwrite(f'{out}/f{k}_b.webp',B[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,90]);json.dump(s.relief,open(f'/tmp/rel{k}.json','w'))
        print('DONE',k,nm,A.mean(),os.path.getsize(f'{out}/f{k}_a.webp'),os.path.getsize(f'{out}/f{k}_b.webp'),len(s.relief),flush=True)
