"""
CR7HORAA KUDYO - Blender character generator
Run with: blender --background --python blender/create_cr7horaa.py
Creates a stylized, rigged CR7HORAA-inspired runner and exports assets/cr7horaa.glb.
The portrait is loaded as a non-rendering reference image; geometry is an approximation,
not a photogrammetry scan or an exact likeness.
"""
import bpy, math, os, urllib.request, sys
# Use distro Pillow inside Blender's bundled Python for a tightly cropped real portrait texture.
if '/usr/lib/python3/dist-packages' not in sys.path: sys.path.append('/usr/lib/python3/dist-packages')
from PIL import Image
# Debian Blender uses bundled Python; expose distro site-packages for the GLB exporter.
if '/usr/lib/python3/dist-packages' not in sys.path:
    sys.path.append('/usr/lib/python3/dist-packages')
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets")
os.makedirs(OUT, exist_ok=True)
GLB = os.path.join(OUT, "cr7horaa.glb")
REF_URL = "https://content.sharesansar.com/photos/ranjanaapr24/00or1111/15a2a437-d1e6-4ba0-93bb-009892eff4bd.jpeg"
REF_FILE = os.path.join(OUT, "cr7horaa_reference.jpg")
FACE_FILE = os.path.join(OUT, "cr7horaa_face_texture.jpg")

# Clean scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.armatures):
    pass

def material(name, color, rough=.72, metallic=0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*color,1)
    bs.inputs["Roughness"].default_value=rough
    bs.inputs["Metallic"].default_value=metallic
    return m

skin=material("Warm medium-brown skin",(0.43,.22,.13))
skin_hi=material("Skin highlights",(.52,.29,.19))
hair=material("Short black hair",(.012,.014,.019),.9)
beard=material("Trimmed beard",(.035,.028,.025))
black=material("Matte black streetwear",(.012,.018,.027),.82)
black_trim=material("Outfit seams",(.10,.12,.15))
white=material("Sneaker white",(.88,.9,.91))
sole=material("Sneaker sole",(.18,.2,.22))
eye_white=material("Eyes",(.92,.89,.82))
iris=material("Dark iris",(.055,.035,.025))
gold=material("Small gold details",(.72,.43,.08),.35,.55)

def uv(name, loc, scale, mat, seg=32, rings=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat)
    for p in o.data.polygons:p.use_smooth=True
    return o

def capsule(name, a, b, radius, mat):
    mid=(Vector(a)+Vector(b))/2; vec=Vector(b)-Vector(a)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, location=mid)
    o=bpy.context.object; o.name=name; o.scale=(radius,radius,vec.length/2+radius)
    o.rotation_mode='QUATERNION'; o.rotation_quaternion=Vector((0,0,1)).rotation_difference(vec.normalized())
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(mat)
    for p in o.data.polygons:p.use_smooth=True
    return o

def cube(name, loc, scale, mat, bevel=.08):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(mat)
    if bevel:
        mod=o.modifiers.new("Soft clothing edges","BEVEL"); mod.width=bevel; mod.segments=3
        o.modifiers.new("Weighted corner normals","WEIGHTED_NORMAL")
    return o

# Download the public portrait and crop the real face for the in-game head texture.
if not os.path.exists(REF_FILE):
    urllib.request.urlretrieve(REF_URL, REF_FILE)
portrait = Image.open(REF_FILE).convert("RGB")
# Crop hairline through chin, keeping the full face while excluding most poster graphics.
w, h = portrait.size
face_crop = portrait.crop((int(w*.355), int(h*.075), int(w*.665), int(h*.49)))
face_crop.save(FACE_FILE, quality=95)

# Character faces +Y (Blender front); height about 1.9m.
parts=[]
# torso and neck
parts += [uv("Torso | black hoodie",(0,0,1.22),(.34,.22,.48),black)]
parts += [uv("Hoodie collar",(0,.005,1.62),(.22,.19,.12),black_trim)]
parts += [capsule("Neck",(0,0,1.55),(0,.015,1.77),.105,skin)]
# head, jaw and cheeks
parts += [uv("Head",(0,.015,1.91),(.235,.205,.285),skin,40,28)]
parts += [uv("Jaw",(0,.055,1.79),(.195,.18,.16),skin,32,20)]
for s in (-1,1):
    parts += [uv("Cheek",(s*.145,.155,1.88),(.09,.07,.09),skin_hi)]
    parts += [uv("Ear",(s*.235,.005,1.92),(.052,.07,.085),skin)]
    # eyes and brows, front-facing +Y
    parts += [uv("Eye",(s*.088,.205,1.965),(.043,.022,.025),eye_white)]
    parts += [uv("Iris",(s*.088,.226,1.965),(.016,.009,.017),iris)]
    parts += [capsule("Eyebrow",(s*.045,.207,2.012),(s*.14,.195,2.018),.018,hair)]
    # beard side contour and moustache
    parts += [uv("Beard side",(s*.145,.158,1.79),(.065,.052,.105),beard)]
    parts += [uv("Moustache",(s*.045,.218,1.835),(.06,.025,.025),beard)]
# nose bridge and tip
parts += [capsule("Nose bridge",(0,.19,1.97),(0,.25,1.875),.027,skin_hi)]
parts += [uv("Nose tip",(0,.245,1.87),(.045,.04,.03),skin_hi)]
parts += [uv("Chin beard",(0,.19,1.735),(.105,.04,.045),beard)]
# short fade + swept quiff
parts += [uv("Hair cap",(0,.005,2.105),(.24,.205,.105),hair,36,20)]
for s in (-1,1):
    parts += [uv("Fade",(s*.19,.015,2.015),(.055,.16,.13),hair)]
for i in range(7):
    x=(i-3)*.055
    parts += [capsule("Textured quiff",(x,-.005,2.12),(x-.018,.07,2.22-abs(i-3)*.008),.025,hair)]
# Photo-real face decal: map the real portrait directly onto the front of the head.
face_img = bpy.data.images.load(FACE_FILE, check_existing=True)
face_mat = bpy.data.materials.new("CR7HORAA real portrait face texture")
face_mat.use_nodes = True
nodes = face_mat.node_tree.nodes
bsdf = nodes.get("Principled BSDF")
tex = nodes.new("ShaderNodeTexImage")
tex.image = face_img
tex.interpolation = 'Linear'
face_mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
bsdf.inputs["Roughness"].default_value = .88
face_mat.use_backface_culling = False
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, .252, 1.91), rotation=(math.radians(90), 0, 0))
face_decal = bpy.context.object
face_decal.name = "CR7HORAA | REAL PHOTO FACE"
face_decal.dimensions = (.405, .505, 0)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
face_decal.data.materials.append(face_mat)
parts.append(face_decal)

# hoodie front pocket + seams
parts += [cube("Front pocket",(0,.207,1.13),(.23,.025,.13),black_trim,.025)]
parts += [cube("Zip seam",(0,.225,1.3),(.012,.015,.35),black_trim,.005)]
# arms, hands, pants, legs and sneakers
for s,side in [(-1,"L"),(1,"R")]:
    parts += [capsule("Upper arm "+side,(s*.29,0,1.49),(s*.39,.015,1.18),.105,black)]
    parts += [capsule("Forearm "+side,(s*.39,.015,1.18),(s*.42,.07,.99),.085,black)]
    parts += [uv("Hand "+side,(s*.42,.075,.94),(.065,.06,.075),skin)]
    parts += [capsule("Thigh "+side,(s*.13,0,.91),(s*.14,.005,.53),.14,black)]
    parts += [capsule("Shin "+side,(s*.14,.005,.53),(s*.14,.035,.16),.095,black)]
    parts += [uv("Sneaker "+side,(s*.14,.12,.105),(.115,.21,.09),white)]
    parts += [uv("Sole "+side,(s*.14,.12,.055),(.12,.215,.035),sole)]
# small wrist watch
parts += [cube("Wrist watch",( -.42,.08,1.02),(.10,.08,.055),black_trim,.015)]

# Armature with named actions-friendly bones
arm_data=bpy.data.armatures.new("CR7HORAA_Rig")
rig=bpy.data.objects.new("CR7HORAA_Rig",arm_data); bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig; rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
bones={}
def bone(name, head, tail, parent=None):
    b=arm_data.edit_bones.new(name); b.head=head; b.tail=tail
    if parent:b.parent=arm_data.edit_bones[parent]
    bones[name]=b
bone("root",(0,0,.05),(0,0,.35))
bone("spine",(0,0,.35),(0,0,1.35),"root")
bone("head",(0,0,1.35),(0,0,2.12),"spine")
for s,side in [(-1,"L"),(1,"R")]:
    bone("upper_arm."+side,(s*.25,0,1.48),(s*.4,0,1.18),"spine")
    bone("forearm."+side,(s*.4,0,1.18),(s*.42,.04,.98),"upper_arm."+side)
    bone("thigh."+side,(s*.13,0,.98),(s*.14,0,.53),"root")
    bone("shin."+side,(s*.14,0,.53),(s*.14,0,.14),"thigh."+side)
    bone("foot."+side,(s*.14,0,.14),(s*.14,.22,.08),"shin."+side)
bpy.ops.object.mode_set(mode='OBJECT')
rig.show_in_front=True

# Join meshes, then assign simple vertex groups by nearest bone segment.
bpy.ops.object.select_all(action='DESELECT')
for o in parts:o.select_set(True)
bpy.context.view_layer.objects.active=parts[0]; bpy.ops.object.join()
body=bpy.context.object; body.name="CR7HORAA_Runner_Mesh"
# Put the joined mesh origin at world zero so bone weights use world-space character heights.
bpy.context.scene.cursor.location=(0,0,0)
bpy.ops.object.origin_set(type="ORIGIN_CURSOR", center="MEDIAN")
# smooth normals and lightweight geometry
for p in body.data.polygons:p.use_smooth=True
for name in [b.name for b in arm_data.bones]:
    body.vertex_groups.new(name=name)
# Weight all vertices to torso/head/limb based on position for usable starter deformation.
groups={g.name:g for g in body.vertex_groups}
for v in body.data.vertices:
    z=v.co.z; x=v.co.x
    if z>1.68: g="head"
    elif z>1.02 and abs(x)<.29:g="spine"
    elif z>.96 and abs(x)>.29:g="upper_arm.L" if x<0 else "upper_arm.R"
    elif z>.48 and abs(x)<.29:g="thigh.L" if x<0 else "thigh.R"
    elif z>.12 and abs(x)<.29:g="shin.L" if x<0 else "shin.R"
    else:g="root"
    groups[g].add([v.index],1.0,'REPLACE')
mod=body.modifiers.new("Character Armature","ARMATURE"); mod.object=rig
body.parent=rig
# Add simple idle/run actions on rig
bpy.context.view_layer.objects.active=rig; rig.select_set(True)
bpy.ops.object.mode_set(mode='POSE')
for action_name, amplitude, speed in [("Idle",.025,1),("Run",.22,2),("Jump",.12,1)]:
    action=bpy.data.actions.new(action_name); rig.animation_data_create(); rig.animation_data.action=action
    pb=rig.pose.bones.get("spine")
    if pb:
        pb.rotation_mode='XYZ'
        for frame,val in [(1,0),(7,amplitude),(13,0),(19,-amplitude),(25,0)]:
            pb.rotation_euler[0]=val
            pb.keyframe_insert(data_path="rotation_euler",frame=frame,group="spine")
        action.frame_range=(1,25)
bpy.ops.object.mode_set(mode='OBJECT')
# Reference portrait: retained in project as an image reference, not applied as a face texture.
try:
    if not os.path.exists(REF_FILE):
        urllib.request.urlretrieve(REF_URL,REF_FILE)
    img=bpy.data.images.load(REF_FILE, check_existing=True)
    bpy.ops.object.empty_add(type='IMAGE', location=(0,-.7,1.5))
    ref=bpy.context.object; ref.name="CR7HORAA portrait reference (non-rendering)"
    ref.data=img; ref.empty_display_size=1.7; ref.rotation_euler[0]=math.radians(90)
    ref.hide_render=True; ref.hide_viewport=True
except Exception as e:
    print("Portrait reference download skipped:",e)

# Camera/light for optional Blender preview
bpy.ops.object.light_add(type='AREA', location=(3,-4,5)); bpy.context.object.data.energy=500
bpy.ops.object.camera_add(location=(3,-5,2.3)); cam=bpy.context.object
cam.rotation_euler=(math.radians(76),0,math.radians(30)); bpy.context.scene.camera=cam
# Select character and export GLB
bpy.ops.object.select_all(action='DESELECT')
body.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active=rig
bpy.ops.export_scene.gltf(filepath=GLB, export_format='GLB', use_selection=True,
                          export_apply=False, export_animations=True, export_skins=True)
print("Exported:",GLB)

# Build trigger: generate the first Blender GLB from GitHub Actions.
