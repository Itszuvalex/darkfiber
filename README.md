# Darkfiber

A Neovim colorscheme in seven hues and a grey, each with a dark and a light mode, plus
matching terminal, CSS and JSON palettes.

Built on [Nord](https://www.nordtheme.com) and
[nordic.nvim](https://github.com/AlexvZyl/nordic.nvim); [Credits](#credits) says
exactly what comes from where.

**Live preview:** https://itszuvalex.github.io/darkfiber/

![Darkfiber, dark and light](docs/img/darkfiber.svg)

## Variants

| | Colorscheme | Hero | Keywords |
|---|---|---|---|
| ![](docs/img/darkfiber-swatch.svg) | `darkfiber` | frost blues, deep to icy | orange |
| ![](docs/img/darkfiber-red-swatch.svg) | `darkfiber-red` | crimson, coral, rose | teal |
| ![](docs/img/darkfiber-orange-swatch.svg) | `darkfiber-orange` | ember, copper, apricot | frost blue |
| ![](docs/img/darkfiber-yellow-swatch.svg) | `darkfiber-yellow` | lemon, gold, amber | periwinkle |
| ![](docs/img/darkfiber-green-swatch.svg) | `darkfiber-green` | sage, mint, teal | rose |
| ![](docs/img/darkfiber-blue-swatch.svg) | `darkfiber-blue` | cobalt, azure, sky | coral |
| ![](docs/img/darkfiber-purple-swatch.svg) | `darkfiber-purple` | violet, lilac, orchid | mint |
| ![](docs/img/darkfiber-grey-swatch.svg) | `darkfiber-grey` | frost blues, on true grays | orange |

Swatches: deep, mid, light and neighbor hero shades, then the keyword color.
Every variant has a light mode: `:set background=light`.

<details>
<summary>Previews of every variant</summary>

![Darkfiber Red](docs/img/darkfiber-red.svg)
![Darkfiber Orange](docs/img/darkfiber-orange.svg)
![Darkfiber Yellow](docs/img/darkfiber-yellow.svg)
![Darkfiber Green](docs/img/darkfiber-green.svg)
![Darkfiber Blue](docs/img/darkfiber-blue.svg)
![Darkfiber Purple](docs/img/darkfiber-purple.svg)
![Darkfiber Grey](docs/img/darkfiber-grey.svg)

</details>

### How the hues are built

- The frost is a family, not one color: `blue0` deep, `blue1` mid, `blue2`
  lighter and shifted toward cyan, and `cyan` a neighboring hue. Each hero copies
  that shape in OKLCH, so lightness and contrast match across variants.
- The hero drives functions (`blue2`), comments (`blue1`), properties (`cyan`)
  and the current line number. Foregrounds and borders take a faint tint of it,
  the way the originals are tinted blue.
- Keywords get their own color, roughly opposite the hero: teal, frost blue,
  periwinkle, rose, coral and mint. Plain Darkfiber keeps nordic.nvim's warm
  orange keywords. When a hero lands on an Aurora color that a syntax role uses
  (red macros, yellow types, green strings, purple constants), that role takes
  the orange the keywords freed. Diagnostic and git colors never move.
- Grey is plain Darkfiber with the blue taken out of its grays. Every
  background, border and text gray becomes a true gray of the same OKLCH
  lightness; the frost accents and orange keywords stay.
- Light mode inverts the neutrals to Snow Storm and pulls every accent down to
  a lightness that reads on it.

## Install

### Neovim

With [lazy.nvim](https://github.com/folke/lazy.nvim):

```lua
{
    'Itszuvalex/darkfiber',
    lazy = false,
    priority = 1000,
    config = function()
        require('darkfiber').setup({})
        vim.cmd.colorscheme('darkfiber') -- or darkfiber-orange, darkfiber-red, ...
    end,
}
```

For [lualine](https://github.com/nvim-lualine/lualine.nvim): `theme = 'darkfiber'`.

`setup()` takes nordic.nvim's options, so an existing nordic config mostly
carries over:

```lua
require('darkfiber').setup({
    italic_comments = true,
    bold_keywords = false,
    transparent = { bg = false, float = false },
    -- Same hooks as nordic.nvim:
    on_palette = function(palette) end,   -- base colors
    after_palette = function(palette) end, -- derived colors (bg, fg, diff, ...)
    on_highlight = function(highlights, palette) end,
})
```

`require('darkfiber').palette()` returns the loaded variant's live palette.

### Terminals and other apps

Generated files live in [`extras/`](extras):

| Target | File |
|---|---|
| Ghostty | `extras/ghostty/darkfiber[-hue][-light]` |
| kitty | `extras/kitty/*.conf` |
| Alacritty | `extras/alacritty/*.toml` |
| Windows Terminal | `extras/windows-terminal/darkfiber.json` (all schemes) |
| CSS | `extras/css/darkfiber[-hue].css`, or `darkfiber-all.css` for every variant |
| JSON | `extras/json/darkfiber.json`: raw palette, semantic roles and ANSI colors |
| Zed | `extras/zed/`: an extension with all 16 themes (copy `themes/darkfiber.json` to `~/.config/zed/themes/`) |
| Claude (desktop and mobile apps) | `extras/claude/`: a mod with all 8 variants, light and dark. Install with `/plugin install darkfiber --marketplace Itszuvalex/darkfiber`, switch with `/darkfiber <variant>` |
| VS Code | Search **Darkfiber** in Extensions, or see the [Marketplace](https://marketplace.visualstudio.com/items?itemName=Itszuvalex.darkfiber) or [Open VSX](https://open-vsx.org/extension/Itszuvalex/darkfiber) (Cursor, VSCodium, Windsurf). Source in `extras/vscode/` |
| bat / delta | `extras/bat/*.tmTheme` (`bat cache --build` after copying into `$(bat --config-dir)/themes`) |
| zsh | `extras/zsh/*.zsh`: zsh-syntax-highlighting and autosuggestion styles, plus fzf colors |
| fzf | `extras/fzf/*.txt`: a `--color=` string |
| starship | `extras/starship/*.toml`: `[palettes.darkfiber]`, with Catppuccin's color names so its presets work |
| zellij | `extras/zellij/*.kdl` |
| btop | `extras/btop/*.theme` |
| Hyprland / hyprlock | `extras/hyprland/*.conf`: `$variables`, with Catppuccin names so its hyprlock layout works |

The Zed, VS Code, bat and shell themes are generated from Neovim's own highlights, so a
keyword, string or command is the same color everywhere.

Terminal palettes keep frost blue and cyan for ANSI blue and cyan so CLI tools
keep their meaning; the hero shows in the cursor and selection.

The CSS exposes one custom property per role (`--df-bg`, `--df-fg`,
`--df-accent`, `--df-keyword`, `--df-error`, ...):

Copy `extras/css/darkfiber-all.css` into your site, then:

```html
<html data-darkfiber="orange"> <!-- light mode follows the OS; force with data-darkfiber-mode="light" -->
<link rel="stylesheet" href="darkfiber-all.css">
<style>body { background: var(--df-bg); color: var(--df-fg); }</style>
```

The [site's install section](https://itszuvalex.github.io/darkfiber/#install) also has a
jsDelivr link pinned to a commit, with an integrity hash, if you'd rather not copy the file.

## Development

Colors come from one script. Edit `palette/gen.py`, then:

```sh
python palette/gen.py                       # palettes.lua + extras/
nvim --headless --clean --cmd "set rtp^=." -l scripts/dump_highlights.lua build/highlights.json
python scripts/build_site.py build/highlights.json   # docs/ site + README images
python scripts/build_extras.py build/highlights.json # Zed, VS Code, bat, zsh, fzf, starship, zellij, btop, Hyprland
```

`dump_highlights.lua` loads every variant in both modes and fails if any
errors, so it doubles as the test.

## Credits

- **[Nord](https://www.nordtheme.com)** by Sven Greb (Arctic Ice Studio), MIT.
  The base palette: Polar Night grays, Snow Storm whites, Frost and Aurora.
  Plain `darkfiber` keeps Nord's Frost unchanged.
- **[nordic.nvim](https://github.com/AlexvZyl/nordic.nvim)** by Alexander van
  Zyl, MIT. Darkfiber began as a nordic.nvim config. Its extended palette
  (extra blacks and shades), option names, and its native, Tree-sitter,
  terminal and plugin highlight groups are adapted here; each adapted file says
  so at the top.
- Darkfiber adds the hue families, light modes, the keyword and collision
  rules, its own defaults (darker background, comments in the hero's mid tone,
  lifted floats), and the exports.

Both upstream licenses are reproduced in [LICENSE](LICENSE).
