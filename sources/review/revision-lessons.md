# Revising an existing board: what we learned

Behind [revising a board](../../skills/pcb-design/review/revising.md) and [reviewing renders](../../skills/pcb-design/rendering/review.md).
First-hand, from one two-layer controller board that an agent revised in 2026: a single case, not a study.

The revision passed netlist comparison, DRC, schematic parity, a Gerber comparison and several agent
reviews, and was ordered before the board's designer had looked at it. The boards worked. The
designer's later review still found:

- **Strap pins tied straight to a rail.** An earlier review had asked for the jumpers to go and the
  resistors to stay. Hard ties work, but a solder bridge there now shorts a rail.
- **Supply tracks thinner than the rest of the board's style.** Enough for the load, and not what the designer would have drawn.
- **A track that wandered before reaching its pad.** DRC does not mind; a reviewer does.
- **Unfitted alternatives left in.** A pull-up marked "do not populate" sat beside a fitted pull-down. Someone
  else's order from the same files got both, which left the pin at half the rail.
- **Renders without part models.** Resistors showed as bare pads and were read as missing.
- **A revision name used twice.** The corrected design was about to carry the name already printed on the ordered boards.

What we took from it: get the owner's review before ordering, read their earlier requests, match the
board's own conventions, remove unused alternatives, render with models, and rename after every order.
