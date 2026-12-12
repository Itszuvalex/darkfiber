"""Generate every Darkfiber palette and export.

Run from the repo root:  python palette/gen.py

Writes:
  lua/darkfiber/palettes.lua         what Neovim reads
  extras/json/darkfiber.json         every variant, raw palette + semantic roles
  extras/css/darkfiber-<v>.css       CSS custom properties (dark + light)
  extras/css/darkfiber.css           all variants, picked with data-darkfiber="<v>"
  extras/ghostty, kitty, alacritty, windows-terminal

Darkfiber starts from Nord (https://www.nordtheme.com, MIT) and the extended
palette of nordic.nvim (https://github.com/AlexvZyl/nordic.nvim, MIT). Colors
are built in OKLCH so every hero hue has the same shape as Nord's frost.
"""
import json, math, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---------- OKLCH <-> sRGB ----------
def srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def lin_to_srgb(c):
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055

def hex_to_oklch(h):
    r, g, b = (srgb_to_lin(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5))
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    L = 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s
    A = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s
    B = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    return L, math.hypot(A, B), math.degrees(math.atan2(B, A)) % 360

def _lin(L, C, h):
    A, B = C * math.cos(math.radians(h)), C * math.sin(math.radians(h))
    l = (L + 0.3963377774 * A + 0.2158037573 * B) ** 3
    m = (L - 0.1055613458 * A - 0.0638541728 * B) ** 3
    s = (L - 0.0894841775 * A - 1.2914855480 * B) ** 3
    return (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
            -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
            -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)

def _in_gamut(rgb):
    return all(-1e-4 <= x <= 1 + 1e-4 for x in rgb)

def oklch(L, C, h):
    """OKLCH -> hex, reducing chroma until the color fits in sRGB."""
    rgb = _lin(L, C, h)
    if not _in_gamut(rgb):
        lo, hi = 0.0, C
        for _ in range(30):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if _in_gamut(_lin(L, mid, h)) else (lo, mid)
        rgb = _lin(L, lo, h)
    return '#' + ''.join(f'{round(min(1, max(0, lin_to_srgb(max(0, x)))) * 255):02X}' for x in rgb)

def blend(fg, bg, a):
    f = [int(fg[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(bg[i:i + 2], 16) for i in (1, 3, 5)]
    return '#' + ''.join(f'{math.floor(min(255, max(0, a * x + (1 - a) * y)) + 0.5):02X}' for x, y in zip(f, b))

def family(L, C, h):
    return {'base': oklch(L, C, h), 'bright': oklch(L + 0.04, C * 0.9, h), 'dim': oklch(L - 0.04, C * 1.05, h)}

def darken_for_light(hexv, dL=0.20, cmul=1.30, minL=0.50, maxL=0.60):
    L, C, h = hex_to_oklch(hexv)
    return oklch(min(maxL, max(minL, L - dL)), C * cmul, h)

def shift_L(hexv, d):
    L, C, h = hex_to_oklch(hexv)
    return oklch(L + d, C, h)

def contrast(a, b):
    ya, yb = (sum(w * srgb_to_lin(int(x.lstrip('#')[i:i + 2], 16) / 255) for w, i in ((0.2126, 0), (0.7152, 2), (0.0722, 4)))
              for x in (a, b))
    hi, lo = max(ya, yb), min(ya, yb)
    return (hi + 0.05) / (lo + 0.05)

def ensure_contrast(hexv, bg, target):
    """Darken (OKLCH lightness only, hue kept) until hexv reads at `target`:1 on bg."""
    L, C, h = hex_to_oklch(hexv)
    out = hexv
    while contrast(out, bg) < target and L > 0.15:
        L -= 0.005
        out = oklch(L, C, h)
    return out

# ---------- Nord, with nordic.nvim's extended shades ----------
NORD = {
    'black0': '#191D24', 'black1': '#1E222A', 'black2': '#222630',
    # Darkfiber's dark grays: Nord's Polar Night shifted one step up.
    'gray1': '#3B4252', 'gray2': '#434C5E', 'gray3': '#4C566A', 'gray4': '#5C6880',
    'gray5': '#60728A',
    'white0_normal': '#BBC3D4', 'white0_reduce_blue': '#C0C8D8',
    'white1': '#D8DEE9', 'white2': '#E5E9F0', 'white3': '#ECEFF4',
    'blue0': '#5E81AC', 'blue1': '#81A1C1', 'blue2': '#88C0D0',
    'cyan': {'base': '#8FBCBB', 'bright': '#9FC6C5', 'dim': '#80B3B2'},
    'red': {'base': '#BF616A', 'bright': '#C5727A', 'dim': '#B74E58'},
    'orange': {'base': '#D08770', 'bright': '#D79784', 'dim': '#CB775D'},
    'yellow': {'base': '#EBCB8B', 'bright': '#EFD49F', 'dim': '#E7C173'},
    'green': {'base': '#A3BE8C', 'bright': '#B1C89D', 'dim': '#97B67C'},
    'magenta': {'base': '#B48EAD', 'bright': '#BE9DB8', 'dim': '#A97EA1'},
}
AURORA = ['red', 'orange', 'yellow', 'green', 'magenta']
FROST = {'base': NORD['blue2'], 'bright': '#9DCCDA', 'dim': NORD['blue1']}

# Light mode: Nord's Snow Storm as paper, Polar Night as ink. Every text accent
# is darkened as far as it needs to read at LIGHT_MIN_CONTRAST:1 (WCAG AA) on
# the paper. LIGHT_DIM lowers the paper's OKLCH lightness (0 keeps Snow Storm,
# bg #E5E9F0 at L 0.93, already on the dim side of light themes).
LIGHT_DIM = 0.0
LIGHT_MIN_CONTRAST = 4.5
LIGHT_PAPER = ('black0', 'black1', 'black2', 'gray1', 'gray2', 'gray3', 'gray4')
LIGHT_NEUTRALS = {
    'black0': '#D3D9E3', 'black1': '#E5E9F0', 'black2': '#DCE1E9',
    'gray1': '#D8DEE9', 'gray2': '#CBD2DD', 'gray3': '#BCC4D1', 'gray4': '#A3ADBD',
    'white0_normal': '#2E3440', 'white0_reduce_blue': '#343A45',
    'white1': '#242933', 'white2': '#1E222A', 'white3': '#191D24',
}

# ---------- Variants ----------
# Nord's frost spans a hue range: blue0 deep, blue1 mid, blue2 lighter and
# shifted toward cyan, cyan a neighbouring hue. Each hero copies that shape.
#              (L,     C,     h)   for blue0, blue1, blue2, cyan
HEROES = {
    # Nord's own frost, measured. Dark mode uses Nord's exact hex values.
    'frost':  [(0.594, 0.077, 254), (0.697, 0.059, 249), (0.775, 0.062, 217), (0.763, 0.048, 194)],
    'red':    [(0.58, 0.100, 22), (0.68, 0.088, 18), (0.78, 0.068, 8), (0.76, 0.065, 352)],
    'orange': [(0.62, 0.100, 45), (0.72, 0.092, 52), (0.79, 0.085, 60), (0.75, 0.072, 35)],
    # Yellow sits brighter and more saturated: at Nord's chroma it reads khaki.
    # Its neighbour leans amber, not lime, so it stays yellow.
    'yellow': [(0.74, 0.125, 90), (0.83, 0.135, 97), (0.91, 0.115, 102), (0.80, 0.115, 78)],
    'green':  [(0.60, 0.082, 150), (0.70, 0.078, 145), (0.80, 0.072, 155), (0.78, 0.062, 178)],
    # A saturated cobalt, so it is not just Nord again.
    'blue':   [(0.58, 0.130, 262), (0.68, 0.115, 255), (0.78, 0.090, 240), (0.77, 0.075, 222)],
    'purple': [(0.58, 0.105, 298), (0.68, 0.092, 302), (0.78, 0.078, 315), (0.76, 0.072, 335)],
}
# Grey is plain Darkfiber on a neutral ground: frost accents and orange
# keywords, but every background, border and text gray loses its blue.
HEROES['grey'] = HEROES['frost']
VARIANTS = list(HEROES)

# Every hue variant gives keywords their own color, roughly opposite the hero,
# so the most frequent token carries the contrast. Plain Darkfiber keeps
# nordic.nvim's warm orange keywords. When a keyword color takes over, the
# syntax role that clashed with the hero moves to the freed orange.
KEYWORD = {'red': (0.76, 0.075, 195),     # teal
           'orange': 'frost',
           'yellow': (0.72, 0.085, 275),  # periwinkle
           'green': (0.74, 0.085, 5),     # rose
           'blue': (0.74, 0.100, 32),     # coral
           'purple': (0.78, 0.075, 170)}  # mint
NEUTRAL = {'grey'}  # variants whose ground and text are true grays
# Grays that turn neutral in a NEUTRAL variant, at their own OKLCH lightness.
NEUTRAL_KEYS = ('black0', 'black1', 'black2', 'gray1', 'gray2', 'gray3', 'gray4', 'gray5',
                'white0_normal', 'white0_reduce_blue', 'white1', 'white2', 'white3',
                'darkblack', 'float_bg', 'ink')
# The aurora color each hero would collide with (see lua/darkfiber/groups/house.lua).
COLLIDES = {'frost': None, 'red': 'red', 'orange': 'orange', 'yellow': 'yellow',
            'green': 'green', 'blue': None, 'purple': 'magenta', 'grey': None}
# Search and completion-match "pop": a color opposite the hero.
POP = {'frost': 'orange', 'red': 'frost', 'orange': 'frost', 'yellow': 'frost',
       'green': 'orange', 'blue': 'orange', 'purple': 'yellow', 'grey': 'orange'}

ABOUT = {
    'frost':  ('Darkfiber', 'Frost blues, deep to icy, with warm orange keywords.'),
    'red':    ('Darkfiber Red', 'Crimson, coral and rose, with teal keywords.'),
    'orange': ('Darkfiber Orange', 'Ember, copper and apricot, with frost-blue keywords.'),
    'yellow': ('Darkfiber Yellow', 'Lemon, gold and amber, with periwinkle keywords.'),
    'green':  ('Darkfiber Green', 'Sage, mint and teal, with rose keywords.'),
    'blue':   ('Darkfiber Blue', 'Cobalt, azure and sky, with coral keywords.'),
    'purple': ('Darkfiber Purple', 'Violet, lilac and orchid, with mint keywords.'),
    'grey':   ('Darkfiber Grey', 'Plain Darkfiber on true grays, without the blue.'),
}


def build(name, mode):
    hero = HEROES[name]
    hue = hero[1][2]
    p = {}
    if mode == 'dark':
        p.update({k: NORD[k] for k in ('black0', 'black1', 'black2', 'gray1', 'gray2', 'gray3', 'gray4', 'white2', 'white3')})
        if name in ('frost', 'grey'):
            p.update({k: NORD[k] for k in ('white0_normal', 'white0_reduce_blue', 'white1', 'gray5', 'blue0', 'blue1', 'blue2')})
            p['cyan'] = dict(NORD['cyan'])
        else:
            # Foregrounds keep Nord's faint tint, re-pointed at the hero hue.
            p['white0_normal'] = oklch(0.82, 0.016, hue)
            p['white0_reduce_blue'] = oklch(0.835, 0.010, hue)
            p['white1'] = oklch(0.90, 0.010, hue)
            p['gray5'] = oklch(0.56, 0.040, hue)
            p['blue0'], p['blue1'], p['blue2'] = (oklch(*t) for t in hero[:3])
            p['cyan'] = family(*hero[3])
        for a in AURORA:
            p[a] = dict(NORD[a])
        frost = dict(FROST)
        p.update(darkblack='#101520', float_bg='#242933', ink='#191D24')
    else:
        p.update({k: shift_L(v, -LIGHT_DIM) if LIGHT_DIM and k in LIGHT_PAPER else v
                  for k, v in LIGHT_NEUTRALS.items()})
        p['white0_normal'] = oklch(0.33, 0.025, hue)
        p['white0_reduce_blue'] = oklch(0.36, 0.015, hue)
        p['gray5'] = oklch(0.55, 0.045, hue)
        # Accents pulled down to ~0.47-0.6 lightness so they read on snow.
        lift = {'yellow': 0.10, 'green': 0.04}.get(name, 0.0)
        dh = -12 if name == 'yellow' else 0  # dark yellows past ~95 deg go olive
        p['blue0'] = oklch(0.47 + lift, hero[0][1] * 1.25, hero[0][2] + dh)
        p['blue1'] = oklch(0.53 + lift, hero[1][1] * 1.30, hero[1][2] + dh)
        p['blue2'] = oklch(0.56 + lift, hero[2][1] * 1.45, hero[2][2] + dh)
        p['cyan'] = family(0.56 + lift, hero[3][1] * 1.40, hero[3][2])
        for a in AURORA:
            p[a] = {k: darken_for_light(v) for k, v in NORD[a].items()}
        frost = {k: darken_for_light(v) for k, v in FROST.items()}
        paper = (lambda c: shift_L(c, -LIGHT_DIM)) if LIGHT_DIM else (lambda c: c)
        p.update(darkblack=paper('#DAE0E8'), float_bg=paper('#DDE2EA'), ink='#191D24')

    p['frost'] = frost
    kw = KEYWORD.get(name)
    if kw == 'frost':
        p['keyword'] = dict(frost)
    elif kw:
        k = family(*kw)
        p['keyword'] = k if mode == 'dark' else {n: darken_for_light(v) for n, v in k.items()}
    if mode == 'light':
        bg = p['black1']
        fix = lambda c: ensure_contrast(c, bg, LIGHT_MIN_CONTRAST)
        for k in ('blue0', 'blue1', 'blue2'):
            p[k] = fix(p[k])
        for k in ['cyan', 'frost', 'keyword'] + AURORA:
            if k in p:
                p[k] = {n: fix(c) for n, c in p[k].items()}
        p['gray5'] = ensure_contrast(p['gray5'], bg, 3.0)  # line numbers, borders: UI, not body text
    if name in NEUTRAL:
        for k in NEUTRAL_KEYS:
            p[k] = oklch(hex_to_oklch(p[k])[0], 0, 0)
    p['collides'] = COLLIDES[name]
    p['pop'] = frost['base'] if POP[name] == 'frost' else p[POP[name]]['base']
    return p


def roles(p, mode):
    """Semantic names for apps that are not Neovim."""
    bg = p['black1']
    return {
        'bg': bg, 'bg_dark': p['black0'], 'surface': p['float_bg'], 'surface_alt': p['gray1'],
        'cursorline': p['darkblack'], 'selection': blend(p['yellow']['dim'], bg, 0.35 if mode == 'light' else 0.25),
        'border': p['gray3'], 'border_strong': p['gray5'],
        'fg': p['white0_reduce_blue'], 'fg_bright': p['white1'], 'muted': p['gray5'],
        'accent_deep': p['blue0'], 'accent': p['blue1'], 'accent_light': p['blue2'], 'accent_alt': p['cyan']['base'],
        'keyword': (p.get('keyword') or p['orange'])['base'], 'pop': p['pop'],
        'red': p['red']['base'], 'orange': p['orange']['base'], 'yellow': p['yellow']['base'],
        'green': p['green']['base'], 'magenta': p['magenta']['base'], 'frost': p['frost']['base'],
        'error': p['red']['bright'], 'warning': p['yellow']['base'], 'success': p['green']['base'],
        'info': p['blue2'], 'hint': p['green']['bright'],
        'on_accent': p['ink'] if mode == 'dark' else '#ECEFF4',
    }


def ansi(p, mode):
    """16 terminal colors. Blue and cyan stay Nord's so CLI tools keep their meaning."""
    if mode == 'dark':
        k0, k8, w7, w15 = p['gray1'], p['gray3'], p['white1'], p['white3']
    else:
        k0, k8, w7, w15 = p['white2'], p['gray5'], p['gray4'], p['gray3']
    return [k0, p['red']['base'], p['green']['base'], p['yellow']['base'], p['frost']['dim'], p['magenta']['base'],
            p['frost']['base'], w7,
            k8, p['red']['bright'], p['green']['bright'], p['yellow']['bright'], p['frost']['base'], p['magenta']['bright'],
            p['frost']['bright'], w15]


def scheme_id(v, mode):
    return ('darkfiber' if v == 'frost' else f'darkfiber-{v}') + ('-light' if mode == 'light' else '')


def to_lua(v, ind=''):
    if isinstance(v, dict):
        inner = ind + '    '
        return '{\n' + ''.join(f'{inner}{k} = {to_lua(v[k], inner)},\n' for k in v) + ind + '}'
    return 'nil' if v is None else f"'{v}'"


def write(rel, text):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)


def css_block(sel, r):
    return sel + ' {\n' + ''.join(f'  --df-{k.replace("_", "-")}: {c};\n' for k, c in r.items()) + '}\n'


def indent(block):
    return '  ' + block.rstrip().replace('\n', '\n  ') + '\n'


def main():
    data = {v: {m: build(v, m) for m in ('dark', 'light')} for v in VARIANTS}

    write('lua/darkfiber/palettes.lua',
          '-- GENERATED by palette/gen.py. Edit that, not this.\nreturn ' + to_lua(data) + '\n')

    out = {'name': 'Darkfiber', 'credits': ['Nord (https://www.nordtheme.com)', 'nordic.nvim (https://github.com/AlexvZyl/nordic.nvim)'],
           'variants': {}}
    for v in VARIANTS:
        out['variants'][v] = {'title': ABOUT[v][0], 'description': ABOUT[v][1], 'modes': {
            m: {'id': scheme_id(v, m), 'roles': roles(data[v][m], m), 'ansi': ansi(data[v][m], m), 'palette': data[v][m]}
            for m in ('dark', 'light')}}
    write('extras/json/darkfiber.json', json.dumps(out, indent=2) + '\n')

    # CSS: one file per variant, plus one with every variant behind data-darkfiber.
    allcss = ['/* Darkfiber CSS custom properties. GENERATED by palette/gen.py.\n'
              '   Put data-darkfiber="<variant>" on an element (plain :root is Darkfiber).\n'
              '   Light follows prefers-color-scheme; force a mode with data-darkfiber-mode="dark|light". */\n']
    for v in VARIANTS:
        rd, rl = roles(data[v]['dark'], 'dark'), roles(data[v]['light'], 'light')
        sels = [':root', '[data-darkfiber="frost"]'] if v == 'frost' else [f'[data-darkfiber="{v}"]']
        allcss.append(
            css_block(', '.join(sels), rd) +
            '@media (prefers-color-scheme: light) {\n' +
            indent(css_block(', '.join(f'{s}:not([data-darkfiber-mode="dark"])' for s in sels), rl)) + '}\n' +
            css_block(', '.join(f'{s}[data-darkfiber-mode="light"]' for s in sels), rl))
        write(f'extras/css/{scheme_id(v, "dark")}.css',
              f'/* {ABOUT[v][0]}: CSS custom properties. GENERATED by palette/gen.py. */\n' +
              css_block(':root', rd) + '@media (prefers-color-scheme: light) {\n' +
              indent(css_block(':root:not([data-darkfiber-mode="dark"])', rl)) + '}\n' +
              css_block(':root[data-darkfiber-mode="light"]', rl))
    write('extras/css/darkfiber-all.css', '\n'.join(allcss))

    # Terminals
    wt = {'schemes': []}
    names = ['black', 'red', 'green', 'yellow', 'blue', 'magenta', 'cyan', 'white']
    for v in VARIANTS:
        for m in ('dark', 'light'):
            p, r, a, sid = data[v][m], roles(data[v][m], m), ansi(data[v][m], m), scheme_id(v, m)
            title = ABOUT[v][0] + (' Light' if m == 'light' else '')
            write(f'extras/ghostty/{sid}',
                  f'# {title} for Ghostty. GENERATED by palette/gen.py.\n'
                  f'background = {r["bg"]}\nforeground = {r["fg"]}\ncursor-color = {p["blue2"]}\n'
                  f'selection-background = {r["selection"]}\nselection-foreground = {r["fg_bright"]}\n' +
                  ''.join(f'palette = {i}={c}\n' for i, c in enumerate(a)))
            write(f'extras/kitty/{sid}.conf',
                  f'# {title} for kitty. GENERATED by palette/gen.py.\n'
                  f'background {r["bg"]}\nforeground {r["fg"]}\ncursor {p["blue2"]}\n'
                  f'selection_background {r["selection"]}\nselection_foreground {r["fg_bright"]}\n'
                  f'url_color {p["blue2"]}\nactive_border_color {p["blue1"]}\ninactive_border_color {r["border"]}\n' +
                  ''.join(f'color{i} {c}\n' for i, c in enumerate(a)))
            write(f'extras/alacritty/{sid}.toml',
                  f'# {title} for Alacritty. GENERATED by palette/gen.py.\n'
                  f'[colors.primary]\nbackground = "{r["bg"]}"\nforeground = "{r["fg"]}"\n\n'
                  f'[colors.cursor]\ncursor = "{p["blue2"]}"\ntext = "{r["bg"]}"\n\n'
                  f'[colors.selection]\nbackground = "{r["selection"]}"\ntext = "{r["fg_bright"]}"\n\n'
                  '[colors.normal]\n' + ''.join(f'{n} = "{a[i]}"\n' for i, n in enumerate(names)) +
                  '\n[colors.bright]\n' + ''.join(f'{n} = "{a[i + 8]}"\n' for i, n in enumerate(names)))
            s = {'name': title, 'background': r['bg'], 'foreground': r['fg'], 'cursorColor': p['blue2'],
                 'selectionBackground': r['selection']}
            for i, n in enumerate(['black', 'red', 'green', 'yellow', 'blue', 'purple', 'cyan', 'white']):
                s[n] = a[i]
                s['bright' + n.capitalize()] = a[i + 8]
            wt['schemes'].append(s)
    write('extras/windows-terminal/darkfiber.json', json.dumps(wt, indent=2) + '\n')

    for v in VARIANTS:
        d = data[v]['dark']
        print(f'{v:7s}', d['blue0'], d['blue1'], d['blue2'], d['cyan']['base'], '| light', data[v]['light']['blue1'])


if __name__ == '__main__':
    main()
