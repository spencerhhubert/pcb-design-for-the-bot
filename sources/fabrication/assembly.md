# Assembly: sources

Behind [assembly](../../skills/pcb-design/fabrication/assembly.md) and [assembly process](../../skills/pcb-design/testing/assembly-process.md). Read October 2026.
Finish, coating and secondary processes are in [jlcpcb-process-notes.md](jlcpcb-process-notes.md); inspection and test in [the manufacturing sources](../testing/manufacturing.md).

## Assembler and tool documents

- JLCPCB, [assembly capabilities](https://jlcpcb.com/capabilities/pcb-assembly-capabilities) and [FAQ](https://jlcpcb.com/help/article/pcb-assembly-faqs). Primary. The Economic and Standard tables: board size, smallest package, pitch, quantity, inspection and fees.
- JLCPCB, [process edges and positioning holes](https://jlcpcb.com/help/article/specifications-for-adding-process-edges-and-positioning-holes) and
  [rails and fiducials](https://jlcpcb.com/help/article/how-to-add-edge-rails-fiducials-for-pcb-assembly-order). Primary. 5 mm rails, 2 mm tooling holes, 1 mm fiducials with twice the mask opening. The two pages give 3.85 and 3.35 mm from the edge.
- JLCPCB, [BOM and centroid from KiCad](https://jlcpcb.com/help/article/how-to-generate-the-bom-and-centroid-file-from-kicad) and [BOM requirements](https://jlcpcb.com/help/article/bill-of-materials-for-pcb-assembly). Primary. Column names, in mm; references are upper-cased.
- KiBot, [notes about the position file](https://kibot.readthedocs.io/en/v1.8.0/notes_position.html). KiCad mirrors bottom-side parts and JLCPCB does not. Rotations differ by footprint family and tape.
- Bouni, [kicad-jlcpcb-tools](https://github.com/Bouni/kicad-jlcpcb-tools). Exports, order codes and a rotation table for JLCPCB.
- [Konnect issue 667](https://github.com/mixelpixx/Konnect/issues/667). KiCad exports the footprint's anchor, JLCPCB expects the part's center; pin-1-anchored connectors land offset.
- Reliant Manufacturing, [PCA DFM guidelines](http://ohm.bu.edu/trac/edf/raw-attachment/wiki/DFM/PCA_Guide.pdf), hosted by Boston University. An assembler's own guide: one polarity direction, 90 degree angles, fiducials, transport edges, bow and twist. Some numbers date from the 2000s.
- Andrew Zonenberg, [checklist](https://github.com/azonenberg/pcb-checklist). Fiducials on both sides in an asymmetric pattern, segmented paste, balanced copper on small parts.

## Diode pin numbers differ between libraries

- EasyEDA, [component data for C109218](https://easyeda.com/api/products/C109218/components?version=6.4.19.5), the footprint JLCPCB places from, against
  Nexperia's [BAS316 datasheet](https://www.lcsc.com/datasheet/C109218.pdf), Table 2.
- EasyEDA calls the cathode pin 2; Nexperia and KiCad call it pin 1. On one of our boards such diodes passed a
  check of pad numbers and still showed reversed in the placement viewer; a 180 degree offset corrected them.
- Other diodes and LEDs in the same library number the cathode 1, so changing between two parts can bring the reversal back. Look at the viewer for every polarized part.

## Reflow limits on an Economic order

- JLCPCB, [assembly capabilities](https://jlcpcb.com/capabilities/pcb-assembly-capabilities): Economic 255 ±5 °C, with no published dwell time or number of passes.
- Panasonic, [recommended reflow](https://industrial.panasonic.com/cdbs/www-data/pdf/RDE0000/DME0000COL48.pdf) and [FT series](https://industrial.panasonic.com/cdbs/www-data/pdf/RDE0000/ABA0000C1240.pdf), 2026. Its ø4 to ø6.3 mm
  electrolytics allow 5 s above 250 °C, 30 s above 230 °C and 40 s above 217 °C, measured on the can.
- AOS, [AO3400A reliability report](https://www.aosmd.com/res/reliability_reports/AO3400A.pdf), and MDD, [laboratory page](https://www.microdiode.com/laboratory). 260 °C reflow qualification to J-STD-020. A line such as "250 °C, 10 seconds at terminals" is a different test.
- Taken: most common parts allow a 260 °C peak, but some small ones allow only seconds near it. With no published dwell, that stays an open question to check on the received boards.

## What people reported

- [Fun with KiCad and JLCPCB](https://www.reddit.com/r/KiCad/comments/1op4n4s/fun_with_kicad_and_jlcpcb/). Several ICs turned 90 or 180 degrees on most orders, and manual fixes lost after a BOM change.
- [Workflows for sending a design to assembly](https://www.reddit.com/r/KiCad/comments/1mlqvke/what_are_your_workflows_for_sending_your_finished/). Be suspicious if everything looks right the first time; use the confirmation option.
- [Placement viewer not aligned](https://www.reddit.com/r/KiCad/comments/12g3cnj/kicad_jlcpcb_component_placement_viewer_not/) and [placement badly out](https://www.reddit.com/r/PrintedCircuitBoard/comments/1k7gtay/why_was_my_component_placement_so_badly_out_of/). Origins that do not match.
- [Designing for JLCPCB](https://www.reddit.com/r/KiCad/comments/1vm4eck/designing_for_jlcpcb/). Stocked basic parts, one side, nothing you cannot rework by hand.
- [When things go wrong](https://www.reddit.com/r/electronics/comments/1sbbcdl/warning_jlcpcb_assembly_service_when_things_go/). A pad tied solidly into a pour gave a cold joint; overhanging connectors need preparing.
- [RK3566 board](https://www.reddit.com/r/embedded/comments/1wd30zr/my_first_ever_linux_based_board_rk3566_lessons/). Duplicate BOM lines left parts unfitted; 0201 parts too close together shorted.
- [25 % failure rate](https://www.reddit.com/r/AskElectronics/comments/1rss2ow/25_qc_failure_rate_on_our_last_pcba_order_looking/). Contaminated mask passed the assembler's inspection.
- [Four USB-C designs](https://www.reddit.com/r/PrintedCircuitBoard/comments/1wv1b18/layout_request_4x_usbc_designs_with_production/). Leave room to rework; IPC class 2 allows parts up to half off their pads.
- [Why is assembly so expensive?](https://www.reddit.com/r/PrintedCircuitBoard/comments/xxg5aj/why_is_assembly_so_expensive/). Setup dominates small runs, and two sides count as two boards.
