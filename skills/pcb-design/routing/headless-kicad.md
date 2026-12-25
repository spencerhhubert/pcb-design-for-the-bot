# Routing headlessly in KiCad 10

How an agent puts copper on a KiCad 10 board without the GUI: the exact track,
via and zone syntax, the Freerouting probe round trip, and how to check the
result. Read before writing tracks into a `.kicad_pcb` or running Freerouting.
Checked against KiCad 10.0.6 and Freerouting 2.4.1 on Linux, 2026-10-04.

## What exists without the GUI

- `kicad-cli` has no router, no autorouter, no Specctra command, no teardrop
  generator. It checks (`pcb drc`), fills zones (`pcb drc --refill-zones
  --save-board`), plots and exports.
- KiCad's interactive router (push and shove, diff pairs, length tuning) is
  GUI only. The IPC API (`kicad-python`, imported as `kipy`) needs a running
  KiCad GUI in 10 (headless `kicad-cli api-server` comes in 11) and has no
  routing calls: it can only place geometry you computed. For a job run
  unattended it buys nothing over writing the file. For an interactive
  session on a live board it is the way to work: KiCad supplies pad
  positions, nets and undo ([../kicad/live-api.md](../kicad/live-api.md)).
- SWIG `pcbnew` still ships in 10 and is removed in 11. On Linux it imports
  into the system `python3` that KiCad was built for
  (`/usr/lib/python3/dist-packages/pcbnew.py`); on macOS into the Python
  inside `KiCad.app` (not checked here). Never import it into another
  interpreter. Use it only for the Specctra round trip
  ([specctra.py](../scripts/specctra.py)).
  Each import prints a harmless `assert "m_choices.GetCount() > 0"` line.

So there are two ways to route, both deliberate: write tracks as text, or
write them into a live KiCad through the IPC API. Freerouting through Specctra
DSN/SES is only a throwaway routability probe, and a cloud router is not used
to route a board (see [autorouting](autorouting.md)).

## Writing tracks as text

Board format `(version 20260206)`. Items name their net, `(net "SCL")`; there
is no numbered net table. Units are mm, Y points down.

```scheme
(segment
  (start 104 113.62) (end 123.5 113.62)
  (width 0.25) (locked yes) (layer "F.Cu") (net "SCL")
  (uuid "20e873ce-66fb-4738-80a6-ffe36df5d7d2"))
(via
  (at 116.02 110.33) (size 0.6) (drill 0.3)
  (layers "F.Cu" "B.Cu") (net "GND")
  (uuid "01477a4a-5f54-4920-9270-d827679548e5"))
(arc
  (start 102 119) (mid 103.5 119.6) (end 105 119)
  (width 0.25) (layer "F.Cu") (net "LED_A")
  (uuid "49cb6e60-a819-4c87-bf87-1aa06fce399e"))
```

- Insert items at top level, after the footprints. Give each a fresh UUID.
- End every track exactly at a pad center or on the shared endpoint of the
  next segment. Connectivity is copper overlap: an end that misses copper is a
  `track_dangling` warning and an unconnected item.
- Pad position on the board: footprint `(at X Y A)` plus the pad's `(at x y)`
  rotated by A degrees: `X + x·cos A + y·sin A`, `Y − x·sin A + y·cos A`.
  Checked: an 0603 at `(at 116 103 90)` puts pad 2 (local `0.825 0`) at
  `116 102.175`. The pad's own angle in the board file (`(at 0.825 0 90)`)
  already includes the footprint's rotation; its `size` is in pad axes.
- Use 45° multiples. Enter and leave a pad straight along its long axis,
  never diagonally past a neighboring pad's corner. Keep the track no wider
  than the pad it enters.
- Take widths and via sizes from the net class. Spacing between your copper and
  another net's is `clearance + half of each width` center to center; DRC
  checks it, so compute roughly and let DRC confirm.
- Mark finished critical routes `(locked yes)`. Freerouting keeps locked
  tracks fixed and the lock survives the round trip.
- Arcs are fine in KiCad but do not survive Freerouting (see below). Use
  straight 45° segments on anything that will go through a round trip.

## Net classes and rules

Net classes live in the `.kicad_pro` beside the board (same base name), under
`net_settings`: `classes` (name, `track_width`, `clearance`, `via_diameter`,
`via_drill`, `diff_pair_width`, `diff_pair_gap`) and `netclass_patterns`
(`{"netclass": "Power", "pattern": "VCC"}`, wildcards allowed). Copy the
`.kicad_pro` from a KiCad 10 template and edit it with a JSON library. A
board opened without its `.kicad_pro` silently falls back to the default
class, and `pcbnew.SaveBoard` (and `board.Save`) writes the loaded settings to
the destination's `.kicad_pro`, overwriting a good one there: its net classes,
rule severities and defaults all revert. A script that loads a copy of the
board from a scratch folder and saves it into the project does exactly this.
Edit the board in place, or copy and move the pair together, and check
`git diff` of the `.kicad_pro` after every scripted save.

Put routing intent the class cannot express in `BOARD.kicad_dru` so DRC
enforces it. These fired correctly in `kicad-cli pcb drc` on 10.0.6:

```scheme
(version 1)
(rule "keep the ground plane layer free of tracks"
  (layer "B.Cu")
  (condition "A.Type == 'Track'")
  (constraint disallow track))
(rule "SCL length budget"
  (condition "A.NetName == 'SCL'")
  (constraint length (max 20mm)))
(rule "USB pair geometry"
  (condition "A.inDiffPair('USB')")
  (constraint track_width (min 0.2mm) (opt 0.2mm) (max 0.2mm))
  (constraint diff_pair_gap (min 0.18mm) (opt 0.2mm) (max 0.22mm))
  (constraint diff_pair_uncoupled (max 2mm))
  (constraint skew (max 0.1mm)))
```

`inDiffPair('USB')` matched nets `USB_P` and `USB_N`: name pairs with a
common base and a `_P`/`_N` or `+`/`-` suffix. A length rule may also be
written in time (`500ps`) in 10. A clearance rule with `B.Type == 'Zone'`
also steers the zone filler ([planes-and-pours](planes-and-pours.md)).

A condition with a typo can silently disable rule checking: on 10.0.6,
`A.NetName =~ 'OUT_*'` suppressed clearance checks, including a later
unconditional rule, while shorts and connectivity were still reported.
Use `A.NetName == 'OUT_*'` for wildcard equality. An unquoted name such as
`A.inDiffPair(USB)` also failed to match. Neither exit 0 nor a low violation
count proves the rules loaded. After changing rules, run the same project
and rule files against a disposable board with a deliberate violation for
each rule, and require every expected rule name in the JSON report. Keep
that fixture separate from the design and fail the pipeline if a rule is
missing.

## Zones

```scheme
(zone (net "GND") (layer "B.Cu") (uuid "...") (hatch edge 0.5)
  (connect_pads (clearance 0.5))
  (min_thickness 0.25)
  (fill (thermal_gap 0.5) (thermal_bridge_width 0.5) (island_removal_mode 0))
  (polygon (pts (xy 100.5 100.5) (xy 134.5 100.5) (xy 134.5 121.5) (xy 100.5 121.5))))
```

- `(connect_pads (clearance X))` is thermal relief; `(connect_pads yes ...)`
  is solid; `(connect_pads no ...)` leaves pads unconnected. A pad can
  override the zone with its own `(zone_connect 2)` (solid; `1` relief, `0`
  none). Which to use where: [power-routing](power-routing.md).
- The `clearance` in `connect_pads` is the zone's clearance to other nets.
  The 0.5 mm in this example (the API default) erases plane webs between
  header pins; use the board clearance on planes
  ([planes-and-pours](planes-and-pours.md)).
- Fill with `kicad-cli pcb drc --refill-zones --save-board ...`. An outline
  with no `filled_polygon` is no copper at all in the Gerbers.
- `(island_removal_mode 0)` removes islands; keep it.

## Freerouting round trip

Use it only as a probe on a copy of the board, to learn whether a placement
completes (see [autorouting](autorouting.md)); its tracks are not kept.
Download
`freerouting-<ver>-linux-x64.zip` from the GitHub releases: it bundles its
runtime. The bare jar needs Java 25; Ubuntu 22.04's Java 11 fails with
`UnsupportedClassVersionError`.

```bash
python3 specctra.py export board.kicad_pcb board.dsn
timeout 30m freerouting/bin/freerouting -de board.dsn -do board.ses -mp 30 \
  -da -dct 0 --gui.enabled=false --router.fanout.enabled=false \
  --router.copper_to_edge_clearance_um=500 --router.job_timeout=00:25:00 \
  --user_data_path="$PWD/.freerouting" > freerouting.log 2>&1
python3 specctra.py import board.kicad_pcb board.ses routed.kicad_pcb
kicad-cli pcb drc --refill-zones --save-board --format json --severity-all \
  --exit-code-violations --output routed.drc.json routed.kicad_pcb
```

What the round trip does and does not carry:

- Exported: outline, net classes (width, clearance, via), zones as `plane`,
  rule-area keepouts, existing tracks (locked ones as fixed).
- Not exported: `.kicad_dru` custom rules (diff pairs, lengths, layer bans),
  arcs (exported as straight chords; the import brings them back straight),
  teardrops. Hole-to-copper clearance is not passed on.
- The import deletes every unlocked track and via, keeps locked ones, and
  adds the session's wiring. It also applies the session's placement block
  (Freerouting does not move parts; check footprints did not move anyway). A
  failed import has already deleted tracks in memory: never save after one
  (`specctra.py` exits first). Keep the pre-route board.
- Freerouting's own "0 violations" is not KiCad DRC. On the test board the
  default fanout stage produced 7 tracks necked to 75 % of the class width
  (below the board minimum) and a dangling stub that its log did not report.
  `--router.fanout.enabled=false` routed clean. Keep the fanout stage for
  dense BGA/QFN boards only, and read DRC either way.
- It routes plane nets (a GND zone) with traces plus a via into the plane, and
  will put signal tracks on the plane layer. Keepouts on a plane layer block
  its vias too. Use the `disallow track` rule above to catch plane cuts, then
  reroute those nets by hand.
- `-inc Power,Ground` skips those net classes.
  `--router.layers.routable=true,false` bans a layer entirely, plane vias
  included.
- Docs run ahead of releases: 2.4.1 rejected the documented
  `--router.autorouter.enabled`. Grep the log for `Unknown settings property`.
- `--router.result_json=PATH` writes a machine-readable summary (unrouted
  count, via count, track length).

## Checking a routed board

```bash
kicad-cli pcb drc --refill-zones --save-board --format json --severity-all --exit-code-violations --output out/drc.json board.kicad_pcb
kicad-cli pcb export stats --format json --output out/stats.json board.kicad_pcb
kicad-cli pcb export pdf --layers F.Cu,Edge.Cuts --mode-single --scale 0 --output out/f_cu.pdf board.kicad_pcb
pdftoppm -png -r 150 -singlefile out/f_cu.pdf out/f_cu
```

- `unconnected_items` in the DRC JSON is the unrouted count; it must be 0.
  Then `violations` must be empty or each one justified. Zero unconnected is
  not a clean board.
- `export stats` gives the minimum track width and clearance actually used and
  the via count: compare with the fab's limits.
- Plot each copper layer alone (`--mode-single` stacks layers, and the last
  one hides the rest) and look at it. Check the reference plane for slots and
  cut-offs, every critical net's path, and ground return near each IC. The 3D
  `pcb render` shows traces only faintly through the mask: use it for silk and
  assembly, not for routing review.
- Run `kicad-cli` calls one at a time; parallel runs collide on the instance
  lock.

Sources: [KiCad 10 headless notes](../../../sources/routing/kicad-10-headless.md),
[autorouting notes](../../../sources/routing/autorouting.md).
