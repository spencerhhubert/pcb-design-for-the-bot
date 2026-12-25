# Firmware and recovery tests

Separate programming evidence, application execution and recovery evidence.
Use the [evidence record](evidence-and-release.md) and existing
[power/interface procedure](power-and-interfaces.md) for startup, reset
domains, partial power and pin behavior. Define acceptable output states and
recovery deadlines before physical tests. No checklist substitutes for the
exact MCU, SDK, programmer and external-device requirements.

The test sequence below is engineering synthesis. Cited manuals establish
particular tool behavior, not that any board has passed.

## Prove programming and execution separately

Record board identity, programmer/version/configuration, image digest,
storage address/range, erase scope, verification method/result and final
run/reset operation. Preserve failure logs before retrying. Confirm the
record belongs to the intended target, especially with multiple boards
connected. A memory comparison is evidence of stored content; require a
separate application response after release.

- **OpenOCD:** the documented programming helper resets and halts for
  initialization. Post-write verification requires `verify`; reset-run
  requires `reset`. The separate `preverify` check can skip writing matching
  contents. Inspect initialization scripts and the actual command
  rather than assuming the helper performed every stage. [FW04]
- **picotool:** load verification and execution are separate options.
  Execution uses a boot-ROM reboot; verify can cover a restricted range and
  BIN files need the intended address. Record target selection and whether
  the operation leaves application or tool-access mode. Do not accept a
  BOOTSEL response as application execution. [FW05]
- **SEGGER J-Flash:** in the documented Production Programming defaults,
  verification is enabled but Start application is disabled; that Flasher
  start operation requires the reset connection. Manual Program assumes
  erased flash and differs from Program & Verify. Inspect saved project
  options and the operations actually logged. [FW06]

After release, obtain the intended build identity and a functional response.
Then test normal power-on through production cabling without depending on
programmer initialization or a RAM/debug start. Keep cold boot, warm reset,
MCU-only reset and any required peripheral reset as distinct cases. Carry
powered external-device state into the relevant warm-reset case. Restore
and verify the final shipping image after diagnostic firmware.

## Check debug influence

Record debugger attachment, halt state and peripheral-freeze configuration.
Qualify normal recovery while freely running under production conditions;
repeat independently of the debugger after establishing the intended clean
power/reset baseline.

STM32 AN4989 documents configurable timer/watchdog counting at breakpoints,
PWM continuing during CPU halt, and retained DBGMCU settings across reset.
For STM32, check these settings explicitly; a debugger reset can retain an
altered environment. Other MCUs require their own documented behavior. [FW03]

For an intentional halt test, observe enable/PWM/control signals at the
physical interface. A stopped program counter does not establish the
application's required electrical state. Define expected behavior before
halting an actuator controller; keep the load mechanically safe and energy
bounded under the physical test plan.

## Test watchdog coverage

Use a bounded diagnostic hook to omit watchdog feeding, then observe reset
and recovery. Raspberry Pi's original example demonstrates intentional feed
omission; its demonstration timeout is not a product requirement. [FW02]
The example also pauses the watchdog during debugging; record the deployed
pause setting and verify the freely running application. [FW02]

Also stall required application work while periodic interrupts can still
run. Check whether the actual health/feed logic detects that failure, not
just whether the timer expires when all feeds are removed. A watchdog can
remain fed despite faulty program/data state; gate feeding on the required
health checks. Do not transfer legacy DS80C320 timing or clock behavior to
other MCUs. [FW07]

Record stimulus, timeout configuration, measured time to electrical
inhibition, reset evidence and functional recovery. A reboot banner or
heartbeat alone does not establish output behavior or complete task
coverage. See [reset/PIO evidence](power-and-interfaces.md) for the selected
MCU; do not infer external-device reset from a CPU status flag.

## Recover external buses, if present

For I2C only, test MCU-only reset during an active transaction with
peripherals still powered. Require bounded recovery and a fresh successful
transaction. UM10204 distinguishes stuck SCL, recommending device reset/power
recovery, from stuck SDA, for which it specifies nine clocks followed by
reset/power recovery if needed. Match the actual devices' requirements. [FW08]

Keep SDA-held and SCL-held faults distinct. Use only rated, open-drain-compatible
fault emulation in the physical test plan; clock pulses cannot clear a
physical short. This procedure is conditional on an I2C bus existing and is
not a UART or servo recovery recipe.

Sources: [firmware/recovery originals](../../../sources/testing/firmware-and-recovery.md),
FW02–FW08. Acceptance phases and fault coverage are engineering synthesis.
