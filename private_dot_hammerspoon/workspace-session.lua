-- Snapshot AeroSpace workspace assignments every few seconds. The helper restores
-- them once per AeroSpace launch; logout pauses snapshots before apps close.
local helper = os.getenv("HOME") .. "/.local/libexec/aerospace/workspace-session"
local logger = hs.logger.new("workspace-session")
local running
local pausedUntil = 0

local function run()
    local aerospace = hs.application.get("bobko.aerospace")
    if running or not aerospace or hs.timer.secondsSinceEpoch() < pausedUntil
        or not hs.fs.attributes(helper) then
        return
    end
    running = hs.task.new("/usr/bin/env", function(code, _, stderr)
        running = nil
        if code ~= 0 then logger.e(stderr) end
    end, {"PATH=/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin", helper, tostring(aerospace:pid())})
    if not running:start() then running = nil end
end

local timer = hs.timer.doEvery(3, run)

local power = hs.caffeinate.watcher
local powerWatcher = power.new(function(event)
    if event == power.systemWillPowerOff then
        -- A cancelled logout resumes snapshots after the pause.
        pausedUntil = hs.timer.secondsSinceEpoch() + 120
        if running then running:terminate() end
    end
end):start()

return function()
    timer:stop()
    powerWatcher:stop()
    if running then running:terminate() end
end
