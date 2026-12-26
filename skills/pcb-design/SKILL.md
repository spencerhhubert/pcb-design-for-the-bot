---
name: pcb-design
description: Design PCBs in KiCad 10 by script (headless, or driving a live KiCad) - schematics, parts and footprints, placement, grounding and power, routing, circuit simulation, fabrication and assembly outputs, design review, bring-up, PCBA test planning and evidence review, and STEP export for mechanical CAD. Use for a KiCad board, schematic, footprint, PCB review, assembly order preparation, or controller-board testing.
---

# PCB design

Boards are native KiCad 10 files written as text, checked and exported with
`kicad-cli`, and reviewed against what experienced designers know goes wrong.

Start with [kicad/setup.md](kicad/setup.md): the tools, headless or through a
live KiCad ([kicad/live-api.md](kicad/live-api.md)). For a new board, use
[kicad/boardgen.md](kicad/boardgen.md): Python that writes the schematic, the
board and the order files from one script, with an example to copy.

Before drawing anything, ask the person for what only they know: what the
board must do, its size and mounting, connectors, supply, where it will be
made and how many. Write down what you assumed for the rest.

## Order of work

Changing a board that someone else designed or answers for? Read
[review/revising.md](review/revising.md) before touching it.

Read each folder's `index.md` when you reach that step, then the files the
board needs.

1. **Requirements and constraints**: outline, mounting, connectors and
   their positions, enclosure, power source, voltages, certification needs
   ([layout/placement.md](layout/placement.md),
   [kicad/mechanical.md](kicad/mechanical.md),
   [layout/high-voltage.md](layout/high-voltage.md) if mains is anywhere
   near).
2. **Datasheets, then schematic**: fetch the datasheet of every chip and write
   its quirk list before drawing it ([parts/datasheets.md](parts/datasheets.md)).
   Then [schematic/](schematic/index.md): structure, MCU support
   and strap pins, signals, protection, USB, ERC.
   Then simulate the few blocks whose behavior depends on time or feedback
   ([simulation/](simulation/index.md)): the power input, clamps, cutoffs.
3. **Parts and footprints** ([parts/](parts/index.md)): parts that more than one
   maker and shop has, passives, footprints and pin mapping, connectors, and
   the cables that plug in: [bought finished](parts/easy-wires.md) when they can be,
   [made to a drawing](parts/wire-harnesses.md) when not. Price the board as soon as there
   is a parts list, and again after each change
   ([fabrication/ordering.md](fabrication/ordering.md)): no upload or account needed.
4. **Stackup, placement, grounding and power** ([layout/](layout/index.md)):
   the physics. Most of a board's quality is decided here.
5. **Routing** ([routing/](routing/workflow.md)): route order, scripted
   routing, technique, pairs, power, pours, KiCad syntax.
6. **Checks and review** ([kicad/checks.md](kicad/checks.md), renders in [rendering/](rendering/index.md),
   [review/](review/index.md)): the tools, then the checklist and gotchas.
   Use [testing/](testing/index.md) to turn the review into an evidence-based
   pre-order and physical-test plan, including measurement pitfalls.
7. **Fabrication and assembly** ([fabrication/](fabrication/index.md)):
   which house, capabilities, outputs, assembly files, the pre-order look at the Gerbers. Uploading and
   checking the placement preview takes a signed-in browser you can control:
   ask for one early ([fabrication/ordering.md](fabrication/ordering.md)).
8. **Bring-up** ([bring-up/](bring-up/index.md)): what rev A needs, and
   first power-on. Continue with [testing/](testing/index.md) for functional
   characterization, fault diagnosis and acceptance evidence.

File syntax: [kicad/files.md](kicad/files.md). The source notes behind every
folder are in the repository's `sources/`; designing does not need them.

## Never forget

1. Read every chip's datasheet before drawing it, and list what it asks for
   beyond a generic circuit. Then check every footprint, and every symbol pin to pad mapping, against the
   exact part's datasheet. Three-pin transistors and regulators, and
   bottom-view drawings, are where boards die.
2. Placement and stackup set routing quality. Fix a tangled placement before
   drawing tracks.
3. Every signal runs over an unbroken reference plane on the next layer.
   Never cross a slot, split or merged via clearance. One ground net, one
   solid plane; separate circuits by placement, not by cutting the plane.
4. Edge rate, not clock rate, decides how careful to be: bandwidth is about
   0.35 / rise time, so a 2 ns GPIO edge carries 175 MHz.
5. Use 4 layers for anything with a radio, a switching regulator and an MCU,
   with ground on layer 2.
6. Switching regulators: copy the datasheet layout. Input cap at the pins on
   the same layer, no vias in the hot loop, minimal switch-node copper,
   feedback taken from the output cap away from the inductor.
7. Decoupling is about mounting inductance: smallest package, a via at each
   pad, on the side nearest the plane.
8. Connectors on one edge, keyed, from a common family whose cables are sold finished
   or pre-crimped. Print `+`, `-`, the voltage, pin 1 and each pin's function beside them. Follow the interface's
   [protection topology](schematic/protection.md#esd-on-connectors), with short
   TVS discharge paths. A module antenna at the board edge with no copper
   under it on any layer.
9. Every strap, reset and enable pin has a defined level at reset. Check
   every TX/RX, SWDIO/SWCLK and D+/D- pin by pin on both datasheets.
10. Rate parts for the worst transient, not the nominal voltage. A
    cable-fed input needs an electrolytic or polymer cap: ceramics alone ring
    to about twice the supply on plug-in. Size MLCCs after DC-bias loss.
    USB is the exception: at most 10 uF on VBUS.
11. Route every net deliberately by script: critical nets first, locked, then
    the rest as octolinear, parallel, evenly spaced buses with the fanouts
    planned and no detours. Do not hand the board to an autorouter; it is only
    a throwaway probe. (boardgen's `route()` finds a path for one net you
    name, in the order and with the width and layers you give; look at each.) Place one part or small group at a time, and move parts after
    routing when it helps. Only KiCad DRC on the refilled, saved board
    counts, plus check scripts you wrote; never a router's own report.
12. Mains spacing comes from the product standard. A board is never
    "certified"; only a finished product is.
13. Nothing is ordered, paid for or sent to a fab without the person's yes.
    Before ordering: position file in mm, Gerbers looked at one layer at a
    time in an independent viewer, an IPC-D-356 netlist, a small first run.
14. Rev A gets test points on every rail, a UART console, a debug header and
    links that isolate each rail. Every GPIO and control pin reaches something a wire can be soldered
    to, so a mistake can be saved. What the simulation cannot settle gets both circuits and a jumper
    ([bring-up/design-for-bring-up.md](bring-up/design-for-bring-up.md)). First power from a current-limited supply.
15. A revision of someone else's board follows their stated plan and their
    conventions, and they review the diff before it is ordered. Checks and
    agent reviews are not that review. Straps go through resistors, removed
    options are deleted rather than left DNP, and every ordered copper gets
    its own revision name ([review/revising.md](review/revising.md)).

## Maybe applicable

Tips that are not rules here, by source, for when they fit the
board or product (wall power, batteries, radios, firmware, molded
enclosures): [maybe-applicable.md](maybe-applicable.md).

## Outputs

Keep generators, native sources, libraries and specifications in git.
Renders, reports, Gerbers, STEP files and archives go in the project's
ignored output folder or artifact storage.
