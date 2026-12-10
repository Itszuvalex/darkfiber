local U = require('darkfiber.utils')

local M = {}

function M.get_groups()
    local O = require('darkfiber.config').options
    local C = require('darkfiber.colors')

    local groups = {}
    U.merge_inplace(groups, require('darkfiber.groups.native').get_groups())
    for name, enabled in pairs(O.integrations) do
        if enabled then U.merge_inplace(groups, require('darkfiber.groups.integrations.' .. name).get()) end
    end

    -- Darkfiber's own look on top of the nordic-derived base.
    require('darkfiber.groups.house').apply(groups, C)

    O.on_highlight(groups, C)
    return groups
end

function M.set_term_colors()
    for name, color in pairs(require('darkfiber.groups.terminal').get_groups()) do
        vim.g[name] = color
    end
end

return M
