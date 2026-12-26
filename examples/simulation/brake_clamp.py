"""A brake clamp: motors slowing down push current back into a 24 V bus, and a comparator switches a resistor across it
before the voltage climbs too far. Without hysteresis it switches as fast as its own delay allows, and the transistor
spends its life half on; one resistor from the output to the reference fixes it. ERC, DRC and a careful look at the
schematic all pass the bad one.

    PYTHONPATH=skills/pcb-design/scripts python3 examples/simulation/brake_clamp.py

Generic values, not a real board's. The comparator is a plain one (1 us of delay, a push-pull output) and the
transistor a simple model with its two capacitances, so read the answer as "chatters" or "does not", and the watts as
one version against the other."""
from boardgen.spice import average, edges, trusted

BUS_C, BUS_R = 470e-6, 0.05     # the bus's electrolytic and its resistance
PUSHED_BACK = 1.0               # amps from the motors
BRAKE = 10.0                    # ohms
TOP, BOTTOM = 97.6e3, 10e3      # the divider that watches the bus
REFERENCE, REFERENCE_R = 2.5, 10e3
LOGIC = 5.0
HYSTERESIS = 330e3
LIMIT = 28.0


def clamp(hysteresis):
    """HYSTERESIS: ohms from the inverted output to the reference, or None."""
    feedback = f'Rhyst inv ref {hysteresis}' if hysteresis else ''
    return f"""
Imotors 0 bus {PUSHED_BACK}
Cbus bus c {BUS_C} ic=26
Rbus c 0 {BUS_R}
Rtop bus sense {TOP}
Rbottom sense 0 {BOTTOM}
Csense sense 0 100p ic=2.42
Vref source 0 {REFERENCE}
Rref source ref {REFERENCE_R}
* the comparator: a steep gain, then its delay as three equal steps
Bgain g0 0 V = 2.5 + 2.5 * tanh(2000 * (V(sense) - V(ref)))
R1 g0 g1 3.3k
C1 g1 0 100p ic=0
R2 g1 g2 33k
C2 g2 0 10p ic=0
R3 g2 g3 330k
C3 g3 0 1p ic=0
Bout out 0 V = 2.5 + 2.5 * tanh(4 * (V(g3) - 2.5))
Binv inv 0 V = {LOGIC} - V(out)
{feedback}
Rgate out gate 100
Mbrake drain gate 0 0 nfet
Cgs gate 0 700p ic=0
Cgd gate drain 60p
Rbrake bus drain {BRAKE}
.model nfet NMOS(LEVEL=1 VTO=1.8 KP=20 LAMBDA=0.01)
"""


def byHand(hysteresis):
    """The two bus voltages it switches at, and how often: the bus's capacitor charged by the motors between them, then
    emptied by the resistor less the motors."""
    high, low = ((REFERENCE * hysteresis + end * REFERENCE_R) / (hysteresis + REFERENCE_R) * (1 + TOP / BOTTOM)
                 for end in (LOGIC, 0))
    charge = BUS_C * (high - low)
    return high, 1 / (charge / PUSHED_BACK + charge / ((high + low) / 2 / BRAKE - PUSHED_BACK)) / 1e3


def measure(waves):
    time, late = waves['time'], waves['time'] > waves['time'][-1] / 2      # once it has settled
    drain = waves['v(drain)']
    amps = (waves['v(bus)'] - drain) / BRAKE
    span = time[late][-1] - time[late][0]
    return {'kHz': len(edges(time[late], waves['v(out)'][late], 2.5)) / span / 1e3,
            'watts': average(time[late], (drain * amps)[late]), 'peak': float(waves['v(bus)'].max())}


def main():
    high, often = byHand(HYSTERESIS)
    signals = ['v(bus)', 'v(drain)', 'v(out)']
    bad = trusted(clamp(None), signals, 4e-3, 40e-9, measure)
    good = trusted(clamp(HYSTERESIS), signals, 12e-3, 100e-9, measure, hand={'peak': (high, 0.02), 'kHz': (often, 0.2)})
    for name, found in (('no hysteresis', bad), (f'{HYSTERESIS / 1e3:.0f}k of hysteresis', good)):
        print(f'{name}: switches at {found["kHz"]:.1f} kHz, {found["watts"] * 1e3:.0f} mW in the transistor, '
              f'bus peak {found["peak"]:.1f} V')
    print(f'by hand, with hysteresis: {often:.1f} kHz, bus peak {high:.1f} V')
    return good['kHz'] < 10 and good['peak'] < LIMIT


if __name__ == '__main__':
    raise SystemExit(0 if main() else 1)
