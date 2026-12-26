"""Run a circuit through ngspice and refuse an answer that cannot be trusted. See simulation/index.md.

    from boardgen.spice import trusted, slope
    found = trusted(deck, ['v(bus)'], stop=200e-6, step=20e-9,
                    measure=lambda w: {'peak': w['v(bus)'].max(), 'slope': slope(w['time'], w['v(bus)'], 50e-9)},
                    hand={'peak': (46.0, 0.10)})

DECK is the netlist without its title, .tran and .end lines. trusted() runs it at STEP, then at a quarter of it with a
hundred times tighter tolerance, and stops with an Untrusted error when a run fails or ends early, a number is missing
or not finite, the two runs differ by more than AGREE, or a number is further from your hand calculation than the
fraction you gave it. None of that says the model is right: only that this is what the model does.

Needs numpy and ngspice (set NGSPICE when it is not on the PATH)."""
import math
import os
import re
import subprocess
import tempfile
from pathlib import Path

import numpy

NGSPICE = os.environ.get('NGSPICE', 'ngspice')
AGREE = 0.03    # how far a number may move when the time step is cut to a quarter
TROUBLE = re.compile(r'timestep too small|singular matrix|no convergence|aborted|unknown (subckt|model|device|parameter)|'
                     r'no such (vector|function)|undefined|syntax error|^\s*error', re.I | re.M)


class Untrusted(Exception):
    pass


def run(deck, signals, stop, step, tolerance=1e-3):
    """One transient run from the deck's own starting values (ic=): {'time': array, signal: array, ...}."""
    with tempfile.TemporaryDirectory() as folder:
        out = Path(folder) / 'waves.txt'
        control = ['.control', 'set wr_singlescale', 'set numdgt=10', 'run', f'wrdata {out} ' + ' '.join(signals), 'quit',
                   '.endc']
        path = Path(folder) / 'deck.cir'
        path.write_text('\n'.join(['* made by boardgen.spice', deck.strip(), f'.options reltol={tolerance:g}',
                                   f'.tran {step:g} {stop:g} 0 {step:g} uic',
                                   *control, '.end', '']))
        try:
            result = subprocess.run([NGSPICE, '-b', str(path)], capture_output=True, text=True, timeout=300)
        except FileNotFoundError:
            raise Untrusted(f'{NGSPICE} not found: install ngspice, or set NGSPICE to its path')
        log = result.stdout + result.stderr
        trouble = TROUBLE.search(log)
        if trouble or not out.exists():
            at = log.rfind('\n', 0, trouble.start()) + 1 if trouble else max(0, len(log) - 600)
            raise Untrusted('ngspice did not finish cleanly:\n' + log[at:at + 600].strip())
        rows = numpy.loadtxt(out, ndmin=2)
    if rows.shape[1] != len(signals) + 1:
        raise Untrusted(f'asked for {len(signals)} signals, got {rows.shape[1] - 1}')
    if rows[-1, 0] < stop * 0.999:
        raise Untrusted(f'the run ended at {rows[-1, 0]:g} s of {stop:g} s')
    return {'time': rows[:, 0], **{name: rows[:, i + 1] for i, name in enumerate(signals)}}


def trusted(deck, signals, stop, step, measure, hand=None):
    """The numbers MEASURE reads from the finer of two runs, once they have passed the checks above."""
    coarse, fine = (measure(run(deck, signals, stop, *how)) for how in ((step,), (step / 4, 1e-5)))
    for name, value in fine.items():
        if not (math.isfinite(value) and math.isfinite(coarse[name])):
            raise Untrusted(f'{name} is {value}')
        if abs(value - coarse[name]) > AGREE * max(abs(value), abs(coarse[name])):
            raise Untrusted(f'{name} depends on the time step: {coarse[name]:.4g} at {step:g} s, {value:.4g} at '
                            f'{step / 4:g} s. Take a smaller step')
    for name, (expected, within) in (hand or {}).items():
        if abs(fine[name] - expected) > within * abs(expected):
            raise Untrusted(f'{name} is {fine[name]:.4g} and by hand {expected:.4g}: one of them is wrong')
    return fine


def slope(time, wave, window):
    """The steepest change over WINDOW seconds, per second."""
    return float(numpy.max(numpy.abs(numpy.interp(time + window, time, wave) - wave)) / window)


def edges(time, wave, level):
    """The times WAVE rises through LEVEL."""
    above = wave > level
    return time[1:][above[1:] & ~above[:-1]]


def average(time, wave):
    return float(numpy.sum((wave[1:] + wave[:-1]) / 2 * numpy.diff(time)) / (time[-1] - time[0]))
