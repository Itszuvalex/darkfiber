-- Adapted from nordic.nvim (https://github.com/AlexvZyl/nordic.nvim),
-- Copyright (c) 2023 Alexander van Zyl, MIT License. See LICENSE.

local M = {}

function M.get()
    local C = require('darkfiber.colors')

    local G = {}

    G.TroubleNormal = { bg = C.bg_float }
    G.TroubleText = { fg = C.fg }
    G.TroubleCount = { fg = C.white1, bg = C.gray2 }
    G.TroubleIndent = { fg = C.gray1 }
    G.TroubleFile = { fg = C.cyan.bright }
    G.TroubleFoldIcon = { fg = C.gray1 }

    return G
end

return M
