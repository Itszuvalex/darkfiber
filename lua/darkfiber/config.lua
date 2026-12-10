-- Options mirror nordic.nvim's, so a nordic setup() table mostly carries over.
local M = {}

---@class DarkfiberOptions
local defaults = {
    -- Change base colors before the extended palette is derived.
    on_palette = function(palette) end,
    -- Change the extended palette (bg, fg, diff, diagnostics, ...).
    after_palette = function(palette) end,
    -- Change highlight groups just before they are applied.
    on_highlight = function(highlights, palette) end,
    bold_keywords = false,
    italic_comments = true,
    transparent = { bg = false, float = false },
    bright_border = false,
    -- Use the less blue-tinted default foreground.
    reduced_blue = true,
    swap_backgrounds = false,
    cursorline = { bold = false, bold_number = true, theme = 'dark', blend = 0.85 },
    integrations = {
        dashboard = true,
        diff_view = true,
        gitsigns = true,
        indent_blankline = true,
        lazy = true,
        leap = true,
        lsp_saga = true,
        mini = true,
        neo_tree = true,
        neorg = true,
        noice = true,
        notify = true,
        nvim_cmp = true,
        blink_cmp = true,
        nvim_dap = true,
        nvim_tree = true,
        rainbow_delimiters = true,
        telescope = true,
        treesitter = true,
        treesitter_context = true,
        trouble = true,
        vimtex = true,
        visual_whitespace = true,
        which_key = true,
    },
    noice = { style = 'classic' },
    telescope = { style = 'flat' },
    leap = { dim_backdrop = false },
    ts_context = { dark_background = true },
}

M.options = vim.deepcopy(defaults)

---@param options? DarkfiberOptions
function M.setup(options)
    M.options = vim.tbl_deep_extend('force', vim.deepcopy(defaults), options or {})
end

return M
