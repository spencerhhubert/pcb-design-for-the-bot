# Assembly process compatibility

Use before release alongside [manufacturing checks](manufacturing.md) and
[assembly preparation](../fabrication/assembly.md). Record the actual service,
process options and supplier acceptance with the order revision.

## Match parts to the selected process

Check every exact selected MPN/package against the chosen assembly route:
placement sides, supported packages/pitches, board/panel handling and thermal
process. Reconfirm current order eligibility; do not infer it from a generic
service name or promotional post. [X06]

Compare component reflow qualification with the assembler's agreed profile,
including peak, time-temperature limits and permitted cycles where specified.
Operating/storage temperature ratings do not establish soldering qualification.
Resolve incompatible parts before release. JLCPCB's table read 2026-10-21 lists
Economic at 255 ±5 °C, not adjustable, and Standard at 240 ±5 °C. These values
are not a complete measured profile or qualification of an actual package;
confirm the selected order's process. Do not copy a generic social-media
reflow curve into the production specification. [X02]

Time limits are where a part and a peak-only table part ways. Panasonic's
SMD electrolytics (condition 5, ø4 to ø6.3) allow a 260 °C peak but at most
5 s above 250 °C, 30 s above 230 °C and 40 s above 217 °C on the can top;
small tactile switches allow a few seconds at 260 °C. Where the assembler
publishes no dwell, record the gap and check those parts after assembly.
A datasheet's "250 °C/10 seconds at terminals" is a terminal-heat test, not
a reflow rating: look for the maker's J-STD-020 qualification instead.
([reflow notes](../../../sources/fabrication/assembly.md#reflow-limits-on-an-economic-order))

For centroid, orientation and production placement approval, follow
[manufacturing checks](manufacturing.md), M01/M07/M15. A footprint origin on
pad 1 warrants checking its exported centroid, including custom/asymmetric
footprints. [X01] For cables, heatsinks and hardware requiring manual processing,
provide [secondary assembly instructions](../fabrication/assembly.md#secondary-assembly-instructions). [X15]

## Control paste used for local assembly or rework

Record paste identity/lot, expiry and exposure history. Follow that product’s
storage and working-life limits; let refrigerated paste equilibrate while
sealed before opening. Keep stencil-used paste separate from fresh paste,
and use the supplier’s disposition for expired or mishandled material. [X10]

## Confirm cleaning compatibility before washing

Before cleaning a populated board or reworked area, check fitted parts' allowed
method, chemistry, exposure and drying conditions; include ultrasonic restrictions
and open sensor/acoustic ports. Record a compatible process or resolve conflicts
before washing. Stencil adhesive durability does not qualify the assembled board.
For the stencil, confirm cleaner compatibility with its adhesive/coating and dry
it fully before printing. Preserve suspect-board evidence before cleaning as
required by [assembly diagnosis](assembly-diagnosis.md). [X19]

## Check the finish against assembly and test use

Include [surface-finish constraints](../fabrication/capabilities.md#surface-finish)
in the process record: storage/open exposure, flux, thermal history, delayed
secondary assembly and probe contact. A flat solderable finish does not
establish a durable mating-contact surface; confirm the actual plating option
and qualify the exact mating pair when wear matters. [X13/X16]

## Specify solder-pad via treatment

Move vias clear of solderable pads, or specify filled and copper-capped
via-in-pad. Tenting is soldermask coverage; it is not the filled/capped
process. For exposed thermal pads, follow the exact package's land/stencil
recommendations and the assembler's accepted via treatment. [X05; M27]

Identify the vias to fill in fabrication instructions; follow the assembler’s
[marker-layer and remark requirements](../fabrication/outputs.md#fab-notes). Obtain confirmation of
fill material, copper cap, applicable dimensions and order options. Review
production files against that instruction. Do not assume a free-process offer,
CAD render or global tenting option establishes filled/capped construction.
Copper-paste fill is not solid electroplated copper. [X05]

## Preserve access when coating is purchased

Treat coating as an explicit optional process. JLCPCB offers it for Standard
PCBA; whole-board fallback applies to purchased coating without keep-free
images. Supply remarks and annotated images identifying coating and exclusion
areas. [X03]

Derive exclusions from component/product instructions: contacts, test pads,
programming/debug interfaces, switches and sensitive sensor surfaces as
applicable. Agree mask feasibility and test/rework access with the assembler;
recheck the [test-access map](manufacturing.md#make-test-access-reviewable)
after coating. These examples are engineering synthesis. [X03]

JLCPCB specifies a 17 ×17 mm spray range; obtain accepted masking geometry
rather than treating this as a guaranteed scalar clearance. Its coating may
be incomplete/nonuniform, and powered testing is generally excluded. Agree
inspection and functional-test evidence separately. Do not infer waterproofing
or [safety-spacing credit](../layout/high-voltage.md) from coating. [X03]

Sources: [X01–X13/X15/X16/X19 JLCPCB source review](../../../sources/fabrication/jlcpcb-process-notes.md);
[M01/M07/M15/M27 manufacturing evidence](../../../sources/testing/manufacturing.md).
