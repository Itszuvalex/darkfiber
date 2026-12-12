"""Build the GitHub Pages site (docs/) and the README preview images.

  nvim --headless --clean --cmd "set rtp^=." -l scripts/dump_highlights.lua build/highlights.json
  python scripts/build_site.py build/highlights.json

Every color in the previews is what Neovim resolved after loading the scheme.
"""
import base64, hashlib, html, json, os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HL = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'build', 'highlights.json')))
DATA = json.load(open(os.path.join(ROOT, 'extras', 'json', 'darkfiber.json')))
VARIANTS = list(DATA['variants'])
NEUTRAL = {'grey'}  # variants on true grays; see palette/gen.py

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from snippets import SNIPPETS  # noqa: E402

ROLE = {'c': 'Comment', 'k': 'Keyword', 'f': 'Function', 't': 'Type', 'n': 'Number', 'cn': 'Constant',
        's': 'String', 'm': 'Macro', 'a': '@attribute', 'mod': '@module', 'p': '@property',
        'pa': '@parameter', 'sb': '@variable.builtin', 'd': 'Delimiter', 'o': 'Operator', 'sp': 'Special',
        'tg': '@tag', 'ta': '@tag.attribute'}
TOK = re.compile(r'«(\w+)\|(.*?)»')


def tokens(text):
    """-> (lines of [role, text] pairs, index of the cursor line)."""
    lines, cursor = [], 0
    for n, ln in enumerate(text.split('\n')):
        if ln.startswith('«cur|»'):
            cursor, ln = n, ln[len('«cur|»'):]
        out, i = [], 0
        for m in TOK.finditer(ln):
            if m.start() > i:
                out.append(['', ln[i:m.start()]])
            out.append([m.group(1), m.group(2)])
            i = m.end()
        if i < len(ln):
            out.append(['', ln[i:]])
        lines.append(out)
    return lines, cursor


SNIPS = {k: dict(v, **dict(zip(('lines', 'cursor'), tokens(v['text'])))) for k, v in SNIPPETS.items()}
for v in SNIPS.values():
    del v['text']
LINES, CURSOR = SNIPS['rust']['lines'], SNIPS['rust']['cursor']  # README images use Rust
KEEP = sorted(set(ROLE.values()) | {'Normal', 'LineNr', 'CursorLineNr', 'CursorLine', 'Search', 'StatusLine', 'NormalFloat', 'EndOfBuffer', 'NonText'})


def slim(v, m):
    h = HL[v][m]['hl']
    return {g: h.get(g, {}) for g in KEEP}


def write(rel, text):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)


# ---------- README images (SVG, renders on GitHub) ----------
def pane_svg(v, m, x0, w):
    h = HL[v][m]['hl']
    fg = lambda g: h.get(g, {}).get('fg') or h['Normal']['fg']
    lh, top = 20, 40
    H = top + lh * len(LINES) + 34
    parts = [f'<rect x="{x0}" y="0" width="{w}" height="{H}" rx="10" fill="{h["Normal"]["bg"]}"/>',
             f'<text x="{x0 + 16}" y="24" fill="{fg("LineNr")}" font-size="12">{DATA["variants"][v]["modes"][m]["id"]}</text>']
    for i, toks in enumerate(LINES):
        y = top + lh * i + 14
        if i == CURSOR:
            parts.append(f'<rect x="{x0}" y="{y - 14}" width="{w}" height="{lh}" fill="{h["CursorLine"]["bg"]}"/>')
        num = fg('CursorLineNr' if i == CURSOR else 'LineNr')
        parts.append(f'<text x="{x0 + 34}" y="{y}" fill="{num}" text-anchor="end">{i + 1}</text>')
        spans = []
        for r, t in toks:
            g = h.get(ROLE[r], {}) if r else {}
            style = ' font-style="italic"' if g.get('italic') else ''
            spans.append(f'<tspan fill="{g.get("fg") or h["Normal"]["fg"]}"{style}>{html.escape(t)}</tspan>')
        parts.append(f'<text x="{x0 + 48}" y="{y}" xml:space="preserve">{"".join(spans)}</text>')
    return parts, H


def preview_svg(v):
    w = 560
    a, H = pane_svg(v, 'dark', 0, w)
    b, _ = pane_svg(v, 'light', w + 20, w)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{2 * w + 20}" height="{H}" viewBox="0 0 {2 * w + 20} {H}" '
            f'font-family="JetBrains Mono, Cascadia Code, Menlo, Consolas, monospace" font-size="13">'
            + ''.join(a + b) + '</svg>\n')


def swatch_svg(v):
    p = DATA['variants'][v]['modes']['dark']['palette']
    cols = [p['blue0'], p['blue1'], p['blue2'], p['cyan']['base'], (p.get('keyword') or p['orange'])['base']]
    s = 28
    rects = ''.join(f'<rect x="{i * (s + 4)}" y="0" width="{s}" height="{s}" rx="5" fill="{c}"/>' for i, c in enumerate(cols))
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{len(cols) * (s + 4) - 4}" height="{s}">{rects}</svg>\n'


for v in VARIANTS:
    sid = DATA['variants'][v]['modes']['dark']['id']
    write(f'docs/img/{sid}.svg', preview_svg(v))
    write(f'docs/img/{sid}-swatch.svg', swatch_svg(v))

# ---------- Site ----------
os.makedirs(os.path.join(ROOT, 'docs'), exist_ok=True)
shutil.copy(os.path.join(ROOT, 'extras', 'css', 'darkfiber-all.css'), os.path.join(ROOT, 'docs', 'darkfiber.css'))
site = {
    'snippets': SNIPS, 'role': ROLE, 'rows': max(len(v['lines']) for v in SNIPS.values()),
    # A strand's and chip's color, per page mode: the hero hue (the same in
    # both), or for a neutral variant (grey shares frost's accents) its bright
    # text in that mode, so it reads as grey on either page.
    'variants': [{'key': v, 'title': DATA['variants'][v]['title'], 'about': DATA['variants'][v]['description'],
                  'hue': {m: DATA['variants'][v]['modes'][m if v in NEUTRAL else 'dark']['roles']['fg_bright' if v in NEUTRAL else 'accent_light']
                          for m in ('dark', 'light')},
                  'modes': {m: {'id': DATA['variants'][v]['modes'][m]['id'], 'hl': slim(v, m),
                                'roles': DATA['variants'][v]['modes'][m]['roles']} for m in ('dark', 'light')}}
                 for v in VARIANTS],
}
tpl = open(os.path.join(ROOT, 'scripts', 'site.tpl.html'), encoding='utf-8').read()
page = tpl.replace('/*DATA*/', json.dumps(site, ensure_ascii=False, separators=(',', ':')))
# The CSS install snippet links a jsDelivr copy pinned to the last commit that
# changed the file, with an integrity hash of the file as committed there.
import subprocess
_css = 'extras/css/darkfiber-all.css'
_rev = subprocess.run(['git', '-C', ROOT, 'log', '-1', '--format=%H', '--', _css], capture_output=True, text=True, check=True).stdout.strip()
_blob = subprocess.run(['git', '-C', ROOT, 'show', f'{_rev}:{_css}'], capture_output=True, check=True).stdout
page = (page.replace('/*CSS_URL*/', f'https://cdn.jsdelivr.net/gh/Itszuvalex/darkfiber@{_rev}/{_css}')
            .replace('/*CSS_SRI*/', 'sha384-' + base64.b64encode(hashlib.sha384(_blob).digest()).decode()))
# Lock the page down: the one inline script by hash, nothing loaded from other
# origins but Google Fonts. Inline styles stay allowed because the previews color spans with them.
scripts = re.findall(r'<script>(.*?)</script>', page, re.S)
hashes = ' '.join("'sha256-%s'" % base64.b64encode(hashlib.sha256(s.encode()).digest()).decode() for s in scripts)
csp = ("default-src 'none'; script-src %s; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
       "img-src 'self' data:; font-src https://fonts.gstatic.com; connect-src 'none'; base-uri 'none'; "
       "form-action 'none'" % hashes)
write('docs/index.html', page.replace('/*CSP*/', csp))
write('docs/.nojekyll', '')
print('site: docs/index.html,', len(VARIANTS), 'variants')
