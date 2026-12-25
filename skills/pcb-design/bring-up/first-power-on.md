# First power-on and bring-up

The procedure for powering a new board for the first time, then proving
clocks, reset, programming and each peripheral, and the usual causes of each
symptom. Read before applying power to any new or reworked board.

## Bare boards (before soldering)

- Inspect a bare board. Measure resistance from each rail's pads to ground
  and between rails. An unexpected connection predates assembly but may come
  from design, export or fabrication; compare native and CAM connectivity
  before assigning a cause. See [manufacturing checks](../testing/manufacturing.md).
- Hold multilayer boards against light and read the layer ladder if there is
  one ([../fabrication/capabilities.md](../fabrication/capabilities.md)).
- Hand-assembling: fit and test the power input and regulators first, then
  the rest.

## Before power (assembled)

- Remove all power sources, including USB/programmer power, and discharge
  stored charge before resistance or continuity measurements. Map earth,
  supply negative, host, programmer and scope returns before connecting
  instruments; use the [measurement setup](../testing/measurement.md).
- **Look** under magnification: orientation of every polarized part
  (diodes, LEDs, tantalum and electrolytic capacitors, IC pin 1, connectors),
  bridges on fine pitch, tombstones, missing parts against the DNP list,
  lifted pins.
- **Measure** each rail to ground and adjacent rails to each other, in both
  meter polarities. Large capacitors make the reading climb; a few ohms on a
  big chip's core rail can be normal, so compare against a second board or the
  bare board. A dead short means stop.
- Check clamp and flyback diodes in diode mode, each way, before their port
  switches for the first time: a reversed one is a short that waits for the
  switch.
- Check each external cable's pinout with a meter against the board's plug,
  with the real cable.
- DC continuity through an inductor or an antenna feed (a grounded
  inverted-F antenna reads as a short to ground) is normal.

## Power up current-limited

- Set voltage and current limits from the isolated circuit's operating
  range, expected startup load and allowed fault energy. Verify supply
  limiting behavior and account for inrush, regulator startup and blank
  firmware states. There is no universal first-power current; use
  [power-test preparation](../testing/power-and-interfaces.md).
- Watch current, voltage and temperature as power comes on. A thermal
  camera can locate heating, but its resolution, emissivity and reflections
  affect interpretation; confirm the suspected part electrically.
- **Current limit hit and voltage collapsed:** stop sustained abnormal
  operation. A short is one possibility; inrush, excess load and failed
  startup can produce similar symptoms. Capture input/output/enable and
  isolate loads before raising the limit; see
  [startup measurements](../testing/measurement.md).
- **Current far below expected:** something is not starting: regulator
  enable low, part missing, wrong variant.
- Measure every rail at its test point: voltage, ripple (scope with a short
  ground spring), temperature of regulators. Check sequencing where a chip
  requires it. Then close section links one at a time.
- **Prove each supply path alone.** Remove USB and test that the board runs from
  its own input, then the reverse. A board fed from bench USB for days hid that
  its main 5 V never reached the MCU.
- **A rail is missing: walk it.** Measure at each part from the input to the load
  and find the first pin where the voltage is gone. Suspect hand-soldered parts,
  plug-in modules and unfitted links before the copper.

## Power, clock, reset

The three things that seem trivial and are most often wrong:

- Rails at the pins of each IC, including internal regulator outputs the
  datasheet lists (nRF52 DEC pins, RP2040 1.1 V DVDD, STM32 VCAP).
- Reset and enable: polarity, thresholds and sequence against the exact
  chip's requirements. Measure strap levels during their sampling interval.
- Clocks: use a specified buffered clock output or a suitable low-capacitance
  probe and the oscillator maker's procedure. A generic 10x probe can change
  operation even at the output-side crystal pin; see
  [instrument loading](../testing/measurement.md).

## Program and talk

- Connect the debugger or bootloader: SWD must detect the chip; for ESP32,
  have esptool read the chip and flash IDs (manual entry: hold BOOT, tap
  RESET, release BOOT).
- First firmware should leave actuators disabled and make boot observable;
  a reviewed vendor blink/UART example may help. A successful UART message
  supports the selected baud path, not every oscillator's accuracy or margin.
- A new MCU circuit (own crystal, flash, core supply) earns about 20 cold starts
  from each supply, with the core rail on the scope under load.
- Read the "not powered" rules of each peripheral before calling it dead: a
  TMC2209 answers on its UART only with the motor supply on.
- Bring up one peripheral at a time: read each I2C or SPI device's ID
  register, scan the I2C bus, check interrupts, run each actuator at low
  power or current-limited first.
- Mark each verified net on a printed schematic with a highlighter: bring-up
  is coverage, like testing code.

## Symptoms and usual causes

| Symptom | Look at first |
|---|---|
| Boots only sometimes, or only after a quick power cycle | A floating strap pin (ESP32 GPIO0 without a pull-up); supply rising slower than the EN RC; brownout |
| Resets under Wi-Fi or motor load | Weak regulator or LDO dropout; cable drop; missing bulk capacitance |
| Programmer cannot see the MCU | SWDIO and SWCLK swapped; NRST held low; VTref unconnected; boot pins; MCU unpowered; clock too fast for the cable (try 100 kHz) |
| USB device does not enumerate | Series resistor value wrong (27 kohm fitted for 27 ohm happened); D+ and D- swapped; ESD array wired wrong; crystal not running |
| No VBUS from a USB-C charger | Missing or shared CC resistors ([../schematic/usb.md](../schematic/usb.md)) |
| Regulator output equals its input | Fixed versus adjustable variant mixed up; feedback divider missing |
| Rail shorted | Reversed regulator, diode or tantalum; wrong footprint pinout (a USB ESD array wired VBUS to GND did this); bridge |
| Extra current, warm board | Bridged passives packed too closely; a rotated part |
| Works on the bench, dead in the machine | USB was powering it; the main supply path is open |
| Lamps dim when a motor starts | Shared cable, plugs and adapter; measure the drop at the board's input |
| UART silent | TX and RX swapped; wrong baud from a wrong clock; a strap that silences boot messages |
| I2C NACK | Missing pull-ups; wrong address; SDA and SCL swapped; level mismatch |
| LED glows when it should be off | Back-powering through ESD diodes from an idle-high line; Schottky leakage |

## Record and fix forward

- Keep a bring-up log: measured values, deviations, every bodge and where it
  went (write a short version in the board's silkscreen notes box).
- Where safe and practical, verify a reviewed prototype correction before
  committing it to rev B. Preserve the original failure, rework state and
  successful repeat; continue through the remaining coverage. A problem that
  requires a new layout stays unresolved until that revision is tested.

Sources: our own boards, 2026 (supply paths, diode checks, cold starts);
[bring-up notes](../../../sources/bring-up/bring-up.md),
[measurement R01/R06](../../../sources/testing/measurement-and-method.md),
[manufacturing connectivity M08/M09/M14](../../../sources/testing/manufacturing.md).
