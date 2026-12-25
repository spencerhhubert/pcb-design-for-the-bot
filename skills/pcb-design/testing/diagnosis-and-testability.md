# Diagnosis and testability

Use [first power-on](../bring-up/first-power-on.md) for staged energization and [design for bring-up](../bring-up/design-for-bring-up.md) for access. Define the test plan before freezing the layout.

## Make faults observable

- Map each required function and plausible assembly fault to a stimulus, observation point, numeric acceptance limit, and access method. Mark uncovered faults explicitly. An internal MCU loopback does not test the connector, cable, output driver or receiver beyond it. [C06]
- Treat a digital high/low pass as logic connectivity evidence. It does not measure pull/series resistance, drive margin, edge rate or analog accuracy. If using boundary scan, verify device support and inspect the models behind its reported coverage. [C25]
- Probe at the external connector when verifying that path. Drive outputs into representative loads; stimulate inputs through their actual conditioning. Check both logic states and both communication directions. A register read verifies less than an end-to-end transaction. [C14, C18]
- Provide power, reference ground, reset, programming and recovery access. Place pads, tooling features, support points and component clearance to the chosen fixture's tolerances. Agree probe diameter, force, stroke and alignment with its maker; do not treat generic pad dimensions as a fixture specification. [C03]
- Make diagnostic I/O operations repeatable and expose a synchronized trigger when timing matters. Preserve reset/watchdog causes so automatic recovery cannot turn repeated crashes into an apparently steady heartbeat. Self-tests depend on working CPU, power, clock and memory; silence needs independent observations. [C17]
- Give power branches isolation/current-measurement access. Check that fixture drivers cannot contend with onboard devices sharing the programming or serial interface. Hold other bus drivers in a specified inactive state. [C03, C07]

## Separate design, assembly and final-product evidence

- Prototype characterization establishes operating limits and corner cases. Production screening detects missing, wrong, open, shorted or misassembled parts on each unit. Environmental/lifetime qualification needs its own sample plan; a short functional pass cannot establish it. [C16]
- Verify final connectors and peripherals after operations that can introduce faults: depanelization, manual soldering, cable insertion and enclosure assembly. Test pads can bypass the very connector that needs testing. [C08, C14]
- Retain test points needed for production and repair. A working prototype establishes neither the next unit's assembly quality nor the ability to diagnose returns. [C07]
- Keep test firmware and the shipping image identifiable. If using a separate test image, program and verify the shipping image, cold-start it and check a representative external transaction before release. If using an application test mode, explicitly test its entry, exit and safe output state. [C06, C13]

## Define soak and qualification evidence

- Choose the failure mechanism first. Specify supply, workload, output duty cycle, ambient/enclosure, monitored values, limits, pre/post measurements and stop conditions. Select duration from that purpose; an idle soak exercises idle conditions. No generic burn-in duration qualifies a board. [C28]
- Predeclare sample selection, lot/revision, sample size, end rule and confidence objective. A few passing units do not establish a population's lifetime distribution or the condition of untested units. Keep production acceptance separate. [C26]
- Record actual observation time per unit, exact failure time or readout interval, surviving units, withdrawals and reasons. A survivor is right-censored at its last observation, not proven to last beyond it. Do not credit planned hours that were not run. [C27]
- Infer field life from accelerated stress only with a justified model for the relevant failure mechanism and use conditions. Do not borrow another product's temperature acceleration factor. Screening weak units and estimating wear-out life answer different questions. [C26, C28]
- Zero failures does not establish infinite MTBF. A constant-rate exponential/HPP model provides only a one-sided bound; first justify that model and the sampling/censoring assumptions before using its equations. [C27]

## Challenge reassuring results

- Measure disabled-state current and output voltage before and after each enabled-output test. A lower-bound check on total supply current can pass because another output is stuck on. Exercise one channel at a time and observe unselected channels for cross-coupling; define limits from the actual load and switching circuit. [C22]
- Challenge a digital input check with the probe disconnected. A fixture pull-up can make an open contact look like a valid high. Require distinguishable commanded states and explicit contact verification where needed. [C20]
- Replace subjective continuity indicators with a numerical resistance or loaded voltage-drop limit when resistive joints matter. A series-chain test can screen total contact resistance efficiently, but needs separate short/isolation coverage and cannot identify the offending contact. See [measurement methods](measurement.md). [C16]
- Before reverse-power or other fault tests, map fixture ground, shield, programmer and host connections using [measurement methods](measurement.md). An unnoticed second return can short the station or bypass the protection being tested. [C21]

## Make the tester fail honestly

- Follow [evidence recording](evidence-and-release.md). Preserve every failed, aborted and reworked attempt against one persistent unit identity; keep release status separate. Retries must not erase intermittency. [C01, C02, C06]
- Require every mandatory step to complete before release. Clear the previous unit's result at insertion/start; a timeout, lost instrument, missing log or interrupted sequence must not leave a pass indication. [C01]
- Validate the fixture with independently characterized passing units and deliberately introduced, safe known faults or fault-emulation adapters. Verify that each intended fault actually fails the corresponding step. A golden unit passing proves the tester can pass that unit; it does not establish defect coverage or correct limits. [C20]
- Keep contacts aligned and supported; inspect/replace worn probes and cables. If a failure changes after reseating, log both attempts and distinguish contact trouble from DUT intermittency before disposition. [C03, C04]
- Version the diagnostic command protocol and parser with the test. Preserve command behavior and output format across firmware changes or update and revalidate both ends together. [C13]
- Keep a representative spare/development tester. Validate test-order, firmware, limits and software changes there before changing production. Track station-specific and first-attempt failures so a bad probe does not masquerade as a board-process shift. [C01]

## Fixture examples to adapt

Use the [original fixture sources](../../../sources/testing/practitioner-failures.md)
for construction details; their successful demonstrations do not define this
board's limits or fault coverage.

| Need | Examples |
|---|---|
| Aligned, retained pogo access | Adafruit's staged jig [C11]; LowPowerLab's two-board alignment and explicit target supply [C12] |
| Programming without soldered headers | COPXIE's printed base/probe holder [C29] |
| A physical load in the fixture | OpenThings' switched resistor [C19]; Source Robotics' motor-controller fixture [C05] |
| Separate product functions | Dygma's programming, LED and RF/power checks [C15] |

## Diagnose before changing hardware

- Freeze a failing setup and record its supply mode, cables, firmware, load and symptom before reseating or reflowing. Change one variable; repeat the observation. A temporary recovery after reflow or cleaning does not prove a solder defect. [C08]
- For lot-specific or unexplained component failures, retain supplier, purchase and lot records alongside electrical evidence. Investigate provenance without declaring a counterfeit from symptoms alone. [C23]
- Compare the same measured nodes on multiple units with the same setup. Use a known-good unit as a differential aid while retaining datasheet-derived limits; common design errors can exist in both. [C24]
- Trace connector pin numbers from the actual mating face through symbol, footprint, copper and cable. Recheck the complete mapping after a fix; two individually plausible mirror/swap corrections can cancel or create another error. [C08, C10]

Sources: [practitioner failures and fixture evidence](../../../sources/testing/practitioner-failures.md), especially C01-C03, C06, C08, C13-C17 and C20-C28. The tester acceptance rules are a conservative synthesis; they are not a claim of measured coverage for a particular board.
