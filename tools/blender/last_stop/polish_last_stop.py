"""Idempotent visual polish for Last Stop's alpine mountains, cliffs, and platform stone texture.

Reads from `.stage-authoring-cache/last_stop/backup-20261229/` (creating the backup on first run
from the current committed assets so repeated runs never double-subdivide or double-filter),
welds disconnected flat-shaded mountain triangles, subdivides mid/near alpine meshes once with
subtle ridge sculpting, assigns physically consistent snow/rock material boundaries, turns on
smooth normals, and enriches LastStopPlatformSlabs.png with subtle slab grain and frost seams.

Run headless with:
    blender -b --factory-startup --python-exit-code 1 --python tools/blender/last_stop/polish_last_stop.py
"""
from __future__ import annotations

import math
import shutil
from pathlib import Path

import bmesh
import bpy
import numpy as np
from PIL import Image, ImageFilter

REPO = Path(__file__).resolve().parents[3]
STAGE_DIR = REPO / "client/Unity/Assets/Stages/last_stop"
ART_DIR = STAGE_DIR / "Art"
TEX_DIR = STAGE_DIR / "Textures"
BACKUP_DIR = REPO / ".stage-authoring-cache/last_stop/backup-20261229"

FBX_TARGETS = {
    "LastStopMountains.fbx": {
        "MountainsFar": {"subdiv": 0, "snow": "LS_MountainSnowFar", "rock": "LS_MountainRockFar", "thresh": 0.46, "peak_y": 54.0, "disp": 0.0},
        "MountainsMid": {"subdiv": 1, "snow": "LS_MountainSnow", "rock": "LS_MountainRock", "thresh": 0.50, "peak_y": 60.0, "disp": 1.1},
        "MountainsNear": {"subdiv": 1, "snow": "LS_MountainSnow", "rock": "LS_Granite", "thresh": 0.64, "peak_y": 999.0, "disp": 0.35},
    },
    "LastStopViaduct.fbx": {
        "ViaductCliffs": {"subdiv": 1, "snow": "LS_MountainSnow", "rock": "LS_MountainRock", "thresh": 0.62, "peak_y": 999.0, "disp": 0.25},
    },
    "LastStopHamlet.fbx": {
        "HamletShoulder": {"subdiv": 1, "snow": "LS_MountainSnow", "rock": "LS_MountainRock", "thresh": 0.56, "peak_y": 999.0, "disp": 0.30},
    },
}


def ensure_backups() -> None:
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    for fn in FBX_TARGETS:
        dst = BACKUP_DIR / fn
        if not dst.exists():
            shutil.copy2(ART_DIR / fn, dst)
    slabs_bak = BACKUP_DIR / "LastStopPlatformSlabs.png"
    if not slabs_bak.exists():
        shutil.copy2(TEX_DIR / "LastStopPlatformSlabs.png", slabs_bak)


def ridge_wave(x: float, y: float, z: float) -> float:
    return (
        0.55 * math.sin(x * 0.023 + z * 0.019) * math.cos(y * 0.045 - z * 0.013)
        + 0.30 * math.sin(x * 0.061 - z * 0.053 + 1.1)
        + 0.15 * math.cos(x * 0.11 + z * 0.09 + y * 0.07)
    )


def polish_mesh(obj: bpy.types.Object, cfg: dict) -> dict:
    me = obj.data
    mat_index = {m.name: i for i, m in enumerate(me.materials) if m is not None}
    snow_idx = mat_index.get(cfg["snow"])
    rock_idx = mat_index.get(cfg["rock"])

    bm = bmesh.new()
    bm.from_mesh(me)
    before_verts, before_polys = len(bm.verts), len(bm.faces)

    # Weld disconnected per-triangle vertices so normals interpolate smoothly across ridges.
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.08)
    bm.edges.ensure_lookup_table()
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()

    if cfg["subdiv"] > 0:
        bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=cfg["subdiv"], use_grid_fill=True)
        bmesh.ops.triangulate(bm, faces=list(bm.faces))
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()

    # Gentle organic alpine ridge smoothing + subtle micro-displacement (strictly outside arena corridor).
    bmesh.ops.smooth_vert(bm, verts=list(bm.verts), factor=0.22, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    disp = cfg["disp"]
    if disp > 0.0:
        bm.normal_update()
        for v in bm.verts:
            # Local mesh space has Y-up (FBX root rotated +90 X); keep base skirt pinned and stay clear of arena.
            dist_xz = math.hypot(v.co.x, v.co.z)
            if dist_xz < 28.0:
                continue
            w = ridge_wave(v.co.x, v.co.y, v.co.z) * disp
            v.co += v.normal * (w * 0.65)

    bm.normal_update()
    # Re-assign alpine snow vs granite cleanly by slope + summit height + organic wind drift.
    if snow_idx is not None and rock_idx is not None:
        thresh = cfg["thresh"]
        peak_y = cfg["peak_y"]
        for f in bm.faces:
            c = f.calc_center_median()
            # In local mesh coordinates of these FBXs, +Y is Unity +Y (world up).
            up_dot = f.normal.y
            drift = 0.11 * ridge_wave(c.x, c.y, c.z)
            is_snow = (up_dot > thresh + drift) or (c.y > peak_y + drift * 22.0 and up_dot > 0.28)
            f.material_index = snow_idx if is_snow else rock_idx
            f.smooth = True
    else:
        for f in bm.faces:
            f.smooth = True

    bm.to_mesh(me)
    bm.free()
    me.update()
    return {"before": (before_verts, before_polys), "after": (len(me.vertices), len(me.polygons))}


def polish_fbx(filename: str, spec: dict) -> None:
    src = BACKUP_DIR / filename
    dst = ART_DIR / filename
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(src))

    stats = {}
    for obj in bpy.data.objects:
        if obj.type == "MESH" and obj.name in spec:
            stats[obj.name] = polish_mesh(obj, spec[obj.name])

    # Export preserving exact Unity Y-up, -Z forward orientation and existing object/material names.
    bpy.ops.export_scene.fbx(
        filepath=str(dst),
        use_selection=False,
        global_scale=1.0,
        apply_unit_scale=True,
        apply_scale_options="FBX_SCALE_UNITS",
        axis_forward="-Z",
        axis_up="Y",
        object_types={"MESH", "EMPTY"},
        use_mesh_modifiers=True,
        mesh_smooth_type="FACE",
        use_tspace=False,
        bake_anim=False,
        add_leaf_bones=False,
    )
    print(f"POLISHED {filename}: {stats}")


def polish_platform_slabs() -> None:
    """Enrich LastStopPlatformSlabs.png with subtle slab mineral variation, stone grain and frost seams."""
    src = BACKUP_DIR / "LastStopPlatformSlabs.png"
    dst = TEX_DIR / "LastStopPlatformSlabs.png"
    img = Image.open(src).convert("RGB")
    arr = np.asarray(img, dtype=np.float32) / 255.0
    h, w, _ = arr.shape

    rng = np.random.default_rng(20261229)
    # Multi-scale tileable stone grain via FFT
    noise = rng.standard_normal((h, w))
    f = np.fft.fft2(noise)
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.fftfreq(w)[None, :]
    r = np.sqrt(fx * fx + fy * fy) + 1.0 / w
    coarse = np.real(np.fft.ifft2(f / (r ** 1.15)))
    coarse = (coarse - coarse.mean()) / (coarse.std() + 1e-9)
    fine = np.real(np.fft.ifft2(f / (r ** 0.55)))
    fine = (fine - fine.mean()) / (fine.std() + 1e-9)

    # Detect darker mortar lines in the authored brick layout to add subtle snow-frost & bevel contrast.
    luma = arr @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    mortar = np.clip((0.68 - luma) / 0.22, 0.0, 1.0)
    mortar_glow = np.asarray(
        Image.fromarray((mortar * 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(4.0)),
        dtype=np.float32,
    ) / 255.0
    frost_band = np.clip((mortar_glow - mortar * 0.7) * 1.6, 0.0, 1.0) * np.clip(0.55 + 0.45 * coarse, 0.0, 1.0)

    # Subtle per-course stone tinting + weathered mineral speckles
    out = arr.copy()
    out *= (0.94 + 0.055 * coarse + 0.025 * fine)[..., None]
    # Deepen actual mortar grooves slightly for crisp tile read under the warm lantern light
    out *= (1.0 - 0.16 * mortar)[..., None]
    # Cool pale frost dusting clinging near mortar edges
    frost_col = np.array([0.86, 0.90, 0.98], dtype=np.float32)
    out = out * (1.0 - 0.18 * frost_band[..., None]) + frost_col * (0.18 * frost_band[..., None])

    Image.fromarray(np.clip(out * 255.0, 0, 255).astype(np.uint8), "RGB").save(dst)
    print(f"POLISHED {dst.name}: {w}x{h}")


def main() -> None:
    ensure_backups()
    for fn, spec in FBX_TARGETS.items():
        polish_fbx(fn, spec)
    polish_platform_slabs()


if __name__ == "__main__":
    main()
