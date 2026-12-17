import bpy, math, os
from mathutils import Vector

OUT=os.environ.get("OUT_DIR","build/character")
os.makedirs(OUT,exist_ok=True)
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.materials,bpy.data.meshes,bpy.data.curves):
    pass

def material(name,color,rough=.62,metal=0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF"); p.inputs["Base Color"].default_value=(*color,1); p.inputs["Roughness"].default_value=rough; p.inputs["Metallic"].default_value=metal
    return m
skin=material("Skin • porcelain peach",(0.82,.55,.43))
skin_light=material("Skin • warm highlights",(.96,.72,.59))
hair=material("Hair • blue black",(.012,.022,.045),.34)
hair_hi=material("Hair • cool sheen",(.045,.075,.13),.3)
hair_dark=material("Hair • shadow",(.006,.011,.025),.4)
jacket=material("Uniform • deep slate navy",(.045,.085,.15),.78)
jacket_light=material("Uniform • panel blue",(.075,.13,.22),.72)
shirt=material("Shirt • warm white",(.88,.87,.81),.8)
pants=material("Trousers • charcoal navy",(.035,.055,.095),.8)
sole=material("Sneaker • rubber",(.12,.14,.18),.85)
shoe=material("Sneaker • upper",(.045,.06,.085),.62)
stitch=material("Tailoring • muted silver blue",(.28,.39,.52),.55)
eye_white=material("Eyes • sclera",(.96,.88,.78),.34)
iris=material("Eyes • dark amber",(.19,.085,.045),.28)
iris_ring=material("Eyes • amber ring",(.47,.22,.09),.3)
pupil=material("Eyes • pupil",(.018,.012,.02),.2)
glint=material("Eyes • catchlight",(1,.97,.88),.18)
lip=material("Lips",(.42,.17,.15),.58)
root=bpy.data.objects.new("LIN YAN V2 | Root",None); bpy.context.collection.objects.link(root)

def mesh_obj(name,verts,faces,ma,smooth=True):
    me=bpy.data.meshes.new(name+"Mesh"); me.from_pydata(verts,[],faces); me.materials.append(ma); me.update()
    ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob); ob.parent=root
    if smooth:
        for p in me.polygons:p.use_smooth=True
    return ob

def loft(name,rings,ma,n=24,front_flat=0):
    # rings: (z, width, front_depth, back_depth, center_y)
    verts=[]; faces=[]
    for z,w,fd,bd,cy in rings:
        for i in range(n):
            a=2*math.pi*i/n
            x=w*math.sin(a); c=math.cos(a)
            y=cy-(fd if c>=0 else bd)*c
            if front_flat and c>0.65:y=cy-fd*(.65+.35*c)
            verts.append((x,y,z))
    for j in range(len(rings)-1):
        for i in range(n):
            a=j*n+i; b=j*n+(i+1)%n
            faces.append((a,b,b+n,a+n))
    faces.append(tuple(range(n-1,-1,-1)))
    faces.append(tuple((len(rings)-1)*n+i for i in range(n)))
    ob=mesh_obj(name,verts,faces,ma)
    sub=ob.modifiers.new("Surface refinement","SUBSURF"); sub.levels=2
    return ob

def tube(name,points,radii,ma,sides=12):
    pts=[Vector(p) for p in points]; verts=[]; faces=[]
    for k,p in enumerate(pts):
        tangent=(pts[min(k+1,len(pts)-1)]-pts[max(k-1,0)]).normalized()
        u=tangent.cross(Vector((0,1,0)))
        if u.length<.01:u=tangent.cross(Vector((1,0,0)))
        u.normalize(); v=tangent.cross(u).normalized()
        for i in range(sides):
            a=2*math.pi*i/sides
            q=p+radii[k]*(math.cos(a)*u+math.sin(a)*v)
            verts.append(tuple(q))
    for k in range(len(pts)-1):
        for i in range(sides):
            a=k*sides+i; b=k*sides+(i+1)%sides
            faces.append((a,b,b+sides,a+sides))
    faces.extend([tuple(range(sides-1,-1,-1)),tuple((len(pts)-1)*sides+i for i in range(sides))])
    return mesh_obj(name,verts,faces,ma)

def uv(name,loc,scale,ma,segments=32,rings=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments,ring_count=rings,location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(ma)
    for p in o.data.polygons:p.use_smooth=True
    o.parent=root
    return o

def panel(name,coords,ma,thick=.012):
    # polygon surface, solidified for a tailored garment piece
    me=bpy.data.meshes.new(name+"Mesh"); me.from_pydata(coords,[],[tuple(range(len(coords)))]); me.materials.append(ma); me.update()
    ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob); ob.parent=root
    sol=ob.modifiers.new("Fabric thickness","SOLIDIFY"); sol.thickness=thick
    bev=ob.modifiers.new("Soft fabric edge","BEVEL"); bev.width=.008; bev.segments=2
    return ob

# Shoes: shaped low-profile sneakers, not cubes
for s,side in [(-1,"L"),(1,"R")]:
    cx=s*.135
    sole_ob=loft("Shoe sole "+side,[(.045,.125,.23,.20,-.055),(.075,.13,.24,.20,-.055)],sole,20); sole_ob.location.x=cx
    # shoe upper elongated toward front
    upper_ob=loft("Sneaker upper "+side,[(.075,.105,.20,.16,-.065),(.12,.11,.19,.16,-.055),(.19,.085,.12,.12,-.005)],shoe,20); upper_ob.location.x=cx
    tube("Sneaker lace "+side,[(cx-.045,-.205,.15),(cx,-.213,.155),(cx+.045,-.205,.15)],[.008,.008,.008],stitch,8)

# Pants: tailored tapered leg lofts with slight knee and ankle shaping
for s,side in [(-1,"L"),(1,"R")]:
    x=s*.14
    leg_ob=loft("Trouser leg "+side,[(.18,.105,.105,.12,0),(.38,.12,.12,.13,0),(.57,.13,.135,.14,0),(.78,.15,.15,.15,0),(.94,.17,.16,.16,0),(1.02,.17,.16,.16,0)],pants,20); leg_ob.location.x=x
    # seam and pressed crease on front
    tube("Trouser crease "+side,[(x,-.132,.24),(x,-.145,.48),(x,-.15,.75),(x,-.16,.91)],[.004]*4,stitch,6)

# Torso as a shaped tailored body with shoulder taper and waist
loft("Shirt body",[(.91,.205,.12,.12,0),(1.02,.225,.13,.13,0),(1.22,.205,.125,.13,0),(1.42,.245,.14,.15,0),(1.56,.27,.14,.15,0),(1.62,.19,.11,.12,0)],shirt,32)
loft("Blazer shell",[(.94,.235,.145,.15,0),(1.02,.255,.16,.16,0),(1.22,.235,.155,.16,0),(1.42,.28,.17,.17,0),(1.55,.30,.16,.16,0),(1.62,.205,.13,.13,0)],jacket,32)
# jacket front opening, separate tailored fronts and lapel shapes
panel("Left blazer front",[(-.005,-.168,1.58),(-.205,-.16,1.52),(-.19,-.18,1.02),(-.01,-.16,.98)],jacket_light)
panel("Right blazer front",[(.005,-.168,1.58),(.205,-.16,1.52),(.19,-.18,1.02),(.01,-.16,.98)],jacket)
panel("Left lapel",[(-.02,-.185,1.60),(-.145,-.195,1.57),(-.055,-.205,1.39),(.015,-.19,1.48)],shirt)
panel("Right lapel",[(.02,-.185,1.60),(.145,-.195,1.57),(.055,-.205,1.39),(-.015,-.19,1.48)],shirt)
# Shirt collar and narrow tie
panel("Collar left",[(-.12,-.174,1.61),(0,-.19,1.56),(-.055,-.205,1.43),(-.14,-.19,1.52)],shirt)
panel("Collar right",[(.12,-.174,1.61),(0,-.19,1.56),(.055,-.205,1.43),(.14,-.19,1.52)],shirt)
panel("Tie",[(0,-.206,1.53),(-.035,-.21,1.48),(0,-.215,1.19),(.035,-.21,1.48)],jacket_light)
# blazer buttons, pocket and seam accents
for z in [1.31,1.20,1.09]:
    uv("Blazer button",(0,-.185,z),(.012,.008,.012),stitch,16,10)
panel("Breast pocket",[(.105,-.181,1.40),(.18,-.165,1.40),(.18,-.17,1.31),(.105,-.183,1.31)],jacket_light,.006)
tube("Pocket welt",[(.105,-.188,1.40),(.18,-.175,1.40)],[.006,.006],stitch,8)
# Sleeves, tapered articulated silhouettes
for s,side in [(-1,"L"),(1,"R")]:
    tube("Blazer sleeve "+side,[(s*.255,0,1.51),(s*.32,-.005,1.38),(s*.375,-.018,1.20),(s*.405,-.035,1.02)],[.125,.115,.092,.075],jacket,20)
    tube("Cuff piping "+side,[(s*.405,-.035,1.02),(s*.405,-.035,1.00)],[.077,.077],stitch,16)
    tube("Hand "+side,[(s*.405,-.02,.94),(s*.42,-.035,.90),(s*.425,-.045,.86)],[.045,.052,.038],skin,14)
    # fingers subtle separated tapered forms
    for i in range(4):
        xx=s*.405+(i-1.5)*.018
        tube("Finger "+side+str(i),[(xx,-.065,.88),(xx,-.07,.835)],[.012,.009],skin,8)

# Neck and sculpted head; narrower jaw, broad temples, tapered chin
loft("Neck",[(1.57,.075,.075,.075,0),(1.72,.075,.075,.075,0)],skin,24)
head_rings=[
(1.68,.075,.08,.08,0),(1.72,.12,.105,.11,0),(1.78,.16,.13,.14,0),
(1.86,.19,.145,.15,0),(1.96,.205,.15,.16,0),(2.07,.20,.15,.16,0),
(2.16,.18,.14,.15,0),(2.22,.13,.11,.12,0),(2.245,.045,.045,.05,0)]
loft("Face • tapered anime head",head_rings,skin,40,front_flat=.12)
# Ears and subtle ear inner detail
for s in [-1,1]:
    uv("Ear",(s*.197,-.005,1.91),(.036,.045,.065),skin)
    uv("Ear inner",(s*.22,-.04,1.91),(.012,.012,.031),skin_light,20,12)
# Eye sockets, inset eye whites, iris gradients, upper lids and brows
for s,side in [(-1,"L"),(1,"R")]:
    x=s*.083
    uv("Eye socket "+side,(x,-.137,1.965),(.075,.022,.049),skin_light)
    uv("Eye white "+side,(x,-.153,1.966),(.064,.018,.037),eye_white)
    uv("Iris outer "+side,(x,-.169,1.965),(.036,.012,.036),iris_ring)
    uv("Iris "+side,(x,-.178,1.965),(.027,.009,.029),iris)
    uv("Pupil "+side,(x,-.185,1.966),(.014,.006,.022),pupil)
    uv("Eye glint "+side,(x-.009,-.192,1.98),(.009,.004,.009),glint,16,10)
    # upper and lower eyelid arcs
    tube("Upper eyelid "+side,[(x-s*.065,-.16,1.972),(x-s*.035,-.174,2.002),(x,-.176,2.008),(x+s*.035,-.174,2.002),(x+s*.065,-.16,1.972)],[.009,.010,.011,.010,.007],hair_dark,8)
    tube("Lower eyelid "+side,[(x-s*.06,-.16,1.955),(x,-.17,1.938),(x+s*.06,-.16,1.955)],[.005,.006,.005],skin_light,8)
    tube("Eyebrow "+side,[(x-s*.055,-.151,2.045),(x,-.166,2.058),(x+s*.05,-.15,2.048)],[.012,.014,.009],hair,8)
# Nose bridge and understated mouth
tube("Nose bridge",[(0,-.142,1.96),(0,-.158,1.91),(0,-.17,1.885)],[.012,.014,.018],skin_light,10)
tube("Mouth line",[(-.027,-.147,1.82),(0,-.153,1.817),(.027,-.147,1.82)],[.004,.005,.004],lip,8)
# Hair cap as shaped scalp mass; back shell and layered custom locks
loft("Hair cap",[(2.04,.19,.13,.17,.035),(2.13,.205,.15,.18,.035),(2.22,.19,.14,.17,.035),(2.27,.13,.10,.12,.035),(2.29,.03,.025,.03,.035)],hair,40)
# Back hair silhouette tapered layered locks
for s,side in [(-1,"L"),(1,"R")]:
    tube("Back hair outer "+side,[(s*.16,.10,2.18),(s*.22,.13,2.08),(s*.23,.12,1.96),(s*.19,.08,1.88)],[.075,.085,.065,.012],hair,16)
    tube("Temple lock "+side,[(s*.17,-.01,2.15),(s*.205,-.08,2.05),(s*.19,-.10,1.94),(s*.16,-.09,1.88)],[.06,.055,.035,.008],hair_dark,14)
# Hair fringe: broad curved tapered sculptural locks flowing from crown over forehead
fringes=[
[(-.17,-.03,2.22),(-.16,-.12,2.17),(-.13,-.17,2.08),(-.10,-.18,2.00)],
[(-.10,-.04,2.25),(-.09,-.14,2.18),(-.055,-.19,2.09),(-.035,-.19,2.015)],
[(0,-.045,2.26),(.015,-.14,2.19),(.035,-.19,2.10),(.065,-.18,2.02)],
[(.09,-.04,2.24),(.12,-.13,2.17),(.14,-.18,2.09),(.12,-.17,2.015)],
[(.17,-.02,2.20),(.19,-.11,2.14),(.20,-.15,2.07),(.18,-.13,2.015)]]
for i,pts in enumerate(fringes):
    tube("Fringe sculpted lock %02d"%i,pts,[.045,.052,.035,.004],hair if i%2 else hair_hi,16)
# crown swept locks add layered silhouette and directional highlights
for i in range(7):
    s=-1 if i%2==0 else 1
    x=(i//2-1.5)*.065
    tube("Crown strand %02d"%i,[(x*.55,.015,2.25),(x,.09,2.28),(x+s*.04,.17,2.22),(x+s*.08,.20,2.12)],[.025,.038,.03,.003],hair_hi if i in (1,4) else hair,12)
# Neckline seam and blazer hem detail
tube("Hem stitch", [(-.20,-.14,.99),(0,-.16,.985),(.20,-.14,.99)],[.004,.004,.004],stitch,8)

# Presentation studio, 3/4 view
bpy.ops.object.camera_add(location=(3.15,-7.4,2.35)); cam=bpy.context.object
target=Vector((0,0,1.17)); cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler(); cam.data.type="ORTHO"; cam.data.ortho_scale=2.65; bpy.context.scene.camera=cam
def area(name,loc,power,size):
    bpy.ops.object.light_add(type="AREA",location=loc); l=bpy.context.object; l.name=name; l.data.energy=power; l.data.shape="DISK"; l.data.size=size
    l.rotation_euler=(Vector((0,0,1.15))-l.location).to_track_quat("-Z","Y").to_euler()
area("Key softbox",(-3,-4,4.5),500,4); area("Fill",(4,-2,2.8),260,3); area("Rim",(1,3,3.8),650,3)
scene=bpy.context.scene
scene.render.engine="BLENDER_WORKBENCH"; scene.display.shading.light="STUDIO"; scene.display.shading.color_type="MATERIAL"
scene.display.shading.show_shadows=True; scene.display.shading.show_cavity=True; scene.display.shading.cavity_type="BOTH"
scene.render.resolution_x=1000; scene.render.resolution_y=1300; scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"; scene.render.film_transparent=False
scene.world.color=(.09,.10,.13); scene.view_settings.view_transform="Standard"
scene.render.filepath=os.path.join(OUT,"linyan_v2_preview.png")
bpy.ops.render.render(write_still=True)
# Export character only
bpy.ops.object.select_all(action="DESELECT")
for ob in bpy.context.scene.objects:
    if ob==root or ob.parent==root: ob.select_set(True)
bpy.context.view_layer.objects.active=root
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,"linyan_v2.glb"),export_format="GLB",use_selection=True)
print("EXPORTED V2",os.path.join(OUT,"linyan_v2.glb"))
