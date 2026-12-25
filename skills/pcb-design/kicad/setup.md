# KiCad setup

Where the work runs, the tools it uses, and the version facts to check first.
Read at the start of any KiCad task.

## Tools

```bash
KICAD_CLI="${KICAD_CLI:-kicad-cli}"   # macOS: /Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
PYTHON_BIN="${PYTHON_BIN:-python3}"
KICAD_HAPPY=...                       # optional: the analysis toolkit's skills/kicad directory
```

Everything here was run on KiCad 10.0.6 on Linux. Check `"$KICAD_CLI" version` and
each command's `--help` before using a flag on another version. When KiCad is on
another computer you reach over SSH, use [remote.sh](../scripts/remote.sh).

- For a new board, start with [boardgen.md](boardgen.md): it writes the files below for you.
- Generators are Python 3 programs. They write native S-expressions; the CLI reads them and reports syntax errors
  without opening the GUI.
- KiCad's SWIG `pcbnew` module still ships in 10 (removed in 11). Generators
  do not depend on it; its one use here is the Specctra round trip in
  [../routing/headless-kicad.md](../routing/headless-kicad.md).
- Run CLI operations one at a time. Parallel instances on one host can
  collide on KiCad's shared instance lock.

## Two ways to drive KiCad

- **Headless (the default):** write the files as text and check and export
  with `kicad-cli`. Needs no GUI, repeats exactly, and is what unattended
  jobs use.
- **A live KiCad over the IPC API**, when an interactive session is wanted:
  a running KiCad GUI, a Python script using `kipy` (`kicad-python` on PyPI),
  and screen tools to look at and operate the window. The loop and its rules
  are in [live-api.md](live-api.md). Use it to place and route on a board
  while looking at it, not for checks or exports.

What the API can do, by KiCad version (read in KiCad's developer docs and
the `kicad-python` source on 2026-10-14; no nightly was run). The newest `kicad-python` on PyPI, 0.8.0, is
built against KiCad 10.0.6 and has the 10.0 column; the nightly column needs
`kicad-python` from its git main branch, which is ahead of PyPI:

| | 10.0 stable | Nightly (leads to 11) |
|---|---|---|
| Needs a running GUI | yes, always | no: `kicad-cli api-server`, `KiCad(headless=True)` |
| PCB editor | read and write items, commits, selection, zone refill, save, stackup, nets | the same, plus design rules and custom rules, library footprints |
| Schematic editor | nothing | plugins and `get_schematic`, per the docs |
| Plot and export through the API | no: call `kicad-cli` | yes, per the docs (`Board.export_*`) |
| Run DRC | no: `kicad-cli pcb drc` on the saved file | not in `kipy` |
| Drive the interactive router | no | no |

- Enable the server in Preferences > Plugins; KiCad then makes its socket in
  the user's temp directory. Plugins KiCad launches get `KICAD_API_SOCKET` and
  `KICAD_API_TOKEN`; a script started from a shell connects to the default
  socket.
- Nightly ("10.99" before it becomes 11) is documented as adding what the
  right column says; its behavior was not tested here and changes between
  builds. Do not install one without the person's go-ahead, and do not assume
  a nightly is needed: the loop in [live-api.md](live-api.md) works on 10.0.
- `KiCad.check_version()` raises only when KiCad is newer than the KiCad the
  `kipy` release was built against; an older KiCad passes it. Calls added
  after 10.0.0 are tagged in the docstrings (10.0.1, 10.0.6, 10.0.7, 11); on
  an older KiCad expect the later ones to error. Several 10.0.7 and 11 calls
  exist only on `kicad-python` main, not in 0.8.0.

## Libraries

Locate the installed `footprints/`, `symbols/`, `3dmodels/` and `template/`
libraries. Inspect the actual library footprint and the
component datasheet before copying pads or model transforms
([../parts/footprints.md](../parts/footprints.md)). Keep custom footprints in
a project `.pretty` library with a project `fp-lib-table`; otherwise DRC
cannot compare them with their source.

## Analysis toolkit

[aklofas/kicad-happy](https://github.com/aklofas/kicad-happy) parses and
reviews KiCad files (MIT license; last checked at commit `a6bba1a`, 2026-09-13).
It does not replace KiCad's editor, DRC/ERC or STEP exporter. Keep the whole
checkout: its analyzers import shared modules and use sibling skills during a
full review. [sethhillbrand/kicad_templates](https://github.com/sethhillbrand/kicad_templates)
(GPL-3.0) has project templates with the rules of many fabricators.

Reference: [KiCad CLI manual](https://docs.kicad.org/10.0/en/cli/cli.html),
[IPC API for add-on developers](https://dev-docs.kicad.org/en/apis-and-binding/ipc-api/for-addon-developers/index.html),
[kicad-python docs](https://docs.kicad.org/kicad-python-main/kicad.html),
[board format](https://dev-docs.kicad.org/en/file-formats/sexpr-pcb/),
[shared S-expression format](https://dev-docs.kicad.org/en/file-formats/sexpr-intro/).

Sources: [LLM-driven layout notes](../../../sources/routing/llm-driven-layout.md)
(IPC API and `kicad-python` versions), [KiCad 10 headless notes](../../../sources/routing/kicad-10-headless.md).
