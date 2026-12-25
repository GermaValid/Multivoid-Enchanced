local input, tick, reports
reports = 0
uevr = {sdk={callbacks={
    on_xinput_get_state=function(fn) input=fn end,
    on_pre_engine_tick=function(fn) tick=fn end
}}}
dofile("enhanced/precision.lua")
local pad = {bLeftTrigger=0,sThumbRX=16000,sThumbRY=-16000}
local state = {Gamepad=pad}
input(0,0,state)
assert(pad.sThumbRX==16000)
pad.bLeftTrigger=180
input(1,0,state)
input(0,1,state)
assert(pad.sThumbRX==16000)
input(0,0,state)
assert(pad.sThumbRX<16000 and pad.sThumbRX>0 and pad.sThumbRY==-pad.sThumbRX)
pad.sThumbRX, pad.sThumbRY = -32768,32767
input(0,0,state)
assert(pad.sThumbRX==-32768 and pad.sThumbRY==32767)
local write = print
print=function(s) assert(s:find("501/501") and s:find("20.0 ms")) reports=reports+1 end
for i=1,501 do tick(nil,0.02) end
assert(reports==1)
write("UEVR callback mocks passed")
