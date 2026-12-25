import bpy
from math import radians, sin, cos

for i in range(24):
    кут = radians(15 * i)
    bpy.ops.mesh.primitive_cube_add(
        location=(3 * cos(кут), 3 * sin(кут), 0.3 * i),
        rotation=(0, 0, кут),
        scale=(1, 0.35, 0.1))
