-- Adapted from nordic.nvim (https://github.com/AlexvZyl/nordic.nvim),
-- Copyright (c) 2023 Alexander van Zyl, MIT License. See LICENSE.

local M = {}

function M.get()
    local C = require('darkfiber.colors')
    local O = require('darkfiber.config').options

    local G = {}

    local bg
    local fg
    if O.ts_context.dark_background then
        bg = C.black1
        fg = C.gray1
    else
        bg = C.gray1
        fg = C.gray4
    end
    G.TreesitterContext = { bg = bg }
    G.TreesitterContextLineNumber = { fg = fg, bg = bg }

    return G
end

return M
