local M = {}

M.NONE = 'NONE'

function M.is_none(s)
    return s == nil or s == 'NONE' or s == 'none'
end

---Deep-merge `src` into `dst` in place (tables merge, other values replace).
function M.merge_inplace(dst, src)
    for k, v in pairs(src) do
        if type(v) == 'table' and type(dst[k]) == 'table' then
            M.merge_inplace(dst[k], v)
        elseif type(v) == 'table' then
            dst[k] = vim.deepcopy(v)
        else
            dst[k] = v
        end
    end
    return dst
end

local function rgb(hex)
    hex = hex:gsub('#', '')
    return tonumber(hex:sub(1, 2), 16), tonumber(hex:sub(3, 4), 16), tonumber(hex:sub(5, 6), 16)
end

---Mix `fg` over `bg`; `alpha` is the share of `fg` (0..1).
function M.blend(fg, bg, alpha)
    if M.is_none(fg) or M.is_none(bg) then return M.NONE end
    local r1, g1, b1 = rgb(fg)
    local r2, g2, b2 = rgb(bg)
    local mix = function(a, b) return math.floor(math.min(255, math.max(0, alpha * a + (1 - alpha) * b)) + 0.5) end
    return string.format('#%02X%02X%02X', mix(r1, r2), mix(g1, g2), mix(b1, b2))
end

function M.apply_highlights(groups)
    for name, spec in pairs(groups) do
        vim.api.nvim_set_hl(0, name, spec)
    end
end

return M
