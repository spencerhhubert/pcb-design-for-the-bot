# Interconnect and digital-link tests

Apply only to interfaces actually present. Use the
[power-state matrix](power-and-interfaces.md#power-state-and-interface-matrix),
[measurement setup](measurement.md), and exact endpoint specifications.
The methods below are engineering synthesis; observed practitioner failures
are examples, not diagnoses of your board.

## Treat probe-dependent success as a clue

Compare transaction/error counts without the probe to low-capacitance
receiver-side captures. Document probe loading and return connection. Look
for ringing through guaranteed input regions, while recognizing VIH/VIL
are not exact switching thresholds. Change one controlled parameter, then
repeat without the diagnostic probe. Slowing the bit clock does not slow
every edge. SEGGER documents a real SWD double-clocking example. [W01]

Check protocol completeness in parallel: count clocks, verify CPOL/CPHA,
chip-select framing and final-bit hold/update timing. A separate SPI author's
probe-dependent failure ended with a reported early-clock-termination bug.
Probe dependence alone does not select ringing or a termination fix. [W08]

## Reconstruct an I2C hang before clearing it

Trigger on prolonged SDA-low with pretrigger history. Where feasible,
capture SCL/SDA on both sides of buffers/cables and correlate the earliest
extra edge with START and nearby switching. Different filters can let
participants count different clocks. Record the held line, endpoint power
and reset states, recovery action and successful next transaction. Preserve
cause evidence before using [bus recovery](firmware-and-recovery.md#recover-external-buses-if-present). [W02]

For buffered buses, measure low levels, driver handoffs and stretching on
each relevant segment; include enable/READY when the fitted part provides
it. Exercise each endpoint as the low-driving participant. Compare offsets,
accelerators and connection timing with that buffer's documentation. The
TCA9511A's ACK example illustrates a handoff glitch that could be interpreted
as a clock if the analogous event occurred on SCL; it is not a universal
failure of buffered I2C. [W06]

## Budget the actual sampling path

For SPI, capture MOSI against received SCLK at the peripheral and MISO
against controller sampling SCLK. Include outgoing clock delay, slave
clock-to-output, return delay, setup/hold and board delay for the selected
mode. Exercise changing read payloads across permitted corners. A write
pass or the isolator's headline data rate does not establish return-path
margin; the source's half-cycle example is not every SPI implementation. [W03]

For UART, measure transmitted bit periods and use actual receiver sampling
rules with the longest supported frame/parity configuration. Include clock
tolerance and RX settling over the intended conditions. Check transition-rich
and long-run payloads with content and framing/error counts. Clock mismatch
accumulates within a frame; readable terminal text and a universal baud-error
percentage are inadequate acceptance rules. [W04]

## Separate USB function, power and physical quality

Before electrical tests, audit [protocol-specific coupling and the complete
USB topology](../schematic/usb.md#superspeed-coupling).

Declare speed, endpoint transfer type, direction, topology and observation
point. USB electrical methods use speed-specific near/far-end, tier and
fixture arrangements; a high-speed compliance test packet is not ordinary
traffic. Preserve probe/fixture/cable details and evaluate power drop/inrush
separately. Use the applicable USB-IF procedure and equipment for compliance
claims; enumeration is only one functional observation. [W05]

During checked transfers, preserve errors, repeats, resets, duration,
throughput and content results. Use protocol errors to locate corresponding
analog/power captures. Retries can mask marginal operation in transfer types
that support them; sequence/retry rules are not universal across endpoints.
Distinguish expected NAK flow control from corruption, and define limits
from the actual application's requirements. [W09]

For Type-C, exercise the permitted source/cable classes, documented e-marker
status and both orientations. Record CC/attach state, VBUS, advertised
role/current and data behavior separately. A historical Pi4 investigation
showed legacy A-to-C or non-e-marked cable success bypassing an attach defect.
The expanded data matrix is our synthesis, not a result of that article. [W11]

## Establish what a fast-link error test covers

For a fitted SerDes with BERT/PRBS facilities, record pattern, rate, checked
bits, errors, synchronization losses, detector settings and pre/post-FEC
location. Count only bits actually checked with valid synchronization;
exclude gated-off, unchecked or unsynchronized intervals.
Judge lock losses and resynchronizations against their own requirements;
dropping unchecked intervals must not hide failing operation.
Under the documented zero-error Poisson model,
`N >= -ln(0.05) / BER_target` gives a 95% one-sided bound: about 3e12
checked bits for 1e-12. Zero observed errors do not mean zero true BER or
coverage of other operating conditions.

If the PHY exposes documented transmitter settings and controllable receiver
adaptation, follow that PHY's documented tuning procedure. Sweep legal
settings with a representative supported test pattern, reset/re-adapt the
receiver and wait for adaptation to settle before measuring each point.
Choose an interior point of the largest contiguous
passing region and repeat in reverse order.
Investigate fragmented or order-dependent regions. A short tuning sweep
cannot establish a BER below its observation floor.

For GMSL2, distinguish link statistics, video-packet PRBS and delivered-frame
integrity. Challenge the checker with the supported error generator; preserve
read-to-clear and reset-on-relock counter semantics and device-specific
scaling. MAX96716A video PRBS covers only video traffic. Check source clock,
link lock, each pipe's lock, stream mapping and actual frames separately;
lock alone does not establish valid content. Record cable, PoC, clock and
direction for margin tests. EVK examples are not product limits.

## Verify harness coverage separately

With the harness disconnected, check the connector map, intended pairing
and shield structure. Point-to-point continuity can miss split pairs or a
bypassed inline component. Challenge the tester with known opens, cross-net
shorts and appropriate component bypasses. Record intermittent-scan cadence
and detection limits. Connect electronics only when every applied stimulus
is permitted by those devices. A harness pass does not establish live link
integrity. [W07]

Retain terminal, wire, tooling and application-specification identities.
Combine the specified visual/crimp-height, resistance and designated-sample
pull checks; check housing retention as a separate interface. Pull force can
miss over-crimping, while height alone misses other defects. Do not use a
assembly you intend to use for destructive qualification or substitute a hand tug for
the specified procedure. [W12]

Before continuity testing, confirm approved contact locations, probe geometry,
alignment and travel for the exact connector. An oversized, sharp or off-axis
tip can damage plating or spread a female terminal. Use suitable mating
adapters or specified probes. Check fixture pins for damage/sticking before
further units; preserve probing history when investigating later intermittency.
Molex's model-specific dimensions are not generic probe sizes. [W13]

Inspect each terminal's position and, where fitted, primary/secondary locks
before and after permitted mating with final wire routing, ties and strain
relief. Tight wire dress can restrict contact float and cause stubbing/back-out.
Resolve resistance rather than forcing terminal-position assurance (TPA)
closed; it is not a seating tool. A housing click or continuity pass does not
establish every terminal's position. Apply exact connector criteria. [W14]

## Check common-mode voltage on differential links

If RS-485, CAN or another differential link exists, measure differential
voltage and each conductor relative to receiver-local common using rated
instrumentation. Compare common-mode and differential excursions with the
actual transceiver limits during representative switching/power states.
Record shield/reference wiring and instrument-created returns. Good
pair-to-pair amplitude alone does not establish a valid receiver input. [W10]

Sources: [interconnect originals](../../../sources/testing/interconnects.md), W01–W14;
[serial-link manufacturer methods](../../../sources/testing/primary-sources.md).
