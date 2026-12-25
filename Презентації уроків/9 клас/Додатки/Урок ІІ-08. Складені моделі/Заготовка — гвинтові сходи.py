import bpy
from math import radians, sin, cos

for i in range(___):
    кут = radians(15 * i)
    bpy.ops.mesh.primitive_cube_add(
        location=(3 * cos(кут), 3 * sin(кут), ___),
        rotation=(0, 0, кут),
        scale=(1, 0.35, 0.1))
