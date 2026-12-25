# VR hands preview

Source build 434d53c8, network protocol 49398. Install via the [Windows launcher](https://github.com/GermaValid/Voices_of_the_void_-community-update-).
Use the same preview on both machines. Only VR endpoints load the UEVR 1.05 bridge.
API.h is the MIT-licensed C API from praydog/UEVR release 1.05.

The local pose tick reads both grip transforms and buttons from OnyxHands.dll.
Each palm adds 16 bytes to PoseSnapshot. Millimetres are relative to the HMD
in the horizontal heading frame. Rotation uses normalized signed XYZW.
The receiver uses the puppet head and gameplay heading, rejecting malformed poses.
Hands time out after 350 ms of silence. Mesh sections change on button edges.
The shapes are generated from the right Blender glove, mirrored for the left.
No collision bodies, skeletal arm overrides, or gameplay input events are created.

From the repo root, use Blender 4.3 to regenerate the vertex table:
    blender -b enhanced/gloves.blend -P enhanced/export_hands.py

Portable checks with GCC and Python:
    g++ -std=c++20 '-D__declspec(x)=' -I src/votv-coop/include enhanced/bridge/test.cpp -o /tmp/wire && /tmp/wire
    g++ -std=c++20 '-D__declspec(x)=' enhanced/bridge/controllers_test.cpp -o /tmp/pads && /tmp/pads
    python enhanced/bridge/render_test.py

The tests use simulated controller data and a recording UE facade. In-game
verification is still needed for component availability, tracking alignment,
materials, camera offsets, handedness and interaction with the stock character.
