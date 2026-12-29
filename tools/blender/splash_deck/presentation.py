"""Splash Deck in Unity: materials, shadows, lights and atmosphere for sloparena.stage.art-apply.

Sky, distant or emissive objects neither cast nor receive shadows; the sea only receives.
The sun shines from bay.py's sun disc. A lighting or look change needs no Blender run: see
tools/blender/stagekit/presentation.py.
"""
from stagekit.presentation import CULL_BACK, CULL_OFF, LIT, NEON, WATER

import bay as BAY

UNSHADOWED = ("Sky", "Clouds", "Gulls", "Far Islands", "Lighthouse Lamp")

# Everything around the boat: a touch paler than the deck, so the fight reads first.
SHORE = ("Hills", "Clouds", "Far Islands", "Trees", "Rocks", "Sailboats", "Harbour Boats", "Village", "Awnings", "Quay",
         "Breakwater", "Laundry", "Church", "Lighthouse*", "Beach", "Market", "Chapel", "Gulls")
SHORE_TINT = [0.90, 0.92, 0.96]


def lit(asset, base_map, tint, detail_strength, detail_scale, wrap, specular, wind, wind_frequency, cull):
    return {"asset": asset, "shader": LIT, "baseMap": base_map, "baseColor": [tint, tint, tint, 1],
            "textures": {"_DetailMap": "SplashDeckDetail.png"},
            "floats": {"_DetailScale": detail_scale, "_DetailStrength": detail_strength, "_Wrap": wrap, "_Specular": specular,
                       "_Gloss": 28, "_Emission": 0, "_Wind": wind, "_WindFrequency": wind_frequency, "_Cull": cull,
                       "_ReceiveShadowsOff": 0},
            "colors": {"_ShadowTint": [0.66, 0.72, 0.86]},
            "vectors": {"_WindDirection": [-1, 0, 0.3, 0]},  # the sea breeze blows ashore, westwards
            "keywords": {"_RECEIVE_SHADOWS_OFF": False}}


def neon(asset, base_level, ambient, shade, glow, fog, cull):
    return {"asset": asset, "shader": NEON, "baseMap": "SplashDeckAtlas.png", "baseColor": [1, 1, 1, 1],
            "floats": {"_Base": base_level, "_Ambient": ambient, "_Shade": shade, "_Glow": glow, "_FogAmount": fog,
                       "_TimeScale": 1, "_Cull": cull},
            "vectors": {"_ShadeDirection": [0.6, 0.75, -0.25, 0]}}


PRESENTATION = {
    "stage": "splash_deck",
    "folder": "Assets/Stages/splash_deck/Presentation/Harbour",
    "model": "SplashDeckHarbour.fbx",
    "stamp": "SplashDeckHarbour.layout.json",
    "root": "Splash Deck Harbour",
    # Roots of the previous moored-barge pass (vendor tropical port, trims, preview boardwalk).
    "supersededRoots": ["Playable Geometry", "North Trim", "South Trim", "East Trim", "West Trim", "Spawn Points",
                        "Distant tropical port", "Boardwalk Surface (preview)", "Authoritative recovery hull presentation",
                        "Barge warm deck fill"],
    # The previous pass kept a light on the prefab root itself.
    "removeRootLights": True,
    "textures": [
        {"file": "SplashDeckDeck.png", "srgb": True, "wrap": "clamp", "maxSize": 2048, "aniso": 8},
        {"file": "SplashDeckHull.png", "srgb": True, "wrap": "clamp", "maxSize": 8192, "aniso": 8},
        {"file": "SplashDeckAtlas.png", "srgb": True, "wrap": "clamp", "maxSize": 2048, "aniso": 8},
        {"file": "SplashDeckDetail.png", "srgb": False, "wrap": "repeat", "maxSize": 512, "aniso": 8},
        {"file": "SplashDeckRipples.png", "srgb": False, "wrap": "repeat", "maxSize": 512, "aniso": 8},
    ],
    "materials": [
        {"slot": "SD_Deck", **lit("SplashDeckDeck", "SplashDeckDeck.png", 0.88, 0.16, 0.45, 0.3, 0.12, 0, 1, CULL_BACK)},
        {"slot": "SD_Hull", **lit("SplashDeckHull", "SplashDeckHull.png", 0.9, 0.2, 0.45, 0.35, 0.25, 0, 1, CULL_BACK)},
        {"slot": "SD_Wood", **lit("SplashDeckWood", "SplashDeckAtlas.png", 0.9, 0.25, 0.45, 0.35, 0.1, 0, 1, CULL_BACK)},
        {"slot": "SD_Land", **lit("SplashDeckLand", "SplashDeckAtlas.png", 0.82, 0.4, 0.25, 0.35, 0, 0, 1, CULL_BACK)},
        {"slot": "SD_Foliage", **lit("SplashDeckFoliage", "SplashDeckAtlas.png", 0.85, 0.1, 0.45, 0.5, 0, 0.3, 1.1, CULL_OFF)},
        {"slot": "SD_Cloth", **lit("SplashDeckCloth", "SplashDeckAtlas.png", 0.9, 0.05, 0.45, 0.5, 0, 0.22, 1.7, CULL_OFF)},
        {"slot": "SD_Water", "asset": "SplashDeckWater", "shader": WATER, "baseColor": [1, 1, 1, 1],
         "textures": {"_RippleMap": "SplashDeckRipples.png"},
         "colors": {"_SkyColor": [0.40, 0.62, 0.90], "_HorizonColor": [0.80, 0.88, 0.94]}},
        # Gulls and the lighthouse lamp: softly shaded, lightly glowing where vertex alpha marks it.
        {"slot": "SD_Glow", **neon("SplashDeckGlow", 0.85, 0.55, 0.35, 1.2, 1, CULL_OFF)},
        {"slot": "SD_Sky", **neon("SplashDeckSky", 1, 0, 0, 1.4, 0, CULL_OFF)},
    ],
    "shadows": {"cast": True, "receive": True, "objects": {
        **{name: {"cast": False, "receive": False} for name in UNSHADOWED},
        "Sea": {"cast": False, "receive": True},
    }},
    "lights": [
        # Late-morning sun from the east-south-east, on the bearing of the sky's sun disc.
        # Slightly moderated so the StageLook deck spotlight gives warm golden hierarchy without clipping.
        {"name": "Morning Sun", "type": "directional", "sun": {"azimuth": BAY.SUN_AZIMUTH, "elevation": BAY.SUN_ELEVATION},
         "color": [1, 0.95, 0.85], "intensity": 1.12, "shadows": "soft", "shadowStrength": 0.72},
        # Soft sky bounce over the deck keeps the shaded side of fighters readable.
        {"name": "Deck Sky Fill", "type": "point", "position": [2.5, 24, -6], "color": [0.80, 0.90, 1], "intensity": 0.48, "range": 60},
    ],
    # Clear Mediterranean morning: blue sky light, warm deck bounce, airy coastal mist separating the shore.
    "atmosphere": {"background": [0.60, 0.78, 0.94], "ambientSky": [0.68, 0.79, 0.95], "ambientGround": [0.54, 0.47, 0.38],
                   "ambientIntensity": 1, "fog": True, "fogColor": [0.81, 0.88, 0.93], "fogStart": 135, "fogEnd": 1350},
    # Sunlit Mediterranean morning: golden sun pool on the teak deck, subtle sunbeam shafts and sea-breeze
    # motes, while the village and hills recede into softer coastal mist.
    "look": {
        "grade": {"tonemap": "neutral", "bloomThreshold": 1.02, "bloomIntensity": 0.38, "bloomScatter": 0.62, "contrast": 10, "saturation": 8,
                  "filter": [1.0, 0.985, 0.955], "splitShadows": [0.45, 0.50, 0.57], "splitHighlights": [0.58, 0.53, 0.45],
                  "splitBalance": 0, "vignette": 0.16, "vignetteColor": [0.04, 0.06, 0.11]},
        "farBlur": {"start": 66, "end": 230, "radius": 0.9},
        "tints": {name: [0.86, 0.89, 0.95] for name in SHORE},
        "pools": [
            {"position": [8, 22, -4], "direction": [-0.25, -0.94, 0.22], "color": [1.0, 0.94, 0.80],
             "intensity": 250, "range": 54, "angle": 66, "innerAngle": 34},
        ],
        "shafts": [
            {"top": [24, 24, -10], "bottom": [4, 0.0, 1.0], "topRadius": 2.0, "bottomRadius": 9.0, "color": [1.0, 0.96, 0.84], "strength": 0.085},
            {"top": [16, 24, -14], "bottom": [-6, 0.0, 0.0], "topRadius": 1.8, "bottomRadius": 8.0, "color": [1.0, 0.96, 0.84], "strength": 0.065},
        ],
        "dust": {"count": 220, "center": [2, 5.5, 0], "size": [36, 10, 22], "color": [1.0, 0.98, 0.90, 0.42],
                 "sizeMin": 0.03, "sizeMax": 0.06},
        "fighters": {"kickA": {"color": [1.0, 0.92, 0.76], "direction": [0.75, 0.59, -0.3], "strength": 1.25},
                     "kickB": {"color": [0.60, 0.80, 1.0], "direction": [-0.7, 0.3, 0.4], "strength": 0.95},
                     "kickPower": 2.6, "lift": 0.04, "lampCap": 1.05,
                     "contactShadow": 0.34, "contactShadowColor": [0.09, 0.12, 0.22]},
    },
    "cameras": [
        {"name": "thumbnail", "position": [24, 11.8, -34], "target": [-4.0, 0.6, 5.0], "fov": 45},
        {"name": "deck-low", "position": [-4.0, 2.8, -16.5], "target": [3.0, 1.2, 2.0], "fov": 46},
        {"name": "bow-hero", "position": [29, 7.5, -16], "target": [2.0, -1.5, 2.0], "fov": 46},
        {"name": "recovery-port", "position": [6, -2.5, 25], "target": [2.0, -6.0, 8.0], "fov": 52},
        {"name": "village-view", "position": [16, 8.0, -12], "target": [-80, 12, 10], "fov": 46},
    ],
}
