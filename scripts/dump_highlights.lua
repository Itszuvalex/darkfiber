-- Load every variant in both modes and dump resolved highlights to JSON.
-- nvim --headless --clean --cmd "set rtp^=." -l scripts/dump_highlights.lua <out.json>
local out_path = arg[1] or 'highlights.json'
local df = require('darkfiber')
local out, errors = {}, {}
for _, v in ipairs(df.variants) do
  out[v] = {}
  for _, m in ipairs({ 'dark', 'light' }) do
    vim.o.background = m
    local ok, err = pcall(vim.cmd.colorscheme, df.colorscheme_name(v))
    if not ok then table.insert(errors, v .. '/' .. m .. ': ' .. err) end
    local hl = {}
    for name, _ in pairs(vim.api.nvim_get_hl(0, {})) do
      local x = vim.api.nvim_get_hl(0, { name = name, link = false })
      hl[name] = {
        fg = x.fg and string.format('#%06X', x.fg) or nil,
        bg = x.bg and string.format('#%06X', x.bg) or nil,
        italic = x.italic or nil, bold = x.bold or nil,
      }
    end
    out[v][m] = { name = vim.g.colors_name, background = vim.o.background, hl = hl }
  end
end
vim.fn.writefile({ vim.json.encode(out) }, out_path)
if #errors > 0 then
  io.stderr:write(table.concat(errors, '\n') .. '\n')
  os.exit(1)
end
print('ok ' .. out_path)
