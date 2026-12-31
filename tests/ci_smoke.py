"""Quick checks that run in CI on every pull request, on Windows, Linux and macOS (x64 and ARM64).

They use no games, no keys and no network: every input is made here, in a temporary folder.
Run:  python tests/ci_smoke.py   (from the repository's folder; exits non-zero on the first failure)
"""
import faulthandler
import hashlib
import importlib.machinery
import importlib.util
import json
import os
import re
import shutil
import signal
import struct
import subprocess
import sys
import tempfile
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROGRAM = ROOT / "CHD_Manager.pyw"
NO_TK = []                              # a folder with a 'tkinter' that can't be imported; every command line run gets it, so none may need Tk
HANG_AFTER = 300                        # seconds


def load_program():
    # an explicit loader: outside Windows, Python doesn't load a .pyw file by its name alone
    spec = importlib.util.spec_from_loader("gfce", importlib.machinery.SourceFileLoader("gfce", str(PROGRAM)))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def block_tkinter(tmp):
    d = tmp / "no-tk"
    d.mkdir()
    (d / "tkinter.py").write_text('raise ImportError("the command line must not need tkinter")\n')
    NO_TK.append(str(d))


def cli(*args, timeout=180, code=0, program=PROGRAM):
    """Runs the command line without tkinter and without a display -> what it wrote. code: the exit code it has to end with."""
    cmd = [sys.executable, "-X", "faulthandler", str(program), "cli", *map(str, args)]
    env = {k: v for k, v in os.environ.items() if k not in ("DISPLAY", "WAYLAND_DISPLAY")}
    env["PYTHONPATH"] = os.pathsep.join(NO_TK + [p for p in (os.environ.get("PYTHONPATH"),) if p])
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace", env=env)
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
    if proc.returncode != code:
        raise AssertionError(f"cli {' '.join(map(str, args))} exited {proc.returncode}, not {code}:\n{out}")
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


def check_refused_inputs(tmp):
    """An input that can't be used makes the run fail, even when the others are fine; a stray file inside a given folder doesn't."""
    d = tmp / "refused"
    (d / "roms").mkdir(parents=True)
    rom = bytearray(1 << 20)
    rom[0:4] = bytes((0x80, 0x37, 0x12, 0x40))
    good = d / "roms" / "good.z64"
    good.write_bytes(rom)
    (d / "roms" / "readme.txt").write_text("not a game")
    with zipfile.ZipFile(d / "roms" / "manuals.zip", "w") as z:
        z.writestr("manual.txt", "not a game either")
    (d / "broken.cso").write_bytes(b"not a CSO at all")
    cli(d / "roms", "--list")
    for bad in (d / "nowhere.iso", d / "no folder", d / "broken.cso", d / "roms" / "readme.txt", d / "roms" / "manuals.zip"):
        out = cli(good, bad, "--list", code=1)
        assert "n64_v64" in out and bad.name in out, f"{bad.name}: the good file isn't listed, or the bad one isn't named:\n{out}"
    out = cli(good, d / "nowhere.iso", "--to", "n64_v64", "-o", d / "out", code=1)
    assert (d / "out" / "good.v64").is_file() and "Not found" in out, out
    print("ok  inputs that can't be used fail the run; the others are still converted")


def make_rom(path, size=1 << 20):
    rom = bytearray(size)
    rom[0:4] = bytes((0x80, 0x37, 0x12, 0x40))                    # a big-endian Nintendo 64 ROM, as far as its first bytes go
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(rom)
    return path


def events(*args, code=0, program=PROGRAM):
    """Runs the command line with --json -> its events; every line has to be one, and the last has to tell the exit code."""
    evs = [json.loads(line) for line in cli(*args, "--json", code=code, program=program).splitlines()]
    assert evs[-1]["event"] == "end" and evs[-1]["exit_code"] == code, evs[-1]
    return evs


def check_json(tmp):
    d = tmp / "json"
    a, b = make_rom(d / "in" / "Gamé A [!].z64"), make_rom(d / "in" / "b.z64")
    items = {e["path"]: e for e in events(d / "in", "--list") if e["event"] == "item"}
    assert set(items) == {str(a), str(b)} and {"id": "n64_v64", "label": "→ .v64 (byte-swapped)"} in items[str(a)]["targets"], items
    evs = events(d / "in", d / "gone.iso", "--to", "gamé a [!]*=n64_v64", "--to", "n64_n64", "-o", d / "out", code=1)
    res = {e["path"]: e for e in evs if e["event"] == "result"}
    assert res[str(a)]["output"] == str(d / "out" / "Gamé A [!].v64") and res[str(b)]["output"] == str(d / "out" / "b.n64"), res
    assert all(e["status"] == "ok" and Path(e["output"]).stat().st_size == e["output_size"] for e in res.values()), res
    assert [e["path"] for e in evs if e["event"] == "refused" and e["failure"]] == [str(d / "gone.iso")], evs
    assert (evs[-1]["ok"], evs[-1]["refused"]) == (2, 1), evs[-1]
    again = events(b, "--to", "n64_n64", "-o", d / "out")
    assert [e["status"] for e in again if e["event"] == "result"] == ["skipped"], again
    assert [e["event"] for e in events(b, "--to", "chd", code=1)] == ["result", "end"]
    assert [e["event"] for e in events(b, "--bogus", code=2)] == ["error", "end"]
    print("ok  --json: items, results, refusals and errors; a target for each file name pattern")


def check_accented_names(m, tmp):
    """The temporary sheet chdman's createcd gets for a disc it can't open by its own name or sheet (no chdman needed to make one)."""
    d = tmp / "accents" / "Pokémon Ελλάδα"
    d.mkdir(parents=True)
    disc = d / "Pokémon é.bin"
    disc.write_bytes(bytes(2352 * 4))
    track = "  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n"

    def sheet(name, data, windows=True):
        """-> the temporary sheet's text, or None when the disc is used as it is."""
        (d / name).write_bytes(data)
        made = m.createcd_sheet(d / name, tmp, windows)
        if made is None:
            return None
        text = made.read_bytes().decode("utf-8")
        made.unlink()
        assert made.parent == tmp and made.name.isascii() and made.suffix == (".gdi" if name.endswith(".gdi") else ".cue"), made
        return text

    cue, want = f'FILE "{disc.name}" BINARY\n{track}', f'FILE "{disc}" BINARY\n{track}'
    assert sheet("é.cue", cue.encode("utf-8")) == want
    assert sheet("é.cue", cue.encode("utf-8"), windows=False) is None
    for windows in (True, False):
        assert sheet("bom.cue", cue.replace("\n", "\r\n").encode("utf-8-sig"), windows) == want
        assert sheet("ansi.cue", cue.encode("cp1252"), windows) == want           # (GitHub's Windows uses code page 1252 as well)
    assert m.parse_cue(d / "ansi.cue") == m.parse_cue(d / "bom.cue") == [disc]
    assert sheet("é.gdi", f"1\n1 0 4 2352 {disc.name.replace(' ', '_')} 0\n".encode("utf-8")) == f'1\n1 0 4 2352 "{d / "Pokémon_é.bin"}" 0\n'
    for size, mode in ((2048 * 3, "MODE1/2048"), (2336 * 3, "MODE2/2336"), (2352 * 3, "MODE2/2352"), (2352 * 128, "MODE1/2048")):
        assert f'FILE "{d / "é.iso"}" BINARY\n  TRACK 01 {mode}\n' in sheet("é.iso", bytes(size)), (size, mode)
    try:
        raise AssertionError(f"an ISO that was cut short was taken: {sheet('é.iso', bytes(2048 * 3 + 100))}")
    except m.UnpackError:
        pass
    plain = tmp / "accents" / "plain.cue"
    plain.write_bytes(cue.encode("utf-8"))
    assert m.createcd_sheet(plain, tmp, True) is None or not str(tmp).isascii()
    print("ok  discs with accented names: the sheet chdman gets instead")


def check_source_deletion(tmp):
    d = tmp / "delete"
    a, b = make_rom(d / "a.z64"), make_rom(d / "b.z64")
    cli(a, "--to", "n64_v64", "--delete-source", "permanent", "--no-verify", code=2)
    assert a.is_file() and not (d / "a.v64").exists(), "--delete-source with --no-verify must do nothing at all"
    cli(a, "--to", "n64_v64")
    assert a.is_file(), "a source was deleted without being asked to"
    ev = events(a, b, "--to", "n64_v64", "--delete-source", "permanent")
    res = {Path(e["path"]).name: (e["status"], e["source_deleted"]) for e in ev if e["event"] == "result"}
    assert res == {"a.z64": ("skipped", False), "b.z64": ("ok", True)}, res
    assert a.is_file() and not b.exists() and (d / "b.v64").is_file(), "only the source of a verified result may go"
    iso = d / "disc.iso"
    iso.write_bytes(bytes(2048 * 600))
    for args, want in (((), "CD"), (("--disc-type", "dvd"), "DVD")):
        assert events(iso, "--list", *args)[0]["type"] == want, f"{args} isn't {want}"
    print("ok  --delete-source only after a verified result; --disc-type")


def check_setup(m, tmp):
    """Console setup from the command line, on a copy of the program, so the settings and keys beside this one aren't touched. The keys are made up."""
    d = tmp / "setup"
    d.mkdir()
    shutil.copy(PROGRAM, d / PROGRAM.name)
    (d / m.SETTINGS_FILE.name).write_text(json.dumps({"theme": "light", "out_dir": "kept"}), "utf-8")

    def state(cid, *args):
        return next(e for e in events(*args, "--keys", program=d / PROGRAM.name) if e["event"] == "console" and e["console"] == cid)
    assert not state("switch")["ready"] and {"wii", "ps3", "vita", "switch"} <= {r["id"] for r in m.SETUP_ROWS}
    made_up = os.urandom(32).hex()
    keys = d / "dump" / "prod.keys"
    keys.parent.mkdir()
    keys.write_text(f"header_key = {made_up}\nmaster_key_00 = {os.urandom(16).hex()}\n", "utf-8")
    assert state("switch", "--setup", keys.parent)["ready"] and state("switch")["ready"], "the Switch keys weren't kept for the next run"
    saved = json.loads((d / m.SETTINGS_FILE.name).read_text("utf-8"))
    assert saved["theme"] == "light" and saved["out_dir"] == "kept", "setting up keys changed other settings"
    assert made_up not in cli("--keys", program=d / PROGRAM.name).lower(), "--keys must never show a key"
    assert not state("switch", "--forget-keys", "switch")["ready"] and not state("switch")["ready"], "the Switch keys weren't forgotten"
    (d / "empty").mkdir()
    ev = events("--setup", d / "empty", program=d / PROGRAM.name, code=1)
    assert ev[0]["event"] == "setup" and not ev[0]["ok"], ev
    info = events(make_rom(d / "a.z64"), "--info", program=d / PROGRAM.name)[0]
    assert info["event"] == "info" and "a.z64" in info["text"] and info["platform"] == "N64", info
    print("ok  --setup with a prod.keys is kept and forgotten again, other settings stay; --keys; --info")


def check_swap_script(m, tmp):
    """The script that puts a new exe in place of the old one: in a folder with a difficult name, while the old one is still in use, and
    when it never lets go."""
    text = m.SWAP_BAT
    assert "timeout" not in text and "pause" not in text, "timeout and pause need a keyboard, which the script doesn't have"
    if os.name == "nt":
        def swap(folder, hold, tries):
            d = tmp / folder
            d.mkdir()
            new, old = d / "Program.new.exe", d / "Program.exe"
            new.write_bytes(b"new")
            old.write_bytes(b"old")
            held = open(old, "rb")                                  # Windows doesn't replace an open file, as it doesn't a running exe
            bat = m.write_swap_script(new, old, reopen=False, tries=tries)
            m.spawn_swap(bat)
            time.sleep(hold)
            if tries > 5:
                assert new.exists(), "the new exe was moved while the old one was in use"
                held.close()
            end = time.time() + 30
            while bat.exists() and time.time() < end:
                time.sleep(0.1)
            assert not bat.exists(), "the script didn't finish, or left itself behind"
            held.close()
            return new.exists(), old.read_bytes(), d / m.log_path().name
        left, got, log = swap("Παιχνίδια é 100% & (1)", 2, 40)
        assert (left, got) == (False, b"new") and not log.exists(), (left, got)
        left, got, log = swap("in use é", 0, 2)
        assert (left, got) == (True, b"old") and "could not be put in place" in log.read_text("utf-8"), (left, got)
    out = cli("--report")
    assert m.APP_VER in out and "latest lines of the log" in out and str(Path.home()) not in out, out
    print("ok  the exe's update script" + (" (swapped in a folder with a difficult name; a failure is logged)" if os.name == "nt" else "") + "; --report")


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


def check_aes(m):
    """AES with whatever this system has (Windows' bcrypt, macOS's CommonCrypto, Linux's OpenSSL): the same known answers everywhere."""
    h = bytes.fromhex
    key, iv = h("2b7e151628aed2a6abf7158809cf4f3c"), h("000102030405060708090a0b0c0d0e0f")                  # NIST SP 800-38A, F.1 and F.2
    plain = h("6bc1bee22e409f96e93d7e117393172aae2d8a571e03ac9c9eb76fac45af8e51")
    ecb = h("3ad77bb40d7a3660a89ecaf32466ef97f5d3d58503b9699de785895a96fdbaaf")
    cbc = h("7649abac8119b246cee98e9b12e9197d5086cb9b507219ee95db113a917678b2")
    enc, dec, c = m.aes_ecb(key), m.aes_ecb(key, decrypt=True), m.AesCbc(key)
    for _ in range(2):                                                # a second call must not depend on the first
        assert enc(plain) == ecb and dec(ecb) == plain, "AES-ECB gives a wrong answer"
        assert c.crypt(plain, iv) == cbc and c.crypt(cbc, iv, decrypt=True) == plain, "AES-CBC gives a wrong answer"
    data = bytes(range(256)) * (3 * m.PS4_SECTOR // 256)
    got = hashlib.sha256(m.ps4_xts(key, iv)(data, 5)).hexdigest()
    assert got == "c1b35bd28fa7714f188db5e756a93c7c2e2649fe3f7932e3b840b9733a490b5d", f"AES-XTS gives a wrong answer: {got}"
    print(f"ok  AES: ECB, CBC and XTS give the known answers ({c.kind})")


def check_ncz_module(m, tmp):
    """An NCZ made from a made-up 'encrypted' NCA (an invented key, and a second range with its own counter, as an update's patch has) reads back
    as that NCA: block compressed as this program writes it, and as one zstd stream as nsz writes by default."""
    import zstandard
    from concurrent.futures import ThreadPoolExecutor
    size = 0x4000 + (3 << 20) + 0x1200
    plain = bytes(m.NCA_HEAD) + (b"Switch NSZ test data " * (size // 21 + 1))[:size - m.NCA_HEAD]
    key, ctr1, ctr2 = os.urandom(16), os.urandom(8) + bytes(8), os.urandom(8) + bytes(8)
    ranges = [(m.NCA_HEAD, 0x200000, 3, key, ctr1), (m.NCA_HEAD + 0x200000, size - m.NCA_HEAD - 0x200000, 4, key, ctr2)]
    rs = m.ncz_index(ranges)
    nca = bytes(plain[:m.NCZ_HEAD]) + m.ncz_crypt(rs, m.NCZ_HEAD, plain[m.NCZ_HEAD:])
    src = tmp / "test.nca"
    src.write_bytes(nca)
    with open(src, "rb") as f, open(tmp / "block.ncz", "w+b") as out, ThreadPoolExecutor(2) as pool:
        dg = m.ncz_write(out, f, 0, size, ranges, 3, pool, 2, lambda: False, lambda n: None)
        assert dg == hashlib.sha256(nca).digest(), "ncz_write's checksum isn't the NCA's"
    table = b"NCZSECTN" + len(ranges).to_bytes(8, "little") + b"".join(
        o.to_bytes(8, "little") + s.to_bytes(8, "little") + t.to_bytes(8, "little") + bytes(8) + k + c for o, s, t, k, c in ranges)
    (tmp / "solid.ncz").write_bytes(nca[:m.NCZ_HEAD] + table + zstandard.ZstdCompressor(level=3).compress(plain[m.NCZ_HEAD:]))
    for kind in ("block", "solid"):
        p = tmp / f"{kind}.ncz"
        with open(p, "rb") as f:
            r = m.NczReader(f, 0, p.stat().st_size)
            assert r.size == size, f"{kind} NCZ: size {r.size}, not {size}"
            got = b"".join(r.read(pos, 0x30000) for pos in range(0, size, 0x30000))
            assert got == nca, f"the {kind} NCZ doesn't read back as the NCA"
            assert r.read(0x5123, 0x777) == nca[0x5123:0x5123 + 0x777], f"the {kind} NCZ reads wrong after going back"
    print("ok  NCZ (block and solid) read back as the NCA, with two AES-CTR ranges")


def check_nsz(m, tmp):
    """A made-up decrypted Switch package (one NCA whose header and data are stored as they are, so no keys are needed) -> NSZ -> NSP: the same file."""
    d = tmp / "switch"
    d.mkdir()
    size = 0x4000 + (2 << 20)
    h = bytearray(m.NCA_HEAD)
    h[0x200:0x204] = b"NCA3"
    h[0x205] = 0                                                    # a program NCA: the kind that gets compressed
    h[0x208:0x210] = size.to_bytes(8, "little")
    h[0x210:0x218] = (0x0100000000C1C000).to_bytes(8, "little")
    h[0x240:0x248] = (m.NCA_HEAD // 0x200).to_bytes(4, "little") + (size // 0x200).to_bytes(4, "little")
    h[0x400 + 4] = 1                                                # its one section is stored as it is
    body = (b"decrypted game data " * (size // 20 + 1))[:size - m.NCA_HEAD - 4096] + os.urandom(4096)
    nca = d / "nca.bin"
    nca.write_bytes(bytes(h) + body)
    src = d / "CI Test.nsp"
    m.build_nsp([("0123456789abcdef0123456789abcdef.nca", size, nca, 0)], src)
    cli(src, "--to", "nsz", "-o", d / "nsz")
    nsz = d / "nsz" / "CI Test.nsz"
    assert nsz.is_file() and nsz.stat().st_size < src.stat().st_size // 2, "the NSZ wasn't made, or isn't compressed"
    cli(nsz, "--to", "nsp", "-o", d / "back")
    assert digest(d / "back" / "CI Test.nsp") == digest(src), "the NSZ didn't unpack to the same NSP"
    print("ok  Switch NSP -> NSZ -> NSP, the same file")


def check_updater_without_api(m, sums, names):
    """GitHub's API answers 403 once its hourly quota is used up: both update checks then read github.com's own pages."""
    import io
    import urllib.error
    app, mame = f"https://github.com/{m.APP_REPO}/releases/", "https://github.com/mamedev/mame/releases/"
    tag = "v" + m.APP_VER
    exes = [f"mame0999b_{a}.exe" for a in ("x64", "arm64")]
    pages = {app + "latest": (app + "tag/" + tag, "<pre><code>" + "\n".join(f"{sums[k]}  {names[k]}" for k in names) + "</code></pre>"),
             f"https://raw.githubusercontent.com/{m.APP_REPO}/{tag}/docs/releases/{m.APP_VER}.md": ("", "**What's new**"),
             mame + "latest": (mame + "tag/mame0999", "<html>"),
             mame + "download/mame0999/SHA256SUMS": ("", "".join(f"{'a' * 64} *{n}\n" for n in exes))}
    code = [403]

    class Answer(io.BytesIO):
        def geturl(self):
            return self.url

    def fake(url, timeout=30, method="GET"):
        if url.startswith("https://api.github.com/"):
            raise urllib.error.HTTPError(url, code[0], "rate limit exceeded", {}, None)
        r = Answer(b"" if method == "HEAD" else pages[url][1].encode())
        r.url, r.headers = url if method == "HEAD" else pages[url][0] or url, {"Content-Length": "1234"}
        return r

    real, m.http_get = m.http_get, fake
    try:
        for code[0] in (403, 429):
            r, kind = m.fetch_app_release(), m.app_asset_kind()
            assert (r["tag"], r["name"], r["sha"], r["size"]) == (tag, names[kind], sums[kind], 1234), r
            assert r["url"] == app + f"download/{tag}/{names[kind]}" and m.release_notes_lines(r["notes"]) == [("What's new", "")], r
            r = m.fetch_latest()
            assert r["num"] == 999 and r["exe"][0] in exes and r["exe"][2] == 1234 and r["sums"].endswith("/mame0999/SHA256SUMS"), r
        code[0] = 500
        for check in (m.fetch_app_release, m.fetch_latest):
            try:
                check()
            except urllib.error.HTTPError:
                continue
            raise AssertionError("only a refusal may be answered from the public pages")
    finally:
        m.http_get = real
    print("ok  update checks work when GitHub's API refuses them")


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
    assert m.ver_tuple("v2.1.1") < m.ver_tuple("v2.1.1.1") < m.ver_tuple("v2.1.1.2") < m.ver_tuple("v2.1.2") < m.ver_tuple("v2.1.2.1")
    print("ok  updater picks", ", ".join(kinds), "| this machine:", m.app_asset_kind())
    check_updater_without_api(m, sums, names)


def make_switch_nca(m, tid, ctype, text):
    """A made-up decrypted NCA (no keys needed). A program (ctype 0) has an exefs with a main.npdm, and a romfs with one file and its real hashes."""
    h, body = bytearray(m.NCA_HEAD), b""
    h[0x200:0x204], h[0x205] = b"NCA3", ctype
    h[0x210:0x218] = tid.to_bytes(8, "little")
    if ctype == 0:
        npdm = b"META" + bytes(0x6C) + (0x80).to_bytes(4, "little") + bytes(12) + b"ACI0" + bytes(12) + (tid & ~0x800).to_bytes(8, "little") + bytes(0x68)
        exefs = b"PFS0" + struct.pack("<III", 1, 16, 0) + struct.pack("<QQII", 0, len(npdm), 0, 0) + b"main.npdm".ljust(16, b"\0") + npdm
        data = text * (300000 // len(text))
        root = struct.pack("<6I", 0, 0, 0xFFFFFFFF, 0, 0xFFFFFFFF, 0)
        file = struct.pack("<IIQQII", 0, 0xFFFFFFFF, 0, len(data), 0xFFFFFFFF, 8) + b"data.bin"
        romfs = struct.pack("<10Q", 0x50, 0x50, 0, 0x50, len(root), 0x50 + len(root), 0, 0x50 + len(root), len(file), 0x100).ljust(0x50, b"\0")
        romfs = (romfs + root + file).ljust(0x100, b"\0") + data
        block = 0x4000
        hashes = b"".join(hashlib.sha256(romfs[i:i + block].ljust(block, b"\0")).digest() for i in range(0, len(romfs), block))
        ivfc = b"IVFC" + bytes(8) + struct.pack("<I", 3) + struct.pack("<QQII", 0, len(hashes), 14, 0) + struct.pack("<QQII", 0x4000, len(romfs), 14, 0)
        for idx, (sec, kind) in enumerate(((exefs, 1), (hashes.ljust(0x4000, b"\0") + romfs, 0))):
            sec = sec.ljust(-(-len(sec) // 0x200) * 0x200, b"\0")
            start = (m.NCA_HEAD + len(body)) // 0x200
            h[0x240 + 0x10 * idx:0x248 + 0x10 * idx] = struct.pack("<II", start, start + len(sec) // 0x200)
            fs = 0x400 + 0x200 * idx
            h[fs + 2], h[fs + 3], h[fs + 4] = kind, 2 if kind else 3, 1      # stored as it is, not encrypted
            if kind:
                h[fs + 0x2C:fs + 0x30] = (2).to_bytes(4, "little")           # its file list starts at the section's first byte
            else:
                h[fs + 8:fs + 8 + len(ivfc)] = ivfc
            body += sec
    h[0x208:0x210] = (len(h) + len(body)).to_bytes(8, "little")
    return bytes(h) + body


def check_rows(m, tmp):
    """The list's cells: two lines each where there is more to say, and a disc type only where it means something."""
    d = tmp / "rows"
    make_rom(d / "Game.z64")
    (d / "Disc.bin").write_bytes(bytes(2352 * 400))
    (d / "Disc.cue").write_text('FILE "Disc.bin" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n')
    app = m.HeadlessApp(m.CliOutput(as_json=True))
    app.out.tell = lambda *a, **k: None
    app.add_paths([str(d / "Game.z64"), str(d / "Disc.cue")])
    rom, disc = sorted(app.jobs, key=lambda j: j.path.suffix, reverse=True)
    rom.target, rom.action_text = "n64_v64", ""
    assert rom.row() == ("Game.z64", "→ .v64  ▾\nbyte-swapped", "N64\n1.0 MB", "Queued"), rom.row()
    rom.action_text = "→ ZAR (PS4 game folder)  (files only)"
    assert rom.row()[1] == "→ ZAR  ▾\nPS4 game folder, files only", rom.row()
    disc.platform = "PS1"
    assert disc.row()[2].startswith("PS1 · CD\n"), disc.row()
    disc.platform = "PS3"
    assert disc.row()[2].startswith("PS3\n"), disc.row()
    for status, result, cell in (("Building NUP 34%", "", "Building NUP 34%"), ("Done", "5.6 GB → 5.5 GB (98%) · 4m 05s", "Done in 4m 05s\n5.6 GB → 5.5 GB (98%)"),
                                 ("Done", "3s", "Done in 3s"), ("Failed (disk)", "no\nroom", "Failed (disk)\nno room"), ("Missing: a.bin, b.bin", "", "Missing files\na.bin, b.bin")):
        rom.status, rom.result = status, result
        assert rom.status_cell() == cell, rom.status_cell()
    print("ok  the list's rows: name, action, platform and status, each with its second line")


def check_window(m, tmp):
    """The main window shows what fits the moment: only the place to drop files, then where to save and Start, then the progress and Stop, then
    how it went. Skipped where no window can be opened."""
    try:
        import tkinter as tk
        root = tk.Tk()
    except Exception as e:  # noqa: BLE001  (no tkinter, or no display)
        print(f"--  the main window: not checked here ({e})")
        return
    root.withdraw()
    app = m.App(root, silent=True)

    def shown():
        return {n for n in ("title_lab", "add_btn", "all_btn", "clear_btn", "save_btn", "start_btn", "stop_btn", "open_btn", "log_btn", "cur_bar")
                if getattr(app, n).winfo_manager()}

    listed = {"add_btn", "all_btn", "clear_btn", "log_btn"}
    assert shown() == {"title_lab", "log_btn"}, shown()
    assert app.empty.winfo_manager(), "an empty list has no place to drop files"
    end = time.time() + 2                       # what starting up still does; after that there is nothing left to draw
    while time.time() < end:
        app.breathe()
        time.sleep(0.02)
    end = time.time() + 5
    while root.tk.dooneevent(2):                # 2: TCL_DONT_WAIT
        assert time.time() < end, "the window never comes to rest: something in it is drawn again and again"
    make_rom(tmp / "window" / "Game.z64")
    app.v["out_dir"].set(str(tmp / "window" / "out"))
    app.v["out_mode"].set("custom")
    assert "out" in app.save_btn.cget("text"), app.save_btn.cget("text")
    app.fill_save_menu()
    assert [app.save_menu.type(i) for i in range(app.save_menu.index("end") + 1)] == ["radiobutton", "radiobutton", "command", "separator", "checkbutton"]
    app.add_paths([str(tmp / "window" / "Game.z64")])
    assert shown() == listed | {"save_btn", "start_btn"}, shown()
    assert not app.empty.winfo_manager()
    app.jobs[0].set_target("n64_v64")
    app.start()
    assert shown() == listed | {"stop_btn", "cur_bar"}, shown()
    end = time.time() + 60
    while app.running and time.time() < end:
        app.breathe()
        time.sleep(0.02)
    assert app.jobs[0].status == "Done", (app.jobs[0].status, app.jobs[0].result)
    assert shown() == listed | {"open_btn"}, shown()
    assert app.status.cget("text").startswith("1 done in "), app.status.cget("text")
    app.clear_all()
    assert shown() == {"title_lab", "log_btn"}, shown()
    root.destroy()
    print("ok  the main window: empty, ready, working and finished each show their own controls")


def check_settings(m, tmp):
    """The settings window: its drop-downs in plain words store what the conversions read, and follow a setting changed elsewhere.
    Skipped where no window can be opened."""
    try:
        import tkinter as tk
        root = tk.Tk()
    except Exception as e:  # noqa: BLE001  (no tkinter, or no display)
        print(f"--  the settings window: not checked here ({e})")
        return
    root.withdraw()
    app = m.App(root, silent=True)
    v = app.v

    def pick(box, label):
        assert label in box.cget("values"), (label, box.cget("values"))
        box.set(label)
        box.event_generate("<<ComboboxSelected>>")
        app.breathe()
        return box.get()

    assert [app.nb.tab(i, "text") for i in range(app.nb.index("end"))] == ["General", "CHD", "Consoles", "Updates and about"]
    for page in ("CHD", "Consoles", "Updates and about", "General"):
        app.open_settings(page)
        app.breathe()
        assert app.nb.tab("current", "text") == page
    for label, value in app.EXISTS:
        pick(app.exists_box, label)
        assert v["exists"].get() == value
    pick(app.verify_box, "No")
    assert not v["verify_after"].get()
    for label, src, forever in (("Move them to the Recycle Bin", True, False), ("Delete them for good", True, True), ("Keep them", False, False)):
        pick(app.originals_box, label)
        assert (v["delete_src"].get(), v["delete_forever"].get(), v["verify_after"].get()) == (src, forever, True), label
        assert str(app.verify_box.cget("state")) == ("disabled" if src else "readonly"), label
    pick(app.names_box, "The game's title")
    assert v["name_format"].get() == "%TITLE%"
    pick(app.names_box, "My own pattern")
    v["name_format"].set("%TITLE% [%GAMEID%]")
    assert app.names_box.get() == "My own pattern"
    pick(app.names_box, "Same as the original")
    assert v["name_format"].get() == "%FILENAME%"
    pick(app.compression_box, "Smallest")
    assert v["compression"].get() == "Smallest"
    pick(app.theme_box, "Light")
    assert v["theme"].get() == "light" and app.t is m.THEMES["light"]
    v["exists"].set("Rename")
    app.apply_suggestions(False)
    assert (app.exists_box.get(), app.compression_box.get()) == ("Skip it", "Normal (recommended)"), (app.exists_box.get(), app.compression_box.get())
    root.destroy()
    print("ok  the settings window: four pages, and every drop-down stores what it says")


def check_setup_window(m, tmp):
    """Console setup's window: a row per console, its menu, keys taken and removed; and a game that needs keys says so in the list and leads there.
    The keys are made up and nothing is saved. Skipped where no window can be opened."""
    try:
        import tkinter as tk
        root = tk.Tk()
    except Exception as e:  # noqa: BLE001  (no tkinter, or no display)
        print(f"--  the Console setup window: not checked here ({e})")
        return
    root.withdraw()
    app = m.App(root, silent=True)
    app.save_settings = lambda: None

    def entries(cid):
        menu = app.fill_setup_menu(cid)
        return [menu.entrycget(i, "label") for i in range(menu.index("end") + 1) if menu.type(i) != "separator"]

    make_rom(tmp / "keys" / "Game.z64")
    app.add_paths([str(tmp / "keys" / "Game.z64")])
    job = app.jobs[0]
    job.status, job.result = "Failed (setup needed)", "this needs the PS3 package key: Console setup, PS3 packages, and choose your RPCS3"
    if not m.console_ready("ps3"):
        assert job.needs_setup() == "ps3" and job.status_cell() == "Needs keys\nClick to set up", job.status_cell()
    job.status, job.result = "Failed (setup needed)", "this needs chdman, which wasn't found"
    assert not job.needs_setup() and "chdman" in job.status_cell(), job.status_cell()
    app.v["switch_keys"].set("")
    app.show_console_setup("switch")
    app.breathe()
    assert list(app.setup_btns) == [r["id"] for r in m.SETUP_ROWS]
    assert "Licence list…" in entries("vita") and "Open download page in your browser" in entries("wii")
    assert "Remove these keys" not in entries("switch") and any("prod.keys" in x for x in entries(""))
    dump = tmp / "keys" / "dump"
    dump.mkdir()
    (dump / "prod.keys").write_text(f"header_key = {os.urandom(32).hex()}\nmaster_key_00 = {os.urandom(16).hex()}\n", "utf-8")
    job.status, job.result = "Failed (setup needed)", "this needs your own keys: Console setup, Switch, and choose your prod.keys"
    assert job.needs_setup() == "switch"
    app.setup_dropped([str(dump)], "")
    switch = m.setup_row("switch")
    assert app.setup_line(switch, {}) == ("ready", "From prod.keys in dump"), app.setup_line(switch, {})
    assert "Remove these keys" in entries("switch")
    assert (job.status, job.result) == ("Queued", ""), "a game that failed for want of keys doesn't wait for Start once they are there"
    app.setup_remove("switch")
    assert app.setup_line(switch, {})[0] == "needs"
    root.destroy()
    print("ok  the Console setup window: its rows and menus, keys taken and removed, and the list leads to it")


def check_steps(m, tmp):
    """While a game with an update becomes a NUP, every step says what it does and counts from 0 to 100 %: the checks before the unpacking too."""
    d = tmp / "steps"
    d.mkdir()
    base = 0x0100000000C1C000
    for n, (name, tid) in enumerate((("CI Game.nsp", base), ("CI Game [v393216].nsp", base | 0x800))):
        parts = []
        for ctype in (0, 1):
            p = d / f"{n}{ctype}.bin"
            p.write_bytes(make_switch_nca(m, tid, ctype, b"made-up game data %d " % n))
            parts.append((f"{n}{ctype}".rjust(32, "0") + ".nca", p.stat().st_size, p, 0))
        m.build_nsp(parts, d / name)
    app = m.HeadlessApp(m.CliOutput(as_json=True))
    app.v["switch_keys"].set("header_key = " + "11" * 32 + "\n")              # invented; nothing here is encrypted
    app.v["verify_after"].set(True)
    app.v["out_mode"].set("custom")
    app.v["out_dir"].set(str(d / "out"))
    app.add_paths([str(d / "CI Game.nsp"), str(d / "CI Game [v393216].nsp")])
    assert len(app.jobs) == 1, [j.path.name for j in app.jobs]
    app.jobs[0].target = "nup_raw"
    app.out.tell = lambda *a, **k: None               # its own lines would only clutter this output
    said, post = [], app.post

    def heard(kind, *what):                          # the status as it is when it is posted; the window reads it a moment later
        if kind == "job":
            said.append(what[0].status)
        post(kind, *what)
    app.post = heard
    assert app.run_blocking(timeout=120) and app.jobs[0].status == "Done", (app.jobs[0].status, app.jobs[0].result)
    steps = {}
    for status in said:
        if status == "Done":
            continue
        name, _, pct = status.rpartition(" ") if status.endswith("%") else (status.rstrip("…"), "", "")
        steps.setdefault(name, []).append(int(pct[:-1]) if pct else -1)       # -1: the step's name alone, before its first percentage
    assert list(steps) == ["Starting", "Unpacking the game", "Checking the game", "Checking update v6", "Building NUP", "Verifying"], steps
    for name in ("Unpacking the game", "Checking the game", "Checking update v6", "Building NUP", "Verifying"):
        assert steps[name][0] == -1 and steps[name] == sorted(steps[name]) and steps[name][-1] == 100, (name, steps[name])
    print("ok  steps shown while a Switch game with an update becomes a NUP: " + ", ".join(steps))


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


def make_xbox360_folder(game):
    """A made-up Xbox 360 game: a default.xex with only its IDs, an nxeart with a name and a picture, and some files."""
    (game / "data" / "sub").mkdir(parents=True)
    ids = struct.pack(">IIIIBBBB", 0x1234ABCD, 0, 0, 0x58580001, 2, 0, 2, 3)
    (game / "default.xex").write_bytes(b"XEX2" + struct.pack(">IIIII", 1, 0x1000, 0, 0x40, 1) + struct.pack(">II", 0x00040006, 0x80) + bytes(0x60) + ids + os.urandom(9_000))
    icon = b"\x89PNG\r\n\x1a\n" + os.urandom(500)
    art = bytearray(0xB000)
    art[0:4] = b"PIRS"
    title = "CI Gamé".encode("utf-16-be")
    art[0x1691:0x1691 + len(title)] = title
    art[0x1712:0x1716] = struct.pack(">I", len(icon))
    art[0x171A:0x171A + len(icon)] = icon
    (game / "nxeart").write_bytes(art)
    (game / "data" / "big.bin").write_bytes(os.urandom(3_000_001))                       # more blocks than one hash table covers
    (game / "data" / "sub" / "text.txt").write_bytes(b"hello " * 5_000)
    (game / "data" / "empty.bin").write_bytes(b"")
    return icon


def check_god(m, tmp):
    d = tmp / "god"
    game = d / "CI 360 (USA) (Disc 2)"
    icon = make_xbox360_folder(game)
    same = tree(game)
    cli(game, "--to", "iso", "-o", d / "iso")
    cli(game, "--to", "zar", "-o", d / "zar")
    iso, zar = next((d / "iso").glob("*.iso")), next((d / "zar").glob("*.zar"))
    made = {}
    for kind, src in (("folder", game), ("iso", iso), ("zar", zar)):
        assert "god" in cli(src, "--list"), f"the Xbox 360 {kind} isn't offered Games on Demand"
        cli(src, "--to", "god", "-o", d / kind)
        header = d / kind / "58580001" / "00007000" / "1234ABCD"
        assert header.is_file(), f"no package from the {kind}: {sorted(tree(d / kind))}"
        assert not list((d / kind).glob(".*")), f"temporary files were left behind: {list((d / kind).iterdir())}"
        made[kind] = header
    packs = [tree(h.parent) for h in made.values()]
    assert packs[0] == packs[1] == packs[2], "the package isn't the same from a folder, an ISO and a ZAR"
    header = made["iso"]
    raw, info = header.read_bytes(), m.god_info(header)
    assert (info["name"], info["title_id"], info["media_id"], info["disc"], info["discs"]) == ("CI Gamé", "58580001", "1234ABCD", 2, 3), info
    assert raw[0x171A:0x171A + len(icon)] == raw[0x571A:0x571A + len(icon)] == icon, "the game's icon isn't in the header"
    assert raw[0x32C:0x340] == hashlib.sha1(raw[0x344:]).digest(), "the header's own hash is wrong"
    cli(header, "--to", "god_iso", "-o", d / "back")
    back = next((d / "back").glob("*.iso"))
    a, b = back.read_bytes(), iso.read_bytes()
    assert a == b[:len(a)] and not any(b[len(a):]), "the package didn't give the same disc image back"
    for to in ("folder", "zar"):
        cli(header, "--to", to, "-o", d / "from")
    cli(next((d / "from").glob("*.zar")), "--to", "folder", "-o", d / "from zar")
    for out in [x for x in (d / "from").iterdir() if x.is_dir()] + list((d / "from zar").iterdir()):
        assert tree(out) == same, f"{out} doesn't hold the game's files"
    m.CHDMAN = m.find_chdman()
    chdman = bool(m.CHDMAN) and m.chdman_info()[1]            # not every machine has one, and an old one can't make DVDs
    if chdman:
        cli(header, "--to", "chd", "-o", d / "chd")
        cli(next((d / "chd").glob("*.chd")), "--to", "god", "-o", d / "from chd")
        assert tree(d / "from chd" / "58580001" / "00007000") == packs[0], "the package isn't the same through a CHD"
    assert "SKIP" in cli(iso, "--to", "god", "-o", d / "iso"), "an existing package wasn't left alone"
    cli(iso, "--to", "god", "-o", d / "iso", "--exists", "overwrite")
    assert tree(header.parent) == packs[0], "the package wasn't replaced with the same one"
    data = header.with_name(header.name + ".data") / "Data0000"
    bad = bytearray(data.read_bytes())
    bad[500_000] ^= 1
    data.write_bytes(bad)
    cli(header, "--to", "folder", "-o", d / "bad", code=1)
    assert not [x for x in (d / "bad").rglob("*") if x.is_file()], "a damaged package left files behind"
    full = m.GOD_SUBS, m.GOD_FILE_BLOCKS                      # smaller data files, so a small game needs several of them
    try:
        m.GOD_SUBS, m.GOD_FILE_BLOCKS = 1, 1 + 1 + m.GOD_PER_SUB
        src = m.god_source(iso)
        m.write_god(iso, src, "x", d / "many")
        assert len(m.god_info(d / "many")["files"]) > 3 and m.god_holds(d / "many", iso, src), "a package in several data files didn't read back"
    finally:
        m.GOD_SUBS, m.GOD_FILE_BLOCKS = full
    print("ok  Xbox 360 folder, ISO and ZAR -> Games on Demand -> ISO, folder and ZAR" + (", and through a CHD" if chdman else ""))


def check_switch_nup_first(m):
    """A Switch game becomes a NUP unless something else is chosen, but only when that can work: the game is there and the keys open all of it."""
    base, everything = 0x0100000000C1C000, {"header_key": b"", "titlekek_source": b"", "master_key_00": b"", "master_key_01": b""}

    def item(name, kind, tid, needs, **more):
        job = m.Job(Path(name))
        job.container, job.platform = "swxci" if name.endswith(".xci") else "swnsp", "Switch"
        title = {"kind": kind, "tid": tid, "base": base, "version": 0, "nup_needs": needs}
        job.nsps = [{"path": Path(name), "size": 1, "nsz": name.endswith(".nsz"), "xci": name.endswith(".xci"), "kind": kind, "tid": tid, "base": base,
                     "version": 0, "gen_idx": 0, "key_idx": 0, "ncas": [], "titles": [title], **more}]
        job.use_default()
        return job
    first = {"header_key", "titlekek_source", "master_key_00"}
    old = m.SWITCH_KEYS[0]
    try:
        m.SWITCH_KEYS[0] = everything
        for name in ("Game.nsp", "Game.xci", "Game.nsz"):
            job = item(name, "base", base, first)
            assert [k for k, _ in job.available_targets()][:2] == ["nup", "nup_raw"] and job.target == "nup", (name, job.available_targets())
        for needs in (first | {"master_key_02"}, None):             # a game newer than the keys, or without its ticket
            job = item("Game.nsp", "base", base, needs)
            assert job.target == "xci" and "nup" in [k for k, _ in job.available_targets()], job.available_targets()
        update = item("Update.nsp", "update", base | 0x800, first)
        assert update.target == "xci", "an update alone can't be a NUP"
        update.add_nsp(item("Game.nsp", "base", base, first))
        assert update.target == "nup", "the game joined its update, so the item can be a NUP"
        chosen = item("Game.nsp", "base", base, first)
        chosen.set_target("nsz")
        chosen.add_nsp(item("Update.nsp", "update", base | 0x800, first))
        assert chosen.target == "nsz", "a chosen target must stay when an update joins"
        early = item("Update.nsp", "update", base | 0x800, first)
        early.set_target("xci")                                     # chosen while it was also the usual one
        early.add_nsp(item("Game.nsp", "base", base, first))
        assert early.target == "xci", "a chosen target must stay when the game joins its update"
        m.SWITCH_KEYS[0] = None
        assert item("Game.nsp", "base", base, first).target == "xci", "no keys, so no NUP"
    finally:
        m.SWITCH_KEYS[0] = old
    print("ok  Switch games become a NUP by default when they can")


def check_menu_formats(m):
    """The right-click menu offers NUP first for Switch games. On Windows (in a registry key of its own): a menu from before that is noticed and rewritten."""
    for ext in (".nsp", ".xci", ".nsz"):
        assert m.CTX_TARGETS[ext][0] == "nup", ext
    assert any(k.endswith("to-nup") and "*.nsp" in pats for k, _n, _d, _c, pats, _f in m.thunar_entries(["gfce"])), "Thunar isn't offered NUP"
    if os.name != "nt":
        print("ok  right-click menu: NUP first for Switch games")
        return
    import winreg as reg
    top = rf"Software\gfce-ci-{os.getpid()}"
    where = {"base": top + r"\files", "dirbase": top + r"\folder"}
    sub = where["base"] + r"\.nsp\shell\CHDManager.To\shell"
    now = m.CTX_TARGETS[".nsp"]
    try:
        m.CTX_TARGETS[".nsp"] = ("xci", "nsz")
        m.ctx_menu_install(**where)
        assert not m.ctx_menu_outdated(**where), "a menu just added is called outdated"
        m.CTX_TARGETS[".nsp"] = now
        assert m.ctx_menu_outdated(**where), "a menu without NUP isn't noticed"
        m.ctx_menu_install(**where)
        assert m._ctx_subkeys(reg, sub) == ["01nup", "02xci", "03nsz"], m._ctx_subkeys(reg, sub)
        assert not m.ctx_menu_outdated(**where)
        m.ctx_menu_remove(**where)
        assert not m._ctx_subkeys(reg, where["base"]), "the menu wasn't taken out completely"
    finally:
        m.CTX_TARGETS[".nsp"] = now
        m._ctx_delete_tree(reg, top)
    print("ok  right-click menu: NUP first for Switch games, an older menu is rewritten")


def check_bulk_targets(m):
    """Setting several files at once: what is offered, how many files each choice fits, and which target each file then gets."""
    class Row:
        container = ""

        def __init__(self, name, platform, *keys):
            self.path, self.platform, self.keys = Path(name), platform, keys

        def available_targets(self):
            return [(k, m.target_label(k)) for k in self.keys]
    one = Row("One track.chd", "PS1", "cue", "iso", "verify", "recompress")
    audio = Row("With audio.chd", "PS1", "cue_split", "cue_single", "verify", "recompress")
    god = Row("Package", "Xbox 360", "god_iso")
    ps4, ps5 = Row("a", "PS4", "folder", "zar"), Row("b", "PS5", "zar")
    discs = Row("Discs.pbp", "PS1", "chd", "chd_d1", "chd_d2")
    switch = Row("Game.nsp", "Switch", "xci", "nsz")
    got = {k: (label, picks) for k, label, picks in m.bulk_targets([one, audio, god, ps4, ps5, discs, switch])}
    assert got["iso"] == ("→ ISO", {one: "iso", god: "god_iso"}), got["iso"]
    assert got["cue"] == ("→ CUE/BIN", {one: "cue", audio: "cue_split"}), got["cue"]
    assert got["zar"] == ("→ ZAR", {ps4: "zar", ps5: "zar"}), got["zar"]
    assert got["chd"][1] == {discs: "chd"} and not any(k.startswith("chd_d") for k in got), list(got)
    assert got["nsz"][1] == {switch: "nsz"}, "formats of every console are offered"
    checks = [m.is_check(k) for k in got]
    assert checks == sorted(checks) and any(checks), list(got)
    disc, zar = Row("Game.iso", "Xbox 360", "chd", "god"), Row("Game.zar", "Xbox 360", "iso", "god")
    assert {k: p for k, _l, p in m.bulk_targets([disc, zar, one])}["god"] == {disc: "god", zar: "god"}, "Games on Demand is not offered together"
    assert m.bulk_targets([]) == []
    print("ok  set together:", ", ".join(got))


def check_file_dialogs(m):
    """Linux: what the desktop's file window is asked for (the window itself needs a desktop, so it isn't opened here)."""
    d, types = m.DesktopFileDialogs, [("PBP files", "*.pbp"), ("All files", "*.*")]
    assert d.command("kdialog", "kdialog", "many", "Add", "/roms/", types, 7) == [
        "kdialog", "--title", "Add", "--attach", "7", "--multiple", "--separate-output", "--getopenfilename", "/roms/",
        "PBP files (*.pbp *.PBP)|All files (*)"]
    assert d.command("zenity", "zenity", "many", "Add", "/roms/", types, 0) == [
        "zenity", "--file-selection", "--title=Add", "--filename=/roms/", "--multiple", "--separator=\n",
        "--file-filter=PBP files | *.pbp *.PBP", "--file-filter=All files | *"]
    assert d.command("kdialog", "kdialog", "folder", "Add", "/roms/", [], 0)[-2:] == ["--getexistingdirectory", "/roms/"]
    assert "--directory" in d.command("zenity", "zenity", "folder", "Add", "/roms/", [], 0)
    print("ok  the desktop's file windows are asked for the right thing")


def main():
    sys.stdout.reconfigure(line_buffering=True)        # each result is in the log at once, so a run that hangs shows how far it got
    faulthandler.dump_traceback_later(HANG_AFTER, exit=True)       # and then every thread says where it is; a normal run takes about a minute
    m = load_program()
    with tempfile.TemporaryDirectory(prefix="gfce-ci-") as t:
        tmp = Path(t)
        block_tkinter(tmp)
        check_version(m)
        check_updater(m)
        check_switch_labels(m)
        check_switch_nup_first(m)
        check_menu_formats(m)
        check_bulk_targets(m)
        check_file_dialogs(m)
        check_accented_names(m, tmp)
        check_squashfs_module(m, tmp)
        check_n64(tmp)
        check_refused_inputs(tmp)
        check_json(tmp)
        check_source_deletion(tmp)
        check_setup(m, tmp)
        check_swap_script(m, tmp)
        check_ps4_zar(m, tmp)
        check_ps3_squashfs(m, tmp)
        check_god(m, tmp)
        check_aes(m)
        check_ncz_module(m, tmp)
        check_nsz(m, tmp)
        check_steps(m, tmp)
        check_rows(m, tmp)
        check_window(m, tmp)
        check_settings(m, tmp)
        check_setup_window(m, tmp)
    faulthandler.cancel_dump_traceback_later()
    print("all checks passed")


if __name__ == "__main__":
    main()
