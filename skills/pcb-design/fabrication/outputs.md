# Fabrication outputs and pre-order checks

Exporting Gerbers, drills, position files, BOM and netlist with `kicad-cli`
(KiCad 10), writing fab notes, and checking the outputs before ordering.
Read when preparing any order. This is the one place for fabrication
exports; the checks that come first are in [../kicad/checks.md](../kicad/checks.md).

## Before exporting

- ERC clean, DRC clean with zones refilled, schematic parity clean. KiCad 10
  can refill from the CLI:

  ```bash
  "$KICAD_CLI" pcb drc --refill-zones --save-board --schematic-parity --severity-all \
    --exit-code-violations --format json --output out/drc.json board.kicad_pcb
  ```

- Revision and date updated on the schematic title block and the board's
  silkscreen.
- Every output comes from the same board state in one pass. Re-export all of
  it after any change; never mix files from two runs.
- DRC's silkscreen checks use the board's own minimums (Board Setup text
  height and silk clearance), which are often looser than the fab's. A
  board at 0.8 mm text and 0 mm silk clearance passes DRC with text below
  JLCPCB's numbers: 1.0 mm height on its capabilities page (its silkscreen
  guide calls 0.8 mm the absolute minimum), 0.15 mm lines, 0.15 mm to pads.
  Set the fab's numbers, or measure new silkscreen yourself, before reading
  "no silk warnings" as a pass.
- Check character spacing as well as stroke and height. JLCPCB’s ordering
  instructions require at least 0.15 mm between letters and more than 0.2 mm
  inside hollow characters. Inspect final CAM silk so widening or pad clipping
  has not erased a polarity mark. [X07]
- Measure each text's clearance to the rest of the silkscreen too. With the
  board's silk clearance at 0, DRC reports only items that touch: one board
  passed with 15 labels 0.02 to 0.13 mm from lines and marks, three of them
  crowded by silk added in later revisions. Grow each text's outline by
  0.15 mm (`TransformTextToPolySet`), intersect it with the other silk items,
  and rerun after any silkscreen change. 0.8 mm text with a 0.15 mm stroke
  in KiCad's font sets letters only 0.11 to 0.14 mm apart.
- To raster the final silk from Gerbers exported with
  `--subtract-soldermask`, split off the clear-polarity (`%LPC`) knockout
  block first: gerbv's PNG export draws it dark, so the pads show up as
  silkscreen.
- Text drawn by script with its stroke as a share of its height (0.15 x h)
  falls under the 0.15 mm line minimum below 1 mm text: 0.8 mm text gets
  0.12 mm strokes and may print broken. Floor the stroke at 0.15 mm, and
  list every silk text's height and stroke before ordering.
- A board whose plot settings list Edge.Cuts under "plot on all layers"
  (`plot_on_all_layers_selection` in the board file) gets the outline on
  every plotted layer, copper included, when exported with
  `--board-plot-params`. Export with the explicit `--layers` list below, or
  clear that setting.

## Gerbers and drill

```bash
"$KICAD_CLI" pcb export gerbers --check-zones --subtract-soldermask \
  --layers F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts \
  --output out/gerbers/ board.kicad_pcb
"$KICAD_CLI" pcb export drill --format excellon --excellon-units mm --generate-map --map-format pdf \
  --output out/gerbers/ board.kicad_pcb
```

- List exactly the layers the board has (drop `In1.Cu,In2.Cu` on 2 layers).
  Include paste layers when the fab assembles or makes a stencil.
- Keep the defaults: Gerber X2 attributes, Protel extensions (JLCPCB's
  preference), 6-digit precision, decimal Excellon, oval holes in "alternate"
  mode. Plated and non-plated holes may share one file; both fabs accept
  either.
- Use one origin for everything. Absolute is the default for Gerbers, drills
  and position files; if you use the drill/place origin, use it for all
  three.
- Paste apertures stay 1:1 with pads except the segmented exposed-pad
  apertures built into footprints; the assembler adjusts stencils.

## Position file and BOM (for assembly)

```bash
"$KICAD_CLI" pcb export pos --format csv --units mm --side both --exclude-dnp \
  --output out/board-pos.csv board.kicad_pcb
"$KICAD_CLI" sch export bom --exclude-dnp \
  --fields "Value,Reference,Footprint,LCSC,QUANTITY" \
  --labels "Comment,Designator,Footprint,JLCPCB Part #,Quantity" \
  --group-by "LCSC,Value,Footprint" --ref-range-delimiter "" \
  --output out/board-bom.csv board.kicad_sch
```

- **The position file defaults to inches.** Always pass `--units mm`.
- JLCPCB's CPL wants columns `Designator, Mid X, Mid Y, Layer, Rotation` in
  mm; KiCad writes `Ref, PosX, PosY, Rot, Side`. Rename them, then apply the
  rotation and centroid corrections in [assembly.md](assembly.md). The
  kicad-jlcpcb-tools plugin does both and keeps a correction database.
- **The BOM's default reference range delimiter writes `R1-R5`.** Pass an
  empty `--ref-range-delimiter` so every designator is listed.
- Group by the part-number field. Two BOM lines with the same part number
  get treated as one by assemblers' tools: a builder lost a set of ferrite
  beads that way.
- Every reference in the BOM appears in the position file and the other way
  round, and both equal the fitted parts on the board. Logos, fiducials and test
  points excluded from one but not the other leave stray rows, and a lone
  "bottom" row (a logo on the back) makes a one-sided board look two-sided.
- Field names (`LCSC` here) must match the field you put on symbols
  ([../parts/selection.md](../parts/selection.md)).

## Netlist and other formats

```bash
"$KICAD_CLI" pcb export ipcd356 --output out/board.d356 board.kicad_pcb
```

- Supply the CAD IPC-D-356 netlist where accepted. Confirm the actual
  order's CAD-to-CAM comparison and the reference used for electrical test;
  attaching a file alone establishes neither. Keep missing agreement
  unverified. See [connectivity evidence](../testing/manufacturing.md#verify-electrical-test-independence).
- `kicad-cli pcb export odb` and `export ipc2581` produce single-file
  formats carrying stackup, netlist and BOM; use them where the fab accepts
  them. Gerber plus drill remains the format every low-cost fab takes.

## Check the netlist from the Gerbers

IPC-D-356 comes from the same program as the Gerbers, so it does not prove the
Gerbers. For an expensive board, extract connectivity from the plotted copper
yourself: raster each copper layer (gerbv, about 40 px per mm), label the copper
islands, join islands at every plated hole, and compare the groups with KiCad's
netlist at the pad positions. Qualify the script first with one planted short and
one planted open. It misses slivers thinner than a pixel (25 um at that scale),
and IPC-D-356 cuts references to 6 characters, so match pads by position.
Run the same extraction on the fab's production files (below).

## Fab notes

When anything differs from the fab's defaults, include a short text or PDF
note in the archive and in the order comments: layer count and order,
thickness, copper weights, finish, mask and silk colors, stackup or
impedance requirements, via filling, castellations, gold fingers and bevel,
plated edges, press-fit or tight-tolerance holes, panel and rail
requirements. Keep it in git beside the design.

KiCad writes the board's stackup finish (Board Setup, Physical Stackup,
Copper finish) into the Gerber job file. Set it to the finish ordered: one
board's package said ENIG under a leaded-HASL order. The other way round, the
board file does not order anything: 1 oz inner copper in the stackup is built as
the form's default 0.5 oz unless the form says otherwise.

For JLCPCB Gerber orders with designated filled vias, mark them in its `sk`
layer and state that layer’s name and purpose in the order remarks. Specify
the required fill and copper-cap process, reconcile the selected options and
check production files; an unexplained extra layer can be ignored. See
[via treatment](../testing/assembly-process.md#specify-solder-pad-via-treatment). [X09]

For backdrilled vias, provide an explicit via list, drill-entry side and
stop-layer mapping through the supplier's accepted files or diameter convention,
with order notes. Confirm residual-stub and adjacent-layer clearances against
the selected stackup/process. A resin-filled final hole or continuity pass
does not establish that the intended depth was achieved. [X17]

## Check before ordering

1. **Open the Gerbers in an independent viewer**, not KiCad's own: gerbv,
   the tracespace web viewer, Ucamco's reference viewer (Ucamco maintains the
   Gerber format), and the fab's viewer after upload. Viewers share code with
   the tools that wrote the files; one reported CAM error showed in only half
   of the viewers tried.
2. **One layer at a time**, with outline and drills on: top copper, bottom
   copper, each inner layer; then each mask, then each silkscreen; then copper
   plus mask, then copper plus mask plus silk, per side.
3. Look for: a single closed outline with cutouts and slots on the edge
   layer; drills centered in pads; a mask opening on every pad and test point;
   mask webs present between fine-pitch pads; silkscreen clipped off pads and
   inside the outline; zones filled, connected to the intended net and free
   of unintended islands; inner planes with clearances (not a solid sheet)
   and not missing; bottom silkscreen mirrored so it reads from below.
4. Count: copper layers in the archive equal the layers ordered; drill file
   present; paste layers present when assembling; board size matches. Measure
   a known exported outline dimension and pad pitch/hole spacing against the
   source drawing, then check the uploaded parsed size. Screen zoom is not
   dimensional evidence; a uniformly scaled file can look correct.
5. For a re-order, diff against the previous revision's Gerbers (gerbv's XOR
   view) and confirm only the intended changes moved.
   - With `--subtract-soldermask`, KiCad writes the mask openings into the
     silkscreen file as clear-polarity objects (`%LPC*%`) after the ink.
   - gerbv's PNG export (`gerbv -x png`) has drawn those as ink, so every pad
     looked printed over. Judge silk over pads in a viewer that honors
     polarity (gerbv's window, the fab's viewer), or by subtracting the
     clear objects yourself, never from a gerbv PNG of the silk layer alone.
6. Rebuild the whole package from the committed design in a clean copy. BOM,
   position file and netlist must come out byte for byte the same, Gerbers the
   same apart from dates. If they do not, something was edited by hand.
7. After upload, read the fab's DFM warnings and preview, check the assembly
   placement preview part by part ([assembly.md](assembly.md)), and approve
   the production files when offered.

## Compare the fab's production files

Ask for production file confirmation and download the set. JLCPCB's is in
inches with the origin at the lower left, and its drills come as a Gerber of
flashes. Shift it onto your own Gerbers and list every difference larger than
0.1 mm.

| Expected edits | Not expected |
|---|---|
| Plated component holes about 0.15 mm larger (plating allowance) | A via or hole missing, added, or smaller |
| Unplated holes about 0.05 mm larger; vias unchanged | A plated hole made unplated, or the reverse |
| All copper grown by the same small etch allowance | Copper added, removed or moved anywhere else |
| Mask openings slightly larger | A mask web gone between fine-pitch pads |
| Tooling holes, rails, fiducials, order number | Pours cut where nothing was added |
| Silkscreen clipped at pads, thin lines widened | A polarity mark or label lost |

- Compare holes one by one (position, size, plating), not by count.
- Extract the netlist from their copper as above and compare it with yours.
- An extra layer named `sk` marks plugged or tented vias; check that its list is
  the one you asked for.
- They confirm themselves after a set time ([assembly.md](assembly.md)): plan
  the check for the day they arrive.

Sources: our own boards, 2026 (Gerber netlist, production files, rebuild);
[fab and output notes](../../../sources/fabrication/fab-and-outputs.md) (a board case for text clearance and the job file's finish), [KiCad 10 headless notes](../../../sources/routing/kicad-10-headless.md) (plot settings, silk polarity, DRC silk minimums);
current silk/marker-layer/backdrill checks: [X07/X09/X17 source review](../../../sources/fabrication/jlcpcb-process-notes.md).
