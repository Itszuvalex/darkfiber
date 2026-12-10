-- Adapted from nordic.nvim (https://github.com/AlexvZyl/nordic.nvim),
-- Copyright (c) 2023 Alexander van Zyl, MIT License. See LICENSE.

local M = {}

function M.get()
    local C = require('darkfiber.colors')
    local O = require('darkfiber.config').options

    local G = {}

    G.LeapLabelPrimary = { bg = C.yellow.dim, fg = C.black0, bold = true }
    if O.leap.dim_backdrop then G.LeapBackdrop = { fg = C.gray4 } end

    return G
end

return M
