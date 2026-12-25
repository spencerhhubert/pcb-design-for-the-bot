# Manufacturing and incoming assembly checks

Use this alongside [fabrication exports](../fabrication/outputs.md) and
[assembly preparation](../fabrication/assembly.md). These checks establish
what was ordered and inspected; they do not validate circuit operation.
Check [assembly process compatibility](assembly-process.md) for reflow,
via filling/capping and optional coating before accepting the order.

## Before release

1. Record the source revision, output hashes, fabricated/assembled quantities,
   boards per panel, assembly side, selected
   manufacturer part numbers and intentional hand-fit/DNP list. Reconcile
   unique designators across native board, BOM, CPL and the assembler's
   selected-parts list. Fail unexplained missing, duplicate or extra refs.
   For JLCPCB, check uniqueness after uppercasing: case-distinct designators
   collide in its production processing. [M02]
2. At JLCPCB, compare every selected C-code/MPN with the intended BOM,
   including suffixes. Inspect checked selections, not merely matched rows. Unmatched,
   shortfall and unchecked parts can remain unassembled. Resolve model and
   package warnings against the exact datasheet before accepting a substitute.
   Recheck stock including the service's loss allowance. [M04, M05, M16]
3. Confirm the assembler's coordinate convention. JLCPCB requires CPL
   millimeters, centroid, side and positive counter-clockwise angles.
   Inspect transformed pin coordinates, polarity and connector
   keying in the uploaded result using the exact selected package; a model
   body that looks plausible is insufficient. Preserve corrections in the
   export process and repeat after replacing any assembly file. [M01]
4. Select production placement confirmation where available. Compare the
   engineer-prepared production placement with pin-1/polarity marks, rather
   than treating the automatic order preview as the manufacturing record.
   Record the order's response deadline/default action, reviewed revision
   and confirmation result. [M07]
5. Reconcile silkscreen with the datasheet and CPL before release. JLCPCB
   says it follows silkscreen if that conflicts with CPL. Its viewer's red
   marker denotes orientation and is not universally pin 1. Resolve the
   actual terminal mapping rather than approving matching dots. [M15]
6. Compare the downloaded CAM production layers with the submitted package,
   including drills, outline and layer assignment. JLCPCB's PCB production
   confirmation is distinct from assembly placement confirmation; its
   thumbnail is reference-only. Review the final generated Gerbers. [M22]

When an engineering query changes supplier production data, retain the
requested change and inspect the latest regenerated files before confirming
them. Record which revision the email/livechat approval releases. Compare
against the intended design and update the source/export process when needed
so an accepted correction survives the next order. [M22]

For panels, declare whether BOM/CPL data describes one board or the complete
panel. Map source board, panel instance and reference to each required
location, side and rotation. A single-board export can use an agreed
assembler panel transform; a full-panel export must not collapse repeated
references to one position. Verify the resulting assembled-board total and
placement coverage, not just the displayed quantity. [M05]

For consigned parts, reconcile each physical package with the job, BOM line,
exact MPN, required count and agreed overage. Preserve manufacturer labels
and confirm accepted reel/tray/cut-tape packaging, leaders and any splices
with the assembler. A correct digital BOM does not identify an unlabeled
or incorrectly kitted bag.

## Verify electrical-test independence

Keep three results separate: schematic-to-board parity, CAD-to-exported-CAM
connectivity agreement, and fabricated-board-to-test-reference agreement.
A Gerber-derived reference can check fabrication against those Gerbers
while retaining an export mistake. Record where the reference came from.
Eurocircuits explicitly describes extracting its e-test reference from
Gerber and drill files. [M08]

Supply a separate CAD netlist where accepted and confirm comparison with
CAM connectivity. Gerber X2 component/pin/net attributes are optional and
are not a standalone electrical-test program. Check that CAM actually uses
them. [M09]

JLCPCB advertises IPC-D-356 cross-checking in a blog. Verify acceptance for
the actual order. Without an accepted netlist or independent comparison,
mark CAD-to-CAM connectivity **unverified**. [M14]

For independent comparison, require equal terminal connectivity partitions,
not equal net counts/names. Resolve every merge, split or missing terminal
against copper/drill geometry. Record extractor, inputs and tolerance;
parser failures remain **unverified**. This is a proposed verification
method, not a supplier service claim. [M08]

## Make test access reviewable

Prepare a net-to-access-point table containing net name, coordinates, side,
exposed contact size and probe clearance. Check it against the fully fitted
assembly, including connectors/modules added after delivery. Confirm the
tester's pad, spacing, edge-clearance and support rules before setting DFT
rules. Do not assign a generic probe pitch from a different fixture.

For fixed fixtures, prefer one probing side when practical, preserve test
point positions across revisions and version the fixture with the PCB.
Soldered SMT pads acceptable to a flying probe may be unsuitable for a
fixture; obtain the test house's decision. Pass only with a coverage map,
not a count of test points. [M10]

Before accepting in-circuit passive measurements, characterize fixture
residuals, contact repeatability and parallel paths. Use isolation or
guarding where required. A reading across fitted terminals need not equal
the individual component value. Record diagnostic test thresholds separately
from component/product acceptance limits; do not widen the latter merely
to accommodate an unexplained fixture error. [M29]

## State the inspection coverage

Ask which operations apply to this order, which boards/parts are sampled,
what test inputs drive them, and what result files can be supplied. Record
uncovered functions explicitly. Do not infer a purchased test from the
manufacturer advertising the capability.

| Operation | Evidence it can provide | Still requires another check |
|---|---|---|
| SPI | Paste geometry before placement | Solder chemistry and final function |
| AOI / visual | Visible assembly and solder defects | Hidden joints and electrical function |
| X-ray | Internal solder structure | Circuit operation |
| PCBA flying probe / ICT | Accessible electrical measurements | Untested nodes and system behavior |
| Functional test | Named functions under supplied procedure | Conditions outside that procedure |

JLCPCB's PCBA flying probe typically precedes through-hole insertion. Do
not credit that stage with checking later hand-fitted connectors. [M03]

Distinguish a bare-board flying-probe option from assembled-board flying
probe/ICT. The same machine category can serve different stages and test
programs. For example, Seeed's process description uses flying probe for
bare-board traces and ICT for assembled components. Record the purchased
stage, tested net/component list, exclusions and sample size. [M13]

For outsourced functional testing, supply a connection diagram, safe power
sequence, firmware identity, loads/stimuli, measurement locations and numeric
pass/fail limits. Record fixture and first-article approval. JLCPCB's current
FCT service is Standard PCBA only and requires customer test instructions;
reconfirm eligibility when ordering. [M06]

Include numeric acceptance ranges, communication setup and special thermal
or burn-in conditions in an outsourced test specification. Get the method,
resources and delivered report agreed during feasibility review. [M18]

For hidden joints, list packages requiring inspection explicitly. JLCPCB
says its automatic X-ray recommendation can miss packages. Retrieve the
order's X-ray report and connect each image/result to a component and board
or stated sample. Agree package-specific acceptance criteria; do not turn
an illustrative void percentage into a universal pass threshold. [M17]

## Check paste, exposed pads and hidden joints

Obtain the exact package's land and stencil recommendations. Request the
actual stencil aperture treatment for unusual or critical pads. JLCPCB's
SMT service regenerates stencil data from verified assembly data; unselected
components normally get no paste. Specify exceptional paste-only locations
before stencil generation; special apertures are supported only on the side
selected for assembly. THT parts receive no normal stencil openings, so
confirm any pin-in-paste exception explicitly. Its separate stencil rules allow
default aperture optimization unless otherwise requested. [M23, M26]

For rectangular apertures use area ratio `W*L/(2*(W+L)*T)` and aspect ratio
`min(W,L)/T`. NXP AN1902 targets >0.66 and >1.5 respectively for its QFN/SON
process. Confirm applicability with the stencil/paste supplier. [M27]

Separate exposed-pad paste coverage from final voiding. TI's QFN/SON
starting guidance uses 50–70% paste area and a 50% high-power void limit.
Apply the exact device/process criteria; neither percentage is universal.
Inspect hidden joints and verify operation under load. [M24]

NXP's QFN/SON process avoids paste over unplugged vias. Review via
treatment with the assembler. Its X-rays distinguish via features, pad
voids and perimeter bridges; side photos cannot inspect the hidden pad.
[M27]

Evaluate no-clean residue for the application; its name does not establish
compatibility. TI requires application-specific evaluation and cleaning
compatibility checks for low-standoff packages. [M24]

For QFNs with unplated sidewalls, absent side fillets alone do not prove an
open. Inspect the hidden joints. [M24]

For connector anchors/leads assembled by pin-in-paste, check lead/hole
geometry, board thickness, component reflow rating and available solder
volume. Confirm the supplier's stencil/process actually includes them.
Check underside clearance and adjacent-feature spacing before adding paste.
Account for barrel-minus-pin volume, fillets and the actual paste's solder
fraction. Inspect first-article fill against agreed package/process criteria;
signal continuity does not establish anchor strength. Use an approved
mechanical test separately where retention is required. [C31]

## Verify mechanical fit without power

Use real mating parts and product drawings. Record datums, opening sizes,
PCB thickness, engagement and spacing. Include placement, mounting and
hardware tolerances; compare against the connector series' allowable
misalignment, not another family's limits. [M11, M12]

Use finished-hole and finished-slot dimensions, with separate size and
position tolerances. JLCPCB's current rigid-board table specifies plated
slots at +0.13/−0.08 mm and non-plated slots at ±0.2 mm. It distinguishes
regular routed profile ±0.2 mm from precision ±0.1 mm, and 1.6 mm nominal
boards may be 1.44–1.76 mm thick. Reconfirm the selected order process;
these are supplier capability values, not measurements of received boards.
Check maximum pin/peg envelope against minimum opening and relative datum
error, then verify seating with real hardware. [M25]

Clarify whether a hole callout is finished size or drill-tool size before
adjusting it for plating. Eurocircuits drills plated holes oversize to
allow for later processing; finish and copper distribution also affect the
opening. Do not subtract plating twice from an already compensated
finished-hole specification. [M28]

If the supplier can reduce holes classified as vias, verify its classification
of every functional opening. Protect component, press-fit and mounting holes
through the supported classification or reduction controls, then inspect the
regenerated production data. Electrical connectivity can survive a reduction
that prevents mechanical fit.

For mezzanine assemblies, Samtec recommends nearby standoffs, initially
loose, then tightened after mating. Follow the product's torque/seating
rules. Reject bow needed for alignment, partly engaged rows, damage or
collisions. [M11]

Before fitting a heatsink, identify the exact device’s tab/exposed-metal
potential and required insulation. Check the pad, screw, washer and bushing
stack so hardware cannot bypass the dielectric. Inspect clean, flat mating
surfaces for burrs/debris and follow the specified torque/interface-material
process. Include the insulator’s thermal resistance in the heat budget.
After final fastening, verify intended tab-to-heatsink/chassis isolation or
bonding. A continuity check can reveal a short; rated dielectric withstand
needs an assembly-compatible specified test, not an arbitrary voltage. [X14]

## On receipt, before power

Give each board an identity and preserve packing/order labels. Compare both
sides with the released assembly record: revision, missing and unexpected
parts, polarity, skew, bridges, damaged pins and contamination. Photograph
exceptions before rework. Inspect hand-fitted parts separately after fitting.
Use [first power-on](../bring-up/first-power-on.md) for electrical bring-up.

Judge solder joints against the specified alloy, package and agreed workmanship
criteria. Lead-free solder can be dull or textured without being defective;
shine alone proves neither wetting nor joint integrity. Inspect the required
wetting, coverage and geometry, and preserve suspect joints before rework.
Do not reheat a joint solely to make it shiny or apply a universal concave-fillet
rule. Cooling follows the qualified assembly profile, not a generic social-media
recipe. [X18]

Before rework, record package MSL/floor-life and heat history; resolve moisture
exposure and adjacent-part/PCB thermal limits with the assembler. Qualify
drying/rework for the actual assembly; component MSL is not a board-wide bake
instruction. [M27]

Support the PCB during connector insertion and hardware fitting; avoid
flexing it during depanelization. MLCC stress cracks can degrade insulation
resistance and are often invisible externally. A visual pass does not
exclude this failure. If shorts/leakage emerge after handling, retain the
handling history and suspect ceramic capacitors near stressed locations;
do not deliberately bend an assembled board you intend to use as a diagnostic. [M19–M21]

On a component mismatch, compare the order's selected-parts record with the
intended MPN and fitted part marking. JLCPCB says C-codes take priority in
matching. Preserve complete-board and close-up photos before contacting the
supplier or reworking a suspect part. [M16]

An unmarked MLCC cannot be identified by appearance. Preserve selected-part
and packaging records when investigating a mismatch. A capacitance reading
must account for parallel paths and test conditions; it cannot alone establish
voltage rating, dielectric or a complete MPN. This is an evidence limitation,
not a claim of per-board reel traceability. [M16, M29]

Pass only when discrepancies have a recorded disposition and required
inspection evidence exists. Use **not tested** for unavailable inspection;
never turn a supplier's generic quality statement into a board's pass.

Sources: [M01–M29 manufacturing evidence](../../../sources/testing/manufacturing.md);
[X14/X18 heatsink mounting and solder inspection](../../../sources/fabrication/jlcpcb-process-notes.md).
Pin-in-paste: [practitioner and process sources](../../../sources/testing/practitioner-failures.md), C31.
[Supplier hole-classification originals](../../../sources/testing/primary-sources.md).
[Consigned-kit primary process records](../../../sources/testing/primary-sources.md).
[Panel export and instance-coverage sources](../../../sources/tools/agent-pcb-tools.md).
