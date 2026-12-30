import bpy as b, math as m, os, sys
from mathutils import Vector
from math import sin,cos,pi
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=int(os.getenv('SAMPLES',4))
s.cycles.use_denoising=False
s.cycles.max_bounces=1
s.render.use_persistent_data=True
s.render.resolution_x=540
s.render.resolution_y=960
s.render.resolution_percentage=int(os.getenv('SIZE',100))
s.render.fps=12
s.render.image_settings.file_format='PNG'
s.render.filepath=os.path.abspath('frames/')+'/'
s.view_settings.view_transform='Standard'
s.world=b.data.worlds.new('Dia')
s.world.color=(.4,.52,.68)
s.frame_start=1
s.frame_end=288
mat={}
def ball(x,y,z,a,c,d,col,root=None,angle=0):
    b.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16)
    ob=b.context.object
    ob.parent=root
    ob.location=x,y,z
    ob.scale=a,c,d
    ob.rotation_euler.y=angle
    for p in ob.data.polygons:p.use_smooth=True
    if col not in mat:
        ma=b.data.materials.new(col)
        ma.diffuse_color=tuple((k/255)**2.2 for k in bytes.fromhex(col))+(1,)
        ma.roughness=.36
        mat[col]=ma
    ob.data.materials.append(mat[col])
    return ob
def group(parent=None,pos=(0,0,0)):
    obj=b.data.objects.new('rig',None)
    s.collection.objects.link(obj)
    obj.parent=parent
    obj.location=pos
    return obj
def aim(o,pos):o.rotation_euler=(Vector(pos)-o.location).to_track_quat('-Z','Y').to_euler()
b.ops.object.camera_add(location=(0,-11,3.8))
cam=s.camera=b.context.object
cam.data.type='ORTHO'
cam.data.ortho_scale=7.8
aim(cam,(0,0,1.75))
for pos,e,size in [((-3,-5,7),390,5),((3,2,5),260,3)]:
    b.ops.object.light_add(type='AREA',location=pos)
    l=b.context.object
    l.data.energy=e
    l.data.shape='DISK'
    l.data.size=size
    aim(l,(0,0,1))
navy,white,orange,gold='12306B','FFF6E8','FF7816','FFBB08'
ball(0,0,-20,40,40,20,'B6EEFF')
ball(0,9,2,30,1,15,['4FCFFF','80DEB8','FFB9DB','B5A7FF','FFD88D'][int(os.getenv('VARIANTE','0'))%5])
for x,h in [(-3,2.7),(-1,1.6),(1,2),(3,3)]:
    ball(x,6,0,2.2,2,h,'81CAFB')
    ball(x,5.9,h*.72,1.6,1.6,h*.32,'FAFCFF')
for j in range(3):
    for side in [-1,1]:
        ball(1.98*side,3,1.1+.43*j,.66-.12*j,.58,.61,'46CCB7' if side<0 else 'FFA3BE')
        ball(1.98*side,3,1.34+.43*j,.6-.12*j,.54,.42,'F6FEFF')
ball(0,0,-.3,2.65,2.6,.37,'F2FAFF')
rig=group()
head=group(rig,(0,0,1.96))
ball(0,0,1,.77,.61,.88,navy,rig)
ball(0,-.33,.94,.62,.34,.74,white,rig)
ball(0,0,0,.96,.75,.89,navy,head)
ball(0,-.49,-.18,.84,.34,.55,white,head)
ball(.09,0,.86,.12,.11,.27,'1572D2',head,.7)
eyes=[]
arms=[]
for k in [-1,1]:
    ball(.35*k,-.45,.02,.485,.38,.62,white,head)
    eye=group(head,(.358*k,-.804,.032))
    eyes.append(eye)
    ball(0,0,0,.175,.082,.214,'311C27',eye)
    ball(0,-.03,0,.141,.081,.18,'100E22',eye)
    ball(-.049,-.103,.078,.044,.02,.044,'FFFFFF',eye)
    ball(.588*k,-.763,-.188,.113,.037,.056,'FF958C',head)
    ball(.36*k,-.748,.313,.113,.023,.026,navy,head,.22*k)
    ball(.35*k,-.22,.2,.34,.44,.15,orange,rig)
    arm=group(rig,(.62*k,0,1.27))
    arms.append(arm)
    ball(0,0,-.365,.181,.22,.54,navy,arm)
ball(0,-.87,-.21,.168,.137,.101,orange,head)
ball(0,-.89,-.286,.125,.084,.057,'F45113',head)
ball(0,0,1.35,.84,.707,.207,gold,rig)
ball(-.34,-.63,1.04,.133,.102,.35,gold,rig,.29)
colors=['FF415D','1D98F9','FFB000']
balls=[ball(x,-1.42,.36,.33,.33,.33,c) for x,c in zip([-1,0,1],colors)]
target=int(os.getenv('ALVO','1'))
tema=os.getenv('TEMA','memoria')
assert tema in ('memoria','pulo','tamanho','posicao','cor')
def ramp(t):return max(0,min(1,t))
def smooth(t):
    u=ramp(t)
    return u*u*(3-2*u)
def pose(o,key):o.keyframe_insert(data_path=key,frame=f)
for f in range(1,289):
    t=(f-1)/12
    jump=max(0,1-((t-20.7)/.44)**2)
    rig.location.z=.45*jump+.018*sin(4*t)
    pose(rig,'location')
    head.rotation_euler=(.015+.105*cos(t*1.3),.105*sin(t*2),.22*sin(t*1.4))
    pose(head,'rotation_euler')
    for eye in eyes:
        eye.scale.z=.09+.91*min(1,abs((t+.7)%3.4-1.7)*9)
        pose(eye,'scale')
    for k,a in zip([-1,1],arms):
        a.rotation_euler.y=-k*(.62+.2*sin(t*3)+(1.45+.35*sin(10*t))*(jump if k<0 else max(jump,1-smooth(t-2))))
        pose(a,'rotation_euler')
    for j,o in enumerate(balls):
        u=t-3-j*2
        a=smooth(u/.85)
        hidden=(smooth((t-10)/.55)-smooth((t-16)/.6)) if j==target else 0
        bounce=max(0,1-((u-.46)/.46)**2)
        hop=max(0,1-((t-16.85)/.43)**2) if j==target else 0
        o.location=((j-1)*1.05,-1.42,.365+.04*(1-a)+.42*bounce-1.3*hidden+.69*hop+.38*max(0,1-((t-21-j*.35)/.32)**2))
        sc=.33*(1-smooth((t-10)/.38)+smooth((t-16.2)/.38)) if j==target else .33
        sc=max(.0001,sc*smooth(u/.4))
        if tema!='memoria' and t>=9:
            wave=max(0,1-((t-11.3)/.65)**2)+max(0,1-((t-17.5)/.65)**2)
            sc=.33
            o.location.z=.365+.38*max(0,1-((t-21-j*.35)/.32)**2)
            if tema=='pulo':o.location.z+=wave*(1.05 if j==target else .23)
            if tema=='tamanho' and j==target:
                extra=.21*smooth(t-10)*(1-smooth(t-19))
                sc+=extra
                o.location.z+=extra
            if tema=='posicao' and j==target:o.location.z+=wave*.48
            if tema=='cor' and j==target:
                o.location.z+=.62*max(0,1-((t-17.5)/.65)**2)
        o.scale=(sc,sc,sc)
        pose(o,'location');pose(o,'scale')
    cam.data.ortho_scale=7.8-.65*(smooth(t/2)-smooth((t-2)/1.2))-.55*(smooth((t-11)/3)-smooth(t-15))
    cam.data.keyframe_insert(data_path='ortho_scale',frame=f)
