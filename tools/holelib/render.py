"""Cycles (bpy) helpers: convert Mesh -> Blender, preview renders. World Y-up -> Blender Z-up: (x,y,z)->(x,-z,y)"""
import bpy, numpy as np, os, json, math, cv2
from .mesh import ROOT, Mesh, split_normals, _mats
TEX=os.path.join(ROOT,'assets','tex')
def b2(v): v=np.asarray(v,float); return np.stack([v[...,0],-v[...,2],v[...,1]],-1)
_MATS={}
_slot=None
def _wait_slot(n=3):
    """only n Blender jobs at once on this small machine; the slot frees itself when the process ends"""
    global _slot
    if _slot: return
    import fcntl,time
    while True:
        for i in range(n):
            f=open(f'/tmp/render_slot_{i}','w')
            try: fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB); _slot=f; return
            except OSError: f.close()
        time.sleep(.5)
def reset(spp=24,threads=1,w=480,h=300):
    _wait_slot(); bpy.ops.wm.read_factory_settings(use_empty=True); _MATS.clear(); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=spp; s.cycles.use_denoising=True
    try: s.cycles.denoiser='OPENIMAGEDENOISE'
    except Exception: pass
    s.cycles.max_bounces=5; s.cycles.diffuse_bounces=4; s.cycles.glossy_bounces=1; s.cycles.transparent_max_bounces=6; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.05; s.cycles.caustics_reflective=False; s.cycles.caustics_refractive=False
    s.render.threads_mode='FIXED'; s.render.threads=threads; s.render.resolution_x=w; s.render.resolution_y=h; s.render.resolution_percentage=100; s.view_settings.view_transform='Filmic' if False else 'AgX'
    s.render.image_settings.file_format='PNG'; W=bpy.data.worlds.new('w'); s.world=W; W.use_nodes=True; return s
def ambient(c,strength): n=bpy.context.scene.world.node_tree.nodes; bg=n.get('Background'); bg.inputs[0].default_value=(*c,1); bg.inputs[1].default_value=strength
_M=None
def mats():
    global _M
    if _M is None: _M=_mats()
    return _M
def material(name,bake_tex=None):
    """material by contract name; bake_tex image node becomes the active bake target"""
    key=(name,bake_tex.name if bake_tex else None)
    if key in _MATS: return _MATS[key]
    d=mats().get(name); m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; n=nt.nodes; n.clear(); o=n.new('ShaderNodeOutputMaterial'); L=nt.links.new
    bs=n.new('ShaderNodeBsdfDiffuse'); sh=bs.outputs[0]
    if d and os.path.exists(os.path.join(TEX,d['tex'])):
        p=os.path.join(TEX,d['tex']); im=bpy.data.images.load(p,check_existing=True); t=n.new('ShaderNodeTexImage'); t.image=im; uv=n.new('ShaderNodeUVMap'); uv.uv_map='uv'; L(uv.outputs[0],t.inputs[0]); L(t.outputs[0],bs.inputs[0]); mode=d.get('mode','opaque'); e=d.get('emissive',0)
        if mode=='add': em=n.new('ShaderNodeEmission'); L(t.outputs[0],em.inputs[0]); em.inputs[1].default_value=1.; tr=n.new('ShaderNodeBsdfTransparent'); a=n.new('ShaderNodeAddShader'); L(em.outputs[0],a.inputs[0]);L(tr.outputs[0],a.inputs[1]); sh=a.outputs[0]
        else:
            if e: em=n.new('ShaderNodeEmission'); L(t.outputs[0],em.inputs[0]); em.inputs[1].default_value=e; a=n.new('ShaderNodeAddShader'); L(sh,a.inputs[0]);L(em.outputs[0],a.inputs[1]); sh=a.outputs[0]
            if d.get('env',0)>.15 and not bake_tex: g=n.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.35; mx=n.new('ShaderNodeMixShader'); mx.inputs[0].default_value=min(.6,d['env']*.6); L(t.outputs[0],g.inputs[0]); L(sh,mx.inputs[1]); L(g.outputs[0],mx.inputs[2]); sh=mx.outputs[0]
            if mode in('cutout','blend'):
                tr=n.new('ShaderNodeBsdfTransparent'); mx=n.new('ShaderNodeMixShader')
                if mode=='cutout': gt=n.new('ShaderNodeMath'); gt.operation='GREATER_THAN'; gt.inputs[1].default_value=.5; L(t.outputs[1],gt.inputs[0]); L(gt.outputs[0],mx.inputs[0])
                else: L(t.outputs[1],mx.inputs[0])
                L(tr.outputs[0],mx.inputs[1]); L(sh,mx.inputs[2]); sh=mx.outputs[0]
    else:
        h=sum(map(ord,name)); bs.inputs[0].default_value=(.25+.3*((h*37)%97)/97,.25+.3*((h*53)%89)/89,.25+.3*((h*71)%83)/83,1)
    if bake_tex: t2=n.new('ShaderNodeTexImage'); t2.image=bake_tex; u=n.new('ShaderNodeUVMap'); u.uv_map='lm'; L(u.outputs[0],t2.inputs[0]); n.active=t2; t2.select=True
    L(sh,o.inputs[0]); _MATS[key]=m; return m
def make_object(name,mesh,smooth=62,bake_tex=None,skip=()):
    """Mesh -> one Blender object, one slot per material"""
    Vs=[];Fs=[];Ns=[];Us=[];MI=[];ml=[];o=0
    for k,(v,f,u) in mesh.parts.items():
        if k in skip or len(f)==0: continue
        P,N,U,F=split_normals(v,f,u,smooth)
        if len(F)==0: continue
        Vs.append(P);Ns.append(N);Us.append(U);Fs.append(F+o);MI.append(np.full(len(F),len(ml)));ml.append(k);o+=len(P)
    if not Vs: return None
    return raw_object(name,np.vstack(Vs),np.vstack(Fs),np.vstack(Ns),np.vstack(Us),np.concatenate(MI),ml,bake_tex=bake_tex)
def raw_object(name,V,F,N,U,MI,ml,uv2=None,bake_tex=None):
    me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',b2(V).astype(np.float32).ravel()); me.loops.add(len(F)*3); me.loops.foreach_set('vertex_index',F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(len(F),dtype=np.int32)*3)
    try: me.polygons.foreach_set('loop_total',np.full(len(F),3,np.int32))
    except Exception: pass
    me.polygons.foreach_set('material_index',MI.astype(np.int32)); me.update(calc_edges=True)
    ul=me.uv_layers.new(name='uv'); ul.data.foreach_set('uv',U[F.ravel()].astype(np.float32).ravel())
    if uv2 is not None: q=me.uv_layers.new(name='lm'); q.data.foreach_set('uv',uv2[F.ravel()].astype(np.float32).ravel()); me.uv_layers.active=q
    me.normals_split_custom_set_from_vertices(b2(N).astype(np.float32))
    for k in ml: me.materials.append(material(k,bake_tex))
    ob=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(ob); return ob
def add_light(l,scale=1.0):
    d=bpy.data.lights.new('l','POINT'); d.energy=l['i']*scale; d.color=l['c']; d.shadow_soft_size=l.get('rad',.05); o=bpy.data.objects.new('l',d); o.location=b2(np.array(l['p'])); bpy.context.scene.collection.objects.link(o); return o
def camera(pos,yaw,pitch,fov=75):
    """yaw deg: 0 looks to -z (north), 90 looks west?? -> we use: 0=north(-z), 90=east(+x), 180=south, 270=west"""
    c=bpy.data.cameras.new('c'); c.angle=math.radians(fov); c.clip_start=.03; c.clip_end=200; o=bpy.data.objects.new('c',c); o.location=b2(np.array(pos,float)); o.rotation_euler=(math.radians(90+pitch),0,math.radians(-yaw)); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera=o; return o
def render(path):
    s=bpy.context.scene; s.render.filepath=path; bpy.ops.render.render(write_still=True); return cv2.imread(path)
def turntable(m,sz=300):
    s=reset(12,1,sz,sz); lo,hi=m.bounds(); c=(lo+hi)/2; r=np.linalg.norm(hi-lo)/2+1e-3; ambient((.35,.42,.55),.55); make_object('o',m)
    from .mesh import grid
    if 'stone_floor' in mats(): make_object('f',grid('stone_floor',r*14,r*14,1,1).move(c[0],lo[1]-.002,c[2]))
    add_light(dict(p=[c[0]-r*1.6,c[1]+r*2.2,c[2]+r*2.0],i=260*r*r,c=(1,.82,.6),rad=r*.3)); add_light(dict(p=[c[0]+r*2.2,c[1]+r*1.2,c[2]-r*1.2],i=140*r*r,c=(.45,.65,1),rad=r*.3))
    d=r*2.55; y=28; e=20; camera([c[0]+d*math.sin(math.radians(y))*math.cos(math.radians(e)),c[1]+d*math.sin(math.radians(e)),c[2]+d*math.cos(math.radians(y))*math.cos(math.radians(e))],-y,-e,48); p='/tmp/_tt%d.png'%os.getpid(); return render(p)
