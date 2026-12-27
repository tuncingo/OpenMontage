#!/usr/bin/env python3
"""Aynı sahne (geometri.py çıktısı) Blender modülüyle. Kullanım:
  <bpy kurulu python> tools/3d/render_cycles.py <klasör> <çıktı> <kare,kare,...> [CYCLES|EEVEE] [örnek] [genişlik]"""
import json
import sys
import time

import bpy
import numpy as np
from mathutils import Matrix, Vector

dizin, cikti, kareler = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(",")]
motor = sys.argv[4] if len(sys.argv) > 4 else "CYCLES"
ornek = int(sys.argv[5]) if len(sys.argv) > 5 else 16
gen = int(sys.argv[6]) if len(sys.argv) > 6 else 1920
t0 = time.time()
S = json.load(open(f"{dizin}/sahne.json"))
d = np.fromfile(f"{dizin}/mesh.bin", "<f4").reshape(-1, 7)
n = len(d)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
me = bpy.data.meshes.new("bennu")
me.vertices.add(n)
me.vertices.foreach_set("co", d[:, :3].ravel())
me.loops.add(n)
me.loops.foreach_set("vertex_index", np.arange(n, dtype=np.int32))
me.polygons.add(n // 3)
me.polygons.foreach_set("loop_start", np.arange(0, n, 3, dtype=np.int32))
me.update(calc_edges=True)
renk = me.attributes.new("renk", "FLOAT_COLOR", "POINT")
c = d[:, 6:7]
renk.data.foreach_set("color", np.concatenate([c * 1.04, c * 0.98, c * 0.90, np.ones_like(c)], 1).ravel())
me.shade_smooth()
me.normals_split_custom_set_from_vertices(d[:, 3:6])
ob = bpy.data.objects.new("bennu", me)
sc.collection.objects.link(ob)

mat = bpy.data.materials.new("m")
mat.use_nodes = True
nt = mat.node_tree
bsdf = nt.nodes["Principled BSDF"]
bsdf.inputs["Roughness"].default_value = 0.95
at = nt.nodes.new("ShaderNodeAttribute")
at.attribute_name = "renk"
koord = nt.nodes.new("ShaderNodeTexCoord")
gur = nt.nodes.new("ShaderNodeTexNoise")
gur.inputs["Scale"].default_value = 90
gur.inputs["Detail"].default_value = 4
nt.links.new(koord.outputs["Object"], gur.inputs["Vector"])
ara = nt.nodes.new("ShaderNodeMapRange")
ara.inputs["From Min"].default_value, ara.inputs["From Max"].default_value = 0.3, 0.7
ara.inputs["To Min"].default_value, ara.inputs["To Max"].default_value = 0.35, 1.65
nt.links.new(gur.outputs["Fac"], ara.inputs["Value"])
carp = nt.nodes.new("ShaderNodeVectorMath")
carp.operation = "SCALE"
nt.links.new(at.outputs["Color"], carp.inputs[0])
nt.links.new(ara.outputs["Result"], carp.inputs["Scale"])
nt.links.new(carp.outputs[0], bsdf.inputs["Base Color"])
kab = nt.nodes.new("ShaderNodeBump")
kab.inputs["Strength"].default_value = 0.7
kab.inputs["Distance"].default_value = 0.01
nt.links.new(gur.outputs["Fac"], kab.inputs["Height"])
nt.links.new(kab.outputs["Normal"], bsdf.inputs["Normal"])
me.materials.append(mat)

gunes = bpy.data.lights.new("gunes", "SUN")
gunes.energy, gunes.color, gunes.angle = 5.4, (1.0, 0.91, 0.76), 0.009
go = bpy.data.objects.new("gunes", gunes)
go.rotation_euler = Vector(S["gunes"]).to_track_quat("Z", "Y").to_euler()
sc.collection.objects.link(go)

# dünya: kameraya yıldızlar, yüzeye çok zayıf dolgu
w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
nt = w.node_tree
yon = nt.nodes.new("ShaderNodeTexCoord")
vor = nt.nodes.new("ShaderNodeTexVoronoi")
vor.inputs["Scale"].default_value = 220
nt.links.new(yon.outputs["Generated"], vor.inputs["Vector"])
yildiz = nt.nodes.new("ShaderNodeMapRange")
yildiz.inputs["From Min"].default_value, yildiz.inputs["From Max"].default_value = 0.0, 0.09
yildiz.inputs["To Min"].default_value, yildiz.inputs["To Max"].default_value = 1.2, 0.0
nt.links.new(vor.outputs["Distance"], yildiz.inputs["Value"])
yol = nt.nodes.new("ShaderNodeLightPath")
sec = nt.nodes.new("ShaderNodeMix")
sec.data_type = "FLOAT"
nt.links.new(yol.outputs["Is Camera Ray"], sec.inputs["Factor"])
sec.inputs["A"].default_value = 0.02
nt.links.new(yildiz.outputs["Result"], sec.inputs["B"])
nt.links.new(sec.outputs["Result"], nt.nodes["Background"].inputs["Strength"])
nt.nodes["Background"].inputs["Color"].default_value = (0.8, 0.85, 1.0, 1)

kam = bpy.data.cameras.new("k")
kam.sensor_fit, kam.angle_y, kam.clip_start = "VERTICAL", np.radians(S["fov_dikey"]), 0.01
ko = bpy.data.objects.new("k", kam)
sc.collection.objects.link(ko)
sc.camera = ko
sc.render.engine = "CYCLES" if motor == "CYCLES" else "BLENDER_EEVEE"
if motor == "CYCLES":
    sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces = ornek, True, 3
    sc.cycles.use_adaptive_sampling = True
    sc.render.use_persistent_data = True
sc.render.resolution_x, sc.render.resolution_y = gen, gen * 9 // 16
sc.render.image_settings.file_format = "JPEG"
sc.render.image_settings.quality = 95
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.view_settings.exposure = 0.35
print("kurulum sn", round(time.time() - t0, 1), flush=True)

for i in kareler:
    k = S["kareler"][i]
    p, h, u = Vector(k["kam"]), Vector(k["hedef"]), Vector(k["yukari"])
    ileri = (h - p).normalized()
    sag = ileri.cross(u).normalized()
    yuk = sag.cross(ileri)
    m = Matrix((sag, yuk, -ileri)).transposed().to_4x4()
    m.translation = p
    ko.matrix_world = m
    sc.render.filepath = f"{cikti}/c_{i:04d}.jpg"
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print("kare", i, "sn", round(time.time() - t, 1), flush=True)
