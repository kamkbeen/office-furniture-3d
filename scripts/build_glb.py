"""Build one lightweight GLB per piece from the STL parts.

    blender -b --factory-startup -P scripts/build_glb.py

STL files are named <piece>__<material>.stl, in millimetres, Z up.
GLB files come out in metres, standing on the floor, Y up, facing +Z,
with one mesh per material so you can recolour a piece at runtime.
"""
import glob
import json
import math
import os

import bpy
from mathutils import Matrix

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STL, GLB = os.path.join(ROOT, "stl"), os.path.join(ROOT, "glb")
SUFFIXES = ("-cushions", "-leaf", "-frame")
# The door leaf is modelled around its hinge: rotate that node to open the door.
OFFSETS = {"glass-door-leaf": (-0.448, 0, 0)}
# material: (base colour in linear RGB, roughness, metallic)
MATERIALS = {
    "oak": ((0.62, 0.42, 0.24), 0.45, 0.0),
    "metal": ((0.02, 0.02, 0.022), 0.40, 0.6),
    "shell": ((0.80, 0.79, 0.77), 0.45, 0.0),
    "fabric": ((0.36, 0.34, 0.33), 0.95, 0.0),
    "accent": ((0.25, 0.02, 0.29), 0.90, 0.0),
    "glass": ((0.80, 0.90, 0.92), 0.05, 0.0),
    "white": ((0.88, 0.88, 0.87), 0.35, 0.0),
    "stoneware": ((0.47, 0.40, 0.33), 0.80, 0.0),
    "screen": ((0.02, 0.02, 0.025), 0.25, 0.0),
}


def piece_of(part):
    for suffix in SUFFIXES:
        if part.endswith(suffix):
            return part[: -len(suffix)]
    return part


def material(name):
    colour, roughness, metallic = MATERIALS[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*colour, 1)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if name == "glass":
        bsdf.inputs["Alpha"].default_value = 0.25
        mat.surface_render_method = "BLENDED"
    return mat


def main():
    os.makedirs(GLB, exist_ok=True)
    pieces = {}
    for path in sorted(glob.glob(os.path.join(STL, "*.stl"))):
        part, mat = os.path.basename(path)[:-4].split("__")
        pieces.setdefault(piece_of(part), []).append((path, part, mat))

    catalog = {}
    for piece, parts in pieces.items():
        bpy.ops.wm.read_factory_settings(use_empty=True)
        materials, triangles = {}, 0
        for path, part, mat in parts:
            bpy.ops.wm.stl_import(filepath=path)
            obj = bpy.context.selected_objects[0]
            bpy.context.view_layer.update()
            mesh = obj.data
            mesh.transform(obj.matrix_world)
            obj.matrix_world = Matrix.Identity(4)
            mesh.transform(Matrix.Scale(0.001, 4))  # mm to m
            obj.name = mesh.name = f"{part}__{mat}"
            obj.location = OFFSETS.get(part, (0, 0, 0))
            mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
            mesh.set_sharp_from_angle(angle=math.radians(35))
            materials.setdefault(mat, material(mat) if mat not in materials else materials[mat])
            mesh.materials.clear()
            mesh.materials.append(materials[mat])
            triangles += sum(len(p.vertices) - 2 for p in mesh.polygons)
        out = os.path.join(GLB, f"{piece}.glb")
        bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_yup=True, export_apply=True, export_texcoords=False)
        bpy.context.view_layer.update()
        points = [o.matrix_world @ v.co for o in bpy.data.objects for v in o.data.vertices]
        width, depth, height = (round(max(p[i] for p in points) - min(p[i] for p in points), 2) for i in range(3))
        catalog[piece] = {
            "file": f"glb/{piece}.glb",
            "width_m": width,
            "depth_m": depth,
            "height_m": height,
            "triangles": triangles,
            "bytes": os.path.getsize(out),
            "materials": sorted(materials),
        }
    with open(os.path.join(ROOT, "catalog.json"), "w") as f:
        json.dump(catalog, f, indent=2)
        f.write("\n")
    print("built", len(catalog), "pieces")


main()
