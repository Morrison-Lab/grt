-- Expand the shared math macros in a question rendered on its own.
--
-- An assessment document includes _macros.qmd once, at its top, and Pandoc
-- expands every macro it defines in the math that follows, in every format.
-- A fragment under exercises/ cannot include it too: a document that
-- includes seven fragments would then carry seven copies of the definitions,
-- and so would the student .qmd made from it. So a fragment that uses the
-- macros names this filter in its front matter instead, beside the assign
-- filter, and when it is rendered on its own (an editor's Render button, or
-- CI's loop over exercises/) this filter does what that include would have:
-- it reads _macros.qmd, inlines the macros file it includes, and has Pandoc
-- expand the macros in every math element of the fragment.
--
-- All the math is expanded in one Pandoc read, each element in its own
-- display-math paragraph after the definitions, and the expanded text is put
-- back in order. Math that holds no macro comes back unchanged, so running
-- this on an already expanded document changes nothing.

local root = pandoc.path.directory(pandoc.path.directory(PANDOC_SCRIPT_FILE))

local function read_file(path)
  local f = io.open(path, "r")
  if f == nil then
    return nil
  end
  local text = f:read("a")
  f:close()
  return text
end

local function definitions()
  local wrapper_path = pandoc.path.join({ root, "_macros.qmd" })
  local wrapper = read_file(wrapper_path)
  if wrapper == nil then
    error(wrapper_path .. " is missing")
  end
  -- Drop the explanatory comment, then inline each include (all of them
  -- start with /, the project root).
  wrapper = wrapper:gsub("<!%-%-.-%-%->", "")
  return (wrapper:gsub("{{<%s*include%s+/(%S+)%s*>}}", function(target)
    local path = pandoc.path.join({ root, target })
    local text = read_file(path)
    if text == nil then
      error(path .. " is missing: run `git submodule update --init latex-macros`")
    end
    return text
  end))
end

function Pandoc(doc)
  local maths = {}
  doc:walk({
    Math = function(m)
      table.insert(maths, m.text)
    end,
  })
  if #maths == 0 then
    return nil
  end
  local parts = { definitions() }
  for _, text in ipairs(maths) do
    table.insert(parts, "$$" .. text .. "$$")
  end
  local expanded = {}
  pandoc.read(table.concat(parts, "\n\n"), "markdown"):walk({
    Math = function(m)
      table.insert(expanded, m.text)
    end,
  })
  if #expanded ~= #maths then
    error(string.format("expanded %d math elements, expected %d", #expanded, #maths))
  end
  local i = 0
  return doc:walk({
    Math = function(m)
      i = i + 1
      m.text = expanded[i]
      return m
    end,
  })
end
