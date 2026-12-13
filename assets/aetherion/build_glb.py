#!/usr/bin/env python3
"""Build AETHERION.glb using only Python's standard library (no Blender required)."""
import json, math, os, struct, sys
OUT = os.path.abspath(sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(__file__),'aetherion.glb'))
# Material keys -> metallic, roughness, rgba base, emissive rgb/strength
MATS=[('Titanium alloy',.86,.29,(.19,.235,.27,1),(0,0,0),0),('Obsidian ceramic',.52,.24,(.018,.026,.037,1),(0,0,0),0),('Champagne brass',.83,.24,(.63,.34,.105,1),(0,0,0),0),('Heat-treated copper',.78,.31,(.39,.115,.055,1),(0,0,0),0),('Optical sapphire',.65,.16,(.012,.12,.24,1),(.015,.25,.8),1.8),('Ion plasma',.25,.2,(.01,.34,.48,1),(.015,.65,1),4.2),('Amber phosphor',.2,.24,(.9,.22,.018,1),(1,.19,.012),2.5),('Signal ruby',.4,.2,(.34,.012,.025,1),(1,.01,.025),2.2)]
TI,DK,AU,CU,GL,CY,AM,RU=range(8)
# Each material is aggregated into one efficient mesh primitive; nodes retain subsystem organization.
verts=[[] for _ in MATS]; norms=[[] for _ in MATS]; indices=[[] for _ in MATS]
def tri(m,a,b,c):
    A,B,C=map(lambda p:tuple(p), (a,b,c)); u=[B[i]-A[i] for i in range(3)]; v=[C[i]-A[i] for i in range(3)]
    n=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]); l=math.sqrt(sum(x*x for x in n)) or 1;n=tuple(x/l for x in n)
    base=len(verts[m]); verts[m].extend((A,B,C)); norms[m].extend((n,n,n)); indices[m].extend((base,base+1,base+2))
def quad(m,a,b,c,d): tri(m,a,b,c);tri(m,a,c,d)
def cylinder(m,r,h,z,seg=48,xc=0,yc=0):
    for i in range(seg):
        a=2*math.pi*i/seg;b=2*math.pi*(i+1)/seg
        p=(xc+r*math.cos(a),yc+r*math.sin(a),z-h/2);q=(xc+r*math.cos(b),yc+r*math.sin(b),z-h/2);u=(q[0],q[1],z+h/2);v=(p[0],p[1],z+h/2)
        quad(m,p,q,u,v);tri(m,(xc,yc,z-h/2),q,p);tri(m,(xc,yc,z+h/2),v,u)
def torus(m,R,r,z,seg=96,tube=12,axis='z'):
    def pt(i,j):
        a=2*math.pi*i/seg;b=2*math.pi*j/tube
        x=(R+r*math.cos(b))*math.cos(a);y=(R+r*math.cos(b))*math.sin(a);zz=z+r*math.sin(b)
        if axis=='y': return (x,zz,y)
        if axis=='x': return (zz,y,x)
        return (x,y,zz)
    for i in range(seg):
        for j in range(tube): quad(m,pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1))
def sphere(m,r,center,seg=20,rings=12,scale=(1,1,1)):
    x,y,z=center
    def p(i,j):
        a=2*math.pi*i/seg;b=-math.pi/2+math.pi*j/rings
        return (x+r*math.cos(b)*math.cos(a)*scale[0],y+r*math.cos(b)*math.sin(a)*scale[1],z+r*math.sin(b)*scale[2])
    for i in range(seg):
        for j in range(rings): quad(m,p(i,j),p(i+1,j),p(i+1,j+1),p(i,j+1))
def rod(m,a,b,r,seg=10):
    ax,ay,az=a; bx,by,bz=b; dx,dy,dz=bx-ax,by-ay,bz-az;L=math.sqrt(dx*dx+dy*dy+dz*dz) or 1
    # Construct cylinder along arbitrary vector using orthonormal basis.
    w=(dx/L,dy/L,dz/L); ref=(0,0,1) if abs(w[2])<.9 else (0,1,0);u=(w[1]*ref[2]-w[2]*ref[1],w[2]*ref[0]-w[0]*ref[2],w[0]*ref[1]-w[1]*ref[0]);ul=math.sqrt(sum(v*v for v in u));u=tuple(v/ul for v in u);v=(w[1]*u[2]-w[2]*u[1],w[2]*u[0]-w[0]*u[2],w[0]*u[1])
    for i in range(seg):
        t=2*math.pi*i/seg;s=2*math.pi*(i+1)/seg
        def point(k,ang):return (k[0]+r*(u[0]*math.cos(ang)+v[0]*math.sin(ang)),k[1]+r*(u[1]*math.cos(ang)+v[1]*math.sin(ang)),k[2]+r*(u[2]*math.cos(ang)+v[2]*math.sin(ang)))
        quad(m,point(a,t),point(a,s),point(b,s),point(b,t))
def box(m,c,s):
    x,y,z=c; X,Y,Z=[v/2 for v in s]; p=[(x+sx*X,y+sy*Y,z+sz*Z) for sx,sy,sz in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
    for face in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:quad(m,*[p[i] for i in face])
def radial(r,a,z):return (r*math.cos(a),r*math.sin(a),z)

# Chassis layers
cylinder(DK,2.72,.34,-.12);torus(AU,2.61,.065,.06);cylinder(TI,2.43,.46,.30);cylinder(DK,2.30,.13,.59);torus(CU,2.34,.035,.69)
for i in range(16):
 a=2*math.pi*i/16;x,y=2.45*math.cos(a),2.45*math.sin(a);box(TI,(x,y,.31),(.66,.30,.39));sphere(AU,.065,(2.46*math.cos(a),2.46*math.sin(a),.53),12,8,(1,1,.48))
# Central reactor
cylinder(AU,1.02,.28,.79);cylinder(DK,.88,.55,1.12);torus(CU,.82,.085,1.39);cylinder(GL,.67,.92,1.86);torus(AU,.80,.09,2.32);cylinder(DK,.96,.24,2.49);cylinder(CY,.43,.93,1.87);sphere(CY,.38,(0,0,1.9),40,24,(1,1,1.13));torus(CY,.53,.025,1.9,72,8,'y');torus(CY,.53,.025,1.9,72,8,'x')
for i in range(24):
 a=2*math.pi*i/24;cylinder(AU,.034,.68,1.86,10,.72*math.cos(a),.72*math.sin(a))
# Gyroscopic hoops + calibrated indexed markings
torus(AU,1.91,.095,1.87,112,12,'y');torus(TI,1.61,.065,1.87,104,10,'x');torus(CU,1.35,.075,1.87,104,10);torus(CY,1.98,.018,1.87,112,8,'y')
for i in range(12):
 a=2*math.pi*i/12;sphere(CU,.105,radial(1.91,a,1.87),14,8,(1,1,.72));rod(AU,radial(2.12,a,1.87),radial(2.27,a,1.87),.022);sphere(CY if i%3 else AM,.045,radial(1.35,a,1.87),12,8)
# Suspension struts
for i in range(4):
 a=math.pi/4+i*math.pi/2;x,y=2.14*math.cos(a),2.14*math.sin(a);rod(TI,(x*.91,y*.91,.69),(x,y,1.84),.105,16);sphere(AU,.17,(x*.91,y*.91,.72));sphere(CU,.15,(x,y,1.84))
# Precision dial cluster
for i in range(8):
 a=2*math.pi*i/8+math.pi/8;x,y=1.91*math.cos(a),1.91*math.sin(a);cylinder(AU,.245,.10,.77,40,x,y);cylinder(DK,.204,.025,.835,40,x,y);torus(TI,.19,.012,.853,32,6)
 rod(CY,(x,y,.858),(x+.115*math.cos(a*.7),y+.115*math.sin(a*.7),.858),.012)
 for j in range(8):
  t=2*math.pi*j/8;rod(AU,(x+.157*math.cos(t),y+.157*math.sin(t),.86),(x+.177*math.cos(t),y+.177*math.sin(t),.86),.008,6)
# Armor controls and lights
for i in range(12):
 a=2*math.pi*i/12;x,y=2.68*math.cos(a),2.68*math.sin(a);box(DK,(x,y,-.04),(.36,.07,.16))
 for j,m in enumerate((CY,AM,RU)):sphere(m,.026,(x+(j-1)*.09*math.cos(a),y+(j-1)*.09*math.sin(a),.005),10,6,(1,.45,1))
# Crown, antennae, perimeter fasteners
torus(AU,1.13,.028,2.68)
for i in range(24):
 a=2*math.pi*i/24;rod(AU,radial(1.04,a,2.68),radial(1.12 if i%3 else .98,a,2.68),.012,6)
for i in range(3):
 a=2*math.pi*i/3+.2;base=(.72*math.cos(a),.72*math.sin(a),2.56);tip=(1.02*math.cos(a),1.02*math.sin(a),3.06);rod(TI,base,tip,.035);sphere(AM,.07,tip,14,8)
for i in range(32):cylinder(AU,.034,.045,.675,10,2.27*math.cos(2*math.pi*i/32),2.27*math.sin(2*math.pi*i/32))
# Plaque and maker's geometric glyph
box(AU,(0,-2.727,.32),(.83,.045,.22));box(DK,(0,-2.755,.32),(.73,.018,.15));sphere(CY,.052,(0,-2.77,.32),16,10,(1,.35,1.25))
for x in (-.25,-.17,.17,.25):rod(AU,(x,-2.77,.285),(x,-2.77,.355),.009,6)

# Pack each material batch into GLB accessors. Float positions/normals and uint32 indices.
binbuf=bytearray(); views=[]; accessors=[]
def add_blob(data,target=None):
 while len(binbuf)%4:binbuf.append(0)
 off=len(binbuf);binbuf.extend(data);v={'buffer':0,'byteOffset':off,'byteLength':len(data)}
 if target:v['target']=target
 views.append(v);return len(views)-1
def add_accessor(view,ctype,count,typ,**kw):
 a={'bufferView':view,'componentType':ctype,'count':count,'type':typ};a.update(kw);accessors.append(a);return len(accessors)-1
meshes=[];mesh_nodes=[]
for mi,(name,*_) in enumerate(MATS):
 if not indices[mi]:continue
 ps=verts[mi]; ns=norms[mi]; ix=indices[mi]
 pv=add_blob(struct.pack('<%sf'%(len(ps)*3),*[c for p in ps for c in p]),34962)
 nv=add_blob(struct.pack('<%sf'%(len(ns)*3),*[c for n in ns for c in n]),34962)
 iv=add_blob(struct.pack('<%sI'%len(ix),*ix),34963)
 mins=[min(p[k] for p in ps) for k in range(3)];maxs=[max(p[k] for p in ps) for k in range(3)]
 pa=add_accessor(pv,5126,len(ps),'VEC3',min=mins,max=maxs);na=add_accessor(nv,5126,len(ns),'VEC3');ia=add_accessor(iv,5125,len(ix),'SCALAR',min=[min(ix)],max=[max(ix)])
 meshes.append({'name':name+' · precision geometry','primitives':[{'attributes':{'POSITION':pa,'NORMAL':na},'indices':ia,'material':mi,'mode':4}]})
# group nodes preserve a human-readable subsystem structure, containing the material meshes.
subs=[('01 · Chassis & Armor',[0,1]),('02 · Reactor Core',[2,3,4,5]),('03 · Gyroscopic Rings',[6,7]),('04 · Instruments & Insignia',[2]),('05 · Fasteners & Microdetail',[2,3]),('06 · Energy Filaments',[5,6,7])]
nodes=[{'name':'AETHERION | master transform','children':list(range(1,len(subs)+1))}]
for sidx,(name,mis) in enumerate(subs):
 children=[]
 for mi in mis:
  if any(mesh['name'].startswith(MATS[mi][0]) for mesh in meshes):
   meshidx=next(j for j,mesh in enumerate(meshes) if mesh['name'].startswith(MATS[mi][0]))
   children.append(len(nodes));nodes.append({'name':MATS[mi][0]+' · '+name,'mesh':meshidx})
 nodes.append({'name':name,'children':children})
 # correct root child references to subsystem node index
 nodes[0]['children'][sidx]=len(nodes)-1
materials=[]
for name,metal,rough,color,emit,strength in MATS:
 m={'name':name,'pbrMetallicRoughness':{'baseColorFactor':color,'metallicFactor':metal,'roughnessFactor':rough}}
 if strength:m['emissiveFactor']=[emit[0]*strength,emit[1]*strength,emit[2]*strength]
 materials.append(m)
doc={'asset':{'version':'2.0','generator':'AETHERION procedural GLB builder · Python stdlib'},'scene':0,'scenes':[{'name':'AETHERION · Stellar Engine','nodes':[0]}],'nodes':nodes,'meshes':meshes,'materials':materials,'accessors':accessors,'bufferViews':views,'buffers':[{'byteLength':len(binbuf)}]}
js=json.dumps(doc,separators=(',',':')).encode();js+=b' '*((-len(js))%4);binbuf.extend(b'\0'*((-len(binbuf))%4))
length=12+8+len(js)+8+len(binbuf)
with open(OUT,'wb') as f:f.write(struct.pack('<4sII',b'glTF',2,length));f.write(struct.pack('<I4s',len(js),b'JSON'));f.write(js);f.write(struct.pack('<I4s',len(binbuf),b'BIN\0'));f.write(binbuf)
print('Wrote',OUT,'|',os.path.getsize(OUT),'bytes |',len(meshes),'material batches |',sum(len(x) for x in indices)//3,'triangles')
