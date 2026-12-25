"""Build an isolated local WindowsNoEditor copy, never a distribution archive."""
import argparse
import hashlib
from pathlib import Path
import shutil
import tempfile


def stage(game, dll, output, vr=False):
    game, dll, output = (p.resolve() for p in (game, dll, output))
    if output.exists() or game in output.parents or output in game.parents:
        raise ValueError("Choose a new directory outside the source game")
    win = Path("VotV/Binaries/Win64")
    target = win / "Mods/Multivoid/dlls/main.dll"
    for item in (game / win / "UE4SS.dll", game / win / "dwmapi.dll",
                 game / target, game / "VotV/Content/Paks", dll):
        if not item.exists():
            raise FileNotFoundError(item)
    with dll.open("rb") as stream:
        if stream.read(2) != b"MZ":
            raise ValueError("Expected Windows DLL")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        folder = Path(tmp)
        local = folder / "WindowsNoEditor"
        shutil.copytree(game, local)
        mod = local / target
        mod.with_suffix(".dll.sig").unlink(missing_ok=True)
        shutil.copyfile(dll, mod)
        digest = hashlib.sha256(mod.read_bytes()).hexdigest()
        if digest != hashlib.sha256(dll.read_bytes()).hexdigest():
            raise IOError("Copy mismatch")
        if vr:
            (folder / "scripts").mkdir()
            shutil.copyfile(Path(__file__).with_name("precision.lua"), folder / "scripts/precision.lua")
        (folder / "build.txt").write_text(f"Unsigned Multivoid test DLL SHA256 {digest}\n")
        folder.rename(output)
    return digest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("game", "dll", "output"):
        parser.add_argument(key, type=Path)
    parser.add_argument("--vr", action="store_true")
    print(stage(**vars(parser.parse_args())))
