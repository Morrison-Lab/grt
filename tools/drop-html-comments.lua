-- Drop author HTML comments from the student copy.
--
-- Instructor notes sit in HTML comments (CLAUDE.md, "Conventions"). Pandoc
-- passes a comment through as raw HTML, so the assign profile's HTML would
-- show it in the page source. Quarto writes its own layout comments after
-- the filters run, so they are not touched.
local function is_comment(el)
  return el.format == 'html' and el.text:match('^%s*<!%-%-.*%-%->%s*$') ~= nil
end

function RawBlock(el)
  if is_comment(el) then return {} end
end

function RawInline(el)
  if is_comment(el) then return {} end
end
