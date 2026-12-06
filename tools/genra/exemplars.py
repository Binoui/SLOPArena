"""Examples of finished motion for the authoring prompt: how far a good clip moves each part of the body, and when.

The animator model has always been able to load a reference clip, but it was never shown a good clip's sizes and
timings, so it worked from the brief's numbers alone. Those were small: until 2026-11-11 briefs asked for hip turns
of 20-35 degrees, and the roster's attacks turned the pelvis a median 19. A digest puts a finished clip into the
prompt as sparse keys per body part, each part at its own times, in units that carry between rigs (degrees, body
lengths, share of the clip). The idea is upstream GenRA's exemplars; the units and the per-part keys are ours.

    <genra python> -m genra.exemplars list                      # the library and which packs are present
    <genra python> -m genra.exemplars digest ID                 # one digest as the prompt shows it
    <genra python> -m genra.exemplars pick BRIEF.json           # what a brief would get
    <genra python> -m genra.exemplars catalogue [TAG]           # one line on what each one-shot is, to choose by
    <genra python> -m genra.exemplars poses ID [--ticks=0,8,14] [--strip=OUT.png]   # its poses, beat by beat

The library (exemplars/library.json) names clips by rig pack and reference label. Rig packs are local, so digests are
computed from them when a prompt is built and are never stored in the repository.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import PchipInterpolator

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
LIBRARY = HERE / 'exemplars' / 'library.json'
PACKS = REPO / 'artifacts' / 'genra-rigpacks'
MAX_EXAMPLES = 3
MAX_KEYS = 9
DEGREES, LENGTHS = 5.0, 0.06      # how closely a channel's sparse keys must rebuild it


def library() -> list[dict]:
    return json.loads(LIBRARY.read_text())['clips'] if LIBRARY.exists() else []


def load(entry: dict):
    """The library clip on its own rig pack, or None when the pack is not on this machine."""
    from .clip import CharFrame, Clip
    from .rig import Rig
    pack = PACKS / entry['pack']
    source = pack / 'references' / f"{entry['label']}.usda"
    if not (pack / 'rig.usda').exists() or not source.exists():
        return None
    reference = Clip.from_reference(Rig(source))
    clip = Clip(Rig(pack / 'rig.usda'), reference.t, reference.q, reference.s)
    clip.frame = CharFrame.from_pose(clip.pose(0))
    return clip


def sparse(values: np.ndarray, tolerance: float, cyclic: bool = False) -> list[int]:
    """The fewest ticks (greedy, at most MAX_KEYS) whose monotone cubic rebuilds `values` within `tolerance`."""
    n = len(values)
    keys = [0, n - 1]
    x = np.arange(n)
    while len(keys) < MAX_KEYS:
        k = sorted(keys)
        error = np.abs(PchipInterpolator(k, values[k])(x) - values)
        worst = int(error.argmax())
        if error[worst] <= tolerance:
            break
        keys.append(worst)
    return sorted(keys)


def strike_joint(clip, strike=None) -> str:
    names = clip.rig.names
    for joint in strike or []:
        if joint in names:
            return joint
    if 'bladeEnd' in names:
        return 'bladeEnd'
    path = {s: float(np.linalg.norm(np.diff(clip.positions(s + 'Hand'), axis=0), axis=1).sum()) for s in ('Left', 'Right')}
    return max(path, key=path.get) + 'Hand'


def digest(clip, strike=None, loop: bool = False) -> dict:
    """Body numbers and sparse keys per body part. Angles in degrees; distances in body lengths (hips to head at bind);
    positions relative to the first tick, the striking part relative to the hips' first position. A loop has no start
    to measure from, so its feet and knees are given against their own hip joints and the floor: that is where a gait's
    pose lives (2026-11-11: a run met every range of its example and still reached its feet out ahead of the body,
    because the digest gave each foot as change since tick 0)."""
    from .checks import _headings, _turn_range
    from .curves import channels
    rig = clip.rig
    names = rig.names
    bind = rig.bind_positions
    length = float(np.linalg.norm(bind[rig.index('Head')] - bind[rig.index('Hips')]))
    n = len(clip)
    chest = next(j for j in ('Spine2', 'UpperChest', 'Spine1', 'Chest') if j in names)
    hips, left, right = (clip.positions(j) / length for j in ('Hips', 'LeftFoot', 'RightFoot'))
    turn = lambda a, b: np.degrees(np.unwrap(np.radians(_headings(clip, a, b))))
    pelvis = turn('LeftUpLeg', 'RightUpLeg')
    shoulders = turn('LeftArm', 'RightArm')
    ch = channels(clip)
    striker = strike_joint(clip, strike)
    hit = clip.positions(striker) / length
    speed = np.linalg.norm(np.diff(hit, axis=0), axis=1) * 60
    smooth = np.convolve(speed, np.ones(3) / 3, mode='same')
    turning = clip.angular_speed()[:, [rig.index(j) for j in ('Hips', 'Spine', 'Spine1', 'Spine2') if j in names]]
    tracks = {
        'pelvis turn (deg, + to his left)': (pelvis - pelvis[0], DEGREES),
        'chest turn against the pelvis (deg)': ((shoulders - pelvis) - (shoulders - pelvis)[0], DEGREES),
        'torso lean forward (deg)': (ch['Spine lean'], DEGREES) if 'Spine lean' in ch else None,
        'hips forward': (hips[:, 1] - hips[0, 1], LENGTHS), 'hips to his right': (hips[:, 0] - hips[0, 0], LENGTHS),
        'hips up': (hips[:, 2] - hips[0, 2], LENGTHS),
        'left foot forward': (left[:, 1] - left[0, 1], LENGTHS), 'left foot up': (left[:, 2] - left[0, 2], LENGTHS),
        'right foot forward': (right[:, 1] - right[0, 1], LENGTHS), 'right foot up': (right[:, 2] - right[0, 2], LENGTHS),
        'feet apart': (np.linalg.norm((left - right)[:, :2], axis=1), LENGTHS),
        f'{striker} forward of the hips\' start': (hit[:, 1] - hips[0, 1], 2 * LENGTHS),
        f'{striker} to his right': (hit[:, 0] - hips[0, 0], 2 * LENGTHS),
        f'{striker} above the hips\' start': (hit[:, 2] - hips[0, 2], 2 * LENGTHS),
    }
    legs = None
    if loop and all(f'{s}{j}' in names for s in ('Left', 'Right') for j in ('UpLeg', 'Leg', 'Foot')):
        toes = [j for j in ('LeftToeBase', 'RightToeBase') if j in names] or ['LeftFoot', 'RightFoot']
        floor = min(float(clip.positions(j)[:, 2].min()) for j in toes) / length
        for name in ('left foot forward', 'left foot up', 'right foot forward', 'right foot up'):
            del tracks[name]
        tracks['hips above the floor'] = tracks.pop('hips up')
        tracks['hips above the floor'] = (hips[:, 2] - floor, LENGTHS)
        ahead, knee_under = [], []
        for side, foot in (('Left', left), ('Right', right)):
            hip, knee = (clip.positions(side + j) / length for j in ('UpLeg', 'Leg'))
            tracks[f'{side.lower()} foot ahead of its hip joint (behind is -)'] = (foot[:, 1] - hip[:, 1], LENGTHS)
            tracks[f'{side.lower()} ankle above the floor'] = (foot[:, 2] - floor, LENGTHS)
            tracks[f'{side.lower()} knee ahead of its hip joint (behind is -)'] = (knee[:, 1] - hip[:, 1], LENGTHS)
            ahead.append(foot[:, 1] - hip[:, 1])
            knee_under.append(hip[:, 2] - knee[:, 2])
        legs = {'foot furthest behind its hip joint': float(-min(a.min() for a in ahead)),
                'foot furthest ahead of its hip joint': float(max(a.max() for a in ahead)),
                'knee closest under its hip joint': float(min(k.min() for k in knee_under))}
    for side in ('Left', 'Right'):
        for part in ('knee bend', 'elbow bend'):
            if f'{side} {part}' in ch:
                tracks[f'{side.lower()} {part} (deg)'] = (ch[f'{side} {part}'], 2 * DEGREES)
    keys = {}
    for name, track in tracks.items():
        if track is None:
            continue
        values, tolerance = track
        if np.ptp(values) < 2 * tolerance:                      # a part that barely moves says so, with where it holds
            keys[name] = float(np.mean(values))
            continue
        keys[name] = [(round(100 * t / (n - 1)), round(float(values[t]), 1 if tolerance >= 1 else 2)) for t in sparse(values, tolerance)]
    stance = np.linalg.norm((left - right)[:, :2], axis=1)
    return {
        'ticks': n - 1, 'loop': loop, 'striker': striker, 'legs': legs,
        'body': {'pelvis turn (deg)': _turn_range(clip, 'Hips'), 'chest turn (deg)': _turn_range(clip, chest),
                 'feet apart, change (body lengths)': float(np.ptp(stance)),
                 'hips travel over the floor (body lengths)': float(np.linalg.norm(np.ptp(hips[:, :2], axis=0))),
                 'hips drop and rise (body lengths)': float(np.ptp(hips[:, 2])),
                 'pelvis and spine at rest (share of ticks)': float(np.mean(turning.max(axis=1) < 0.3))},
        'strike': {'path (body lengths)': float(speed.sum() / 60), 'peak speed (body lengths/s)': float(smooth.max()),
                   'fastest at (share of the clip)': float(smooth.argmax() / max(len(smooth) - 1, 1))},
        'keys': keys,
    }


def format_digest(title: str, d: dict) -> str:
    b, s = d['body'], d['strike']
    lines = [f"### {title} ({d['ticks']} ticks{', a loop' if d['loop'] else ''})",
             f"Body: pelvis turns {b['pelvis turn (deg)']:.0f} deg, chest {b['chest turn (deg)']:.0f}; the distance between "
             f"the feet changes {b['feet apart, change (body lengths)']:.2f} body lengths; the hips travel "
             f"{b['hips travel over the floor (body lengths)']:.2f} over the floor and {b['hips drop and rise (body lengths)']:.2f} "
             f"up and down; pelvis and spine at rest on {100 * b['pelvis and spine at rest (share of ticks)']:.0f}% of ticks."]
    if not d['loop']:
        lines.append(f"Striking part ({d['striker']}): path {s['path (body lengths)']:.1f} body lengths, fastest at "
                     f"{100 * s['fastest at (share of the clip)']:.0f}% of the clip ({s['peak speed (body lengths/s)']:.0f} body lengths/s).")
    if d.get('legs'):
        g = d['legs']
        ahead = g['foot furthest ahead of its hip joint']
        lines.append(f"Where the legs work: each foot goes {g['foot furthest behind its hip joint']:.2f} body lengths behind its "
                     f"hip joint and " + (f"{ahead:.2f} ahead of it" if ahead > 0.02 else "never ahead of it") + "; the knee "
                     f"never comes closer than {g['knee closest under its hip joint']:.2f} below the height of its hip joint.")
    lines.append('Keys per part, share of the clip: value (distances in body lengths):')
    still = [f'{name} (holds near {keys:+.2g})' for name, keys in d['keys'].items() if isinstance(keys, float)]
    for name, keys in d['keys'].items():
        if not isinstance(keys, float):
            lines.append(f'- {name}: ' + ', '.join(f'{t}%: {v:+g}' for t, v in keys))
    if still:
        lines.append('- barely moves: ' + '; '.join(still))
    return '\n'.join(lines)


def find(name: str):
    """A library entry by id, or any rig pack reference as PACK:LABEL."""
    for entry in library():
        if entry['id'] == name:
            return entry
    if ':' in name:
        pack, label = name.split(':', 1)
        return {'id': name, 'pack': pack, 'label': label, 'tags': [], 'title': name, 'package': None}
    raise ValueError(f'unknown clip {name!r}; see `python -m genra.exemplars list`, or name one as PACK:LABEL')


def beats(clip, strike=None, loop: bool = False) -> dict[str, int]:
    """The ticks a move is posed on. A one-shot: start, the top of the wind-up (the striking part's last near-stop
    before its fastest tick), the middle of the swing, contact (its fastest tick), the end of the follow-through (its
    first near-stop after) and the end. A loop: eight ticks spread evenly."""
    n = len(clip) - 1
    if loop:
        return {f'{round(100 * k / 8)}% of the cycle': round(n * k / 8) for k in range(8)}
    hit = clip.positions(strike_joint(clip, strike))
    speed = np.convolve(np.linalg.norm(np.diff(hit, axis=0), axis=1), np.ones(3) / 3, mode='same')
    peak = int(speed.argmax())
    slow = speed < 0.3 * speed[peak]
    before = [t for t in range(1, peak) if slow[t] and speed[t] <= speed[t - 1] and speed[t] <= speed[t + 1]]
    after = [t for t in range(peak + 1, len(speed) - 1) if slow[t] and speed[t] <= speed[t - 1] and speed[t] <= speed[t + 1]]
    windup = before[-1] + 1 if before else max(0, peak // 2)
    follow = after[0] + 1 if after else min(n, peak + 1 + (n - peak) // 2)
    contact = peak + 1
    out = {'start': 0, 'top of the wind-up': windup}
    if contact - windup >= 4:
        out['mid-swing'] = (windup + contact) // 2
    out['contact (the striking part at its fastest)'] = contact
    out['end of the follow-through'] = follow
    if n - follow >= 12:
        out['mid-recovery'] = (follow + n) // 2
    out['end'] = n
    return {label: tick for label, tick in out.items() if list(out.values()).index(tick) == list(out).index(label)}


def pose_rows(clip, ticks) -> dict[int, list[str]]:
    """Each tick's pose as the parts against each other, in centimetres on the clip's own body: every ankle and knee
    against its own hip joint and the floor, the hips against the feet, the pelvis and chest turns, the head against
    the hips, each hand against the chest, the weapon against the hips. Sizes and ranges do not carry a pose
    (2026-11-11, the Wibou run); these do. + is forward, to his right, up."""
    from .checks import _headings
    from .curves import channels
    names = set(clip.rig.names)
    pos = lambda joint: clip.positions(joint) * 100
    chest = next(j for j in ('Spine2', 'UpperChest', 'Spine1', 'Chest') if j in names)
    toes = [j for j in ('LeftToeBase', 'RightToeBase') if j in names] or ['LeftFoot', 'RightFoot']
    floor = min(float(pos(j)[:, 2].min()) for j in toes)
    ch = channels(clip)
    turn = lambda a, b: np.degrees(np.unwrap(np.radians(_headings(clip, a, b))))
    pelvis, shoulders = turn('LeftUpLeg', 'RightUpLeg'), turn('LeftArm', 'RightArm')
    hips, head, mid = pos('Hips'), pos('Head'), pos(chest)
    triple = lambda v: f'{v[1]:+.0f} forward, {v[0]:+.0f} right, {v[2]:+.0f} up'
    out = {}
    for t in ticks:
        feet = {s: pos(s + 'Foot')[t] for s in ('Left', 'Right')}
        lead = 'left' if feet['Left'][1] > feet['Right'][1] else 'right'
        centre = (feet['Left'] + feet['Right']) / 2
        rows = [f"hips {hips[t, 2] - floor:.0f} above the floor, {hips[t, 1] - hips[0, 1]:+.0f} forward and "
                f"{hips[t, 0] - hips[0, 0]:+.0f} right of where they started; they sit {hips[t, 1] - centre[1]:+.0f} forward and "
                f"{hips[t, 0] - centre[0]:+.0f} right of the midpoint between the ankles",
                f"feet: the {lead} foot leads by {abs(feet['Left'][1] - feet['Right'][1]):.0f}, {abs(feet['Left'][0] - feet['Right'][0]):.0f} apart side to side"]
        for s in ('Left', 'Right'):
            hip, knee, toe = pos(s + 'UpLeg')[t], pos(s + 'Leg')[t], pos(next(j for j in (s + 'ToeBase', s + 'Foot') if j in names))[t]
            a, k = feet[s] - hip, knee - hip
            rows.append(f"{s.lower()} leg: ankle {a[1]:+.0f} forward and {a[0]:+.0f} right of its hip joint, {feet[s][2] - floor:.0f} above "
                        f"the floor ({'toes on the floor' if toe[2] - floor < 3 else 'foot in the air'}); knee {k[1]:+.0f} forward of "
                        f"its hip joint, bent {ch[s + ' knee bend'][t]:.0f} degrees")
        trunk = mid[t] - hips[t]
        rows.append(f"pelvis turned {pelvis[t] - pelvis[0]:+.0f} degrees from the start (+ to his left); chest turned "
                    f"{(shoulders - pelvis)[t]:+.0f} against the pelvis; trunk leans {np.degrees(np.arctan2(trunk[1], trunk[2])):+.0f} "
                    f"forward and {np.degrees(np.arctan2(trunk[0], trunk[2])):+.0f} to his right")
        rows.append(f"head against the hips: {triple(head[t] - hips[t])}")
        for s in ('Left', 'Right'):
            if s + 'Hand' in names:
                rows.append(f"{s.lower()} hand against the chest: {triple(pos(s + 'Hand')[t] - mid[t])}; elbow bent "
                            f"{ch[s + ' elbow bend'][t]:.0f} degrees" if f'{s} elbow bend' in ch else
                            f"{s.lower()} hand against the chest: {triple(pos(s + 'Hand')[t] - mid[t])}")
        if {'bladeHilt', 'bladeEnd'} <= names:
            hilt, tip = pos('bladeHilt')[t], pos('bladeEnd')[t]
            d = (tip - hilt) / np.linalg.norm(tip - hilt)
            rows.append(f"weapon: guard {triple(hilt - hips[t])} of the hips; it points {d[1]:+.2f} forward, {d[0]:+.2f} right, "
                        f"{d[2]:+.2f} up (parts of its direction)")
        out[int(t)] = rows
    return out


def describe(clip, strike=None) -> str:
    """One line on what a one-shot is, for choosing an example: which way the striking part travels at its fastest,
    how far the hips advance, how far the pelvis turns."""
    from .checks import _turn_range
    hit = clip.positions(strike_joint(clip, strike))
    velocity = np.diff(hit, axis=0)
    peak = int(np.convolve(np.linalg.norm(velocity, axis=1), np.ones(3) / 3, mode='same').argmax())
    v = velocity[max(peak - 1, 0):peak + 2].mean(axis=0)
    v = v / (np.linalg.norm(v) + 1e-9)
    words = [w for value, plus, minus in ((v[0], 'to his right', 'to his left'), (v[1], 'forward', 'back'), (v[2], 'up', 'down'))
             for w in ([plus if value > 0 else minus] if abs(value) > 0.45 else [])]
    hips = clip.positions('Hips')
    height = np.ptp(clip.positions('Hips')[:, 2])
    return (f"{len(clip) - 1} ticks; the striking part travels {' and '.join(words) or 'on a mixed line'} at its fastest "
            f"({100 * (peak + 1) / (len(clip) - 1):.0f}% of the clip); hips advance {100 * (hips[:, 1].max() - hips[0, 1]):.0f} cm and end "
            f"{100 * (hips[-1, 1] - hips[0, 1]):+.0f}, drop and rise {100 * height:.0f}; pelvis turns {_turn_range(clip, 'Hips'):.0f} degrees")


def pose_table(entry: dict, strike=None, ticks=None, strip=None) -> str:
    clip = load(entry)
    if clip is None:
        raise ValueError(f"rig pack {entry['pack']} is not on this machine")
    loop = bool(LOOP_TAGS & set(entry['tags']))
    named = {f'tick {t}': t for t in ticks} if ticks else beats(clip, strike, loop)
    rows = pose_rows(clip, named.values())
    lines = [f"### {entry['title']}: its poses ({len(clip) - 1} ticks; centimetres on its own body)"]
    if not loop:
        lines.append('What it is: ' + describe(clip, strike) + '.')
    for label, tick in named.items():
        lines.append(f"\n{label}, tick {tick} ({100 * tick / (len(clip) - 1):.0f}% of the clip):")
        lines += ['- ' + row for row in rows[tick]]
    if strip:
        from .render import contact_sheet
        from .skin import Skin
        contact_sheet(clip, list(named.values()), views=('profile', 'gameplay', 'front'), path=strip, size=380, skin=Skin(clip.rig))
        lines.append(f'\nStrip: {strip} (rows: side, match camera, front; columns: the ticks above in order)')
    return '\n'.join(lines)


def wanted_tags(data: dict) -> set[str]:
    """What kind of example a brief wants, from its purpose, strike and name."""
    from .brief import brief_purpose
    purpose, _ = brief_purpose(data)
    name = data.get('name', '').lower()
    strike = ' '.join(data.get('strike', []))
    if purpose in ('attack', 'special'):
        from .brief import grounded_attack
        kind = 'sword' if re.search(r'blade|weapon', strike, re.I) else 'kick' if re.search(r'foot|toe', strike, re.I) else 'unarmed'
        return {'attack', kind} | (set() if grounded_attack(data) else {'air'})
    for word in ('run', 'walk', 'idle', 'jump', 'fall'):
        if word in name:
            return {word}
    return set()


def pick(data: dict, available=None) -> list[dict]:
    """Up to MAX_EXAMPLES library clips for a brief. `"exemplars": false` gives none; a list of ids names them; otherwise
    the best tag matches whose pack is present, the brief's own package first, in library order."""
    setting = data.get('exemplars', True)
    if setting is False:
        return []
    clips = [c for c in library() if available is None or c['id'] in available]
    if isinstance(setting, list):
        by_id = {c['id']: c for c in clips}
        missing = [i for i in setting if i not in by_id]
        if missing:
            raise ValueError(f'unknown exemplars {missing}; see `python -m genra.exemplars list`')
        return [by_id[i] for i in setting]
    tags = wanted_tags(data)
    if not tags:
        return []
    package = Path(str(data.get('rigpack', ''))).name.split('-')[0]
    # an aerial is no example for a grounded move (its legs hang), though a grounded one still shows an aerial its turn
    scored = [(len(tags & set(c['tags'])), c.get('package') == package, -k, c) for k, c in enumerate(clips)
              if tags & set(c['tags']) and (len(tags) == 1 or len(tags & set(c['tags'])) >= 2 or 'attack' not in tags)
              and ('air' in tags or 'air' not in c['tags'])]
    scored.sort(key=lambda row: row[:3], reverse=True)
    return [row[3] for row in scored[:MAX_EXAMPLES]]


LOOP_TAGS = {'run', 'walk', 'idle', 'fall'}


def example_targets(data: dict, rig) -> list[dict]:
    """Targets the check enforces, taken from the brief's examples, so a take has to reach their size and not only
    read about it (the first test, 2026-11-11: digests in the prompt added chest turn and nothing for the feet; the
    animator meets what the check enforces and treats the rest as advice). Attacks: the least of the examples' pelvis
    turn, chest turn, stance change and hips travel, less a fifth. Runs and walks: the first example's gait: lean, bob,
    knee, thigh, ankle and arm ranges, counter-rotation, and a ceiling on pelvis roll and yaw. `"example_targets": false`
    turns them off; a brief's own target on the same thing wins by being stricter or looser as written."""
    if data.get('example_targets', True) is False:
        return []
    from .checks import body_report
    from .curves import channels
    chosen = [(e, load(e)) for e in pick(data, present())]
    chosen = [(e, c) for e, c in chosen if c is not None and len(c) >= 12]
    if not chosen:
        return []
    bind = rig.bind_positions
    scale = float(np.linalg.norm(bind[rig.index('Head')] - bind[rig.index('Hips')]))     # metres per body length here
    out = []
    def add(name, **target): out.append({'name': f'example: {name}', **target})
    first_entry, first = chosen[0]
    if LOOP_TAGS & set(first_entry['tags']):
        if not {'run', 'walk'} & set(first_entry['tags']):
            return []
        ebind = first.rig.bind_positions
        to_here = scale / float(np.linalg.norm(ebind[first.rig.index('Head')] - ebind[first.rig.index('Hips')]))
        ch = channels(first)
        title = first_entry['title']
        lean = float(np.mean(ch['Spine lean']))
        add(f'trunk lean about {lean:.0f} degrees, as in {title}', kind='channel', channel='Spine lean', stat='mean',
            min=round(lean - 8, 1), max=round(lean + 8, 1))
        bob = float(np.ptp(ch['Hips height (m)'])) * to_here
        add(f'hips bob about {bob * 100:.0f} cm (m)', kind='channel', channel='Hips height (m)', stat='range',
            min=round(0.8 * bob, 3), max=round(1.2 * bob, 3))
        def band(channel, what, low, high, unit='degrees', scale_by=1.0, digits=1):
            value = float(np.ptp(ch[channel])) * scale_by
            shown = (lambda x: f'{x * 100:.0f} cm') if unit == 'cm' else (lambda x: f'{x:.0f} degrees')
            add(f'{what} {shown(low * value)} to {shown(high * value)}' + (' (m)' if unit == 'cm' else ''), kind='channel',
                channel=channel, stat='range', min=round(low * value, 3 if unit == 'cm' else digits),
                max=round(high * value, 3 if unit == 'cm' else digits))
        for side in ('Left', 'Right'):
            name = side.lower()
            band(f'{side} knee bend', f'{name} knee folds and straightens through', 0.85, 1.12)
            straight = float(ch[f'{side} knee bend'].min())
            add(f'{name} knee never locks: at least {max(straight - 6, 3):.0f} degrees bent at its straightest', kind='channel',
                channel=f'{side} knee bend', stat='min', min=round(max(straight - 6, 3), 1))
            band(f'{side} thigh swing', f'{name} thigh swings through', 0.85, 1.15)
            if f'{side} ankle angle' in ch:
                # The foot is held to its own shin, not to the floor. Bands on the foot's pitch in the world were met
                # by a foot that kept its world angle while the shin swung round it (2026-11-11: ankle folded to 7
                # degrees; the owner: "they don't rotate with the leg").
                ankle = ch[f'{side} ankle angle']
                add(f'{name} foot stays on its shin: the ankle never closes past {ankle.min() - 10:.0f} degrees '
                    f'(90 is square, 180 is pointed)', kind='channel', channel=f'{side} ankle angle', stat='min',
                    min=round(float(ankle.min()) - 10, 1))
                band(f'{side} ankle angle', f'{name} ankle flexes and points through', 0.7, 1.15)
            elif f'{side} foot pitch' in ch:
                band(f'{side} foot pitch', f'{name} foot pitches through', 0.8, 1.15)
            if f'{side} toe height (m)' in ch:
                band(f'{side} toe height (m)', f'{name} foot lifts', 0.8, 1.15, unit='cm', scale_by=to_here)
            for channel, what in ((f'{side} elbow bend', 'elbow'), (f'{side} upper-arm swing', 'upper arm')):
                if channel not in ch:
                    continue
                value = float(np.ptp(ch[channel]))
                if value >= 30:
                    band(channel, f'{name} {what} pumps through', 0.8, 1.25)
                else:
                    add(f'{name} {what} stays quiet: at most {max(2 * value, 25):.0f} degrees', kind='channel',
                        channel=channel, stat='range', max=round(max(2 * value, 25), 1))
        if 'Chest twist about the trunk' in ch:
            band('Chest twist about the trunk', 'chest twists against the pelvis, about the trunk,', 0.75, 1.1)
        pitch = float(np.ptp(ch['Spine lean']))
        add(f'trunk holds its lean: it pitches at most {max(1.5 * pitch, 6):.0f} degrees over the cycle', kind='channel',
            channel='Spine lean', stat='range', max=round(max(1.5 * pitch, 6), 1))
        for channel, floor, what in (('Pelvis tilt', 3.0, 'pelvis roll'), ('Pelvis turn', 6.0, 'pelvis yaw')):
            ceiling = max(1.5 * float(np.ptp(ch[channel])), floor)
            add(f'{what} at most {ceiling:.0f} degrees: no waddle', kind='channel', channel=channel, stat='range',
                max=round(ceiling, 1))
        if {'bladeHilt', 'bladeEnd'} <= set(first.rig.names) and {'bladeHilt', 'bladeEnd'} <= set(rig.names):
            # a carried weapon: keep it where the example carries it, and as quiet
            blade = first.positions('bladeEnd') - first.positions('bladeHilt')
            blade = blade / np.linalg.norm(blade, axis=1)[:, None]
            last = int(data.get('clock', {}).get('duration_ticks', len(first) - 1)) - 1
            for k, axis in enumerate(('right', 'front', 'up')):
                low, high = float(blade[:, k].min()), float(blade[:, k].max())
                add(f'the blade points as the example carries it: {axis} part of its direction {low:+.2f} to {high:+.2f}',
                    kind='direction', a='bladeEnd', b='bladeHilt', axis=axis, each_tick=[0, last],
                    min=round(max(low - 0.15, -1), 2), max=round(min(high + 0.15, 1), 2))
            swing = float(np.degrees(np.arccos(np.clip(blade @ blade.T, -1, 1).min())))
            add(f'the blade stays quiet: it swings at most {max(2 * swing, 20):.0f} degrees', kind='swing', a='bladeEnd',
                b='bladeHilt', max=round(max(2 * swing, 20), 1))
        sway = float(np.ptp(first.positions('Hips')[:, 1])) * to_here
        if sway > 0.01:
            add(f'hips move fore and aft at least {0.6 * sway * 100:.1f} cm each stride (m)', kind='range', a='Hips',
                axis='front', min=round(0.6 * sway, 3))
        return out
    rows = []
    for _, clip in chosen:
        numbers = {}
        body_report(clip, lambda *args, **kwargs: None, numbers, {})
        rows.append(numbers)
    for metric, what, cap in (('pelvis turn (deg)', 'pelvis turns at least {:.0f} degrees', 150),
                              ('chest turn (deg)', 'chest turns at least {:.0f} degrees', 165),
                              ('change in the distance between the feet (body lengths)', 'the distance between the feet changes at least {:.2f} body lengths', 9),
                              ('hips travel over the floor (body lengths)', 'the hips travel at least {:.2f} body lengths over the floor', 9)):
        least = min(0.8 * min(r['body: ' + metric] for r in rows), cap)
        add(what.format(least) + f' (the examples: {", ".join(format(r["body: " + metric], ".3g") for r in rows)})',
            kind='body', metric=metric, min=round(least, 2))
    return out


def present() -> set[str]:
    return {c['id'] for c in library() if (PACKS / c['pack'] / 'references' / f"{c['label']}.usda").exists()}


def section(data: dict) -> tuple[str, list[str]]:
    """The prompt section for a brief and the ids used; empty when it wants none or no pack is on this machine."""
    chosen = pick(data, present())
    blocks, used = [], []
    for entry in chosen:
        clip = load(entry)
        if clip is None or len(clip) < 12:
            continue
        loop = bool(LOOP_TAGS & set(entry['tags']))
        blocks.append(format_digest(entry['title'], digest(clip, data.get('strike'), loop)))
        used.append(entry['id'])
    if not blocks:
        return '', []
    intro = ('## Examples of finished motion\n'
             'These are finished, hand-made clips, measured on a rig like yours. They show how far a good move takes each '
             'part of the body and when each part moves: who leads, who trails, where the weight goes. Match their scale '
             'and their ordering of parts. Do not copy their poses or their path: your move is the brief\'s. Where an '
             'example and a brief target disagree on size, the brief wins. Share of the clip is the example\'s own '
             'timing; map it onto your clock.\n\n')
    return intro + '\n\n'.join(blocks) + '\n\n', used


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    command = argv[0] if argv else 'list'
    if command == 'list':
        have = present()
        for c in library():
            print(f"{'ok ' if c['id'] in have else '-- '} {c['id']:24s} {c['pack']}:{c['label']:10s} {','.join(c['tags']):28s} {c['title']}")
        return 0
    if command == 'digest':
        entry = next(c for c in library() if c['id'] == argv[1])
        clip = load(entry)
        if clip is None:
            print(f"rig pack {entry['pack']} is not on this machine")
            return 1
        print(format_digest(entry['title'], digest(clip, None, bool({'run', 'walk', 'idle', 'fall'} & set(entry['tags'])))))
        return 0
    if command == 'pick':
        text, used = section(json.loads(Path(argv[1]).read_text()))
        print(used)
        print(text)
        return 0
    if command == 'poses':
        options = [a for a in argv[2:] if a.startswith('--')]
        value = lambda flag: next((a.split('=', 1)[1] for a in options if a.startswith(flag + '=')), None)
        ticks = [int(t) for t in value('--ticks').split(',')] if value('--ticks') else None
        print(pose_table(find(argv[1]), ticks=ticks, strip=value('--strip')))
        return 0
    if command == 'catalogue':
        have = present()
        for c in library():
            if c['id'] in have and (len(argv) < 2 or argv[1] in c['tags']) and not LOOP_TAGS & set(c['tags']):
                print(f"{c['id']:20s} {describe(load(c))}")
        return 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main())
