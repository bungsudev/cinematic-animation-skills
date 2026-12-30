"""Blender 4.x backend. Run under blender -b --python, not normal Python."""
import random, bpy, json, sys, math
from pathlib import Path
from mathutils import Vector
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import motion

cfg_path, out = map(Path,sys.argv[sys.argv.index("--")+1:])
cfg=json.loads(cfg_path.read_text()); shot=cfg["shot"]; n=cfg["frames"]
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
sc=bpy.context.scene
sc.render.engine="CYCLES"; sc.cycles.device="CPU"; sc.cycles.samples=min(8,shot["lighting"].get("samples",32)) if cfg["preview"] else shot["lighting"].get("samples",32)
import _cycles
sc.cycles.use_denoising=bool(getattr(_cycles,"with_openimagedenoise",False)); sc.cycles.max_bounces=5; sc.cycles.diffuse_bounces=2; sc.cycles.glossy_bounces=3
sc.render.resolution_x=cfg["width"]; sc.render.resolution_y=cfg["height"]; sc.render.resolution_percentage=100
sc.render.fps=cfg["fps"]; sc.render.image_settings.file_format="PNG"; sc.render.image_settings.color_mode="RGB"
sc.frame_start=1; sc.frame_end=n; sc.render.filepath=str(out/"frame-")
sc.view_settings.view_transform="AgX"
rad=lambda v: tuple(math.radians(x) for x in v)

def mat(spec, name):
    m=bpy.data.materials.new(name); m.use_nodes=True
    nt=m.node_tree; p=nt.nodes.get("Principled BSDF")
    if "tintSeed" in spec:
        gain=random.Random(spec["tintSeed"]).uniform(.88,1.12)
        spec=dict(spec,color=[min(1,x*gain) for x in spec["color"]])
    p.inputs["Transmission Weight"].default_value=spec.get("transmission",0)
    p.inputs["IOR"].default_value=spec.get("ior",1.5)
    p.inputs["Base Color"].default_value=(*spec["color"],1)
    p.inputs["Roughness"].default_value=spec["roughness"]; p.inputs["Metallic"].default_value=spec["metallic"]
    p.inputs["Emission Color"].default_value=(*spec["color"],1); p.inputs["Emission Strength"].default_value=spec.get("emission",0)
    if spec.get("bump",0)>0:
        coords=nt.nodes.new("ShaderNodeTexCoord"); noise=nt.nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value=spec.get("noiseScale",12)
        nt.links.new(coords.outputs["Object"],noise.inputs["Vector"])
        bump=nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value=.35; bump.inputs["Distance"].default_value=spec["bump"]
        nt.links.new(noise.outputs["Fac"],bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"],p.inputs["Normal"])
    amount=spec.get("variation",0)
    if amount:
        # Map in object space after scale application. Correlate pigment and roughness.
        loc=nt.nodes.new("ShaderNodeTexCoord")
        grain=nt.nodes.new("ShaderNodeTexNoise")
        grain.inputs["Scale"].default_value=spec.get("noiseScale",12)*.25
        grain.inputs["Detail"].default_value=5
        nt.links.new(loc.outputs["Object"],grain.inputs["Vector"])
        ramp=nt.nodes.new("ShaderNodeValToRGB")
        a,b=ramp.color_ramp.elements
        a.position=.24
        b.position=.76
        a.color=(*(x*(1-.65*amount) for x in spec["color"]),1)
        b.color=(*(min(1,x*(1+.25*amount)) for x in spec["color"]),1)
        nt.links.new(grain.outputs["Fac"],ramp.inputs[0])
        nt.links.new(ramp.outputs[0],p.inputs["Base Color"])
        rough=nt.nodes.new("ShaderNodeMapRange")
        rough.inputs["From Min"].default_value=.24
        rough.inputs["From Max"].default_value=.76
        rough.inputs["To Min"].default_value=min(1,spec["roughness"]+.26*amount)
        rough.inputs["To Max"].default_value=max(.02,spec["roughness"]-.2*amount)
        nt.links.new(grain.outputs["Fac"],rough.inputs["Value"])
        nt.links.new(rough.outputs[0],p.inputs["Roughness"])
    if spec.get("transmission",0)>0:
        # Transparent shadow rays approximate light passing through shallow water.
        # Camera rays keep the physical dielectric and refractive index.
        ray=nt.nodes.new("ShaderNodeLightPath")
        mix=nt.nodes.new("ShaderNodeMixShader")
        trans=nt.nodes.new("ShaderNodeBsdfTransparent")
        trans.inputs[0].default_value=tuple(x*spec["transmission"] for x in spec["color"])+(1,)
        nt.links.new(ray.outputs["Is Shadow Ray"],mix.inputs[0])
        nt.links.new(p.outputs[0],mix.inputs[1]);nt.links.new(trans.outputs[0],mix.inputs[2])
        nt.links.new(mix.outputs[0],nt.nodes.get("Material Output").inputs["Surface"])
        sc.cycles.caustics_refractive=False;sc.cycles.sample_clamp_indirect=3
    return m

def grass(ground,spec,size):
    """Stable local-space clumps. All roots stay fixed while tips sway."""
    rng=random.Random(spec["seed"])
    verts=[]; faces=[]; cols=[]
    for i in range(spec["count"]):
        x,y=(rng.uniform(-.5,.5)*a for a in size[:2])
        h=spec["height"]*rng.uniform(.55,1.45)
        phi=rng.uniform(0,2*math.pi)
        for j in range(7):
            a=phi+j*2.4
            dx,dy=math.cos(a),math.sin(a)
            r=.08*h; w=.05*h; l=h*rng.uniform(.55,1.)
            u,v=x+r*dx,y+r*dy
            k=len(verts)
            verts.extend([(u-w*dy,v+w*dx,0),(u+w*dy,v-w*dx,0),
                          (u+.12*h*dx-w*.7*dy,v+.12*h*dy+w*.7*dx,l*.55),
                          (u+.12*h*dx+w*.7*dy,v+.12*h*dy-w*.7*dx,l*.55),
                          (u+.36*h*dx,v+.36*h*dy,l)])
            faces.extend([(k,k+1,k+3,k+2),(k+2,k+3,k+4)])
            cols.extend([rng.randrange(3)]*2)
    mesh=bpy.data.meshes.new("Blades"); mesh.from_pydata(verts,[],faces); mesh.update()
    field=bpy.data.objects.new("Ground cover",mesh); sc.collection.objects.link(field);field.parent=ground
    for color in [(.06,.14,.025),(.14,.26,.065),(.29,.36,.075)]:
        mesh.materials.append(mat(dict(color=color,roughness=.78,metallic=0),"Grass"))
    for face,v in zip(mesh.polygons,cols):face.material_index=v
    if spec.get("wind",0) and n>1:
        field.shape_key_add(name="Roots")
        for phase in (0,1):
            key=field.shape_key_add(name="Breeze"+str(phase))
            for pt in key.data:
                x,y,z=pt.co
                pt.co.x+=spec["wind"]*z*z/spec["height"]*math.sin(x*4+y*2+phase*math.pi/2)
            key.slider_min=-1
            for f in range(1,n+1):
                key.value=math.sin((f-1)/cfg["fps"]*3+phase*math.pi/2)
                key.keyframe_insert(data_path="value",frame=f)

def vapor(density):
    m=bpy.data.materials.new("Steam");m.use_nodes=True
    nt=m.node_tree;nt.nodes.clear();new=nt.nodes.new;link=nt.links.new
    coord=new("ShaderNodeTexCoord");mapping=new("ShaderNodeMapping")
    link(coord.outputs["Generated"],mapping.inputs[0])
    for frame in (1,n):
        offset=mapping.inputs["Location"];offset.default_value[2]=-.42*(frame-1)/cfg["fps"]
        offset.keyframe_insert(data_path="default_value",frame=frame)
    noise=new("ShaderNodeTexNoise");noise.inputs["Scale"].default_value=4
    link(mapping.outputs[0],noise.inputs["Vector"])
    ramp=new("ShaderNodeMapRange")
    for i,v in enumerate([.42,.68,0,density],1):ramp.inputs[i].default_value=v
    link(noise.outputs["Fac"],ramp.inputs[0])
    length=new("ShaderNodeVectorMath");length.operation="DISTANCE"
    length.inputs[1].default_value=(.5,.5,.5);link(coord.outputs["Generated"],length.inputs[0])
    fall=new("ShaderNodeMapRange");fall.inputs[1].default_value=.13;fall.inputs[2].default_value=.495
    fall.inputs[3].default_value=1;fall.inputs[4].default_value=0;link(length.outputs["Value"],fall.inputs[0])
    times=new("ShaderNodeMath");times.operation="MULTIPLY"
    link(fall.outputs[0],times.inputs[0]);link(ramp.outputs[0],times.inputs[1])
    volume=new("ShaderNodeVolumePrincipled");volume.inputs["Anisotropy"].default_value=.35
    link(times.outputs[0],volume.inputs["Density"]);link(volume.outputs["Volume"],new("ShaderNodeOutputMaterial").inputs["Volume"])
    return m

def linear(o):
    if o.animation_data and o.animation_data.action:
        # Blender 4.3 legacy action; 4.4+ maintains legacy fcurves access for single slot.
        for f in o.animation_data.action.fcurves:
            for k in f.keyframe_points: k.interpolation="LINEAR"

for item in shot["objects"]:
    shape=item["shape"]
    if shape=="box": bpy.ops.mesh.primitive_cube_add(size=1)
    elif shape=="plane": bpy.ops.mesh.primitive_plane_add(size=1)
    elif shape=="sphere": bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=.5)
    elif shape=="cylinder": bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=.5,depth=1)
    elif shape=="cone": bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=.5,radius2=0,depth=1)
    o=bpy.context.object; o.name=item["id"]; o.scale=item["size"]; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.location=item["position"]; o.rotation_euler=rad(item.get("rotation",[0,0,0])); o.data.materials.append(vapor(item["steam"]) if "steam" in item else mat(item["material"],o.name+"_material"))
    if "scatter" in item:grass(o,item["scatter"],item["size"])
    if shape=="box":
        bevel=o.modifiers.new("Subtle edges","BEVEL"); bevel.width=min(.045,min(item["size"])*.08); bevel.segments=2
        normal=o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    if shape in ("sphere","cylinder","cone"):
        for face in o.data.polygons:
            if shape=="sphere" or len(face.vertices)==4: face.use_smooth=True
    if n>1:
        for key,prop,convert in (("moveTo","location",lambda x:x),("rotateTo","rotation_euler",rad)):
            if key in item:
                o.keyframe_insert(data_path=prop,frame=1); setattr(o,prop,convert(item[key])); o.keyframe_insert(data_path=prop,frame=n)
        if "cycle" in item:
            loop=item["cycle"]
            for frame in range(n):
                center=motion.path(item["position"],item.get("moveTo",item["position"]),frame/(n-1))
                o.location=motion.cycle(center,loop["amplitude"],frame,n,loop["cycles"],loop.get("phase",0))
                o.keyframe_insert(data_path="location",frame=frame+1)
        linear(o)

l=shot["lighting"]
world=bpy.data.worlds.new("Sky"); world.use_nodes=True; sc.world=world
bg=world.node_tree.nodes.get("Background"); bg.inputs["Color"].default_value=(*l["world"],1); bg.inputs["Strength"].default_value=l["worldStrength"]
bpy.ops.object.light_add(type="SUN"); sun=bpy.context.object; sun.rotation_euler=rad(l["sunRotation"]); sun.data.color=l["sunColor"]; sun.data.energy=l["sunStrength"]; sun.data.angle=math.radians(l.get("sunAngle",math.degrees(.15)))
sc.view_settings.exposure=l.get("exposure",0)
if "softbox" in l:
    k=l["softbox"]
    bpy.ops.object.light_add(type="AREA",location=k["position"])
    area=bpy.context.object;area.data.shape="DISK";area.data.size=k["size"]
    area.data.energy=k["power"];area.data.color=k["color"];area.data.use_shadow=True
    area.rotation_euler=(Vector(k["target"])-area.location).to_track_quat("-Z","Y").to_euler()
for p in l["points"]:
    bpy.ops.object.light_add(type="POINT",location=p["position"]); light=bpy.context.object.data; light.color=p["color"]; light.energy=p["power"]; light.shadow_soft_size=p["radius"]; light.use_shadow=p.get("castShadow",True)
if l.get("fog",0)>0:
    # Bounded volume around subject; avoid infinite world fog.
    from itertools import chain
    pts=[o["position"] for o in shot["objects"]]+[shot["camera"]["from"],shot["camera"]["to"],shot["camera"]["target"]]
    bounds=[(min(p[i] for p in pts)-15,max(p[i] for p in pts)+15) for i in range(3)]
    bpy.ops.mesh.primitive_cube_add(size=1,location=[sum(b)/2 for b in bounds]); fog=bpy.context.object
    fog.name="Atmosphere"; fog.scale=[b[1]-b[0] for b in bounds]
    material=bpy.data.materials.new("Atmospheric haze"); material.use_nodes=True; nt=material.node_tree; nt.nodes.clear()
    vol=nt.nodes.new("ShaderNodeVolumePrincipled"); vol.inputs["Density"].default_value=l["fog"]; vol.inputs["Anisotropy"].default_value=.25
    output=nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(vol.outputs["Volume"],output.inputs["Volume"]); fog.data.materials.append(material)

cam=shot["camera"]; bpy.ops.object.camera_add(location=cam["from"]); c=bpy.context.object; sc.camera=c
c.data.lens=cam["lens"]; c.data.sensor_width=36; c.data.sensor_fit="HORIZONTAL"; c.data.clip_end=20000
if "fStop" in cam:
    c.data.dof.use_dof=True;c.data.dof.aperture_fstop=cam["fStop"]
# Interpolate look target directly per frame; avoid Euler interpolation flips.
for frame in range(1,n+1):
    location,aim=motion.camera(cam,(frame-1)/max(1,n-1))
    c.location=location;target=Vector(aim)
    if (target-c.location).length<.01:raise ValueError("camera crossed its target")
    if "fStop" in cam:
        c.data.dof.focus_distance=(target-c.location).length
        c.data.dof.keyframe_insert(data_path="focus_distance",frame=frame)
    c.rotation_euler=(target-c.location).to_track_quat("-Z","Y").to_euler()
    c.keyframe_insert(data_path="location",frame=frame); c.keyframe_insert(data_path="rotation_euler",frame=frame)
if l.get("bloom") or l.get("splitTone"):
    sc.use_nodes=True; nt=sc.node_tree; nt.nodes.clear()
    image=nt.nodes.new("CompositorNodeRLayers").outputs["Image"]
    if l.get("bloom"):
        glare=nt.nodes.new("CompositorNodeGlare");glare.glare_type="FOG_GLOW";glare.quality="MEDIUM"
        if hasattr(glare,"threshold"):glare.threshold=1.5
        elif "Threshold" in glare.inputs:glare.inputs["Threshold"].default_value=1.5
        nt.links.new(image,glare.inputs["Image"]);image=glare.outputs["Image"]
    if l.get("splitTone"):
        t=l["splitTone"];bal=nt.nodes.new("CompositorNodeColorBalance")
        bal.lift=(1-.023*t,1+.009*t,1+.012*t);bal.gain=(1+.095*t,1+.02*t,1-.105*t)
        nt.links.new(image,bal.inputs["Image"]);image=bal.outputs["Image"]
    comp=nt.nodes.new("CompositorNodeComposite");nt.links.new(image,comp.inputs["Image"])
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(out/"scene.blend"))
for frame in range(1,n+1):
    sc.frame_set(frame); sc.render.filepath=str(out/f"frame-{frame:06d}.png"); bpy.ops.render.render(write_still=True)
