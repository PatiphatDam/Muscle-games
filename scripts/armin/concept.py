import bpy, sys, os, math
sys.dont_write_bytecode=True
REPO='C:/Users/dam23/OneDrive/Desktop/Game for Seminar/scripts/armin/'
V,OUT=sys.argv[sys.argv.index('--')+1:][:2]
src=open(REPO+'build.py',encoding='utf8').read()
sys.argv=['x','--','x']
O_=OUT; exec(src[:src.index('# ---------- body, arms')]); OUT=O_
from mathutils.bvhtree import BVHTree
OUTL='#6b1424'
def toon(name,color=None,shadow='#c9a3b8',gloss=.55,vertex=False):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N_=nt.nodes; L=nt.links; N_.clear()
    d=N_.new('ShaderNodeBsdfDiffuse'); s=N_.new('ShaderNodeShaderToRGB'); r=N_.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].position=.30; r.color_ramp.elements[0].color=(*lin(shadow),1); r.color_ramp.elements[1].position=.50; r.color_ramp.elements[1].color=(1,1,1,1)
    L.new(d.outputs[0],s.inputs[0]); L.new(s.outputs[0],r.inputs[0])
    mul=N_.new('ShaderNodeMixRGB'); mul.blend_type='MULTIPLY'; mul.inputs[0].default_value=1; L.new(r.outputs[0],mul.inputs[1])
    if vertex: a=N_.new('ShaderNodeVertexColor'); a.layer_name='Col'; L.new(a.outputs[0],mul.inputs[2])
    else: mul.inputs[2].default_value=(*lin(color),1)
    g=N_.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.32; gs=N_.new('ShaderNodeShaderToRGB'); gr=N_.new('ShaderNodeValToRGB')
    gr.color_ramp.elements[0].position=.75; gr.color_ramp.elements[1].position=1.0; gr.color_ramp.elements[1].color=(gloss,)*3+(1,)
    L.new(g.outputs[0],gs.inputs[0]); L.new(gs.outputs[0],gr.inputs[0])
    add=N_.new('ShaderNodeMixRGB'); add.blend_type='SCREEN'; add.inputs[0].default_value=1; L.new(mul.outputs[0],add.inputs[1]); L.new(gr.outputs[0],add.inputs[2])
    e=N_.new('ShaderNodeEmission'); o=N_.new('ShaderNodeOutputMaterial'); L.new(add.outputs[0],e.inputs[0]); L.new(e.outputs[0],o.inputs[0]); return m
def flat(n,c): return material(n,c,emit=True)
PAINT2=toon('paint2',vertex=True); OUTLINE=material('ol',OUTL,emit=True,cull=True)
GOLD=toon('gold','#ffc93c','#f0a04a'); NAVY=toon('navy','#2f4a7a','#8a8ac0'); YEL=toon('yel','#ffd43b','#f3a93f'); TEAL=toon('teal','#22b8a6','#6f9cc0'); GREY=toon('grey','#5b6b86','#8a86b8'); WHT=toon('wht','#ffffff','#d9cfe6')
F_WHITE,F_DARK,F_IRIS,F_MOUTH,F_TONGUE,F_LINE=flat('fw','#ffffff'),flat('fd','#2a1420'),flat('fi','#8a3b2e'),flat('fm','#7a1626'),flat('ft','#ff7d86'),flat('fl',OUTL)
def P2(o): o.data.materials.clear(); o.data.materials.append(PAINT2); return o

A=np.array([.80,0,-.60]); N=np.array([.60,0,.80])
J={'shoulder':np.array([.84,-.02,1.96])}; J['elbow']=J['shoulder']+A*.54; J['wrist']=J['elbow']+A*.48; J['palm']=J['wrist']+A*.20
J['hip'],J['knee'],J['ankle']=np.array([.46,0,.90]),np.array([.50,-.03,.60]),np.array([.54,0,.36])
SIDE={'L':np.array([1,1,1]),'R':np.array([-1,1,1])}
body=P2(melt([blob('t',(0,-.03,1.36),(1.06,.92,.84),2.1),blob('c',(0,0,1.84),(.86,.74,.6)),blob('n',(0,0,2.3),(.6,.5,.4))],'body',.022,16))
arms,legs={},{}
for s,f in SIDE.items():
    arms[s]=P2(melt(limb('ua',J['shoulder']*f,J['elbow']*f,.26,.27)+limb('fa',J['elbow']*f,J['wrist']*f,.27,.30)+[blob('h',(J['palm']+A*.04)*f,(.38,.33,.36))],'arm '+s,.02,14))
    legs[s]=P2(melt(limb('ul',J['hip']*f,J['knee']*f,.38,.40)+limb('ll',J['knee']*f,J['ankle']*f,.40,.44)+[blob('ft',np.array([.57,-.14,.29])*f,(.50,.58,.29),2.3)],'leg '+s,.022,14))
# marshmallow head: wide, soft, heavy cheeks
HC=np.array([0,0,4.02])
head=P2(melt([blob('sk',HC+[0,.05,.12],(2.02,1.72,1.66),2.35,seg=96,ring=64)]+[blob('ck',(k*1.18,-.42,3.32),(1.02,1.10,.84),2.1,seg=64,ring=40) for k in (1,-1)]+[blob('jaw',(0,-.3,3.1),(1.3,1.2,.72),2.2,seg=64,ring=40)]
  +[blob('ear',(k*2.02,.15,3.95),(.34,.28,.42)) for k in (1,-1)],'head',.03,26))
bvh=BVHTree.FromPolygons([v.co.copy() for v in head.data.vertices],[p.vertices[:] for p in head.data.polygons])
def fy(x,z):
    h=bvh.ray_cast(Vector((x,-9,z)),Vector((0,1,0)))[0]
    return h.y if h else -.5
def smooth01(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def vc(o,fn):
    me=o.data; co=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); no=np.empty_like(co).ravel(); me.vertices.foreach_get('normal',no); no=no.reshape(-1,3)
    c=fn(co,no); a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[c,np.ones(len(c))].ravel())
def mixc(c,col,m): return c*(1-m[:,None])+lin(col)*m[:,None]
def edge(d,w,s=.03): return np.clip((w-d)/s+.5,0,1)
RED1,RED2,PALE='#ee4048','#ff8078','#ffd9cf'
def body_c(co,no):
    c=np.tile(lin(RED1),(len(co),1)); c=mixc(c,RED2,smooth01((1.5-co[:,2])/1.0)*.6)
    fr=no[:,1]<.05
    c=mixc(c,PALE,edge(np.sqrt((co[:,0]/.70)**2+((co[:,2]-1.36)/.72)**2),1,.05)*fr)
    seg=[((0,.80),(0,1.92))]+curve([(-.44,1.62),(0,1.50),(.44,1.62)])+curve([(-.42,1.28),(0,1.20),(.42,1.28)])+curve([(-.34,.98),(0,.92),(.34,.98)])
    d=np.min([seg_dist(co[:,[0,2]],a,b) for a,b in seg],axis=0)
    return mixc(c,'#f0726e',edge(d,.032)*fr)
i=src.index('def seg_dist'); exec(src[i:src.index('def paint(o')])
vc(body,body_c)
for s,f in SIDE.items():
    def ac(co,no):
        t=(co-J['shoulder']*f)@(A*f); c=mixc(np.tile(lin(RED1),(len(co),1)),RED2,smooth01((t-.35)/.7))
        d=np.min([seg_dist(co[:,[0,2]],((J['shoulder']+A*.16+N*o)*f)[[0,2]],((J['elbow']+A*(.12-abs(o))+N*o)*f)[[0,2]]) for o in (-.1,.04)],axis=0)
        return mixc(c,'#c4262f',edge(d,.018)*(no[:,1]<0))
    vc(arms[s],ac)
    vc(legs[s],lambda co,no: mixc(np.tile(lin(RED1),(len(co),1)),RED2,smooth01((.75-co[:,2])/.55)))
EX,EZ=.74,3.98
def head_c(co,no):
    x,z=np.abs(co[:,0]),co[:,2]; fr=(co[:,1]<-.1)*1.
    if 1:
        c=mixc(np.tile(lin('#ffffff'),(len(co),1)),'#ffe1da',smooth01((3.6-z)/1.0))
        if V=='A': c=mixc(c,'#f7615c',edge(np.sqrt(((x-EX)/.57)**2+((z-EZ)/.65)**2),1,.04)*fr)
        if V=='B':  # muscle mask across the eyes
            q=np.sqrt(((x-.70)/.88)**2+((z-4.0)/.72)**2); c=mixc(c,RED1,edge(q,1,.04)*fr)
        ear=smooth01((x-1.95)/.2)*(z<4.5); c=mixc(c,RED2,ear*.7)
    ck=np.sqrt(((x-1.52)/.36)**2+((z-3.30)/.25)**2); c=mixc(c,('#ff8f8f' if V!='C' else '#ff7f7f'),smooth01((1.15-ck)/.5)*fr*.95)
    return c
vc(head,head_c)
# flat drawn face, laid on the head
face=[]
def decal(name,cx,cz,shape,mat,lift,bone,n=48,rings=10):
    vs=[(cx,fy(cx,cz)-lift,cz)]; fs=[]
    for r in range(1,rings+1):
        for k in range(n):
            px,pz=shape(2*math.pi*k/n); x,z=cx+px*r/rings,cz+pz*r/rings; vs.append((x,fy(x,z)-lift,z))
    for k in range(n): fs.append((0,1+k,1+(k+1)%n))
    for r in range(rings-1):
        for k in range(n): a,b=1+r*n+k,1+r*n+(k+1)%n; fs.append((a,a+n,b+n,b))
    o=obj(name,vs,fs,mat); face.append((o,bone)); return o
ov=lambda rx,rz:(lambda t:(rx*math.cos(t),rz*math.sin(t)))
def line(name,pts,r,mat,bone,lift=.05):
    parts=[]
    for (a,b) in zip(pts[:-1],pts[1:]):
        for q in (0,.5): x,z=a[0]+(b[0]-a[0])*q,a[1]+(b[1]-a[1])*q; parts.append(blob(name,(x,fy(x,z)-lift,z),(r,r*.6,r),2,mat,12,8))
    x,z=pts[-1]; parts.append(blob(name,(x,fy(x,z)-lift,z),(r,r*.6,r),2,mat,12,8))
    bpy.ops.object.select_all(action='DESELECT'); [p.select_set(True) for p in parts]; bpy.context.view_layer.objects.active=parts[0]; bpy.ops.object.join(); o=bpy.context.object; face.append((o,bone)); return o
def arc(cx,cz,w,h,n=21): return [(cx+w*t,cz+h*(1-t*t)) for t in np.linspace(-1,1,n)]
for s,k in (('L',1),('R',-1)):
    x=k*EX
    decal('ew',x,EZ,ov(.50,.58),F_LINE,.030,f'eye.{s}'); decal('ew2',x,EZ,ov(.455,.535),F_WHITE,.040,f'eye.{s}')
    px=x-k*.05
    decal('p1',px,EZ-.03,ov(.355,.45),F_DARK,.052,f'pupil.{s}'); decal('p2',px,EZ-.20,ov(.25,.22),F_IRIS,.062,f'pupil.{s}')
    decal('g1',px-.11,EZ+.17,ov(.14,.165),F_WHITE,.075,f'pupil.{s}'); decal('g2',px+.14,EZ-.20,ov(.07,.08),F_WHITE,.075,f'pupil.{s}')
    line('br',arc(x+k*.03,EZ+(.90 if V=='A' else .80),.24,.10,9),.055,F_LINE,'head',.03)
    line('lid',arc(x,EZ-.12,.40,.30),.065,F_LINE,f'lid.{s}',.05)
MZ=3.22
def dshape(w,h,top=.05):
    def f(t):
        c,s=math.cos(t),math.sin(t); return (w*np.sign(c)*abs(c)**.8, (top+.06*c*c if s>0 else 1)*s*(h if s<0 else 1)+(.05*c*c))
    return f
def clip(shape,zmin=-9,zmax=9): return lambda t:(lambda p:(p[0],min(max(p[1],zmin),zmax)))(shape(t))
# big laughing mouth: teeth on top, tongue below
w,h=(.62,.52) if V!='A' else (.56,.46)
decal('mo',0,MZ,dshape(w+.05,h+.05,.09),F_LINE,.030,'open'); decal('mi',0,MZ,dshape(w,h),F_MOUTH,.040,'open')
decal('tg',0,MZ-h*.66,ov(w*.52,h*.27),F_TONGUE,.052,'open')
def teeth(t):
    c,s=math.cos(t),math.sin(t); return (w*.84*c, .02+.04*c*c if s>0 else -.12*abs(s)**.5)
decal('tt',0,MZ-.005,teeth,F_WHITE,.056,'open')
line('sm',arc(0,MZ-.02,.40,-.20),.055,F_LINE,'smile',.04)
decal('oh1',0,MZ-.10,ov(.21,.25),F_LINE,.03,'oh'); decal('oh2',0,MZ-.10,ov(.165,.205),F_MOUTH,.04,'oh'); decal('oh3',0,MZ-.20,ov(.11,.09),F_TONGUE,.05,'oh')
line('no',[(-.05,3.55),(.05,3.55)],.05,F_LINE,'head',.03)

# ---------- things that make each idea ----------
stuff=[]  # (obj,bone,outline)
def add(o,b,ol=True): stuff.append((o,b,ol)); return o
def torus(c,R,r,mat,n=48,m=14,nrm=(0,-1,0)):
    q=Vector((0,0,1)).rotation_difference(Vector(nrm).normalized()); vs,fs=[],[]
    for i in range(n):
        for j in range(m):
            a,b=2*math.pi*i/n,2*math.pi*j/m; vs.append(Vector(c)+q@Vector(((R+r*math.cos(b))*math.cos(a),(R+r*math.cos(b))*math.sin(a),r*math.sin(b))))
    for i in range(n):
        for j in range(m): fs.append((i*m+j,((i+1)%n)*m+j,((i+1)%n)*m+(j+1)%m,i*m+(j+1)%m))
    return obj('torus',vs,fs,mat)
def rod(pts,rs,mat,name='rod',vox=.025):
    ps=[]
    for (a,ra),(b,rb) in zip(zip(pts,rs),zip(pts[1:],rs[1:])): ps+=limb(name,a,b,ra,rb)
    o=melt(ps,name,vox,4); o.data.materials.clear(); o.data.materials.append(mat); return o
def disc(c,r,t,mat,nrm):
    o=blob('disc',(0,0,0),(r,r,t),2,mat,48,24)
    for v in o.data.vertices:
        l=math.hypot(v.co.x,v.co.y); v.co.z=math.copysign(min(abs(v.co.z)*3,t),v.co.z)
    q=Vector((0,0,1)).rotation_difference(Vector(nrm).normalized())
    for v in o.data.vertices: v.co=q@v.co+Vector(c)
    return o
def dumbbell(c,ax,L,r,mat,mat2,bone):
    c,ax=np.array(c,float),np.array(ax,float); ax/=np.linalg.norm(ax)
    add(rod([c-ax*L,c+ax*L],[r*.28]*2,mat2,'bar'),bone)
    for k in (1,-1):
        add(disc(c+k*ax*L*.62,r,r*.24,mat,ax),bone); add(disc(c+k*ax*(L*.62+r*.42),r*.74,r*.2,mat,ax),bone)
def star(c,r,mat,bone):
    n=40; vs=[]; 
    for y in (-.05,.05):
        for k in range(n):
            a=2*math.pi*k/n; q=r/(abs(math.cos(a))**.5+abs(math.sin(a))**.5)**2; vs.append((c[0]+q*math.cos(a),c[1]+y,c[2]+q*1.25*math.sin(a)))
    fs=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(k,k+n,(k+1)%n+n,(k+1)%n) for k in range(n)]
    add(obj('star',vs,fs,mat),bone)
if V=='A':   # teacher: round glasses, scarf-like ribbon with a dumbbell medal
    for k in (1,-1):
        add(torus((k*EX,fy(k*EX,EZ)-.22,EZ),.70,.05,NAVY,nrm=(k*.28,-1,-.02)),'head',False)
        x0=k*(EX+.67); add(rod([(x0,fy(x0,EZ)-.06,EZ+.05),(k*1.98,-.1,4.06)],[.05,.05],NAVY,'tmp'),'head',False)
    add(rod([(-.10,fy(0,EZ)-.24,EZ+.10),(.10,fy(0,EZ)-.24,EZ+.10)],[.05,.05],NAVY,'brg'),'head',False)
    pts=[(1.0*math.cos(a),-.02-.90*math.sin(a),2.16-.34*max(math.sin(a),0)) for a in np.linspace(-.1,math.pi+.1,15)]
    add(rod(pts,[.085]*15,GOLD,'neck'),'chest'); m=(0,-1.06,1.74)
    add(disc(m,.27,.07,GOLD,(0,-1,.15)),'chest'); add(disc((0,-1.12,1.75),.20,.05,TEAL,(0,-1,.15)),'chest',False)
    add(rod([(-.10,-1.19,1.75),(.10,-1.19,1.75)],[.028]*2,WHT,'i',.012),'chest',False)
    for k in (1,-1): add(blob('i',(k*.11,-1.19,1.75),(.04,.03,.085),2.5,WHT,16,12),'chest',False)
if V=='B':   # athlete: headband, wrist bands, dumbbell
    ring=[]
    for z in (4.72,5.04):
        r=[]
        for i in range(96):
            a=2*math.pi*i/96; d=Vector((math.cos(a),math.sin(a),0)); zz=z+.10*math.sin(a); h=bvh.ray_cast(Vector((0,0,zz))+d*6,-d)[0]; r.append((h,d))
        ring.append(r)
    vs=[];fs=[]
    for i in range(96):
        for r,l in ((0,-.05),(0,.09),(1,.09),(1,-.05)): h,d=ring[r][i]; vs.append(h+d*l)
    for i in range(96):
        j=(i+1)%96
        for q in range(4): fs.append((i*4+q,j*4+q,j*4+(q+1)%4,i*4+(q+1)%4))
    add(obj('band',vs,fs,YEL),'head')
    kx,ky,kz=1.86,-.25,4.86
    add(blob('knot',(kx,ky,kz),(.17,.17,.17),2,YEL),'head'); add(rod([(kx,ky,kz),(kx+.5,ky-.02,kz+.30)],[.07,.17],YEL,'t1'),'head'); add(rod([(kx,ky,kz),(kx+.52,ky-.02,kz-.22)],[.07,.16],YEL,'t2'),'head')
    for s,f in SIDE.items(): add(torus((J['wrist']-A*.02)*f,.29,.075,YEL,nrm=A*f),f'fore.{s}')
if V=='C':   # hero: muscle-fibre tuft and a cape
    HAIR=toon('hair',vertex=True); locks=[]
    for x0,y0,x1,z1,rr in ((-.95,-.35,-1.50,.30,.27),(-.60,-.55,-.95,.66,.32),(-.12,-.65,-.15,.90,.36),(.40,-.55,.72,.80,.33),(.86,-.35,1.42,.44,.27),(.15,.2,.35,.62,.36),(-.5,.2,-.7,.45,.34)):
        t=np.linspace(0,1,9); z0=5.50-.12*abs(x0)
        pts=[(x0+(x1-x0)*q+.16*math.sin(q*math.pi),y0-.10*q,z0+z1*q**.8) for q in t]
        locks.append(pts); 
        o=rod(pts,[rr*(1-.72*q**1.6) for q in t],HAIR,'lock',.03)
        def hc(co,no,pts=pts):
            q=np.clip((co[:,2]-pts[0][2])/z1,0,1); c=mixc(np.tile(lin(RED1),(len(co),1)),RED2,smooth01(q*1.2-.1))
            ax=pts[0][0]+(pts[-1][0]-pts[0][0])*q+.16*np.sin(q*math.pi); d=np.minimum(np.abs(co[:,0]-ax-.09*(1-q*.6)),np.abs(co[:,0]-ax+.09*(1-q*.6)))
            return mixc(c,'#c4262f',edge(d,.02)*(q<.8)*(no[:,1]<.1))
        vc(o,hc); add(o,'head')
    vs=[];fs=[];nu,nv=28,20
    for side in (0,.07):
        for i in range(nu+1):
            for j in range(nv+1):
                u=i/nu*2-1; v=j/nv; wd=.80+1.05*v; vs.append((u*wd,.62+.35*v+.20*(1-u*u)+.07*math.sin(u*9)*v+side,2.22-1.78*v+.10*math.cos(u*9)*v*v))
    M=(nu+1)*(nv+1)
    for i in range(nu):
        for j in range(nv): a=i*(nv+1)+j; fs+= [(a,a+1,a+nv+2,a+nv+1),(M+a,M+a+nv+1,M+a+nv+2,M+a+1)]
    for i in range(nu):
        for j0 in (0,nv): a=i*(nv+1)+j0; b=a+nv+1; fs.append((a,b,M+b,M+a) if j0==0 else (b,a,M+a,M+b))
    for j in range(nv):
        for i0 in (0,nu): a=i0*(nv+1)+j; b=a+1; fs.append((b,a,M+a,M+b) if i0==0 else (a,b,M+b,M+a))
    add(obj('cape',vs,fs,TEAL),'chest')
    pts=[(.92*math.cos(a),-.02-.80*math.sin(a),2.18-.22*max(math.sin(a),0)) for a in np.linspace(-.3,math.pi+.3,15)]
    add(rod(pts,[.09]*15,TEAL,'collar'),'chest'); add(disc((0,-.98,1.93),.22,.07,GOLD,(0,-1,.2)),'chest')

# ---------- rig ----------
arm=bpy.data.armatures.new('rig'); rig=bpy.data.objects.new('rig',arm); scene.collection.objects.link(rig)
bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); bpy.context.view_layer.objects.active=rig; bpy.ops.object.mode_set(mode='EDIT')
def bone(n,a,b,p=None):
    e=arm.edit_bones.new(n); e.head,e.tail=Vector(a),Vector(b)
    if p: e.parent=arm.edit_bones[p]
bone('root',(0,0,0),(0,.6,0)); bone('hips',(0,0,.8),(0,0,1.3),'root'); bone('chest',(0,0,1.3),(0,0,2.2),'hips'); bone('head',(0,0,2.45),(0,0,5),'chest')
for s,f in SIDE.items():
    bone(f'arm.{s}',J['shoulder']*f,J['elbow']*f,'chest'); bone(f'fore.{s}',J['elbow']*f,J['wrist']*f,f'arm.{s}'); bone(f'hand.{s}',J['wrist']*f,(J['palm']+A*.25)*f,f'fore.{s}')
    bone(f'thigh.{s}',J['hip']*f,J['knee']*f,'hips'); bone(f'shin.{s}',J['knee']*f,J['ankle']*f,f'thigh.{s}'); bone(f'foot.{s}',J['ankle']*f,np.array([.57,-.5,.2])*f,f'shin.{s}')
    y=fy(EX,EZ)
    for b in ('eye','pupil','lid'): bone(f'{b}.{s}',(f[0]*EX,y,EZ),(f[0]*EX,y,EZ+.4),'head' if b!='pupil' else f'eye.{s}')
for b in ('smile','open','oh'): bone(b,(0,fy(0,MZ),MZ),(0,fy(0,MZ),MZ+.4),'head')
bpy.ops.object.mode_set(mode='OBJECT')
i=src.index('def skin('); exec(src[i:src.index("skin(body, [")])
skin(body,['hips','chest'],lambda c:c[:,2],[1.45],.9)
for s,f in SIDE.items():
    skin(arms[s],[f'arm.{s}',f'fore.{s}',f'hand.{s}'],lambda c:(c-J['shoulder']*f)@(A*f),[.54,1.02],.45)
    skin(legs[s],[f'thigh.{s}',f'shin.{s}',f'foot.{s}'],lambda c:-c[:,2],[-.62,-.42],.22)
i=src.index('def pin(o, b)'); exec(src[i:src.index("pin(head, 'head')")])
pin(head,'head')
for o,b in face: pin(o,b)
for o,b,_ in stuff: pin(o,b)
for o in [body,head,*arms.values(),*legs.values()]+[o for o,_,ol in stuff if ol]:
    if o in [x for x,_,_ in stuff]:
        import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
    o.data.materials.append(OUTLINE); m=o.modifiers.new('outline','SOLIDIFY'); m.thickness,m.offset,m.use_flip_normals,m.material_offset,m.use_rim=.07,1,True,1,False
for pb in rig.pose.bones: pb.rotation_mode='QUATERNION'
i=src.index('# ---------- camera'); exec(src[i:src.index('bpy.ops.wm.save_as')])
cam.location=(0,-25,3.6); cam.rotation_euler=(Vector((0,0,3.05))-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.lens=104
scene.render.resolution_x=scene.render.resolution_y=800
sys.path.insert(0,REPO); from pose import *
def shot(n): update(); scene.render.filepath=os.path.join(OUT,f'{V}-{n}.png'); bpy.ops.render.render(write_still=True)
rest(); arms_down(); mouth('open'); shot('stand')
rest(); arms_down(); mouth('open')
if V=='A':
    arm('L',(1,-.55,.12),(.75,-.55,.95)); arm('R',(-1,-.4,-.12),(-1,-.45,.12)); turn('head',y=-7); turn('root',y=-3)
if V=='B':
    for s,k in (('L',1),('R',-1)): arm(s,(k,-.45,-.05),(.55*k,-.6,1) if k<0 else (1,-.7,.25))
    turn('head',y=6); turn('root',y=-2)
if V=='C':
    arm('L',(.9,-.9,.35),(.5,-.6,1)); arm('R',(-1,-.15,-.55),(.45,-.8,-.45)); turn('head',y=-6); turn('root',y=4)
    aim('thigh.R',(-.35,-.2,-1))
if V=='B':
    update(); hb=P['hand.L']; c=rig.matrix_world@hb.tail
    n0=len(stuff); dumbbell(c+Vector((.02,-.42,.02)),(.35,-.35,1),.66,.36,GREY,WHT,'hand.L')
    for o,b,_ in stuff[n0:]:
        mw=o.matrix_world.copy(); o.parent,o.parent_type,o.parent_bone=rig,'BONE',b; update(); o.matrix_world=mw
        o.data.materials.append(OUTLINE); m=o.modifiers.new('outline','SOLIDIFY'); m.thickness,m.offset,m.use_flip_normals,m.material_offset,m.use_rim=.06,1,True,1,False
shot('hero')
if V=='B':
    for o,_,_ in stuff[n0:]: o.hide_render=True
rest(); arms_down(); eyes('closed'); mouth('open')
for s,k in (('L',1),('R',-1)): aim(f'thigh.{s}',(.6*k,-.4,-1)); arm(s,(k,-.65,.22),(.7*k,-.5,.8))
turn('head',y=5); P['root'].location.y=0; shot('yay')
rest(); arms_down(); mouth('smile'); arm('L',(.6,-1,-.25),(-.45,-.75,.75)); turn('head',y=8,z=-6)
for s in 'LR':
    b=P[f'pupil.{s}']; update(); m=b.matrix.copy(); m.translation+=Vector((.07,-.07,.10)); b.matrix=m
shot('think')
