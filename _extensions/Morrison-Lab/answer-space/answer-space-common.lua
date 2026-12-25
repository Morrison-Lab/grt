-- Shared by the answer-space filter and shortcode: read the setting,
-- check a value, and build the LaTeX block for it.

local M = {}

local UNITS = { ["in"] = true, cm = true, mm = true, pt = true, em = true, ex = true, bp = true }

-- The space used when `answer-space` is `true` or missing.
M.DEFAULT = "2in"

-- Return a checked value, or stop the render: a typo must not produce a
-- PDF that silently has no room to write.
-- `true` means the default space and `false` means none, as in metadata.
function M.check(value, where)
  if value == "true" then
    return M.DEFAULT
  end
  if value == "false" then
    return "0"
  end
  if value == "page" or value == "0" then
    return value
  end
  local _, unit = value:match("^(%d*%.?%d+)%s*(%a+)$")
  if unit and UNITS[unit] then
    return value
  end
  -- error() alone is not enough: Quarto 1.11.9 logs a Lua filter error and
  -- still writes the output and exits 0, so exit nonzero explicitly.
  io.stderr:write("answer-space: " .. where .. " is '" .. value
    .. "'; expected a TeX length such as 2in, 'page', 'true' or 'false'\n")
  os.exit(1)
end

-- Read the `answer-space` metadata key.
-- Returns enabled (boolean) and the default space (string).
-- A missing key means `true`.
function M.read(meta)
  local raw = meta["answer-space"]
  if raw == nil then
    return true, M.DEFAULT
  end
  local value = pandoc.utils.stringify(raw)
  if value == "false" then
    return false, nil
  end
  return true, M.check(value, "the answer-space metadata value")
end

-- `\vspace` alone loses the room that does not fit: LaTeX cuts it off at the
-- foot of a page and drops it at the top of one. This measures what is left on
-- the page, and leaves the rest at the top of the next page with `\vspace*`.
-- `\penalty0` makes TeX bring \pagetotal up to date; \pagegoal is \maxdimen on
-- a page that is still empty. The rest is stored in a macro before \newpage,
-- since LaTeX's output routine reuses the scratch \dimen registers.
local MACRO = [[
\providecommand{\answerspaceroom}[1]{%
  \par\penalty0
  \begingroup
  \dimen0=\dimexpr#1\relax
  \ifdim\pagegoal=\maxdimen
    \vspace*{\dimen0}%
  \else
    \dimen2=\dimexpr\pagegoal-\pagetotal\relax
    \ifdim\dimen2<0pt \dimen2=0pt \fi
    \ifdim\dimen0>\dimen2
      \edef\answerspacerest{\the\dimexpr\dimen0-\dimen2\relax}%
      \newpage\vspace*{\answerspacerest}%
    \else
      \vspace{\dimen0}%
    \fi
  \fi
  \endgroup}]]

local macro_added = false

-- The block that leaves the space, or nil for none.
function M.block(value)
  if value == "0" then
    return nil
  end
  if value == "page" then
    return pandoc.RawBlock("latex", "\\newpage")
  end
  -- Once from the filter and once from the shortcode, hence \providecommand.
  if not macro_added then
    quarto.doc.include_text("in-header", MACRO)
    macro_added = true
  end
  return pandoc.RawBlock("latex", "\\answerspaceroom{" .. value .. "}")
end

return M
