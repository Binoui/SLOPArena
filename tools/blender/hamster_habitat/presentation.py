"""Night bedroom presentation (concept C): the desk lamp left on is the key, moonlight and a deep
blue ambient fill the room. Glass tubes and wheel; glow stars, moon and bulb in StageNeon."""
from stagekit.presentation import CULL_BACK, CULL_OFF, LIT, NEON
import room

GLASS = 'SLOPArena/StageGlass'
# Glass casts no shadow; its hoops do, which keeps the tubes readable on the floors below.
SHADOWED = ('Desk Bin Shavings', 'Shelf Bin Shavings', 'Bins', 'House', 'Food Bowl', 'Wheel Deck', 'Wheel Rims',
            'Wheel Post', 'TP Roll', 'Junction Step', 'Low Tube Frame', 'High Tube Frame', 'Hamster')


def lit(asset, texture, wrap=.35, detail_strength=.24, detail_scale=.45, specular=.14, gloss=26):
    return {'asset':asset,'shader':LIT,'baseMap':texture,'baseColor':[1,1,1,1],
            'textures':{'_DetailMap':'HamsterHabitatDetail.png'},
            'floats':{'_DetailScale':detail_scale,'_DetailStrength':detail_strength,'_Wrap':wrap,'_Specular':specular,
                      '_Gloss':gloss,'_Emission':0,'_Wind':0,'_Cull':CULL_OFF,'_ReceiveShadowsOff':0},
            'colors':{'_ShadowTint':[.40,.46,.76]},'keywords':{'_RECEIVE_SHADOWS_OFF':False}}


CAMERAS = [
    # Over the gap from the south, looking north at both glowing bins, house, glass tubes and hamster.
    {'name':'thumbnail','position':[7.5,14.0,-45.5],'target':[-4.0,2.4,8.0],'fov':48},
    {'name':'gap-south','position':[0,5,-39],'target':[0,0,4],'fov':55},
    {'name':'gap-north','position':[0,7,39],'target':[0,0,0],'fov':55},
    {'name':'hamster','position':[-16,6,-22],'target':[-22,6,40],'fov':45},
    {'name':'room-east','position':[20,6,-40],'target':[45,-15,60],'fov':60},
    {'name':'drop','position':[0,-6,-30],'target':[0,-40,5],'fov':55},
    {'name':'west','position':[-6,8,2],'target':[-120,-25,-5],'fov':60},
    {'name':'south','position':[-12,8,4],'target':[-20,-20,-150],'fov':60},
]

PRESENTATION = {
    'stage':'hamster_habitat','folder':'Assets/Stages/hamster_habitat/Presentation/Bedroom',
    'model':'HamsterHabitatArena.fbx','stamp':'HamsterHabitatArena.layout.json',
    'root':'Hamster Habitat Night','supersededRoots':['Hamster Habitat Blockout'],
    'textures':[{'file':'HamsterHabitatWhite.png','srgb':True,'wrap':'clamp','maxSize':32,'aniso':1},
                {'file':'HamsterHabitatShavings.png','srgb':True,'wrap':'repeat','maxSize':1024,'aniso':8},
                {'file':'HamsterHabitatDetail.png','srgb':False,'wrap':'repeat','maxSize':512,'aniso':8},
                {'file':'HamsterHabitatPosters.png','srgb':True,'wrap':'clamp','maxSize':2048,'aniso':8}],
    'materials':[
        {'slot':'HH_Lit',**lit('HamsterHabitatLit','HamsterHabitatWhite.png',detail_strength=.24,specular=.14,gloss=26)},
        {'slot':'HH_Shavings',**lit('HamsterHabitatShavings','HamsterHabitatShavings.png',wrap=.28,detail_strength=.18,detail_scale=.6,specular=.06,gloss=16)},
        {'slot':'HH_Posters',**lit('HamsterHabitatPosters','HamsterHabitatPosters.png',detail_strength=.10,specular=.04)},
        {'slot':'HH_Glass','asset':'HamsterHabitatGlass','shader':GLASS,'baseMap':'HamsterHabitatWhite.png',
         'baseColor':[.90,.96,1,.11],'floats':{'_Rim':.56,'_RimPower':2.3,'_Specular':.95,'_Gloss':72,'_Cull':CULL_BACK}},
        {'slot':'HH_Glow','asset':'HamsterHabitatGlow','shader':NEON,'baseMap':'HamsterHabitatWhite.png',
         'baseColor':[1,1,1,1],'floats':{'_Base':.9,'_Ambient':.2,'_Shade':0,'_Glow':2.2,'_FogAmount':.2,
                                          '_TimeScale':0,'_Cull':CULL_OFF},
         'vectors':{'_ShadeDirection':[.3,.8,.4,0]}},
        # The hamster: lit from the lamp side in front of it, readable at every quality level.
        {'slot':'HH_Toon','asset':'HamsterHabitatToon','shader':NEON,'baseMap':'HamsterHabitatWhite.png',
         'baseColor':[1,1,1,1],'floats':{'_Base':.55,'_Ambient':.45,'_Shade':.52,'_Glow':0,'_FogAmount':.2,
                                          '_TimeScale':0,'_Cull':CULL_OFF},
         'vectors':{'_ShadeDirection':[-.35,.55,-.75,0]}},
    ],
    'shadows':{'cast':False,'receive':False,'objects':{n:{'cast':True,'receive':True} for n in SHADOWED}},
    'lights':[
        # Key kept moderated so the desk lamp's StageLook pools sculpt both cages like Slop Pit's ring lamp.
        {'name':'Lamp Key','type':'directional','rotation':[62,150,0],'color':[1,.78,.52],
         'intensity':.58,'shadows':'soft','shadowStrength':.68},
        {'name':'Lamp Bulb','type':'point','position':list(room.LAMP_HEAD),'color':[1,.74,.45],
         'intensity':8.5,'range':98},
        {'name':'Moonlight','type':'directional','rotation':[28,200,0],'color':[.58,.68,1],'intensity':.34},
    ],
    'atmosphere':{'background':[.025,.032,.075],'ambientSky':[.38,.43,.68],'ambientGround':[.08,.07,.12],
                  'ambientIntensity':1,'fog':True,'fogColor':[.035,.045,.115],'fogStart':55,'fogEnd':280},
    'cameras':CAMERAS,
}

# The stage's look: warm desk lamp pools + cone shafts + drifting bedroom dust over both cages,
# while the moonlit bedroom steps back into deep blue.
BEDROOM = [0.74, 0.75, 0.84]
LAMP_GOLD = [1.0, 0.82, 0.52]
PRESENTATION["look"] = {
    "grade": {"tonemap": "neutral", "bloomThreshold": 0.9, "bloomIntensity": 0.95, "bloomScatter": 0.66, "contrast": 12,
              "saturation": 8, "splitShadows": [0.43, 0.47, 0.63], "splitHighlights": [0.61, 0.52, 0.42], "splitBalance": 0,
              "vignette": 0.26, "vignetteColor": [0.02, 0.02, 0.06]},
    "farBlur": {"start": 48, "end": 135, "radius": 1.0},
    "tints": {"Bedroom": BEDROOM, "Bedroom Clutter": BEDROOM, "Bedroom Posters": [0.80, 0.80, 0.88]},
    "pools": [
        {"position": [-21, 18, 12], "direction": [0.14, -0.96, -0.22], "color": [1.0, 0.80, 0.48],
         "intensity": 390, "range": 46, "angle": 64, "innerAngle": 30},
        {"position": [17, 17, 6], "direction": [0.10, -0.96, -0.20], "color": [1.0, 0.82, 0.54],
         "intensity": 290, "range": 44, "angle": 62, "innerAngle": 28},
    ],
    "shafts": [
        {"top": [-37.2, 6.0, 43.8], "bottom": [-21.0, 0.0, 0.0], "topRadius": 2.4, "bottomRadius": 9.5, "color": LAMP_GOLD, "strength": 0.17},
        {"top": [-37.2, 6.0, 43.8], "bottom": [-2.0, 2.0, 2.0], "topRadius": 2.2, "bottomRadius": 8.5, "color": LAMP_GOLD, "strength": 0.12},
        {"top": [-37.2, 6.0, 43.8], "bottom": [18.0, -3.0, 0.0], "topRadius": 2.0, "bottomRadius": 9.0, "color": LAMP_GOLD, "strength": 0.085},
    ],
    "dust": {"count": 380, "center": [-2, 6, 4], "size": [52, 16, 26], "color": [1.0, 0.88, 0.65, 0.62],
             "sizeMin": 0.04, "sizeMax": 0.09},
    # Lamp light on one edge, moonlight on the other; lampCap keeps fighters crisp inside the warm pools.
    "fighters": {"kickA": {"color": [1.0, 0.78, 0.50], "direction": [-0.23, 0.88, 0.41], "strength": 1.5},
                 "kickB": {"color": [0.50, 0.62, 1.0], "direction": [0.30, 0.47, 0.83], "strength": 1.2},
                 "kickPower": 2.6, "lift": 0.07, "lampCap": 1.15,
                 "contactShadow": 0.45, "contactShadowColor": [0.05, 0.04, 0.09]},
}
