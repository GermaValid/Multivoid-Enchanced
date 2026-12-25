# Enhanced co-op experiment · VotV 0.9.0n

This branch is for private testing with identical mod DLLs. It contains no copy of VotV.
Use a duplicate save. A copied game directory can still use the same saves in AppData.
The DLL is unsigned. Do not mix it with public builds or disable signature checks.
A server requiring an official build may refuse it.

## Build and stage on each PC

1. Follow [BUILDING.md](../BUILDING.md) to run **build** on
   **enhanced/desk-vr** in the fork. Enable Actions on the fork if necessary.
   Download and extract the CI artifact. Use the same main.dll on both PCs.
2. Start from a clean, working **manual** install of VotV 0.9.0n, UE4SS and
   Multivoid, following [install.md](../docs/install.md). A virtual r2modman
   profile is not a manual install. Close the game. Keep room for a second copy.
3. With Python 3.10+ and a checkout of this branch, run from the repository root:

       py enhanced/stage.py "D:\VotV\WindowsNoEditor" "D:\CI\main.dll" "D:\TestPC"
       py enhanced/stage.py "D:\VotV\WindowsNoEditor" "D:\CI\main.dll" "D:\TestVR" --vr

   Choose one command per machine. Compare build.txt on both computers. This is
   a DLL copy check only. The script does not check game versions or authenticate binaries.
   It leaves the source alone, removes the original signature only in the copy,
   and refuses an existing output. Keep the output outside any repository.
4. Launch the staged copy directly. Test PC first. On a VR seat, start UEVR as
   usual. Optionally copy scripts/precision.lua to the game's UEVR profile scripts
   directory and reload scripts. Back up any existing same-name script first.
   Remove this script and reload to undo. Desktop needs no UEVR.
   Holding LT reduces intermediate right-stick motion for XInput controller 0.
   LT keeps its normal action. This affects all XInput contexts, including menus.
   It cannot add stick support where the game only reads mouse input.
   Check the Lua log every ten seconds for engine ticks over 13.89 ms at a
   72 Hz target. This excludes pauses of one second or more and does not
   measure headset presentation, GPU timing or reprojection.

## Regression checklist

Use the same save copy and scene with the original and modified builds.
Repeat with PC/PC, PC host/VR guest, VR host/PC guest and VR/VR.
Record both build IDs, host, headset runtime, resolution and engine tick logs.
On an RTX 2060 start at 72 Hz and reduce render resolution if GPU-bound.

- Host opens the coordinate panel. Guest tries while occupied, then after release.
  Swap roles. A live operator must retain exclusive access.
- Start a host scan, disconnect the last guest and let the scan finish.
  Reconnect. The guest should now be able to claim the free panel.
- Run a valid triangle scan as guest. Compare progress, final log and signal
  list on both machines. A normal no-catch result is possible.
- Disconnect or knock down the operator during a scan. Rejoin using the same
  slot and retry. A missing coordinate callback should cause a refusal after
  five seconds. A silent progress mirror should clear after five seconds.
  These timeouts do not unlock an occupied panel or force a successful catch.
- If stuck, use F1 > Report a bug on both machines and note the time, role,
  and last action. Look for desk_ping, desk_input and device_occupancy.
  Compare stock and patched runs before attributing the cause.

## Development

From repository root, run python enhanced/tests/desk_test.py (g++),
python enhanced/tests/stage_test.py and texlua enhanced/tests/precision.lua.
These use isolated doubles, not UE4. Blender 4.3 can regenerate gloves.blend
and gloves.glb with blender -b -P enhanced/gloves.py. Each wrist is an empty
with rigid finger segments pivoting at the joints. The pair is an original
prototype only. It is not loaded by the game and sends no controller poses.
