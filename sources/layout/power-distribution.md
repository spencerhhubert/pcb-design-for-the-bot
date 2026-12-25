# Power distribution: sources

Behind [power distribution](../../skills/pcb-design/layout/power-distribution.md) and [power routing](../../skills/pcb-design/routing/power-routing.md).
Read October 2026. Hubing and Hartley are introduced in [grounding.md](grounding.md).

## Decoupling

- Bruce Archambeault (IBM), [PCB power decoupling myths debunked](https://ewh.ieee.org/r3/enc/emcs/archive/2012-10-10b_DecouplingMyths.pdf), 2012.
  Measured and simulated. Connection inductance decides: an 0402 with planes 10 mil down is 0.9 nH, 100 mil
  down 3.2 nH, and longer pad-to-via traces add more. Local capacitors supply an IC's transition, so location matters.
- Todd Hubing, LearnEMC: [widely spaced planes](https://learnemc.com/decoupling-for-boards-with-widely-spaced-planes),
  [closely spaced planes](https://learnemc.com/decoupling-for-boards-with-closely-spaces-power-planes),
  [connection inductance](https://learnemc.com/estimating-connection-inductance). With planes over 0.5 mm apart
  put capacitors close, via against the pad, no traces. Under 0.25 mm apart, location matters little and connection inductance is everything.
- Eric Bogatin, Larry Smith and Steve Sandler, [The myth of three capacitor values](https://www.signalintegrityjournal.com/articles/1589-the-myth-of-three-capacitor-values).
  The 10, 1 and 0.1 µF habit comes from leaded parts. Mixed values add parallel resonances.
- AMD/Xilinx, [UG583](https://docs.amd.com/v/u/en-US/ug583-ultrascale-pcb-design). Lands and vias can add as much inductance as the
  capacitor has. Vias at the sides of the pads, never shared between capacitors.
- ST, [AN2586, STM32F10x hardware](https://www.st.com/resource/en/application_note/an2586-getting-started-with-stm32f10xxx-hardware-development-stmicroelectronics.pdf). 100 nF per VDD pin
  plus one 4.7 to 10 µF; VDDA 100 nF plus 1 µF. Known to us from summaries. Espressif's figures are in [rf.md](rf.md).
- Mark Fortunato (Maxim), [Temperature and voltage variation of ceramic capacitors](https://www.edn.com/temp-and-voltage-variation-of-ceramic-caps-or-why-your-4-7-uf-part-becomes-0-33-uf/).
  A 4.7 µF Y5V part measured 0.33 µF at 5 V. Larger packages hold their value better.

**The disagreement:** older app notes and Hartley's RF slides use a ladder of values at the pins; Hubing and Bogatin do not.
Archambeault stresses closeness, Hubing says it fades with close planes. The skill puts capacitors close anyway and works on mounting inductance.

## Target impedance

- TI, [SPRAC76, Sitara power distribution networks](https://www.ti.com/lit/pdf/sprac76), Rev H, October 2025, §§4–5. Keep static drop and dynamic response
  apart. The target holds only over a justified frequency range, and the model needs regulator, capacitors, mounting, planes and package.
- AMD, [Versal PDN Model User Guide](https://www.amd.com/content/dam/amd/en/support/downloads/adaptive-socs-and-fpgas/device-models/simulation-models/Versal_PDN_Model_User_Guide.pdf), pp. 8–14.
  The target is the allowed dynamic droop over the current step, after the regulator's DC tolerance. Say where
  it is measured. Its transient example leaves the regulator out.
- AMD/Xilinx, [UG483, 7 Series PCB Design Guide](https://docs.amd.com/v/u/en-US/ug483_7Series_PCB), v1.14, chapter 2. Refine the target with the measured noise spectrum of the running design.
- Limit: percentages, steps and frequency bands in all three belong to those devices.

## Hot plugging and bulk capacitance

- Goran Perica (Linear Technology), [AN88, Ceramic input capacitors can cause overvoltage transients](https://www.analog.com/media/en/technical-documentation/application-notes/an88f.pdf), 2001.
  Lead inductance and a ceramic input ring to about twice the supply. An electrolytic with some ESR damps it.
- Pololu, [Understanding destructive LC voltage spikes](https://www.pololu.com/docs/0J16/all). Measured: 12 V through 36 inches of wire spiked to almost 40 V; 100 µF across the input tamed it.

## Current in traces and vias

- Michael Jouppi, [The value of IPC-2152](https://www.electronics.org/system/files/technical_resource/E7&S22_03.pdf). From the chair of its task group. Nearby
  planes, board thickness and mounting change the rise a lot, and the old internal chart really describes a conductor in free air.
- Douglas Brooks and Johannes Adam, [Trace currents and temperatures revisited](https://www.mathscinotes.com/wp-content/uploads/2016/06/pcbtempr.pdf) and
  [Via currents and temperatures](https://kicad-info.s3.dualstack.us-west-2.amazonaws.com/original/3X/c/b/cb1a2d223838a50bdbee35b28b1e917e912cd7aa.pdf), 2015 (copies hosted by others).
  Inner traces cool about as well as outer ones. A plane 10 mil below cut one trace's rise from 95 to 34 °C. The
  trace sets a via's temperature: one 10 mil via carried what its trace could.
- TI, [SLVA959, Board layout of motor drivers](https://www.ti.com/lit/pdf/slva959). Per via for a 10 °C rise: 0.55 A at 8 mil, 0.81 A at 10 mil,
  1.1 A at 16 mil. Bulk near the power entry with several vias, bypass within 0.5 cm.
- TI, [AN-1149](https://www.ti.com/lit/an/snva021c/snva021c.pdf). At least 15 mil per amp, and one via per 200 mA. ROHM uses 1 mm per amp ([switching-regulators.md](switching-regulators.md)).
- Sierra Circuits, [Using IPC-2152](https://www.protoexpress.com/blog/how-to-optimize-your-pcb-trace-using-ipc-2152-standard/). A fab's statement of the IPC-2221 formula used below.

**The disagreement:** rules for 2 to 3 A differ by up to three times, and via ratings run from 0.2 A to over 1 A. The skill uses the cautious figures.

### Our calculations

- IPC-2221: I = k·ΔT^0.44·A^0.725, with A in square mil and k 0.048 outside, 0.024 inside. For 1 oz outside and 10 °C:
  0.30 mm for 1 A, 0.78 mm for 2 A, 1.37 mm for 3 A, 2.77 mm for 5 A. Inside: 0.79, 2.03, 3.56 and 7.19 mm.
- Brooks' fit to IPC-2152 gives about the same at 1 A, and wider at 2 A and up, for a bare trace with no plane.
- 1 oz copper is 0.49 mΩ per square. A 0.3 mm via through 1.6 mm is 1.1 to 1.4 mΩ.
- LED strip current (about 60 mA per WS2812B at full white) and hobby servo stall current (1 to 3 A) are typical figures. Check the part.
