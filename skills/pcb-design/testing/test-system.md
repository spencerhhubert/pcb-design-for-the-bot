# Validate the system that declares a pass

Use with [evidence and release](evidence-and-release.md) and
[fixture coverage](diagnosis-and-testability.md). This page concerns the
measurement and acceptance system, including its software. Qualify its
failure paths before trusting production results.

## Establish measurement capability and decision rules

Study repeated measurements across representative units, operators,
stations/configurations and days; repeat normal reconnection handling.
Separate repeatability from reproducibility. Trend a stable check artifact's
numeric results, and investigate both artifact and station when they shift.
Do not automatically recenter around a changed golden unit. [Q01][Q02]

Label each GRR ratio's denominator: variance contribution, study variation
and tolerance ratios are different quantities. Inspect operator-by-part
interaction and retain model settings. A convenient aggregate percentage
can conceal a handling-dependent problem. [Q16] Report uncertainty in the
GRR estimate and choose the study's information target in advance; one
small-study point estimate does not precisely establish capability. [Q17]

Before release measurements, define product tolerance, measured acceptance
limits, uncertainty and the decision rule, including allowed outcome states.
Specific risk for a result differs from global risk requiring a population
model. Any guard band must fit the application and existing prescribed rule;
do not import a multiplier or equate every uncertainty overlap with a
defective unit. [Q03]

## Prove that the instrument acquired the requested result

Follow the instrument's exact arm/trigger/completion contract. Completion
can mean armed in one state and acquired in another. Verify requested
settings, fresh data, expected count and status; completion does not prove
analog settling or error-free execution. Save errors before clearing them.
A successful write, arbitrary sleep or empty queue after a clear is not
sufficient evidence. Never assume a generic reset establishes safe outputs. [Q04]

Validate response schema, relevant status and model-specific sentinels before
applying limits. The E4982A can return finite `9.9E37` for overload; a
lower-bound-only numeric check could falsely accept it. Enabled fields change
response layout. `FETCh?` returns the latest result rather than triggering
a new one, and list-mode Rdc repeats one acquisition. Do not count repeated
fields as independent measurements or transfer this mapping to other models. [Q12]

Force a timeout, then test a characterized good unit without restarting the
application. Measure actual timeout and recovery behavior. A firsthand FCT
report describes later calls returning almost immediately after an initial
timeout; its cause was unresolved. Treat this as a recovery challenge, not
a repair prescription or proof that the DUT caused the failure. [Q05]

## Make required coverage and saved evidence gate release

Audit each mandatory measurement's validator, expected points and authorized
exceptions. A framework's aggregate PASS can intentionally allow optional
or exempt results. In the inspected OpenHTF version, finalization precedes
output callbacks and their exceptions are caught. Require confirmed durable
evidence separately; challenge missing data, disabled checks, unexpected skips
and failed report/upload callbacks. These are product acceptance requirements,
not claims that framework options are defects. [Q13]

Exercise nested/parallel failure, unexpected reboot and cleanup failure.
An always-run teardown can still fail without blocking later teardown steps;
it is not proof of successful persistence. Confirm that required saved
results gate release wherever upload is scheduled. Record which preparation
and DUT state a retest repeats. [Q07]

Challenge abort during the longest acquisition or blocking module and show
bounded return to the required safe state. Some frameworks wait for the
module to return unless it cooperates. Keep raw measurements and execution
errors distinct, and preserve applied limits. Revalidate module unload/state
lifetime changes; a stop button alone does not prove hardware shutdown. [Q08]

## Qualify the actual fixture path and maintenance

Before stimulus, validate each adapter's electrical role against its recorded
unique identity or controlled hub topology. Challenge reboot, replug,
replacement and swapped ports using disconnected/dummy routes. Fail missing
or ambiguous mappings. Shared VID/PID, enumeration order or a stable symlink
alone need not identify the intended electrical interface. Record the verified
route and replacement policy; topology binding also requires controlled
wiring. [C30]

Correlate direct and automated paths on the same units before accepting a
new mux, cable or fixture. Preserve route identity and disagreements.
One reported Ethernet compliance setup passed directly and failed through
a mux, without confirmed cause. Successful control traffic does not prove
the inserted path preserves the waveform being graded. [Q06]

Check the grader before using it to assess other station resources, then
exercise actual stimulus, switching and measurement routes. Instrument
internal self-test is not end-to-end fixture verification. Record route and
contact behavior over use. A commercial self-test architecture is an example,
not independent validation of its accuracy or permission to apply contact
wetting current to an arbitrary DUT. [Q09]

Base contact maintenance on the actual environment, resistance trends,
insertion history and controlled comparison before/after maintenance.
Separate contact fallout from DUT defects and recheck the station afterward.
Semiconductor-socket cleaning studies do not establish PCB pogo-pin
intervals, consumables or transferable yield gains. [Q11]

## Challenge faults that the pass could conceal

For an appropriate safe digital model, hold each challenged input low and
high in separate runs and confirm that the expected check fails. Merely
toggling both states does not prove fault observability. Record the physical
mechanism represented; simulated stuck-at coverage does not automatically
establish how a real open behaves. [Q14]

Where relevant, challenge bounded finite series or leakage resistance across
meaningful operating states, as well as hard open/short cases. Verify the
detection transition, actual functional response and recovery. Detecting
a disconnected cable does not establish coverage of a degrading contact.
Derive resistance, current and dissipation limits from this circuit. [Q15]

Define yield denominators and separate completed pass/fail, aborted and
station-invalid attempts. Preserve raw aborted records even when excluding
them from one metric. Challenge multi-socket failures, logger filters and
upgrades. A cleaner dashboard after filtering does not establish better
boards; batch termination can change who enters the denominator. [Q10]

Sources: [test-system originals](../../../sources/testing/test-system.md), Q01–Q17.
Adapter identity: [practitioner sources](../../../sources/testing/practitioner-failures.md), C30.
