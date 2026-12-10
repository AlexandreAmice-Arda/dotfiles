-- Read only Slack's Dock badge through Hammerspoon's existing Accessibility access.
local sketchybar = "/opt/homebrew/bin/sketchybar"
if not hs.fs.attributes(sketchybar) then
    sketchybar = "/usr/local/bin/sketchybar"
end
if not hs.fs.attributes(sketchybar) then
    return
end

local function slackBadge()
    local dock = hs.application.get("com.apple.dock")
    local root = dock and hs.axuielement.applicationElement(dock)
    if not root then return nil end
    for _, list in ipairs(root:attributeValue("AXChildren") or {}) do
        if list:attributeValue("AXRole") == "AXList" then
            for _, tile in ipairs(list:attributeValue("AXChildren") or {}) do
                if tile:attributeValue("AXTitle") == "Slack" then
                    return tile:attributeValue("AXStatusLabel")
                end
            end
        end
    end
end

local function refreshSlack()
    local badge = slackBadge()
    local unread = type(badge) == "string" and badge ~= "" and badge ~= "0"
    local count = unread and badge:match("^%d+")
    local label = count and (" " .. count) or ""
    hs.task.new(sketchybar, nil, {
        "--set", "slack", "label=" .. label, "drawing=" .. (unread and "on" or "off"),
    }):start()
end

refreshSlack()
return hs.timer.doEvery(15, refreshSlack)
