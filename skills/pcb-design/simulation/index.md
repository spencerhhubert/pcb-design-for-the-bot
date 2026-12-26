# Simulation

ERC, DRC and a careful look at the schematic find wrong connections. They do not find a circuit that is connected as
drawn and behaves badly. A small simulation of one block does, before the order. Do it between the schematic and
placement, while a part is still cheap to change.

## What is worth it

Simulate a block when its behavior depends on time or feedback, when a mistake would damage something, and when the
datasheet gives you the numbers to model it. Blocks, never the whole board.

| Block | The question |
|---|---|
| Power input | How high and how fast does the rail go when a live lead is plugged in, with the shortest and the longest lead? |
| Comparator that switches a load: brake clamp, cutoff, thermostat | Does it switch cleanly or chatter? Where does it trip and let go? |
| Load switch, reverse-polarity transistor | Surge current, and the energy in the transistor while it is half on |
| Open-drain line through a level shifter or a long cable | Rise time and the real low level, with the weakest driver |
| Reset, enable and gate dividers | Voltage at power-up, before any firmware runs |
| Filter with a load, or an amplifier driving a capacitor | Cutoff as loaded, ringing |

Not worth it: a divider or an LED resistor (arithmetic), a regulator the datasheet's own circuit covers (copy the
circuit), and anything whose answer hangs on a number you do not have. Measure that number instead. This folder does not
cover signal integrity, power-plane impedance or heat; for those see [signal integrity](../layout/signal-integrity.md),
[power distribution](../layout/power-distribution.md) and [thermal](../layout/thermal.md).

## Run one

[spice.py](../scripts/boardgen/spice.py) runs a netlist through ngspice and refuses an answer it cannot stand behind.
Copy one of these, both with generic values:

- [hot_plug.py](../../../examples/simulation/hot_plug.py): a live 24 V lead into a board. Ceramics alone peak at 42.8 V.
  A 100 uF capacitor brings that to 24.5 V at its typical resistance and 30.9 V at its worst, over the 28 V limit: the
  corners decide, not the typical case.
- [brake_clamp.py](../../../examples/simulation/brake_clamp.py): a comparator that switches a brake resistor. Without
  hysteresis it chatters at 327 kHz with 0.8 W in the transistor; one resistor brings it to 1 kHz and under 0.05 W.

```bash
export PYTHONPATH=skills/pcb-design/scripts
python3 examples/simulation/hot_plug.py
```

It needs numpy and ngspice: `brew install ngspice`, or `apt install ngspice`. On Ubuntu with KiCad's own packages, apt may
fail because `libngspice-kicad` is installed. Do not force it, which can break KiCad's simulator: unpack the package
into a folder instead (`apt-get download ngspice`, `dpkg -x ngspice_*.deb ngspice`) and set
`NGSPICE=$PWD/ngspice/usr/bin/ngspice`.

## When to believe it

A simulator always gives an answer. In order:

1. **Work the answer out by hand first,** even roughly, and give it to `trusted()`. An overshoot, a time constant or a trip
   voltage takes a line of arithmetic. If the two disagree, find out which is wrong before going on.
2. **Run it again with a finer time step and tighter tolerance.** If a number moves more than a few percent, it belongs to the
   solver, not the circuit. `trusted()` does this for you. Coarse steps can also hide ringing altogether.
3. **Read the log.** ngspice can exit normally after a missing model or a failed measurement. Check that every number
   exists, is finite and covers the time you meant.
4. **Run the corners.** Tolerance, lead length, a ceramic's capacitance at its working voltage, a capacitor's resistance
   cold and old. List what you do not know, give each a low and a high, and run every combination. The worst may lie
   between two ends, so look for that too. Keep one part's value the same throughout a run.
5. **Break it on purpose.** Remove the part that is meant to fix the problem. If nothing changes, the model does not
   contain the problem.
6. **Write down what the model leaves out,** and which way each omission pushes the answer: supply current limit,
   contact bounce, track inductance, self-heating, the module on the socket.
7. **Say it is a prediction** until someone measures it, and name the measurement that would settle it: which point,
   what bandwidth, what number would prove you wrong. Put it in the [bring-up plan](../bring-up/index.md).

## What it will not tell you

A block simulated this way answers a narrow question well. Before relying on one, say which row you are in:

| Good to trust, once it passes the steps above | Trust the trend, not the number | It cannot say |
|---|---|---|
| RC and LC timing, dividers with loads, comparator thresholds and hysteresis, inrush and hot-plug peaks with known parts | Switching losses, ringing at a fast edge, a loop's stability margin, anything built on a typical-only model | Whether a chip's hidden logic, start-up order or protection behaves; what the layout adds; heat; radiated noise; firmware timing; a wrong pinout |
| | A motor, lamp or cable modeled from one or two measured numbers | How the real motor, cable or supply behaves when it is not the one you modeled |

Then sort every open question on the board by what a wrong answer costs:

1. **Cheap to change on the board**: build it and measure.
2. **Not cheap, and the simulation is in the first column**: simulate, keep a margin, confirm at bring-up.
3. **Not cheap, and it is not**: do not let the first order depend on it. Make it testable there: both
   circuits with [a jumper](../bring-up/design-for-bring-up.md#two-ways-on-one-board-a-jumper) or unfitted
   footprints, a place to measure, and a safe default. Or prove it first on a dev board.

The first order of a new design is a test instrument, so an open question may ride on it when it can be
measured there and cannot damage the rest. Write each one down with what to measure and what result means
what. By the order that goes to users, the list is empty.

## Models

- Match a vendor's model to the exact part and package, pin by pin, and check it reproduces one curve from the
  datasheet before using it. Record its file and version.
- Without a vendor model, build the part from its datasheet: a transistor from its threshold, on-resistance and
  capacitances, a comparator from its delay and output swing. Then trust the comparison between two versions of the
  circuit more than the absolute numbers.
- An AC sweep describes small signals only. Clamps, switches and slew need a transient run.
- Some MOSFET models switch self-heating off when the junction temperature is fixed, and most describe a typical part,
  not the limit. Read what the model says it leaves out.

Sources: [desk-review originals](../../../sources/testing/desk-review.md), DV04, DV07, DV08 and DV09;
[ngspice manual](https://ngspice.sourceforge.io/docs.html); [our own boards](../../../sources/our-boards.md). The
examples' numbers are ngspice 36 on their generic values, not measurements.
