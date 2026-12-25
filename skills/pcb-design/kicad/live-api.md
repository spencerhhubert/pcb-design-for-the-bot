# Driving a live KiCad

Placing and routing a board in a running KiCad GUI from a script, with screen
tools to look at it. Read when an interactive session is wanted; the headless
path (files as text, `kicad-cli`) stays the default for generation, checks and
exports ([setup.md](setup.md)). What the API can do in which KiCad version is
in the table in [setup.md](setup.md).

## When to use it

- An agent placing or routing a board that someone may want to watch, stop or
  take over, or a board where KiCad should own the geometry: pad positions,
  nets, net classes, zone fills and undo come from KiCad, not from hand-made
  rotation math ([../routing/headless-kicad.md](../routing/headless-kicad.md)).
- Not for DRC, ERC, plots or exports on 10.0: the API has none, so save and
  run `kicad-cli` on the file ([checks.md](checks.md)).
- Not for unattended jobs on 10.0: a GUI KiCad is needed, on a virtual
  display with its first-run dialogs suppressed (the CI write-up in the
  sources). A headless API server is a nightly (11) feature; do not install
  a nightly on someone's machine without asking them.

## Set up

1. Run KiCad on a display of its own, not on the screen someone is using (a
   virtual X display works). Enable the API server in Preferences >
   Plugins, open the board.
2. Install `kicad-python` into the interpreter that runs the script
   (`pip install kicad-python`; module `kipy`). It is the one place a
   generator here needs something other than the standard library.
3. In the script: `kicad = KiCad()`, `kicad.check_version()`, `board =
   kicad.get_board()`, `kicad.ping()`. A request times out after 2 s by
   default (`timeout_ms`); raise it for large item lists, and raise
   `max_poll_seconds` (default 30) on `refill_zones` for a big board.
   `check_version()` passes on a KiCad older than the library was built for,
   so read the version tags in the docstrings.
4. Keep the board file in git. The live document and the file differ until
   `board.save()`; save before every `kicad-cli` check, and `board.revert()`
   to throw the session away.

## The loop

1. Read from KiCad, never from memory: `get_footprints`, `get_pads`,
   `get_nets`, `get_netclass_for_nets`, `get_tracks`, `get_vias`,
   `get_stackup`. Plan from these numbers.
2. Change in one commit per step: `begin_commit`, `create_items` /
   `update_items` / `remove_items`, `push_commit`. A commit groups its changes
   as one edit in KiCad's undo history (not tested here), so a person can
   step back through the agent's work; use `drop_commit` when a step fails
   halfway. Read changed items back from KiCad and compare the requested
   properties; a tool success flag does not establish the intended state.
3. After each part, group or net group: `refill_zones` (it blocks, and other
   calls return busy until it ends), `board.save()`, then `kicad-cli pcb drc
   --refill-zones` on a copy of the saved file in the output folder (never
   `--save-board` on the file the open session holds: KiCad's document and
   the file would disagree), then look at the window or at a per-layer plot
   ([checks.md](checks.md)). Fix before going on.
4. Use the screen tools to look and to do what the API cannot (opening the
   board, the teardrop tool, dialogs). Pictures are for judging; the numbers
   come from the API reads and the DRC report.

## Rules for the session

- One agent and one person at a time per KiCad instance. A person moving
  things while a script runs changes what the script just read: reread after
  any pause.
- Only the geometry the script computed reaches the board. The API cannot
  call the interactive router, so push and shove, length tuning and the
  differential-pair router are not available here either; compute pairs,
  meanders and fanouts as items
  ([../routing/scripted-routing.md](../routing/scripted-routing.md)).
- Do not use `run_action`: KiCad documents it as unstable, for API developers.
- Calls tagged for a later KiCad than the one running will error. Report the
  capability gap; before using a file-based path, reconcile/save the intended
  native state and coordinate the working copy. Never silently substitute
  stale disk state for the open board, or retry an unsupported call in a loop.
- A KiCad that stops answering (modal dialog, crash) loses the unsaved
  session. Save after every verified step.

## The headless API server (KiCad master, 11 nightlies)

KiCad master runs `kicad-cli api-server` with no GUI and edits schematics as
well as boards over the same IPC API. Before using it, or a fork built on it
(Backplane's):
- Its native files are newer than 10.0.x. A project it saves no longer opens
  in KiCad 10.0; export a copy with `kicad-cli project downgrade --target 10.0`.
  Never let it save into a shared repository whose people use 10.0.
- The SWIG `pcbnew` Python module is gone on master. Scripts built on it need
  porting to IPC or `kicad-cli` first.
- Headless refuses selection, view state, `RevertDocument`, `RunAction` and
  interactive moves. Name items by ID; to undo, drop the commit or close the
  document with `force`. ERC and DRC stay `kicad-cli` commands.
- Gaps a regression suite found on master in October 2026 (fixed only in
  that fork, if at all), so read back and save/reopen after every kind of
  edit:
  - a footprint update without its definition clears its pads, graphics and
    3D models;
  - closing all documents without `force` discarded unsaved changes;
  - updating a placed symbol detached it from its library symbol;
  - a sheet symbol created over IPC made the next save fail;
  - line endings set over IPC were lost on save;
  - the BOM "Grouped By Value" preset throws (in `kicad-cli` too).

Sources: [LLM-driven layout notes](../../../sources/routing/llm-driven-layout.md),
[KiCad 10 headless notes](../../../sources/routing/kicad-10-headless.md);
[live/saved-state evaluation](../../../sources/tools/agent-pcb-tools.md#tests-of-checkers-and-agents);
[Backplane's KiCad fork documents](../../../sources/tools/agent-pcb-tools.md#backplane).
