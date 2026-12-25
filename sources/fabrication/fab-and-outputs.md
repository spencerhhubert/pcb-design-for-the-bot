# Fab capabilities and outputs: sources

Behind [capabilities](../../skills/pcb-design/fabrication/capabilities.md) and [outputs](../../skills/pcb-design/fabrication/outputs.md). Read October 2026. Capability numbers change; confirm on the live page.

## Fabs

- **JLCPCB, [PCB capabilities](https://jlcpcb.com/capabilities/pcb-capabilities)**. Primary. Track and space by layer count and copper, drills and rings, mask web, silkscreen, edge clearances, castellated holes, via filling, finishes and tolerances. The values taken are in the skill.
- **PCBWay, [capabilities](https://www.pcbway.com/capabilities.html)**. Primary. The same for that fab; flying probe and AOI included.
- **JLCPCB, [Gerber and drill files from KiCad 8](https://jlcpcb.com/help/article/how-to-generate-gerber-and-drill-files-in-kicad-8)**. Primary. Layers, extensions, drill format, and a check in a separate viewer.
- **KiCad, [command-line manual, 10.0](https://docs.kicad.org/10.0/en/cli/cli.html)**. Primary. Options for DRC, Gerbers, drills, positions (inches unless told otherwise), BOM, IPC-D-356, ODB++ and IPC-2581.
- **JLCPCB order numbers:** a [GitHub issue](https://github.com/pyroesp/PlayStation-1-Reset-Mod/issues/8) shows the `JLCJLCJLCJLC` placeholder. Check the order page for the current terms.

## Finishes

- Reliant Manufacturing, [PCA DFM guidelines](http://ohm.bu.edu/trac/edf/raw-attachment/wiki/DFM/PCA_Guide.pdf). Comparison table: HASL is uneven, ENIG suits fine pitch, hard gold suits contacts, OSP has a short shelf life.
- r/PrintedCircuitBoard, [Immersion silver or ENIG](https://www.reddit.com/r/PrintedCircuitBoard/comments/mjl93y/immersion_silver_or_enig/). ENIG's nickel adds loss at very high frequency.
- JLCPCB, [Card edge connectors](https://jlcpcb.com/blog/pcb-card-edge-connectors-design-gold-fingers-manufacturing). Fab blog. 30 to 50 microinches of hard gold for repeated mating; treat cycle counts as indicative.

## Reviewing the files

- [What do you use to view Gerbers?](https://www.reddit.com/r/PrintedCircuitBoard/comments/1adlly9/in_2024_what_do_you_use_to_view_gerber_files/). Look layer by layer, in a viewer that did not come from the tool that wrote the files: shared code hides shared bugs.
- [Inner layers missing](https://www.reddit.com/r/PrintedCircuitBoard/comments/1ld6zza/vendor_didnt_add_inner_layers_boards_bricked/). Correct files, wrong boards. Send an IPC-D-356 netlist and put a layer ladder in copper.
- [Manufacturing stories](https://www.reddit.com/r/PrintedCircuitBoard/comments/gsmdd9/tell_me_your_terrible_pcb_manufacturing_stories/). Four of six layers exported, inverted negative planes, mask slivers removed by the fab. Pay for electrical test.
- [How a bad manufacturer can go wrong](https://www.reddit.com/r/PrintedCircuitBoard/comments/1p70f75/in_what_ways_can_a_bad_manufacturer_screw_up_my/). Prototype, then 20 to 50, then volume.
- [Quality checklist](https://www.reddit.com/r/PrintedCircuitBoard/comments/1bhw2hs/pcb_quality_checklist/). IPC class 2 is the default; class 3 is for people who know they need it.
- Felix Jen, [Analysis of a JLCPCB test run](https://fjlaboratories.com/blog/jlc-analysis), 2025. Outline defects up to 1 mm; the author discloses a coupon from the fab.

## Our own check: crowded silkscreen

One two-layer KiCad 10 board, measured on the board file and its Gerbers, October 2026.

- With the project's silk clearance at 0, DRC reported only overlaps. Growing each text by the fab's 0.15 mm found 15 labels too close to other silk; moves of 0.02 to 0.3 mm cleared them.
- KiCad's stroke font at 0.8 mm height and 0.15 mm stroke leaves 0.11 to 0.14 mm between letters, less than the fab's 0.15 mm.
- The finish in the board's stackup goes into the `.gbrjob` file, where it can contradict the finish you order.
