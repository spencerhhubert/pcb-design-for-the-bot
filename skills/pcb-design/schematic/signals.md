# Signals, pulls and unused pins

Pull-up and pull-down resistors, default states during reset, I2C, UART and
SPI wiring, logic levels and level shifting, driving LEDs and MOSFETs, and
what to do with unused pins. Read while wiring any digital interface or GPIO.

## Every net has a defined level at every moment

- MCU pins float (or carry weak pulls) during reset, boot and firmware
  update. Anything that must stay off then needs a resistor that holds it
  off: MOSFET gates (10 to 100 kohm gate to source), motor driver ENABLE and
  SLEEP, regulator and load-switch EN, relay and LED driver inputs, chip
  selects (pull up so peripherals stay deselected).
- Every open-drain or open-collector output needs a pull-up somewhere: I2C,
  interrupt lines, wired-OR resets, open-drain comparator outputs,
  optocoupler outputs, "power good" pins. Pull it up to the receiver's logic
  rail, never to 5 V on a 3.3 V MCU.
- Address and configuration pins (I2C address, mode select, current limit
  set) go to their level through a resistor, with an unfitted footprint to
  the other level. Changing a decision is then a resistor swap.
- Firmware-only fixes for floating inputs fail during reset and when the MCU
  is blank.

## I2C

- Pull-up range, from TI SLVA689: `Rp(min) = (Vcc - Vol) / Iol`, about
  1 kohm at 3.3 V with the standard 3 mA sink; `Rp(max) = tr / (0.8473 x Cb)`
  with tr = 1000 ns at 100 kHz and 300 ns at 400 kHz. Typical choice for a
  short bus: 4.7 kohm at 100 kHz, 2.2 kohm at 400 kHz.
- Always put pull-up footprints on the board. Fit them unless a module on the
  bus already has them; several breakout boards each with 10 kohm add in
  parallel and can make the bus too stiff.
- List every device's address, including chips that occupy several addresses
  or a whole range, before choosing parts. Two parts that cannot be
  re-addressed need a mux or a second bus.
- Put SDA, SCL, power and GND together in one connector when the bus leaves
  the board (Qwiic/STEMMA QT is a de facto pinout).

## UART and SPI

- An idle-high line that leaves the board gets a 10 kohm pull-up at its driver.
  During reset many MCUs pull the pin low (an RP2040 by 50 to 80 kohm), which
  the far side reads as a break or a start bit.
- Check that the pins you picked are one hardware UART's TX and RX in the MCU's
  function table, not two halves of different ones.
- UART TX goes to the other side's RX, RTS to CTS. Name nets from the MCU's
  side ([structure.md](structure.md)). On a first prototype, place two pairs
  of 0 ohm footprints that can be fitted straight or crossed, so a swapped
  pair is a resistor change. The compact form is four pads in a square that
  two 0 ohm parts bridge either way; turned 90 degrees, they cross TX and
  RX. On a machine-assembled board that moves the choice from the BOM into
  the placement rotation, and both rotations land on pads, so a 90 degree
  error passes the assembler's preview: state the rotation in the order and
  look at the fitted parts. Put either form between the connector and any
  isolator or one-way buffer; past those the direction is fixed.
- SPI: controller SDO/MOSI to peripheral SDI/MOSI. Some parts label pins from
  their own point of view; read the pin description, not the name. Peripheral
  chip selects get pull-ups.
- Clock outputs and fast lines leaving the MCU get a 22 to 33 ohm series
  resistor footprint at the source (0 ohm if unsure); it tames ringing and EMI
  and gives a place to cut.

## Logic levels

- At every boundary between parts on different rails, compare the driver's
  VOH/VOL with the receiver's VIH/VIL from the datasheets, **with the resistors
  between them counted**. Every pull-up on the line pushes its current through
  the series resistor when the driver pulls low: 3.4 mA through 100 ohm adds
  0.34 V, which broke a servo bus that wants its low under 0.45 V. A correct
  pinout does not show this; only a table of worst-case levels per link does.
- Put an open-drain line's pull-up on the driver's side of a series resistor. On
  the receiver's side, 2.2 kohm against a 1 kohm series resistor leaves the low
  at about 1 V.
- Pull-downs built into modules and chips divide against your series resistor.
  Four stepper modules on one UART, each with a 20 kohm pull-down, behind 1 kohm
  take the high from 3.3 to 2.75 V.
- A 3.3 V output into a 5 V CMOS input fails or is marginal: VIH is 0.7 x VCC,
  3.5 V. WS2812-style LEDs on 5 V are the common case (the data input needs
  70 % of the LED supply). Use a single-gate buffer with TTL thresholds
  (74AHCT1G125, 74HCT family) powered from 5 V, or run the first LED from a
  lower supply.
- A 5 V output into a 3.3 V input exceeds the input's absolute maximum unless
  the pin is 5 V tolerant. ESP32 pins are not. STM32 "FT" pins tolerate 5 V
  only while VDD is present.
- Choose the translator by bus type:
  - push-pull, one direction: 74LVC1T45, SN74LV1T34, 74AHCT;
  - push-pull, bidirectional with a direction pin: 74LVC8T245 family;
  - push-pull, auto-direction (SPI, SD): TXB010x. Not for open-drain buses,
    cannot hold a level against pull-ups or pull-downs below about 50 kohm,
    and needs drivers stronger than about 2 mA (TI SCEA043);
  - open-drain (I2C, 1-Wire, SMBus): TXS0102, PCA9306, or the two-resistor
    BSS138 MOSFET shifter (NXP AN10441).
- With any auto-direction translator, the receiver must not have its own
  pull-up or pull-down fighting it.

### A host computer's header

A 40-pin GPIO header is not always the processor's pins. Read the host's own
schematic for every line you use:

- Some boards put level translators with automatic direction between the SoC and
  the header (SGM4553, TXS0108 and similar, with internal pull-ups of about
  10 kohm). They hold a high with only about 20 uA after a short pulse. A 3.3 kohm
  gate pull-down behind one gives about 1 V at the gate, neither on nor off; and
  its pull-ups lift the pin at boot, when you wanted it low.
- Behind such a pin: pulls of 100 kohm or more, series resistors of tens of
  ohms, little capacitance, and never a direct MOSFET gate or optocoupler LED.
  Use the header's unbuffered pins for reset, power-off and anything that must
  hold a level at boot.
- Check each pin's level from power-on until the driver loads, and whether
  another overlay or alternate function can toggle it. A boot console on a
  UART pin sends bytes to whatever is attached.
- Budget the host's 3.3 V pin; it is often a few hundred mA shared with the
  host itself.

### Unpowered neighbors

- An unpowered chip with a driven input powers itself through its ESD diodes
  (back-powering). Symptoms: an LED glowing from an idle-high UART line, a
  rail that will not go to zero, a part that latches up at power-on. Do not
  drive I/O into an unpowered domain; use parts with partial power-down
  (Ioff) or series resistors.

## Driving loads from GPIO

- Check per-pin and total package current in the datasheet's absolute
  maximum and recommended tables. Plan GPIO loads of a few mA; drive anything
  more through a transistor or MOSFET.
- Indicator LEDs need only 1 to 5 mA with modern parts; compute the resistor
  from the LED's forward voltage at that current (red about 2 V, blue and
  white about 3 V). A blue LED on 3.3 V barely lights.
- MOSFETs: choose by RDS(on) specified at the gate voltage you actually
  drive (2.5 V or 4.5 V on the datasheet), not by threshold voltage. Keep
  VGS within its absolute maximum (often +/-20 V, sometimes +/-8 or 12 V); a
  gate driven from a 24 V rail needs a zener and resistor. Add a gate
  pull-down and a 10 to 100 ohm series gate resistor footprint. The pull-down
  goes on the driver's side of the series resistor: on the gate side a 1 kohm
  and 10 kohm pair throws away 9 % of the gate voltage.
- A gate that must stay off at boot sees the pin's worst-case pull and the
  divider you built, against the FET's lowest threshold (0.65 V for an
  AO3400A at 25 degC, less when hot); one that must be on sees the driver's worst high against the
  highest. Check both ends.
- Every inductive load (relay coil, solenoid, brushed motor) gets a flyback
  diode or TVS across it, oriented to block in normal operation. Check the
  diode's orientation symbol; a backwards flyback diode is a short.

## Unused pins

- **MCU GPIO:** leave unconnected and configure in firmware (output low, or
  input with a pull). Never tie a configurable pin straight to a rail: one
  firmware mistake makes it a short. If a level is needed, tie through a
  resistor. Input-only pins without internal pulls (ESP32 GPIO34 to 39) need
  an external resistor if they can float. Bring spare GPIO to test pads
  ([../bring-up/design-for-bring-up.md](../bring-up/design-for-bring-up.md)).
- **CMOS logic inputs** must never float: a floating input sits near the
  switching threshold, draws extra current and can oscillate (TI SCBA004).
  Tie unused inputs to VCC or GND, directly or through a resistor. Leave
  unused outputs open. On bus transceivers (74x245), tie unused data pins
  through resistors, since the direction can change.
- **Op amps:** configure an unused section as a follower with its
  non-inverting input at mid-supply (TI SBOA204); for amplifiers that are not
  unity-gain stable, use the datasheet's method. Unused comparators follow
  their datasheet.
- **Pins marked NC:** leave unconnected unless the datasheet says to ground
  them; some are bonded internally. **Exposed pads:** connect to the net the
  datasheet names, which is not always ground.
- **Unused outputs of amplifiers and references** may oscillate without a
  load; read the datasheet.

## Buttons and slow inputs

- Button to ground with a pull-up (internal is fine on-board); debounce in
  firmware, or RC plus a Schmitt input if the signal triggers hardware. A
  button on a cable gets a series resistor and ESD protection like any
  connector pin ([protection.md](protection.md)).
- ADC inputs: a small RC at the pin (Espressif suggests 0.1 uF) and a source
  impedance the ADC's sampling allows. A divider on a battery drains it; use
  high values with a capacitor, or switch the divider.

Sources: [MCU and signal notes](../../../sources/schematic/mcu-and-signals.md);
our own boards, 2026 (level budgets, host header translators, reset levels)
