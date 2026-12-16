-- Modified copy of assign.lua from coatless-quarto/assign
-- (https://github.com/coatless-quarto/assign), by James Joseph Balamuta,
-- licensed under the GNU AGPL 3.0 (see LICENSE in this directory).
-- Changed by Morrison-Lab: answer divs render as collapsed "Solution"
-- callouts in HTML, revealjs and PDF (other formats keep the italic
-- "Solution." prefix), and a div the filter reaches twice is labeled once.

local function in_callout_output()
  if quarto and quarto.doc and quarto.doc.is_format then
    return quarto.doc.is_format("html")
      or quarto.doc.is_format("revealjs")
      or quarto.doc.is_format("pdf")
      or quarto.doc.is_format("latex")
  end

  return false
end

local function solution_callout(div)
  return pandoc.Div({
    quarto.Callout({
      type = "solution",
      appearance = "default",
      collapse = true,
      icon = false,
      title = pandoc.Inlines("Solution"),
      content = div.content
    })
  })
end

-- Reformat all Div content
function Div(div)

  if not (div.classes:includes("sol") or div.classes:includes("rubric") or div.classes:includes("direction") ) then
    return nil
  end

  local behavior = "content-visible" -- or "content-hidden", as necessary

  -- Directly translate shortcode class to the full profile
  local value_condition = {}
  if div.classes:includes("sol") then 
    value_condition = {"when-profile", "solution"}
  elseif div.classes:includes("rubric") then 
    value_condition = {"when-profile", "rubric"}
  elseif div.classes:includes("direction") then 
    value_condition = {"when-profile", "assign"}
  end 

  -- Register the condition
  local condition = {
    value_condition
  }

  -- Add additional condition related to a project profile.
  if div.classes:includes("sol") and quarto.project.profile:includes("rubric") then 
    table.insert(condition, {"when-profile", "rubric"})
  end

  if div.classes:includes("sol") then 
    -- An included fragment names this filter in its own front matter, and the
    -- project names it too, so the filter can reach one div twice. Label the
    -- div the first time, so the second pass does not add a second "Solution.".
    if div.attributes["assign-processed"] then
      return nil
    end
    div.attributes["assign-processed"] = "true"
    if in_callout_output() then
      div = solution_callout(div)
    else
      local new_emph = pandoc.Emph{pandoc.Str("Solution.")}
      table.insert(div.content, 1, new_emph)
    end
  end

  -- Return the modified ConditionalBlock
  return quarto.ConditionalBlock({
    node = div, -- this is the div containing your content
    behavior = behavior,
    condition = condition
  })
end
