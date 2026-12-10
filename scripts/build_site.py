"""Build the GitHub Pages site (docs/) and the README preview images.

  nvim --headless --clean --cmd "set rtp^=." -l scripts/dump_highlights.lua build/highlights.json
  python scripts/build_site.py build/highlights.json

Every color in the previews is what Neovim resolved after loading the scheme.
"""
import html, json, os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HL = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'build', 'highlights.json')))
DATA = json.load(open(os.path.join(ROOT, 'extras', 'json', 'darkfiber.json')))
VARIANTS = list(DATA['variants'])

SNIPPET = r'''«c|// Look up a color, falling back to the theme default.»
«k|use» «mod|std»«o|::»«mod|collections»«o|::»«t|HashMap»«d|;»

«k|const» «cn|DEFAULT»«d|:» «t|u32» «o|=» «n|0x1E222A»«d|;»

«a|#[derive(Debug, Clone)]»
«k|pub» «k|struct» «t|Palette» «d|{»
    «p|name»«d|:» «t|String»«d|,»
    «p|colors»«d|:» «t|HashMap»«d|<»«o|&»«sp|'static» «t|str»«d|,» «t|u32»«d|>,»
«d|}»

«k|impl» «t|Palette» «d|{»
    «k|pub» «k|fn» «f|get»«d|(»«o|&»«sb|self»«d|,» «pa|key»«d|:» «o|&»«t|str»«d|)» «o|->» «t|u32» «d|{»
        «k|match» «sb|self»«d|.»«p|colors»«d|.»«f|get»«d|(»«pa|key»«d|)» «d|{»
            «t|Some»«d|(»«o|&»c«d|)» «o|=>» c«d|,»
            «t|None» «o|=>» «d|{»
                «m|println!»«d|(»«s|"{}: no »«sp|{key}»«s|"»«d|,» «sb|self»«d|.»«p|name»«d|);»
                «cn|DEFAULT»
            «d|}»
        «d|}»
    «d|}»
«d|}»'''
ROLE = {'c': 'Comment', 'k': 'Keyword', 'f': 'Function', 't': 'Type', 'n': 'Number', 'cn': 'Constant',
        's': 'String', 'm': 'Macro', 'a': '@attribute', 'mod': '@module', 'p': '@property',
        'pa': '@parameter', 'sb': '@variable.builtin', 'd': 'Delimiter', 'o': 'Operator', 'sp': 'Special'}
CURSOR = 13
TOK = re.compile(r'«(\w+)\|(.*?)»')


def tokens():
    lines = []
    for ln in SNIPPET.split('\n'):
        out, i = [], 0
        for m in TOK.finditer(ln):
            if m.start() > i:
                out.append(['', ln[i:m.start()]])
            out.append([m.group(1), m.group(2)])
            i = m.end()
        if i < len(ln):
            out.append(['', ln[i:]])
        lines.append(out)
    return lines


LINES = tokens()
KEEP = sorted(set(ROLE.values()) | {'Normal', 'LineNr', 'CursorLineNr', 'CursorLine', 'Search', 'StatusLine', 'NormalFloat'})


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
    'lines': LINES, 'role': ROLE, 'cursor': CURSOR,
    'variants': [{'key': v, 'title': DATA['variants'][v]['title'], 'about': DATA['variants'][v]['description'],
                  'modes': {m: {'id': DATA['variants'][v]['modes'][m]['id'], 'hl': slim(v, m),
                                'roles': DATA['variants'][v]['modes'][m]['roles']} for m in ('dark', 'light')}}
                 for v in VARIANTS],
}
tpl = open(os.path.join(ROOT, 'scripts', 'site.tpl.html'), encoding='utf-8').read()
write('docs/index.html', tpl.replace('/*DATA*/', json.dumps(site, ensure_ascii=False, separators=(',', ':'))))
write('docs/.nojekyll', '')
print('site: docs/index.html,', len(VARIANTS), 'variants')
