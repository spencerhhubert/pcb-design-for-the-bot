# Firmware robustness tests

Extend [firmware and recovery tests](firmware-and-recovery.md) with the cases
relevant to the deployed protocol, MCU and storage stack. Define allowed
states, deadlines and recovery before testing. Use approved interface
fixtures and safe dummy loads; independently observe electrical outputs.
These methods are engineering synthesis from conditional primary examples,
not evidence that a particular board has passed.

## Transactions and communication loss

Challenge corrupted/truncated frames separately from valid-checksum stale,
duplicated, reordered and wrong-source transactions. Include sequence wrap,
sender restart and lost acknowledgements using harmless commands. Record
transaction identity and independently observed effects. MAVLink packet
counters cannot deduplicate redundant channels; an accepted command need
not be completed. CRC does not prove freshness or exactly-once execution.
Apply the actual protocol's rules. [H01]

Separate complete silence, partial-frame silence, continuous traffic across
buffer boundaries and delayed consumer service. Exercise configured
backpressure and recovery, then require a fresh complete transaction.
Zephyr asynchronous UART timeout starts after a byte; total silence produces
no RX timeout event. Missing replacement buffers stops reception; aborted
TX can be partial. Inspect the selected driver's event contract. [H02]

Identify which traffic refreshes the communication deadline. Stop fresh
control updates while harmless status polling continues, then test silence
and reconnection. Measure external inhibition and rearm behavior. Pololu
G2's optional timeout is disabled by default and valid diagnostic commands
can refresh it; some histories clear on read. Preserve first failure
evidence before polling. These semantics are product-specific. [H04]

## Durable settings and interrupted updates

Locate the actual durable commit. Interrupt before, during and after it;
check allowed complete old/new settings, storage-full and sync/close errors.
littlefs commits updates at sync/close and requires genuine underlying
storage flush. Its mount-failure formatting example is not a retention
policy. Mount success and individual atomic file operations do not prove
an application-wide transaction. Preserve calibration and identity. [H03]

Include ordinary writes, page-full transfers and cleanup under representative
communication/control load. Observe external deadlines during erase and
recovery. ST AN4894 describes uncertain interrupted flash contents, unreliable
ECC detection of interruption, and same-bank execution stalls. Use the exact
MCU supply/timing/errata and recovery initialization. Do not infer storage
atomicity or uninterrupted control from BOR/ECC alone. [H05]

Record bootloader configuration, slot layout and image identities. Cover
interrupted download, swap, first boot before confirmation, confirmation
and rollback. Prove which image executes and a required external function.
MCUboot test/permanent swaps and recovery modes differ. Persistent-data
compatibility with a restored image is an additional application test
(inference), not a bootloader guarantee. [H06]

State interruption granularity. Between-call tests can miss torn physical
writes within a call. Include rollback/trailer/commit phases and compare
simulation assumptions with the flash device. MCUboot issue 1966 reproduced
a partial-magic failure in simulation, without hardware testing; the later
fix is historical evidence for coverage, not a claim of a current universal
vulnerability. [H07]

Verify actual partition map, rollback option, pending-confirmation state
and fallback eligibility. ESP-IDF v6.1/ESP32 distinguishes application-slot
OTA from other partition updates; rollback is disabled by default in that
documentation. Test restart before/after confirmation and restored settings.
Two slots alone do not establish rollback. Security-version restrictions
can prevent fallback; this procedure requires no irreversible eFuse changes. [H08]

## Detached execution and bus completion

Exercise shipping boot and error/logging paths without the debugger. Record
runtime and logging transport; compare external timing with the diagnostic
setup. SEGGER documents semihosting that halts for host I/O and Cortex-M
breakpoint variants that can fault without debug support. Generic handling
can differ. Do not assume all printf calls use semihosting or a host-assisted
test-image pass establishes detached execution. [H09]

Stress SPI bursts alongside representative DMA/interrupt load. Check unique
expected payloads and exact frame counts; compare completion indications
with final clocks/chip-select. Test startup/reset with the peer active,
then require fresh synchronization. ST AN5543 describes DMA completion before
bus completion and instance-specific underruns repeating old data without
an error flag. Use the exact MCU's end-of-transfer procedure. [H10]

Sources: [firmware robustness originals](../../../sources/testing/firmware-robustness.md),
H01–H10. Test cases and acceptance observations are engineering synthesis.
