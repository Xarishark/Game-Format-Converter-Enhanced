# Contributing to Game Format Converter Enhanced

Thanks for helping. This page says how the project is put together and what a change needs before it can be merged. Problems and requests go to the [issues](../../issues) of this fork, not to the original project.

## How the program is laid out

- **One file.** The whole program is `CHD_Manager.pyw`: the Tk window, the command line (`cli` subcommand) and every format's reader and writer. Each console has its own section, headed by a `# ----` comment that says what the format is and where its layout was taken from.
- **Python's standard library first.** Optional packages are only used where there is no other way (`zstandard` for zstd formats), and the program must still start without them and say plainly what is missing. Ask in an issue before adding a new dependency, a build tool or a change to CI.
- **Nothing is bundled that the project may not ship.** That means no keys, no licences, no firmware and no BIOS (see [No keys, ever](#no-keys-ever)).

## Adding a format

A new format is a **full member of its console's formats**, not a one-way conversion. When someone asks for "A to B", the work is "B joins the formats of that console":

1. **Every format of that console that can become B gets B as a target.** For example, NSZ is offered for NSP, XCI and a game with its updates and DLC added, not only for the NSP the request mentioned.
2. **B is read as a source for every target the console already has.** For example, an NSZ can become an NSP, an XCI, separate NSPs, a NUP or a game folder. The best way is usually to open B as the format the existing code already reads (an NSZ opened as the NSP it stands for), so every existing path works without being copied.
3. **Where a direction really can't work, say why** in the pull request and in the README's format table. A row must never offer a conversion that can't succeed. For example, making an NSZ from a NUP or a loose game folder would mean building new NCA files, a separate feature.

Every place a format is known has to learn about it:

- `SRC_EXTS`, the folder scan's list of extensions, and the file dialogs;
- the job's analysis (what the file is, the reason shown in the list, warnings such as missing keys) and `available_targets`;
- `TARGET_LABELS`, `TARGET_NOTE` (exact copy, trimmed, repacked or files only), `SPACE_EXT` and `SPACE_RATIO`, and the job's unpacked size when the source is compressed;
- the dispatcher in the worker, and a `do_…` method that writes to `<name>.part`, verifies, then renames;
- the Windows right-click menu, the Linux file-manager menu and file types;
- settings and command-line options, if the format has any (a compression level, say), with the same defaults as the tool that defined the format;
- the README: the feature list, the format table, the exact-copy table, Keys if keys are involved, and the testing table.

## Results are checked, not trusted

- **Verify after writing.** A new writer reads its result back (`verify_wanted()`): the same files and the same bytes as the source, or the format's own checksums. A file that fails is discarded, never left looking finished.
- **Check against a reference.** Compare with the tool that defined the format, or rebuild an original byte for byte (A to B to A). A change to an existing writer must give byte-identical output for the same input, unless the change is meant to alter it.
- **Real dumps where possible.** Test with your own backups. Put in the README's testing table what was run, on what, and whether it was only read back or also started in an emulator. Don't claim an emulator test that didn't happen.
- **CI must pass.** `tests/ci_smoke.py` runs on every pull request (Windows, Linux and macOS). It uses no games, no keys and no network. A format that can be built from made-up data should get a check there.

## No keys, ever

The repository and the releases contain **no keys of any kind**. In the source a key is known only by its SHA-256 fingerprint. Keys come from the user's own emulator or prod.keys through Console setup, and nothing is downloaded. A feature that needs keys says so in the program and in the README's Keys section, and must never put key or licence bytes in a commit, a test or a log.

## Writing for users

The program's text, log lines and the README are written for people who don't know the formats. Use plain words, say what happened and what to do next, and keep jargon only where users will meet it (NSP, CHD). An error says what's wrong with *this* file and how to fix it.

## Commits and pull requests

- Branch from the newest `main`. Keep each pull request to one feature or fix.
- Make small commits, each one working on its own. Subjects follow the history: `Area: what changed, in plain words` (for example `Switch: NSZ read and written…`, `README: …`, `CI: …`).
- Notes for an unreleased version go in `docs/releases/<version>.md` and the README's *Coming in the next release*. Versions follow the scheme in the README's Versioning section.
- A pull request can only be merged once *CI passed* has succeeded.
