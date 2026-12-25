# Review checklists and gotchas: sources

Behind [the review process](../../skills/pcb-design/review/process.md), [checklist](../../skills/pcb-design/review/checklist.md) and [gotchas](../../skills/pcb-design/review/gotchas.md).
Read October 2026. Most items are explained in the notes for schematic, parts, layout, fabrication and bring-up.

## Checklists

- **Andrew Zonenberg, [pcb-checklist](https://github.com/azonenberg/pcb-checklist)**. A working designer's sign-off list, built from their own mistakes. The main influence on the skill's checklist: schematic
  first, then layout, then the exported files, with exceptions signed off. See also [henrikh/pcb-checklist](https://github.com/henrikh/pcb-checklist), which we did not draw on.
- **r/PrintedCircuitBoard, [wiki](https://www.reddit.com/r/PrintedCircuitBoard/wiki/index), [PCB review tips](https://www.reddit.com/r/PrintedCircuitBoard/wiki/pcb_review_tips) and [posting rules](https://www.reddit.com/r/PrintedCircuitBoard/comments/zj6ac8/please_read_before_posting_especially_if_using_a/)**. The author
  does not allow the text to be copied, so read it there. In the skill's words: review before ordering and in proportion to the cost; readable pictures, one copper layer each; mark polarity where it shows after assembly.

## Failures people reported

Forum threads, used for what goes wrong and not for how often.

| Thread | What went wrong |
|---|---|
| [USB ESD array](https://www.reddit.com/r/PrintedCircuitBoard/comments/1mlyewk/) | Shorted 5 V; inductor saturation; torn USB shell |
| [RC ESP32 controller](https://www.reddit.com/r/PrintedCircuitBoard/comments/1nahpte/) | TVS backward; connectors easily mixed up |
| [ESP32 servo board](https://www.reddit.com/r/PrintedCircuitBoard/comments/1jardzp/) | Too much VBUS capacitance; no room for a latch |
| [First ESP32 dev board](https://www.reddit.com/r/PrintedCircuitBoard/comments/1n9sium/) | DRC errors ignored; board under the antenna; no mounting holes |
| [First ESP32 module](https://www.reddit.com/r/PrintedCircuitBoard/comments/1oox71b/) | No flyback diodes; LED resistor values |
| [Relay controller](https://www.reddit.com/r/PrintedCircuitBoard/comments/1rkewbw/) | Outputs on during a boot loop |
| [Will my design work?](https://www.reddit.com/r/PrintedCircuitBoard/comments/1nkz43a/) | Exposed pad not grounded; ground islands |
| [ESP32-S3 cold boot](https://www.reddit.com/r/AskElectronics/comments/1t4brjt/) | Floating GPIO0; 1000 µF on VBUS |
| [My very first PCB](https://www.reddit.com/r/AskElectronics/comments/1k7kvjd/) | No test points or mounting holes; standoffs shorting planes |
| [Wrong component picked](https://www.reddit.com/r/AskElectronics/comments/1c25x4c/) | Fixed for adjustable regulator; 6.3 V capacitors on 15 V |
| [Assembly gone wrong](https://www.reddit.com/r/electronics/comments/1sbbcdl/) | Special-order parts; overhanging connector |
| [Inner layers missing](https://www.reddit.com/r/PrintedCircuitBoard/comments/1ld6zza/) | A fab error that a netlist test catches |
| [Manufacturing stories](https://www.reddit.com/r/PrintedCircuitBoard/comments/gsmdd9/) | Missing layers, mirrored boards, changed pinouts |
| [Bad manufacturers](https://www.reddit.com/r/PrintedCircuitBoard/comments/1p70f75/) | 100 boards with one wrong value |
| [Owning up to mistakes](https://www.reddit.com/r/PrintedCircuitBoard/comments/j1iatg/) | Mostly footprints and pin mapping |
| [One patch wire](https://www.reddit.com/r/AskElectronics/comments/1ol5wrh/) | Mirrored footprints; we only see the boards that could be fixed |
| [RK3566 board](https://www.reddit.com/r/embedded/comments/1wd30zr/) | TX/RX; duplicate BOM lines; 0201 spacing |
| [Schematic](https://www.reddit.com/r/PrintedCircuitBoard/comments/y2e6so/) and [layout](https://www.reddit.com/r/PrintedCircuitBoard/comments/y94v50/) mistakes, [reviewers' complaints](https://www.reddit.com/r/PrintedCircuitBoard/comments/1jbkfnq/) | The common ones, voted on |
| [Spun my board 3 times](https://www.reddit.com/r/PrintedCircuitBoard/comments/1uwrr8s/) | Misread pinout; how many spins companies expect |
| [ESP32 burned at plug-in](https://www.reddit.com/r/AskElectronics/comments/1p8k2i1/) | Hot plug, cheap converter |
| [Not an AD8630](https://www.reddit.com/r/AskElectronics/comments/1vxn099/) | Remarked parts |

## Where reviewers disagree

- **Net labels or wires:** some want wires everywhere. The skill asks for wires within a block and labels between blocks.
- **Two or four layers:** many reviewers now decline two-layer boards with wandering power; others still build simple ones.
- **Acid traps:** obsolete to some, avoided by others. Avoiding them is harmless.
- **ESD parts on hobby boards:** contested; the skill adds cheap ones at connectors.
- **Vias in pads:** fine in thermal pads and as connector anchors, harmful under small parts unless filled.
