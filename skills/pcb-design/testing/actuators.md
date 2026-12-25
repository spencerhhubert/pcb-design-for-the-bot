# Actuator behavior and feedback

Apply only to fitted actuators and supported modes. Establish exact motor,
driver/carrier, gearing, protocol and firmware identity. Define bounded
travel, load, energy, stopping clearance and acceptance limits before motion.
Use the [power envelope](power-and-interfaces.md) and [physical I/O checks](peripherals.md).
The following methods are engineering synthesis; manufacturer examples do
not qualify another module or authorize deliberate stalls.

## Current-regulation shape is a separate test from STEP acceptance

With bounded travel, capture phase-current envelopes across intended speeds, directions, supply/current settings and dwell. Compare commanded microstep profile with actual rise/fall, ripple, zero crossings and excess current; correlate noise or travel error. Use a suitable phase-current probe and exact driver limits. A clean STEP train or nominal current setting does not prove regulation. No default decay recipe follows. [T01]

## Measure phase current rather than inferring it from supply current

Identify actual driver/carrier, phase-current convention and microstep state before checking current. Compare measured phase waveform/RMS or specified peak quantity with its configured limit; record source current separately for power budgeting. Insert a meter only while deenergized and under its burden/bandwidth constraints, or use a rated nonintrusive current probe. Never transplant another carrier's VREF equation. [T02]

## Holding torque is not the moving-load envelope

For the actual motor-driver/gearing, map required speed, acceleration, inertia and load against its documented operating envelope. Verify bounded representative trajectories in both directions with independent travel observation; separately check post-dwell holding under the permitted load. Log current-cutback state. Use justified margin and stop before loss of control. Neither nameplate holding torque nor one unloaded spin establishes moving capability. [T03]

## Sensorless load readings have an operating window and observation bandwidth

When using sensorless load detection, document exact generation, chopper mode, velocity/current window, diagnostic routing and acquisition rate. Compare telemetry/DIAG with independently observed motion under safe known load changes across required conditions. Establish detection coverage/latency without treating a clean flag as shaft-position proof. Use an engineered fixture for any separate near-stall qualification; do not adopt hand braking. [T04]

## Servo telemetry, coordinate continuity and command freshness are different evidence

Compare bounded physical travel with goal, trajectory and measured-position feedback. Repeat supported mode/torque/reset transitions and verify coordinate continuity or explicit re-reference. Challenge stopped command updates both with and without continued telemetry traffic; record watchdog/error and actual motion. Scope actuator-terminal voltage alongside telemetry during representative demand. Apply exact model/firmware semantics; polling alone does not establish fresh commands or capture supply transients. [T05]

## A serial write acknowledgment is not completed motion; queued writes need execution

With bounded safe commands, distinguish addressed receipt/error, staged registration, execution trigger and observed final travel. Verify each intended node's goal/state after supported broadcast or synchronized commands. Deliberately omit Action in a benign queued-command case to prove the test does not mistake receipt for execution. Use model-specific signed width/units and deadlines; transport success alone cannot satisfy mechanical acceptance. [T06]

## A “load” or “speed” field may be an estimate or output command, not a sensor

Audit field meaning for the active mode before interpreting logged telemetry. Correlate representative safe motion/load with an independent angle/speed reference, terminal voltage/current and any required calibrated force measurement. Exercise zero and direction encodings without assuming zero means stop. Test against application requirements; do not convert estimated load percentages into measured torque or a continuous-duty rating. [T07]

## A homed flag does not prove the intended switch, edge or final location

With motion inhibited, verify each physical switch changes the intended joint input and polarity independently. Then, under a bounded homing plan, observe actual direction, search/latch edge, overshoot and final physical location; compare with controller state/coordinates. Include permitted initially-active and shared-switch states. Derive speeds, clearance and stopping margin from the machine; a displayed zero/homed state is insufficient. [T08]

## Zero command, coast, dynamic braking and position holding are distinct stopped states

Define the required stopped state for each supported command/disable/loss-of-control case. At bounded speed/load, observe shaft travel, stop time, terminal voltage/current and configuration together. Confirm whether continued load requires active holding or a separate mechanical restraint. A zero command or brake-mode indicator does not alone prove zero movement, retained position, or acceptable stop distance. [T09]

## External backdrive can energize an otherwise unpowered actuator path

If external motion or gravity can drive the mechanism, review the unpowered and disabled electrical paths as separate states. Establish a bounded engineered backdrive fixture only if mechanically permitted; observe terminal/rail voltage, current and controller state against exact ratings. Provide restraint before removing holding power. Do not hand-spin, short terminals or force a gearbox as an improvised test. [T10]

For TMC2209 specifically, open-load flags are informative and condition-dependent;
passive braking permits slow motion under sustained torque. Apply the exact
mode/motion prerequisites before interpreting flags. INDEX reflects the
current sequencer, not measured shaft position. [P08]

Sources: [actuator originals](../../../sources/testing/actuators.md), T01–T10;
[TMC2209 original](../../../sources/testing/power-and-interfaces.md), P08.
