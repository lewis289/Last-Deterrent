"""Build and export:  python export.py <Faction> <output dir>   (needs `pip install bpy==5.3.1`)"""
import sys,os,json; sys.dont_write_bytecode=True; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,kit,land,sea,air,info
import super as sup
from mathutils import Vector
def main(fac,out):
    rows=[]; bpy.ops.wm.read_factory_settings(use_empty=True); base=os.path.join(out,'models',fac); os.makedirs(base+'/glb',exist_ok=True); os.makedirs(base+'/fbx',exist_ok=True)
    sc=bpy.context.scene; sc.unit_settings.system='METRIC'; X=0
    for cat,mod in (('Land',land),('Sea',sea),('Air',air),('Super',sup)):
        for f in mod.ALL:
            if not any(f.__code__.co_consts[k]==fac for k in range(len(f.__code__.co_consts))): continue
            u=f(); assert u.fac==fac; col=bpy.data.collections.new(u.name); sc.collection.children.link(col); root=u.finish(col); obs=[root]+list(root.children_recursive)
            bpy.context.view_layer.update(); P=[o.matrix_world@Vector(b) for o in obs if o.type=='MESH' for b in o.bound_box]; d=[max(p[i] for p in P)-min(p[i] for p in P) for i in range(3)]
            for o in bpy.data.objects: o.select_set(o in obs)
            g=f'{base}/glb/{u.name}.glb'; x=f'{base}/fbx/{u.name}.fbx'
            bpy.ops.export_scene.gltf(filepath=g,export_format='GLB',use_selection=True,export_image_format='JPEG',export_yup=True,export_extras=True)
            bpy.ops.export_scene.fbx(filepath=x,use_selection=True,path_mode='COPY',embed_textures=True,object_types={'MESH','EMPTY'},bake_anim=False,apply_scale_options='FBX_SCALE_ALL')
            tris=sum(len(p.vertices)-2 for o in obs if o.type=='MESH' for p in o.data.polygons); n,role=info.UNITS[f.__name__]
            rows.append(dict(id=u.name,faction=kit.FACTIONS[fac]['name'],category=cat,name=n,role=role,length_m=round(d[1],1),width_m=round(d[0],1),height_m=round(d[2],1),triangles=tris,movable_parts=[k for k in u.parts if k!='Body'],glb=os.path.relpath(g,out),fbx=os.path.relpath(x,out)))
            X+=d[0]/2; root.location.x=X; X+=d[0]/2+6
    bpy.ops.wm.save_as_mainfile(filepath=f'{base}/{fac}_all.blend',compress=True)
    json.dump(rows,open(f'{base}/manifest.json','w'),indent=1); print('DONE',fac,len(rows),file=sys.stderr)
main(sys.argv[1],sys.argv[2])
