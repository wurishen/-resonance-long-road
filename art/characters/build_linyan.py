import bpy, math, os
from mathutils import Vector

OUT = os.environ.get("OUT_DIR", "build/character")
os.makedirs(OUT, exist_ok=True)
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.cameras, bpy.data.lights):
    pass

def mat(name, color, rough=0.72, metallic=0.0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF"); bs.inputs["Base Color"].default_value=(*color,1); bs.inputs["Roughness"].default_value=rough; bs.inputs["Metallic"].default_value=metallic
    return m
skin=mat("Skin | warm porcelain",(0.91,0.69,0.57)); hair=mat("Hair | ink black",(0.025,0.035,0.06)); hair2=mat("Hair highlights",(0.07,0.095,0.15))
jacket=mat("Uniform | midnight navy",(0.075,0.12,0.20)); shirt=mat("Shirt | ivory",(0.88,0.87,0.80)); pants=mat("Trousers | charcoal blue",(0.055,0.075,0.12)); shoe=mat("Shoes | dark leather",(0.025,0.03,0.045)); eye=mat("Eyes | deep brown",(0.12,0.055,0.035),0.3); iris=mat("Iris | amber brown",(0.34,0.16,0.07),0.28); white=mat("Eye highlights",(1.0,0.94,0.82),0.2); trim=mat("Uniform trim",(0.58,0.66,0.78),0.55)
root=bpy.data.objects.new("LIN_YAN | Character Root",None); bpy.context.collection.objects.link(root)

def finish(o,name,ma,bevel=0):
    o.name=name
    if ma:o.data.materials.append(ma)
    if bevel and o.type=="MESH":
        mod=o.modifiers.new("Soft tailored edges","BEVEL"); mod.width=bevel; mod.segments=3

    o.parent=root
    return o
def uv(name,loc,scale,ma):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,location=loc); o=bpy.context.object; o.scale=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); bpy.ops.object.shade_smooth(); return finish(o,name,ma)
def cube(name,loc,scale,ma,bev=.04):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); return finish(o,name,ma,bev)
def cyl_between(name,a,b,r,ma,r2=None):
    a,b=Vector(a),Vector(b); d=b-a
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=r, radius2=(r if r2 is None else r2), depth=d.length, location=(a+b)/2)
    o=bpy.context.object; o.rotation_mode="QUATERNION"; o.rotation_quaternion=Vector((0,0,1)).rotation_difference(d.normalized()); bpy.ops.object.shade_smooth()
    return finish(o,name,ma,.015)
def hair_spike(name, base, tip, radius, ma=hair):
    return cyl_between(name,tip,base,radius,ma,0.012)

# Body proportions: youthful 15-year-old, about 1.72m in stylized proportions.
# Legs and shoes
for s,side in [(-1,"L"),(1,"R")]:
    uv("Leg "+side,(s*.16,0,0.55),(.145,.17,.48),pants)
    uv("Knee "+side,(s*.16,-.005,.31),(.145,.17,.16),pants)
    cube("Shoe "+side,(s*.16,-.075,.105),(.27,.43,.19),shoe,.07)
    cube("Sole "+side,(s*.16,-.08,.035),(.275,.44,.055),trim,.018)
# torso and uniform
uv("Shirt torso",(0,0,1.25),(.34,.205,.43),shirt)
uv("Navy school blazer",(0,.008,1.29),(.39,.235,.43),jacket)
# jacket front panels / lapels
for s in [-1,1]:
    # angled lapel as small tapered polygon-like beveled cube
    o=cube("Blazer lapel", (s*.105,-.218,1.49),(.105,.035,.31),trim,.018); o.rotation_euler[1]=s*math.radians(17)
# tie
cube("Tie knot",(0,-.235,1.55),(.075,.035,.09),jacket,.015)
o=cube("Tie",(0,-.232,1.43),(.065,.025,.20),jacket,.012); o.rotation_euler[1]=math.radians(2)
# buttons
for z in [1.34,1.22,1.10]:
    uv("Blazer button",(0,-.241,z),(.018,.009,.018),trim)
# collar
for s in [-1,1]:
    o=cube("Shirt collar",(s*.075,-.232,1.59),(.10,.035,.13),shirt,.012); o.rotation_euler[1]=s*math.radians(-18)
# arms, sleeves and hands
for s,side in [(-1,"L"),(1,"R")]:
    cyl_between("Blazer sleeve "+side,(s*.31,0,1.51),(s*.43,-.005,1.04),.105,jacket,.075)
    uv("Cuff "+side,(s*.43,-.005,1.04),(.078,.085,.065),trim)
    uv("Hand "+side,(s*.44,-.015,.91),(.075,.07,.105),skin)
# neck/head
cyl_between("Neck",(0,0,1.58),(0,0,1.77),.085,skin)
uv("Face",(0,-.012,1.91),(.235,.205,.30),skin)
# ears
for s in [-1,1]: uv("Ear",(s*.23,-.005,1.91),(.055,.06,.085),skin)
# Hair cap and side locks
uv("Hair cap",(0,.025,2.105),(.25,.22,.20),hair)
for s in [-1,1]:
    uv("Side hair",(s*.205,-.005,1.99),(.075,.17,.22),hair)
# layered fringe over forehead, front is -Y
for i,x in enumerate([-.17,-.09,0,.09,.17]):
    hair_spike("Fringe lock %02d"%i,(x,-.17,2.17-abs(x)*.10),(x+(-.025 if x>0 else .025),-.205,1.99+(.035 if i%2 else -.015)),.065,hair if i%2 else hair2)
# swept rear/side hair clumps
for i,(b,t) in enumerate([
    ((-.19,.02,2.13),(-.30,.12,1.91)),((-.12,.10,2.19),(-.24,.20,1.98)),
    ((.12,.10,2.19),(.25,.20,1.98)),((.20,.02,2.12),(.30,.12,1.90)),
    ((-.08,.18,2.16),(-.16,.28,1.98)),((.08,.18,2.16),(.16,.28,1.98))]):
    hair_spike("Layered hair %02d"%i,b,t,.075,hair if i%2 else hair2)
# Eyes on front face
for s,side in [(-1,"L"),(1,"R")]:
    uv("Eye white "+side,(s*.092,-.204,1.94),(.060,.026,.075),white)
    uv("Iris "+side,(s*.092,-.229,1.938),(.035,.015,.052),iris)
    uv("Pupil "+side,(s*.092,-.241,1.94),(.018,.009,.035),eye)
    uv("Eye glint "+side,(s*.081,-.251,1.963),(.010,.006,.012),white)
    # eyebrows
    o=cube("Eyebrow "+side,(s*.092,-.205,2.035),(.09,.018,.022),hair,.01); o.rotation_euler[1]=s*math.radians(-5)
# subtle nose and mouth
uv("Nose",(0,-.218,1.885),(.018,.022,.026),skin)
cube("Mouth",(0,-.211,1.835),(.045,.012,.009),eye,.004)
# backpack strap, restrained story detail
for s in [-1,1]:
    o=cube("Backpack strap",(s*.235,-.19,1.38),(.045,.035,.35),jacket,.018); o.rotation_euler[1]=s*math.radians(10)

# Groundless turntable preview camera, front three-quarter
bpy.ops.object.camera_add(location=(3.25,-6.8,2.55)); cam=bpy.context.object
target=Vector((0,0,1.12)); cam.rotation_euler=(target- cam.location).to_track_quat("-Z","Y").to_euler(); cam.data.type="ORTHO"; cam.data.ortho_scale=3.05; bpy.context.scene.camera=cam
def area(name,loc,power,size):
    bpy.ops.object.light_add(type="AREA",location=loc); l=bpy.context.object; l.name=name; l.data.energy=power; l.data.shape="DISK"; l.data.size=size; l.rotation_euler=(Vector((0,0,1.1))-l.location).to_track_quat("-Z","Y").to_euler()
area("Key softbox",( -3,-4,5),520,4); area("Fill",(4,-2,3),300,3); area("Rim",(1,3,4),650,3)
scene=bpy.context.scene; scene.render.engine="BLENDER_WORKBENCH"; scene.display.shading.light="STUDIO"; scene.display.shading.color_type="MATERIAL"; scene.display.shading.show_shadows=True; scene.display.shading.show_cavity=True
scene.render.resolution_x=900; scene.render.resolution_y=1100; scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"; scene.render.film_transparent=False
scene.world.color=(.12,.12,.12)
scene.view_settings.view_transform="Standard"
scene.render.filepath=os.path.join(OUT,"linyan_v1_preview.png")
bpy.ops.render.render(write_still=True)
# Export only character root and descendants, not camera/lights
bpy.ops.object.select_all(action="DESELECT")
root.select_set(True)
for o in root.children: o.select_set(True)
bpy.context.view_layer.objects.active=root
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,"linyan_v1.glb"),export_format="GLB",use_selection=True)
print("EXPORTED",os.path.join(OUT,"linyan_v1.glb"))
