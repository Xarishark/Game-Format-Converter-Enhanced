# Game Format Converter Enhanced

> **This is an independent fork, maintained by [Xarishark](https://github.com/Xarishark).** It is called **Game Format Converter Enhanced** so it isn't mistaken for the original program (an older copy that updates itself keeps its old file name, and both names keep working). It adds features and fixes of its own (see [What this fork adds](#what-this-fork-adds)); all changes in this fork are by Xarishark. It has no relation to the original project and is not endorsed by it, so please report problems with this fork [here](../../issues), not upstream. It is based on [Game Format Converter by Mr-Shizzy](https://github.com/Mr-Shizzy/Game-Format-Converter), used under the GPL; see [Credits and license](#credits-and-license).

**Formerly CHD Manager.** It was renamed in 2.1.0 because it now converts far more than CHDs. If you have an older CHD Manager, see [Coming from CHD Manager?](#coming-from-chd-manager).

A friendly app that converts game disc images and game files from one format to another, and the front end for MAME's `chdman`. Add your files, pick what each one should become, and press Start. It works out what each file is, only offers conversions that can work, checks there is room on the drive before it starts, and verifies what it wrote.

It covers **CHD, PBP, CDI, VCD, CSO/ZSO, ECM, ISO, CUE/BIN, GDI** (PlayStation, Dreamcast, Saturn, Sega CD, PSP), **RVZ, WIA, WBFS, GCZ, CISO, WUX/WUD** (GameCube, Wii, Wii U), **ZAR, ISO and game folders** (Xbox 360), **trimmed `.xiso.iso`** (original Xbox), **ISO, game folders, SquashFS and `.pkg`** (PlayStation 3; SquashFS for Batocera), **ZAR, game folders and fake `.pkg`** (PS4, for shadPS4), **ZAR, game folders and fake `.pkg`** (PS5, for KytyPS5 and SharpEmu), **ZAR and game folders** (PS3 disc folders, experimental; PS Vita dumps, zipped or loose), **game folders, ZAR and ISO from `.pkg`** (PS Vita and PSP, as pkg2zip unpacks them), **NSP, NSZ, XCI and NUP** (Nintendo Switch and Switch 2), **`.zcci`, `.cia`, `.3ds`** (Nintendo 3DS), **`.z64`, `.v64`, `.n64`** (Nintendo 64 byte orders), **SNES, Mega Drive, PC Engine and Nintendo DS ROM tools** (copier headers, shuffled layouts, trimming, checks) and **Games on Demand packages** (Xbox 360, to ISO).

> **No keys are in this repository or in any release:** no encryption or decryption keys, no firmware, no BIOS files and no games, and the program never downloads any. The source holds only SHA-256 fingerprints, which can recognise a key but can't be turned back into one. The few conversions that need keys read them from an emulator you already have; see [Keys](#keys-and-what-the-program-does-not-contain).

It is portable: one folder, nothing installed. CHD conversions are done by `chdman` from the [MAME](https://github.com/mamedev/mame) project; every other format is handled by the program's own code.

![Game Format Converter Enhanced, dark theme](docs/screenshot-dark.png)

<details>
<summary>Light theme, settings and Console setup</summary>

![Game Format Converter Enhanced, light theme](docs/screenshot-light.png)

![The General page of the settings window](docs/screenshot-settings.png)

![The Updates and about page of the settings window](docs/screenshot-about.png)

![Console setup](docs/screenshot-console-setup.png)

</details>

## What this fork adds

Everything in this section is by Xarishark and is not in the original project. **No keys are included or downloaded**; the conversions that need them read them from an emulator you already have (see [Keys](#keys-and-what-the-program-does-not-contain)).

- **Console setup:** one window with a row per console that needs keys (Wii, PS3, PSP, PS Vita, PS4 fake packages, Switch). Each row has its own *Set up* menu, or you drop an emulator release onto the window (its folder, program, `.zip`, `.7z`, AppImage or `.dmg`). The keys are found by fingerprint, checked and kept; the emulator is never run. Dolphin, DolphinTool and RPCS3 are no longer run for any conversion, and chdman is only needed for the formats that use it.
- **PS4 and PS5 fake packages to a game folder or ZAR,** with no other tool: PS4 needs keys from your shadPS4 0.7.0 or older, the ShadPs4Plus PkgExtractor or SharpEmu; PS5 needs none. Retail packages are refused.
- **PS3, PS4, PS5 and PS Vita game folders to ZAR,** named as decompilation and recompilation projects look for them (`CUSA12345.zar`, `-UPDATE.zar`, `-DLC-<label>.zar`), and back to folders. PS3 ZAR is experimental.
- **PS Vita and PSP packages,** unpacked as pkg2zip does: a Vita game, patch or DLC to its NoNpDrm folder or a ZAR, its licence found by itself; a PSP game to its `EBOOT.PBP` folder or an ISO; a PS1 classic to its `EBOOT.PBP`.
- **PS Vita dumps** (zipped or loose) to ZAR and back to folders.
- **PS3 games to SquashFS for Batocera:** a game folder or a decrypted ISO becomes the `.squashfs` image Batocera runs PS3 games from, made the way Batocera's wiki makes one with `mksquashfs`, but with no Linux or command line needed. A SquashFS goes back to a folder or an ISO.

- **Switch games to a game folder:** the game's `exefs` and `romfs` with its newest update merged in, and its DLC in folders of its own beside it. This is the layout emulators and static recompilations read; PrimeRecomp, for one, only takes this.
- **Switch games to NUP:** the base game, its newest update merged into the game's files, and its DLC, in one file. A file that is the same in the game and in its update is stored once. NUP works for Switch 1 games too, not only Switch 2. **NUP, uncompressed** stores every file as it is, so a program can read any part of a file straight from the NUP without unpacking it first; the file is bigger. NUP is what a Switch game becomes unless you choose something else (in the window, and on the command line without `--to`), when the game itself is in the list and your keys open it; otherwise the first choice is an XCI, or an NSP for an XCI or a lone NSZ. The right-click menu's formats for an NSP, XCI or NSZ have NUP too.
- **DLC added to a NUP you already have:** drop the NUP and the DLC's NSP (or XCI) together, in either order, and they become one item that makes a new NUP with the DLC added. The NUP's own files are copied exactly as they are stored, so nothing in it is unpacked or packed again; only the DLC is packed. DLC that is already in the NUP is replaced by the one added.
- **Decrypted NSPs** (a decrypted dump, whose files need no keys to read) are read without `keys`.
- **Switch NSZ** (the `nsz` tool's compressed NSP), both ways: an NSP, an XCI or a game with its update and DLC to NSZ, and an NSZ to NSP, XCI, separate NSPs, NUP or a game folder. The NSZ is unpacked again after it is made and every file checked against its source; it goes back to the same NCA files it was made from.
- **Games stored compressed inside the package** (Echoes of Wisdom, Mario Party Jamboree and others) unpack fully, and every block is checked against the hashes the package stores.
- **Collections** such as Super Mario 3D All-Stars come out with each program in its own folder.
- **Games that keep part of their files in another package** (a sparse layout) are refused with a plain explanation, instead of giving a broken result.
- **Fixes:** a damaged romfs whose folder or file table loops back on itself no longer makes the program run forever. An empty folder that already has the output's name no longer makes the last step fail on Windows; this also fixes PS3 package and Switch split folder outputs. After a NUP or a game folder, the original Switch game file is never sent to the Recycle Bin, because neither output holds its icon and name data or its ticket.
- **Updates come from this fork:** the built-in updater checks this repository's releases, not the original's.
- **A Linux AppImage:** one file with Python, Tk and chdman inside, so it runs on Bazzite, SteamOS and other systems where nothing can be installed. It keeps its settings next to itself and updates itself. See [Linux](#linux-experimental).
- **Version numbers follow the original's:** the first three numbers are the original's version this fork is based on, and a fourth counts this fork's own releases on top of it: 2.1.1.1 is the original's 2.1.1 plus this fork's first release of its own, then 2.1.1.2 and so on. Once the original's next version is merged in, the count starts again on top of it: the first release with the original's 2.1.2 inside is 2.1.2.1. The updater reads this repository's releases and orders them 2.1.1 < 2.1.1.1 < 2.1.1.2 < 2.1.2.1, so every one is offered. See [Versioning](#versioning).

## What's new in 2.1.2.2

This fork's second release on top of the original's 2.1.2: a simpler window, and a fix for Macs.

- **Fix (macOS): the window no longer freezes when files are added.** It also no longer keeps the processor busy while it does nothing. Version 2.1.2.1 had this problem.
- **Switch games become a NUP by default,** and NUP is first in the list, when the game itself is there and your keys open it. The same goes for the command line without `--to`: a script that counts on an XCI now needs `--to xci`. The right-click menu offers NUP too, and a Windows menu added earlier gets it by itself.
- **The Status column says what is happening from the start:** instead of *Working…* for a long time, it names the step (*Checking the game*, *Checking update v6*, *Unpacking the game*, *Building NUP*, *Verifying*), and each step counts from 0 to 100%. Checking a Switch game before it is unpacked reads all of it, and now shows how far it is.
- **A list that fits its window:** four columns with two lines per row instead of seven that were cut off. *Platform* also holds the size (and CD or DVD, where a console has both), and *Status* also holds the result: the sizes and time, or why it failed. Point at a cell that is still too long to read all of it.
- **A simpler main window:** it shows only what fits the moment. With an empty list that is one large place to drop games; with games in it, where to save and *Start*; while it works, the progress and *Stop*; and afterwards how it went and *Open folder*. The banner, the *More* menu, the settings line under the list and the version buttons at the bottom are gone. What they held is in *Settings* (the theme on the *General* page; the versions, the support report and the log file on *Updates and about*), and *Verify CHD* is in the list's right-click menu. An update shows as a button at the top when there is one.
- **Large text on a scaled desktop** no longer overlaps or gets cut off in the main window: its spacing and size grow with it.
- **Simpler settings:** four pages, *General*, *CHD*, *Consoles* and *Updates and about*, with the plain choices first and the rest under *Advanced*. Two linked tick boxes about deleting became one choice: keep the originals, move them to the Recycle Bin, or delete them. Files can be named by the game's title without typing a pattern. The *Suggested* page is gone: the program still picks the processor threads and priority that suit your PC, and what is worth knowing about your files is in the log. Your saved settings stay as they are.
- **A shorter Console setup:** one place to drop an emulator or your `prod.keys`, and one short row per console instead of a card. All that can be done for a console is in its *Set up* or *Change* menu. A game that needs keys says *Needs keys* in the list; click that to go to its row. The window no longer opens by itself at the start.

## What's new in 2.1.2.1

This fork's first release on top of the original's 2.1.2. The original's new features (uncompressed NUP, every file type in *Add Files*, chdman only when it is needed, release notes in the update window) came from this fork, so they were already here. What is new is for Linux:

- **Drag and drop works in the Linux AppImage:** files and folders can be dropped onto the window, and emulators or keys onto *Console setup*. The AppImage was missing the part Tk needs for it (`tkdnd`), which is now inside.
- **The desktop's own file window (Linux):** *Add Files*, *Add Folder* and every other file prompt open KDE's or GNOME's file window (through `kdialog` or `zenity`) instead of a bare list. Without either program, the plain one is still used.
- **Fix (Linux AppImage):** the log's letters are no longer spread far apart on Bazzite, Fedora and other systems whose fixed-width font is Noto Sans Mono.
- **Fix (Linux):** with drag and drop on, the list's right-click menu no longer appears by itself in the corner of the screen.

## What's new in 2.1.1.4

This fork's fourth release of its own on top of 2.1.1.

- **Xbox 360 games to Games on Demand:** an ISO, a ZAR, a game folder or a CHD becomes a Games on Demand package, the form a modified Xbox 360 plays a game in from its own drive. A package can now also become a CHD, a ZAR or a game folder, not only an ISO. The result is a folder named after the game's title ID; copy it to `Content\0000000000000000` on the console's drive. The unused end of the disc is left out, so it is often much smaller than the ISO. Every package is read back against the disc after it is made. The game's name and icon are taken from the disc when it has them in the open (newer discs do); otherwise the name comes from the file name and there is no icon. A console that hasn't been modified refuses these packages, because only Microsoft can sign them.
- **One format for the whole list:** a *Set all to* button chooses once what every file becomes, for example ISO for a list of CHDs. To change only some files, select them, right-click and use *Convert selected to* ([#43](https://github.com/Xarishark/Game-Format-Converter-Enhanced/issues/43)).
- **The formats of every console are in that menu now,** Switch, 3DS and cartridge ROMs included. It lists only what your files can become, and says how many can when not all of them do.

## What's new in 2.1.1.3

This fork's third release of its own on top of 2.1.1.

- **The command line needs no display any more,** and no tkinter: it runs over SSH, on a server, in a container, and on systems whose Python has no tkinter (Bazzite, SteamOS). The conversions are the same ones; only the hidden window they used to run in is gone.
- Command line: **An input that can't be used now ends the run with exit code 1:** one that is missing, unreadable, an archive that can't be unpacked, or a kind of file the program doesn't convert. Such a file used to be left out with exit code 0 when another input was fine. The others are still converted, and a stray file inside a folder you give (a text file, a `.zip` of manuals) is still just left out.
- Command line: **For scripts and agents:** `--json` writes one JSON object per line (what each file can become, progress, each result with its output file, what was refused and why, and the exit code at the end). `--progress N` reports every N percent, and `--to "*.iso=cso"` sets the target for the files whose name fits, so one run can make several formats. Each result is now told as soon as it is ready instead of at the end.
- Command line: **Options only the window had:** `--delete-source` (Recycle Bin or for good, only after a verified result), `--disc-type`, `--subfolder`, `--no-auto-cue`, `--priority` and `--psp-drop-update`.
- Command line: **Console setup in full:** `--setup` also takes your own `prod.keys` and keeps it, `--keys` shows what is set up and what is missing, `--forget-keys` and `--setup-licences` do the rest. `--info` shows what is known about a file, and `--download` gets the base PBP or the game titles. `--setup` now ends with exit code 1 when it finds no keys.
- Command line: **The program itself:** `--check-updates`, `--update app` or `chdman`, `--right-click-menu add`, `remove` or `status`, and `--report`.
- **CDs with letters like `é`, Greek or Japanese in their name or folder convert on Windows:** chdman can't open such a `.cue`, `.gdi`, `.toc` or CD `.iso` ("No such file or directory"), so the app gives it a temporary sheet it can open. The CHD is the same as with a plain name. Sheets saved by older programs in the Windows code page, or with a byte order mark, work as well.
- **Updating the Windows exe works in any folder:** it failed without a word when the folder's name had letters like `é` or Greek ones. No console windows flash any more while the new version is put in place, and if that fails, the log says so and the earlier version is opened again. The update to this version is still installed by the version you have, so this counts from the one after.
- **macOS: encrypted games no longer end the program.** macOS stops any program that loads its OpenSSL, which the app did for Switch and other encrypted formats unless Python's `cryptography` package was installed. It now uses macOS's own encryption library. Not tried on a Mac yet.

## What's new in 2.1.1.2

This fork's second release of its own on top of 2.1.1.

- **PS3 games to SquashFS for Batocera:** a PS3 game folder or a decrypted ISO (whole or in pieces) becomes the `.squashfs` image Batocera runs PS3 games from, the same image its wiki makes with `mksquashfs "Game.ps3" "Game.squashfs"` (a folder called `Game.ps3` gives `Game.squashfs`). No Linux or command line needed. A SquashFS goes back to a `Game.ps3` folder or an ISO, and images made by `mksquashfs` are read too. Mounted correctly by the Linux kernel's SquashFS driver in testing; not yet tried in Batocera itself.
- **Switch NSZ:** NSZ (the compressed NSP of the `nsz` tool) is now one of the Switch formats. Any NSP or XCI, or a game with its update and DLC added, can become an NSZ (zstd in 1 MiB blocks, as `nsz -B` writes them, so emulators can run it without unpacking; needs your `keys` unless the NSP is decrypted). An NSZ can become anything an NSP can: an NSP, an XCI, one NSP per title, a NUP or a game folder, with no keys for NSZ to NSP. NSZs made by `nsz` (block or solid) are read too. Checked against `nsz` itself; not yet loaded in an emulator.
- **Switch conversions no longer ask for chdman**, which they never use, and no longer reserve disk space for a temporary CHD they never make.
- **The Windows exe is 3 MB smaller:** it no longer carries about 45 DLLs it never used, picked up from the build machine.
- **Add Files shows every file the app can open:** Switch (`.nsp`, `.xci`), CSO/ZSO, GameCube/Wii, 3DS, SquashFS files and archives no longer need *All files* to be picked.
- **Switch: see what joined the game:** a game's row says what was added to it (`+ update v3, + 2 DLC`), and hovering over it lists every file with its kind and version. Encrypted files added without keys are marked as not identified, with one message that explains why and a *Set up keys…* button; once keys are set up, they are read again and join their game.
- **Console setup finds installed emulators:** on Linux, emulators installed as Flatpaks (Flathub's Dolphin, PPSSPP, RPCS3) are listed under each card's *Set up…*; choosing a Flatpak's command or menu entry works too, and `cli --setup` takes its app id (`--setup net.rpcs3.RPCS3`). On macOS, the emulator apps in `/Applications` and `~/Applications` are listed the same way. Tested with the three Flathub Flatpaks on Bazzite; the macOS list has not been tried on a Mac yet.
- **Settings name your system:** the suggested settings and the low priority option no longer say "Windows" on Linux and macOS.
- **NUP is no longer marked experimental:** the actions are now **→ NUP** and **→ NUP, uncompressed**. A NUP made from an NSP or XCI still hasn't been loaded in an emulator (see the limitations).
- **The update window shows the release notes** in a box you can scroll, with a link to the release page (from the next update on).

## What's new in 2.1.1.1

This fork's first release of its own on top of 2.1.1 (see [What this fork adds](#what-this-fork-adds) for each part).

- **Console setup:** one card per console that needs keys. Each card has its own *Set up…*, or you drop an emulator you already have onto it; the keys are read once, checked by fingerprint and kept, and the emulator is never run. Dolphin, DolphinTool and RPCS3 are no longer needed for any conversion, and the old key settings are moved over by themselves. **No keys are in the program or this repository.**
- **PS4 and PS5 fake packages** to a game folder or a ZAR, with no other tool (PS5 needs no keys).
- **PS3, PS4, PS5 and PS Vita** game folders and dumps to ZAR and back (PS3 experimental), named as decompilation and recompilation projects expect.
- **PS Vita and PSP packages** unpacked as pkg2zip does: a Vita game to its NoNpDrm folder or a ZAR, its licence found by itself; a PSP game to its `EBOOT.PBP` folder or an ISO.
- **Fix:** a PS4 game folder (and its patch) is added as one item; its `eboot.bin` is no longer taken for a disc image.
- **Fix (Linux AppImage):** chdman inside the AppImage no longer needs SDL2 installed on the system. Before, every CHD conversion failed with *code 127* on a Linux without SDL2 (a plain Ubuntu, for one); Bazzite and SteamOS have it, so they weren't affected.
- **ARM64 builds (beta):** Windows on ARM (`-win-arm64.zip`) and ARM64 Linux (`-aarch64.AppImage`). Built and checked automatically, but not yet tried on real ARM hardware. Each copy updates to its own build.
- **Automatic checks and builds:** every pull request is tested on Windows, Linux and macOS (x64 and ARM64), and releases are built by GitHub Actions. See [How releases are made](#how-releases-are-made).

## What's new in 2.1.1

- **Nintendo 64:** switch a ROM between `.z64` (big-endian, what most emulators and recompilation projects want), `.v64` (byte-swapped) and `.n64` (little-endian). The program reads the byte order from the ROM's first bytes, not from its name, so a mislabeled file is handled correctly. Nothing is added or removed, only reordered, so converting back gives the original bytes.
- **Nintendo 64 ROM check:** a *Check ROM* action works out the ROM's two header checksums and tells you whether they match, which is a quick way to spot a damaged or modified ROM. It also runs after a conversion when verification is on. The row shows the ROM's title, game code and region, and the name pattern in the settings (`%TITLE%`, `%GAMEID%`, `%REGION%`) can use them, so a file called `rom (3).v64` can become `NAME - Army Men Sarge (USA).z64`.
- **Super Nintendo:** take the 512-byte copier header off a `.smc` (giving a `.sfc`) or put a plain one on. The ROM's own header is read first to be sure the file really is a SNES ROM (LoROM, HiROM or ExHiROM), and a *Check SNES ROM* action works out its checksum. The game's own bytes are never touched; only the 512 extra bytes come or go.
- **Nintendo DS (and DSi-enhanced):** cut the empty padding off a full-size ROM (*trim*), or pad a trimmed one back to the cartridge's full size with `0xFF` (*untrim*), and a *Check DS ROM* action that reads the header. The header says where the game ends; for a DSi-enhanced game the DSi section comes after the DS part, so the program trims after the DSi section, never at the DS size where older tools would cut the DSi half off. The 136 bytes some games carry after their end (a DS game's Download Play certificate, which starts with `ac`) are kept. For a DSi game the header's own "total size" field is only used as a cross-check, because it was empty or wrong on 3 of the 5 DSi games tried; if the header contradicts itself the game is not trimmed. Nothing is cut unless everything after the end is padding (`0x00` or `0xFF` bytes): a game that keeps real data there is left alone. Original files are never changed; a new file named `(trimmed)` or `(full size)` is written beside them.
- **PC Engine / TurboGrafx-16:** take the 512-byte copier header off a HuCard ROM (or put a plain one on). Because a PC Engine ROM has no title or checksum to read, the file is recognised by its size (a whole number of 8 KB banks, with or without the header) and by the start-up vectors every ROM keeps at the end of its first bank; the *Check PC Engine ROM* action only reports the structure. A new file keeps the `.pce` extension and gets `(no header)` or `(with header)` added to its name so it never replaces the original. Bit-swapped US TurboGrafx-16 dumps are refused, not converted.
- **Mega Drive / Genesis:** turn a shuffled `.smd` (the Super Magic Drive copier's format) into a normal ROM, or a normal ROM into a `.smd`, and check the ROM's own checksum. Only the layout and the 512-byte header change; the game's bytes are the same. A `.smd` holds whole 16 KB blocks, so a ROM whose size isn't a whole number of blocks (or is over 4 MB) can't be made into one without adding bytes, and the program doesn't offer it.
- **Safe defaults for the ROM tools:** a ROM that is already in the form most tools want (a `.z64`, a SNES or PC Engine ROM without a copier header, a normal Mega Drive ROM) is only checked when you press Start. Pick the other action in the drop-down if you do want a converted copy.
- **Safeguards for the new ROM tools:** a conversion never writes over a file that is itself in the list (even with *If output exists* set to Overwrite; the new file gets a different name instead); a file is recognised by its contents, not its name; random or damaged files are refused and left alone; and the Action label stops saying *exact copy* when the PSP option that leaves out the firmware update folder is on.
- **Right-click menu:** a menu installed by an earlier version is refreshed once so it also offers the new file types, on Windows and Linux (on Linux this also adds the 3DS, Switch and CIA types, which the 2.1.0 menu was missing). The N64, SNES and Mega Drive entries only appear on those file types. Names that other programs also use (`.md`, `.gen`, `.fig`, `.swc`) are never given a menu entry, and are only picked up when their contents are a ROM. The Linux menu was checked by generating its files and having Ubuntu's own `update-mime-database` accept them; it has not been tried in a real Dolphin or GNOME Files window. Thunar (Xfce), Nemo (Linux Mint) and Caja (MATE) are covered too: Thunar gets a "Game Format Converter Enhanced" submenu with the same conversions as Windows (it only shows on the file types that conversion fits, and the program adds it to Thunar's own actions file as one marked block, leaving every other byte of that file, your own actions and comments included, exactly as it was; removing the menu takes the block out again and gives the file back as it was); Nemo and Caja, which cannot do submenus, get "Convert" and "Add" and you pick the format in the window. File names are matched in lower or upper case (`.iso` and `.ISO`), not in mixed case.
- **Xbox 360 Games on Demand:** a game kept as a Games on Demand package (a small header file with a long hex name, next to a `<name>.data` folder of `Data0000`, `Data0001` ...) can become an ISO that Xenia loads like any other. Add the header file, or drop the whole folder you keep your Xbox 360 content in: the program finds the packages, ignores the `.data` files and anything that isn't a game disc (Arcade games, updates, caches), and names the ISO after the game. Every block is checked against the hashes stored in the package while it is read, so a damaged or half-copied package is refused instead of turned into a broken ISO, and the finished image's folders are read to make sure every file is inside it. **Nothing is decrypted:** the game's files are exactly as they were on the disc. The package leaves out the parts of a disc that aren't the game's files (the video partition, the security sector and the empty space before the file table), so the ISO has zeros there: it works in an emulator, but it is not a dump identical to the disc and not for a real console. Going the other way (making a package from an ISO) is not offered, because a package this program built couldn't carry Microsoft's signature.
- **Linux:** the right-click menus above, the self-update (a source install checks the release, verifies its checksum, test-runs the new version and keeps the old files in `previous-version`), drag and drop, and PlayStation 3 `.pkg` unpacking now work there as well. The program also finds `chdman` the Linux way, and no longer mistakes a Windows `chdman.exe` for one it can run. Linux is still experimental; see [Linux](#linux-experimental) for what was and wasn't tried.
- **ROMs are no longer called discs:** the *Disc type* column now says *ROM* for a Nintendo 64, SNES, Mega Drive, PC Engine or DS ROM, instead of a guessed *DVD*.
- **Is it an exact copy?** The Action drop-down now says what each result is: *exact copy*, *trimmed*, *repacked* or *files only*. See [Is the result an exact copy?](#is-the-result-an-exact-copy).

## What's new in 2.1.0

- **A new name:** CHD Manager is now Game Format Converter.
- **Xbox 360:** ZAR (for Xenia), ISO and game folders, in every direction that makes sense. Xbox 360 download packages (the hex-named single files, such as Xbox Live Arcade games, title updates and DLC) are not discs, so they are refused with a plain explanation. A Games on Demand game (a header file with a `.data` folder beside it) is the exception: it is turned into an ISO.
- **Original Xbox:** a full 7.8 GB dump becomes a trimmed `.xiso.iso` that holds just the game; also game folders and CHD.
- **PlayStation 3:** game folder to ISO and back, multiMAN split pieces joined, and `.pkg` packages unpacked and packed (once the key is set up; see [Keys](#keys-and-what-the-program-does-not-contain)).
- **Nintendo Switch:** NSP to XCI and back, a bundle of base game + newest update + DLC into one file, one NSP per title, swapping in a newer update, and a firmware safeguard that tells you when your keys are older than the game. **Switch 2:** folder to NUP and back (experimental).
- **Nintendo 3DS:** compress `.3ds`/`.cci`/`.cxi`/`.3dsx` for the Azahar emulator and unpack them again; make a CIA from a decrypted `.3ds`; make a `.3ds` from a decrypted CIA. Nothing is ever decrypted.
- **PSP:** CSO version 2 (real PSP only), plus an option that leaves out the useless firmware update (the `UPDATE` folder) when compressing.
- **PlayStation 2 VCD** (POPStarter), **M3U playlists** for multi-disc games, **Linux** support, a **right-click menu** in Windows and Linux file managers, a **log file** and a one-click **support report**, and plain-English windows that say why a file was refused.

## What it converts

Each file in the list has an **Action** drop-down; it only offers what can work for that file.

| Format | What it is | Read | Write |
| --- | --- | :-: | :-: |
| **CHD** | MAME's compressed disc format (CD, DVD and Dreamcast GD-ROM) | yes | yes |
| **CUE/BIN, GDI, ISO** | Plain disc images | yes | yes |
| **PBP** | PlayStation 1 games for the PSP and Vita (multi-disc too), with optional artwork or a drawn title card | yes | yes |
| **CDI** | DiscJuggler images (including Dreamcast CD-Rs) | yes | yes |
| **VCD** | PS1 games for POPStarter on the PS2 | yes | yes |
| **MDS/MDF, NRG, CCD/IMG** | Alcohol 120%, Nero and CloneCD images | yes | no |
| **CSO, ZSO** | Compressed PSP/PS2 ISOs (CSO uses deflate, ZSO uses LZ4; version 2 CSO is read, and written as an opt-in for real PSPs) | yes | yes |
| **ECM** | Neill Corlett's format that removes error-correction data from raw CD images | yes | yes |
| **RVZ, WIA, WBFS, GCZ, CISO** | Dolphin's and the Wii backup managers' GameCube and Wii formats | yes | yes |
| **WUX, WUD** | Wii U disc images (compressed and raw) | yes | yes |
| **Xbox 360: ZAR, ISO, game folder** | ZAR is the file archive Xenia uses for a disc's files | yes | yes |
| **Xbox 360: Games on Demand package** | A game kept as a header file plus a `.data` folder, for a modified Xbox 360. Made from an ISO, ZAR, game folder or CHD, and turned back into any of them (every block checked against the package's hashes). Original Xbox games aren't offered it | yes | yes |
| **Original Xbox: `.xiso.iso`, game folder** | A full dump trimmed to just the game, or its loose files | yes | yes |
| **PS3: ISO, game folder, split pieces** | Folder to ISO and back; `.iso.0`/`.66600` pieces are joined. A disc game folder (with `PS3_DISC.SFB`) can also become a ZAR, **experimental**: only RPCS3 test builds read one (pull request 19437, not merged), released RPCS3 doesn't; PSN folders can't | yes | yes |
| **PS3: `.pkg`** | Unpacked to a game folder; a game folder packed into a package | yes | yes |
| **PS3: SquashFS** | What Batocera runs a PS3 game from (`Game.squashfs` in `roms/ps3`): a game folder or a decrypted ISO (whole or in pieces) becomes one, made as Batocera's own `mksquashfs "Game.ps3" "Game.squashfs"` makes it (gzip, 128 KiB blocks, `PS3_GAME` and `PS3_DISC.SFB` at its top; a folder called `Game.ps3` gives `Game.squashfs`). The files in `PS3_UPDATE` (a system update no emulator uses) are left out unless *Settings, Consoles* keeps them, as for an ISO. A SquashFS goes back to a `Game.ps3` folder or an ISO. Images made with `mksquashfs` are read too (gzip, xz, lzma, lz4; zstd with the `zstandard` package). PSN games (`.psn`) aren't covered: Batocera installs those into RPCS3 | yes | yes |
| **PSP: `.pkg`** | Unpacked as [pkg2zip](https://github.com/mmozeiko/pkg2zip) does, no licence needed: a PSP game to the ISO inside it (`Title [ID].iso`; needs PPSSPP's keys too, see [Keys](#keys-and-what-the-program-does-not-contain)), or to its `EBOOT.PBP` in `pspemu/PSP/GAME/ID` (minis and games alike, as `pkg2zip -p`); a PS1 classic to its `EBOOT.PBP` and `DOCUMENT.DAT` there | yes | no |
| **PS Vita: `.pkg`** | A game, patch or DLC unpacked as pkg2zip does, in the **NoNpDrm layout** (`app/ID`, `patch/ID`, `addcont/ID/<label>`): the files stay encrypted as in the package, with `sce_sys/package/` holding `head.bin`, `tail.bin`, `stat.bin` and the licence as `work.bin` (a patch needs none); NoNpDrm on a Vita, or Vita3K, runs that. Or a ZAR of the game's folder (named as for a dump). The licence is found by itself, never asked: beside the package (`work.bin`, `<CONTENT_ID>.rif`, any `.rif`, or a zRIF in a text file), else in the licence list chosen in Console setup. Without one the item says *Missing licence* in the list and is skipped. PlayStation Mobile and theme packages are refused | yes | no |
| **PS4: game folder, ZAR** | A game folder (base game, patch or DLC, with its title and ID from `sce_sys/param.sfo`) becomes a ZAR for shadPS4 0.17 or later, the folder's files at its top: `CUSA12345.zar`, its patch `CUSA12345-UPDATE.zar` (the name shadPS4 looks for next to the game's), DLC `CUSA12345-DLC-<label>.zar`. A PS4 ZAR unpacks back to the folder. Its `eboot.bin` is never mistaken for a disc image. A fake package (fPKG) becomes the game folder exactly as shadPS4's own installer writes it (`CUSA12345`, `CUSA12345-patch`, DLC in `CUSA12345/<label>`), or a ZAR straight from the package; it needs three keys the app doesn't contain, read from your own shadPS4 0.7.0 or older, or ShadPs4Plus PkgExtractor. Retail packages are recognised and refused: they can only be decrypted on the console | yes | yes |
| **PS5: game folder, fake `.pkg`, ZAR** | A game folder (its title and ID from `sce_sys/param.json`) becomes a ZAR that KytyPS5 and SharpEmu run as it is: `PPSA01341.zar`, `PPSA01341-UPDATE.zar`, DLC `PPSA01341-DLC-<label>.zar`. A fake package, one file or split into pieces (`_0.pkg`, `_1.pkg`, ... taken as one item), becomes the game folder SharpEmu's installer makes (DLC in `addcont/<label>`), or a ZAR straight from the package; it needs no keys. A DLC package that holds only a licence gives just its `sce_sys` files. Retail packages are refused (only the console can decrypt them). A PS5 ZAR unpacks back to the folder. `.exfat` images are not read | yes | yes |
| **PS Vita: dump (zip or folder), ZAR** | A decrypted dump (Vitamin, MaiDump), zipped (`PCSE00240.zip`, `_patch.zip`, `_addc.zip`) or loose (`app/`, `patch/`, `addcont/` as Vita3K keeps them), is one item with its title, ID and kind from `sce_sys/param.sfo`; a dump that still looks encrypted (NoNpDrm: an encrypted `eboot.bin`, a `sce_pfs` folder) is said so. It becomes a ZAR read straight from the zip, the dump folder's files at its top (`PCSE00240.zar`, `PCSE00240-UPDATE.zar`, `PCSE00240-DLC.zar`), and a zip becomes its folder. No Vita emulator or decompilation tool reads a ZAR yet (Vita3K installs `.zip`/`.vpk`/`.pkg` or takes a folder), so it is for storage; it unpacks back to the folder | yes | yes |
| **Switch: NSP, XCI, NSZ** | Package to cartridge image and back; NSP or XCI to NSZ (compressed, as `nsz -B` writes it; needs your `keys` unless the NSP is decrypted) and NSZ to everything an NSP becomes (NSZ to NSP needs no keys; NSZs made by `nsz`, block or solid, are read too); one NSP per title; bundles with the newest update and DLC; unpacked to a game folder (`exefs` and `romfs`, the newest update merged in, DLC beside it) for emulators and recomps | yes | yes |
| **Switch / Switch 2: NUP** | Game folder (base, updates, DLC) to NUP and back; an NSP or XCI to NUP (the base game, the newest update merged into it, and DLC; needs your `keys`; files that are the same in the game and its update are stored once). DLC from an NSP or XCI added to an existing NUP. Compressed (zstd) or uncompressed | yes | yes |
| **3DS: `.zcci`, `.zcxi`, `.z3dsx`** | Azahar's compressed 3DS files | yes | yes |
| **3DS: `.3ds`/`.cci`, `.cia`** | Cartridge dump to CIA, and CIA back to a `.3ds`, for decrypted games | yes | yes |
| **N64: `.z64`, `.v64`, `.n64`** | The same ROM in its three byte orders; only reordered, nothing else changes. Also a check of the ROM's header checksums | yes | yes |
| **SNES: `.smc`, `.sfc`** | The 512-byte copier header taken off or put on; also a checksum check | yes | yes |
| **Nintendo DS: `.nds`, `.dsi`** | Trimmed or full size (padding cut off or put back); DSi-enhanced games handled with their DSi section; also a header check | yes | yes |
| **PC Engine / TurboGrafx-16: `.pce`, `.tg16`** | The 512-byte copier header taken off or put on | yes | yes |
| **Mega Drive / Genesis: `.md`/`.bin`/`.gen`, `.smd`** | Shuffled `.smd` to a normal ROM and back; also a checksum check | yes | yes |
| **ZIP, TAR, GZ, 7Z, RAR** | Archives are opened as input (7Z and RAR use 7-Zip); the program does not create archives | yes | n/a |

Also: **rebuild a CD's error correction**, **extract the artwork from a PBP**, and **title cards** that give a PBP a readable name in the PSP menu.

## Is the result an exact copy?

Some conversions keep everything and some leave things out on purpose. The Action drop-down says which, in brackets after the name. If you are archiving something you can't replace, look at this first.

| The drop-down says | What it means | Conversions |
| --- | --- | --- |
| **exact copy** | Everything in the original is kept. Convert back and you get the same data. | CHD, Recompress, CSO, ZSO, ECM, RVZ, WIA, GCZ, CISO, and Azahar's compressed 3DS files (`.zcci`, `.zcxi`, `.z3dsx`) |
| **trimmed** or **trimmed by default** | Parts of the original are left out and can't be put back. | WBFS (unused parts of the disc are left out; turn off *WBFS: leave out data nothing uses (scrub)* in the settings to keep them). The original Xbox `.xiso.iso` also says so in its name: a full dump is cut down to just the game |
| **repacked** | The game's files are kept, but they are put into a new container, so it is not the same file a dump would be, and Nintendo's and Sony's signatures can't be made. | 3DS CIA and `.3ds` made from each other; Switch NSP to XCI, XCI to NSP, NSP to NSZ and back (the same NCA files come back, but the package around them is rebuilt), and one NSP per title; PS3 `.pkg`; NUP; an Xbox 360 Games on Demand package made from a disc (the unused end of the disc is left out), or made into an ISO |
| **files only** | The disc's files without the disc around them. | Xbox 360, PS5, PS4, PS3 and PS Vita ZAR; PS3 SquashFS. A rebuilt Xbox 360 ISO has no security data |
| *(nothing)* | The answer depends on what you started from, for example ISO or game folder. | ISO, CUE/BIN, game folder, PBP, CDI, VCD |

An exact copy means exact **as far as the disc data goes**: for example, a CD's CHD holds the sectors you gave it. A few options also change the content on purpose and say so where you switch them on, such as the PSP option that leaves out the firmware `UPDATE` folder (off by default). For anything with no label, or that you can't replace, keep the original until you have checked the result.

How it was checked: CHD, CSO and ZSO were taken from ISO and back to ISO on made-up images, and the results were identical to the originals. RVZ, WIA, GCZ and CISO were checked against Dolphin's own tool (see the testing section). The N64 byte-order changes were checked against an independent implementation on made-up ROMs and tried on four real backups: converting to the other orders and back gave the original bytes, and the converted `.z64` files' header checksums (CRC1 and CRC2) matched the ones the program recomputed from the ROM, which only happens when every byte is in the right place. The program also reads every converted ROM back to compare it with the original when verification is on.

## Features

- **Drag and drop** files or folders onto the window or the exe, or use *Add*. Folders are searched recursively.
- **One Action choice per file, or one for all of them.** Click a file's Action cell to change it. *Set all to* (or the *Action* heading) sets every file in the list that can do it; to set only some, select them, right-click and use *Convert selected to*. Both menus offer what your files can become, and say how many of them can.
- **Detected automatically:** CD or DVD for CHD, and the platform (PS1, PS2, PSP, Dreamcast, Saturn, Sega CD, GameCube, Wii, Wii U, Xbox, Xbox 360, PS3, PS4, PS5, PS Vita, Switch, 3DS). Right-click to force CD or DVD.
- **Any format to any format it can produce.** Where there is no direct route the program goes through a temporary, uncompressed CHD.
- **Plain refusals.** A file that can't be converted is not silently skipped: a window lists each one and says why (damaged, encrypted, not a disc, the wrong kind of package, a missing piece).
- **Safety.** Optional verify after each conversion (read the result back and compare it with the source). Optional "send sources to the Recycle Bin", only after a verified result; the program won't overwrite the file it is converting from, and two items with the same output name are numbered instead of overwriting each other.
- **Disk-space check** before each job, which can be switched off.
- **Buttons are locked while the program is working**, so a click can't disturb a running conversion.
- **Save to:** next to each original, or one folder of your choice, chosen on the main window.
- **Settings that suit your PC:** how many processor threads CHD conversions use, and at what priority, is chosen for you. A choice you made yourself is never overwritten.
- **File names** from the game's title, ID or region, using PlayStation game data, PARAM.SFO, the name stored on a GameCube/Wii disc, or the title, game code and region in a Nintendo 64 ROM's header (the ROM's own title is at most 20 characters, so it is often shortened).
- **Console setup** for the few conversions that need keys: one row per console, ready once you point it at an emulator you already have. See [Keys](#keys-and-what-the-program-does-not-contain).
- **Command line** (`chdm`): the same conversions without a window. See [Command line](#command-line).
- **Updates.** When a newer version of the program or of chdman is out, a button at the top of the window offers it. You can also check yourself: *Settings, Updates and about*, for the program and for chdman (Windows). Updates are checksum-verified, test-run, and never installed without you confirming.
- **Log file and support report.** The program writes `chd_manager.log` next to its settings file (it keeps about 1 MB and rolls over once). *Settings, Updates and about, Copy a report for support* copies the version, system details and the recent log with your user name hidden. **The log contains the names of the files you converted**, so look before you post it.

## Download and use

> **Beta:** the Windows on ARM and ARM64 Linux builds are built and pass their checks on GitHub's machines, and GitHub's Macs convert a few small made-up files with the program run from source. None of them has been tried on a real ARM PC, ARM Linux device or Mac yet. Please report what you find.

### Windows

1. Get `Game-Format-Converter-Enhanced-<version>-win64.zip` from the [Releases](../../releases) page and unzip it anywhere. On a Windows on ARM PC, get `...-win-arm64.zip` instead (**beta**: not yet tried on a real ARM PC; the x64 one also runs there, under Windows' emulation, but slower).
2. Run **Game Format Converter Enhanced.exe**.
3. Drag your games into the window (or click **Add files** or **Add folder**), check the Action column, and press **Start**.

Windows 10/11, 64-bit (x64), or Windows 11 on ARM. Python is not needed. Settings are saved in `chd_manager_settings.json` next to the exe.

**About warnings:** the exe is not code-signed, so Windows SmartScreen may say "unknown publisher" (choose *More info, then Run anyway*) and some antivirus programs are suspicious of this kind of packaged Python program. If you would rather not run a binary, [run it from source](#run-from-source) or [build it yourself](#build-the-exe).

**Right-click menu (optional):** *Settings, General, Add the right-click menu* adds "Convert with Game Format Converter Enhanced", "Convert with Game Format Converter Enhanced to" and "Add to Game Format Converter Enhanced" for your user only, and *Remove the right-click menu* takes them out again. On Windows 11 they appear under *Show more options*.

### Linux (experimental)

**AppImage (the easy way):** download `Game-Format-Converter-Enhanced-<version>-x86_64.AppImage` (or `...-aarch64.AppImage` on ARM64 Linux, such as a Raspberry Pi 4 or 5 with a 64-bit system; **beta**, not yet tried on a real ARM device), allow it to run (`chmod +x`, or *Properties, Allow executing as program*), and start it. Everything it needs is inside: Python with Tk, drag and drop, chdman (MAME 0.289) and the game list, so nothing has to be installed. That makes it the way to go on image-based systems such as Bazzite and SteamOS, which don't have tkinter or chdman. It needs an x86_64 or ARM64 Linux from 2022 or later (glibc 2.35+) and, for the window, a desktop session (X11 or Wayland). Settings, keys and the log are kept next to the AppImage file, like the Windows exe, or in `~/.local/share/game-format-converter-enhanced` if that folder can't be written to. The right-click menu points at the AppImage file, so keep it where it is once the menu is added (add the menu again after moving it). It updates itself: the new AppImage is downloaded beside it, checked against its SHA-256, test-run, then put in place under the same name, and the old one is kept as `<name>.previous`. The command line works too: `./Game-Format-Converter-Enhanced-<version>-x86_64.AppImage cli ...` (this needs no desktop session).

**From source:**

1. Download `Game-Format-Converter-Enhanced-<version>-source.zip` from the [latest release](../../releases/latest) and extract it.
2. Open a terminal in the extracted folder (the one with `chd-manager.sh` in it).
3. Run:

   ```sh
   chmod +x chd-manager.sh
   bash chd-manager.sh
   ```

   The first line is only needed once: it allows the script to run as a program, which the right-click menu relies on. To start the program again later, run just the second line.
4. If something it needs is missing, it says what and why, shows the exact install command, and asks. Type `y` and press Enter to install it, or just press Enter to skip it. (On SteamOS it only shows the command; use the AppImage there.)

It needs `python3` with tkinter (the command line works without tkinter) and a `chdman` (for example the `mame-tools` package). Optional: `tkdnd` for drag and drop (2.9 or later; the 2.6 in Ubuntu 22.04 can't open files whose path has letters like é or 日), `python3-zstandard` for RVZ, ZSO, ZAR, NUP and the 3DS compressed formats. The Windows-only parts are replaced or switched off (your desktop's trash instead of the Recycle Bin, no chdman updater). Settings, the log and the right-click menu (a KDE Dolphin service menu, GNOME Files scripts and an "Open with" entry, all inside your own `~/.local/share`) work on Linux; see *Settings, Updates and about, What to install* in the app.

Files and folders are chosen in your desktop's own file window, through `kdialog` (KDE) or `zenity` (GNOME and others). Most desktops come with one of them; without either, a plain built-in one is used.

I tested the source version on Ubuntu 24.04 under WSL2 and the AppImage on Bazzite. A user reports that on Arch Linux both the source version and the Windows exe under Wine work; I have not tested either there myself. Linux has **not** been tried on a Steam Deck or ARM64 Linux hardware, or in a real Dolphin, GNOME Files or Thunar right-click menu. Treat it as experimental and please report what you find.

**macOS (beta):** run it from the source zip like on Linux (`./chd-manager.sh`, with your own Python with Tk and chdman). GitHub's automatic checks convert a few small made-up files with it on a Mac, and open and use the window by themselves; nobody has tried the window by hand or a real game there yet.

## Coming from CHD Manager?

This is the same program under a new name and a new repository address. An older CHD Manager (2.0.x) can't find this release by itself, so download it once from the [Releases](../../releases) page and unzip it anywhere; you can then delete the old folder. Your settings don't carry over: set the consoles that need keys up again in **Console setup** (Wii, PlayStation 3, Switch and others), and put the base PBP, the artwork folder and so on in again under *Settings*.

## Keys, and what the program does not contain

The program contains **no keys, no firmware, no BIOS files, no games and no decryption keys of any kind**, and never downloads one, nor any emulator. The few conversions that need keys take them, once, from an emulator you already have, in the **Console setup** window (the *Console setup* button at the top):

- Each console has its own row that says **Ready** or **Not set up**. Open its **Set up** menu and choose the emulator's folder, its program file, or the `.zip`, `.7z`, AppImage (Linux) or `.dmg` (macOS) it came in, or drop it onto the window. Emulators installed as Flatpaks (Linux) or in your Applications folder (macOS) are listed there to pick directly. The keys are found by their fingerprints, checked, and kept in `keys/gfce_keys.json`; the emulator is **never run**. Each row says where its keys came from, and **Remove these keys** in its **Change** menu forgets them. A game in the list that needs keys says *Needs keys*; click that to go to its row.
- **Wii** (RVZ, WIA and WBFS from a Wii disc): your Dolphin. The Korean key, which only Korean discs need, comes with it when that Dolphin has it.
- **PS3, PSP and PS Vita packages:** your RPCS3 (one release sets up all three); PS Vita also from Vita3K. An ISO of a PSP game also needs the PSP's own keys, from your PPSSPP (on the PSP row). A PS Vita game or DLC also needs its licence (patches don't): it is looked for beside each package, and in one **licence list** you can choose in the PS Vita row's menu (a NoPayStation-style `.tsv`, text files of zRIF strings, or a folder of `work.bin`/`.rif` files; only its path is kept, and the row says how many licences it holds).
- **PS4 fake packages:** shadPS4 0.7.0 or older, the ShadPs4Plus PkgExtractor, or SharpEmu. Newer shadPS4 releases no longer contain these keys, and KytyPS5 holds none.
- **PS5 fake packages** need no keys, so PS5 needs no setup.
- **Switch:** your own `prod.keys` file (only the few keys used are kept). Games without a ticket, XCI to NSP and NSZ to NSP need none (an NSZ carries the keys of its own data); making an NSZ needs them, unless the NSP is decrypted; a Switch game to a NUP or a game folder always does, unless it is a decrypted NSP.
- Every menu except the Switch's has *Open download page in your browser*, which goes to the emulator's official page.
- Nothing else needs setting up: GameCube, Wii U, 3DS, Xbox, Xbox 360, PS1, PS2, PSP discs, PS3 discs and folders, PS4 and PS Vita folders, and PS5 folders and fake packages.

- **Nintendo 3DS:** nothing is decrypted. A `.3ds` or CIA must already be decrypted, and the program refuses encrypted ones and says so. Nothing from Nintendo, including certificates, is embedded in the files it builds.

Keys pasted into Settings by an older version, and the Dolphin and RPCS3 it was pointed at, are moved into the key store at the first start; the program no longer runs DolphinTool or RPCS3.

Only SHA-256 fingerprints of the keys are in the source code, never the keys; a fingerprint lets the program recognise and check a key, and can't be turned back into one.

The keys are kept in `keys/gfce_keys.json` (the Switch keys in `chd_manager_settings.json`) next to the program, so **don't share those files**. It is never part of the release zip.

## Command line

The `chdm.cmd` launcher in the Windows zip runs the same conversions without a window and passes on the exit code (0 = everything done or skipped, 1 = something failed or an input couldn't be used, 2 = wrong command line):

```
chdm game.cue --to chd -o D:\chd
chdm game.chd --to pbp --level 9 -o D:\psp
chdm D:\roms --to chd --exists overwrite --log convert.txt
chdm game.chd game2.iso --list
chdm D:\roms --to "*.iso=cso" --to "*.cue=chd" -o D:\out
chdm --help
```

It needs no display and no tkinter, so it also runs over SSH or on a server. `--list` shows what each file can become. In `cmd`, run it as `.\chdm` (or put the folder on your PATH). On Linux use `./chd-manager.sh cli ...`, or `./Game-Format-Converter-Enhanced-<version>-x86_64.AppImage cli ...`. `--setup <your emulator's folder, program, .zip, .7z, AppImage or .dmg, or on Linux a Flatpak's app id such as net.rpcs3.RPCS3>` (also `--keys-from`) is Console setup from the command line: it takes the keys from your own Dolphin, RPCS3, Vita3K, PPSSPP, shadPS4 or SharpEmu (SharpEmu holds the PS4 package keys; KytyPS5 holds none; each checked against its fingerprint and kept in the `keys` folder; the emulator is never run). It also takes your own `prod.keys` (or the folder or `.zip` it is in) and keeps it for later runs and for the window; `--switch-keys` uses one for a single run. `--keys` shows which consoles are set up and what the others need (never the keys themselves), and `--forget-keys switch` forgets one console's. `--licences <file or folder>` adds a PS Vita licence list for that run, `--setup-licences` for every run. Close the window while you set keys up this way: it saves its own settings when it closes. `--info` shows what is known about a file (for a CHD, all that chdman says), and `--download base-pbp` or `game-titles` gets the two optional downloads. `--dolphintool`, `--rpcs3`, `--wii-key` and `--pkg-key` were removed. chdman is only needed for the items that use it, so ZAR, game folder and other direct conversions run without it. Options for the new formats (`--switch-keys`, `--ps3-split`, `--ps3-update`, `--no-m3u`, `--no-space-check`) are listed by `--help`.

`--to` can be given several times with a file name pattern (`--to "*.iso=cso"`); a plain `--to chd` is for every file no pattern fits. `--progress 10` says how far each file is every 10 percent.

Settings the window has too:

| Option | What it does |
|---|---|
| `--delete-source recycle` or `permanent` | Once a result has been verified, sends its source files to the Recycle Bin (the desktop's trash) or deletes them for good. It can't be combined with `--no-verify`, and some formats (CSO, RVZ, PBP and others) always keep their source; each result says which it was |
| `--disc-type cd` or `dvd` | Making a CHD: what kind of disc it is, when the program gets it wrong |
| `--subfolder` | Always puts a converted disc in a folder of its own |
| `--no-auto-cue` | Doesn't make up a CUE for a `.bin` that has none |
| `--priority low` or `normal` | How chdman shares the computer (by default it is low on a modest one) |
| `--psp-drop-update` | Leaves the firmware update out of a PSP CHD, CSO or ZSO |

The program itself: `--check-updates` asks GitHub for newer versions of the program and (on Windows) chdman, and `--update app` or `--update chdman` installs one, checked as the window does. `--right-click-menu add`, `remove` or `status` is the right-click menu, and `--report` prints the support report with your user name hidden.

### For scripts and agents

`--json` writes one JSON object per line instead of text, each with an `event`. File paths are always whole paths, and everything is plain ASCII (other letters are escaped), whatever the console's code page. Nothing ever asks a question.

```
chdm D:\roms --list --json
chdm D:\roms --to "*.iso=cso" -o D:\out --json
```

| `event` | When | Fields |
|---|---|---|
| `item` | `--list`: one per input | `path`, `platform`, `type`, `size`, `files`, `missing`, `warning`, `needs_keys`, `default`, `targets` (each with `id`, for `--to`, and `label`) |
| `refused` | an input isn't used | `path`, `reason`, `failure` (`false` for a stray file in a folder or a repeat: it doesn't change the exit code) |
| `note` | an input is used, but there is something to know | `path`, `reason` |
| `start`, `progress` | while converting (`--progress N`, every 10 percent unless you say otherwise) | `path`, `target`, `index`, `total`; `path`, `stage`, `percent` |
| `result` | one per file, as soon as it is finished | `path`, `target`, `status` (`ok`, `skipped`, `failed`, `stopped`), `output`, `output_size`, `input_size`, `detail`, `reason` (and `source_deleted`, with `--delete-source`) |
| `info` | `--info` | the fields of `item`, and `text` |
| `setup`, `console`, `download` | `--setup`, `--setup-licences` and `--forget-keys`; `--keys`; `--download` | `ok`, `message`; `console`, `name`, `ready`, `missing`, `about`; `name`, `folder` |
| `update`, `updated` | `--check-updates`, `--update` | `name`, `current`, `latest`, `available`, `page`; `name`, `version`, `pending` (`true` for the Windows exe, which is put in place once the command has ended), `message` |
| `menu`, `report` | `--right-click-menu`; `--report` | `on`; `text` |
| `log` | with `-v` | `level`, `text` |
| `error` | the run can't go on | `message` |
| `end` | always last | `exit_code`, and how many were `ok`, `skipped`, `failed`, `stopped` and `refused` |

## How CD vs DVD is chosen for CHD

| Image | Type |
| --- | --- |
| `.cue`, `.gdi`, `.toc`, loose `.bin` | CD (`createcd`) |
| `.pbp` (PlayStation 1), `.cdi`, `.vcd`, `.mds`/`.mdf`, `.nrg`, `.ccd`/`.img` | CD: unpacked to `.cue`/`.bin` in a temporary folder first, then `createcd` |
| `.iso` up to 737,280,000 bytes (an 80-minute CD) | CD |
| `.iso` larger than that, and PSP, Xbox, Xbox 360 and PS3 images | DVD (`createdvd`) |

If a PS2 game on a CD slightly exceeds the size limit, or anything else is detected wrongly, right-click it and force the type. Check that one game boots before converting a collection.

## Network use

The program is offline except for the update checks, each with its own on/off switch (both on the *Updates and about* page of the settings window):

- At startup it asks GitHub for the latest MAME release number and the latest Game Format Converter Enhanced release. It never downloads anything by itself. The command line only asks when you tell it to (`--check-updates`, `--update`).
- When you confirm a Game Format Converter Enhanced update it downloads the release from this repo, verifies its SHA-256, test-runs the new version, and only then replaces itself (keeping a copy of the old one to roll back to). When you confirm a chdman update it downloads the official release from `github.com/mamedev/mame`.
- Two optional downloads, each only on request and checked against a fixed checksum: the base PBP files for a real PSP (from [iPoPS](https://github.com/julianxhokaxhiu/iPoPS)) and a refreshed game list.

## Run from source

Needs Python 3 with tkinter (tested with 3.12; `CHD_Manager.pyw cli ...` works without tkinter), `chdman` next to the script (`chdman.exe` from a [MAME release](https://github.com/mamedev/mame/releases) on Windows), and `pip install zstandard` for RVZ, ZSO, ZAR, NUP and the 3DS compressed formats:

```
python CHD_Manager.pyw
```

## Build the exe

Needs Python 3 (tested with 3.12 and 3.13) and 7-Zip. The exe is built for the Python that runs the script: an x64 Python makes the x64 build (`-win64.zip`, with MAME's x64 chdman), an ARM64 Python the ARM64 build (`-win-arm64.zip`, with MAME's ARM64 chdman).

```
powershell -ExecutionPolicy Bypass -File build.ps1
```

This installs PyInstaller and zstandard, downloads the latest official chdman and the game list (checking the SHA-256 of both), builds `Game Format Converter Enhanced.exe` with only Python's and Windows' own folders on `PATH` (so no stray DLLs from the build machine get packed in; the build stops if any does), and writes the portable folder, the Windows zip and the source zip to `dist/`. Use `-ChdmanPath` to supply your own chdman.

## Build the Linux AppImage

Needs an x86_64 or ARM64 (aarch64) Linux with `podman` or `docker` (Bazzite and SteamOS have podman). It builds for the machine it runs on: `-x86_64.AppImage` on x86_64, `-aarch64.AppImage` on ARM64.

```
./build-appimage.sh
```

The build runs in an Ubuntu 22.04 container, so the AppImage works on Linux from 2022 on. It downloads fixed versions of everything and checks each against a SHA-256 written in the script: MAME's source (chdman is compiled from it, which takes a few minutes the first time), Python 3.14 from [python-build-standalone](https://github.com/astral-sh/python-build-standalone), zstandard, [tkdnd](https://github.com/petasis/tkdnd) (drag and drop, compiled from its source too), the game list, [appimagetool](https://github.com/AppImage/appimagetool) and the AppImage runtime. Python's Tk bridge is rebuilt against Ubuntu's Tk 8.6, because the Tk that comes with python-build-standalone can only draw old bitmap fonts. The result is `dist/Game-Format-Converter-Enhanced-<version>-<x86_64 or aarch64>.AppImage`, and the script prints the line to put in the release notes (`<sha256>  <file name>`), which is where the updater reads the checksum from. Downloads and the compiled chdman are kept in `build/appimage-cache` for the next build.

## Testing

Everything below was run on Windows 11 with chdman 0.289 unless it says otherwise. The program's own code is driven by automated test scripts; the sample discs and games are my own backups. "Played" means I started the game in that emulator and it ran; I did not play any game through.

**Played or booted in a real emulator or on real hardware**

| What | Where | Result |
| --- | --- | --- |
| CHD, PBP, CDI, PS1/PS2/Dreamcast conversions (2.0 work, 42 real discs) | PCSX2, DuckStation, RetroArch/Flycast, a real PSP | Booted; data checksums match the originals |
| CSO version 2, written by this program | A real PSP | Plays. **PPSSPP refuses version 2** ("CSO version too high"), which is why it is opt-in and version 1 stays the default |
| Xbox 360 ISO and ZAR made from a real game | Xenia Canary: both play. Xenia (main): ISO only | Worked |
| Original Xbox: a full dump trimmed to `.xiso.iso` | xemu | Crazy Taxi 3 (7.83 GB dump to 395 MB) boots |
| PS3 game folder to ISO | RPCS3 | Boots (Mayhem sometimes stalls at a loading screen, including with the ISO of the reference tool, so that looks like an RPCS3 or game quirk) |
| PS3 ISO to folder | RPCS3 | Plays |
| Switch NSP with a ticket to XCI; XCI to NSP (a base game with an update and seven DLC); the same game split into nine NSPs and joined into an XCI again | An emulator | Worked: the update and all seven DLC were active in the game that had them |
| Switch 2 folder to NUP (base + update, a 6.5 GB game) | Eglantine, a Switch 2 emulator build | Loaded and played |
| Switch NSP with a ticket to NUP (four base games, the largest 7.2 GB with 4,678 files) | None: read back and checked only | Unpacked with keys, every file read back against its checksum; the files look right (a GBA ROM header and the exefs `NSO0` mark) |
| Switch NSP + its update NSP (+ DLC) to NUP (three games: updates of 25 MB, 160 MB and 454 MB; one with two DLC) | None: checked against the hashes stored in the files | The update's patch is merged into the game's files and the result matches every checksum stored in the update; the game's and the DLC's files match theirs; the NUP reads back; an update for the wrong game is refused |
| Switch 2 NUP (base + update, 6.5 GB) + a decrypted DLC NSP to one NUP | None: read back and checked only | Made in 51 s; the NUP's own files were copied byte for byte (every one's stored bytes and checksum unchanged), the five exefs files still match the hashes the game's recompilation expects, and the DLC is a package of its own. Dropped in both orders and in two separate drops (tried with a small test NUP), the two files became one item each time |
| Switch NSP to game folder (`exefs` and `romfs`): Metroid Prime Remastered 1.0.0 | PrimeRecomp 0.0.11, a static recompilation that only takes the extracted folder | Its setup recompiled the game from the folder (172 s); the game started, served all 341 `romfs` files, built the 1,016 shaders it ships with and played its intro video at 60 fps |
| Switch NSZ, both ways: a base game with its update and nine DLC (Pokémon Quest, 265 MB to 178 MB), a 1.4 GB game with its update (Mario vs. Donkey Kong), a game made from GBA ROMs and a DLC | `nsz` 5.0, the tool that defines the format; not in an emulator | `nsz --verify` passed every file of the NSZs made here, and `nsz -D` unpacked them to the original NCA files (the update's patch section too). NSZs made by `nsz`, block and solid, read back as the original NCA files. NSP, XCI, separate NSPs, NUP and game folder made from an NSZ (ours, and `nsz`'s solid ones) are identical to the ones made from the original NSPs (the XCIs apart from the random bytes every XCI header gets). The size matches `nsz -B` (the 1.4 GB game compresses to 97% with either) |
| N64: `.n64`-named files that are really in `.v64` order, converted to `.z64` (Army Men: Sarge's Heroes, Turok: Rage Wars) | Rosalie's Mupen GUI 0.9.1 | Both play |
| N64: a fan English translation (AI Shougi 3) and a ROM hack (Crash Bandicoot 64), each converted from `.z64` to `.v64` and to `.n64` | Rosalie's Mupen GUI 0.9.1 | All four converted files play |
| SNES: a ROM hack with its copier header removed, and two games with a header added (ActRaiser, Aladdin) | Snes9x 1.60 | All three run (the emulator showed a quick bad-checksum notice on one, as expected for a hack that wasn't re-signed, and ran it anyway) |
| Mega Drive: three normal ROMs converted to `.smd` (3 Ninjas Kick Back, Splatterhouse 3, Zabu), and Zabu converted back to a normal ROM | Gens 2.14 | All load and start (title or intro screens) |
| DS: two full-size games trimmed (Mario Hoops 3 on 3, Bomberman) and one padded to full size (Billiard Action) | melonDS 0.9.5 | All three run (title screens, menus and in-game) |
| PC Engine: four real ROMs with a copier header added by this program (Bonk's Adventure, Andre Panza Kick Boxing, Sonic Spike, Legend of Hero Tonma) | RetroArch with the Mednafen PCE Fast core | All run |
| Xbox 360: a Games on Demand package (Dead Rising 2, 39 data files, 6.6 GB) made into an ISO by this program | Xenia Canary | Boots to the title screen, the main menu and the opening cutscene; not played further |
| 3DS: `.zcci` made by this program | Azahar | Boots and runs |
| 3DS: `.cia` made from a decrypted dump | Azahar | Installs and runs (title screen reached) |
| 3DS: `.3ds` made from that CIA | Azahar | Boots |

**Checked against reference tools or real files (not played)**

- GameCube and Wii: 6 sample RVZ files and one WBFS converted to ISO and compared with Dolphin's own `DolphinTool`: byte-identical. Our RVZ, WIA, GCZ and CISO were opened by DolphinTool and gave the same disc. A 4.7 GB Wii disc to RVZ took about 19 s.
- Xbox 360 folder to ISO: the same size as `extract-xiso`'s and identical when unpacked; the ZAR unpacks to the original with the official `zarchive` tool.
- Xbox 360 Games on Demand: on the real package, all 1.6 million blocks matched their stored hashes (the header's hash for the first table, each data file's link to the next, every table, every block); the ISO made from it lists 666 files with every one inside the image, and reading the package and the ISO against each other gave no difference. Made-up packages with a damaged block, hash table, master table, a missing or cut-short data file, no `.data` folder or an impossible layout were each refused with a plain sentence; the same checks pass under Linux (Ubuntu 24.04 on WSL2). Converting the real package under Linux (WSL2) gave an ISO with the same SHA-256 as the one made on Windows.
- Xbox 360 disc to Games on Demand: packages of two real games (SSX, and disc 1 of 4 of Lost Odyssey; 24 and 37 data files) were compared with those `iso2god-next` 1.3.0 makes from the same data. Every data file is identical. The header differs only in what this program leaves out on purpose: a text that asks for the original disc, and, for a game without an icon, an icon size that isn't zero. SSX's package turned back into an ISO is identical to the game part of the dump, up to the last byte the game uses.
- PS3 packages: unpacked results are identical to RPCS3's own on three real games (including seven updates for one game); a package this program packed was installed by RPCS3 and gave back the original folder, with one file differing (an install-order marker in extra content).
- 3DS: files made by Azahar (a `.zcci` and a `.zcxi`) are read and unpacked correctly; the metadata note this program adds to compressed files matches Azahar's byte for byte on those two files; a CIA made from a decrypted dump matches the layout of a real one.
- Mode 1 error correction rebuilt on 43,997 real Sega CD sectors: 0 differences.
- Switch games stored compressed inside the package: Echoes of Wisdom (8.07 GB, with its 1.0.1 update) and Mario Party Jamboree (5.72 GB, with its 1.1.0 update) passed the hash check on every block and unpacked fully; before, they stopped with "the game's romfs is cut short".
- Switch collections: Super Mario 3D All-Stars with its update came out as four programs, each in its own folder with its own `main.npdm`, every romfs matching its hashes (5.05 GB in 89 s).

**Not tested**

- **A real 3DS.** The CIA it makes is **unsigned and has no certificate chain**. Azahar accepts it; installation and launch on a 3DS running custom firmware have not been verified, and a console on stock firmware will refuse it.
- **A real Switch, Switch 2 or PS3.** Packed XCI, NUP and PKG files are for emulators, not for real consoles (Sony and Nintendo signatures can't be made).
- **The PSP "leave out the firmware update" option in PPSSPP or on a PSP.** It was only checked on a made-up image (the original is never changed; the update's files are emptied in a temporary copy). A few PSP games are reported to read that folder, which is why it is off by default.
- **Switch:** swapping in a newer update was only checked on made-up files; the individual split NSPs were not loaded in an emulator on their own; "newest update only" follows how the patch files work but is not documented authoritatively. The firmware table is from a public wiki. The game folder was only tried from NSPs (not an XCI) and through the command line (the same job code the window runs); a game kept in a sparse layout is refused, and none was at hand to try. Compressed games unpack with the program's own LZ4 code, which is slower than the rest (about 45 MB/s).
- **Nintendo 64:** the byte-order change was tried on six real ROMs (two ordinary `.z64` backups, two named `.n64` that are really in `.v64` order, a fan English translation and a ROM hack) and checked as described above, and the two `.z64` files made from the `.v64`-order ones, plus `.v64` and `.n64` versions of the translation and the hack, were played in Rosalie's Mupen GUI 0.9.1. No recompilation project was tried with the results. The *Check ROM* checksums matched on all six real ROMs tried: five use the most common boot chip type (6102) and one (a ROM hack) uses 6105; the other two types (6103 and 6106) are written from the published method but have not been tried on a real ROM. The header checksums only cover the first megabyte after the boot code, so a match is a good sign, not proof that the whole ROM is perfect. The three orders are told apart by the ROM header's first bytes; an unusual build that doesn't start the usual way is refused rather than guessed.
- **Super Nintendo:** tried on 11 real ROMs. Header checksums matched on 10 (the 11th, a ROM hack, doesn't match, which is normal for one that wasn't re-signed), and adding or removing the header gave back the original bytes every time. Only one of the 11 had a copier header, so the header-removal path was exercised on a single real ROM. A ROM whose size isn't a power of two can't be checked with certainty, so a checksum difference there is reported as unsure, not as a problem.
- **Mega Drive / Genesis:** tried on six real ROMs (all in the normal layout; no real `.smd` was available, so reading a `.smd` from a real copier was only tested on `.smd` files this program made, checked against a separate implementation of the layout). Converting each to `.smd` and back gave the original bytes, and the header checksum matched on five of the six (the console doesn't check it, and some retail ROMs, hacks and homebrew carry a wrong one). Three `.smd` files made by this program, and one converted back, were loaded in Gens 2.14.
- **Nintendo DS:** tried on 101 real ROMs (96 DS, 5 DSi-enhanced): all were recognised and the rule for where each game ends gave the right answer for every one (91 were already trimmed, including 10 that carry the 136-byte signature and all 5 DSi games, and 10 were full size). The 10 full-size ROMs were trimmed (including one whose padding is a mix of `0x00` and `0xFF`), and padding then trimming a ROM gave back the original bytes on five real ROMs including two DSi games. **No DSi-enhanced game was seen running:** in melonDS 0.9.5 (as set up here) three of them (Alice in Wonderland, Cars 2, De Blob 2) show a blank screen from the original file as well, identically to the padded copy, so the emulator test proved nothing for those. I also compared the trimming rule with two open-source trimmers by reading their code and applying their rules to the same 101 ROMs (their programs were not run): ndstrim gives the same size as this program on all 96 DS games but, by its code, would cut one of the DSi games to 0 bytes and another to about 145 KB because it trusts that one header field; the older NDS-Rom-Trimmer (cut after the last non-`0xFF` byte) disagrees on 10, cutting into a game's own last bytes on 8 and leaving 30 MB and 5 MB of zero padding on two. A few games are reported to read data past the end of a trimmed ROM; the program refuses to cut anything that isn't padding, but keep your originals.
- **PC Engine / TurboGrafx-16:** tried on 104 real ROMs (zipped No-Intro-style dumps, all without a copier header), so the header-removal path itself was only exercised on files this program had put a header on: adding a header to six real ROMs and taking it off again gave back the original bytes every time. There is no checksum in these ROMs to confirm a real one, so a conversion is checked by reading the new file back against the original. Recognising a ROM uses the start-up vectors and the first instruction of its reset code, which was tuned on those 104 ROMs; an unusual ROM may be refused.
- **Making Xbox 360 Games on Demand packages:** the packages were compared with another tool's and read back, but **not tried on a console or in Xenia**. A game's icon is only there when the disc has an `nxeart` file: the one inside `default.xex` is encrypted, and this program holds no key for it.
- **Xbox 360 Games on Demand:** tried on one real package, whose header says "installed game" (content type `0x4000`) rather than plain Games on Demand (`0x7000`); the two are read the same way, but a `0x7000` package was not available to try. The layout where the disc is stored from its first sector instead of from the file table was only tried on a package I made up. A package whose hash tables don't match is refused, not repaired. The ISO was played in Xenia Canary only as far as the title screen, the main menu and the opening cutscene (a few minutes), not played through, and not tried in other emulators. Games that keep data in the part of the disc before the file table can't be rebuilt from a package (the package doesn't have it); the program reads the result's folders and refuses an image if a file lies past its end, but it can't tell what an original disc held there.
- **VCD** files were only checked by converting back and forth; I could not try one on a PS2 with POPStarter.
- **Locked buttons** (a click during a conversion can't disturb it) were checked in the program's own code and tests, not by clicking.
- **NUP** follows a draft specification. A Switch 2 NUP has worked in one emulator; a NUP made from a Switch NSP or XCI has not been loaded in any emulator (an XCI source was not tried either, only NSPs). Other loaders may differ.
- **Switch NSZ** was checked against the `nsz` tool, not loaded in an emulator or installed on a console yet. A game whose data uses a kind of encryption or layout this program doesn't compress keeps that file as it is in the NSZ, and the log says so. The XCI counterpart, XCZ, isn't supported. A NUP or a loose game folder can't become an NSZ (or an NSP or XCI): that would mean building new NCA files.
- **PS3:** packed packages were installed by RPCS3, but I did not launch a game from one; multiMAN pieces larger than 4 GB were only tried with made-up pieces.
- **PS4 packages:** a real 1.3 GB fake package unpacked to a folder identical, file for file and byte for byte, to what the ShadPs4Plus PkgExtractor writes (about 3 seconds; with the read-back check, 5), and to a ZAR (4 seconds, 8 with the check) that unpacks to the same folder. No patch or DLC package was at hand, so their folder and file names follow shadPS4's installer's code and aren't tried on real ones.
- **PSP and PS Vita packages:** compared with pkg2zip 1.8 (built from source) on free packages from Sony's servers: a 7 MB PSP demo became a 121 MB ISO identical to pkg2zip's (3,516 LZRC-packed blocks), and its `EBOOT.PBP` folder identical to `pkg2zip -p`'s (lusid1's 2.6); a PS Vita patch (no licence) and a 15 MB PS Vita demo (its licence from NoPayStation's list, found beside the package and through a licence list) gave folders identical to pkg2zip's, file for file, `work.bin` included, and ZARs holding the same files. The PSP keys were read from a real PPSSPP Windows release (.zip, 2 seconds), every one matching its fingerprint. No PS1 classic, PSP mini, Vita game or DLC package was tried, and nothing was loaded in Vita3K, PPSSPP or on a Vita.
- **PS4 and PS3 ZAR:** made from real dumps (a 1.3 GB PS4 game, an 8.1 GB PS4 patch, a 1.9 GB PS3 disc folder), read back with every file's bytes identical to the folder, and unpacked back to identical folders. Not yet loaded in shadPS4 or in an RPCS3 test build. A ZAR can't hold two names that differ only in upper/lower case, so such a folder is refused before anything is written.
- **PS3 SquashFS (for Batocera):** a real 1.9 GB disc folder (957 files) became a 1.2 GB SquashFS in under a minute; `unsquashfs` (squashfs-tools, on Bazzite) unpacked it to files whose SHA-256 all match the folder's, and the program turned it back into an identical folder and into an ISO. Made-up games with empty files and folders, blocks of zeros, 700 files in one folder, long and non-ASCII names and a file over 4 GB (an image over 4 GB) also unpacked identically with `unsquashfs`, and images made by `mksquashfs` (gzip, xz, lzma, lz4, zstd) are read correctly. Both images (the game and the made-up one, 4.4 GB) were also **mounted by the Linux kernel's own SquashFS driver** (Linux 6.12, the way Batocera opens them), in a small virtual machine run inside a container: every file read back with the expected SHA-256 (for the two files over 4 GB, their first and last MB and their size), and the kernel logged no errors. **Not yet run in Batocera itself.**
- **PS5:** a real 88 GB fake package (Demon's Souls, 223,263 files) became its game folder in 18 minutes and a 58 GB ZAR in 17.5 minutes (most of the package is Kraken-compressed and is unpacked using all but one of the processor's cores); the ZAR unpacked back (4 minutes) to a folder whose every file hashes the same, `eboot.bin` is a PS5 program and `param.json` reads correctly. Two DLC packages that hold only a licence gave their `sce_sys` files; a 9-piece retail package was refused as one item. SharpEmu 0.0.9's own installer stops on this game's package, so the folder couldn't be compared with SharpEmu's, and nothing was run in KytyPS5 or SharpEmu. No PS5 patch package was at hand: a package is always taken for a game or DLC.
- **PS Vita:** four real zipped dumps (3 KB of DLC, a 35 MB patch and two 460-490 MB games, MaiDump and plain decrypted) became ZARs and folders with every file's bytes identical to the zip's, and the ZARs unpacked back to identical folders; loose folders gave the same ZARs. An encrypted dump was only tried as a made-up one. Nothing was loaded in Vita3K.
- **Xbox:** only Crazy Taxi 3 was tried in xemu; a rebuilt Xbox 360 ISO has no security data and is for emulators only. Xbox 360 ISO to ZAR works, but Xenia main does not read ZAR.
- **Linux AppImage:** built and tried on Bazzite 45 (KDE, Fedora-based, glibc 2.44), where stock Bazzite has neither tkinter nor chdman. Run from its file: an ISO became a CHD with the bundled chdman 0.289 and back again, byte-identical; the self-test the updater runs passed; settings, keys and the log were written next to the AppImage (and to `~/.local/share` when its folder was read-only); the window opened with the desktop's own fonts. That window was seen in a headless KWin session (a screenshot), not clicked through by hand. The AppImage-only code was tested against the real file: the right-click menu files all point at the AppImage (none inside it), and the self-update took a release's AppImage line and checksum, downloaded it beside the old one, test-ran it, swapped it in under the same name and kept the old one as `.previous`, while a tampered download, something that isn't a program and a foreign address were each refused and removed. Drag and drop was tried with real mouse drags on a virtual X11 screen, from a GTK and a Qt file manager (PCManFM and PCManFM-Qt): files, a folder, names with spaces, brackets and Japanese letters, and a drop onto the Console setup window; it has not been tried from Dolphin or GNOME Files, or in a Wayland session. Not tried: a real GitHub release of the AppImage, a Steam Deck, another distribution than Bazzite, and an ARM machine (there is no ARM AppImage).
- **Linux (from source):** tested by me only on Ubuntu 24.04 under WSL2; a user reports that it also works on Arch Linux. Not a Steam Deck, not macOS, and not a real Dolphin, GNOME Files or Thunar right-click menu. The Linux self-update was run against the real release, from a throwaway copy with its version number set back: it checked GitHub, downloaded the source zip, matched its SHA-256, test-ran the new version, installed it with a backup of the old files and left settings and keys alone; a tampered download, a wrong address, a duplicate file name, a half-finished write and a read-only folder were each refused or undone in offline tests. What else was tried there: every format test, a clean unzip run through `chd-manager.sh` (ISO to CHD and back, identical), the window starting and converting, and installing and removing the right-click menu files in a scratch folder (read back, and built into a real file-type database). The Dolphin menu offers each kind of file the same conversions as the Windows menu (one menu file per kind, checked against Ubuntu's list of file types and with freedesktop's own `desktop-file-validate`), but how it looks in a real Dolphin, and whether those menu files show up as one submenu there, has not been seen. The GNOME Files and Caja menus (a Scripts menu) and Nemo's are only "Convert" and "Add" (that is all they can do; pick the format in the window). Thunar's and Nemo's choose by file name, so they do appear on `.bin` and `.m3u` files like the Windows menu; Dolphin's does not, because Linux has no game type for them (and they hold firmware and music playlists too). The Thunar, Nemo and Caja files were checked against each program's own documentation and source and tested in scratch folders (including adding to an actions file that has other, translated actions, comments, Windows line endings or a BOM and getting it back byte for byte after removing, installing twice, a file Thunar re-saved, a symlinked file, and an actions file that can't be read, which is left untouched); Nemo and Caja were then run for real (under WSL, with a stand-in program that only records what it is started with): Nemo listed all four actions as enabled, showed Convert and Add on an ISO (also `.ISO` in capitals) and the folder versions on a folder, showed nothing on a text file, and handed the program the file's full path; Caja's Scripts menu showed both scripts and handed the program every selected name (including a folder and names with spaces and parentheses). Thunar read the file and listed the actions in its own custom-actions window with the right file patterns and kinds of file, but its right-click menu could not be clicked in that test, so which entries it shows for which file is only checked by simulating its name matching. Converting a PlayStation 3 `.pkg` to a game folder through your own RPCS3 is Windows-only; on Linux it needs your own package key (the program's AES step was checked on Linux against the standard published AES test vector, with and without Python's `cryptography` package, and one whole retail package from the PlayStation Network, 270 MB and ten files, was unpacked with the tester's own key on both Windows and Linux with byte-identical results; the game's files then read back as a PSN game folder with the right title). Wii RVZ/WIA through Dolphin's own tool: the program looks for `dolphin-tool` in the usual Linux places and "Find Dolphin" accepts it, but it was never run against a real Dolphin on Linux, and a Flatpak or AppImage Dolphin can't be used this way (give your own Wii key instead). Drag and drop on Linux needs the optional `tkdnd` package: with tkdnd 2.6 the window registers as a drop target, and drops were delivered the way tkdnd delivers them (names with spaces, several files, folders, braces in a name) and added correctly, but a real mouse drag could not be tried under WSL.
- **Windows right-click menu:** the entries are registered and launch the program (checked through Windows' own verb mechanism), but I could not click the cascading "Convert with Game Format Converter Enhanced to" submenu.
- Any file made by other programs for some formats (CISO, GCZ, WIA with purge compression, split WBFS, ECM from other tools), multi-track `.nrg`, multi-session images, PBPs on a PSP Go, Vita or PS Classic, and playing any game all the way through.

## Versioning

This fork **follows the original project's version numbers** ([Game Format Converter](https://github.com/Mr-Shizzy/Game-Format-Converter) by Mr-Shizzy), so a version number always tells you which original release it is built on:

- **The first three numbers are the original's version** that this fork is based on. This fork's 2.1.1 is the original's 2.1.1, with this fork's own changes added.
- **A fourth number counts this fork's own releases** made on top of that version: 2.1.1.1 is the first, 2.1.1.2 the second, and so on. The first one after a merge also brings in the original's changes; the others hold only this fork's own.
- **When the original's next version is merged in**, the count starts again on top of it: the first release with the original's 2.1.2 inside is 2.1.2.1. There is no plain 2.1.2 of this fork, so the two projects' releases can't be mixed up. A number from the original is only used once that version's changes are really in this fork.

| Version | What it is |
|---|---|
| 2.1.1 | The original's 2.1.1, plus this fork's changes up to then |
| 2.1.1.1 | This fork's first release of its own on top of 2.1.1 |
| 2.1.1.2 | Its second |
| 2.1.1.3 | Its third |
| 2.1.1.4 | Its fourth |
| 2.1.2.1 | The original's 2.1.2 merged in, with everything above |
| 2.1.2.2 | This fork's second release on top of 2.1.2 |

Releases are tagged `v` and the version (`v2.1.1.1`). The built-in updater only reads **this repository's** releases, never the original's, and orders them 2.1.1 < 2.1.1.1 < 2.1.1.2 < 2.1.2.1 < 2.1.2.2, so every release of this fork is offered to an installed copy. A version written with a fourth number of 0 (2.1.1.0) is the same as 2.1.1. The version you have is shown in the window's title and on the *Updates and about* page of the settings.

## How releases are made

Every release is built by **GitHub Actions** from this repository's code, not on anyone's own computer:

- **Every pull request** is checked on Windows (x64 and ARM64), Linux (x64 and ARM64) and macOS (ARM64): the program must compile and start, an N64 ROM must convert and come back identical, a test PS4 folder must become a ZAR and unpack to identical files, and the updater must pick the right download for each kind of install (`tests/ci_smoke.py`). The command line is run with tkinter blocked and without a display, so it can't come to need them again. macOS runs the same checks. A pull request can only be merged into `main` once that check, *CI passed*, has succeeded. One exception: when GitHub has no macOS ARM64 machine free, it cancels that job without running it, and *CI passed* then notes it with a warning instead of failing. A macOS job that ran and failed still blocks.
- **A release** starts from a version tag (`v2.1.1.1`) that must match the version in the program. The *Release* workflow runs `build.ps1` on Windows x64 and Windows ARM64 and `build-appimage.sh` on Linux x86_64 and ARM64, has each build convert a test disc with its bundled chdman, and makes a draft release with the description from `docs/releases/<version>.md` and the SHA-256 of every file. It is published by hand after a look, and only then do installed copies see it.

## Credits and license

- `chdman` is from the [MAME](https://github.com/mamedev/mame) project and its authors. This program is not made by, affiliated with, or endorsed by MAME. "MAME" is a registered trademark of Gregory Ember.
- The GameCube and Wii disc code is a Python port of parts of the [Dolphin](https://github.com/dolphin-emu/dolphin) emulator's DiscIO code (GPL-2.0-or-later), and is the reason this project is GPL. Not affiliated with Dolphin.
- The other formats were written from public format descriptions and by reading open-source projects, without copying their code: [ZArchive](https://github.com/Exzap/ZArchive) (Xbox 360 ZAR) and `extract-xiso` (Xbox images); the [Free60](https://free60.org) notes on the Xbox 360 package format (Games on Demand); [RPCS3](https://github.com/RPCS3/rpcs3) (PS3 packages), [pkg2zip](https://github.com/mmozeiko/pkg2zip) (PSP and PS Vita packages; public domain; its PSP image decryption and LZRC decoder are written again here from it) and Estwald's `makeps3iso` (PS3 ISOs); [NSC Builder](https://github.com/julesontheroad/NSC_BUILDER) and [NSP-Box](https://github.com/smarkyie/NSP-Box) (Switch), and the [NUP specification](https://github.com/a55uka/nup); [Azahar](https://github.com/azahar-emu/azahar) (its Z3DS compressed format; its code is GPL-3 and none of it is copied) and [3dsconv](https://github.com/ihaveamac/3dsconv) (the CIA layout, which was used as a cross-check); `maxcso` (CSO version 2); and the format notes at 3dbrew.
- The ECM format and reference tools are by Neill Corlett; ZSO uses the LZ4 block format by Yann Collet; PBP and CDI layouts were worked out with help from [PSXPackager](https://github.com/RupertAvery/PSXPackager) (MIT, RupertAvery), whose `gameInfo.db` game list ships in the Windows zip. The Wii U formats follow the public format descriptions (the [Cemu](https://github.com/cemu-project/Cemu) source was consulted as a reference).
- The optional base PBP files for real-PSP use are downloaded on request from [iPoPS](https://github.com/julianxhokaxhiu/iPoPS) (MIT); they are not part of this project.
- This fork: designed, written and tested by [Xarishark](https://github.com/Xarishark); every change made after the fork is by Xarishark.
- Based on the original [Game Format Converter](https://github.com/Mr-Shizzy/Game-Format-Converter) (formerly CHD Manager) by Mr-Shizzy, built with help from Claude (Anthropic), and used here under its GPL-3.0-or-later license. This fork is not affiliated with or endorsed by the original project.
- Unofficial: this project is not affiliated with Sony, Microsoft, Nintendo, Sega or any emulator named above. It includes no games, BIOS files, firmware, keys or other copyrighted game content. Use it only with games you own.

Game Format Converter Enhanced is free software under the [GNU General Public License, version 3 or (at your option) any later version](LICENSE). The Windows release also bundles chdman, Python, Tcl/Tk and zstandard, whose licenses are in [THIRD_PARTY_NOTICES.txt](THIRD_PARTY_NOTICES.txt).
