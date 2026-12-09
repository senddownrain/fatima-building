"""Metre-scale procedural finishes and editable geometry."""
import math
import random

import bpy
from mathutils import Vector


def paint(material, color, roughness):
    bs = material.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Roughness"].default_value = roughness
    material.diffuse_color = (*color, 1)
    return bs


def shader(material, color, roughness):
    tree = material.node_tree
    for node in list(tree.nodes):
        if node.type not in {"BSDF_PRINCIPLED", "OUTPUT_MATERIAL"}:
            tree.nodes.remove(node)
    return tree.nodes, tree.links, paint(material, color, roughness)


def mapping(nodes, links, source, scale):
    node = nodes.new("ShaderNodeVectorMath")
    node.operation = "MULTIPLY"
    links.new(source, node.inputs[0])
    node.inputs[1].default_value = scale
    return node.outputs[0]


def noise(nodes, links, vector, scale, detail):
    node = nodes.new("ShaderNodeTexNoise")
    links.new(vector, node.inputs["Vector"])
    node.inputs["Scale"].default_value = scale
    node.inputs["Detail"].default_value = detail
    node.inputs["Roughness"].default_value = .64
    return node.outputs["Fac"]


def ramp(nodes, links, source, stops):
    node = nodes.new("ShaderNodeValToRGB")
    node.color_ramp.interpolation = "EASE"
    elements = node.color_ramp.elements
    for i, (position, value) in enumerate(stops):
        element = elements[i] if i < 2 else elements.new(position)
        element.position = position
        element.color = (*value, 1)
    links.new(source, node.inputs[0])
    return node.outputs[0]


def mix(nodes, links, first, second, factor, operation="MULTIPLY"):
    node = nodes.new("ShaderNodeMixRGB")
    node.blend_type = operation
    node.inputs[0].default_value = factor
    links.new(first, node.inputs[1])
    links.new(second, node.inputs[2])
    return node.outputs[0]


def bump(nodes, links, source, strength, distance, previous=None):
    node = nodes.new("ShaderNodeBump")
    node.inputs["Strength"].default_value = strength
    node.inputs["Distance"].default_value = distance
    links.new(source, node.inputs["Height"])
    if previous is not None:
        links.new(previous, node.inputs["Normal"])
    return node.outputs[0]


def limestone(material, color, honed=False):
    nodes, links, bs = shader(material, color, .8)
    pos = nodes.new("ShaderNodeNewGeometry").outputs["Position"]
    per_piece = nodes.new("ShaderNodeObjectInfo").outputs["Random"]
    broad = noise(nodes, links, pos, 8.5, 4)
    bedding = noise(nodes, links, mapping(nodes, links, pos, (1.3,1.3,11)), 8, 3)
    pits = nodes.new("ShaderNodeTexVoronoi")
    links.new(pos, pits.inputs["Vector"])
    pits.inputs["Scale"].default_value = 205
    pore = ramp(nodes, links, pits.outputs["Distance"], [(.04, (.16,)*3), (.38, (1,)*3)])
    local_color = ramp(nodes, links, mix(nodes, links, broad, bedding, .62), [
        (.1, tuple(c*.68 for c in color)), (.66, tuple(c*1.10 for c in color)),
        (.33, tuple(c*.92 for c in color)),
    ])
    tone = ramp(nodes, links, per_piece, [(0, (.84,.83,.81)), (1, (1.09,)*3)])
    tint = mix(nodes, links, local_color, tone, .53 if honed else .64)
    links.new(mix(nodes, links, tint, pore, .12 if honed else .31), bs.inputs["Base Color"])
    bounds = (.51,.68) if honed else (.66,.91)
    links.new(ramp(nodes, links, bedding, [(.12, (bounds[0],)*3), (.78, (bounds[1],)*3)]),
              bs.inputs["Roughness"])
    relief = bump(nodes, links, bedding, .34 if honed else .53, .0011 if honed else .0034)
    links.new(bump(nodes, links, pore, .27 if honed else .60, .00065 if honed else .0012, relief),
              bs.inputs["Normal"])


def timber(material, color, axis):
    nodes, links, bs = shader(material, color, .43)
    pos = nodes.new("ShaderNodeTexCoord").outputs["Object"]
    scale = [[3,69,84], [69,3,84], [67,83,3]][axis]
    streaks = noise(nodes, links, mapping(nodes, links, pos, scale), 1.6, 3)
    fibers = noise(nodes, links, mapping(nodes, links, pos, [v*4.8 for v in scale]), 1.8, 2)
    bands = ramp(nodes, links, streaks, [
        (.19, tuple(v*.53 for v in color)), (.78, tuple(v*1.31 for v in color)),
        (.46, tuple(v*.94 for v in color)),
    ])
    variation = ramp(nodes, links, nodes.new("ShaderNodeObjectInfo").outputs["Random"],
                     [(.0, (.82,)*3), (1, (1.04,)*3)])
    links.new(mix(nodes, links, bands, variation, .62), bs.inputs["Base Color"])
    links.new(ramp(nodes, links, fibers, [(.1, (.35,)*3), (.85, (.56,)*3)]), bs.inputs["Roughness"])
    links.new(bump(nodes, links, fibers, .25, .00045), bs.inputs["Normal"])
    bs.inputs["Coat Weight"].default_value = .13
    bs.inputs["Coat Roughness"].default_value = .36


def mesh_object(name, vertices, faces, materials):
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    for material in materials:
        data.materials.append(material)
    return obj


def dressed_stone(name, axis, u0, u1, z0, z1, fixed, sign, rng, material):
    gap = rng.uniform(.0028, .0042)
    u0 += gap
    u1 -= gap
    z0 += gap
    z1 -= gap
    corner = min(.012, (u1-u0)*.10, (z1-z0)*.10)
    outline = [
        (u0+corner,z0), ((u0+u1)/2,z0), (u1-corner,z0),
        (u1,z0+corner), (u1,(z0+z1)/2), (u1,z1-corner),
        (u1-corner,z1), ((u0+u1)/2,z1), (u0+corner,z1),
        (u0,z1-corner), (u0,(z0+z1)/2), (u0,z0+corner),
    ]
    outline = [(u+rng.uniform(-.0021,.0021), z+rng.uniform(-.0024,.0024)) for u,z in outline]
    depth = rng.uniform(.029,.040)
    centre_u, centre_z = (u0+u1)*.5, (z0+z1)*.5
    vertices = []
    for layer in (0,1,2):
        for u,z in outline:
            d = [0,depth-.005,depth][layer]
            if layer == 2:
                u += (centre_u-u)*.021
                z += (centre_z-z)*.045
                d += rng.uniform(-.0010,.0010)
            x,y = (fixed+sign*d,u) if axis == "x" else (u,fixed+sign*d)
            vertices.append((x,y,z))
    count = len(outline)
    p = sum((Vector(v) for v in vertices[-count:]), Vector())/count
    vertices.append(p)
    faces = [tuple(reversed(range(count)))]
    for level in (0,1):
        for i in range(count):
            j = (i+1)%count
            a = level*count
            faces.append((a+i,a+j,a+count+j,a+count+i))
    faces.extend((2*count+i,2*count+(i+1)%count,3*count) for i in range(count))
    if (axis == "x" and sign < 0) or (axis == "y" and sign > 0):
        faces = [tuple(reversed(face)) for face in faces]
    return mesh_object(name, vertices, faces, [material])


def lathe(name, origin, profile, materials, sides=32):
    ox,oy,oz = origin
    vertices = [(ox+r*math.cos(i*math.tau/sides),oy+r*math.sin(i*math.tau/sides),oz+z)
                for r,z in profile for i in range(sides)]
    faces = [(j*sides+i,j*sides+(i+1)%sides,(j+1)*sides+(i+1)%sides,(j+1)*sides+i)
             for j in range(len(profile)-1) for i in range(sides)]
    obj = mesh_object(name, vertices, faces, materials)
    for poly in obj.data.polygons:
        poly.use_smooth = True
    return obj


def botany(name, origin, height, radius, habit, seed, ceramic, soil, foliage, bark, veins):
    rng = random.Random(seed)
    x,y,z = origin
    pot_h = radius*1.66
    lathe(name+" / ceramic", origin, [
        (.01,.003),(.69*radius,.003),(.73*radius,.022),
        (.88*radius,pot_h*.40),(radius,pot_h-.017),(radius,pot_h-.004),
        (.97*radius,pot_h),(.91*radius,pot_h-.006),(.90*radius,pot_h-.018),
        (.80*radius,pot_h*.2),(.01,pot_h*.15),
    ], [ceramic])
    lathe(name+" / soil", (x,y,z+pot_h-.017), [(0,0),(.906*radius,0)], [soil])

    canopy, faces, kinds = [], [], []
    stems, stem_faces, stem_kinds = [], [], []
    base = Vector((x,y,z+pot_h-.01))

    def tube(start, end, width, material_index):
        axis = end-start
        side = axis.cross(Vector((.73,.26,.45))).normalized()
        other = axis.normalized().cross(side)
        offset = len(stems)
        for k, point in enumerate((start,end)):
            radius = width*(1-.46*k)
            stems.extend(point+radius*(side*math.cos(a*math.tau/6)+other*math.sin(a*math.tau/6)) for a in range(6))
        for i in range(6):
            j = (i+1)%6
            stem_faces.append((offset+i,offset+j,offset+j+6,offset+i+6))
            stem_kinds.append(material_index)

    def blade(start, azimuth, length, width, elevation, kind):
        end_vector = Vector((math.cos(azimuth),math.sin(azimuth),elevation)).normalized()
        right = Vector((-math.sin(azimuth),math.cos(azimuth),rng.uniform(-.22,.22)))
        offset = len(canopy)
        ridge = []
        for j in range(7):
            t = j/6
            spread = width*(math.sin(math.pi*t)**.84+.018)
            curvature = length*(.44*math.sin(math.pi*t)-.19*t*t)
            middle = start+length*t*end_vector+Vector((0,0,curvature))
            ridge.append(middle)
            for k in (-1,0,1):
                canopy.append(middle+right*k*spread-Vector((0,0,abs(k)*spread*.26)))
        for j in range(6):
            for k in range(2):
                start_index = offset+j*3+k
                faces.append((start_index,start_index+3,start_index+4,start_index+1))
                kinds.append(kind)
        if length>.09:
            for a,b in zip(ridge[:4],ridge[1:5]):
                tube(a+Vector((0,0,.001)),b+Vector((0,0,.001)),.0007,1)

    if habit == "tree":
        apex = base+Vector((.064,-.025,height*.91))
        tube(base,apex,height*.012,0)
    count = {"tree":28,"trailing":9,"broad":25,"herb":23}[habit]
    for i in range(count):
        theta = i*2.399963+rng.uniform(-.32,.32)
        t = i/(count-1)
        outward = Vector((math.cos(theta),math.sin(theta),0))
        if habit == "tree":
            start = base+Vector((.064,-.025,height))*max(.30,t*.94)
            end = start+outward*height*rng.uniform(.13,.25)+Vector((0,0,height*.12))
            tube(start,end,rng.uniform(.0018,.0044),0)
            for j in range(4):
                p = (j+1)/4
                blade(start.lerp(end,p),theta+.94*(1 if j%2 else -1),height*rng.uniform(.084,.137),
                      height*rng.uniform(.028,.046),rng.uniform(-.25,.25),(i+j)%len(foliage))
        elif habit == "trailing":
            start = base+outward*radius*.73
            for j in range(6):
                end = start+outward*(.031 if j<2 else .007)+Vector((0,0,.02 if j==0 else -height/5*rng.uniform(.65,1.15)))
                tube(start,end,.0022,0)
                blade(end,theta+(-1)**j*.60,radius*rng.uniform(.71,1.17),radius*.30,-.15,(i+j)%len(foliage))
                start = end
        else:
            end = base+outward*height*(.18+.26*t)+Vector((0,0,height*(.76-.43*t)))
            tube(base,end,height*.011,0)
            blade(end,theta,height*rng.uniform(.33,.56),height*(.058 if habit=="herb" else .163),
                  rng.uniform(.08,.58),i%len(foliage))
    leaves = mesh_object(name+" / leaves",canopy,faces,foliage)
    wood = mesh_object(name+" / stems and veins",stems,stem_faces,[bark,veins])
    for obj,indices in [(leaves,kinds),(wood,stem_kinds)]:
        for poly,index in zip(obj.data.polygons,indices):
            poly.use_smooth=True
            poly.material_index=index
