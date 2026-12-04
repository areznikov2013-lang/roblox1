"""Rebuild PrismRun.rbxlx with Python 3, using only the standard library."""
from pathlib import Path
from math import sin, cos, radians, tau, sqrt
from random import Random
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
rng = Random(63)
root = ET.Element("roblox", version="4")
for v in ("null", "nil"):
    ET.SubElement(root, "External").text = v
counter = 0

def prop(p, kind, name, value):
    el = ET.SubElement(p, kind, name=name)
    el.text = str(value).lower() if isinstance(value, bool) else str(value)
    return el

def item(parent, cls, name):
    global counter
    counter += 1
    el = ET.SubElement(parent, "Item", {"class": cls, "referent": f"RBX{counter}"})
    props = ET.SubElement(el, "Properties")
    prop(props, "string", "Name", name)
    return el, props

def values(p, kind, name, keys, nums):
    el = ET.SubElement(p, kind, name=name)
    for k, v in zip(keys, nums):
        ET.SubElement(el, k).text = f"{v:.6g}"

def rotation(x=0, y=0, z=0):
    a,b,c = map(radians,(x,y,z))
    A,B,C,D,F,G=cos(a),sin(a),cos(b),sin(b),cos(c),sin(c)
    return (C*F,-C*G,D,A*G+B*D*F,A*F-B*D*G,-B*C,B*G-A*D*F,B*F+A*D*G,A*C)

def cf(p, name, pos, rot):
    values(p, "CoordinateFrame", name, ["X","Y","Z"]+[f"R{i}{j}" for i in range(3) for j in range(3)], (*pos,*rot))

def rgb(p,name,color):
    v=int(color,16)
    values(p,"Color3",name,"RGB",((v>>16)/255,(v>>8&255)/255,(v&255)/255))

materials = dict(smooth=272, metal=1088, neon=288, slate=800, grass=1280, sand=1296, ice=1536, basalt=788)
world, wp = item(root,"Workspace","Workspace")
track, _ = item(world,"Model","PrismRun")
groups = {}
def group(name):
    g,_=item(track,"Model",name)
    groups[name]=g
    return g

def block(g,name,x,y,s,w,h,d,color,material="smooth",ang=(0,0,0),shape="box",collide=False,cls="Part"):
    o,p=item(g,cls,name)
    cf(p,"CFrame",(x,42+y,-s),rotation(*ang))
    values(p,"Vector3","size","XYZ",(w,h,d))
    prop(p,"Color3uint8","Color3uint8",0xff000000|int(color,16))
    prop(p,"token","Material",materials[material])
    prop(p,"bool","Anchored",True)
    prop(p,"bool","CanCollide",collide)
    prop(p,"bool","CanTouch",collide)
    prop(p,"bool","CastShadow",material!="neon")
    if cls=="Part": prop(p,"token","shape",{"ball":0,"box":1,"cylinder":2}[shape])
    return o,p

def span(g,name,x,y,s1,s2,w,h,color,material="smooth",collide=False):
    return block(g,name,x,y,(s1+s2)/2,w,h,s2-s1,color,material,collide=collide)

def light(parent,color,level,reach):
    _,p=item(parent,"PointLight","Glow")
    rgb(p,"Color",color)
    prop(p,"float","Brightness",level)
    prop(p,"float","Range",reach)

zones=[
    ("01 Portal",-20,48,"27304B","53ECEA","17243A"),
    ("02 Amber Gardens",48,110,"DBB35F","FFF098","8E673B"),
    ("03 Sapphire Sound",110,168,"315C99","77F6FF","193E66"),
    ("04 Basalt Rift",168,230,"4D3D49","FF8951","382938"),
    ("05 Glacial Arcade",230,290,"B9DCE2","F5FFFF","608FAC"),
    ("06 Emerald Beacon",290,350,"74AE7D","C7F39A","325F54"),
]
gaps={1:(85,89),2:(137,141.5),4:(259,264)}
for i,(name,start,end,road,glow,rock) in enumerate(zones):
    g=group(name)
    intervals=[(start,end)]
    if i in gaps:
        a,b=gaps[i]
        intervals=[(start,a),(b,end)]
    for a,b in intervals:
        span(g,"Runway",0,-1,a,b,24,2,road,collide=True)
        span(g,"Keel",0,-3.15,a+.12,b-.12,22,2.4,rock)
        span(g,"Spine",0,-5.1,a+.9,b-.9,16,2.0,rock,"slate")
        for side in (-1,1):
            span(g,"Shoulder",side*11.1,.035,a,b,1.8,.07,rock)
            span(g,"Edge light",side*11.76,.10,a+.22,b-.22,.24,.14,glow,"neon")
        for s in range(int(a)+4,int(b)-1,7):
            block(g,"Track stitch",0,.025,s,.16,.05,1.9,glow)
        for side in (-1,1):
            for s in range(int(a)+3,int(b),4):
                block(g,"Rim stitch",side*11.15,.095,s,.65,.035,.15,glow)
    if i in gaps:
        for tip in gaps[i]:
            block(g,"Jump lip",0,.035,tip + (.45 if tip==gaps[i][1] else -.45),21,.07,.45,glow,"neon")
    for s in range(start+5,end-1,12):
        for side in (-1,1):
            block(g,"Underside fin",side*8.6,-4.7,s,2.3,4.2,2.5,rock,"slate",ang=(12,0,side*24))
    for side in (-1,1):
        block(g,"Entry marker",side*10.6,.19,start+1.4,1.5,.38,1.5,glow,"neon")

portal,amber,blue,rift,ice,finish=groups.values()
def cylinder(g,name,x,y,s,r,h,color,mat="smooth"):
    return block(g,name,x,y,s,h,r*2,r*2,color,mat,ang=(0,0,90),shape="cylinder")
def island(g,x,s,r,top,under):
    cylinder(g,"Floating shelf",x,-1.15,s,r,2.3,top)
    cylinder(g,"Shelf rim",x,-2.8,s,r*.87,1.4,under,"slate")
    block(g,"Hanging rock",x,-5,s,r*.9,r*.92,r*.8,under,"slate",ang=(28,23,13))
def crystal(g,x,y,s,size,col,glow):
    block(g,"Facet",x,y+size*.54,s,size*.53,size*1.35,size*.52,col,"smooth",ang=(9,39,-11))
    block(g,"Luminous vein",x+size*.12,y+size*.7,s-.06,size*.065,size*.87,size*.54,glow,"neon",ang=(9,39,-11))
def ring(g,s,mid,r,outer,inner,segments=12):
    from math import pi
    for i in range(segments):
        a=tau*i/segments
        x,y=r*cos(a),mid+r*sin(a)
        length=2*r*sin(pi/segments)/cos(pi/segments)
        rot=(0,0,90+i*360/segments)
        block(g,"Portal frame",x,y,s,length+.1,1.1,1.8,outer,"metal",ang=rot)
        block(g,"Pulse",x,y,s-.96,length*.94,.34,.18,inner,"neon",ang=rot)
    for x in (-r,r):
        pillar,_=block(g,"Gate lamp",x,mid,s-.94,.7,.7,.6,inner,"neon")
        light(pillar,inner,.7,12)

ring(portal,14,7.7,7.55,"5A6889","5EF8FF")
for side in (-1,1):
    for j in range(3):
        x,s=side*(11.2+j*1.4),10+j*3
        block(portal,"Transmitter",x,1.8+j*.8,s,1.3,3.8+j*1.6,1.3,"6E6599","metal",ang=(0,20,side*6))
        block(portal,"Tip",x-side*.25,3.7+j*1.6,s,.85,.7,.85,"D7A6FF","neon")
for s in (-9,-2,5,25,36,44):
    for side in (-1,1):
        block(portal,"Launch chevron",side*.75,.065,s,2.2,.08,.32,"8AFFEB","neon",ang=(0,side*34,0))
for i in range(70):
    x=rng.uniform(-10,10); s=rng.uniform(-19,47)
    size=rng.uniform(.09,.27)
    block(portal,"Star inlay",x,.049,s,size,.04,size,"BCB4FA","neon")
spawn,sp=block(track,"Start",0,.26,-10,5,.5,5,"27304B",cls="SpawnLocation")
prop(sp,"float","Transparency",1)
prop(sp,"bool","Neutral",True)
prop(sp,"int","Duration",0)

for j,(side,s) in enumerate([(-1,53),(1,61),(-1,74),(1,95),(-1,103)]):
    x=side*(16+j%2*1.8)
    island(amber,x,s,5.6,"CAD278","966C43")
    block(amber,"Cypress trunk",x,2.3,s,1.2,4.8,1.2,"846745")
    for k,(w,h,dy) in enumerate([(4.9,5.4,5.3),(3.8,4.5,7.6),(2.3,3.7,9.3)]):
        block(amber,"Cypress crown",x,dy,s,w,h,w,"7AAB65" if k==0 else "A1BE6F",ang=(0,25+k*12,0),shape="ball")
    for k in range(4):
        xx=x+rng.uniform(-3.3,3.3); ss=s+rng.uniform(-2.8,2.8)
        block(amber,"Meadow flower",xx,.39,ss,.74,.72,.74,"FFE3AE" if k%2 else "FAAA83",shape="ball")

for side,s in [(-1,115),(1,124),(-1,149),(1,161)]:
    x=side*16
    island(blue,x,s,5.1,"4498B3","38567F")
    for offset,scale in [(-1.6,3.5),(.2,7.2),(1.6,4.3)]:
        crystal(blue,x+offset,.3,s+offset*.6,scale,"639FCC","8CFEFF")
for s in (119,151,162):
    for side in (-1,1):
        block(blue,"Tide marking",side*6,.044,s,4.2,.05,.22,"72B8D3",ang=(0,side*20,0))

for side,s in [(-1,174),(1,181),(-1,198),(1,216),(-1,224)]:
    x=side*16.5
    island(rift,x,s,5.7,"66535A","443748")
    for k in range(4):
        h=[6,3,9,5][k]
        xx=x+(k%2)*2.1-1; ss=s+(k//2)*2.1-1
        block(rift,"Basalt column",xx,h/2,ss,2,h,2,"524654","slate",ang=(0,18,0))
        block(rift,"Hot seam",xx,h*.76,ss,2.04,.23,2.04,"FF9859","neon",ang=(0,18,0))
for x,s in [(-4,184),(4,208)]:
    block(rift,"Lava strip",x,.055,s,16,.11,4,"FA7749","neon")
    for k in range(7):
        block(rift,"Lava crack",x-6+k*2,.128,s+.25*sin(k),1.85,.04,.22,"FFD282","neon",ang=(0,(-1)**k*20,0))
for s in (180,204):
    x=8 if s==180 else -8
    for side in (-1,1):
        block(rift,"Safe lane arrow",x+side*.62,.065,s,1.6,.07,.25,"EDE4AD","neon",ang=(0,side*30,0))
for j,s in enumerate((234,248,273,285)):
    for side in (-1,1):
        x=side*(14.2+(j%2))
        block(ice,"Ice buttress",x,2.6,s,3.2,6.6,4.1,"86B4CC",ang=(-15,22,side*18))
        crystal(ice,x+side*2,0,s+2,6+j%2*2,"D8EFF2","ABF3FF")
for j,s in enumerate((299,311,337,345)):
    for side in (-1,1):
        x=side*15.3
        island(finish,x,s,4.4,"85B57B","497766")
        block(finish,"Beacon mast",x,2.4,s,.75,4.8,.75,"537565","metal")
        block(finish,"Beacon lantern",x,5.2,s,1.9,1.8,1.9,"EAFFAC","neon",ang=(0,45,0))
ring(finish,328,8,7.8,"568A76","CDFF95",segments=8)
for row in range(2):
    for k in range(12):
        block(finish,"Finish tile",-11+k*2,.06,322+row*2,2,.12,2,"E8F4D6" if (k+row)%2==0 else "315C54")

def script(parent,cls,name,filename):
    _,p=item(parent,cls,name)
    prop(p,"ProtectedString","Source",(HERE/filename).read_text(encoding="utf-8"))
rs,_=item(root,"ReplicatedStorage","ReplicatedStorage")
ss,_=item(root,"ServerScriptService","ServerScriptService")
st,_=item(root,"StarterPlayer","StarterPlayer")
sps,_=item(st,"StarterPlayerScripts","StarterPlayerScripts")
script(rs,"ModuleScript","Course","Course.lua")
script(ss,"Script","Race","Run.server.lua")
script(sps,"LocalScript","Run Effects","Effects.client.lua")
cam,cp=item(world,"Camera","Camera")
prop(wp,"Ref","CurrentCamera",cam.get("referent"))
prop(wp,"bool","StreamingEnabled",False)
def unit(vec):
    norm=sqrt(sum(v*v for v in vec))
    return [v/norm for v in vec]
def cross(a,b):
    return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
eye=(-106,120,23); target=(0,43,-88)
back=unit([a-b for a,b in zip(eye,target)])
right=unit(cross([0,1,0],back)); up=cross(back,right)
cf(cp,"CFrame",eye,[n for row in zip(right,up,back) for n in row])
cf(cp,"Focus",target,rotation())
prop(cp,"token","CameraType",0)
lighting,lp=item(root,"Lighting","Lighting")
prop(lp,"float","Brightness",2.4)
prop(lp,"bool","GlobalShadows",True)
prop(lp,"string","TimeOfDay","14:35:00")
rgb(lp,"OutdoorAmbient","B4C7DF")
_,bp=item(lighting,"BloomEffect","Portal bloom")
prop(bp,"float","Intensity",.3)
prop(bp,"float","Threshold",1.3)
prop(bp,"float","Size",19)
dest=HERE/"PrismRun.rbxlx"
ET.ElementTree(root).write(dest,encoding="utf-8",xml_declaration=True)
print(dest.name, dest.stat().st_size, "bytes",counter,"instances")
