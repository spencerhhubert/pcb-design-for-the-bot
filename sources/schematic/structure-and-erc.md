# Schematic structure and ERC: sources

Behind [structure](../../skills/pcb-design/schematic/structure.md) and [ERC](../../skills/pcb-design/schematic/erc.md). Read October 2026.

## KiCad documentation

- [Schematic Editor manual, 10.0](https://docs.kicad.org/10.0/en/eeschema/eeschema.html). Primary. Every power input pin needs a power output pin on its net.
  PWR_FLAG marks where power enters, once per net. Hidden power pins connect by name.
- [Command-line manual, 10.0](https://docs.kicad.org/10.0/en/cli/cli.html). Primary. `sch erc` with severities, JSON and `--exit-code-violations`; schematic PDF and netlist export.
- [10.0.0 release announcement](https://www.kicad.org/blog/2026/03/Version-10.0.0-Released/). Primary. Variants, jumpers, pin and gate swap.
- KiCad forum, [Input power pin not driven](https://forum.kicad.info/t/erc-error-input-power-pin-not-driven-by-output-power-pins-3v3-and-gnd/39364). Why a rail from a connector needs a flag.
- r/KiCad, [the new pin-to-pad mapping](https://www.reddit.com/r/KiCad/comments/1v1gzyk/can_someone_explain_the_new_pintopad_mapping_and/). It arrives with KiCad 11; 10 still maps pin numbers straight to pad numbers. Users report bad batches from mismatches.

## Review conventions

- r/PrintedCircuitBoard wiki: [schematic review tips](https://www.reddit.com/r/PrintedCircuitBoard/wiki/schematic_review_tips) and [index](https://www.reddit.com/r/PrintedCircuitBoard/wiki/index),
  and the post [Before you request a review](https://www.reddit.com/r/PrintedCircuitBoard/comments/1jwjhpe/before_you_request_a_review_please_fix_these/).
  The busiest public review venue. The author does not allow its text to be copied, so read it there. The
  skill states common engineering practice in its own words: readable flow, capacitors beside their parts, real E-series values, no floating inputs, pull-ups on open drains, gate pull-downs, complete title blocks.
- [Biggest schematic mistakes by newcomers](https://www.reddit.com/r/PrintedCircuitBoard/comments/y2e6so/in_2022_what_do_you_think_are_the_biggest/), 2022.
  Symbols in pin-number order, too many or too few labels, swapped TX/RX and MOSI/MISO, mixed 3.3 and 5 V logic. One designer finds pin-type ERC not worth its burden.
- [What reviewers hate seeing](https://www.reddit.com/r/PrintedCircuitBoard/comments/1jbkfnq/hey_reviewers_what_do_you_hate_seeing_in/), 2025. Boxes and labels that hide the circuit, no description, DRC run without the fab's limits.
- [What did you learn this year?](https://www.reddit.com/r/PrintedCircuitBoard/comments/a89js7/what_did_you_learn_this_year/), 2018. Always recheck footprints. Reuse proven sub-schematics with their footprints assigned.
