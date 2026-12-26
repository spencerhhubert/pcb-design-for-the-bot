# AGENTS.md

**Designing a board?** Read [skills/pcb-design/SKILL.md](skills/pcb-design/SKILL.md) and work from there. The rest of
this file is for changing this repository.

## Layout

- `skills/pcb-design/`: the skill, one folder per step of the work, each with an `index.md`.
  - `scripts/`: the programs. `boardgen/` writes, routes, checks and packages a board; the rest are for rendering,
    working on another computer (`remote.sh`) and the Specctra round trip.
- `examples/usb-c-3v3/`: a small board made with boardgen. It is also the test.
- `examples/simulation/`: two circuits in ngspice, run by `boardgen/spice.py`.
- `examples/crab/`: the board on the README's cover. Also needs `shapely`.
- `sources/`: the notes behind the advice. Designing a board does not need them.
- `docs/coverage.md`: what the skill covers and what it does not yet.
- `.claude-plugin/`: lets Claude Code install the repository as a plugin.

## Rules

- **Everything here is for strangers.** No names of people you work with, companies, products, computers, private
  repositories, orders or prices paid. A lesson from a real board is written as the general rule it teaches.
- **One topic has one home.** `layout/` holds the physics; other folders link to it.
- **Guidance is short and exact:** what to do, the number, the conditions it holds under. Each file ends in a
  `Sources:` line. Add the source's own notes (title, author, link, what was taken) to `sources/` in the same commit.
  Put it in your own words.
- **Say how you know.** Keep "measured", "from a datasheet", "one designer's report" and "not tested" apart.
- **A check script is proven on a board with the fault in it.** One that never fires is worse than none.
- Python: snake_case variables, camelCase functions, capitals for constants. American spelling.

## Before committing

With KiCad 10 and the packages in the README, from the repository's root:

```bash
export PYTHONPATH=skills/pcb-design/scripts
python3 examples/usb-c-3v3/build.py
python3 -m boardgen.checks examples/usb-c-3v3 usb-c-3v3 erc drc plot
python3 -m boardgen.verify examples/usb-c-3v3 usb-c-3v3
python3 -m boardgen.jlc_measure examples/usb-c-3v3 usb-c-3v3
python3 -m boardgen.fab examples/usb-c-3v3 usb-c-3v3
python3 examples/simulation/hot_plug.py && python3 examples/simulation/brake_clamp.py    # needs ngspice
python3 docs/check_links.py
```

Run the same for `examples/crab crab` after a change to boardgen, `jlc_measure` with `--write`: it saves the placements
that boardgen does not know yet in the project.

DRC reports two `silk_edge_clearance` warnings, where the USB receptacle's outline crosses the board's edge. Everything
else is clean. Commit the KiCad files `build.py` writes; `exports/` is ignored.
