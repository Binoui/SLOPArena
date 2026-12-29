"""Log Off in Unity: materials, shadows, lights and atmosphere for sloparena.stage.art-apply.

Distant or emissive objects neither cast nor receive shadows; the camp lights sit where
camp.py builds the fire, lantern and tent. A lighting change needs no Blender run: see
tools/blender/stagekit/presentation.py.
"""
from stagekit.presentation import CULL_BACK, CULL_OFF, LIT, NEON

import camp as CAMP

UNSHADOWED = ("Sky", "Fireflies", "Far Forest", "Camp Glow", "Canopy")


def lit(asset, base_map, detail_strength, wrap, wind, cull, specular=0.0, gloss=20):
    return {"asset": asset, "shader": LIT, "baseMap": base_map, "baseColor": [1, 1, 1, 1],
            "textures": {"_DetailMap": "LogOffDetail.png"},
            "floats": {"_DetailScale": 0.45, "_DetailStrength": detail_strength, "_Wrap": wrap, "_Specular": specular,
                       "_Gloss": gloss, "_Emission": 0, "_Wind": wind, "_WindFrequency": 1.3, "_Cull": cull, "_ReceiveShadowsOff": 0},
            "colors": {"_ShadowTint": [0.56, 0.50, 0.76]},
            "keywords": {"_RECEIVE_SHADOWS_OFF": False}}


PRESENTATION = {
    "stage": "log_off",
    "folder": "Assets/Stages/log_off/Presentation/Campsite",
    "model": "LogOffCampsite.fbx",
    "stamp": "LogOffCampsite.layout.json",
    "root": "Log Off Campsite",
    # Roots of the previous woodland pass (vendor trees, hideout); the campsite replaces them.
    "supersededRoots": ["ApprovedStump", "WoodlandWorld", "WarmAfternoonSun"],
    "textures": [
        {"file": "LogOffStumpTop.png", "srgb": True, "wrap": "clamp", "maxSize": 2048, "aniso": 8},
        {"file": "LogOffAtlas.png", "srgb": True, "wrap": "clamp", "maxSize": 2048, "aniso": 8},
        {"file": "LogOffDetail.png", "srgb": False, "wrap": "repeat", "maxSize": 512, "aniso": 8},
    ],
    "materials": [
        {"slot": "LO_Wood", **lit("LogOffWood", "LogOffAtlas.png", 0.34, 0.35, 0, CULL_BACK, specular=0.05, gloss=18)},
        {"slot": "LO_Stump", **lit("LogOffStumpTop", "LogOffStumpTop.png", 0.22, 0.42, 0, CULL_BACK, specular=0.09, gloss=24)},
        {"slot": "LO_Foliage", **lit("LogOffFoliage", "LogOffAtlas.png", 0.1, 0.5, 0.8, CULL_OFF)},
        {"slot": "LO_Cloth", **lit("LogOffCloth", "LogOffAtlas.png", 0.12, 0.5, 0.35, CULL_OFF)},
        # Glow stays modest so fire and fireflies keep their hue under the match's bloom.
        {"slot": "LO_Glow", "asset": "LogOffGlow", "shader": NEON, "baseMap": "LogOffAtlas.png", "baseColor": [1, 1, 1, 1],
         "floats": {"_Base": 0.6, "_Ambient": 0.4, "_Shade": 0.2, "_Glow": 1.65, "_FogAmount": 0.6, "_TimeScale": 1, "_Cull": CULL_BACK},
         "vectors": {"_ShadeDirection": [-0.35, 0.8, -0.2, 0]}},
        {"slot": "LO_Sky", "asset": "LogOffSky", "shader": NEON, "baseMap": "LogOffAtlas.png", "baseColor": [1, 1, 1, 1],
         "floats": {"_Base": 1, "_Ambient": 0, "_Shade": 0, "_Glow": 1.25, "_FogAmount": 0, "_TimeScale": 1, "_Cull": CULL_OFF}},
    ],
    "shadows": {"cast": True, "receive": True,
                "objects": {name: {"cast": False, "receive": False} for name in UNSHADOWED}},
    "lights": [
        # Low warm sun from the west-south-west, balanced so the canopy spotlight & campfire pools shine.
        {"name": "Sunset Sun", "type": "directional", "sun": {"azimuth": 252, "elevation": 22}, "color": [1, 0.70, 0.44],
         "intensity": 1.05, "shadows": "soft", "shadowStrength": 0.62},
        {"name": "Campfire", "type": "point", "position": list(CAMP.LIGHTS["campfire"]), "color": [1, 0.55, 0.20], "intensity": 7.5, "range": 195},
        {"name": "Lantern", "type": "point", "position": list(CAMP.LIGHTS["lantern"]), "color": [1, 0.8, 0.45], "intensity": 3.5, "range": 75},
        {"name": "Tent Glow", "type": "point", "position": list(CAMP.LIGHTS["tent"]), "color": [1, 0.65, 0.35], "intensity": 2.4, "range": 60},
        # Keeps the fight surface warm and readable while the sun grazes it.
        {"name": "Stump Fill", "type": "point", "position": [0, 26, -4], "color": [1, 0.86, 0.72], "intensity": 0.65, "range": 50},
    ],
    # Dusk under the canopy: lavender sky light, warm earth bounce, rosy haze in the far trunks.
    "atmosphere": {"background": [0.60, 0.48, 0.56], "ambientSky": [0.46, 0.41, 0.60], "ambientGround": [0.20, 0.14, 0.10],
                   "ambientIntensity": 1, "fog": True, "fogColor": [0.64, 0.46, 0.48], "fogStart": 75, "fogEnd": 660},
    "cameras": [
        {"name": "thumbnail", "position": [-4.0, 17.5, -26.5], "target": [0.0, -2.0, 8.0], "fov": 44},
        {"name": "split-low", "position": [0.0, 3.4, -15.5], "target": [0.0, 0.6, 8.0], "fov": 46},
        {"name": "shelf-east", "position": [24.0, 4.5, -14.0], "target": [11.0, -1.5, 0.0], "fov": 48},
        {"name": "camp-view", "position": [6.0, 5.0, -17.0], "target": [-8.0, -4.0, 80.0], "fov": 48},
        {"name": "recovery-bark", "position": [-24.0, -5.0, -12.0], "target": [-10.0, -8.5, 0.0], "fov": 52},
    ],
}

# Golden-hour sunbeams piercing the canopy + warm campfire spill + drifting sunset pollen/embers.
FOREST = [0.68, 0.64, 0.72]
SUN_GOLD = [1.0, 0.78, 0.46]
PRESENTATION["look"] = {
    "grade": {"tonemap": "neutral", "bloomThreshold": 0.88, "bloomIntensity": 1.05, "bloomScatter": 0.68, "contrast": 12,
              "saturation": 8, "splitShadows": [0.45, 0.41, 0.59], "splitHighlights": [0.63, 0.52, 0.41], "splitBalance": 0,
              "vignette": 0.26, "vignetteColor": [0.05, 0.03, 0.05]},
    "farBlur": {"start": 54, "end": 215, "radius": 1.05},
    "tints": {"Far Forest": FOREST, "Trees": FOREST, "Canopy": FOREST, "Forest Floor": [0.76, 0.72, 0.76], "Undergrowth": FOREST,
              "Camp": [0.90, 0.86, 0.86], "Sky": [0.96, 0.92, 0.94]},
    "pools": [
        {"position": [-10, 21, -4], "direction": [0.40, -0.90, 0.16], "color": [1.0, 0.78, 0.46],
         "intensity": 330, "range": 52, "angle": 62, "innerAngle": 30},
        {"position": [5, 10, 21], "direction": [-0.20, -0.46, -0.86], "color": [1.0, 0.56, 0.22],
         "intensity": 195, "range": 44, "angle": 66, "innerAngle": 30},
    ],
    "shafts": [
        {"top": [-24, 28, -9], "bottom": [-3, 0.0, -1], "topRadius": 1.8, "bottomRadius": 7.5, "color": SUN_GOLD, "strength": 0.12},
        {"top": [-20, 26, 2], "bottom": [3, 0.0, 4], "topRadius": 1.6, "bottomRadius": 7.0, "color": SUN_GOLD, "strength": 0.10},
        {"top": [-16, 24, -14], "bottom": [2, 0.0, -7], "topRadius": 1.4, "bottomRadius": 6.5, "color": SUN_GOLD, "strength": 0.08},
    ],
    "dust": {"count": 360, "center": [0, 6.5, 4], "size": [34, 14, 34], "color": [1.0, 0.82, 0.48, 0.62],
             "sizeMin": 0.035, "sizeMax": 0.08},
    # The low sun on one edge, the violet sky on the other; lampCap keeps fighters crisp under the canopy spot.
    "fighters": {"kickA": {"color": [1.0, 0.66, 0.38], "direction": [-0.88, 0.37, -0.29], "strength": 1.5},
                 "kickB": {"color": [0.58, 0.56, 1.0], "direction": [0.85, 0.35, 0.3], "strength": 1.15},
                 "kickPower": 2.6, "lift": 0.05, "lampCap": 1.10,
                 "contactShadow": 0.42, "contactShadowColor": [0.12, 0.07, 0.06]},
}
