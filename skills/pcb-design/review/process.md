# Running a design review

How to review a board as an agent: when, what to gather, and the methods that
find real errors. Read before any review. The items to check are in
[checklist.md](checklist.md); the traps people fall into most are in
[gotchas.md](gotchas.md).

## When

- **Schematic review before layout.** The cheapest moment to change
  anything.
- **Layout review before generating outputs**, **output review before
  ordering**, **BOM and placement review before paying for assembly.**
- Reviews happen before the order. After the order, it is bring-up.
- Higher cost or risk (assembled boards, expensive parts, large quantities)
  justifies more review time before ordering. A cheap bare prototype
  justifies ordering once the checklist is clean: perfection is for rev C.

## Gather first

- The requirements: input voltages and their worst cases, currents, the
  environment, the enclosure and its connectors, what the board must not do
  (draw more than 500 mA from USB, exceed a height).
- Schematic PDF ([../schematic/structure.md](../schematic/structure.md)),
  top and bottom renders, per-layer views or the Gerbers, the BOM with MPNs.
- The datasheet of every IC, regulator, transistor and connector, and the
  vendor's reference design or dev-kit schematic for each major chip.

## Methods that find errors

1. **Pin by pin, per IC.** Open the datasheet's pin table beside the
   schematic and account for every pin: connected as the datasheet says,
   supply on the right rail, decoupling present, pull or strap level correct,
   NC and exposed pad handled. An agent can pull the pin table out of the PDF by
   script and compare it with the exported netlist; do sockets for plug-in
   modules the same way, against the module's drawing.
2. **Diff against the reference design.** Every component the vendor's
   design has and yours lacks needs a reason.
3. **Net by net with a highlighter.** Professionals print the schematic and
   mark each connection as they verify it against the layout or the
   datasheets; an agent can do the same with the exported netlist, ticking
   off every net.
4. **Power tree table.** For each rail: source, voltage, worst-case load
   against regulator rating, dissipation, feedback divider result with the
   datasheet's Vref, capacitor effective values after DC bias, enable source.
5. **Interface table.** For each connector pin: signal, direction, voltage
   level, protection, and the mating part's pin it meets.
6. **Level table.** For every link between two chips, modules or boards: the
   driver's worst high and low, every pull and series resistor on the way, and
   what is left at the receiver against its limits; for each MOSFET, the gate
   voltage on, off and during boot. **A clean pin audit is not a value audit:**
   one board with no wrong pin at all still had a gate that never turned on, a
   connector over its current rating, no path for braking energy and a leaking
   input. All of them were found on paper by this table and the host's
   schematic.
7. **BOM line by line.** MPN suffix matches the intended variant and package,
   the footprint matches that package, values and ratings match the
   schematic, stock and lifecycle are fine, DNP parts are marked.
8. **Footprints against datasheets** for every part not proven on a previous
   board ([../parts/footprints.md](../parts/footprints.md)).
9. **Mechanical in 3D**: export STEP and check outline, holes, connector
   positions, heights and mating clearance against the enclosure.
10. **Tools, then judgment.** ERC, DRC and parity must be clean
   ([../kicad/checks.md](../kicad/checks.md)); the analysis toolkit's power tree,
   divider and pull-up checks and the fab's DFM check are useful leads. A
   parser report is not proof: confirm findings against the datasheets.
11. **Fresh eyes.** Designers stop seeing their own mistakes. Have a second
    reviewer (another session without the design history) review the
    schematic and the layout against this checklist. Give it the design files
    and the datasheets, not your notes or conclusions: a reviewer told what you
    think tends to confirm it. For an expensive board use two with different
    briefs (circuit values, and layout and production files), then merge their
    lists and check each finding yourself.

## Findings

- **Every finding ends in one of three ways:** fixed, kept with a written
  reason, or a named bench check with its pass limit. Keep the list with the
  board. An open finding blocks the order.
- After fixing, prove the fix changed nothing else
  ([revising.md](revising.md#prove-what-changed-and-what-did-not)), and review
  the changed places again with fresh eyes.
- Rank findings by consequence and the requirement they violate. Shorts,
  wrong pinouts and rails can be severe; thermal, noise and EMI findings can
  also break required operation or exceed ratings. Do not defer a finding
  solely because of its category. Resolve specified-limit violations before
  normal release. If a prototype is ordered to investigate an uncertainty,
  document its bounded experiment, unresolved disposition and use limits;
  that disposition is not a pass. Use the
  [evidence record](../testing/evidence-and-release.md).
- For anything left as is, write the reason on the schematic or in the
  review notes. An unexplained exception looks like a missed error to the
  next reviewer.
- Do not trust generated values without a source: a first board shipped
  with 1000 uF on USB VBUS because an AI assistant suggested it. Every value
  needs a datasheet, calculation or reference design behind it.

Sources: [review notes](../../../sources/review/checklists-and-threads.md);
our own boards, 2026 (level table, blind reviewers)
