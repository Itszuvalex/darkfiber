-- Darkfiber's house style, applied after the nordic-derived groups.
--
-- Each variant swaps the frost family (blue0/1/2 + cyan) for one hero hue.
-- Two rules keep a counterpoint to the hero in every variant:
--   * Hue variants give keywords and delimiters their own color, roughly
--     opposite the hero (palettes `keyword`). Plain Darkfiber keeps
--     nordic.nvim's orange keywords.
--   * When the hero lands on an aurora color (red macros, yellow types, green
--     strings, purple constants), that role moves to the orange the keywords
--     freed (or to frost blue if a variant has no keyword color).
-- Diagnostic and git colors keep their meaning and are never remapped.
local U = require('darkfiber.utils')

local M = {}

local SYNTAX = {}
for _, g in ipairs({
    'Constant', 'Number', 'Boolean', 'Float', 'String', 'Character', 'Identifier', 'Function',
    'Keyword', 'Statement', 'Conditional', 'Repeat', 'Label', 'Operator', 'Macro', 'Exception',
    'PreProc', 'Include', 'Define', 'Type', 'StorageClass', 'Structure', 'Typedef', 'Special',
    'SpecialChar', 'Delimiter', 'Tag',
}) do
    SYNTAX[g] = true
end

local function is_syntax(name)
    return SYNTAX[name] or (name:sub(1, 1) == '@' and not name:match('^@diff') and not name:match('^@comment%.'))
end

local function remap_syntax(hl, C)
    local P = C.meta
    local remap = {}
    local function move(from, to)
        for _, k in ipairs({ 'base', 'bright', 'dim' }) do remap[from[k]:upper()] = to[k] end
    end
    if P.keyword then
        if P.collides and P.collides ~= 'orange' then move(C[P.collides], C.orange) end
        move(C.orange, P.keyword)
    elseif P.collides then
        move(C[P.collides], P.frost)
    end
    if not next(remap) then return end
    for name, spec in pairs(hl) do
        if is_syntax(name) and type(spec.fg) == 'string' then
            spec.fg = remap[spec.fg:upper()] or spec.fg
        end
    end
end

function M.apply(hl, C)
    local P = C.meta
    local ink, paper = P.ink, '#ECEFF4'

    U.merge_inplace(hl, {
        CursorLine      = { bg = P.darkblack },
        CursorLineNr    = { fg = C.blue2, bold = true },
        Delimiter       = { fg = C.orange.dim },
        ['@parameter']  = { fg = C.white0_reduce_blue },
        ['@variable.parameter'] = { fg = C.white0_reduce_blue },
        FoldColumn      = { bg = C.bg },
        FoldLine        = { bg = C.bg },
        FoldLineCurrent = { fg = C.yellow.base, bg = C.bg },
        NormalFloat     = { bg = C.bg_float },
        Search          = { fg = ink, bg = P.pop },
        IncSearch       = { fg = ink, bg = C.yellow.base, bold = true },
        CurSearch       = { link = 'IncSearch' },
        WhichKeyBorder  = { fg = C.border_fg },
    })

    -- Telescope: quiet borders, matches in the variant's pop color.
    for _, g in ipairs({ 'TelescopeBorder', 'TelescopePromptBorder', 'TelescopeResultsBorder', 'TelescopePreviewBorder' }) do
        if hl[g] then hl[g].fg = C.border_fg end
    end
    hl.TelescopeMatching = { fg = P.pop, bold = true }

    -- blink.cmp
    U.merge_inplace(hl, {
        BlinkCmpMenu          = { bg = C.bg_float },
        BlinkCmpDoc           = { bg = C.bg_float },
        BlinkCmpDocSeparator  = { bg = C.bg_float },
        BlinkCmpSignatureHelp = { bg = C.bg_float },
        BlinkCmpLabelMatch    = { fg = P.pop, bold = true },
        BlinkCmpKindField     = { link = '@field' },
        BlinkCmpKindProperty  = { link = '@property' },
        BlinkCmpKindEvent     = { link = 'Type' },
        BlinkCmpKindText      = { fg = C.gray4 },
        BlinkCmpKindEnum      = { link = 'Type' },
        BlinkCmpKindKeyword   = { link = 'Keyword' },
        BlinkCmpKindConstant  = { link = 'Constant' },
        BlinkCmpKindConstructor = { link = 'Function' },
        BlinkCmpKindReference = { fg = C.cyan.base },
        BlinkCmpKindFunction  = { link = 'Function' },
        BlinkCmpKindStruct    = { link = 'Type' },
        BlinkCmpKindClass     = { link = 'Type' },
        BlinkCmpKindModule    = { fg = C.yellow.dim },
        BlinkCmpKindOperator  = { link = 'Operator' },
        BlinkCmpKindVariable  = { fg = C.cyan.base },
        BlinkCmpKindFile      = { fg = C.blue1 },
        BlinkCmpKindUnit      = { link = 'Constant' },
        BlinkCmpKindSnippet   = { fg = C.blue1 },
        BlinkCmpKindFolder    = { fg = C.yellow.dim },
        BlinkCmpKindMethod    = { link = 'Function' },
        BlinkCmpKindValue     = { link = 'Constant' },
        BlinkCmpKindEnumMember = { link = 'Type' },
        BlinkCmpKindInterface = { link = 'Type' },
        BlinkCmpKindColor     = { link = 'Constant' },
        BlinkCmpKindTypeParameter = { link = 'Type' },
        BlinkCmpKindCopilot   = { fg = C.blue2 },
        BlinkCmpSourceGit      = { fg = ink, bg = C.green.base },
        BlinkCmpSourceLSP      = { fg = ink, bg = C.green.dim },
        BlinkCmpSourcePath     = { fg = ink, bg = C.blue2 },
        BlinkCmpSourceSnippets = { fg = ink, bg = C.yellow.dim },
        BlinkCmpSourceBuffer   = { fg = ink, bg = C.orange.dim },
        BlinkCmpSourceRipgrep  = { fg = paper, bg = C.red.dim },
        BlinkCmpSourceCopilot  = { fg = paper, bg = C.blue0 },
    })

    -- nvim-notify: solid severity badges.
    local sev = {
        ERROR = { paper, '#F70067' }, WARN = { ink, '#F79000' }, INFO = { ink, '#A9FF68' },
        DEBUG = { ink, '#8B8B8B' }, TRACE = { ink, '#D484FF' },
    }
    for lvl, c in pairs(sev) do
        hl['Notify' .. lvl .. 'Border'] = { fg = C.black0, bg = C.black0 }
        hl['Notify' .. lvl .. 'Icon']   = { fg = c[1], bg = c[2] }
        hl['Notify' .. lvl .. 'Title']  = { fg = c[1], bg = c[2] }
        hl['Notify' .. lvl .. 'Body']   = { bg = C.gray1 }
    end

    remap_syntax(hl, C)
end

return M
