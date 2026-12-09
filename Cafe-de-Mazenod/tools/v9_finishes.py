"""Image textures and local woodworking for the V9 scene."""
import math
from pathlib import Path

import bpy
from mathutils import Vector


def color(hex_code):
    channels = [int(hex_code[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
                 for c in channels)


def bsdf(material):
    return material.node_tree.nodes.get("Principled BSDF")


def material(name, tint, roughness=.5, metallic=0):
    result = bpy.data.materials.new(name)
    result.use_nodes = True
    paint(result, tint, roughness, metallic)
    return result


def paint(mat, tint, roughness, metal=0):
    p = bsdf(mat)
    mat.diffuse_color = (*color(tint), 1)
    for socket, value in (("Base Color", mat.diffuse_color), ("Roughness", roughness),
                          ("Metallic", metal)):
        for link in list(p.inputs[socket].links):
            mat.node_tree.links.remove(link)
        p.inputs[socket].default_value = value


def image_maps(mat, directory, *, use_color, bump, normal=.65):
    names = (("Diffuse", "Rough", "nor_gl", "Displacement")
             if directory.name == "oak_veneer_01"
             else ("Color", "Roughness", "NormalGL", "Displacement"))
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    shader = bsdf(mat)
    for socket in ("Base Color", "Roughness", "Normal"):
        for link in list(shader.inputs[socket].links):
            links.remove(link)

    def texture(name, data=True):
        tex = nodes.new("ShaderNodeTexImage")
        tex.label = f"{directory.name} {name}"
        tex.image = bpy.data.images.load(str(directory / (name + ".jpg")), check_existing=True)
        tex.image.colorspace_settings.name = "Non-Color" if data else "sRGB"
        return tex.outputs["Color"]

    if use_color:
        links.new(texture(names[0], False), shader.inputs["Base Color"])
    links.new(texture(names[1]), shader.inputs["Roughness"])
    tangent = nodes.new("ShaderNodeNormalMap")
    tangent.inputs["Strength"].default_value = normal
    links.new(texture(names[2]), tangent.inputs["Color"])
    links.new(tangent.outputs["Normal"], shader.inputs["Normal"])
    if bump:
        relief = nodes.new("ShaderNodeBump")
        relief.inputs["Strength"].default_value = .25
        relief.inputs["Distance"].default_value = bump
        links.new(texture(names[3]), relief.inputs["Height"])
        links.new(tangent.outputs["Normal"], relief.inputs["Normal"])
        links.new(relief.outputs["Normal"], shader.inputs["Normal"])
        mat["v9_bump_node"] = relief.name
        mat["v9_normal_node"] = tangent.name


def metric_uv(obj, repeat, *, grain=False, world=False):
    mesh = obj.data
    uv = mesh.uv_layers.active or mesh.uv_layers.new(name="V9 metric UV")
    span = obj.dimensions
    for face in mesh.polygons:
        axis = max(range(3), key=lambda k: abs(face.normal[k]))
        u, v = ((1, 2), (0, 2), (0, 1))[axis]
        if grain and span[u] > span[v]:
            u, v = v, u
        for j in face.loop_indices:
            p = mesh.vertices[mesh.loops[j].vertex_index].co
            if world:
                p = obj.matrix_world @ p
            uv.data[j].uv = p[u] / repeat[0], p[v] / repeat[1]


class Pieces:
    def __init__(self, collection):
        self.collection = collection

    def mesh(self, name, verts, faces, mat, bevel=0):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(verts, [], faces)
        mesh.update()
        ob = bpy.data.objects.new(name, mesh)
        self.collection.objects.link(ob)
        ob.data.materials.append(mat)
        if bevel:
            rounded = ob.modifiers.new("Edge radius", "BEVEL")
            rounded.width = bevel
            rounded.segments = 3
            ob.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
        return ob

    def box(self, name, pos, size, mat, bevel=.006):
        x, y, z = (n / 2 for n in size)
        verts = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z),
                 (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
        faces = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4),
                 (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        ob = self.mesh(name, verts, faces, mat, min(bevel, min(size) / 5))
        ob.location = pos
        return ob

    def lathe(self, name, center, profile, mat, sides=32):
        verts = [(r * math.cos(2 * math.pi * i / sides),
                  r * math.sin(2 * math.pi * i / sides), z)
                 for r, z in profile for i in range(sides)]
        faces = [(k * sides + i, k * sides + (i + 1) % sides,
                  (k + 1) * sides + (i + 1) % sides, (k + 1) * sides + i)
                 for k in range(len(profile) - 1) for i in range(sides)]
        ob = self.mesh(name, verts, faces, mat)
        ob.location = center
        for face in ob.data.polygons:
            face.use_smooth = True
        return ob

    def tube(self, name, points, radius, mat):
        data = bpy.data.curves.new(name, "CURVE")
        data.dimensions = "3D"
        data.resolution_u = 8
        data.bevel_depth = radius
        data.bevel_resolution = 2
        data.use_fill_caps = True
        spline = data.splines.new("BEZIER")
        spline.bezier_points.add(len(points) - 1)
        for point, position in zip(spline.bezier_points, points):
            point.co = position
            point.handle_left_type = point.handle_right_type = "AUTO"
        ob = bpy.data.objects.new(name, data)
        self.collection.objects.link(ob)
        data.materials.append(mat)
        return ob


def remove_matching(collection, prefixes):
    for obj in list(collection.objects):
        if obj.name.startswith(prefixes):
            bpy.data.objects.remove(obj, do_unlink=True)


class ModelCache:
    def __init__(self, assets, collection):
        self.assets = assets
        self.collection = collection
        self.models = {}

    def place(self, asset, name, center, size, angle=0):
        if asset not in self.models:
            folder = self.assets / asset
            bpy.ops.import_scene.gltf(filepath=str(folder / "model.gltf"))
            bpy.context.view_layer.update()
            meshes = [obj for obj in bpy.context.selected_objects if obj.type == "MESH"]
            parts = [(obj.data.copy(), obj.matrix_world.copy()) for obj in meshes]
            points = [obj.matrix_world @ Vector(corner) for obj in meshes
                      for corner in obj.bound_box]
            low = [min(p[axis] for p in points) for axis in range(3)]
            high = [max(p[axis] for p in points) for axis in range(3)]
            origin = Vector(((low[0] + high[0]) / 2, (low[1] + high[1]) / 2, low[2]))
            extent = Vector(high) - Vector(low)
            for obj in list(bpy.context.selected_objects):
                bpy.data.objects.remove(obj, do_unlink=True)
            self.models[asset] = parts, origin, extent
        parts, origin, extent = self.models[asset]
        from mathutils import Matrix
        transform = (Matrix.Translation(center) @ Matrix.Rotation(angle, 4, "Z")
                     @ Matrix.Diagonal((*[s / d for s, d in zip(size, extent)], 1))
                     @ Matrix.Translation(-origin))
        for data, matrix in parts:
            obj = bpy.data.objects.new(name, data)
            self.collection.objects.link(obj)
            obj.matrix_world = transform @ matrix
