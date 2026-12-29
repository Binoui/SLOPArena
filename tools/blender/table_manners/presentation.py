"""Table Manners in Unity: materials, shadows, lights and atmosphere for sloparena.stage.art-apply.

The stage carries its key: high daylight from the north window whose soft shadows fall
close under the fighters. Large enclosing or distant surfaces would shade the whole room
under that key, so they do not cast. A lighting change needs no Blender run: see
tools/blender/stagekit/presentation.py.
"""
from stagekit.presentation import CULL_BACK, CULL_OFF, LIT, NEON


def lit(asset, wind, cull):
    # Soft matte oilcloth & paper: low specular eliminates the blown white glare spot on drawings,
    # while the warm 0.54 tint keeps pale gingham crisp under the sunlit window pool.
    return {"asset": asset, "shader": LIT, "baseMap": "TableMannersAtlas.png", "baseColor": [0.54, 0.53, 0.52, 1],
            "textures": {"_DetailMap": "TableMannersDetail.png"},
            "floats": {"_DetailScale": 0.6, "_DetailStrength": 0.24, "_Wrap": 0.36, "_Specular": 0.025, "_Gloss": 16,
                       "_Emission": 0, "_Wind": wind, "_WindFrequency": 1.1, "_Cull": cull, "_ReceiveShadowsOff": 0},
            "colors": {"_ShadowTint": [0.70, 0.66, 0.84]},
            "vectors": {"_WindDirection": [0.4, 0, -1, 0]},
            "keywords": {"_RECEIVE_SHADOWS_OFF": False}}


def lamp(name, position, color, intensity, light_range):
    return {"name": name, "type": "point", "position": position, "color": color, "intensity": intensity,
            "range": light_range, "shadowStrength": 0}


PRESENTATION = {
    "stage": "table_manners",
    "folder": "Assets/Stages/table_manners/Presentation/CraftRoom",
    "model": "TableMannersCraftRoom.fbx",
    "stamp": "TableMannersCraftRoom.layout.json",
    "root": "Table Manners Craft Room",
    # Roots of the previous Cozy Interior living-room pass; the generated room replaces them.
    "supersededRoots": ["PlayableTable", "WindowTableFill", "SpawnMarkers", "WarmTableFill", "OversizedLivingRoom"],
    "textures": [
        {"file": "TableMannersAtlas.png", "srgb": True, "wrap": "clamp", "maxSize": 2048, "aniso": 8},
        {"file": "TableMannersDetail.png", "srgb": False, "wrap": "repeat", "maxSize": 512, "aniso": 8},
    ],
    "materials": [
        {"slot": "TM_Build", **lit("TableMannersBuild", 0, CULL_BACK)},
        # Curtains, bunting, balloons and the hanging blanket sway; vertex alpha is the sway weight.
        {"slot": "TM_Cloth", **lit("TableMannersCloth", 0.45, CULL_OFF)},
        # Glitter twinkle, glow stars, lamp bulbs and the toy train (StageNeon travel).
        {"slot": "TM_Glow", "asset": "TableMannersGlow", "shader": NEON, "baseMap": "TableMannersAtlas.png", "baseColor": [1, 1, 1, 1],
         "floats": {"_Base": 0.8, "_Ambient": 0.45, "_Shade": 0.4, "_Glow": 1.3, "_FogAmount": 1, "_TimeScale": 1, "_Cull": CULL_BACK},
         "vectors": {"_ShadeDirection": [-0.15, 0.8, 0.6, 0]}},
        {"slot": "TM_Sky", "asset": "TableMannersSky", "shader": NEON, "baseMap": "TableMannersAtlas.png", "baseColor": [1, 1, 1, 1],
         "floats": {"_Base": 1, "_Ambient": 0, "_Shade": 0, "_Glow": 1, "_FogAmount": 0.35, "_TimeScale": 1, "_Cull": CULL_OFF}},
    ],
    "shadows": {"cast": True, "receive": True, "objects": {
        "Room Walls": {"cast": False, "receive": True},
        "Ceiling": {"cast": False, "receive": True},
        "Garden": {"cast": False, "receive": True},
        "Garden Far": {"cast": False, "receive": False},
        "Sky": {"cast": False, "receive": False},
    }},
    "lights": [
        {"name": "Window Sun", "type": "directional", "rotation": [56, 165, 0], "color": [1, 0.93, 0.80], "intensity": 0.82,
         "shadows": "soft", "shadowStrength": 0.62},
        lamp("Window Glow", [0, 18, 56], [1, 0.92, 0.78], 1.5, 78),
        lamp("Lantern", [0, 38, 0], [1, 0.94, 0.86], 0.45, 58),
        lamp("Room Fill", [0, 30, -40], [0.84, 0.90, 1], 0.52, 95),
        lamp("Desk Lamp", [-56, 6, 9.5], [1, 0.82, 0.58], 1.8, 22),
    ],
    # Warm sunny afternoon indoors: slightly deeper cool-blue shadow fill lets the sunbeam pool pop on the table.
    "atmosphere": {"background": [0.62, 0.78, 0.96], "ambientSky": [0.72, 0.80, 0.94], "ambientGround": [0.54, 0.44, 0.36],
                   "ambientIntensity": 0.88, "fog": True, "fogColor": [0.80, 0.88, 0.97], "fogStart": 360, "fogEnd": 3400},
    "cameras": [
        {"name": "thumbnail", "position": [-18.5, 13.0, -25.5], "target": [1.0, 1.5, 6.0], "fov": 46},
        {"name": "cake-low", "position": [-9.5, 3.2, -13.5], "target": [0.0, 1.3, 0.0], "fov": 46},
        {"name": "window-sun", "position": [0.0, 5.5, -18.5], "target": [0.0, 4.0, 32.0], "fov": 48},
        {"name": "bunk-corner", "position": [-12.0, 6.0, -14.0], "target": [38.0, 4.0, 26.0], "fov": 48},
        {"name": "recovery-edge", "position": [22.0, -4.5, -16.0], "target": [10.0, -7.5, -6.0], "fov": 52},
    ],
}

# Warm afternoon sunbeams pouring through the north window onto the craft table and cake,
# while the surrounding kids' room steps back cleanly behind the fight.
ROOM = [0.79, 0.81, 0.88]
SUNBEAM = [1.0, 0.94, 0.78]
PRESENTATION["look"] = {
    "grade": {"tonemap": "neutral", "bloomThreshold": 1.0, "bloomIntensity": 0.45, "bloomScatter": 0.62, "contrast": 10, "saturation": 8,
              "filter": [1.0, 0.985, 0.955], "splitShadows": [0.46, 0.48, 0.56], "splitHighlights": [0.58, 0.53, 0.45],
              "splitBalance": 0, "vignette": 0.19, "vignetteColor": [0.10, 0.06, 0.06]},
    "farBlur": {"start": 44, "end": 145, "radius": 0.95},
    "tints": {"Room Walls": ROOM, "Room Floor": [0.84, 0.83, 0.86], "Ceiling": ROOM, "Art Corner": ROOM, "Bunk Corner": ROOM,
              "Play Corner": ROOM, "Wall Decals": ROOM, "Toy Train": [0.86, 0.86, 0.90], "Garden": [0.86, 0.90, 0.96],
              "Garden Far": [0.88, 0.91, 0.96]},
    "pools": [
        {"position": [2, 22, 16], "direction": [-0.08, -0.82, -0.56], "color": [1.0, 0.92, 0.76],
         "intensity": 300, "range": 52, "angle": 60, "innerAngle": 28},
    ],
    "shafts": [
        {"top": [-11, 23, 44], "bottom": [-5, 0.0, 1], "topRadius": 2.8, "bottomRadius": 8.5, "color": SUNBEAM, "strength": 0.17},
        {"top": [2, 25, 44], "bottom": [1, 1.5, 0], "topRadius": 3.0, "bottomRadius": 9.0, "color": SUNBEAM, "strength": 0.15},
        {"top": [14, 22, 44], "bottom": [7, 0.0, -2], "topRadius": 2.6, "bottomRadius": 8.0, "color": SUNBEAM, "strength": 0.12},
    ],
    "dust": {"count": 340, "center": [0, 7.5, 4], "size": [30, 14, 30], "color": [1.0, 0.96, 0.84, 0.56],
             "sizeMin": 0.035, "sizeMax": 0.075},
    # Window sun on one edge, the room's cool fill on the other; lampCap keeps fighters crisp in the sunbeam.
    "fighters": {"kickA": {"color": [1.0, 0.91, 0.74], "direction": [-0.12, 0.88, 0.45], "strength": 1.25},
                 "kickB": {"color": [0.68, 0.80, 1.0], "direction": [0.3, 0.3, -0.85], "strength": 0.95},
                 "kickPower": 2.6, "lift": 0.04, "lampCap": 1.05,
                 "contactShadow": 0.38, "contactShadowColor": [0.16, 0.10, 0.08]},
}
