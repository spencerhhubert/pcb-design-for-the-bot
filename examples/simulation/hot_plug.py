"""Plugging a live 24 V lead into a board. The lead's inductance and the board's ceramics ring to nearly twice the
supply; an electrolytic with some resistance of its own stops it. Too little resistance rings and too much lets the
spike past, so a capacitor that is fine at its typical value fails at its worst one: every corner of what we do not know
is run, the lead's length and the electrolytic's resistance.

    PYTHONPATH=skills/pcb-design/scripts python3 examples/simulation/hot_plug.py

Generic values, not a real board's. Left out: the supply's own limit (it can only help), contact bounce, the board's
load, and a ceramic's capacitance falling as its voltage rises (which makes the peak higher)."""
import itertools
import math

from boardgen.spice import slope, trusted

SUPPLY = 24.0
LIMIT = 28.0            # what the parts on the bus stand
CERAMIC = 8e-6          # what is left of the bus's ceramics at 24 V
CERAMIC_R = 5e-3
LEAD_R = 0.05


def board(lead_l, bulk_c=None, bulk_r=None):
    bulk = f'Cbulk bus mid {bulk_c} ic=0\nRbulk mid 0 {bulk_r}' if bulk_c else ''
    return f"""
Vsupply live 0 {SUPPLY}
Rlead live a {LEAD_R}
Llead a bus {lead_l} ic=0
Cceramic bus b {CERAMIC} ic=0
Rceramic b 0 {CERAMIC_R}
{bulk}
"""


def measure(waves):
    bus = waves['v(bus)']
    return {'peak': float(bus.max()), 'slope': slope(waves['time'], bus, 100e-9) / 1e6}


def peakByHand(lead_l):
    """A series R, L and C stepped to SUPPLY overshoots by exp(-pi x / sqrt(1 - x^2)), x its damping ratio."""
    x = (LEAD_R + CERAMIC_R) / 2 * math.sqrt(CERAMIC / lead_l)
    return SUPPLY * (1 + math.exp(-math.pi * x / math.sqrt(1 - x * x)))


def worstCorner(name, bulk_c, resistances):
    print(f'{name}, {min(resistances)} to {max(resistances)} ohm:')
    worst = 0, ''
    for lead_l, bulk_r in itertools.product((0.3e-6, 1e-6, 2e-6), resistances):
        found = trusted(board(lead_l, bulk_c, bulk_r), ['v(bus)'], 200e-6, 40e-9, measure)
        corner = f'lead {lead_l * 1e6:.1f} uH, {bulk_r} ohm'
        print(f'  {corner}: peak {found["peak"]:.1f} V, {found["slope"]:.1f} V/us')
        worst = max(worst, (found['peak'], corner))
    print(f'  worst, {worst[1]}: {"under" if worst[0] < LIMIT else "OVER"} the {LIMIT:.0f} V limit')
    return worst[0]


def main():
    bare = trusted(board(1e-6), ['v(bus)'], 100e-6, 40e-9, measure, hand={'peak': (peakByHand(1e-6), 0.03)})
    print(f'ceramics alone: peak {bare["peak"]:.1f} V (by hand {peakByHand(1e-6):.1f}), {bare["slope"]:.1f} V/us')
    worstCorner('100 uF, general purpose', 100e-6, (0.1, 0.3, 0.6))
    return worstCorner('220 uF, low impedance', 220e-6, (0.08, 0.15, 0.3)) < LIMIT


if __name__ == '__main__':
    raise SystemExit(0 if main() else 1)
