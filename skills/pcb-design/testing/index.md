# Testing a controller PCBA

Use this workflow to collect evidence before an assembly order, then prove
the received hardware. It covers low-voltage mixed-power controller boards.
Mains, high-energy batteries and safety certification require their own
procedures. A completed design review is not a completed bench test.

## Start here

1. Freeze the candidate, requirements and unresolved items in an
   [evidence table](evidence-and-release.md).
2. Before ordering, complete [design review](../review/checklist.md),
   [native CAD checks](../kicad/checks.md), [independent desk review](desk-review.md)
   and [fabrication-output review](../fabrication/outputs.md). Reconcile the
   assembler's [order interpretation](manufacturing.md) and
   [process compatibility](assembly-process.md) against that exact package.
3. Before applying power, qualify the [measurement setup](measurement.md)
   and [instrument limitations](instrument-errors.md), including ground paths.
4. Inspect the received assembly and perform [staged first power-on](../bring-up/first-power-on.md).
5. Test each fitted function, then combinations, transitions and load extremes
   against limits fixed beforehand. Select methods from the table below;
   retain raw observations and failures as well as pass/fail results.
6. After rework, repeat affected tests. Keep [design qualification](qualification.md),
   individual acceptance and production evidence distinct; validate the
   [test system](test-system.md) before trusting automated acceptance.

Select the applicable procedures from the circuit and its requirements.
An absent procedure is untested coverage; record the gap and define the
needed method before claiming a pass.

## Find a method quickly

| Question or symptom | Start with |
|---|---|
| Is this the exact package that was checked? | [Candidate identity and evidence](evidence-and-release.md#identify-the-thing-being-tested) |
| Could the symbol, firmware map or simulation be confidently wrong? | [Independent endpoint audit](desk-review.md#audit-critical-endpoints-independently) and [model qualification](desk-review.md#qualify-simulation-evidence), including [channel models](../layout/signal-integrity.md#qualify-a-channel-model) |
| Are all tolerances and upstream supply demands covered? | [Critical margins](desk-review.md#calculate-critical-margins), [power tree](desk-review.md#propagate-the-power-budget) and [PDN budget](../layout/power-distribution.md#when-a-rail-needs-impedance-analysis) |
| Will the BGA escape fit the actual pad/via geometry? | [Escape preflight](../routing/fanout-and-vias.md#escaping-fine-pitch-parts) |
| Does factory e-test prove the intended circuit? | [Independent connectivity references](manufacturing.md#verify-electrical-test-independence) |
| Does the chosen assembly process fit the parts and test plan? | [Reflow, paste, via treatment and coating](assembly-process.md) |
| Does the uploaded assembly match the selected parts? | [Order and placement reconciliation](manufacturing.md#before-release) |
| Could a hidden joint or mechanical tolerance invalidate inspection? | [Package inspection](manufacturing.md#check-paste-exposed-pads-and-hidden-joints) and [fit](manufacturing.md#verify-mechanical-fit-without-power) |
| Dead rail, current limit or repeated reboot? | [Startup capture](measurement.md#capture-startup-not-only-the-settled-display) |
| A low-resistance region or hot part needs localization? | [Map shorts and opens](fault-localization.md#map-the-path-before-removing-components) |
| Weak joint, low resistance or a questionable fitted value? | [Resistance measurements](measurement.md#measure-resistance-and-contact-quality-deliberately) and [in-circuit access](manufacturing.md#make-test-access-reviewable) |
| Signal changes when probed; decoder and scope disagree? | [Instrument loading](measurement.md#check-whether-the-instrument-changed-the-circuit) and [capture processing](measurement.md#preserve-events-that-processing-can-hide) |
| Works alone, fails with USB, host, motors or longer cables? | [Power states](power-and-interfaces.md#power-state-and-interface-matrix) and [combined demand](power-and-interfaces.md#combined-actuator-demand-and-regulator-stability) |
| Reset, UART echo, missing response or boot-dependent behavior? | [Bus/reset characterization](power-and-interfaces.md#reset-boot-and-bus-startup) |
| Programmer says pass, or recovery works only under a debugger? | [Programming versus execution](firmware-and-recovery.md#prove-programming-and-execution-separately) and [watchdog coverage](firmware-and-recovery.md#test-watchdog-coverage) |
| Analog readings pass calibration but fail in use? | [Actual signal path and sampling](analog-channels.md#exercise-the-actual-path) |
| Protection or lifetime claimed from one reassuring test? | [Fault prerequisites](power-and-interfaces.md#protection-review-before-fault-tests) and [qualification](diagnosis-and-testability.md#define-soak-and-qualification-evidence) |
| Fixture passes intermittently or cannot detect a known defect? | [Challenge the pass](diagnosis-and-testability.md#challenge-reassuring-results) and [tester integrity](diagnosis-and-testability.md#make-the-tester-fail-honestly) |
| Rare reset, cable-sensitive failure or a claimed EMC pass? | [Intermittent capture](environment-and-intermittents.md#capture-normal-use-intermittents-first) and [emissions versus immunity](environment-and-intermittents.md#separate-emissions-debugging-from-immunity) |
| Thermal, humidity or vibration evidence needed? | [Driver-loss budget](../layout/thermal.md#estimate-first) and [environmental methods](environment-and-intermittents.md#distinguish-thermal-cycling-from-soak) |
| Tiny pulse/leakage or fast meter result might be an artifact? | [Instrument error checks](instrument-errors.md) |
| A shutdown, recovery or current pulse looks better than expected? | [Source/load state](instrument-errors.md#verify-source-and-load-states-at-the-dut) and [probe pulse limits](instrument-errors.md#check-current-probe-pulse-limits-and-history) |
| A regulator passes at full load but fails during idle, startup or shutdown? | [Power-component operating states](power-components.md) |
| Clean logic waveforms but wrong physical action or event count? | [Physical peripherals](peripherals.md) |
| Polling, retries or interrupted storage might hide loss of control? | [Firmware robustness](firmware-robustness.md) |
| A tester reports PASS despite missing checks, stale readings or lost records? | [Test-system validation](test-system.md) |
| A station behaves differently after reconnecting adapters? | [Fixture route identity](test-system.md#qualify-the-actual-fixture-path-and-maintenance) |
| X-ray, capacitance or a cleaning attempt appears to clear a latent defect? | [Assembly failure diagnosis](assembly-diagnosis.md) |
| Isolated link fails only with one supply absent or one instrument attached? | [Isolation diagnostics](isolation.md) |
| Driver flags, servo telemetry or holding torque look reassuring? | [Independent actuator evidence](actuators.md) |
| Many passes, a supplier score or a revised part supposedly establish reliability? | [Qualification scope](qualification.md) |

## Stop and resolve

- The actual part, footprint orientation, cable pinout or assembly variant
  cannot be identified.
- A measured or predicted condition exceeds a component's specified limit,
  or the method cannot resolve the margin being claimed.
- Unexpected heating, oscillation, resets, current or output voltage occurs.
  Disable the stimulus, preserve the capture, then isolate the cause.
- The test would require unbounded energy, defeating protection, or applying
  a fault without a rated fixture and a defined stop condition. Write the
  test plan first; a checklist does not authorize hardware operation.

Sources: [measurement and method sources](../../../sources/testing/measurement-and-method.md),
[existing review research](../../../sources/review/),
[existing bring-up research](../../../sources/bring-up/).
