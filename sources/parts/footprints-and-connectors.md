# Footprints and connectors: sources

Behind [footprints](../../skills/pcb-design/parts/footprints.md) and [connectors](../../skills/pcb-design/parts/connectors.md). Read October 2026.

## Conventions and manufacturers

- **[KiCad Library Conventions](https://klc.kicad.org/)**, footprint rules F4 to F9. Primary for KiCad's own library. The datasheet comes first; pin 1 at top left;
  thermal vias share the pad's number; silkscreen 0.12 mm and clear of copper; courtyards 0.15 to 1.0 mm by part; paste about 65 % of an exposed pad.
- **TI, [SLUA271, QFN and SON attachment](https://www.ti.com/lit/an/slua271c/slua271c.pdf)**, Rev C, 2023. Primary. Pad lengths and gaps, vias 0.3 mm on a 1 mm pitch, 50 to 80 % paste in segments, and a keep-out beside pin 1 where some packages show metal.
- **Panasonic, [FT series catalog](https://industrial.panasonic.com/cdbs/www-data/pdf/RDE0000/ABA0000C1240.pdf)**, 2026. No wiring directly under its SMD aluminum electrolytics, because leaked electrolyte
  can short it. Where unavoidable, cover it well with resist. A ground pour under such parts is easy to miss: use a rule area.
- **CERN, [KiCad libraries](https://gitlab.com/ohwr/cern-kicad-libs)**, CERN-OHL-P-2.0. Symbols and footprints from its design office, as a database library that needs an SQLite ODBC driver. No 3D models.
- **IPC-7351** is a paid standard we did not read; it reaches the skill through KiCad and TI.
- **Altium, [Multi-board connectivity errors](https://resources.altium.com/p/top-3-multi-board-pcb-connectivity-errors)**. Missing pin-1 marks, reversible connectors, and flat-cable contacts on the wrong side.

## Mistakes people reported

- [SOT-23 with base and emitter swapped](https://forum.kicad.info/t/sot-23-pin-out-base-and-emitter-are-inverted/41831?page=3) on every board. Makers number three-pin packages differently.
- [KiCad's transistor symbols by pin order](https://www.reddit.com/r/KiCad/comments/1n6bhsg/default_sot323_footprint_only_ebc_option/). `Q_NPN_BEC` and its siblings give pins 1 to 3.
- [A generic symbol whose pins did not match the part](https://www.reddit.com/r/KiCad/comments/1rotq1f/claude_code_skill_for_full_kicad_design_reviews/), and doubts about long generated reviews.
- [0603 pads under a 0402 name](https://www.reddit.com/r/PrintedCircuitBoard/comments/m770fv/fab_house_says_i_have_0603_pads_as_opposed_to/). Measure in the Gerbers.
- [Wrong pitch, mirrored views, missing exposed pads](https://www.reddit.com/r/PrintedCircuitBoard/comments/y94v50/in_2022_what_do_you_think_are_the_biggest/).
- [A mirrored connector "fixed" twice](https://www.reddit.com/r/PrintedCircuitBoard/comments/gsmdd9/tell_me_your_terrible_pcb_manufacturing_stories/).
- [A bottom-view drawing laid out as top view](https://www.reddit.com/r/AskElectronics/comments/1ol5wrh/why_can_most_pcb_design_mistakes_be_fixed_with/).
- [USB pads torn off](https://www.reddit.com/r/PrintedCircuitBoard/comments/1mlyewk/review_request_broke_15_year_olds_first_pcb/). Prefer connectors anchored through the board.
- [No room for the plugged-in cable](https://www.reddit.com/r/PrintedCircuitBoard/comments/a89js7/what_did_you_learn_this_year/), by a designer of 20 years.
- [Printing the board 1:1 and placing real parts on it](https://www.reddit.com/r/electronics/comments/esyl1b/doing_verification_for_my_pcb_placement_this/), the check that catches many of these.
