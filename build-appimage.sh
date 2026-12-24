#!/bin/sh
# Builds the Linux AppImage:  dist/Game-Format-Converter-Enhanced-<version>-<x86_64 or aarch64>.AppImage
# for the machine it runs on: an x86_64 Linux makes the x86_64 AppImage, an ARM64 (aarch64) Linux the aarch64 one.
# One file with everything inside: the program, Python with Tk (python-build-standalone), tkdnd (drag and drop), zstandard,
# chdman built from MAME's source, and gameInfo.db. Nothing has to be installed to run it (Bazzite, SteamOS and other image-based systems too).
#
# Usage, on any x86_64 or aarch64 Linux with podman or docker:   ./build-appimage.sh
# The build runs inside Ubuntu 22.04, so the AppImage runs on Linux from 2022 on (glibc 2.35 or newer).
# Every download is checked against the SHA-256 below; build/appimage-cache keeps them (and the chdman build) for next time.
# ./build-appimage.sh --inside runs the build steps directly (what the container does; needs Ubuntu 22.04 or alike, as root).
# UBUNTU_MIRROR=http://mirrors.edge.kernel.org/ubuntu ./build-appimage.sh   uses another Ubuntu mirror when the main one is slow.
set -eu

MAME_TAG=mame0289
MAME_SHA=0929cc749afabcef892900e10dd90bd8b05f94a7dde8f367ac6a5d2082589f84
ARCH=$(uname -m)
case "$ARCH" in
x86_64)
    PY_SHA=c2ff2e97422f5d3896a16e0317fd212ba977bbf2688d93a6f7a03d817506bd30
    ZSTD_WHL=zstandard-0.25.0-cp314-cp314-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl
    ZSTD_SHA=e09bb6252b6476d8d56100e8147b803befa9a12cea144bbe629dd508800d1ad0
    TOOL_SHA=ed4ce84f0d9caff66f50bcca6ff6f35aae54ce8135408b3fa33abfc3cb384eb0
    RUNTIME_SHA=2fca8b443c92510f1483a883f60061ad09b46b978b2631c807cd873a47ec260d
    MAME_TARGET=linux_x64 ;;
aarch64|arm64)
    ARCH=aarch64
    PY_SHA=38fd50f07170adc29d481913d1c30b17ecb538fbe290315fe1f83d84fdd5b694
    ZSTD_WHL=zstandard-0.25.0-cp314-cp314-manylinux2014_aarch64.manylinux_2_17_aarch64.manylinux_2_28_aarch64.whl
    ZSTD_SHA=223415140608d0f0da010499eaa8ccdb9af210a543fac54bce15babbcfc78439
    TOOL_SHA=f0837e7448a0c1e4e650a93bb3e85802546e60654ef287576f46c71c126a9158
    RUNTIME_SHA=00cbdfcf917cc6c0ff6d3347d59e0ca1f7f45a6df1a428a0d6d8a78664d87444
    MAME_TARGET=linux ;;            # MAME's own ARM64 build: its x64 target would ask the compiler for x86-64 code
*)  echo "Only x86_64 and aarch64 (ARM64) Linux can build the AppImage, not $ARCH." >&2; exit 1 ;;
esac
PY_FILE=cpython-3.14.10+20261110-$ARCH-unknown-linux-gnu-install_only_stripped.tar.gz
PY_URL=https://github.com/astral-sh/python-build-standalone/releases/download/20261110/$PY_FILE
PY_VER=3.14.10
TKSRC_SHA__tkinter_c=a52ac62ff1a6e09d9bed70be4043d08cadfb2dd5a3e9b1a8f010fb28843dc63c
TKSRC_SHA_tkappinit_c=27f8a06f46cd8e4578999f7e3edbd862dfc18a98b2085a367afaf7c59899bb93
TKSRC_SHA_tkinter_h=e3ee25f18ddc2a6e3d48ebec11672d46729e9802250129b701504d20c710abb4
TKSRC_SHA_clinic__tkinter_c_h=7b7a43ef4badd3adf25a65867433458ab9e94438d07d0aac562abc8f3fe4c8bd
XFT_VER=2.3.8
XFT_SHA=32e48fe2d844422e64809e4e99b9d8aed26c1b541a5acf837c5037b8d9f278a8
TKDND_VER=2.9.5
TKDND_SHA=7ab2d1d7c0f57a5dc7f6d5542895b44762a31a01621c9d7f80f3bbd67c7bcc39
TOOL_URL=https://github.com/AppImage/appimagetool/releases/download/1.9.1/appimagetool-$ARCH.AppImage
RUNTIME_URL=https://github.com/AppImage/type2-runtime/releases/download/20251108/runtime-$ARCH
RUNTIME_LICENSE_SHA=aa154fc9070614bbe7921f89db11efd1dba7a1f3a41685958110e2230f9c0ca1
IMAGE=docker.io/library/ubuntu:22.04
ID=game-format-converter-enhanced

root=$(cd "$(dirname "$0")" && pwd)

if [ "${1:-}" != "--inside" ]; then
    engine=$(command -v podman || command -v docker || true)
    [ -n "$engine" ] || { echo "Needs podman or docker (or run '$0 --inside' on Ubuntu 22.04 as root)." >&2; exit 1; }
    exec "$engine" run --rm -e UBUNTU_MIRROR="${UBUNTU_MIRROR:-}" -v "$root:/src:Z" "$IMAGE" sh /src/build-appimage.sh --inside
fi

cache=$root/build/appimage-cache
work=$root/build/appimage
mkdir -p "$cache" "$root/dist"

echo "== Build tools"
export DEBIAN_FRONTEND=noninteractive
printf 'Acquire::http::Timeout "30";\nAcquire::Retries "5";\n' > /etc/apt/apt.conf.d/99gfc-retries    # a stalled mirror is retried, not waited on forever
if [ -n "${UBUNTU_MIRROR:-}" ]; then      # e.g. UBUNTU_MIRROR=http://mirrors.edge.kernel.org/ubuntu when archive.ubuntu.com is slow
    sed -i "s#http://archive.ubuntu.com/ubuntu#$UBUNTU_MIRROR#; s#http://security.ubuntu.com/ubuntu#$UBUNTU_MIRROR#" /etc/apt/sources.list
fi
apt-get update -qq
apt-get install -y -qq --no-install-recommends build-essential python3 curl ca-certificates file icoutils \
    pkg-config libsdl2-dev libfontconfig-dev tk8.6-dev libxcursor-dev libxss1 patchelf >/dev/null 2>&1   # (MAME's project generator asks for SDL even when only its tools are built)

get() {   # get URL FILE SHA256: download into the cache (once) and check it
    if [ ! -f "$cache/$2" ]; then
        curl -sSfL -o "$cache/$2.part" "$1" || { rm -f "$cache/$2.part"; echo "Could not download $1" >&2; exit 1; }
        mv "$cache/$2.part" "$cache/$2"
    fi
    echo "$3  $cache/$2" | sha256sum -c --quiet - || { rm -f "$cache/$2"; echo "Checksum mismatch: $2 (the download was discarded)" >&2; exit 1; }
}

echo "== Downloads"
get "https://github.com/mamedev/mame/archive/refs/tags/$MAME_TAG.tar.gz" "$MAME_TAG.tar.gz" "$MAME_SHA"
get "$PY_URL" "$PY_FILE" "$PY_SHA"
[ -f "$cache/$ZSTD_WHL" ] || zstd_url=$(curl -sSf https://pypi.org/pypi/zstandard/0.25.0/json \
    | python3 -c "import sys, json; print(next(u['url'] for u in json.load(sys.stdin)['urls'] if u['filename'] == '$ZSTD_WHL'))")
get "${zstd_url:-}" "$ZSTD_WHL" "$ZSTD_SHA"
get "https://github.com/petasis/tkdnd/archive/refs/tags/tkdnd-release-test-v$TKDND_VER.tar.gz" "tkdnd-$TKDND_VER.tar.gz" "$TKDND_SHA"
get "$TOOL_URL" "appimagetool-$ARCH.AppImage" "$TOOL_SHA"
get "$RUNTIME_URL" "runtime-$ARCH" "$RUNTIME_SHA"
gamedb=$(python3 - "$root/CHD_Manager.pyw" <<'EOF'
import re, sys
src = open(sys.argv[1], encoding="utf-8").read()
m = re.search(r'GAMEDB_FILE = \("gameInfo\.db", "([^"]+)"\s*"([^"]+)", "([0-9a-f]{64})"\)', src)
print(m.group(1) + m.group(2), m.group(3))
EOF
)
get "${gamedb% *}" gameInfo.db "${gamedb#* }"

echo "== chdman (MAME $MAME_TAG, tools only; the first build takes a while)"
chdman=$cache/chdman-$MAME_TAG-$ARCH
if [ ! -x "$chdman" ]; then
    rm -rf "$work/mame" && mkdir -p "$work/mame"
    tar -xzf "$cache/$MAME_TAG.tar.gz" -C "$work/mame" --strip-components=1
    opts="TOOLS=1 EMULATOR=0 NOWERROR=1 PYTHON_EXECUTABLE=python3 USE_QTDEBUG=0 NO_USE_PORTAUDIO=1 NO_USE_PULSEAUDIO=1 NO_USE_MIDI=1 NO_X11=1 NO_OPENGL=1"
    {   # MAME's project generator first, on its own: the chdman-only target below would otherwise be passed to its build too
        make -C "$work/mame" -j"$(nproc)" $opts 3rdparty/genie/bin/linux/genie &&
        make -C "$work/mame" -j"$(nproc)" $opts LDOPTS="-static-libstdc++ -static-libgcc" MAKEPARAMS="-R chdman" "$MAME_TARGET"
    } >"$work/mame-build.log" 2>&1 \
        || { tail -40 "$work/mame-build.log"; echo "The chdman build failed (whole log: build/appimage/mame-build.log)." >&2; exit 1; }
    strip -o "$chdman" "$work/mame/chdman"
    rm -rf "$work/mame"
fi
"$chdman" --help 2>&1 | head -1

echo "== AppDir"
ver=$(sed -n 's/^APP_VER = "\([^"]*\)".*/\1/p' "$root/CHD_Manager.pyw")
app=$work/AppDir
share=$app/usr/share/$ID
rm -rf "$app" && mkdir -p "$app/usr/python" "$share"
tar -xzf "$cache/$PY_FILE" -C "$app/usr/python" --strip-components=1
py=$app/usr/python/bin/python3
"$py" -m pip install --quiet --no-index --no-compile --disable-pip-version-check --root-user-action=ignore "$cache/$ZSTD_WHL"
"$py" -m pip uninstall --quiet -y pip >/dev/null 2>&1 || true
lib=$(echo "$app"/usr/python/lib/python3.*)
# The Tk that comes with python-build-standalone draws text with old X bitmap fonts only (no Xft), so every label would be
# 'fixed'. Python's Tk bridge is rebuilt here against Ubuntu's Tk 8.6, which uses the desktop's own fonts (Xft + fontconfig),
# and that Tk is bundled. fontconfig, freetype and the X libraries themselves come from the system, as AppImages should.
mkdir -p "$work/clinic"
for f in _tkinter.c tkappinit.c tkinter.h clinic/_tkinter.c.h; do
    flat=$(echo "$f" | tr / _)
    eval sha=\$TKSRC_SHA_$(echo "$flat" | tr -c 'a-zA-Z0-9\n' _)
    get "https://raw.githubusercontent.com/python/cpython/v$PY_VER/Modules/$f" "cpython-$PY_VER-$flat" "$sha"
    cp "$cache/cpython-$PY_VER-$flat" "$work/$f"
done
inc=$(echo "$app"/usr/python/include/python3.*)
gcc -O2 -shared -fPIC -DWITH_APPINIT=1 -DPy_BUILD_CORE_MODULE -I"$inc" -I"$inc/internal" -I/usr/include/tcl8.6 -o "$lib/lib-dynload/$(basename "$lib"/lib-dynload/_tkinter*.so)" \
    "$work/_tkinter.c" "$work/tkappinit.c" -ltk8.6 -ltcl8.6 -Wl,--disable-new-dtags,-rpath,'$ORIGIN/../../../../lib'
mkdir -p "$app/usr/lib" "$app/usr/share/tcltk"
for l in libtk8.6.so libtcl8.6.so libXss.so.1 libXrender.so.1 libXcursor.so.1 libXfixes.so.3; do cp -L "/usr/lib/$ARCH-linux-gnu/$l" "$app/usr/lib/"; done
cp -r /usr/share/tcltk/tcl8.6 /usr/share/tcltk/tk8.6 "$app/usr/share/tcltk/"
for p in libtcl8.6 libtk8.6 libxss1 libxrender1 libxcursor1 libxfixes3; do      # their licenses travel with them
    mkdir -p "$app/usr/share/doc/$p" && cp "/usr/share/doc/$p/copyright" "$app/usr/share/doc/$p/"
done
# libXft is built here: Ubuntu 22.04's older one spaces every letter of a monospace font by the font's widest glyph, which
# pulls the log's text far apart with fonts like Noto Sans Mono (the default on Fedora and Bazzite).
get "https://www.x.org/releases/individual/lib/libXft-$XFT_VER.tar.gz" "libXft-$XFT_VER.tar.gz" "$XFT_SHA"
rm -rf "$work/xft" && mkdir -p "$work/xft"
tar -xzf "$cache/libXft-$XFT_VER.tar.gz" -C "$work/xft" --strip-components=1 --no-same-owner      # (or the unpacked files belong to an odd user outside the container)
(cd "$work/xft" && ./configure --prefix=/usr --disable-static && make -j"$(nproc)") >"$work/xft-build.log" 2>&1 \
    || { tail -40 "$work/xft-build.log"; echo "The libXft build failed (whole log: build/appimage/xft-build.log)." >&2; exit 1; }
strip --strip-unneeded -o "$app/usr/lib/libXft.so.2" "$work/xft/src/.libs/libXft.so.2"
mkdir -p "$app/usr/share/doc/libxft2" && cp "$work/xft/COPYING" "$app/usr/share/doc/libxft2/copyright"
# Drag and drop: Tk has none of its own on Linux, the tkdnd package adds it. Built from source, because Ubuntu 22.04's tkdnd (2.6)
# garbles every path with a non-English letter in it. It sits next to tcl8.6, where Tcl looks for packages by itself.
rm -rf "$work/tkdnd" && mkdir -p "$work/tkdnd"
tar -xzf "$cache/tkdnd-$TKDND_VER.tar.gz" -C "$work/tkdnd" --strip-components=1 --no-same-owner
(cd "$work/tkdnd" && ./configure --with-tcl=/usr/lib/tcl8.6 --with-tk=/usr/lib/tk8.6 && make) >"$work/tkdnd-build.log" 2>&1 \
    || { tail -40 "$work/tkdnd-build.log"; echo "The tkdnd build failed (whole log: build/appimage/tkdnd-build.log)." >&2; exit 1; }
dnd=$app/usr/share/tcltk/tkdnd$TKDND_VER
mkdir -p "$dnd" "$app/usr/share/doc/tkdnd"
cp "$work/tkdnd/pkgIndex.tcl" "$work"/tkdnd/library/*.tcl "$dnd/"
strip -o "$dnd/libtkdnd$TKDND_VER.so" "$work/tkdnd/libtkdnd$TKDND_VER.so"
patchelf --set-rpath '$ORIGIN/../../../lib' "$dnd/libtkdnd$TKDND_VER.so"
patchelf --set-rpath '$ORIGIN' "$app/usr/lib/libXcursor.so.1"
cp "$work/tkdnd/license.terms" "$app/usr/share/doc/tkdnd/"
get "https://raw.githubusercontent.com/AppImage/type2-runtime/20251108/LICENSE" type2-runtime-LICENSE "$RUNTIME_LICENSE_SHA"
mkdir -p "$app/usr/share/doc/appimage-runtime" && cp "$cache/type2-runtime-LICENSE" "$app/usr/share/doc/appimage-runtime/LICENSE"
rm -rf "$app"/usr/python/lib/libtcl9* "$app"/usr/python/lib/tcl9* "$app"/usr/python/lib/tk9* "$app"/usr/python/lib/itcl* "$app"/usr/python/lib/thread*
rm -rf "$lib/test" "$lib/idlelib" "$lib/ensurepip" "$lib/lib2to3" "$lib/turtledemo" "$lib"/config-*/libpython*.a "$app/usr/python/include"
find "$app/usr/python" -name __pycache__ -type d -prune -exec rm -rf {} +
cp "$root/CHD_Manager.pyw" "$root/LICENSE" "$root/THIRD_PARTY_NOTICES.txt" "$root/README.md" "$cache/gameInfo.db" "$share/"
cp "$chdman" "$share/chdman"
# MAME links SDL2 even into its tools, but chdman only refers to SDL for the clipboard (MAME's osdlib_unix.cpp), which a
# command-line tool never uses. Rather than need libSDL2 on the system (a plain Ubuntu doesn't have it) or bundle it with
# the ~25 libraries it pulls in, a stand-in libSDL2-2.0.so.0 with just those functions ("no clipboard") is bundled.
cat > "$work/sdl_stub.c" <<'STUB'
#include <stdlib.h>
int SDL_HasClipboardText(void) { return 0; }
char *SDL_GetClipboardText(void) { char *s = malloc(1); if (s) s[0] = 0; return s; }
int SDL_SetClipboardText(const char *text) { (void)text; return -1; }
const char *SDL_GetError(void) { return "no clipboard in this chdman"; }
void SDL_free(void *mem) { free(mem); }
STUB
gcc -O2 -shared -fPIC -Wl,-soname,libSDL2-2.0.so.0 -o "$app/usr/lib/libSDL2-2.0.so.0" "$work/sdl_stub.c"
missing=$(nm -D --undefined-only "$share/chdman" | awk '$2 ~ /^SDL_/ {sub(/@.*/, "", $2); print $2}' | while read -r s; do
    nm -D --defined-only "$app/usr/lib/libSDL2-2.0.so.0" | awk '{print $3}' | grep -qx "$s" || echo "$s"; done)
[ -z "$missing" ] || { echo "chdman uses SDL functions the stand-in lacks: $missing" >&2; exit 1; }
patchelf --set-rpath '$ORIGIN/../../lib' "$share/chdman"
cat > "$app/AppRun" <<EOF
#!/bin/sh
here=\$(dirname "\$(readlink -f "\$0")")
export TCL_LIBRARY="\$here/usr/share/tcltk/tcl8.6" TK_LIBRARY="\$here/usr/share/tcltk/tk8.6"
exec "\$here/usr/python/bin/python3" -I "\$here/usr/share/$ID/CHD_Manager.pyw" "\$@"
EOF
chmod 755 "$app/AppRun" "$share/chdman"
cat > "$app/$ID.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Game Format Converter Enhanced
Comment=Convert game images and files between formats
Exec=$ID %F
Icon=$ID
Categories=Utility;
Terminal=false
EOF
rm -rf "$work/icons" && mkdir -p "$work/icons"
icotool -x -o "$work/icons" "$root/assets/icon.ico"
cp "$(ls -S "$work"/icons/*.png | head -1)" "$app/$ID.png"        # the largest size in the .ico
ln -sf "$ID.png" "$app/.DirIcon"

echo "== Test run inside the build"
if ldd "$share/chdman" | grep -E "not found|libSDL2.* => /usr/lib"; then
    echo "chdman doesn't load only the bundled SDL2." >&2; exit 1
fi
"$share/chdman" --help 2>&1 | head -1
"$app/AppRun" cli --version
env -i "$py" -I -c "import _tkinter, zstandard; print('Tk', _tkinter.TK_VERSION, '+ zstandard', zstandard.__version__)"
ldd "$lib"/lib-dynload/_tkinter*.so | grep -E "not found|=> /usr/lib/$ARCH" && { echo "The Tk bridge doesn't load only the bundled Tk." >&2; exit 1; } || true
if ldd "$dnd/libtkdnd$TKDND_VER.so" | grep -E "not found|libXcursor.* => /(usr/)?lib/"; then
    echo "tkdnd doesn't load the bundled libXcursor." >&2; exit 1
fi

echo "== AppImage"
out=$root/dist/Game-Format-Converter-Enhanced-$ver-$ARCH.AppImage
chmod +x "$cache/appimagetool-$ARCH.AppImage"
ARCH=$ARCH "$cache/appimagetool-$ARCH.AppImage" --appimage-extract-and-run --no-appstream \
    --runtime-file "$cache/runtime-$ARCH" "$app" "$out" >"$work/appimagetool.log" 2>&1 \
    || { cat "$work/appimagetool.log"; exit 1; }
chmod 755 "$out"
echo
echo "Done: $out ($(du -h "$out" | cut -f1))"
echo "For the release notes (the updater reads the checksum from the line that names the file):"
(cd "$root/dist" && sha256sum "$(basename "$out")")
