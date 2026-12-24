# blender -b --factory-startup -P alleger.py -- <brut> <sortie> : assemble les copies, allège, exporte un STL par meuble et par matière, puis une image de contrôle.
import bpy,sys,os,math,json
from mathutils import Matrix,Vector
B,S=sys.argv[sys.argv.index('--')+1:][:2]; os.makedirs(S,exist_ok=True)
COPIES={'table_reunion_metal':[(-580,0),(580,0)],'canape_chene':[(-740,-330),(740,-330),(-740,330),(740,330)]}
BUDGET={'chaise_coque':1400,'chaise_metal':640,'bureau_chene':420,'bureau_metal':420,'table_reunion_chene':560,'table_reunion_metal':1080,'fauteuil_amphi_tissu':1050,'fauteuil_amphi_chene':520,'fauteuil_amphi_metal':760,'canape_tissu':900,'canape_coussins_tissu':1200,'canape_accent':360,'canape_chene':48,'table_cafe_chene':260,'table_cafe_metal':620,'plante_gres':760,'plante_chene':640,'ecran_metal':420,'ecran_ecran':60,'porte_vitree_battant_metal':420,'pupitre_metal':120}
MAT=['chene','metal','coque','tissu','accent','verre','blanc','gres','ecran']
bpy.ops.wm.read_factory_settings(use_empty=True); res={}
for f in sorted(os.listdir(B)):
    if not f.endswith('.stl'): continue
    n=f[:-4]; mat=n.rsplit('_',1)[1]; meuble=n.rsplit('_',1)[0].replace('_','-'); assert mat in MAT,n
    bpy.ops.wm.stl_import(filepath=f'{B}/{f}'); o=bpy.context.object; brut=len(o.data.polygons)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=.01); bpy.ops.object.mode_set(mode='OBJECT')
    b=BUDGET.get(n)
    if b and len(o.data.polygons)>b:
        m=o.modifiers.new('d','DECIMATE'); m.ratio=b/len(o.data.polygons); m.use_collapse_triangulate=True; bpy.ops.object.modifier_apply(modifier=m.name)
    if meuble!='tableau' and n!='ecran_ecran':
        z=min(v.co.z for v in o.data.vertices)
        if -4<z<0: o.data.transform(Matrix.Translation((0,0,-z)))
    if n in COPIES:
        base=o.data.copy(); objs=[]
        for i,(x,y) in enumerate(COPIES[n]):
            p=o if i==0 else bpy.data.objects.new(n+str(i),base.copy())
            if i: bpy.context.scene.collection.objects.link(p)
            p.data.transform(Matrix.Translation((x,y,0))); objs.append(p)
        bpy.ops.object.select_all(action='DESELECT')
        for p in objs: p.select_set(True)
        bpy.context.view_layer.objects.active=o; bpy.ops.object.join()
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; o.name=f'{meuble}__{mat}'
    bpy.ops.wm.stl_export(filepath=f'{S}/{meuble}__{mat}.stl',export_selected_objects=True,apply_modifiers=True)
    c=[Vector(v.co) for v in o.data.vertices]; res[o.name]={'triangles':sum(len(p.vertices)-2 for p in o.data.polygons),'brut':brut,'min':[round(min(v[k] for v in c)) for k in range(3)],'max':[round(max(v[k] for v in c)) for k in range(3)]}
json.dump(res,open(f'{S}/../mobilier.json','w'),indent=1,ensure_ascii=False)
for k,v in res.items(): print('PIECE',k,v['triangles'],'sur',v['brut'],v['min'],v['max'])
# --- contrôle visuel des fichiers allégés
COUL={'chene':(.62,.43,.25),'metal':(.015,.015,.017),'coque':(.78,.76,.73),'tissu':(.33,.30,.27),'accent':(.25,.01,.30),'verre':(.6,.75,.78),'blanc':(.85,.85,.84),'gres':(.45,.40,.35),'ecran':(.01,.011,.014)}
ms={}
for k,c in COUL.items():
    m=bpy.data.materials.new(k); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(*c,1); p.inputs['Roughness'].default_value=.35 if k in('metal','ecran') else .6
    if k=='verre': p.inputs['Transmission Weight'].default_value=1; p.inputs['Roughness'].default_value=.02
    ms[k]=m
PL={'chaise':(0,0),'bureau':(1300,200),'ecran':(1300,330,740),'table-reunion':(3500,150),'fauteuil-amphi':(5500,0),'canape':(1000,2100),'canape-coussins':(1000,2100),'table-cafe':(2600,2000),'plante':(3500,2300),'pupitre':(4600,2100),'bibliotheque':(700,4300),'tableau':(2800,4400),'porte-vitree-cadre':(4600,4300),'porte-vitree-battant':(4152,4300)}
for o in list(bpy.data.objects):
    a,mat=o.name.split('__'); mat=mat.split('.')[0]; o.data.materials.clear(); o.data.materials.append(ms[mat]); p=PL[a]; o.location=Vector((p[0],p[1],p[2] if len(p)>2 else 0))*.001; o.scale=(.001,)*3
    if a=='porte-vitree-battant': o.rotation_euler=(0,0,math.radians(-38))
    bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.shade_auto_smooth(angle=math.radians(40)); o.select_set(False)
bpy.ops.mesh.primitive_plane_add(size=40,location=(2.8,2,0)); s=bpy.data.materials.new('sol'); s.use_nodes=True; s.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.72,.70,.67,1); bpy.context.object.data.materials.append(s)
sc=bpy.context.scene; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.85,.9,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
d=bpy.data.lights.new('s','SUN'); d.energy=3.2; d.angle=.12; l=bpy.data.objects.new('s',d); l.rotation_euler=(math.radians(48),math.radians(8),math.radians(-35)); sc.collection.objects.link(l)
c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera=c; c.location=(3.4,-7.6,4.7); c.data.lens=37; c.rotation_mode='QUATERNION'; c.rotation_quaternion=(Vector((2.8,1.7,.55))-c.location).to_track_quat('-Z','Y')
r=sc.render; r.engine='CYCLES'; pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='METAL'; pr.get_devices(); sc.cycles.device='GPU'; sc.cycles.samples=48; sc.cycles.use_denoising=True; r.resolution_x,r.resolution_y=1600,1000; r.filepath=f'{S}/../look.png'; bpy.ops.render.render(write_still=True); print('IMAGE')
