"""Import only the twelve generated, articulated wings. Run after art/species.py."""
from pathlib import Path
import struct
import unreal as u

ROOT = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
LIB = u.EditorAssetLibrary
MATERIAL = LIB.load_asset('/Game/Meadow/Materials/M_Enamel')
assert MATERIAL, 'Missing M_Enamel'
WINGS = [f'Wing{side}{i:02}' for i in range(1, 7) for side in 'LR']


def bake_wing(name):
    # Same <6f4B triangle convention as artkit. Keep the original hinge at local 0.
    source = ROOT / 'Saved' / 'Species' / (name + '.mesh')
    dest = '/Game/Trail/Meshes/SM_' + name
    vertices = list(struct.iter_unpack('<6f4B', source.read_bytes()))
    count = len(vertices)
    assert count and not count % 3
    geo = u.GeometryScriptSimpleMeshBuffers()
    geo.vertices = [u.Vector(*v[:3]) for v in vertices]
    geo.normals = [u.Vector(*v[3:6]) for v in vertices]
    geo.uv0 = [u.Vector2D(*((0, 0), (1, 0), (0, 1))[i % 3]) for i in range(count)]
    geo.triangles = [u.IntVector(i, i+1, i+2) for i in range(0, count, 3)]
    geo.vertex_colors = [u.LinearColor(r/255, g/255, b/255, a/255) for *_, r, g, b, a in vertices]
    dynamic = u.DynamicMesh()
    u.GeometryScript_MeshEdits.append_buffers_to_mesh(dynamic, geo)
    if LIB.does_asset_exist(dest):
        mesh = LIB.load_asset(dest)
        options = u.GeometryScriptCopyMeshToAssetOptions()
        options.enable_recompute_normals = False
        options.enable_recompute_tangents = True
        _, result = u.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(
            dynamic, mesh, options, u.GeometryScriptMeshWriteLOD())
    else:
        options = u.GeometryScriptCreateNewStaticMeshAssetOptions()
        options.enable_nanite = False
        options.enable_collision = False
        options.enable_recompute_normals = False
        options.enable_recompute_tangents = True
        mesh, result = u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(
            dynamic, dest, options)
    assert mesh and 'FAILURE' not in str(result), dest
    mesh.set_material(0, MATERIAL)
    assert LIB.save_loaded_asset(mesh, False), dest
    u.log(f'MEOW {name}: {count // 3} triangles')


if '-Garden' in u.SystemLibrary.get_command_line():
    WINGS = ['GlenCover','NectarBank','InstinctDust']

for wing in WINGS:
    if wing in ('GlenCover','NectarBank'):
        MATERIAL = LIB.load_asset('/Game/Meadow/Materials/M_Paint')
    elif wing == 'InstinctDust':
        MATERIAL = LIB.load_asset('/Game/Meadow/Materials/M_Enamel')
    bake_wing(wing)
u.log('MEOW species ready')
