# Actuators: sources

Behind [actuator tests](../../skills/pcb-design/testing/actuators.md), which cites these IDs. Read October 2026.
Limits and settings in a source belong to the device or instrument it names.

- **T01** TI, [Getting smart about tuning your stepper motor](https://www.ti.com/lit/ta/sszt639/sszt639.pdf), SSZT639, 2018. Decay mode and blanking distort the phase current, and the effect changes with motor, supply and speed. Look at the winding waveform.
- **T02** Pololu, [DRV8434 stepper driver carrier](https://www.pololu.com/product/3762). Supply current is not phase current, and average, RMS and microstep limits differ. The VREF formula is for this carrier.
- **T03** Oriental Motor, [Stepper specifications guide](https://www.orientalmotor.com.sg/sg/products/stepping-motors/spec-guide). Holding torque is not moving torque. Load inertia lowers the starting speed, and the driver changes the curve.
- **T04** ADI Trinamic, [AN-002, StallGuard2 and CoolStep](https://www.analog.com/en/resources/app-notes/an-002.html), 2021, §§1–3. Readings depend on speed and mode, and a slow display misses the values just before a stall.
- **T05** ROBOTIS, [XH430-W210 manual](https://emanual.robotis.com/docs/en/dxl/x/xh430-w210/). Position resets, a "moving" flag that follows the profile, and a watchdog that watches traffic: check real travel separately.
- **T06** ROBOTIS, [DYNAMIXEL Protocol 2.0](https://emanual.robotis.com/docs/en/dxl/protocol2/). Receiving, staging and executing a command are separate steps. Not valid for other makers' protocols.
- **T07** ROBOTIS, [AX-12A manual](https://emanual.robotis.com/docs/en/dxl/ax/ax-12a/). "Load" is inferred, not measured, and zero speed means maximum speed in joint mode.
- **T08** LinuxCNC, [Homing configuration](https://www.linuxcnc.org/docs/html/config/ini-homing.html). Search, latch, offset and final move are separate; home and limit switches may be shared.
- **T09** REV Robotics, [SPARKmini motor controller](https://docs.revrobotics.com/duo-control/menu/adding-more-motors/sparkmini-motor-controller). Neutral can mean brake or coast. Check what your driver really does when it stops.
- **T10** maxon, [Motors as generators](https://support.maxongroup.com/hc/en-us/articles/360004496254-maxon-Motors-as-Generators), 2024, §§1.1, 3.2–3.3. A driven motor generates voltage with speed. Gearboxes limit how hard you may turn one from outside.
