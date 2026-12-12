"""Editor and shell themes generated from Neovim's own highlights.

Usage: python scripts/build_extras.py build/highlights.json

Reads the highlight dump (scripts/dump_highlights.lua) and the palette roles
(extras/json/darkfiber.json, from palette/gen.py), so every target colors a
token exactly the way Neovim does, collision remaps included. Writes:

  extras/zed/            Zed extension: extension.toml + themes/darkfiber.json
  extras/zsh/<id>.zsh    zsh-syntax-highlighting + zsh-autosuggestions styles
  extras/fzf/<id>.txt    an fzf --color string
  extras/starship/<id>.toml  a [palettes.darkfiber] block (Catppuccin names too)
  extras/zellij/<id>.kdl zellij theme
  extras/btop/<id>.theme btop theme
  extras/hyprland/<id>.conf  $variables for Hyprland/hyprlock (Catppuccin names too)
  extras/vscode/         VS Code extension: package.json + themes/<id>-color-theme.json
  extras/bat/<id>.tmTheme  TextMate theme for bat (and delta, Sublime)
"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
VARIANTS = ['frost', 'red', 'orange', 'yellow', 'green', 'blue', 'purple', 'grey']
MODES = ['dark', 'light']


def write(rel, text):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)


def rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def blend(fg, bg, a):
    f, b = rgb(fg), rgb(bg)
    return '#%02X%02X%02X' % tuple(round(x * a + y * (1 - a)) for x, y in zip(f, b))


def contrast(a, b):
    def lum(h):
        def lin(c):
            c /= 255
            return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
        r, g, b_ = rgb(h)
        return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b_)
    x, y = sorted((lum(a), lum(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


def soft(r, a, floor):
    """fg blended toward the panel background, kept at `floor`:1 or better on it.
    Secondary UI text (file trees, inactive tabs, status bars): quieter than
    fg but clearly brighter than ignored/hidden, which use the `muted` role."""
    while True:
        c = blend(r['fg'], r['bg_dark'], a)
        if contrast(c, r['bg_dark']) >= floor or a >= 1:
            return c
        a += 0.02


def alpha(h, a):
    return h.upper() + '%02X' % round(a * 255)


class Theme:
    """One scheme: highlight lookups with fallbacks, plus palette roles."""

    def __init__(self, hl, roles, ansi, sid, mode):
        self.hl, self.r, self.ansi, self.id, self.mode = hl, roles, ansi, sid, mode

    def fg(self, *groups):
        for g in groups:
            x = self.hl.get(g)
            if isinstance(x, dict) and x.get('fg'):
                return x['fg']
        return self.r['fg']

    def bg(self, *groups):
        for g in groups:
            x = self.hl.get(g)
            if isinstance(x, dict) and x.get('bg'):
                return x['bg']
        return self.r['bg']

    def style(self, g):
        x = self.hl.get(g)
        return x if isinstance(x, dict) else {}


# ---------- Zed ----------

# Zed syntax capture -> Neovim groups, first match wins.
ZED_SYNTAX = {
    'attribute': ['@attribute'],
    'boolean': ['@boolean'],
    'comment': ['@comment'],
    'comment.doc': ['@comment.documentation', '@comment'],
    'constant': ['@constant'],
    'constructor': ['@constructor'],
    'embedded': ['@none', 'Normal'],
    'emphasis': ['@markup.italic'],
    'emphasis.strong': ['@markup.strong'],
    'enum': ['@type'],
    'function': ['@function'],
    'hint': ['DiagnosticHint'],
    'keyword': ['@keyword'],
    'label': ['@label'],
    'link_text': ['@markup.link'],
    'link_uri': ['@markup.link.url', '@markup.link'],
    'number': ['@number'],
    'operator': ['@operator'],
    'preproc': ['@keyword.directive', '@function.macro'],
    'primary': ['Normal'],
    'property': ['@property'],
    'punctuation': ['@punctuation.delimiter'],
    'punctuation.bracket': ['@punctuation.bracket'],
    'punctuation.delimiter': ['@punctuation.delimiter'],
    'punctuation.list_marker': ['@markup.list'],
    'punctuation.special': ['@punctuation.special'],
    'string': ['@string'],
    'string.escape': ['@string.escape'],
    'string.regex': ['@string.regexp'],
    'string.special': ['@string.special', '@string.escape'],
    'string.special.symbol': ['@string.special.symbol', '@constant'],
    'tag': ['@tag'],
    'text.literal': ['@markup.raw'],
    'title': ['@markup.heading', 'Title'],
    'type': ['@type'],
    'variable': ['@variable'],
    'variable.special': ['@variable.builtin'],
    'variant': ['@constant'],
}


def zed_theme(t, title):
    r, a = t.r, t.ansi
    names = ['black', 'red', 'green', 'yellow', 'blue', 'magenta', 'cyan', 'white']
    sel = t.bg('Visual')
    s = {
        'background': r['surface'],
        'border': r['border'],
        'border.variant': r['surface_alt'],
        'border.focused': r['accent'],
        'border.selected': r['accent'],
        'border.transparent': '#00000000',
        'border.disabled': r['surface_alt'],
        'elevated_surface.background': r['surface'],
        'surface.background': r['surface'],
        'element.background': r['surface'],
        'element.hover': r['surface_alt'],
        'element.active': blend(r['accent'], r['surface'], 0.25),
        'element.selected': r['surface_alt'],
        'element.disabled': r['surface'],
        'drop_target.background': alpha(r['accent'], 0.2),
        'ghost_element.background': '#00000000',
        'ghost_element.hover': r['surface_alt'],
        'ghost_element.active': blend(r['accent'], r['surface'], 0.25),
        'ghost_element.selected': r['surface_alt'],
        'ghost_element.disabled': '#00000000',
        'text': r['fg'],
        # Zed draws file-tree entries in text.muted; it must stay well apart
        # from ignored/hidden (muted), or every file looks gitignored.
        'text.muted': soft(r, 0.78, 4.5),
        'text.placeholder': soft(r, 0.6, 3.0),
        'text.disabled': r['muted'],
        'text.accent': r['accent_light'],
        'icon': r['fg'],
        'icon.muted': soft(r, 0.78, 4.5),
        'icon.disabled': r['muted'],
        'icon.placeholder': soft(r, 0.6, 3.0),
        'icon.accent': r['accent_light'],
        'status_bar.background': r['bg_dark'],
        'title_bar.background': r['bg_dark'],
        'title_bar.inactive_background': r['bg_dark'],
        'toolbar.background': r['bg'],
        'tab_bar.background': r['bg_dark'],
        'tab.inactive_background': r['bg_dark'],
        'tab.active_background': r['bg'],
        'search.match_background': alpha(t.bg('Search'), 0.4),
        'panel.background': r['bg_dark'],
        'panel.focused_border': r['accent'],
        'pane.focused_border': r['accent'],
        'pane_group.border': r['surface_alt'],
        'scrollbar.thumb.background': alpha(r['muted'], 0.35),
        'scrollbar.thumb.hover_background': alpha(r['muted'], 0.6),
        'scrollbar.thumb.border': '#00000000',
        'scrollbar.track.background': '#00000000',
        'scrollbar.track.border': '#00000000',
        'editor.foreground': r['fg'],
        'editor.background': r['bg'],
        'editor.gutter.background': r['bg'],
        'editor.subheader.background': r['surface'],
        'editor.active_line.background': t.bg('CursorLine'),
        'editor.highlighted_line.background': t.bg('CursorLine'),
        'editor.line_number': t.fg('LineNr'),
        'editor.active_line_number': t.fg('CursorLineNr'),
        'editor.invisible': t.fg('NonText'),
        'editor.wrap_guide': alpha(r['border'], 0.5),
        'editor.active_wrap_guide': r['border'],
        'editor.indent_guide': alpha(r['border'], 0.5),
        'editor.indent_guide_active': r['border'],
        'editor.document_highlight.read_background': alpha(r['accent'], 0.18),
        'editor.document_highlight.write_background': alpha(r['accent'], 0.3),
        'editor.document_highlight.bracket_background': alpha(r['accent'], 0.25),
        'terminal.background': r['bg'],
        'terminal.foreground': r['fg'],
        'terminal.bright_foreground': r['fg_bright'],
        'terminal.dim_foreground': r['muted'],
        'link_text.hover': r['accent_light'],
        'conflict': r['orange'],
        'created': t.fg('GitSignsAdd'),
        'deleted': t.fg('GitSignsDelete'),
        'modified': t.fg('GitSignsChange'),
        'renamed': r['accent_light'],
        'error': r['error'],
        'warning': r['warning'],
        'info': r['info'],
        'hint': r['hint'],
        'success': r['success'],
        'predictive': r['muted'],
        'hidden': r['muted'],
        'ignored': r['muted'],
        'unreachable': r['muted'],
        'players': [{'cursor': r['accent_light'], 'background': r['accent_light'], 'selection': alpha(sel, 0.9)}]
                   + [{'cursor': c, 'background': c, 'selection': alpha(c, 0.25)}
                      for c in (r['orange'], r['green'], r['magenta'], r['yellow'], r['red'])],
    }
    for k in ('error', 'warning', 'info', 'hint', 'success', 'conflict', 'created', 'deleted', 'modified'):
        s[k + '.background'] = alpha(s[k], 0.12)
        s[k + '.border'] = alpha(s[k], 0.5)
    for i, n in enumerate(names):
        s[f'terminal.ansi.{n}'] = a[i]
        s[f'terminal.ansi.bright_{n}'] = a[i + 8]
        s[f'terminal.ansi.dim_{n}'] = blend(a[i], r['bg'], 0.7)
    syn = {}
    for cap, groups in ZED_SYNTAX.items():
        g = next((x for x in groups if isinstance(t.hl.get(x), dict) and (t.hl[x].get('fg') or len(groups) == 1)), groups[0])
        st = t.style(g)
        e = {'color': t.fg(*groups)}
        if st.get('italic'):
            e['font_style'] = 'italic'
        if st.get('bold'):
            e['font_weight'] = 700
        syn[cap] = e
    s['syntax'] = syn
    return {'name': title, 'appearance': t.mode, 'style': s}


# ---------- shell ----------

def zsh(t):
    f = lambda *g: 'fg=' + t.fg(*g)
    S = {
        'default': 'none',
        'unknown-token': 'fg=' + t.r['error'],
        'reserved-word': f('@keyword'),
        'alias': f('@function'),
        'suffix-alias': f('@function'),
        'global-alias': f('@function'),
        'builtin': f('@function.builtin', '@function'),
        'function': f('@function'),
        'command': f('@function'),
        'precommand': f('@keyword') + ',italic',
        'hashed-command': f('@function'),
        'commandseparator': f('@punctuation.delimiter', '@operator'),
        'autodirectory': f('Directory') + ',underline',
        'path': 'fg=' + t.r['fg'] + ',underline',
        'path_pathseparator': f('@punctuation.delimiter') + ',underline',
        'path_prefix': 'fg=' + t.r['fg'] + ',underline',
        'globbing': f('@string.regexp'),
        'history-expansion': f('@constant'),
        'single-hyphen-option': f('@property'),
        'double-hyphen-option': f('@property'),
        'back-quoted-argument': f('@function.macro'),
        'single-quoted-argument': f('@string'),
        'double-quoted-argument': f('@string'),
        'dollar-quoted-argument': f('@string'),
        'dollar-double-quoted-argument': f('@variable.builtin', '@constant'),
        'back-double-quoted-argument': f('@string.escape'),
        'back-dollar-quoted-argument': f('@string.escape'),
        'rc-quote': f('@string.escape'),
        'assign': 'fg=' + t.r['fg'],
        'redirection': f('@operator'),
        'comment': f('@comment') + (',italic' if t.style('@comment').get('italic') else ''),
        'named-fd': f('@number'),
        'numeric-fd': f('@number'),
        'arg0': f('@function'),
        'bracket-error': 'fg=' + t.r['error'] + ',bold',
        'bracket-level-1': f('@punctuation.bracket'),
        'cursor-matchingbracket': 'fg=' + t.r['pop'] + ',bold',
    }
    lines = [f'# Darkfiber ({t.id}) for zsh. Source after zsh-syntax-highlighting.',
             '# Generated by scripts/build_extras.py; do not edit.',
             'typeset -gA ZSH_HIGHLIGHT_STYLES']
    lines += [f"ZSH_HIGHLIGHT_STYLES[{k}]='{v}'" for k, v in S.items()]
    lines += [f"ZSH_AUTOSUGGEST_HIGHLIGHT_STYLE='fg={t.r["muted"]}'",
              f"export FZF_DEFAULT_OPTS=\"${{FZF_DEFAULT_OPTS:+$FZF_DEFAULT_OPTS }}{fzf(t)}\"", '']
    return '\n'.join(lines)


def fzf(t):
    r = t.r
    c = {'fg': r['fg'], 'bg': r['bg'], 'hl': r['pop'], 'fg+': r['fg_bright'], 'bg+': r['surface_alt'],
         'hl+': r['pop'], 'info': r['accent'], 'prompt': r['accent_light'], 'pointer': r['accent_light'],
         'marker': r['green'], 'spinner': r['accent_light'], 'header': r['keyword'], 'border': r['border'],
         'label': r['accent_light'], 'query': r['fg_bright'], 'gutter': r['bg'], 'separator': r['border'],
         'scrollbar': r['border']}
    return '--color=' + ','.join(f'{k}:{v}' for k, v in c.items())


def own_names(t):
    r = t.r
    return {'bg': r['bg'], 'bg_dark': r['bg_dark'], 'surface': r['surface'], 'surface_alt': r['surface_alt'],
           'fg': r['fg'], 'fg_bright': r['fg_bright'], 'muted': r['muted'], 'border': r['border'],
           'accent_deep': r['accent_deep'], 'accent': r['accent'], 'accent_light': r['accent_light'],
           'accent_alt': r['accent_alt'], 'keyword': r['keyword'], 'pop': r['pop'], 'red': r['red'],
           'orange': r['orange'], 'yellow': r['yellow'], 'green': r['green'], 'magenta': r['magenta'],
           'frost': r['frost'], 'on_accent': r['on_accent']}


def cat_names(t):
    """Catppuccin's color names mapped onto Darkfiber, so configs written for it
    (starship presets, the hyprlock layout) work by swapping the palette: hues
    by hue, with the hero taking the blues."""
    r, a = t.r, t.ansi
    return {'rosewater': a[9], 'flamingo': a[9], 'pink': a[13], 'mauve': r['magenta'], 'red': r['red'],
           'maroon': a[9], 'peach': r['orange'], 'yellow': r['yellow'], 'green': r['green'],
           'teal': r['accent_alt'], 'sky': a[14], 'sapphire': r['accent'], 'blue': r['accent_light'],
           'lavender': r['accent_light'], 'text': r['fg'], 'subtext1': r['fg'], 'subtext0': r['muted'],
           'overlay2': r['muted'], 'overlay1': r['muted'], 'overlay0': r['border'], 'surface2': r['border'],
           'surface1': r['surface_alt'], 'surface0': r['surface'], 'base': r['bg'], 'mantle': r['bg_dark'],
           'crust': r['bg_dark']}


def palette_names(t):
    cat = cat_names(t)
    return dict(cat, **{k: v for k, v in own_names(t).items() if k not in cat})


def hyprland(t):
    lines = [f'# Darkfiber ({t.id}) variables for Hyprland and hyprlock.',
             '# Catppuccin names included: source this in place of its <flavor>.conf.']
    for k, v in palette_names(t).items():
        h = v.lstrip('#').lower()
        lines += [f'${k} = rgb({h})', f'${k}Alpha = {h}']
    return '\n'.join(lines) + '\n'


def starship(t):
    pal = palette_names(t)
    body = '\n'.join(f"{k} = '{v}'" for k, v in pal.items())
    return (f'# Darkfiber ({t.id}) palette for starship. Set palette = "darkfiber".\n'
            '# Catppuccin color names are included so presets written for it work unchanged.\n'
            f'[palettes.darkfiber]\n{body}\n')


def zellij(t):
    r, a = t.r, t.ansi
    c = {'fg': r['fg'], 'bg': r['surface_alt'], 'black': r['bg_dark'], 'red': r['red'], 'green': r['green'],
         'yellow': r['yellow'], 'blue': r['accent'], 'magenta': r['magenta'], 'cyan': r['accent_light'],
         'white': r['fg_bright'], 'orange': r['orange']}
    body = '\n'.join(f'        {k} "{v}"' for k, v in c.items())
    return f'// Darkfiber ({t.id}) for zellij\nthemes {{\n    {t.id} {{\n{body}\n    }}\n}}\n'


def btop(t):
    r = t.r
    c = {
        'main_bg': r['bg'], 'main_fg': r['fg'], 'title': r['fg_bright'], 'hi_fg': r['accent_light'],
        'selected_bg': r['surface_alt'], 'selected_fg': r['fg_bright'], 'inactive_fg': r['border'],
        'graph_text': r['muted'], 'meter_bg': r['surface_alt'], 'proc_misc': r['accent_light'],
        'cpu_box': r['accent'], 'mem_box': r['green'], 'net_box': r['magenta'], 'proc_box': r['accent_alt'],
        'div_line': r['border'],
        'temp_start': r['green'], 'temp_mid': r['yellow'], 'temp_end': r['red'],
        'cpu_start': r['accent_deep'], 'cpu_mid': r['accent'], 'cpu_end': r['accent_light'],
        'free_start': r['green'], 'free_mid': r['green'], 'free_end': r['green'],
        'cached_start': r['accent_alt'], 'cached_mid': r['accent_alt'], 'cached_end': r['accent_alt'],
        'available_start': r['yellow'], 'available_mid': r['yellow'], 'available_end': r['yellow'],
        'used_start': r['orange'], 'used_mid': r['orange'], 'used_end': r['red'],
        'download_start': r['accent_deep'], 'download_mid': r['accent'], 'download_end': r['accent_light'],
        'upload_start': r['magenta'], 'upload_mid': r['orange'], 'upload_end': r['red'],
        'process_start': r['accent'], 'process_mid': r['accent_light'], 'process_end': r['pop'],
    }
    return f'# Darkfiber ({t.id}) for btop\n' + ''.join(f'theme[{k}]="{v}"\n' for k, v in c.items())


# ---------- TextMate: VS Code and bat ----------

# (scopes, Neovim groups). Later, more specific scopes win in both editors.
TM_RULES = [
    (['comment', 'punctuation.definition.comment'], ['@comment']),
    (['string', 'punctuation.definition.string'], ['@string']),
    (['constant.character.escape', 'constant.character.format.placeholder'], ['@string.escape']),
    (['string.regexp'], ['@string.regexp']),
    (['constant.numeric'], ['@number']),
    (['constant.language', 'constant.other', 'variable.other.constant', 'variable.other.enummember',
      'support.constant'], ['@constant']),
    (['constant.language.boolean'], ['@boolean']),
    (['keyword', 'storage.type', 'storage.modifier', 'keyword.control', 'keyword.other'], ['@keyword']),
    (['keyword.operator', 'punctuation.separator.key-value'], ['@operator']),
    (['keyword.operator.new', 'keyword.operator.expression', 'keyword.operator.logical.python',
      'keyword.operator.wordlike'], ['@keyword']),
    (['entity.name.function', 'support.function', 'meta.function-call.generic',
      'entity.name.function.member'], ['@function']),
    (['entity.name.function.macro', 'entity.name.function.preprocessor', 'support.function.macro'],
     ['@function.macro']),
    (['entity.name.type', 'entity.name.class', 'entity.name.struct', 'entity.name.enum', 'entity.name.interface',
      'support.type', 'support.class', 'entity.other.inherited-class', 'storage.type.primitive',
      'storage.type.built-in', 'storage.type.numeric', 'storage.type.java', 'entity.name.type.numeric',
      'entity.name.type.primitive'], ['@type']),
    (['entity.name.namespace', 'entity.name.module', 'entity.name.package', 'storage.modifier.import',
      'storage.modifier.package'], ['@module']),
    (['variable', 'meta.definition.variable', 'variable.other.readwrite'], ['@variable']),
    (['variable.parameter'], ['@variable.parameter']),
    (['variable.language', 'variable.language.this', 'variable.language.self', 'variable.language.special.self'],
     ['@variable.builtin']),
    (['variable.other.property', 'variable.other.object.property', 'support.variable.property', 'entity.name.field',
      'variable.other.member', 'meta.object-literal.key'], ['@property']),
    (['meta.attribute', 'meta.decorator', 'entity.name.function.decorator', 'storage.type.annotation',
      'punctuation.definition.annotation', 'punctuation.decorator', 'meta.annotation'], ['@attribute']),
    (['punctuation.separator', 'punctuation.terminator', 'punctuation.accessor', 'punctuation.separator.comma'],
     ['@punctuation.delimiter']),
    (['punctuation.section', 'punctuation.bracket', 'meta.brace', 'punctuation.definition.parameters',
      'punctuation.definition.block', 'punctuation.definition.arguments'], ['@punctuation.bracket']),
    (['punctuation.definition.template-expression', 'punctuation.section.embedded',
      'punctuation.definition.interpolation'], ['@punctuation.special']),
    (['entity.name.tag'], ['@tag']),
    (['entity.other.attribute-name'], ['@tag.attribute']),
    (['entity.name.label'], ['@label']),
    (['markup.heading', 'entity.name.section'], ['@markup.heading']),
    (['markup.bold'], ['@markup.strong']),
    (['markup.italic'], ['@markup.italic']),
    (['markup.inline.raw', 'markup.fenced_code', 'markup.raw'], ['@markup.raw']),
    (['markup.underline.link', 'string.other.link'], ['@markup.link.url', '@markup.link']),
    (['markup.list', 'punctuation.definition.list'], ['@markup.list']),
    (['markup.inserted'], ['GitSignsAdd']),
    (['markup.deleted'], ['GitSignsDelete']),
    (['markup.changed'], ['GitSignsChange']),
    (['invalid', 'invalid.illegal'], ['DiagnosticError']),
]

SEMANTIC = {
    'namespace': ['@module'], 'type': ['@type'], 'class': ['@type'], 'enum': ['@type'], 'interface': ['@type'],
    'struct': ['@type'], 'typeParameter': ['@type'], 'parameter': ['@variable.parameter'],
    'variable': ['@variable'], 'property': ['@property'], 'enumMember': ['@constant'],
    'function': ['@function'], 'method': ['@function'], 'macro': ['@function.macro'], 'keyword': ['@keyword'],
    'comment': ['@comment'], 'string': ['@string'], 'number': ['@number'], 'regexp': ['@string.regexp'],
    'operator': ['@operator'], 'decorator': ['@attribute'], 'label': ['@label'],
    'variable.readonly': ['@constant'], 'selfKeyword': ['@variable.builtin'], 'builtinType': ['@type'],
}


def tm_settings(t, groups):
    st = {}
    for g in groups:
        x = t.style(g)
        if x:
            break
    st['foreground'] = t.fg(*groups)
    fs = ' '.join(k for k in ('italic', 'bold') if x.get(k))
    if fs:
        st['fontStyle'] = fs
    return st


def vscode(t, title):
    r, a = t.r, t.ansi
    sel = t.bg('Visual')
    c = {
        'foreground': r['fg'], 'focusBorder': r['accent'], 'selection.background': alpha(sel, 0.9),
        'widget.shadow': '#00000044', 'descriptionForeground': r['muted'], 'errorForeground': r['error'],
        'icon.foreground': r['fg'], 'textLink.foreground': r['accent_light'], 'textLink.activeForeground': r['accent'],
        'editor.background': r['bg'], 'editor.foreground': r['fg'],
        'editorLineNumber.foreground': t.fg('LineNr'), 'editorLineNumber.activeForeground': t.fg('CursorLineNr'),
        'editorCursor.foreground': r['accent_light'], 'editor.lineHighlightBackground': t.bg('CursorLine'),
        'editor.lineHighlightBorder': '#00000000',
        'editor.selectionBackground': alpha(sel, 0.95), 'editor.inactiveSelectionBackground': alpha(sel, 0.5),
        'editor.selectionHighlightBackground': alpha(r['accent'], 0.18),
        'editor.wordHighlightBackground': alpha(r['accent'], 0.18),
        'editor.wordHighlightStrongBackground': alpha(r['accent'], 0.3),
        'editor.findMatchBackground': alpha(t.bg('Search'), 0.55),
        'editor.findMatchHighlightBackground': alpha(t.bg('Search'), 0.3),
        'editor.findMatchBorder': t.bg('Search'),
        'editorBracketMatch.background': alpha(r['accent'], 0.2), 'editorBracketMatch.border': r['border'],
        'editorWhitespace.foreground': t.fg('NonText'), 'editorIndentGuide.background1': alpha(r['border'], 0.5),
        'editorIndentGuide.activeBackground1': r['border'], 'editorRuler.foreground': alpha(r['border'], 0.5),
        'editorGutter.background': r['bg'],
        'editorGutter.addedBackground': t.fg('GitSignsAdd'), 'editorGutter.modifiedBackground': t.fg('GitSignsChange'),
        'editorGutter.deletedBackground': t.fg('GitSignsDelete'),
        'editorError.foreground': r['error'], 'editorWarning.foreground': r['warning'],
        'editorInfo.foreground': r['info'], 'editorHint.foreground': r['hint'],
        'editorWidget.background': r['surface'], 'editorWidget.border': r['border'],
        'editorSuggestWidget.background': r['surface'], 'editorSuggestWidget.border': r['border'],
        'editorSuggestWidget.selectedBackground': r['surface_alt'],
        'editorSuggestWidget.highlightForeground': r['pop'],
        'editorHoverWidget.background': r['surface'], 'editorHoverWidget.border': r['border'],
        'editorGroupHeader.tabsBackground': r['bg_dark'], 'editorGroup.border': r['surface_alt'],
        'tab.activeBackground': r['bg'], 'tab.inactiveBackground': r['bg_dark'], 'tab.border': r['bg_dark'],
        'tab.activeForeground': r['fg_bright'], 'tab.inactiveForeground': soft(r, 0.78, 4.5),
        'tab.activeBorderTop': r['accent_light'],
        'activityBar.background': r['bg_dark'], 'activityBar.foreground': r['fg'],
        'activityBar.inactiveForeground': soft(r, 0.78, 4.5), 'activityBarBadge.background': r['accent'],
        'activityBarBadge.foreground': r['on_accent'], 'activityBar.activeBorder': r['accent_light'],
        'sideBar.background': r['bg_dark'], 'sideBar.foreground': r['fg'], 'sideBar.border': r['bg_dark'],
        'sideBarTitle.foreground': r['fg_bright'], 'sideBarSectionHeader.background': r['bg_dark'],
        'list.activeSelectionBackground': r['surface_alt'], 'list.activeSelectionForeground': r['fg_bright'],
        'list.inactiveSelectionBackground': r['surface'], 'list.hoverBackground': r['surface'],
        'list.highlightForeground': r['pop'], 'list.focusOutline': r['accent'],
        'list.errorForeground': r['error'], 'list.warningForeground': r['warning'],
        'statusBar.background': r['bg_dark'], 'statusBar.foreground': soft(r, 0.78, 4.5), 'statusBar.border': r['bg_dark'],
        'statusBar.debuggingBackground': r['orange'], 'statusBar.debuggingForeground': r['on_accent'],
        'statusBar.noFolderBackground': r['bg_dark'], 'statusBarItem.remoteBackground': r['accent'],
        'statusBarItem.remoteForeground': r['on_accent'],
        'titleBar.activeBackground': r['bg_dark'], 'titleBar.activeForeground': r['fg'],
        'titleBar.inactiveBackground': r['bg_dark'], 'titleBar.inactiveForeground': r['muted'],
        'panel.background': r['bg_dark'], 'panel.border': r['surface_alt'],
        'panelTitle.activeForeground': r['fg_bright'], 'panelTitle.activeBorder': r['accent_light'],
        'panelTitle.inactiveForeground': r['muted'],
        'input.background': r['surface'], 'input.border': r['border'], 'input.foreground': r['fg'],
        'input.placeholderForeground': r['muted'], 'inputOption.activeBorder': r['accent'],
        'dropdown.background': r['surface'], 'dropdown.border': r['border'],
        'button.background': r['accent'], 'button.foreground': r['on_accent'],
        'button.hoverBackground': r['accent_light'],
        'button.secondaryBackground': r['surface_alt'], 'button.secondaryForeground': r['fg'],
        'badge.background': r['accent'], 'badge.foreground': r['on_accent'],
        'scrollbarSlider.background': alpha(r['muted'], 0.25), 'scrollbarSlider.hoverBackground': alpha(r['muted'], 0.4),
        'scrollbarSlider.activeBackground': alpha(r['muted'], 0.55),
        'progressBar.background': r['accent_light'],
        'quickInput.background': r['surface'], 'quickInputList.focusBackground': r['surface_alt'],
        'menu.background': r['surface'], 'menu.selectionBackground': r['surface_alt'],
        'notifications.background': r['surface'], 'notifications.border': r['border'],
        'peekView.border': r['accent'], 'peekViewEditor.background': r['bg_dark'],
        'peekViewResult.background': r['surface'], 'peekViewTitle.background': r['surface'],
        'gitDecoration.addedResourceForeground': t.fg('GitSignsAdd'),
        'gitDecoration.modifiedResourceForeground': t.fg('GitSignsChange'),
        'gitDecoration.deletedResourceForeground': t.fg('GitSignsDelete'),
        'gitDecoration.untrackedResourceForeground': r['green'],
        'gitDecoration.ignoredResourceForeground': r['muted'],
        'gitDecoration.conflictingResourceForeground': r['orange'],
        'diffEditor.insertedTextBackground': alpha(t.fg('GitSignsAdd'), 0.15),
        'diffEditor.removedTextBackground': alpha(t.fg('GitSignsDelete'), 0.15),
        'terminal.background': r['bg'], 'terminal.foreground': r['fg'],
        'terminalCursor.foreground': r['accent_light'],
        'breadcrumb.foreground': soft(r, 0.78, 4.5), 'breadcrumb.focusForeground': r['fg_bright'],
        'minimap.selectionHighlight': alpha(sel, 0.9),
    }
    names = ['Black', 'Red', 'Green', 'Yellow', 'Blue', 'Magenta', 'Cyan', 'White']
    for i, n in enumerate(names):
        c[f'terminal.ansi{n}'] = a[i]
        c[f'terminal.ansiBright{n}'] = a[i + 8]
    tok = [{'name': gs[0], 'scope': sc, 'settings': tm_settings(t, gs)} for sc, gs in TM_RULES]
    sem = {}
    for k, gs in SEMANTIC.items():
        st = tm_settings(t, gs)
        e = {'foreground': st['foreground']}
        if 'italic' in st.get('fontStyle', ''):
            e['italic'] = True
        if 'bold' in st.get('fontStyle', ''):
            e['bold'] = True
        sem[k] = e
    return {'$schema': 'vscode://schemas/color-theme', 'name': title,
            'type': t.mode, 'semanticHighlighting': True, 'colors': c,
            'tokenColors': tok, 'semanticTokenColors': sem}


def tmtheme(t, title):
    import plistlib
    r = t.r
    head = {'settings': {
        'background': r['bg'], 'foreground': r['fg'], 'caret': r['accent_light'],
        'lineHighlight': t.bg('CursorLine'), 'selection': t.bg('Visual'),
        'gutter': r['bg'], 'gutterForeground': t.fg('LineNr'), 'invisibles': t.fg('NonText'),
        'findHighlight': t.bg('Search'), 'findHighlightForeground': t.fg('Search'),
        'bracketsForeground': r['pop'], 'accent': r['accent_light']}}
    rules = [{'name': gs[0], 'scope': ', '.join(sc), 'settings': tm_settings(t, gs)} for sc, gs in TM_RULES]
    doc = {'name': title, 'author': 'Itszuvalex', 'semanticClass': 'theme.' + t.mode + '.' + t.id,
           'colorSpaceName': 'sRGB', 'settings': [head] + rules}
    return plistlib.dumps(doc, sort_keys=False).decode('utf-8')


def claude_variants(pal, zed):
    """extras/claude/hooks/variants.ts: the colors the Claude app mod feeds makeColors."""
    Z = {z['name']: z['style'] for z in zed}
    out = {}
    for vid in VARIANTS:
        v = pal['variants'][vid]
        e = {'title': v['title'], 'description': v['description']}
        for m in MODES:
            d = v['modes'][m]
            r, z = d['roles'], Z[v['title'] + (' Light' if m == 'light' else '')]
            e[m] = {'bg': r['bg'], 'bgDark': r['bg_dark'], 'surface': r['surface'], 'black2': d['palette']['black2'],
                    'fg': r['fg'], 'fgBright': r['fg_bright'], 'muted': z['text.muted'][:7],
                    'keyword': r['keyword'], 'red': r['red'], 'green': r['green'], 'yellow': r['yellow'],
                    'number': z['syntax']['number']['color'][:7],
                    'added': z['created'][:7], 'removed': z['deleted'][:7], 'modified': z['modified'][:7],
                    'conflict': z['conflict'][:7], 'merged': r['magenta']}
        out[vid] = e
    keys = "'bg'|'bgDark'|'surface'|'black2'|'fg'|'fgBright'|'muted'|'keyword'|'red'|'green'|'yellow'|'number'|'added'|'removed'|'modified'|'conflict'|'merged'"
    return ('// Generated by scripts/build_extras.py from extras/json and the Zed theme. Do not edit by hand.\n'
            f'export type Mode = Record<{keys}, string>\n'
            'export type Variant = { title: string; description: string; dark: Mode; light: Mode }\n\n'
            'export const VARIANTS = ' + json.dumps(out, indent=2) + ' as const satisfies Record<string, Variant>\n\n'
            'export type VariantId = keyof typeof VARIANTS\n')


def main():
    hl = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'build/highlights.json'), encoding='utf-8'))
    pal = json.load(open(os.path.join(ROOT, 'extras/json/darkfiber.json'), encoding='utf-8'))
    zed, vsc = [], []
    for v in VARIANTS:
        title = pal['variants'][v]['title']
        for m in MODES:
            M = pal['variants'][v]['modes'][m]
            t = Theme(hl[v][m]['hl'], M['roles'], M['ansi'], M['id'], m)
            zed.append(zed_theme(t, title + (' Light' if m == 'light' else '')))
            write(f'extras/zsh/{t.id}.zsh', zsh(t))
            write(f'extras/fzf/{t.id}.txt', fzf(t) + '\n')
            write(f'extras/starship/{t.id}.toml', starship(t))
            write(f'extras/zellij/{t.id}.kdl', zellij(t))
            write(f'extras/btop/{t.id}.theme', btop(t))
            write(f'extras/hyprland/{t.id}.conf', hyprland(t))
            name = title + (' Light' if m == 'light' else '')
            write(f'extras/vscode/themes/{t.id}-color-theme.json', json.dumps(vscode(t, name), indent=2) + '\n')
            write(f'extras/bat/{t.id}.tmTheme', tmtheme(t, name))
            vsc.append({'label': name, 'uiTheme': 'vs-dark' if m == 'dark' else 'vs',
                        'path': f'./themes/{t.id}-color-theme.json'})
    write('extras/zed/themes/darkfiber.json', json.dumps({
        '$schema': 'https://zed.dev/schema/themes/v0.2.0.json',
        'name': 'Darkfiber', 'author': 'Itszuvalex', 'themes': zed}, indent=2) + '\n')
    write('extras/zed/extension.toml', '''id = "darkfiber-theme"
name = "Darkfiber"
version = "0.2.0"
schema_version = 1
authors = ["Itszuvalex"]
description = "Seven hues on a Nord gray ground and one on true grays, each with a dark and a light mode."
repository = "https://github.com/Itszuvalex/darkfiber"
''')
    write('extras/vscode/package.json', json.dumps({
        'name': 'darkfiber', 'displayName': 'Darkfiber', 'publisher': 'Itszuvalex', 'version': '0.2.0',
        'description': 'Seven hues on a Nord gray ground and one on true grays, each with a dark and a light mode.',
        'license': 'MIT', 'repository': {'type': 'git', 'url': 'https://github.com/Itszuvalex/darkfiber'},
        'homepage': 'https://itszuvalex.github.io/darkfiber/',
        'bugs': {'url': 'https://github.com/Itszuvalex/darkfiber/issues'},
        'icon': 'icon.png', 'galleryBanner': {'color': pal['variants']['frost']['modes']['dark']['roles']['bg'], 'theme': 'dark'},
        'pricing': 'Free',
        'engines': {'vscode': '^1.70.0'}, 'categories': ['Themes'], 'keywords': ['dark', 'light', 'nord', 'neovim'],
        'contributes': {'themes': vsc}}, indent=2) + '\n')
    write('extras/vscode/LICENSE', open(os.path.join(ROOT, 'LICENSE'), encoding='utf-8').read())
    write('extras/vscode/README.md', vscode_readme(vsc))
    write('extras/vscode/CHANGELOG.md', '# Changelog\n\n## 0.2.0\n\nAdds Darkfiber Grey and Darkfiber Grey Light: plain Darkfiber on true grays, without the blue.\n\n## 0.1.0\n\nFirst release: seven hues, each with a dark and a light theme.\n')
    write('extras/vscode/.vscodeignore', '**\n!package.json\n!README.md\n!CHANGELOG.md\n!LICENSE\n!icon.png\n!themes/**\n')
    write('extras/zed/LICENSE', open(os.path.join(ROOT, 'LICENSE'), encoding='utf-8').read())
    write('extras/claude/hooks/variants.ts', claude_variants(pal, zed))
    write('extras/claude/LICENSE', open(os.path.join(ROOT, 'LICENSE'), encoding='utf-8').read())
    print(f'extras: {len(zed)} Zed and {len(vsc)} VS Code themes, {len(vsc)} each of zsh/fzf/starship/zellij/btop/hyprland/bat, {len(VARIANTS)} Claude looks')



def vscode_readme(vsc):
    """The Marketplace and Open VSX listing page. Images must be https links."""
    site = 'https://itszuvalex.github.io/darkfiber/'
    names = '\n'.join(f'- {t["label"]}' for t in vsc)
    return f"""# Darkfiber

Seven hues on a Nord gray ground and one on true grays, each with a dark and a light mode. The same
colors as the [Darkfiber Neovim colorscheme]({site}), built from its highlights.

![Darkfiber in VS Code]({site}img/extras/vscode.png)

## Themes

{names}

Pick one with **Preferences: Color Theme** (`Ctrl+K Ctrl+T`, or `Cmd+K Cmd+T` on macOS).

Plain Darkfiber keeps Nord's frost blue. The hue variants change the hero hue
that marks keywords, the cursor and the selection, and keep every other color.
Darkfiber Grey is plain Darkfiber with the blue taken out of the backgrounds,
borders and text.

## Elsewhere

Darkfiber also comes for Neovim, Zed, Claude, Ghostty, kitty, Alacritty, Windows
Terminal, bat, fzf, zsh, starship, zellij, btop, Hyprland and CSS. See the
[site]({site}) and the [repository](https://github.com/Itszuvalex/darkfiber).

## License

MIT. Built on [Nord](https://www.nordtheme.com/) by Arctic Ice Studio and
[nordic.nvim](https://github.com/AlexvZyl/nordic.nvim) by Alexander van Zyl, both MIT.
"""


main()
