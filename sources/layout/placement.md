# Placement: sources

Behind [placement](../../skills/pcb-design/layout/placement.md). Read October 2026. Hubing, Armstrong and Ott are introduced in [grounding.md](grounding.md).

- **Todd Hubing** ([LearnEMC](https://learnemc.com/pcb-layout), [other guidelines](https://learnemc.com/other-good-emc-design-guidelines)). Connectors on one edge or
  corner. Parts that talk off the board within 2 cm of their connector, others at least 2 cm away. Clock drivers
  beside their oscillators. Placing circuits by type instead of by connector is on the list of worst rules.
- **Keith Armstrong** ([part 5](https://www.nutwooduk.co.uk/archive/keitharmstrong/design_techniques5.html)). Decide filters and shields before layout. Keep an interface strip along one edge.
  Put the noisiest and most sensitive parts in the middle of their areas.
- **Henry Ott** ([mixed-signal boards](https://hott.shielddigitaldesign.com/techtips/split-gnd-plane.html)). Analog and digital areas, with the converter on the line between them.
- **TDK, Guide to flex cracking in multilayer ceramic capacitors** ([copy](http://file.elecfans.com/web1/M00/20/AC/ooYBAFmkxC-AXrJkAAcqOpaUG30653.pdf)). Keep MLCCs away from
  break lines and screws, and parallel to the break line. A blog claimed the opposite direction; the manufacturer and the physics agree with each other.
- **CALCE, [Ceramic capacitor failure mechanisms](https://www.ieca-inc.com/images/Ceramic_capacitor_Failure_Mechanisms.pdf)**. University of Maryland slides: avoid edges and
  holes, and rout panels apart rather than snapping them.

The 3 to 5 mm edge distance, the order of work, and the assembly habits (one side, common orientation, courtyards, washer clearances) are common practice, not one authority's rule.
