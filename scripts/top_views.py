# Top views of every piece, 160 pixels per metre, transparent background: blender -b --factory-startup -P scripts/top_views.py
import bpy,sys,glob,os,math
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PX=160
for f in sorted(glob.glob(ROOT+'/glb/*.glb')):
    n=os.path.basename(f)[:-4]
    if n in('glass-door',): continue
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; bpy.ops.import_scene.gltf(filepath=f); os_=[o for o in sc.objects if o.type=='MESH']; bpy.context.view_layer.update()
    P=[o.matrix_world@v.co for o in os_ for v in o.data.vertices]; w=max(abs(p.x) for p in P)*2+.02; d=max(abs(p.y) for p in P)*2+.02
    c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(c); c.data.type='ORTHO'; c.data.ortho_scale=max(w,d); c.location=(0,0,8); sc.camera=c
    l=bpy.data.lights.new('l','SUN'); l.energy=2.2; l.angle=.35; o=bpy.data.objects.new('l',l); o.rotation_euler=(math.radians(24),math.radians(-20),0); sc.collection.objects.link(o)
    W=bpy.data.worlds.new('w'); sc.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); W.node_tree.nodes['Background'].inputs[1].default_value=.9
    r=sc.render; r.engine='CYCLES'; sc.cycles.samples=48; sc.cycles.use_denoising=True; pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='METAL'; pr.get_devices(); sc.cycles.device='GPU'; sc.view_settings.view_transform='Standard'; r.film_transparent=True; r.resolution_x=round(w*PX*2); r.resolution_y=round(d*PX*2); r.resolution_percentage=50; r.image_settings.file_format='WEBP'; r.image_settings.color_mode='RGBA'; r.image_settings.quality=88; r.filepath=f'{ROOT}/topviews/{n}.webp'; bpy.ops.render.render(write_still=True); print('top view',n,round(w,2),round(d,2),flush=True)
