"""The giant hamster: on the desk behind the left bin, peeking in (background only).

Every face stays north of z 35.4, outside the camera's reach above the KO line; build.py
checks the actual faces.
"""
from __future__ import annotations
import math
from stagekit import geo
import palette as P
from room import DESK_TOP, GLOW

# Its own shaded material: URP lights a renderer with at most two extra lights on High, so the
# lamp-side shading is carried by StageNeon's directional shade instead of a face light.
TOON = 'HH_Toon'

X, Z = -22.0, 49.5     # stands here, facing -Z towards the bins
K = 1.3                # giant: 1.3x the first pass, scaled about its feet


def _ell(m, dx, y, dz, radii, color, rings=12, segments=22, mat=TOON, lamp_shade=True):
    # Subtle warm lamp-side rim on -X/-Z and cool night shadow on +X/+Z so the giant hamster sits inside the lamp pool.
    def shade(r, s):
        if not lamp_shade:
            return color
        phi = math.pi * (r + 0.5) / rings
        theta = 2.0 * math.pi * s / segments
        nx = math.sin(phi) * math.cos(theta)
        ny = math.cos(phi)
        nz = math.sin(phi) * math.sin(theta)
        # Lamp is to the hamster's left/front-up (-0.65, 0.35, -0.65)
        k = max(-1.0, min(1.0, nx * -0.60 + ny * 0.35 + nz * -0.65))
        warm = (min(1.0, color[0] * 1.08), min(1.0, color[1] * 1.03), color[2] * 0.94)
        cool = (color[0] * 0.80, color[1] * 0.84, min(1.0, color[2] * 0.96))
        return geo.mix(cool, warm, 0.5 + 0.5 * k)
    geo.ellipsoid(m, (X + K * dx, DESK_TOP + K * (y - DESK_TOP), Z + K * dz), tuple(K * r for r in radii),
                  color, mat, rings=rings, segments=segments, color_fn=shade if lamp_shade else None)


def build(b):
    m = b.group('Hamster', 'background', TOON)
    glow = b.group('Hamster Glints', 'background', GLOW)
    _ell(m, 0, DESK_TOP + 10.5, 2.0, (9.0, 11.0, 7.5), P.FUR, rings=14, segments=26)        # body
    _ell(m, 0, DESK_TOP + 9.5, -2.5, (7.0, 9.0, 4.0), P.FUR_WHITE, rings=12, segments=22)   # belly
    for side in (-1, 1):
        _ell(m, side * 5.0, DESK_TOP + 1.2, -1.0, (2.6, 1.4, 3.4), P.PAW, rings=8, segments=14)                 # feet
        _ell(m, side * 3.8, DESK_TOP + 16.5, -5.5, (2.1, 1.7, 2.2), P.PAW, rings=10, segments=16)               # raised paws
    _ell(m, 0, DESK_TOP + 23.5, -2.0, (7.2, 6.2, 6.6), P.FUR, rings=14, segments=26)        # head
    # Soft darker crown tuft on top of the head
    _ell(m, 0, DESK_TOP + 29.3, -2.2, (2.2, 0.9, 1.8), geo.scale(P.FUR, 0.92), rings=6, segments=12)
    for side in (-1, 1):
        _ell(m, side * 4.4, DESK_TOP + 21.6, -6.2, (3.1, 2.6, 2.2), P.FUR_WHITE, rings=11, segments=20)         # cheeks
        # Rosy blush ovals on outer cheeks
        _ell(m, side * 5.6, DESK_TOP + 21.8, -7.2, (1.1, 0.65, 0.45), P.EAR_PINK, rings=6, segments=12, lamp_shade=False)
        _ell(m, side * 5.2, DESK_TOP + 29.6, -1.5, (2.4, 2.8, 1.2), P.FUR, rings=9, segments=16)                # ears
        _ell(m, side * 5.2, DESK_TOP + 29.6, -2.5, (1.6, 2.0, 0.55), P.EAR_PINK, rings=8, segments=14)
        _ell(m, side * 3.0, DESK_TOP + 25.2, -7.0, (1.85, 1.95, 1.05), P.EYE, rings=10, segments=18, lamp_shade=False) # eyes
        # Whiskers: crisp thin bars fanning out from the cheeks.
        for k, dy in enumerate((-0.6, 0.2, 1.0)):
            a = (X + K * side * 5.5, DESK_TOP + K * (21.8 + dy * 0.6), Z - K * 8.0)
            c = (X + K * side * 13.0, DESK_TOP + K * (21.8 + dy * 1.8), Z - K * (7.0 + k * 0.4))
            geo.cylinder_between(m, a, c, 0.08, 6, P.WHISKER, TOON, caps=False)
    _ell(m, 0, DESK_TOP + 22.9, -8.4, (0.95, 0.72, 0.62), P.NOSE, rings=7, segments=14)
    _ell(m, 0, DESK_TOP + 21.3, -8.0, (1.65, 0.62, 0.52), P.FUR_WHITE, rings=7, segments=14)  # muzzle
    with geo.state(glow, alpha=1.0):
        for side in (-1, 1):
            # Primary + secondary glossy lamp glints in the eyes.
            _ell(glow, side * 3.0 - 0.5, DESK_TOP + 25.95, -7.95, (0.58, 0.58, 0.18), P.GLINT, rings=6, segments=12, mat=GLOW, lamp_shade=False)
            _ell(glow, side * 3.0 + 0.55, DESK_TOP + 24.45, -7.92, (0.24, 0.24, 0.12), P.GLINT, rings=4, segments=8, mat=GLOW, lamp_shade=False)
