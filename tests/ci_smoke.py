"""Quick checks that run in CI on every pull request, on Windows, Linux and macOS (x64 and ARM64).

They use no games, no keys and no network: every input is made here, in a temporary folder.
Run:  python tests/ci_smoke.py   (from the repository's folder; exits non-zero on the first failure)
      --no-conversions  only the checks that need no Tk event loop (used on GitHub's macOS machines)
"""
import hashlib
import importlib.machinery
import importlib.util
import os
import re
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROGRAM = ROOT / "CHD_Manager.pyw"


def load_program():
    # an explicit loader: outside Windows, Python doesn't load a .pyw file by its name alone
    spec = importlib.util.spec_from_loader("gfce", importlib.machinery.SourceFileLoader("gfce", str(PROGRAM)))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def cli(*args, timeout=180):
    cmd = [sys.executable, "-X", "faulthandler", str(PROGRAM), "cli", *map(str, args)]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")
    try:
        stdout, stderr = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        if os.name != "nt":                 # faulthandler prints every thread's stack on SIGABRT: where it hung
            proc.send_signal(signal.SIGABRT)
        else:
            proc.kill()
        stdout, stderr = proc.communicate(timeout=60)
        raise AssertionError(f"cli {' '.join(map(str, args))} hung for {timeout} s:\n{stdout}\n{stderr}") from None
    out = (stdout or "") + (stderr or "")
    if proc.returncode != 0:
        raise AssertionError(f"cli {' '.join(map(str, args))} exited {proc.returncode}:\n{out}")
    return out


def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def tree(folder):
    folder = Path(folder)
    return {str(p.relative_to(folder)).replace(os.sep, "/"): digest(p) for p in sorted(folder.rglob("*")) if p.is_file()}


def check_version(m):
    out = cli("--version")
    assert m.APP_VER in out, f"--version said {out!r}, not {m.APP_VER}"
    print("ok  version", m.APP_VER)


def check_n64(tmp):
    rom = bytearray(1 << 20)
    rom[0:4] = bytes((0x80, 0x37, 0x12, 0x40))                    # big-endian .z64
    rom[0x20:0x34] = b"CI TEST ROM         "
    rom[0x3B:0x3F] = b"NTSE"
    for i in range(0x1000, len(rom)):
        rom[i] = (i * 7) & 0xFF
    src = tmp / "n64" / "test.z64"
    src.parent.mkdir()
    src.write_bytes(rom)
    cli(src, "--to", "n64_v64", "-o", tmp / "n64" / "v64")
    v64 = next((tmp / "n64" / "v64").glob("*.v64"))
    assert v64.read_bytes() == bytes(rom[i ^ 1] for i in range(len(rom))), ".v64 isn't the byte-swapped ROM"
    cli(v64, "--to", "n64_z64", "-o", tmp / "n64" / "back")
    back = next((tmp / "n64" / "back").glob("*.z64"))
    assert back.read_bytes() == bytes(rom), ".v64 back to .z64 isn't the original ROM"
    print("ok  N64 .z64 -> .v64 -> .z64")


def check_ps4_zar(m, tmp):
    game = tmp / "ps4" / "CUSA99999"
    (game / "sce_sys").mkdir(parents=True)
    (game / "sce_sys" / "param.sfo").write_bytes(m.build_sfo([
        ("CATEGORY", "gd", 4), ("CONTENT_ID", "UP9999-CUSA99999_00-CITESTGAME000000", 48), ("TITLE", "CI Test Game", 128),
        ("TITLE_ID", "CUSA99999", 12)]))
    (game / "eboot.bin").write_bytes(b"\x7fELF" + bytes(range(256)) * 300)
    (game / "data" / "sub").mkdir(parents=True)
    (game / "data" / "level1.bin").write_bytes(os.urandom(300_000))
    (game / "data" / "sub" / "text.txt").write_bytes(b"hello " * 50_000)
    (game / "data" / "empty.bin").write_bytes(b"")
    listing = cli(game, "--list")
    assert "PS4" in listing and "zar" in listing, f"the PS4 folder wasn't recognised:\n{listing}"
    cli(game, "--to", "zar", "-o", tmp / "ps4" / "zar")
    zar = tmp / "ps4" / "zar" / "CUSA99999.zar"
    assert zar.is_file(), f"no CUSA99999.zar in {list((tmp / 'ps4' / 'zar').iterdir())}"
    cli(zar, "--to", "folder", "-o", tmp / "ps4" / "back")
    back = tmp / "ps4" / "back" / "CUSA99999"
    assert tree(back) == tree(game), "the ZAR didn't unpack to the same files"
    print("ok  PS4 folder -> ZAR -> folder, every file identical")


def make_ps3_folder(m, game):
    (game / "PS3_GAME" / "USRDIR" / "many").mkdir(parents=True)
    (game / "PS3_GAME" / "PARAM.SFO").write_bytes(m.build_sfo([
        ("CATEGORY", "DG", 4), ("TITLE", "CI PS3 Game", 128), ("TITLE_ID", "BLUS99999", 16)]))
    (game / "PS3_DISC.SFB").write_bytes(b".SFB" + bytes(60))
    (game / "PS3_GAME" / "USRDIR" / "EBOOT.BIN").write_bytes(b"SCE\0" + os.urandom(400_000))
    (game / "PS3_GAME" / "USRDIR" / "zeros.bin").write_bytes(bytes(600_000))           # whole blocks of zeros are stored as holes
    (game / "PS3_GAME" / "USRDIR" / "text.txt").write_bytes(b"hello " * 50_000)
    (game / "PS3_GAME" / "USRDIR" / "empty.bin").write_bytes(b"")
    (game / "PS3_GAME" / "TROPDIR").mkdir()
    for i in range(300):                                                                 # more than one directory header and metadata block
        (game / "PS3_GAME" / "USRDIR" / "many" / f"file{i:03d}.dat").write_bytes(os.urandom(i * 37))


def check_squashfs_module(m, tmp):
    game = tmp / "sqfs" / "Module.ps3"
    make_ps3_folder(m, game)
    ents, read, close = m.ps3_folder_source(game)
    img = tmp / "sqfs" / "module.squashfs"
    m.write_squashfs(img, ents, read)
    e2, r2, c2 = m.squashfs_source(img)
    try:
        assert m.entries_match((ents, read), (e2, r2)), "the SquashFS image didn't read back the same as the folder"
    finally:
        c2()
    assert img.read_bytes()[:4] == b"hsqs" and img.stat().st_size % 4096 == 0, "not a SquashFS image padded to 4 KiB"
    print("ok  SquashFS written and read back, every file identical")


def check_ps3_squashfs(m, tmp):
    game = tmp / "ps3" / "CI Test.ps3"
    make_ps3_folder(m, game)
    listing = cli(game, "--list")
    assert "PS3" in listing and "squashfs" in listing, f"the PS3 folder wasn't offered SquashFS:\n{listing}"
    cli(game, "--to", "squashfs", "-o", tmp / "ps3" / "sq")
    img = tmp / "ps3" / "sq" / "CI Test.squashfs"
    assert img.is_file(), f"no 'CI Test.squashfs' in {list((tmp / 'ps3' / 'sq').iterdir())}"
    cli(img, "--to", "folder", "-o", tmp / "ps3" / "back")
    back = tmp / "ps3" / "back" / "CI Test.ps3"
    assert tree(back) == tree(game), "the SquashFS didn't unpack to the same files"
    print("ok  PS3 folder -> SquashFS -> folder, every file identical")


def check_updater(m):
    v = m.APP_VER
    kinds = {"win64": "win64.zip", "win-arm64": "win-arm64.zip", "appimage": "x86_64.AppImage",
             "appimage-aarch64": "aarch64.AppImage", "source": "source.zip"}
    names = {k: f"Game-Format-Converter-Enhanced-{v}-{s}" for k, s in kinds.items()}
    sums = {k: f"{i:x}" * 64 for i, k in enumerate(kinds, 1)}
    body = "notes\n\n## Checksums (SHA-256)\n" + "\n".join(f"{sums[k]}  {names[k]}" for k in kinds)
    data = {"tag_name": "v" + v, "body": body,
            "assets": [{"name": n, "browser_download_url": m.APP_OWNER_PREFIX + "x/" + n, "size": 1} for n in names.values()]}
    for k in kinds:
        r = m.parse_app_release(data, k)
        assert r["name"] == names[k] and r["sha"] == sums[k], f"{k}: got {r['name']} {r['sha'][:8]}"
    first = re.search(r"\b([0-9a-fA-F]{64})\b", body).group(1)
    assert first == sums["win64"], "the win64 line must come first: releases before 2.1.1.1 take the first checksum"
    assert m.ver_tuple("v2.1.1") < m.ver_tuple("v2.1.1.1") < m.ver_tuple("v2.1.1.2") < m.ver_tuple("v2.1.2")
    print("ok  updater picks", ", ".join(kinds), "| this machine:", m.app_asset_kind())


def check_switch_labels(m):
    """What a Switch item's row says: what joined the game (newest update only), or that the files can't be read without keys."""
    def info(name, *titles, key_idx=-1):
        return {"path": Path(name), "key_idx": key_idx,
                "titles": [{"kind": k, "tid": tid, "version": ver} for k, tid, ver in titles]}
    base = 0x01009BF0072D4000
    game = info("Game.nsp", ("base", base, 0))
    upd2, upd3 = info("Up2.nsp", ("update", base | 0x800, 0x20000)), info("Up3.nsp", ("update", base | 0x800, 0x30000))
    dlc1, dlc2 = info("D1.nsp", ("dlc", base + 0x1001, 0)), info("D2.nsp", ("dlc", base + 0x1002, 0x10000))
    assert m.sw_joined_label([game]) == ""
    got = m.sw_joined_label([game, upd2, upd3, dlc1, dlc2])
    assert got == "+ update v3, + 2 DLC", got
    rows = m.sw_file_rows([game, upd2, upd3, dlc1, dlc2])
    assert ("update", "Up2.nsp", "version 2, older, not used") in rows and ("update", "Up3.nsp", "version 3") in rows, rows
    locked = [info("A.nsp", ("", 0, 0), key_idx=None), info("B.nsp", ("", 0, 0), key_idx=None)]
    assert m.sw_locked(locked) and not m.sw_locked([game, dlc1])
    assert m.sw_joined_label(locked) == "+1 more file", m.sw_joined_label(locked)
    print("ok  Switch rows: '" + got + "', older update marked, encrypted files without keys flagged")


def main():
    m = load_program()
    with tempfile.TemporaryDirectory(prefix="gfce-ci-") as t:
        tmp = Path(t)
        check_version(m)
        check_updater(m)
        check_switch_labels(m)
        check_squashfs_module(m, tmp)
        if "--no-conversions" in sys.argv:
            # GitHub's macOS machines don't let a background job use the window system: Tk makes its (hidden) window, but
            # its update() never returns, and the command line keeps one to run its jobs. A Mac with a desktop is not like that.
            print("skip conversions (--no-conversions: no usable window system here)")
        else:
            check_n64(tmp)
            check_ps4_zar(m, tmp)
            check_ps3_squashfs(m, tmp)
    print("all checks passed")


if __name__ == "__main__":
    main()
