# Revising a board someone else designed

Read before changing any board that has an owner: the person who designed it
or now answers for its electronics. A revision fails differently from a new
design. Automated checks pass, but the owner rejects the result because it
breaks the board's own conventions or skips the plan they already had.

## Before changing anything

- **Find the owner and what they planned.** Read the board's commit history,
  its review threads and chat, the owner's open branches and forks, and any
  revision notes. Owners often say how a change should be done long before
  anyone does it. "Remove the jumpers" can mean "strap the pins through the
  resistors", not "tie them to the rail": the wording they used decides it.
- **Look for unmerged work.** A designer's branch can hold decisions the main
  branch lacks, such as parts marked DNP for end users. Fold them in or ask
  about them.
- **Ask the owner** about any change whose method is not already settled.
  Doing it fast and having it redone is slower than one message.
- **Keep the last ordered files.** The package the assembler built correctly
  (Gerbers, BOM, position file) is the reference every later comparison needs.

## Making the change

- **Match the board's conventions for every new piece:**
  - track widths for the net class
  - how straps are set
  - how pours, stitching and silkscreen are done
  - how the existing routing looks

  A reviewer reads every departure as a mistake, even when it works.
- **Strap through resistors.** When removing jumpers or configuration headers,
  keep one fitted resistor per strap (typically 10 kohm) to the chosen level.
  Never tie a pin that lands on a socket, connector or plug-in module straight
  to a rail. A misinserted module, a different module or a solder bridge then
  shorts the rail, and the strap cannot be changed later without cutting
  copper. See [../schematic/mcu-support.md](../schematic/mcu-support.md).
- **No opposite rails on neighboring hand-soldered pins.** Two neighboring
  socket or header pins should never carry different rails or a rail beside a
  live signal: one solder bridge is a dead short. If a strap must sit there,
  put it through a resistor.
- **Power feeds at full width.** New copper on a power path is at least as wide
  as the widest existing segment of that path, narrower only where a pad forces
  it.
- **Clean routing.** Each new track takes the short, direct path that
  existing ones take. No loops, detours or doubling back to reach a pad. DRC
  passes a looped track, and a reviewer still sees sloppy work. Look at every
  new and moved track at the zoom a person uses.
- **Removing parts from routed copper.** A pad can be where a run on a net
  that stays (a supply, say) passes on to parts that stay. Before deleting a
  part, find its pads where two or more tracks of a surviving net end, and
  join those tracks directly; otherwise the run breaks. Then delete every
  track and via of the nets that die with the part, and trim the dead ends
  left on surviving nets from DRC's `track_dangling` and `via_dangling` items,
  round after round until there are none. A script that decides connectivity
  itself must test copper extents (half the track width, the via radius),
  not end points: a track end can stop just outside a pad and still overlap
  it. Remove the labels, silkscreen boxes and keepouts that belonged to the
  removed parts. Done means DRC against the board before shows no new
  violations, no unconnected items and parity unchanged, and every track
  removed from a surviving net lies where the removed parts were.
- **Delete what you remove, including unfitted alternatives.** A pair of strap
  footprints, one fitted and one DNP, is how other people's orders end up with
  both placed. A BOM tool that ignores DNP, or a hand-edited BOM, then puts a
  pull-up and a pull-down on the same pin and leaves it at half the rail. Keep a
  DNP footprint only if the board's own BOM process is the only way it gets
  built, and mark it on the silkscreen.
- **Updating the board from the schematic is an edit of everything.** It can
  drop placement offsets and "exclude from position files" on parts nobody meant
  to touch ([../fabrication/assembly.md](../fabrication/assembly.md#keep-the-corrections-where-they-survive)).
- Clean the text too: notes, Description and Datasheet fields, sheet titles and
  orphan sheets that describe the old circuit.

## Prove what changed, and what did not

| Change | Must be identical to the version before |
|---|---|
| Part swap, same footprint | Gerbers and netlist apart from dates; one BOM line differs |
| Layout only | Netlist; copper of every net not named in the change |
| Circuit change | Netlist outside the changed nets; footprint attributes of every other part |

Do it by script on the exported files, then look at the rendered diff of each
copper layer. DRC on both versions: no new items.

## Before asking for review or ordering

- **Renders with every part, as built**
  ([../rendering/review.md](../rendering/review.md)): hand-fitted modules shown,
  every placed connector with a body. Install the 3D model libraries the project
  uses (the fab's or EasyEDA models for parts from the fab's library) before
  rendering. A reviewer reads a missing body as "not placed" and spends the
  review on it. Check that every BOM line has a body in the render, and say what
  the render cannot show.
- **Name the revision.** Every copper that is ordered gets its own revision
  label, on the silkscreen and in the title blocks. Any change after an order
  bumps it, even a small one: two different boards must never carry the same
  name. Three numbers work: the first for a new design, the second for the same
  outside built differently, the third for a fix.
- **The owner reviews the diff before the order.** ERC, DRC, schematic
  parity, netlist diffs and other agents' reviews are not that review. They
  prove the change is what you meant, not that it is what the owner would
  build. If the person ordering wants to go ahead before the owner has
  looked, say so plainly. Also say whether the change skips a small first run
  ([gotchas.md](gotchas.md), Outputs and ordering). Then follow their
  decision.
- **Tell the owner what was ordered:** which commit, how many, and when. Their
  next revision then starts from it and gets a new name.

## After the owner's review

Sort each finding into "needed for the ordered boards to work" or "cleanup for
the next revision". Check the ordered files, not the branch, which may have
moved since. Most findings on a careful revision are cleanup, but the check is
what tells you.

Sources: [revision lessons](../../../sources/review/revision-lessons.md);
our own boards, 2026.
