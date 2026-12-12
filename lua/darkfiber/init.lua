local M = {}

---Every variant, in display order. `frost` is plain Darkfiber.
M.variants = { 'frost', 'red', 'orange', 'yellow', 'green', 'blue', 'purple', 'grey' }

function M.colorscheme_name(variant)
    return (variant == 'frost' or not variant) and 'darkfiber' or ('darkfiber-' .. variant)
end

---@param options? DarkfiberOptions
function M.setup(options)
    require('darkfiber.config').setup(options)
end

---Load a variant. Follows 'background': dark by default, light when
---`vim.o.background == 'light'`.
---@param variant? string defaults to 'frost' (plain Darkfiber)
function M.load(variant)
    variant = variant or 'frost'
    local mode = vim.o.background == 'light' and 'light' or 'dark'

    if vim.g.colors_name then vim.cmd('hi clear') end
    vim.o.termguicolors = true

    require('darkfiber.colors').build(variant, mode)
    local G = require('darkfiber.groups')
    require('darkfiber.utils').apply_highlights(G.get_groups())
    G.set_term_colors()

    vim.o.background = mode
    vim.g.colors_name = M.colorscheme_name(variant)
end

---The live palette of the loaded variant (read-only use, please).
function M.palette()
    return require('darkfiber.colors')
end

return M
