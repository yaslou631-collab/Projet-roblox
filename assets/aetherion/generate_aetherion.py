"""AETHERION — procedural retro-futurist stellar engine / Blender 3.6+.

Run: blender -b --python generate_aetherion.py -- --output aetherion.glb
No external assets or Python packages are required. All geometry and PBR materials
are created procedurally; the exported GLB is self-contained.
"""
import bpy
import math
import os
import sys
from mathutils import Vector

# -----------------------------------------------------------------------------
# Configuration
# -----------------------------------------------------------------------------
OUTPUT = "aetherion.glb"
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if "--output" in argv:
    OUTPUT = argv[argv.index("--output") + 1]
OUTPUT = os.path.abspath(OUTPUT)

# Clear scene but preserve a predictable, clean export.
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.cameras, bpy.data.lights):
    for block in list(datablocks):
        if block.users == 0:
            datablocks.remove(block)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'

# Hierarchy is meaningful in the GLB: a single engine root with named subsystems.
def collection(name, parent=None):
    c = bpy.data.collections.new(name)
    (parent or scene.collection).children.link(c)
    return c
ROOT = collection("AETHERION | Stellar Engine")
COL = {n: collection(n, ROOT) for n in (
    "01 · Chassis & Armor", "02 · Reactor Core", "03 · Gyroscopic Rings",
    "04 · Instruments & Insignia", "05 · Fasteners & Microdetail", "06 · Energy Filaments")}

def move_to(obj, group):
    for c in list(obj.users_collection): c.objects.unlink(obj)
    group.objects.link(obj)
    return obj

def mat(name, color, metallic, roughness, noise_scale=0, bump_strength=0.0, emission=None):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); out.location = (620, 40)
    bs = nt.nodes.new('ShaderNodeBsdfPrincipled'); bs.location = (350, 40)
    bs.inputs['Base Color'].default_value = (*color, 1)
    bs.inputs['Metallic'].default_value = metallic
    bs.inputs['Roughness'].default_value = roughness
    if emission:
        if 'Emission Color' in bs.inputs:
            bs.inputs['Emission Color'].default_value = (*emission[0], 1)
            bs.inputs['Emission Strength'].default_value = emission[1]
        else:
            bs.inputs['Emission'].default_value = (*emission[0], 1)
            bs.inputs['Emission Strength'].default_value = emission[1]
    nt.links.new(bs.outputs['BSDF'], out.inputs['Surface'])
    if noise_scale:
        tex = nt.nodes.new('ShaderNodeTexNoise'); tex.location = (-600, 100)
        tex.inputs['Scale'].default_value = noise_scale
        tex.inputs['Detail'].default_value = 4.0
        tex.inputs['Roughness'].default_value = 0.72
        ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.location = (-170, 170)
        # Tight, subtle tonal variation preserves the designed color while adding surface life.
        low = tuple(v * .76 for v in color) + (1,)
        high = tuple(min(1, v * 1.14 + .015) for v in color) + (1,)
        ramp.color_ramp.elements[0].position = .22; ramp.color_ramp.elements[0].color = low
        ramp.color_ramp.elements[1].position = .82; ramp.color_ramp.elements[1].color = high
        nt.links.new(tex.outputs['Fac'], ramp.inputs['Fac'])
        nt.links.new(ramp.outputs['Color'], bs.inputs['Base Color'])
        if bump_strength:
            bump = nt.nodes.new('ShaderNodeBump'); bump.location = (120, -160)
            bump.inputs['Strength'].default_value = bump_strength
            bump.inputs['Distance'].default_value = .018
            nt.links.new(tex.outputs['Fac'], bump.inputs['Height'])
            nt.links.new(bump.outputs['Normal'], bs.inputs['Normal'])
    return m

TITANIUM = mat("Titanium · bead-blasted alloy", (.19,.235,.27), .86,.29, 165,.16)
DARK = mat("Obsidian ceramic · graphite", (.018,.026,.037), .52,.24, 95,.2)
GOLD = mat("Champagne brass · engraved", (.63,.34,.105), .83,.24, 120,.12)
COPPER = mat("Heat-treated copper", (.39,.115,.055), .78,.31, 145,.16)
GLASS = mat("Optical sapphire", (.012,.12,.24), .65,.16, 0,0,((.015,.25,.8),1.8))
CYAN = mat("Ion plasma · cyan", (.01,.34,.48), .25,.2, 0,0,((.015,.65,1),4.2))
AMBER = mat("Warning phosphor · amber", (.9,.22,.018), .2,.24, 0,0,((1,.19,.012),2.5))
RUBY = mat("Signal ruby", (.34,.012,.025), .4,.2, 0,0,((1,.01,.025),2.2))

# All primitives are smooth-shaded where appropriate and placed into named subsystems.
def finish(obj, name, material, group, bevel=0):
    obj.name = name
    if material: obj.data.materials.append(material)
    move_to(obj, group)
    if bevel:
        mod = obj.modifiers.new("Machined edge radii", 'BEVEL'); mod.width = bevel; mod.segments = 2
        obj.modifiers.new("Corner normals", 'WEIGHTED_NORMAL')
    return obj

def cyl(name, radius, depth, loc, material, group, axis='Z', vertices=64, bevel=0):
    rot = (0,0,0) if axis == 'Z' else ((math.pi/2,0,0) if axis == 'Y' else (0,math.pi/2,0))
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc, rotation=rot)
    o = finish(bpy.context.object,name,material,group,bevel)
    for p in o.data.polygons: p.use_smooth = len(p.vertices) == 4
    return o

def uvball(name, radius, loc, material, group, scale=(1,1,1), seg=32, rings=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=radius, location=loc)
    o=finish(bpy.context.object,name,material,group); o.scale=scale
    for p in o.data.polygons: p.use_smooth=True
    return o

def torus(name, major, minor, loc, material, group, axis='Z', major_segments=96, minor_segments=12):
    rot = (math.pi/2,0,0) if axis=='Y' else ((0,math.pi/2,0) if axis=='X' else (0,0,0))
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, major_segments=major_segments,
                                     minor_segments=minor_segments, location=loc, rotation=rot)
    o=finish(bpy.context.object,name,material,group)
    for p in o.data.polygons: p.use_smooth=True
    return o

def box(name, loc, scale, material, group, bevel=.03, rotation=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rotation)
    o=finish(bpy.context.object,name,material,group,bevel); o.dimensions=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return o

def rod(name, a, b, radius, material, group, vertices=16):
    a,b=Vector(a),Vector(b); d=b-a
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=d.length, location=(a+b)/2)
    o=finish(bpy.context.object,name,material,group)
    o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y')
    for p in o.data.polygons: p.use_smooth=True
    return o

def radial_pos(radius, angle, z): return (radius*math.cos(angle), radius*math.sin(angle), z)

# Foundation: broad armored base and raised concentric mechanical decks.
cyl("Lower armored plinth",2.72,.34,(0,0,-.12),DARK,COL["01 · Chassis & Armor"],bevel=.08)
torus("Plinth brass perimeter",2.61,.065,(0,0,.06),GOLD,COL["01 · Chassis & Armor"])
cyl("Main annular chassis",2.43,.46,(0,0,.30),TITANIUM,COL["01 · Chassis & Armor"],bevel=.06)
cyl("Upper black gasket",2.30,.13,(0,0,.59),DARK,COL["01 · Chassis & Armor"],bevel=.025)
torus("Outer copper seal",2.34,.035,(0,0,.69),COPPER,COL["01 · Chassis & Armor"])
# Segmented armor plates around circumference create an engineered silhouette.
for i in range(16):
    a=2*math.pi*i/16
    x,y=2.45*math.cos(a),2.45*math.sin(a)
    o=box("Radial armor segment %02d"%i,(x,y,.31),(.66,.30,.39),TITANIUM,COL["01 · Chassis & Armor"],.055,(0,0,a))
    # Each panel receives a small recessed dark inset / bronze rivets.
    xx,yy=2.46*math.cos(a),2.46*math.sin(a)
    uvball("Panel locking rivet %02d"%i,.065,(xx,yy,.53),GOLD,COL["05 · Fasteners & Microdetail"],scale=(1,1,.48),seg=16,rings=8)

# Central reactor stack, layered heat-sink and luminous containment vessel.
cyl("Reactor lower collar",1.02,.28,(0,0,.79),GOLD,COL["02 · Reactor Core"],bevel=.035)
cyl("Reactor dark insulator",.88,.55,(0,0,1.12),DARK,COL["02 · Reactor Core"],bevel=.035)
torus("Lower containment rim",.82,.085,(0,0,1.39),COPPER,COL["02 · Reactor Core"])
cyl("Plasma containment shell",.67,.92,(0,0,1.86),GLASS,COL["02 · Reactor Core"],bevel=.035)
torus("Upper containment rim",.80,.09,(0,0,2.32),GOLD,COL["02 · Reactor Core"])
cyl("Reactor crown",.96,.24,(0,0,2.49),DARK,COL["02 · Reactor Core"],bevel=.04)
# Inner light column and suspended spherical nucleus.
cyl("Contained ion column",.43,.93,(0,0,1.87),CYAN,COL["02 · Reactor Core"])
uvball("Aetherium nucleus",.38,(0,0,1.9),CYAN,COL["02 · Reactor Core"],scale=(1,1,1.13),seg=48,rings=32)
torus("Nucleus containment halo A",.53,.025,(0,0,1.9),CYAN,COL["02 · Reactor Core"],axis='Y')
torus("Nucleus containment halo B",.53,.025,(0,0,1.9),CYAN,COL["02 · Reactor Core"],axis='X')
# Fine axial cooling ribs on reactor body.
for i in range(24):
    a=2*math.pi*i/24
    cyl("Reactor cooling fin %02d"%i,.034,.68,radial_pos(.72,a,1.86),GOLD,COL["02 · Reactor Core"],vertices=12)

# Three distinct, inclined gyroscopic rings: outer vertical, middle oblique, inner horizontal.
torus("Gyro · outer meridian",1.91,.095,(0,0,1.87),GOLD,COL["03 · Gyroscopic Rings"],axis='Y',major_segments=128,minor_segments=16)
torus("Gyro · inner meridian",1.61,.065,(0,0,1.87),TITANIUM,COL["03 · Gyroscopic Rings"],axis='X',major_segments=112,minor_segments=14)
torus("Gyro · equatorial rotor",1.35,.075,(0,0,1.87),COPPER,COL["03 · Gyroscopic Rings"],major_segments=112,minor_segments=14)
torus("Gyro · luminous trace",1.98,.018,(0,0,1.87),CYAN,COL["06 · Energy Filaments"],axis='Y',major_segments=128,minor_segments=8)
# Ferrules and orbital markers around the rings.
for i in range(12):
    a=2*math.pi*i/12
    p=radial_pos(1.91,a,1.87)
    uvball("Outer gyro ferrule %02d"%i,.105,p,COPPER,COL["03 · Gyroscopic Rings"],scale=(1,1,.72),seg=20,rings=12)
    # Short radial tick marks at rim, in the XY plane.
    p1=radial_pos(2.12,a,1.87); p2=radial_pos(2.27,a,1.87)
    rod("Orbital calibration index %02d"%i,p1,p2,.022,GOLD,COL["04 · Instruments & Insignia"],12)
    uvball("Gyro status lamp %02d"%i,.045,radial_pos(1.35,a,1.87),CYAN if i%3 else AMBER,COL["06 · Energy Filaments"],seg=16,rings=8)

# Four sculptural corner struts connect the platform to the ring assembly.
for i in range(4):
    a=math.pi/4+i*math.pi/2
    x,y=2.14*math.cos(a),2.14*math.sin(a)
    rod("Gyro suspension strut %d"%i,(x*.91,y*.91,.69),(x,y,1.84),.105,TITANIUM,COL["01 · Chassis & Armor"],24)
    uvball("Strut pivot lower %d"%i,.17,(x*.91,y*.91,.72),GOLD,COL["05 · Fasteners & Microdetail"],seg=24,rings=12)
    uvball("Strut pivot upper %d"%i,.15,(x,y,1.84),COPPER,COL["05 · Fasteners & Microdetail"],seg=24,rings=12)

# Instrument pods, visibly legible as precision analog devices on the top deck.
for i in range(8):
    a=2*math.pi*i/8+math.pi/8
    x,y=1.91*math.cos(a),1.91*math.sin(a)
    cyl("Instrument bezel %02d"%i,.245,.10,(x,y,.77),GOLD,COL["04 · Instruments & Insignia"],bevel=.018)
    cyl("Instrument face %02d"%i,.204,.025,(x,y,.835),DARK,COL["04 · Instruments & Insignia"])
    torus("Instrument polished lip %02d"%i,.19,.012,(x,y,.853),TITANIUM,COL["04 · Instruments & Insignia"],major_segments=48,minor_segments=8)
    # Dial hand and 8 engraved radial index strokes.
    rod("Dial needle %02d"%i,(x,y,.858),(x+.115*math.cos(a*.7),y+.115*math.sin(a*.7),.858),.012,CYAN,COL["04 · Instruments & Insignia"],10)
    for j in range(8):
        t=2*math.pi*j/8
        rod("Dial graduation %02d-%d"%(i,j),(x+.157*math.cos(t),y+.157*math.sin(t),.86),
            (x+.177*math.cos(t),y+.177*math.sin(t),.86),.008,GOLD,COL["04 · Instruments & Insignia"],8)

# Inset armored control panels and colored indicator clusters on the plinth side.
for i in range(12):
    a=2*math.pi*i/12
    x,y=2.68*math.cos(a),2.68*math.sin(a)
    panel=box("Radial service hatch %02d"%i,(x,y,-.04),(.36,.035,.16),DARK,COL["01 · Chassis & Armor"],.018,(0,0,a))
    for j,material in enumerate((CYAN,AMBER,RUBY)):
        uvball("Hatch indicator %02d-%d"%(i,j),.026,(x+(j-1)*.09*math.cos(a),y+(j-1)*.09*math.sin(a),.005),material,COL["06 · Energy Filaments"],scale=(1,.45,1),seg=12,rings=8)

# Floating engraved ring/crown and antenna details give a recognizable top silhouette.
torus("Crown calibration orbit",1.13,.028,(0,0,2.68),GOLD,COL["04 · Instruments & Insignia"],major_segments=96,minor_segments=8)
for i in range(24):
    a=2*math.pi*i/24
    rod("Crown scale engraving %02d"%i,radial_pos(1.04,a,2.68),radial_pos(1.12 if i%3 else .98,a,2.68),.012,
        GOLD,COL["04 · Instruments & Insignia"],8)
# Three antenna vanes with luminous tips.
for i in range(3):
    a=2*math.pi*i/3+.2
    base=(.72*math.cos(a),.72*math.sin(a),2.56)
    tip=(1.02*math.cos(a),1.02*math.sin(a),3.06)
    rod("Crown antenna %d"%i,base,tip,.035,TITANIUM,COL["04 · Instruments & Insignia"])
    uvball("Antenna beacon %d"%i,.07,tip,AMBER,COL["06 · Energy Filaments"],seg=20,rings=12)

# Fine outer studs: deliberate repeating machining detail, not random clutter.
for i in range(32):
    a=2*math.pi*i/32
    cyl("Perimeter microbolt %02d"%i,.034,.045,radial_pos(2.27,a,.675),GOLD,COL["05 · Fasteners & Microdetail"],vertices=12)

# A discreet physical plaque on the front-facing edge, with a geometric emblem.
# (Text objects are avoided for maximum GLB portability.)
box("Maker plaque",(0,-2.727,.32),(.83,.045,.22),GOLD,COL["04 · Instruments & Insignia"],.025)
box("Plaque enamel inset",(0,-2.755,.32),(.73,.018,.15),DARK,COL["04 · Instruments & Insignia"],.012)
uvball("Maker mark · aether seed",.052,(0,-2.77,.32),CYAN,COL["04 · Instruments & Insignia"],scale=(1,.35,1.25),seg=24,rings=16)
for x in (-.25,-.17,.17,.25):
    rod("Plaque glyph stroke",(x,-2.77,.285),(x,-2.77,.355),.009,GOLD,COL["04 · Instruments & Insignia"],8)

# Parent all content to a named root empty for clean downstream manipulation.
root=bpy.data.objects.new("AETHERION | master transform",None)
ROOT.objects.link(root); root.empty_display_type='CIRCLE'; root.empty_display_size=2.9
for ob in list(scene.objects):
    if ob is not root and ob.parent is None: ob.parent=root

# Export selected hierarchy with embedded materials, normals and PBR attributes.
bpy.ops.object.select_all(action='SELECT')
bpy.context.view_layer.objects.active=root
os.makedirs(os.path.dirname(OUTPUT) or '.',exist_ok=True)
bpy.ops.export_scene.gltf(filepath=OUTPUT, export_format='GLB', use_selection=True,
    export_apply=True, export_materials='EXPORT', export_normals=True,
    export_cameras=False, export_lights=False, export_yup=True,
    export_image_format='AUTO', export_attributes=True)
print("AETHERION exported: %s (%d scene objects)" % (OUTPUT,len(scene.objects)))
