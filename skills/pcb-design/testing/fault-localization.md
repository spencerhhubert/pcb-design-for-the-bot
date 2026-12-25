# Localize shorts and opens

Use this after [first-power inspection](../bring-up/first-power-on.md).
Record the failing setup before altering it; preserve the original symptom
and compare equivalent nodes on a characterized board where available.

## Establish the test envelope

Remove external sources, programmers, batteries and attached loads; discharge
stored energy and verify residual voltage before resistance measurements.
Use [measurement methods](measurement.md) for Kelvin connections, contact
errors and thermal EMFs. Low resistance alone does not identify a faulty
component: fitted semiconductors and parallel paths remain part of the reading.

Before any injection, apply the source, stored-energy, partial-power and
backfeed controls in [power and interfaces](power-and-interfaces.md), especially
P16. Set voltage, current, duration and cutoff from the actual rail, every
reachable device and conducting path. Unknown limits or uncontrolled return
paths mean stop. Do not inject through an unidentified MCU or interface pin.
Disable the stimulus and verify discharge before connecting or repositioning
source leads; characterize turn-on behavior separately.

Distinguish a persistent unpowered low-resistance path from excessive current
that appears only when powered. The latter includes normal load current;
a power-off measurement cannot exclude it. [F02]

## Map the path before removing components

1. Confirm the suspect nets against copper and component terminals. Mark
   accessible rail/return pairs and branches on a board image.
2. With a suitable four-wire meter, compare rail-to-return resistance at
   successive accessible decoupler locations using repeatable contacts.
   Huntron demonstrated a minimum at a seeded short on one populated board.
   Treat the minimum as a search region, not proof that its capacitor failed
   or that arbitrary planes have a unique minimum. [F01]
3. If a justified bounded stimulus is needed, follow voltage drops along
   unbranched trace segments. Account for copper resistance and probe spacing;
   unequal drops on different copper do not directly compare current.
   Multiple return paths require interpretation. [F02]
4. Where accessible traces form a simple path, probe adjacent nodes on both
   suspect nets and correlate changes with their physical adjacency. Use the
   resulting region to guide inspection rather than random removal. EDN's
   illustrated method is useful, but its numerical source recipe is
   inconsistent and is not an instruction here. [F03]
5. If surrounding gradients are zero, check whether the source connects
   directly across the fault; moving a source connection can create a
   measurable track path. Do not increase current simply because the meter
   cannot resolve a gradient. [F02]

For a suspected open decoupler, specialist AC track-current tracing can detect
a missing branch contribution when topology and sensitivity permit. Total
parallel capacitance alone cannot locate that open. [F02]

## Escalate with an explicit hypothesis

For inaccessible or very low-resistance planes, consider specialist magnetic
AC current tracing. ADI describes a successful firsthand case; source/return
field cancellation and direct lead coupling affect interpretation. Its
published source settings are not safe defaults for a populated board. [F05]

Use [thermal measurements](measurement.md#interpret-thermal-images-as-surface-measurements)
to locate dissipation, then trace the electrical path. A reported hot diode
led to a wrongly installed downstream regulator; the heated part was a clue,
not automatically the culprit. Preserve electrical corroboration before
replacement. [F04]

Sources: [F01–F05 fault-localization evidence](../../../sources/testing/fault-localization.md).
No universal injection voltage/current or resistance threshold is implied.
