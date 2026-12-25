# Blender -b enhanced/gloves.blend -P enhanced/export_hands.py
import bpy,math
from mathutils import Matrix
from pathlib import Path
pieces=sorted((o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('Right_')),key=lambda o:o.name)
def sample():
    bpy.context.view_layer.update()
    inv=bpy.data.objects['Right'].matrix_world.inverted()
    pts=[];faces=[]
    for o in pieces:
        off=len(pts)
        mat=inv@o.matrix_world
        for v in o.data.vertices:
            x,y,z=mat@v.co
            pts.append([round(i*10000) for i in (z-.045,x,-y)])
        o.data.calc_loop_triangles()
        for t in o.data.loop_triangles:faces.append([off+i for i in t.vertices])
    return pts,faces
a,tri=sample()
for o in pieces:
    if 'Finger' in o.name:
        o.matrix_basis=o.matrix_basis@Matrix.Rotation(math.radians(-[55,72,48][int(o.name[-1])]),4,'X')
    if 'Thumb' in o.name:o.matrix_basis=o.matrix_basis@Matrix.Rotation(math.radians(25),4,'Y')
b,_=sample()
assert len(a)==456 and len(tri)==836
with Path('src/votv-coop/include/coop/player/vr_geometry.inc').open('w') as f:
    print('constexpr short glove[][7]={',file=f)
    for i,(op,cl) in enumerate(zip(a,b)):
        name=pieces[i//24].name
        print('{'+','.join(map(str,op+cl+[2 if 'Finger0' in name else 1]))+'},',file=f)
    print('};\nconstexpr int indices[][3]={',file=f)
    for face in tri:print('{'+','.join(map(str,face))+'},',file=f)
    print('};',file=f)
