"""Blender 4.3: generate original segmented glove prototypes in metres."""
import bpy
import bmesh
from mathutils import Vector
from pathlib import Path

bpy.ops.wm.read_factory_settings(use_empty=True)
out = Path(__file__).resolve().parent
materials = []
for name, color in [('rubber',(.024,.031,.040)), ('canvas',(.19,.235,.21)),
                    ('seam',(.46,.51,.38)), ('marker',(.94,.39,.066))]:
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color,1)
    mat.roughness = .86
    materials.append(mat)


def segment(name, parent, a, b, width, depth, material):
    axis = Vector(b)-Vector(a)
    bpy.ops.mesh.primitive_cube_add(size=1, location=Vector(a)+axis/2)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = (width,depth,axis.length)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.rotation_euler = axis.to_track_quat('Z','Y').to_euler()
    mod = obj.modifiers.new('single bevel','BEVEL')
    mod.width = min(width,depth,axis.length)*.19
    mod.segments = 1
    bpy.ops.object.modifier_apply(modifier=mod.name)
    obj.data.materials.append(materials[material])
    bpy.context.scene.cursor.location = a
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    world = obj.matrix_world.copy()
    obj.parent = parent
    obj.matrix_world = world
    bpy.context.view_layer.update()
    return obj


for side, sign in [('Left',-1),('Right',1)]:
    bpy.ops.object.empty_add(type='PLAIN_AXES')
    root = bpy.context.object
    root.name = side
    def point(x,z,y=0):
        return (sign*x*.001,y*.001,z*.001)
    def part(label,parent,a,b,w,d,m):
        return segment(side+'_'+label,parent,a,b,w*.001,d*.001,m)
    part('Cuff',root,point(0,-29),point(0,7),74,46,0)
    part('Band',root,point(0,-19),point(0,-10),76,48,3)
    part('Palm',root,point(0,0),point(0,91),85,36,1)
    part('Grip',root,point(0,18,17),point(0,81,17),73,8,0)
    part('Plate',root,point(0,34,-18),point(0,80,-18),66,9,2)
    for i,(x,length) in enumerate([(-31,77),(-10,85),(11,79),(31,62)]):
        parent = root
        start = point(x,87)
        for j,t in enumerate((.43,.74,1)):
            end = point(x*(1+.11*t),87+length*t,11*t*t)
            parent = part(f'Finger{i}_{j}',parent,start,end,19-i*.6,21-j*2,0 if j==2 else 1)
            start = end
    thumb = part('Thumb0',root,point(-31,24,5),point(-59,51,17),28,26,1)
    part('Thumb1',thumb,point(-59,51,17),point(-66,82,24),23,22,0)
    root.location.x = sign*.1

meshes = [o for o in bpy.context.scene.objects if o.type=='MESH']
assert len(meshes)==38
for obj in meshes:
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    assert all(e.is_manifold for e in bm.edges)
    bm.free()
print("Triangles",sum(len(p.vertices)-2 for o in meshes for p in o.data.polygons))
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'gloves.blend'))
bpy.ops.export_scene.gltf(filepath=str(out/'gloves.glb'),export_format='GLB')
