# Real 3D parts: rooftop plant, balcony fittings, exterior stairs. Vertex colours carry paint x baked AO.
import bpy,bmesh,math,random,json,struct,base64,sys
import numpy as np
from mathutils import Vector,Matrix
OUT={}
WHITE=(.6,.61,.6);GREY=(.33,.34,.35);DK=(.05,.052,.055);STEEL=(.25,.26,.28);GALV=(.42,.44,.46);CREAM=(.58,.54,.44);CONC=(.34,.33,.31);RUST=(.26,.12,.06);BLUE=(.12,.22,.36);RED=(.5,.05,.04);GRN=(.1,.22,.12)
class P:
    def __init__(s): s.v=[];s.f=[];s.c=[]
    def add(s,v,f,c): b=len(s.v);s.v+=[tuple(q) for q in v];s.f+=[tuple(b+i for i in q) for q in f];s.c+=[c]*len(f)
    def box(s,x,y,z,w,h,d,c,bev=0,ry=0):   # centre x,z ; base y
        bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=(w,h,d),verts=bm.verts)
        if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=1,affect='EDGES')
        bmesh.ops.transform(bm,matrix=Matrix.Translation((x,y+h/2,z))@Matrix.Rotation(ry,4,'Y'),verts=bm.verts);bm.verts.index_update()
        s.add([v.co for v in bm.verts],[[v.index for v in f.verts] for f in bm.faces],c);bm.free()
    def cyl(s,a,b,r,c,n=8,r2=None,cap=True):
        a,b=Vector(a),Vector(b);d=(b-a).normalized();u=d.orthogonal().normalized();w=d.cross(u);r2=r if r2 is None else r2;v=[]
        for i in range(n): t=2*math.pi*i/n;q=u*math.cos(t)+w*math.sin(t);v+=[a+q*r,b+q*r2]
        f=[(2*i,2*((i+1)%n),2*((i+1)%n)+1,2*i+1) for i in range(n)]
        if cap: f+=[tuple(2*i+1 for i in range(n)),tuple(2*i for i in reversed(range(n)))]
        s.add(v,f,c)
    def fan(s,x,y,z,r,axis='z'):   # recessed fan with guard
        ax={'z':Vector((0,0,1)),'y':Vector((0,1,0))}[axis];o=Vector((x,y,z));s.cyl(o,o+ax*.03,r,DK,16)
        u=ax.orthogonal().normalized();w=ax.cross(u)
        for i in range(4):
            t=i*math.pi/2+.4;a=u*math.cos(t)+w*math.sin(t);p=a.cross(ax);q=o+ax*.035;s.add([q+p*.05*r,q+a*r*.85+p*.28*r+ax*.02,q+a*r*.85-p*.12*r,q-p*.05*r],[(0,1,2,3),(3,2,1,0)],GREY)
        for k in (.5,1.):
            n=16;v=[]
            for i in range(n):
                t=2*math.pi*i/n;d=u*math.cos(t)+w*math.sin(t);v+=[o+ax*.06+d*r*k,o+ax*.06+d*(r*k-.02)]
            s.add(v,[(2*i,2*((i+1)%n),2*((i+1)%n)+1,2*i+1) for i in range(n)],GALV)
        for d in (u,w): e=d.cross(ax)*.012;s.add([o+ax*.062-d*r-e,o+ax*.062+d*r-e,o+ax*.062+d*r+e,o+ax*.062-d*r+e],[(0,1,2,3),(3,2,1,0)],GALV)
def louvers(p,x,y0,y1,z,w,n,c=DK):
    for i in range(n): p.box(x,y0+(y1-y0)*(i+.2)/n,z,w,(y1-y0)/n*.45,.03,c)
def finish(p,name,ao=1.2,smooth=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    me=bpy.data.meshes.new(name);me.from_pydata(p.v,[],p.f);bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces) if not getattr(p,'open',0) else None;bm.to_mesh(me);bm.free()
    a=me.color_attributes.new('AO','BYTE_COLOR','CORNER');me.color_attributes.active_color=a;o=bpy.data.objects.new(name,me);sc=bpy.context.scene;sc.collection.objects.link(o)
    g=bpy.data.meshes.new('g');g.from_pydata([(-30,-.01,-30),(30,-.01,-30),(30,-.01,30),(-30,-.01,30)],[],[(3,2,1,0)]);go=bpy.data.objects.new('g',g)
    if getattr(p,'floor',True): sc.collection.objects.link(go)
    if getattr(p,'wall',False):
        g2=bpy.data.meshes.new('w');g2.from_pydata([(-30,-30,0),(30,-30,0),(30,30,0),(-30,30,0)],[],[(0,1,2,3)]);sc.collection.objects.link(bpy.data.objects.new('w',g2))
    m=bpy.data.materials.new('m');m.use_nodes=True;me.materials.append(m);w=bpy.data.worlds.new('w');sc.world=w;w.light_settings.distance=ao
    sc.render.engine='CYCLES';sc.cycles.samples=48;bpy.context.view_layer.objects.active=o;o.select_set(True);sc.render.bake.target='VERTEX_COLORS';bpy.ops.object.bake(type='AO')
    me.calc_loop_triangles();pos=[];nor=[];col=[];cd=[tuple(x.color)[0] for x in a.data]
    for t in me.loop_triangles:
        c=p.c[t.polygon_index]
        for li,vi in zip(t.loops,t.vertices): pos.append(me.vertices[vi].co[:]);nor.append(t.normal[:]);k=.22+.78*min(1,cd[li])**1.1;col.append([q*k for q in c])
    P_=np.array(pos,np.float32);N_=np.array(nor,np.float32);C_=np.clip(np.array(col),0,1)**.5
    q=np.concatenate([np.round(P_*200).astype(np.int32),np.round(N_*20).astype(np.int32),np.round(C_*40).astype(np.int32)],1);_,ix,inv=np.unique(q,axis=0,return_index=True,return_inverse=True);inv=inv.reshape(-1)
    e=lambda x:base64.b64encode(x.tobytes()).decode()
    OUT[name]=dict(p=e(np.round(P_[ix]*1000).astype('<i2')),n=e(np.round(N_[ix]*127).astype('i1')),c=e(np.round(C_[ix]*255).astype('u1')),i=e(inv.astype('<u2')),t=len(inv)//3);print('PROP',name,'tris',len(inv)//3,'verts',len(ix),flush=True)
R=random.Random(5)
def cooling():      # round-top cooling tower, 2.6 m
    p=P();[p.box(x,0,z,.14,.35,.14,STEEL) for x in(-1,1) for z in(-1,1)];p.box(0,.35,0,2.5,.3,2.5,GREY,.03);p.box(0,.65,0,2.3,1.5,2.3,CREAM,.04)
    for s_ in (0,1):
        for sg in (-1,1):
            for i in range(9): (p.box(0,.75+i*.14,sg*1.17,2.1,.06,.05,GREY) if s_ else p.box(sg*1.17,.75+i*.14,0,.05,.06,2.1,GREY))
    p.box(0,2.15,0,2.5,.12,2.5,CREAM,.03);p.cyl((0,2.27,0),(0,2.75,0),.95,CREAM,20,.88,False);p.fan(0,2.45,0,.9,'y');p.cyl((1.4,0,.6),(1.4,1.2,.6),.09,GALV);p.cyl((1.4,1.2,.6),(1.1,1.2,.6),.09,GALV);p.box(1.33,0,-.5,.06,2.9,.06,GALV);p.box(1.33,0,-.9,.06,2.9,.06,GALV);[p.box(1.33,.3+i*.33,-.7,.04,.04,.4,GALV) for i in range(8)];finish(p,'cooling')
def vrf():          # row of three VRF outdoor units
    p=P()
    for k in range(3):
        x=(k-1)*1.32;p.box(x,.18,0,1.24,1.62,.78,WHITE,.02);p.box(x-.5,0,0,.08,.18,.8,STEEL);p.box(x+.5,0,0,.08,.18,.8,STEEL);p.fan(x-.3,1.8,0,.27,'y');p.fan(x+.3,1.8,0,.27,'y');louvers(p,x-.2,.5,1.7,.4,.72,9);p.box(x+.42,.35,.392,.3,1.35,.015,(.5,.51,.5));p.box(x+.42,1.45,.402,.16,.08,.012,BLUE);louvers(p,x,.5,1.7,-.4,1.05,9)
    p.cyl((-1.9,.1,-.55),(1.9,.1,-.55),.06,GALV);p.cyl((-1.9,.22,-.55),(1.9,.22,-.55),.05,CREAM);finish(p,'vrf')
def tank():         # sectional FRP water tank on a steel frame, the classic Japanese roof silhouette
    p=P()
    for z in (-.9,0,.9): p.box(0,.0,z,3.3,.2,.16,CONC);p.box(0,.2,z,3.2,.16,.1,STEEL)
    for a in range(3):
        for b in range(2):
            y=.36+b;x=a-1
            for z,sg in ((1.0,1),(-1.0,-1)):
                p.box(x,y,z-.02*sg,.97,.97,.04,CREAM);q=[(x-.4,y+.09,z),(x+.4,y+.09,z),(x+.4,y+.89,z),(x-.4,y+.89,z),(x,y+.49,z+.11*sg)];p.add(q,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],CREAM)
    for a in range(2):
        for b in range(2):
            y=.36+b;z=a-.5
            for x,sg in ((1.5,1),(-1.5,-1)):
                p.box(x-.02*sg,y,z,.04,.97,.97,CREAM);q=[(x,y+.09,z-.4),(x,y+.09,z+.4),(x,y+.89,z+.4),(x,y+.89,z-.4),(x+.11*sg,y+.49,z)];p.add(q,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],CREAM)
    p.box(0,.38,0,2.92,1.94,1.92,GREY);p.box(0,2.34,0,3.06,.06,2.06,CREAM,.02);p.cyl((.8,2.4,.3),(.8,2.55,.3),.32,CREAM,14);p.cyl((-.9,2.4,0),(-.9,2.7,0),.05,GALV);p.cyl((1.75,0,-.5),(1.75,1.9,-.5),.05,GALV);p.cyl((1.75,1.9,-.5),(1.5,1.9,-.5),.05,GALV)
    for z in (.35,.75): p.box(1.72,0,z,.04,2.9,.04,GALV)
    for i in range(8): p.box(1.72,.3+i*.32,.55,.03,.03,.4,GALV)
    finish(p,'tank')
def cubicle():
    p=P();p.box(0,0,0,3.4,.15,1.7,CONC);p.box(0,.15,0,3.2,2.1,1.5,(.47,.48,.44),.02);p.box(0,2.25,0,3.4,.1,1.75,(.42,.43,.4),.02)
    for k in range(4): p.box(-1.2+k*.8,.3,.76,.74,1.85,.02,(.5,.51,.47));p.box(-.9+k*.8,1.1,.78,.04,.2,.03,DK);louvers(p,-1.2+k*.8,.4,.8,.775,.5,4);p.box(-1.2+k*.8,1.6,.773,.2,.2,.008,(.6,.5,.05) if k==1 else (.5,.51,.47))
    finish(p,'cubicle')
def penthouse():
    p=P();p.box(0,0,0,3.2,2.7,3.6,CONC,.02);p.box(0,2.7,0,3.6,.16,4,CONC,.02);p.box(-.7,0,1.81,.95,2.05,.05,(.22,.27,.25));p.box(-.38,1,1.85,.05,.14,.05,GALV);p.box(-.7,2.15,2.1,1.3,.06,.65,GALV);p.box(.75,1.2,1.81,.7,.7,.04,DK);louvers(p,.75,1.22,1.88,1.84,.66,7,GALV);p.box(-.7,2.35,1.83,.3,.12,.06,(.9,.88,.7));p.box(-1.62,.2,.4,.05,2.9,.05,GALV);p.box(-1.62,.2,0,.05,2.9,.05,GALV);[p.box(-1.62,.4+i*.32,.2,.03,.03,.4,GALV) for i in range(8)]
    p.cyl((1.2,2.86,-1.2),(1.2,5,-1.2),.03,GALV,6)
    for i,l in enumerate((.9,.8,.7,.6,.5)): p.cyl((1.2-l/2,4.8,-1.6+i*.2),(1.2+l/2,4.8,-1.6+i*.2),.012,GALV,4)
    p.cyl((1.2,4.8,-1.7),(1.2,4.8,-.7),.014,GALV,4);finish(p,'penthouse')
def duct():
    p=P();S=(.45,.47,.49)
    for i in range(5): p.box(-2+i,.45,0,.97,.7,.8,S,.01);p.box(-1.5+i,.42,0,.05,.76,.86,GALV)
    for x in (-2,0,2): p.box(x,0,.35,.06,.45,.06,STEEL);p.box(x,0,-.35,.06,.45,.06,STEEL)
    p.box(2.8,.0,0,.75,1.7,.8,S,.02);p.add([(2.4,1.7,-.4),(3.2,1.7,-.4),(3.2,1.7,.4),(2.4,1.7,.4),(2.7,2.3,-.4),(3.6,2.1,-.4),(3.6,2.1,.4),(2.7,2.3,.4)],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],S);p.cyl((-1.2,1.15,0),(-1.2,1.6,0),.3,GALV,14);p.cyl((-1.2,1.6,0),(-1.2,1.75,0),.42,GALV,14,.2);p.cyl((.6,1.15,0),(.6,1.5,0),.25,GALV,14);p.cyl((.6,1.5,0),(.6,1.62,0),.36,GALV,14,.15);finish(p,'duct')
def antenna():
    p=P();p.box(0,0,0,.9,.25,.9,CONC);p.cyl((0,.25,0),(0,7.5,0),.07,GALV,8)
    for k in range(3):
        a=k*2.094;d=Vector((math.cos(a),0,math.sin(a)));p.cyl(d*.07+Vector((0,6,0)),d*.6+Vector((0,6,0)),.03,GALV,4);q=d*.68;p.box(q.x,5.2,q.z,.3,1.9,.16,WHITE,.02,math.pi/2-a);p.cyl((0,3.4,0),(d.x*1.8,0,d.z*1.8),.012,GALV,4)
    p.cyl((0,4.4,.1),(0,4.4,.35),.45,WHITE,16,.4);finish(p,'antenna',2)
def balcony():      # one 2.4 m bay: steel balusters, handrail, divider, slab nose. wall at z=0, slab top y=.0
    p=P();p.floor=False;p.wall=True;A=(.3,.31,.32)
    p.box(0,-.17,.47,2.4,.17,.96,(.5,.49,.46));p.box(0,-.2,.93,2.4,.05,.05,(.4,.39,.37));p.box(0,1.05,.9,2.4,.05,.07,A);p.box(0,.09,.9,2.4,.04,.04,A)
    for i in range(20): p.box(-1.14+i*.12,.13,.9,.022,.92,.022,A)
    p.box(-1.19,0,.9,.05,1.1,.05,A);p.box(1.185,.02,.46,.03,1.9,.8,(.55,.56,.55));p.cyl((1.08,-.17,.08),(1.08,3.23,.08),.045,(.42,.41,.39),8,None,False);p.cyl((-.9,-.17,.5),(-.9,-.3,.5),.03,GREY,6);finish(p,'balcony',.8)
def balac():        # AC unit + clutter for balconies / wall brackets
    p=P();p.floor=False;p.wall=True;p.box(0,.06,.18,.8,.56,.3,WHITE,.015);p.fan(-.1,.34,.33,.21);louvers(p,.28,.12,.52,.335,.16,6);p.box(-.3,0,.18,.06,.06,.36,STEEL);p.box(.3,0,.18,.06,.06,.36,STEEL);p.cyl((.44,.2,.1),(.44,1.7,.05),.03,CREAM,6);p.cyl((.44,1.7,.05),(.44,1.7,0),.03,CREAM,6);finish(p,'balac',.5)
def laundry():
    p=P();p.open=1;p.floor=False;p.cyl((-1,1.9,.6),(1,1.9,.6),.018,GALV,6)
    for k,(x,w,h,c) in enumerate([(-.75,.42,.62,(.62,.62,.6)),(-.25,.4,.5,(.2,.32,.5)),(.2,.36,.85,(.6,.55,.5)),(.65,.44,.6,(.5,.12,.14))]):
        v=[];n=5
        for j in range(3):
            for i in range(n): v.append((x-w/2+w*i/(n-1),1.9-h*j/2,.6+.035*math.sin(i*2.1+k+j)*(j+.4)))
        f=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(2) for i in range(n-1)];p.add(v,f,c);p.add([(a,b,d-.004) for a,b,d in v],[q[::-1] for q in f],c)
    finish(p,'laundry',.4)
def stairs():       # one storey (3.4 m) of a switch-back steel fire stair, wall at z=0
    p=P();p.floor=False;p.wall=True;C=(.24,.27,.28)
    for sg,z,y0 in ((1,.55,0),(-1,1.45,1.7)):
        n=8
        for i in range(n): p.box(sg*(-1.05+i*.3),y0+(i+1)*1.7/n-.04,z,.29,.04,.82,C)
        for zz in (z-.42,z+.42): a=Vector((sg*-1.25,y0-.02,zz));b=Vector((sg*1.25,y0+1.68,zz));p.add([a+Vector((0,-.12,-.02)),b+Vector((0,-.12,-.02)),b+Vector((0,.1,-.02)),a+Vector((0,.1,-.02)),a+Vector((0,-.12,.02)),b+Vector((0,-.12,.02)),b+Vector((0,.1,.02)),a+Vector((0,.1,.02))],[(0,3,2,1),(4,5,6,7),(3,7,6,2),(0,1,5,4)],C)
        zz=z+.42 if sg<0 else z+.42;p.cyl((sg*-1.25,y0+1,zz),(sg*1.25,y0+2.7,zz),.022,C,5)
        for i in range(8): t=(i+.5)/8;p.box(sg*(-1.25+2.5*t),y0+1.7*t,zz,.02,1.0,.02,C)
    for sg,y in ((1,1.7),(-1,3.4)):
        p.box(sg*1.7,y-.08,1,.95,.08,1.8,C);p.box(sg*2.15,y+1,1,.04,.04,1.8,C);p.box(sg*2.15,y+.5,1,.03,.03,1.8,C);p.box(sg*1.7,y+1,1.88,.95,.04,.04,C);[p.box(sg*2.15,y,.15+i*.24,.02,1,.02,C) for i in range(8)]
    for sg in (-1,1): p.box(sg*2.12,0,1.86,.1,3.4,.1,C);p.box(sg*2.12,0,.1,.1,3.4,.1,C)
    finish(p,'stairs',1)
def frame():        # billboard scaffold, 6 m wide 3 m tall unit
    p=P();C=STEEL
    for x in (-2.8,-.95,.95,2.8): p.box(x,0,0,.1,3,.1,C);p.box(x,0,-1.6,.12,.15,.12,CONC);p.cyl((x,.1,-1.6),(x,2.6,0),.04,C,5)
    for y in (.1,1.5,2.9): p.box(0,y,0,5.7,.08,.08,C)
    for a,b in ((-2.8,-.95),(.95,2.8)): p.cyl((a,.1,0),(b,1.5,0),.025,C,4);p.cyl((b,.1,0),(a,1.5,0),.025,C,4)
    p.box(0,1.45,-.4,5.7,.04,.6,GALV);p.box(0,2.45,-.68,5.7,.03,.03,GALV);finish(p,'frame')
def meter():        # street-level clutter: gas meters + pipes + mailbox + bin
    p=P();p.wall=True
    for i in range(3): p.box(-.7+i*.42,.9,.14,.3,.36,.2,(.5,.51,.5),.02);p.box(-.7+i*.42,1.08,.245,.16,.08,.01,DK);p.cyl((-.78+i*.42,1.26,.12),(-.78+i*.42,2.2,.06),.022,CREAM,5);p.cyl((-.62+i*.42,1.26,.12),(-.62+i*.42,1.5,.12),.022,CREAM,5)
    p.cyl((-.95,1.5,.1),(.5,1.5,.1),.03,CREAM,6);p.box(.95,0,.35,.55,.95,.5,BLUE,.03);p.box(.95,.95,.35,.6,.06,.55,(.08,.15,.26),.02);finish(p,'meter',.6)
for f in (cooling,vrf,tank,cubicle,penthouse,duct,antenna,balcony,balac,laundry,stairs,frame,meter): f()
json.dump(OUT,open('./bld/props.json','w'),separators=(',',':'))
import os;print(os.path.getsize('./bld/props.json'))
