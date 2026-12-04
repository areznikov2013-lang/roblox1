"""Build the editable place and its single-file download with Python 3."""
import sys
import zipfile
from math import cos, sin, pi, tau, tan
from pathlib import Path
from random import Random
from xml.etree import ElementTree as ET

from place import (Frame, add, attachment, basis, beam, cframe, cross, item,
                   part, property_, rgb, sub, triangle, unit)

HERE = Path(__file__).resolve().parent
DEST = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE
DEST.mkdir(parents=True, exist_ok=True)
rng = Random(31)
root = ET.Element("roblox", version="4")
for value in ("null", "nil"):
    ET.SubElement(root, "External").text = value
world = item(root, "Workspace", "Workspace")
map_ = item(world, "Model", "PrismRun")
rooms = item(map_, "Folder", "Courtyards")
hazards = item(map_, "Folder", "HotSprings")
SANDSTONE, TRIM, BRONZE = "C9AB87", "ECD9B3", "99764A"
DEEP, WATER = "487478", "459F9F"
# Local +z faces out from the central court. The same geometry locates the
# floor, the barrier joins, the water streams and the server's discovery markers.
themes = [
    ("Atrium", "Двор созвездий", "CABCA6","879D95", ("82CFC7","BCADDE","FFE2B7")),
    ("Orchard", "Янтарный сад", "A6AC78","91845C", ("E6A145","FFCF76","FFF1B0")),
    ("Grotto", "Сапфировый грот", "98AEAD","628D95", ("518EC7","57D8E0","B5F1EB")),
    ("Forge", "Базальтовые купальни", "AD9C90","846E72", ("E38C69","FFB46B","FFE5B5")),
    ("Glacier", "Ледяная обитель", "C8D6D5","88A7B6", ("8AB3D4","D1CDF7","F4FAFF")),
    ("Lotus", "Лотосовая заводь", "A3B99A","708B74", ("6AB69C","ABDC99","FFE7BB")),
]
R = 27
HALF = R * tan(pi/10)
DISTANCE = 70
STEP = tau/10


def marker(g, name, f, x=0, y=0, z=0):
    return part(g, name, f.at(x,y,z), (.25,.25,.25), "FFFFFF", alpha=1)


def arch(g, frame, accent):
    for side in (-1,1):
        x = side*6.7
        frame.box(g,"Pillar plinth",x,.53,0,2.25,1.06,2.65,SANDSTONE,solid=True)
        frame.box(g,"Gate jamb",x,3.55,0,1.6,5.15,1.85,TRIM,solid=True)
        frame.box(g,"Impost",x,6.12,0,2.0,.48,2.3,BRONZE)
    for i in range(11):
        a,b = pi*i/11+.012, pi*(i+1)/11-.012
        inner,outer = 5.94, 7.45 if i!=5 else 7.8
        pts = [(r*cos(t), 6.28+r*sin(t)*.77) for r,t in ((inner,a),(outer,a),(outer,b),(inner,b))]
        tone = accent if i==5 else (TRIM if i%2 else "D9C09C")
        for z in (-.98,.98):
            face = [frame.at(x,y,z) for x,y in pts]
            triangle(g,"Cut arch stone",face[0],face[1],face[2],tone,"stone")
            triangle(g,"Cut arch stone",face[0],face[2],face[3],tone,"stone")
        # A solid lintel strip joins the front and back faces of each voussoir.
        frame.rod(g,"Rounded arch soffit",(*pts[0],0),(*pts[3],0),1.83,tone,"stone")
        p0,p1 = pts[1],pts[2]
        frame.rod(g,"Crown coping",(*p0,0),(*p1,0),1.92,tone,"stone")


def fountain(g, panel, theme):
    style, _, _, base, palette = theme
    f = item(g,"Model","Wall fountain")
    panel.box(f,"Recessed tile",0,5.95,-.97,10.6,8.0,.40,base,"slate")
    panel.box(f,"Inset stone",0,6.1,-1.23,9.85,7.15,.30,"BBA88F","sandstone")
    for x in (-5.35,5.35):
        panel.box(f,"Pilaster",x,5,-1.22,.64,9.85,.94,TRIM)
        panel.box(f,"Carved capital",x,9.78,-1.22,1.05,.55,1.3,BRONZE,"metal")
    panel.box(f,"Canopy",0,10.3,-1.25,11.9,.68,2.2,TRIM)
    panel.box(f,"Glazed cornice",0,10.78,-1.22,11.2,.3,1.9,base)
    # Reliefs sit proud of the glazed recess above the brass nozzles.
    if style in ("Orchard","Lotus"):
        for side in (-1,1):
            panel.rod(f,"Bronze vine",(side*.45,8.35,-1.47),(side*3.35,9.43,-1.47),.13,BRONZE,"metal")
            for j in range(3):
                x=side*(1+j*.82)
                y=8.56+j*.29
                panel.rod(f,"Leaf relief",(x,y,-1.48),(x+side*.36,y+.48,-1.50),.27,base,"metal")
    elif style in ("Grotto","Atrium"):
        for j in range(9):
            a=pi*(.10+.80*j/8)
            panel.rod(f,"Shell carving",(0,8.07,-1.43),(2.6*cos(a),8.08+1.54*sin(a),-1.46),
                      .15,TRIM,"marble")
    elif style=="Glacier":
        for j in range(7):
            x=(j-3)*1.12
            deep=1.04 if j%2==0 else .60
            triangle(f,"Icicle carving",panel.at(x-.29,9.84,-1.50),panel.at(x+.29,9.84,-1.50),
                     panel.at(x,9.84-deep,-1.50),palette[2],"ice")
    else:
        for j in range(5):
            x=(j-2)*1.62
            panel.rod(f,"Hammered copper",(x-.45,8.9,-1.53),(x,9.42,-1.53),.19,BRONZE,"metal")
            panel.rod(f,"Hammered copper",(x,9.42,-1.53),(x+.45,8.9,-1.53),.19,BRONZE,"metal")
    # Three concentric layers form a broad shallow collecting bowl.
    panel.oval(f,"Carved bowl",0,.67,-4.2,13.8,1.72,8.2,SANDSTONE,"marble")
    panel.oval(f,"Bowl lip",0,1.13,-4.27,13.6,.68,8.05,TRIM,"marble")
    panel.oval(f,"Glazed basin",0,1.35,-4.33,12.45,.49,7.05,base,"smooth")
    panel.oval(f,"Basin water",0,1.48,-4.40,11.98,.32,6.61,palette[0],"smooth")
    # Offsets, fan spread and widths give each biome its own silhouette.
    jets = {"Atrium": (3,1.42,.82,.77), "Orchard": (5,1.16,.65,.26),
            "Grotto": (7,1.10,.29,.95), "Forge": (3,1.72,1.05,.67),
            "Glacier": (5,1.24,.15,.46), "Lotus": (3,1.55,1.43,.57)}
    count, spacing, spread, width = jets[style]
    for j in range(count):
        u = j - (count-1)/2
        x = u*spacing
        fraction = abs(u) / max(1,(count-1)/2)
        y = 6.6 + (1-fraction)*1.5 + (.4 if style=="Glacier" and j%2==0 else 0)
        panel.oval(f,"Bronze rosette",x,y,-1.52,1.5,1.5,.57,BRONZE,"metal")
        panel.rod(f,"Water spout",(x,y,-1.57),(x,y,-2.14),.68,"666754","metal")
        src = marker(f,"Nozzle",panel,x,y,-2.16)
        ex,ez = x+u*spread*.46, -5.50-(1-fraction)*.94
        sink = marker(f,"Splash",panel,ex,1.68,ez)
        start_dir = unit(sub(panel.at(u*.14,.25 if style!="Forge" else .85,-1),panel.at(0,0,0)))
        end_dir = unit(sub(panel.at(u*.04,-1,-.12),panel.at(0,0,0)))
        a = attachment(src,"Outlet",(0,0,0),start_dir)
        b = attachment(sink,"Surface",(0,0,0),end_dir)
        curve = (2.65 if style!="Forge" else 4.2,3.2)
        beam(f,"Water",a,b,palette,(width*.78,width*1.22),curve,.19)
        beam(f,"Moving glints",a,b,(palette[2],palette[1],palette[2]),(width*.47,width*.67),curve,.23,True)
        if abs(u)<.01:
            prop = item(b,"StringValue","MistStyle")
            property_(prop,"string","Value",style)
    for j in (-1,0,1):
        panel.oval(f,"Foam",j*2,1.64,-5.7,1.25,.075,.53,palette[2],"smooth")


def wall(g, f, theme, has_fountain):
    _,_,_,base,palette = theme
    h = 9.0
    f.box(g,"Boundary masonry",0,h/2,0,2*HALF+.57,h,1.80,SANDSTONE,"sandstone",True)
    f.box(g,"Wall footing",0,.77,-.32,2*HALF+.63,1.54,2.0,base,"slate",True)
    f.box(g,"Glazed string course",0,7.86,-.11,2*HALF+.71,.32,2.0,base)
    f.box(g,"Coping",0,9.17,0,2*HALF+.85,.67,2.30,TRIM)
    f.box(g,"Upper guard",0,20.0,0,2*HALF+.74,24,1.75,"FFFFFF",solid=True,alpha=1)
    if has_fountain:
        fountain(g,f,theme)
    else:
        for x in (-5.15,0,5.15):
            f.box(g,"Masonry panel",x,4.35,-.94,4.6,4.53,.2,"D5BC99","sandstone")
            f.box(g,"Raised panel lintel",x,6.62,-1.1,4.85,.24,.46,TRIM)


def crystal(g,f,x,z,h,r,colors):
    """Five-sided cut stone with an offset crown and two tones on each side."""
    f = f.offset(x,z,rng.uniform(0,tau))
    base, girdle = [], []
    for i in range(5):
        a = tau*i/5
        base.append(f.at(.72*r*cos(a),.2,.72*r*sin(a)))
        girdle.append(f.at(r*cos(a)+h*.10,h*(.60+.068*sin(a)),r*sin(a)))
    tip = f.at(h*.19,h,0)
    for i in range(5):
        j = (i+1)%5
        col = colors[i%len(colors)]
        triangle(g,"Prism face",base[i],base[j],girdle[j],col,"smooth")
        triangle(g,"Prism face",base[i],girdle[j],girdle[i],col,"smooth")
        triangle(g,"Polished crown",girdle[i],girdle[j],tip,colors[(i+1)%len(colors)],"smooth")


def tree(g,f,x,z,h,blossom=False):
    f = f.offset(x,z,rng.uniform(0,tau))
    trunk = "75594A" if blossom else "6E6B51"
    colors = ("DD8E89","F1ADA1","F8CBB0") if blossom else ("527D6C","69927C","88AC89")
    f.rod(g,"Old trunk",(0,0,0),(.38,h*.61,.18),h*.12,trunk,"wood",True)
    for i in range(5):
        a = tau*i/5+.3
        ex,ez=h*.25*cos(a),h*.25*sin(a)
        ey = h*(.76+.06*sin(a*2))
        f.rod(g,"Forked bough",(.28,h*.4,.1),(ex,ey,ez),h*.064,trunk,"wood")
        f.oval(g,"Leaf canopy",ex,ey,ez,h*.44,h*.32,h*.48,colors[i%3],"leafy")
        f.oval(g,"Sunlit leaves",ex*.79,ey+h*.085,ez*.83,h*.36,h*.26,h*.39,colors[(i+1)%3],"leafy")
    f.oval(g,"Tree crown",.2,h*.94,.1,h*.46,h*.36,h*.48,colors[2],"leafy")


def lotus(g,f,x,z,y,size,colors):
    f.disc(g,"Lilypad",x,y,z,size*.94,.14,"658E71","smooth")
    f = f.offset(x,z)
    for level,(n,spread,height) in enumerate(((8,.90,.38),(6,.57,.67))):
        for i in range(n):
            angle=tau*(i+level*.38)/n
            p=f.offset(0,0,angle)
            stem=p.at(0,y+.1,0)
            tip=p.at(0,y+height*size,spread*size)
            ridge=p.at(0,y+size*.22,spread*size*.61)
            for sign in (-1,1):
                edge=p.at(sign*.22*size,y+size*.21,spread*size*.42)
                col=colors[(i+level+(sign==1))%len(colors)]
                triangle(g,"Folded petal",stem,edge,ridge,col,"smooth")
                triangle(g,"Petal tip",edge,tip,ridge,col,"smooth")
    f.oval(g,"Pollen heart",0,y+.37*size,0,size*.38,size*.38,size*.38,"E8BF62")


def ring(g,f,center,r,tilt,color,diam,segments=20):
    loop = []
    for j in range(segments):
        a = tau*j/segments
        loop.append(add(center,(r*cos(a),r*sin(a)*cos(tilt),r*sin(a)*sin(tilt))))
    for a,b in zip(loop,loop[1:]+loop[:1]):
        f.rod(g,"Armillary band",a,b,diam,color,"metal")


def monument(g,f,i):
    if i==0:
        f.disc(g,"Travertine dais",0,.23,0,6.3,.46,TRIM,"marble",True)
        f.disc(g,"Verdigris plinth",0,.69,0,3.5,.54,DEEP,"slate",True)
        f.disc(g,"Orrery pedestal",0,1.70,0,1.8,1.58,SANDSTONE,"marble",True)
        ring(g,f,(0,6.85,0),4.4,.72,"B48B52",.34)
        ring(g,f.offset(0,0,.98),(0,6.85,0),4.1,-.42,"74A9A3",.39)
        ring(g,f.offset(0,0,-.8),(0,6.85,0),3.7,1.14,"CAA16C",.22)
        f.rod(g,"Polar axis",(-.63,2.16,-.3),(.77,11.1,.37),.29,BRONZE,"metal")
        f.oval(g,"Moonstone",0,6.85,0,2.7,2.7,2.7,"BCE3D7","neon")
        for x,z in ((-15,14),(17,-9)):
            tree(g,f,x,z,10.6)
    if i==1:
        f.disc(g,"Root garden",1,.14,4,8.2,.28,"899968","grass")
        tree(g,f,1,4,17.4,True)
        tree(g,f,-14,12,10.6,True)
        for k in range(15):
            a=tau*k/15
            x,z=1+7.0*cos(a),4+6.6*sin(a)
            f.oval(g,"Ground cover",x,.61,z,2.9,1.45,2.2,"819867","leafy")
            f.oval(g,"Anemone",x,.99,z,1.03,1.03,.96,("F4D59E","F3A889","F3C1AE")[k%3])
    if i in (2,4):
        colors = (("517D9E","75B7C4","A2D9DF","619CAD","82BCC8") if i==2 else
                  ("A6C6D9","D6E4E7","A1B3D3","D7D6E8","B3CBD9"))
        for x,z,h,r in [(-2,6,14,2.7),(1,8,10,2.55),(-5,5,7.4,1.6),(1,3,6.0,1.48),(13,12,7.8,1.6),(-13,-3,6,1.46)]:
            f.oval(g,"Rock footing",x,.49,z,r*2.9,1.65,r*2.7,colors[0],"slate")
            crystal(g,f,x,z,h*(1.12 if i==4 else 1),r,colors)
        if i==4:
            for x in (-9.8,9.8):
                f.box(g,"Ice shrine pier",x,4.18,13,2.6,8.35,3.0,"AEC8CF","marble",True)
                f.box(g,"Pier cornice",x,8.5,13,3.4,.76,3.7,TRIM)
            f.box(g,"Shrine entablature",0,9.4,13,22,1.15,3.2,"BDCBD3","marble")
            f.box(g,"Shrine crown",0,10.1,13,22.7,.45,3.6,"E1DEDF","marble")
    if i==3:
        for k in range(12):
            a=tau*k/12
            x,z=4+3.4*cos(a),8+3.4*sin(a)
            h=3.6+4.4*(.5+.5*cos(a-.3))
            f.disc(g,"Mineral column",x,h/2,z,1.31,h,("685D65","7D7073","856D68")[k%3],"basalt",True)
            f.disc(g,"Mineral band",x,h-.24,z,1.32,.19,"BF907B","slate")
        for k,(x,z) in enumerate(((-9,6),(12,-4))):
            f.disc(g,"Sinter rim",x,.20,z,3.8,.40,"AE816E","sandstone")
            f.disc(hazards,"Hot spring",x,.45,z,3.32,.12,"E89B66","neon")
            for j in range(4):
                a=tau*j/4+.2*k
                f.oval(g,"Bubbling vent",x+1.6*cos(a),.56,z+1.6*sin(a),.79,.27,.68,"FFD797","neon")
    if i==5:
        for radius,y,h,col in [(8,.24,.48,TRIM),(7.5,.47,.23,DEEP),(7.19,.60,.15,"6DAC9F")]:
            f.disc(g,"Lotus pool",0,y,6,radius,h,col,"smooth")
        lotus(g,f,0,6,.68,4.25,("E9B2B4","F3D0C5","F0C1C3"))
        lotus(g,f,4.5,8,.68,1.65,("EAB8B9","F1D2BF"))
        for x,z in ((-14,11),(13,14)):
            tree(g,f,x,z,11.9)


def fern(g,f,x,z,size):
    bed=f.offset(x,z)
    for k in range(7):
        a=tau*k/7+.13
        p=bed.offset(0,0,a)
        tip=p.at(0,size*(.50+.15*cos(a)),size*(.84+.10*sin(a)))
        foot=p.at(0,.29,0)
        ridge=p.at(0,size*.51,size*.48)
        for side in (-1,1):
            edge=p.at(size*.14*side,size*.33,size*.44)
            tone="599078" if side<0 else "80A785"
            triangle(g,"Leaf blade",foot,edge,ridge,tone,"smooth")
            triangle(g,"Leaf blade",edge,tip,ridge,tone,"smooth")


def planting(g,f,i):
    colors=("97AA86","AAB77F","839F99","A59188","9DB4B4","86A389")
    for x,z in ((-15,-11),(14,14)) if i else ((-13,-14),(13,15)):
        b=f.offset(x,z,.37 if x<0 else -.42)
        b.oval(g,"Edged planting bed",0,.23,0,8.0,.62,5.15,TRIM,"sandstone")
        b.oval(g,"Moss bank",0,.49,0,7.44,.55,4.76,colors[i],"grass")
        fern(g,b,-1.65,-.10,2.5)
        fern(g,b,1.24,.42,2.1)
        for j in range(5):
            px,pz=1.96*cos(j*2.35),1.34*sin(j*2.35)
            b.rod(g,"Flower stalk",(px,.53,pz),(px,.97+j*.09,pz),.10,"749168","wood")
            for k in range(4):
                a=tau*k/4
                b.oval(g,"Small blossom",px+.21*cos(a),1.02+j*.09,pz+.21*sin(a),
                       .44,.29,.45,("E9CAB1","E3B8A7","F4D59E")[i%3],"smooth")
    if i:
        for j,(x,z) in enumerate(((-1,-18),(2,-15),(6,-13),(8,-10),(10,-7),(12,-4))):
            b=f.offset(x,z,.35*(-1)**j)
            b.oval(g,"Weathered flagstone",0,.055,0,3.63,.19,2.35,("C6B9A1","D1C4AC")[j%2],"marble")
        # Tall trees beyond the rear wall soften the skyline without creating
        # climbable steps on the playable side.
        for x,z,h in ((-16,28,17),(5,30,20),(21,24,16)):
            tree(g,f,x,z,h,blossom=(i==1))


def bench(g,f):
    for x in (-1.9,1.9):
        f.box(g,"Cast stone foot",x,.68,0,.61,1.34,1.66,TRIM,"marble",True)
    for j in range(3):
        f.box(g,"Timber seat",0,1.47,(j-1)*.52,5.3,.30,.43,"916F56","wood",True)
    f.box(g,"Bench back",0,2.42,.86,5.3,.87,.27,"997963","wood")
    for x in (-1.9,1.9):
        f.box(g,"Bronze bracket",x,1.93,.84,.21,1.47,.22,BRONZE,"metal")


def bridge(g,f,i):
    b = f.offset(0,DISTANCE/2)
    length = DISTANCE-2*R
    b.box(g,"Bridge deck",0,-.60,0,2*HALF+1.1,1.36,length+1.4,"CDBCA4","marble",True)
    for side in (-1,1):
        x = side*HALF
        b.box(g,"Bridge parapet",x,2.35,0,1.82,4.70,length+1.3,SANDSTONE,"sandstone",True)
        b.box(g,"Parapet crown",x,4.72,0,2.0,.44,length+1.5,TRIM,"marble",True)
        b.box(g,"Upper guard",x,18,0,1.68,29,length+1.8,"FFFFFF",solid=True,alpha=1)
        for z in (-5.5,5.5):
            b.box(g,"Bridge pier",x,2.69,z,2.4,5.38,2.45,themes[i][3],"slate",True)
            b.box(g,"Pier cap",x,5.45,z,2.55,.39,2.6,TRIM)
            b.oval(g,"Amber lantern",x,6.08,z,1.05,1.18,1.05,"F7D697","neon")
    arch(g,f.offset(0,R+.50),themes[i][3])


def court(f,i):
    th = themes[i]
    g=item(rooms,"Model",th[0])
    marker(g,"Center",f)
    property_(item(g,"StringValue","Title"),"string","Value",th[1])
    rgb(item(g,"Color3Value","Accent"),"Value",th[4][1])
    f.disc(g,"Foundation",0,-2.14,0,R/cos(pi/10)+.47,2.84,th[3],"slate",True)
    f.disc(g,"Courtyard floor",0,-.35,0,R/cos(pi/10)+.16,.70,th[2],"sand" if i==1 else "stone",True)
    if i==0:
        f.disc(g,"Rotunda paving",0,.037,0,19.5,.074,"D8CAAF","marble")
        f.disc(g,"Inset paving",0,.08,0,15,.07,"CFBDA1","stone")
    for j in range(10):
        side=f.offset(0,0,j*STEP).offset(0,R)
        if (i==0 and j%2==0) or (i>0 and j==5):
            continue
        wall(g,side,th,j%2==1 if i==0 else j in (2,8))
    if i>0:
        for side in (-1,1):
            bench(g,f.offset(side*16,-6,side*pi/2))
        marker(g,"GemSite",f,-9,3,-7)
    planting(g,f,i)
    monument(g,f,i)
    return g


hub=Frame()
court(hub,0)
for i in range(1,len(themes)):
    ray=Frame(angle=(i-1)*2*STEP)
    court(ray.offset(0,DISTANCE),i)
    bridge(map_,ray,i)

spawn = part(map_,"Start",(0,.22,13),(5,.34,4),"FFFFFF",shape="spawn",solid=True,alpha=1)
property_(spawn,"bool","Neutral",True)
property_(spawn,"int","Duration",0)

def add_script(service, cls, name, file):
    property_(item(service,cls,name),"ProtectedString","Source",(HERE/file).read_text(encoding="utf-8"))

rs=item(root,"ReplicatedStorage","ReplicatedStorage")
rare=item(rs,"Model","Rare prism")
crystal(rare,Frame(),0,0,3.8,.91,("9558A5","BB80CC","EAADDC","A976BD","DCA4D4"))
ss=item(root,"ServerScriptService","ServerScriptService")
starter=item(root,"StarterPlayer","StarterPlayer")
sps=item(starter,"StarterPlayerScripts","StarterPlayerScripts")
add_script(rs,"ModuleScript","Course","Course.lua")
add_script(ss,"Script","Garden exploration","Run.server.lua")
add_script(sps,"LocalScript","Garden atmosphere","Effects.client.lua")
cam=item(world,"Camera","Camera")
property_(world,"Ref","CurrentCamera",cam.get("referent"))
property_(world,"bool","StreamingEnabled",False)
eye,look=(16,13,23),(-3,5,-2)
back=unit(sub(eye,look))
right=unit(cross((0,1,0),back))
cframe(cam,"CFrame",eye,basis(right,cross(back,right),back))
cframe(cam,"Focus",look)
property_(cam,"token","CameraType",0)
lighting=item(root,"Lighting","Lighting")
property_(lighting,"float","Brightness",2.45)
property_(lighting,"bool","GlobalShadows",True)
property_(lighting,"string","TimeOfDay","15:10:00")
rgb(lighting,"OutdoorAmbient","A7B5C4")
rgb(lighting,"Ambient","787C86")
bloom=item(lighting,"BloomEffect","Sun on water")
for k,v in (("Intensity",.14),("Threshold",1.24),("Size",17)):
    property_(bloom,"float",k,v)
place=DEST/"PrismRun.rbxlx"
ET.ElementTree(root).write(place,encoding="utf-8",xml_declaration=True)
info=zipfile.ZipInfo(place.name,(2026,1,1,0,0,0))
info.compress_type=zipfile.ZIP_DEFLATED
info.external_attr=0o644<<16
with zipfile.ZipFile(DEST/"PrismRun.zip","w") as archive:
    archive.writestr(info,place.read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
print(f"Built {place.name} and PrismRun.zip ({len(list(root.iter('Item')))} Studio objects).")
