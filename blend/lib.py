import bpy, math, random, os, numpy as np
from collections import defaultdict
W,H=2.4,3.4
class Scene:
    """mesh accumulator: everything lives in the XY plane, camera looks down -Z, +Z is out of the wall"""
    def __init__(s, tw, th):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s.tw,s.th=tw,th; s.g=defaultdict(lambda:([],[])); s.m={}; s.idx={}; s.relief=[]; s.rec=False; s.ox=s.oy=0
    def bx(s,m,x0,x1,y0,y1,z0,z1,r=False):
        x0+=s.ox;x1+=s.ox;y0+=s.oy;y1+=s.oy
        v,f=s.g[m]; b=len(v)
        v+= [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
        f+= [(b+4,b+5,b+6,b+7),(b,b+1,b+5,b+4),(b+1,b+2,b+6,b+5),(b+2,b+3,b+7,b+6),(b+3,b,b+4,b+7)]
        if r and s.rec: s.relief.append([round(q,3) for q in (x0-s.ox,x1-s.ox,y0-s.oy,y1-s.oy,z1)])
    def cyl(s,m,a,b,r,n=12,r2=None):
        from mathutils import Vector
        a=Vector(a)+Vector((s.ox,s.oy,0));b=Vector(b)+Vector((s.ox,s.oy,0));d=(b-a).normalized();u=d.orthogonal().normalized();w=d.cross(u);r2=r if r2 is None else r2
        v,f=s.g[m];k=len(v)
        for i in range(n):
            t=2*math.pi*i/n;c=u*math.cos(t)+w*math.sin(t);v.append(tuple(a+c*r));v.append(tuple(b+c*r2))
        for i in range(n):
            j=(i+1)%n;f.append((k+2*i,k+2*j,k+2*j+1,k+2*i+1))
        f.append(tuple(k+2*i+1 for i in range(n)));f.append(tuple(k+2*i for i in reversed(range(n))))
    def grid(s,m,x0,x1,y0,y1,fn,nx,ny):
        v,f=s.g[m];b=len(v)
        for j in range(ny+1):
            for i in range(nx+1):
                x=x0+(x1-x0)*i/nx;y=y0+(y1-y0)*j/ny;v.append((x+s.ox,y+s.oy,fn(x,y)))
        for j in range(ny):
            for i in range(nx):
                k=b+j*(nx+1)+i;f.append((k,k+1,k+nx+2,k+nx+1))
    def text(s,m,t,cx,cy,size,z,depth=.03,maxw=None,vert=False):
        cu=bpy.data.curves.new('t','FONT');cu.font=s.font();cu.body='\n'.join(t) if vert else t;cu.align_x='CENTER';cu.align_y='CENTER';cu.size=size;cu.extrude=depth/2;cu.space_line=.82 if vert else 1;cu.resolution_u=4
        o=bpy.data.objects.new('t',cu);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.update()
        sx=1
        if maxw and o.dimensions.x>maxw: sx=maxw/o.dimensions.x
        me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        v,f=s.g[m];b=len(v)
        v+=[(p.co.x*sx+cx+s.ox,p.co.y*(sx if vert else 1)+cy+s.oy,p.co.z+z) for p in me.vertices];f+=[tuple(b+i for i in q.vertices) for q in me.polygons]
        bpy.data.objects.remove(o)
    def font(s):
        if not getattr(s,'_f',None): s._f=bpy.data.fonts.load('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc') if os.path.exists('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc') else bpy.data.fonts.load('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
        return s._f
    # ---- materials: all noise is wrapped on a torus so the tile repeats without a seam
    def mat(s,name,col,rough=.7,metal=0,pat=None,dirt=.35,bump=.0,emit=0,idx=0,bevel=.012,jit=.12):
        m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; N.clear(); s.m[name]=m; s.idx[name]=idx; m.pass_index=idx
        def n(t,**k):
            q=N.new(t)
            for a,b in k.items(): setattr(q,a,b)
            return q
        out=n('ShaderNodeOutputMaterial')
        if emit:
            e=n('ShaderNodeEmission');e.inputs[0].default_value=(*col,1);e.inputs[1].default_value=emit
            # albedo is still wanted by day: mix with a diffuse of the same colour
            d=n('ShaderNodeBsdfDiffuse');d.inputs[0].default_value=(*[min(c,.8) for c in col],1);a=n('ShaderNodeAddShader');L.new(e.outputs[0],a.inputs[0]);L.new(d.outputs[0],a.inputs[1]);L.new(a.outputs[0],out.inputs[0]);return m
        tc=n('ShaderNodeTexCoord');sp=n('ShaderNodeSeparateXYZ');L.new(tc.outputs['Object'],sp.inputs[0])
        def M(op,a,b=0.):
            q=n('ShaderNodeMath',operation=op)
            for i,v in enumerate((a,b)):
                if isinstance(v,(int,float)): q.inputs[i].default_value=v
                else: L.new(v,q.inputs[i])
            return q.outputs[0]
        ux=M('MULTIPLY',sp.outputs[0],2*math.pi/s.tw);vy=M('MULTIPLY',sp.outputs[1],2*math.pi/s.th);C=(M('COSINE',ux),M('SINE',ux),M('COSINE',vy),M('SINE',vy))
        def noise(fx,fy,det=3,off=0):
            r1=s.tw*fx/(2*math.pi);r2=s.th*fy/(2*math.pi);cb=n('ShaderNodeCombineXYZ')
            for i,(c,r) in enumerate(((C[0],r1),(C[1],r1),(C[2],r2))): L.new(M('ADD',M('MULTIPLY',c,r),off),cb.inputs[i])
            q=n('ShaderNodeTexNoise',noise_dimensions='4D');q.inputs['Scale'].default_value=1;q.inputs['Detail'].default_value=det;L.new(cb.outputs[0],q.inputs['Vector']);L.new(M('MULTIPLY',C[3],r2),q.inputs['W']);return q.outputs[0]
        def ramp(v,a,b):
            q=n('ShaderNodeMapRange');q.interpolation_type='SMOOTHSTEP';L.new(v,q.inputs[0]);q.inputs[1].default_value=a;q.inputs[2].default_value=b;return q.outputs[0]
        def mul(c,f):   # colour * scalar
            q=n('ShaderNodeVectorMath',operation='SCALE')
            if isinstance(c,tuple): q.inputs[0].default_value=c
            else: L.new(c,q.inputs[0])
            L.new(f,q.inputs['Scale']);return q.outputs[0]
        h=None; c=tuple(col)
        if pat:
            bw,rh,mo,mc,c2=pat; b=n('ShaderNodeTexBrick');b.offset=.5 if bw>0 else 0;bw=abs(bw)
            L.new(tc.outputs['Object'],b.inputs['Vector']);b.inputs['Scale'].default_value=1;b.inputs['Brick Width'].default_value=bw;b.inputs['Row Height'].default_value=rh;b.inputs['Mortar Size'].default_value=mo;b.inputs['Mortar Smooth'].default_value=.1
            b.inputs['Color1'].default_value=(*col,1);b.inputs['Color2'].default_value=(*c2,1);b.inputs['Mortar'].default_value=(*mc,1);c=b.outputs[0];h=M('SUBTRACT',1.,b.outputs[1])
        big=noise(.35,.3,4);fine=noise(9,9,3,3.);st=noise(5.,.22,3,7.)
        f=M('ADD',1-jit,M('MULTIPLY',big,jit*2)); f=M('MULTIPLY',f,M('ADD',.93,M('MULTIPLY',fine,.14)))
        if dirt: f=M('MULTIPLY',f,M('SUBTRACT',1.,M('MULTIPLY',ramp(st,.5,.78),dirt)))
        c=mul(c,f)
        p=n('ShaderNodeBsdfPrincipled');L.new(c,p.inputs['Base Color']);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=0
        bv=n('ShaderNodeBevel',samples=4);bv.inputs[0].default_value=bevel;nn=bv.outputs[0]
        if h is not None or bump:
            q=n('ShaderNodeBump');q.inputs['Strength'].default_value=1;q.inputs['Distance'].default_value=.006 if h is not None else .004*bump
            hh=h if h is not None else fine
            if h is not None and bump: hh=M('ADD',h,M('MULTIPLY',fine,bump*.6))
            L.new(hh,q.inputs['Height']);L.new(nn,q.inputs['Normal']);nn=q.outputs[0]
        L.new(nn,p.inputs['Normal']);L.new(p.outputs[0],out.inputs[0]);return m
    def build(s,wrapy=True):
        col=bpy.context.scene.collection
        for k,(v,f) in s.g.items():
            me=bpy.data.meshes.new(k);me.from_pydata(v,[],f);me.materials.append(s.m[k]);me.validate();me.update()
            for ix in (-1,0,1):
                for iy in ((-1,0,1) if wrapy else (0,)):
                    o=bpy.data.objects.new(k,me);o.location=(ix*s.tw,iy*s.th,0);o.pass_index=s.idx[k];col.objects.link(o)
    def render(s,path,rx,ry,samples=48,world=(0,0,0),denoise=False,ao=.5,bounces=0):
        sc=bpy.context.scene;sc.render.engine='CYCLES';c=sc.cycles;c.device='CPU';c.samples=samples;c.use_adaptive_sampling=False;c.use_denoising=denoise;c.max_bounces=bounces;c.sample_clamp_indirect=4;c.pixel_filter_type='BLACKMAN_HARRIS'
        ca=bpy.data.cameras.new('c');ca.type='ORTHO';ca.ortho_scale=max(s.tw,s.th);ca.clip_end=60;co=bpy.data.objects.new('c',ca);co.location=(s.tw/2,s.th/2,20);sc.collection.objects.link(co);sc.camera=co
        r=sc.render;r.resolution_x=rx;r.resolution_y=ry;r.resolution_percentage=100;r.use_persistent_data=False
        w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=w.node_tree.nodes.get('Background')
        if bg: bg.inputs[0].default_value=(*world,1)
        w.light_settings.distance=ao
        vl=sc.view_layers[0];vl.use_pass_diffuse_color=True;vl.use_pass_normal=True;vl.use_pass_ambient_occlusion=True;vl.use_pass_object_index=True
        im=r.image_settings
        try: im.media_type='MULTI_LAYER_IMAGE'
        except Exception: pass
        im.file_format='OPEN_EXR_MULTILAYER';im.color_depth='16';im.exr_codec='ZIP';r.filepath=path;bpy.ops.render.render(write_still=True)
def load(path):
    import OpenEXR
    f=OpenEXR.File(path,separate_channels=True)
    return {k:np.asarray(v.pixels,dtype=np.float32) for q in f.parts for k,v in q.channels.items()}
def srgb(a): a=np.clip(a,0,1);return np.where(a<=.0031308,a*12.92,1.055*a**(1/2.4)-.055)
