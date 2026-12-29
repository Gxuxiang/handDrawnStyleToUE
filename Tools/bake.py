"""Bake artkit buffers into ordinary UE Static Mesh assets."""
import unreal as u
import os, struct, pathlib, traceback, sys
project=pathlib.Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
lib=u.EditorAssetLibrary
trail='-Trail' in u.SystemLibrary.get_command_line()
meshpath='/Game/Trail/Meshes/SM_' if trail else '/Game/Meadow/Meshes/SM_'
folder=project/'Saved'/('TrailArt' if trail else 'Art')
def import_mesh(file):
    group=file.stem
    dest=meshpath+group
    need=not lib.does_asset_exist(dest)
    if not need and '-RefreshMeshes' not in u.SystemLibrary.get_command_line():return
    geo=u.GeometryScriptSimpleMeshBuffers()
    raw=list(struct.iter_unpack('<6f4B',file.read_bytes()))
    count=len(raw)
    if group in ('Posthouse','Belfry','PostSign'):
        from math import sin,pi
        def silhouette(y,x,z,*_):
            # A shared gentle warp keeps trim, lanterns, walls and roof joined.
            bell=group=='Belfry'
            h=max(0,z/(268 if bell else 360))
            across=(x-(-425 if bell else 465))/(125 if bell else 214)
            v=(y-(304 if bell else 228))/(82 if bell else 366)
            drift=(8 if bell else -15)*h*h + 4.0*sin(4.1*h+across*.45)*h
            sag=(8 if bell else 13)*sin(v*pi)*h*h
            lift=(6 if bell else 10)*h*sin(across*3.3+v*.8+.7)
            if not bell:sag+=20*max(0,min(1,v))**2*h
            return u.Vector(y+4*h*sin(across*4.6+v),x+drift,z-sag+lift)
        geo.vertices=[silhouette(*v) for v in raw]
    else:
        geo.vertices=[u.Vector(*v[:3]) for v in raw]
    if group.startswith('Trees'):
        # Brush cards carry UV offsets in the spare normal fields (Z=2).
        geo.normals=[u.Vector(-.844,0,.536) if v[5]>1.5 else u.Vector(*v[3:6]) for v in raw]
        geo.uv0=[u.Vector2D(v[4],v[3]) if v[5]>1.5 else u.Vector2D(0,0) for v in raw]
    else:
        geo.normals=[u.Vector(*v[3:6]) for v in raw]
        if group in ('Posthouse','Belfry','PostSign'):
            tex=list(struct.iter_unpack('<2f',file.with_suffix('.uv').read_bytes()))
            assert len(tex)==count
            geo.uv0=[u.Vector2D(*t) for t in tex]
        else:geo.uv0=[u.Vector2D(*[(0.,0.),(1.,0.),(0.,1.)][i%3]) for i in range(count)]
    geo.triangles=[u.IntVector(i,i+1,i+2) for i in range(0,count,3)]
    geo.vertex_colors=[u.LinearColor(r/255.,g/255.,b/255.,a/255.) for *_,r,g,b,a in raw]
    dm=u.DynamicMesh()
    u.GeometryScript_MeshEdits.append_buffers_to_mesh(dm,geo)
    if need:
        settings=u.GeometryScriptCreateNewStaticMeshAssetOptions()
        settings.enable_nanite=False
        settings.enable_collision=False
        settings.enable_recompute_normals=False
        settings.enable_recompute_tangents=True
        sm,result=u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm,dest,settings)
    else:
        sm=lib.load_asset(dest)
        settings=u.GeometryScriptCopyMeshToAssetOptions()
        settings.enable_recompute_normals=False
        settings.enable_recompute_tangents=True
        _,result=u.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm,sm,settings,u.GeometryScriptMeshWriteLOD())
    if not sm or 'FAILURE' in str(result):raise RuntimeError(dest+' '+str(result))
    assert lib.save_loaded_asset(sm,False),dest
    u.log('MEADOW baked %s triangles=%d slots=%d'%(group,count//3,len(sm.get_editor_property('static_materials'))))
for file in sorted(folder.glob('*.mesh'),key=lambda p:(not p.name.startswith('Courier'),p.name)):
    if '-Hunt' in u.SystemLibrary.get_command_line() and file.stem!='HuntRocks':continue
    if trail and '-Kitten' in u.SystemLibrary.get_command_line() and not file.stem.startswith(('Cat','Wing','Butterfly','Halo')):continue
    if '-Atelier' in u.SystemLibrary.get_command_line() and file.stem not in ('Posthouse','Belfry','PostSign'):continue
    if '-Breeze' in u.SystemLibrary.get_command_line() and not file.stem.startswith(('Trees','Grass','Posthouse','Belfry','PostSign','Bridge')):continue
    if '-PlantingOnly' in u.SystemLibrary.get_command_line() and not file.stem.startswith(('Trees','Grass')):continue
    import_mesh(file)
u.log('MEADOW BAKE COMPLETE')
