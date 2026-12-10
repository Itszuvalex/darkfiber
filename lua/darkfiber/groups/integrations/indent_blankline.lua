-- Adapted from nordic.nvim (https://github.com/AlexvZyl/nordic.nvim),
-- Copyright (c) 2023 Alexander van Zyl, MIT License. See LICENSE.

local M = {}

function M.get()
    local C = require('darkfiber.colors')

    local G = {}

    G.IndentBlanklineChar = { fg = C.gray1 }
    G.IndentBlanklineContextChar = { fg = C.gray2 }
    G.IndentBlanklineContextStart = { sp = C.white0, underline = true }

    return G
end

return M
