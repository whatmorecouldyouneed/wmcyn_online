import bpy, math, random
from mathutils import Vector

random.seed(7)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
for coll in (bpy.data.meshes, bpy.data.cameras, bpy.data.lights):
    pass

scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100
scene.eevee.taa_render_samples = 64
scene.world = bpy.data.worlds.new('World')
scene.world.use_nodes = True
scene.world.node_tree.nodes['Background'].inputs[0].default_value = (0.002,0.0,0.01,1)
scene.world.node_tree.nodes['Background'].inputs[1].default_value = 1.0
scene.view_settings.view_transform = 'Standard'
scene.view_settings.look = 'Medium High Contrast'

def mat(name, color, metallic=0.0, rough=0.4, emit=None, strength=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color,1)
    b.inputs['Metallic'].default_value = metallic
    b.inputs['Roughness'].default_value = rough
    if emit:
        b.inputs['Emission Color'].default_value = (*emit,1)
        b.inputs['Emission Strength'].default_value = strength
    return m

DARK   = mat('DarkMetal',(0.015,0.015,0.03),0.85,0.32)
FLOOR  = mat('Floor',(0.035,0.03,0.08),0.85,0.10,(0.05,0.02,0.12),0.25)
SILVER = mat('DiscoSilver',(0.85,0.88,0.95),0.9,0.16,(0.35,0.30,0.55),0.35)
WHITE  = mat('BoothWhite',(0.92,0.93,0.97),0.25,0.28)
BLACK  = mat('SpeakerBlack',(0.004,0.004,0.006),0.2,0.55)
PURPLE = mat('NeonPurple',(0.25,0.0,0.6),0,0.3,(0.55,0.05,1.0),6)
PINK   = mat('NeonPink',(0.6,0.0,0.25),0,0.3,(1.0,0.05,0.55),6)
CYAN   = mat('NeonCyan',(0.0,0.35,0.6),0,0.3,(0.05,0.75,1.0),6)
GREEN  = mat('LaserGreen',(0.0,0.6,0.15),0,0.3,(0.1,1.0,0.25),8)
AMBER  = mat('Amber',(0.6,0.3,0.0),0,0.3,(1.0,0.55,0.08),4)

def finish(o, material=None, smooth=True):
    if material: o.data.materials.append(material)
    if smooth and hasattr(o.data,'polygons'):
        for p in o.data.polygons: p.use_smooth = True
    return o

def cyl(name, loc, radius, depth, material, rot=(0,0,0), scale=(1,1,1), verts=64):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    o=bpy.context.object; o.name=name; o.scale=scale; return finish(o,material)

def sphere(name, loc, radius, material, scale=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=radius, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; return finish(o,material)

def torus(name, loc, major, minor, material, rot=(0,0,0), scale=(1,1,1)):
    bpy.ops.mesh.primitive_torus_add(major_segments=96, minor_segments=24, major_radius=major, minor_radius=minor, location=loc, rotation=rot)
    o=bpy.context.object; o.name=name; o.scale=scale; return finish(o,material)

def box(name, loc, scale, material, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bev=o.modifiers.new('bev','BEVEL'); bev.width=min(scale)*0.18; bev.segments=3
    return finish(o,material,False)

def beam(name, a, b, radius, material):
    a,b=Vector(a),Vector(b); mid=(a+b)/2; d=b-a
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=radius, depth=d.length, location=mid)
    o=bpy.context.object; o.name=name
    o.rotation_mode='QUATERNION'; o.rotation_quaternion=Vector((0,0,1)).rotation_difference(d.normalized())
    return finish(o,material)

# Earth with procedural continents
earth_mat = bpy.data.materials.new('Earth'); earth_mat.use_nodes=True
nt=earth_mat.node_tree; bsdf=nt.nodes['Principled BSDF']
noise=nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value=3.4; noise.inputs['Detail'].default_value=9; noise.inputs['Roughness'].default_value=0.75
ramp=nt.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position=0.46; ramp.color_ramp.elements[0].color=(0.0,0.12,0.62,1)
ramp.color_ramp.elements[1].position=0.54; ramp.color_ramp.elements[1].color=(0.10,0.45,0.18,1)
e=ramp.color_ramp.elements.new(0.68); e.color=(0.55,0.42,0.20,1)
e2=ramp.color_ramp.elements.new(0.85); e2.color=(0.95,0.97,1.0,1)
nt.links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
nt.links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
nt.links.new(ramp.outputs['Color'], bsdf.inputs['Emission Color'])
bsdf.inputs['Emission Strength'].default_value=0.32
bsdf.inputs['Roughness'].default_value=0.92
sphere('Earth',(0,17,5.2),8.6,earth_mat)
# atmosphere rim
atmo=mat('Atmosphere',(0.05,0.4,1.0),0,0.2,(0.1,0.55,1.0),1.6)
torus('AtmosphereRim',(0,16.4,5.2),8.65,0.10,atmo,rot=(math.radians(90),0,0))
# stars
STAR=mat('Star',(1,1,1),0,0.2,(1,1,1),5)
for i in range(160):
    x=random.uniform(-17,17); z=random.uniform(-1,15); y=random.uniform(13,22)
    if (x*x+(z-5.2)**2)<80: continue
    sphere(f'Star{i}',(x,y,z),random.uniform(0.025,0.07),STAR)

# floor + platform
cyl('Floor',(0,2,-0.25),13,0.5,FLOOR)
torus('FloorRingPurple',(0,0,0.03),7.6,0.07,PURPLE)
torus('FloorRingCyan',(0,0,0.03),5.7,0.05,CYAN)
cyl('Platform',(0,0,0.22),4.35,0.44,DARK)
torus('PlatformEdge',(0,0,0.46),4.35,0.07,PINK)
cyl('PlatformTop',(0,0,0.47),3.9,0.06,mat('PlatTop',(0.10,0.07,0.22),0.8,0.18,(0.10,0.04,0.25),0.4))
torus('PlatformInnerRing',(0,0,0.52),3.1,0.045,CYAN)

# window arch + pillars
torus('WindowArch',(0,7.5,4.6),7.4,0.28,DARK,rot=(math.radians(90),0,0),scale=(1,1,1))
torus('WindowArchGlow',(0,7.3,4.6),7.05,0.07,PURPLE,rot=(math.radians(90),0,0))
for sx in (-1,1):
    box(f'Pillar{sx}',(sx*7.3,5.5,3.4),(1.1,1.4,7.6),mat(f'PillarMat{sx}',(0.10,0.08,0.20),0.7,0.3,(0.08,0.03,0.20),0.5))
    for i,z in enumerate((1.4,2.6,3.8,5.0)):
        box(f'PillarLight{sx}_{i}',(sx*6.68,4.75,z),(0.16,0.16,0.95), PINK if sx>0 else CYAN)
    box(f'SideWall{sx}',(sx*9.2,3.0,3.2),(1.6,7.0,7.2),mat(f'Wall{sx}',(0.02,0.015,0.045),0.7,0.4))


for sx in (-1,1):
    box(f'PillarEdge{sx}',(sx*6.72,4.82,3.4),(0.07,0.07,7.4),CYAN if sx<0 else PINK)
    box(f'PillarCap{sx}',(sx*7.3,5.5,7.25),(1.3,1.6,0.18),PURPLE)

# ceiling rings
for i,(r,z,m) in enumerate(((4.6,6.8,mat('RingPurple',(0.25,0.05,0.6),0,0.3,(0.55,0.1,1.0),6)),(3.3,7.35,mat('RingPink',(0.6,0.05,0.35),0,0.3,(1.0,0.15,0.65),6)),(2.0,7.8,mat('RingCyan',(0.0,0.4,0.5),0,0.3,(0.1,0.9,1.0),6)))):
    torus(f'CeilingRing{i}',(0,0.6,z),r,0.14,m)
cyl('CeilingHub',(0,0.6,7.95),0.65,0.35,DARK)

# sculptural curved booth: disco base swoop + white top + speaker pods
torus('BoothSwoop',(0,-0.15,1.15),2.55,0.62,SILVER,scale=(1.18,0.62,0.72))
box('BoothBase',(0,0.15,0.85),(5.4,1.7,0.9),SILVER)
box('BoothTop',(0,-0.05,1.62),(5.9,1.9,0.28),WHITE)
torus('BoothGlowStrip',(0,-0.95,1.30),2.7,0.05,PINK,scale=(1.12,0.35,0.5))
for sx in (-1,1):
    sphere(f'SpeakerPod{sx}',(sx*3.05,0.55,2.35),1.28,WHITE,scale=(1.0,0.72,1.0))
    cyl(f'Speaker{sx}',(sx*3.05,-0.28,2.35),0.92,0.28,BLACK,rot=(math.radians(90),0,0))
    torus(f'SpeakerRing{sx}',(sx*3.05,-0.44,2.35),0.92,0.055,PURPLE if sx<0 else PINK,rot=(math.radians(90),0,0))
    cyl(f'SpeakerCone{sx}',(sx*3.05,-0.45,2.35),0.34,0.12,DARK,rot=(math.radians(90),0,0))
# booth legs like reference
for sx in (-1,1):
    sphere(f'BoothFoot{sx}',(sx*2.35,0.1,0.62),0.95,SILVER,scale=(1.25,0.8,0.55))

# lasers


# cloud layer over Earth
cloud_mat=bpy.data.materials.new('Clouds'); cloud_mat.use_nodes=True; cloud_mat.blend_method='BLEND'
cnt=cloud_mat.node_tree; cb=cnt.nodes['Principled BSDF']
cn=cnt.nodes.new('ShaderNodeTexNoise'); cn.inputs['Scale'].default_value=4.5; cn.inputs['Detail'].default_value=8
cr=cnt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=0.55; cr.color_ramp.elements[0].color=(1,1,1,0)
cr.color_ramp.elements[1].position=0.75; cr.color_ramp.elements[1].color=(1,1,1,1)
cnt.links.new(cn.outputs['Fac'],cr.inputs['Fac']); cnt.links.new(cr.outputs['Alpha'],cb.inputs['Alpha'])
cb.inputs['Base Color'].default_value=(1,1,1,1); cb.inputs['Emission Color'].default_value=(0.9,0.95,1,1); cb.inputs['Emission Strength'].default_value=0.08
sphere('Clouds',(0,17,5.2),8.72,cloud_mat)
# booth front glow panel + emblem so booth reads at small size
box('BoothFrontPanel',(0,-1.78,0.95),(4.6,0.12,0.75),mat('FrontPanel',(0.05,0.02,0.12),0.6,0.25,(0.30,0.05,0.70),0.8))
torus('BoothEmblem',(0,-1.88,0.95),0.34,0.05,CYAN,rot=(math.radians(90),0,0))
sphere('BoothEmblemCore',(0,-1.90,0.95),0.16,PINK,scale=(1,0.4,1))
for i in range(9):
    box(f'FrontBar{i}',(-1.9+i*0.475,-1.86,0.95),(0.16,0.05,0.10+0.28*abs(math.sin(i*1.3))),[CYAN,PINK,PURPLE][i%3])
# laptop on booth, angled, glowing screen with waveform

# Roland DJ-202 style controller center booth
box('DJ202',(0,-0.35,1.86),(3.1,1.05,0.14),mat('DJ202Body',(0.015,0.015,0.03),0.5,0.35))
for sx in (-1,1):
    cyl(f'Jog{sx}',(sx*1.05,-0.42,1.96),0.34,0.06,BLACK)
    torus(f'JogRing{sx}',(sx*1.05,-0.42,2.0),0.34,0.025,CYAN if sx<0 else PINK)
    cyl(f'JogTop{sx}',(sx*1.05,-0.42,2.0),0.13,0.04,SILVER)
    for r in range(2):
        for c in range(4):
            box(f'Pad{sx}{r}{c}',(sx*1.05-0.27+c*0.18,-0.78+r*0.16,1.95),(0.13,0.11,0.03),GREEN if r==0 else PINK)
    for k in range(3):
        cyl(f'Knob{sx}{k}',(sx*0.38,-0.62+k*0.24,1.97),0.055,0.07,SILVER)
box('Crossfader',(0,-0.80,1.95),(0.55,0.05,0.03),CYAN)
box('DJ202Strip',(0,0.10,1.95),(2.9,0.06,0.03),PURPLE)
# laptop on stand behind controller, screen facing the DJ (lid to camera)
box('LapStandPost',(0,0.42,2.15),(0.10,0.10,0.75),DARK)
box('LapStandTray',(0,0.42,2.52),(1.35,0.85,0.05),DARK,rot=(math.radians(-8),0,0))
box('LaptopBase',(0,0.40,2.58),(1.30,0.85,0.05),mat('LapBody',(0.05,0.05,0.08),0.8,0.3),rot=(math.radians(-8),0,0))
box('LaptopLid',(0,0.78,2.98),(1.30,0.05,0.88),mat('LapLid',(0.04,0.04,0.07),0.8,0.3,(0.05,0.02,0.15),0.4),rot=(math.radians(10),0,0))
torus('LidLogo',(0,0.72,2.98),0.20,0.03,CYAN,rot=(math.radians(100),0,0))
sphere('LidLogoCore',(0,0.70,2.98),0.09,PINK,scale=(1,0.35,1))

# floor radial light strips
for i in range(12):
    a=i*math.pi/6
    beam(f'FloorStrip{i}',(math.cos(a)*4.6,math.sin(a)*4.6,0.04),(math.cos(a)*7.4,math.sin(a)*7.4,0.04),0.035,PURPLE if i%2 else CYAN)


# WMCYN logo band around Earth + wireframe globe lines
EC=(0,17,5.2); ER=8.85
bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=ER,depth=2.3,location=EC)
band=bpy.context.object; band.name='WMCYNBand'
band.data.materials.append(mat('BandBlack',(0.005,0.005,0.01),0.4,0.35,(0.02,0.0,0.05),0.3))
WIRE=mat('GlobeWire',(0.75,0.95,1.0),0.2,0.4,(0.45,0.85,1.0),0.9)
for dz in (-6.5,-4.8,-3.2,3.2,4.8,6.5):
    r=math.sqrt(max(ER*ER-dz*dz,0.1))
    torus(f'Lat{dz}',(EC[0],EC[1],EC[2]+dz),r,0.035,WIRE)
for i in range(12):
    a=i*math.pi/6
    torus(f'Lon{i}',EC,ER,0.035,WIRE,rot=(0,math.radians(90),a))
TXT=mat('WMCYNText',(1,1,1),0.1,0.35,(1,1,1),1.6)
for k,ang in enumerate((0,)):
    a=math.radians(ang)
    px=EC[0]+math.sin(a)*(ER+0.06); py=EC[1]-math.cos(a)*(ER+0.06)
    bpy.ops.object.text_add(location=(px,py,EC[2]),rotation=(math.radians(90),0,-a))
    t=bpy.context.object; t.name=f'WMCYN{k}'; t.data.body='WMCYN'
    t.data.align_x='CENTER'; t.data.align_y='CENTER'; t.data.size=1.85; t.data.extrude=0.06
    t.data.materials.append(TXT)

# lights
def light(name, loc, color, energy):
    d=bpy.data.lights.new(name,'POINT'); d.color=color; d.energy=energy
    o=bpy.data.objects.new(name,d); o.location=loc; scene.collection.objects.link(o)
light('KeyPurple',(-6,-7,8),(0.55,0.2,1.0),1400)
light('KeyPink',(6,-7,7),(1.0,0.15,0.55),1200)
light('FrontFill',(0,-10,5),(0.85,0.90,1.0),1700)
light('EarthGlow',(-7,2,10),(0.2,0.5,1.0),600)

cam_data=bpy.data.cameras.new('Camera'); cam=bpy.data.objects.new('Camera',cam_data)
scene.collection.objects.link(cam); scene.camera=cam
cam.location=(0,-15.5,4.6); cam_data.lens=34
target=Vector((0,0.8,2.6)); direction=target-Vector(cam.location)
cam.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()

import os
docs=os.path.join(os.path.expanduser('~'),'Documents')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(docs,'Alien DJ Booth.blend'))
angles=[('front',(0,-15.5,4.6),(0,0.8,2.6)),('left',(-10.5,-11.5,4.2),(0,1.0,2.4)),('right',(10.5,-11.5,4.2),(0,1.0,2.4)),('hero',(0,-13.0,1.6),(0,1.2,3.4))]
for name,loc,tgt in angles:
    cam.location=loc
    cam.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=os.path.join(docs,f'alien-dj-booth-{name}.png')
    bpy.ops.render.render(write_still=True)
    print('ANGLE_DONE',name)
print('ALIEN_BOOTH_DONE')

# --- Claude layer split: bg behind avatar, booth in front ---
BOOTH_PREFIXES=('Booth','Speaker','DJ202','Jog','Pad','Knob','Crossfader','Lap','Laptop','Lid','FrontBar')
def set_hidden(prefixes, hidden):
    for o in bpy.data.objects:
        if o.name.startswith(prefixes):
            o.hide_render=hidden
scene.camera=cam
# background layer: hide booth group
set_hidden(BOOTH_PREFIXES, True)
scene.render.film_transparent=False
scene.render.filepath=os.path.join(docs,'alien-dj-booth-bg.png')
bpy.ops.render.render(write_still=True)
# booth foreground layer: show booth, hide everything else except lights/camera
set_hidden(BOOTH_PREFIXES, False)
for o in bpy.data.objects:
    if o.type not in ('LIGHT','CAMERA') and not o.name.startswith(BOOTH_PREFIXES):
        o.hide_render=True
scene.render.film_transparent=True
scene.render.filepath=os.path.join(docs,'alien-dj-booth-foreground.png')
bpy.ops.render.render(write_still=True)
print('LAYER SPLIT DONE')
