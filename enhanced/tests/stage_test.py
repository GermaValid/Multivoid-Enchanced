from pathlib import Path
from tempfile import TemporaryDirectory
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from stage import stage

with TemporaryDirectory() as root:
    base = Path(root)
    game = base / "game"
    win = Path("VotV/Binaries/Win64")
    mod = win / "Mods/Multivoid/dlls/main.dll"
    sig = mod.with_suffix(".dll.sig")
    (game / mod).parent.mkdir(parents=True)
    (game / "VotV/Content/Paks").mkdir(parents=True)
    for name in (win / "UE4SS.dll", win / "dwmapi.dll", sig, mod):
        (game / name).write_bytes(b"old")
    dll = base / "main.dll"
    dll.write_bytes(b"MZfixture")
    hashes = []
    for vr in (True, False):
        out = base / str(vr)
        hashes.append(stage(game, dll, out, vr))
        assert (out / "scripts/precision.lua").exists() == vr
        assert (out / "WindowsNoEditor" / mod).read_bytes() == dll.read_bytes()
        assert not (out / "WindowsNoEditor" / sig).exists()
        assert (game / sig).exists() and (game / mod).read_bytes() == b"old"
    assert hashes[0] == hashes[1]
    for invalid in (game, game / "child", out):
        try:
            stage(game, dll, invalid)
        except ValueError:
            continue
        raise AssertionError(invalid)
print("Local staging fixtures passed")
