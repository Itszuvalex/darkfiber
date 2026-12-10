-- The live palette. Highlight group files read fields from this table, so it is
-- rebuilt in place on every load. The derived fields follow nordic.nvim's
-- extended palette (MIT, Alexander van Zyl), plus Darkfiber's own defaults.
local U = require('darkfiber.utils')

local C = {}

-- Keys in palettes.lua that drive Darkfiber behaviour rather than colors.
local META = { frost = true, collides = true, keyword = true, pop = true, darkblack = true, float_bg = true, ink = true }

---@param variant string
---@param mode 'dark'|'light'
function C.build(variant, mode)
    for k, v in pairs(C) do
        if type(v) ~= 'function' then C[k] = nil end
    end
    local all = require('darkfiber.palettes')
    local P = all[variant] and all[variant][mode]
    assert(P, 'darkfiber: unknown variant ' .. tostring(variant))
    local O = require('darkfiber.config').options

    for k, v in pairs(P) do
        if not META[k] then C[k] = type(v) == 'table' and vim.deepcopy(v) or v end
    end
    C.meta = vim.deepcopy(P)
    C.variant, C.mode = variant, mode
    C.none = U.NONE
    C.gray0 = C.black1 -- Darkfiber's editor background is one step darker than Nord's

    O.on_palette(C)

    C.white0 = O.reduced_blue and C.white0_reduce_blue or C.white0_normal
    for i = 0, 5 do C['grey' .. i] = C['gray' .. i] end

    local transparent = O.transparent.bg
    C.bg = transparent and C.none or (O.swap_backgrounds and C.black1 or C.gray0)
    C.bg_dark = transparent and C.none or C.black0
    C.bg_sidebar = transparent and C.none or C.bg
    C.bg_statusline = C.black0
    C.bg_fold = C.gray2

    O.cursorline.bg = O.cursorline.theme == 'light' and C.gray2 or C.black0
    C.bg_cursorline = transparent and O.cursorline.bg or U.blend(O.cursorline.bg, C.bg, O.cursorline.blend)

    C.border_fg = C.gray5
    C.border_bg = transparent and C.none or C.bg

    C.fg = C.white0
    C.fg_bright = C.white1
    C.fg_dark = C.white0
    C.fg_sidebar = C.gray5
    C.fg_fold = C.fg
    C.fg_selected = C.fg_bright

    -- Floats sit on their own, slightly lifted surface.
    C.bg_float = O.transparent.float and C.none or P.float_bg
    C.fg_float = C.fg
    C.bg_float_border = C.bg_float
    C.fg_float_border = C.border_fg

    C.bg_popup = C.bg_float
    C.bg_selected = C.gray2
    C.fg_popup = C.fg
    C.bg_popup_border = C.bg
    C.fg_popup_border = C.border_fg

    C.bg_visual = U.blend(C.yellow.dim, C.bg, mode == 'light' and 0.35 or 0.25)

    C.diff = {
        change0 = U.blend(C.blue1, C.bg, 0.05),
        change1 = U.blend(C.blue2, C.bg, 0.2),
        add = U.blend(C.green.base, C.bg, 0.2),
        delete = U.blend(C.red.base, C.bg, 0.2),
    }
    C.git = { add = C.green.base, delete = C.red.base, change = C.blue1 }

    C.error = C.red.bright
    C.warn = C.yellow.base
    C.warning = C.warn
    C.hint = C.green.bright
    C.info = C.blue2

    -- Comments in the hero's mid tone: the most visible part of each variant.
    C.comment = C.blue1

    O.after_palette(C)
end

return C
