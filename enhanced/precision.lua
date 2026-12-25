-- Optional UEVR client accessory. Hold LT for finer right-stick control.
-- Existing trigger actions still reach the game.
local elapsed, ticks, slow, worst = 0, 0, 0, 0
local callbacks = uevr.sdk.callbacks
callbacks.on_xinput_get_state(function(result, index, state)
    if result ~= 0 or index ~= 0 or not state then return end
    local pad = state.Gamepad
    if pad.bLeftTrigger < 160 then return end
    -- Keep full deflection available, including for menus with high thresholds.
    local x, y = pad.sThumbRX, pad.sThumbRY
    local radius = math.min(1, math.sqrt(x*x + y*y) / 32767)
    local gain = 0.45 + 0.55 * radius * radius
    pad.sThumbRX = math.floor(x * gain + 0.5)
    pad.sThumbRY = math.floor(y * gain + 0.5)
end)
callbacks.on_pre_engine_tick(function(_, dt)
    if not (dt > 0 and dt < 1) then return end
    elapsed, ticks = elapsed + dt, ticks + 1
    worst = math.max(worst, dt)
    if dt > 1/72 then slow = slow + 1 end
    if elapsed >= 10 then
        print(string.format("[MV VR] %.1f engine ticks/s, %d/%d over 13.89 ms, peak %.1f ms",
            ticks / elapsed, slow, ticks, worst * 1000))
        elapsed, ticks, slow, worst = 0, 0, 0, 0
    end
end)
