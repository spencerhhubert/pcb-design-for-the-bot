# RF: sources

Behind [RF](../../skills/pcb-design/layout/rf.md). Read October 2026.

- **Espressif, layout guidelines for [ESP32](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32/pcb-layout-design.html) and
  [ESP32-S3](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/pcb-layout-design.html)**. Primary.
  - Hang the module's antenna over the board edge. If you cannot, cut the board away on both sides and below it.
  - 15 mm clear around the antenna inside the enclosure; ground and stitching on the board near it.
  - RF traces at 50 ohm on the outer layer, no vias, matching parts kept close. USB and UART far from the antenna.
  - The older [version 2.1 guide](https://public.robotical.io/Datasheets/ESP32%20Hardware%20Design%20Guidelines.pdf) (a copy) asks for 15 mm without
    copper on the board, ranks module positions, and gives supply ripple limits of 80 and 120 mV. It also wants
    motor ground separate, which is contested in [grounding.md](grounding.md). The skill states which case each rule fits.
- **Espressif, [ESP32-S3-WROOM-1 datasheet](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf)**, v1.8. A 0.5 A supply and transmit peaks to 355 mA. The 1U version has no antenna keep-out.
- **Infineon, [AN91445, Antenna design and RF layout](https://www.infineon.com/dgdl/Infineon-AN91445_Antenna_Design_and_RF_Layout_Guidelines-ApplicationNotes-v09_00-EN.pdf?fileId=8ac78c8c7cdc391c017d073e054f6227)**, with measurements.
  - Antenna in a corner, nothing in its keep-out on any layer. Nearby plastic and a bigger ground plane lower its frequency.
  - Leave a three-part matching network, fitted with 0 ohm and tuned in the final enclosure.
  - Constant trace width and gap, no stubs or test points, ground stitched every twentieth of a wavelength, ground vias at the pads and never shared.
- **Johanson, [Chip antenna layout](https://www.johansontechnology.com/tech-notes/chip-antenna-layout-considerations-for-ble-80211-and-24g-zigbee/)**. Ground clearances for their parts, and how ground size changes the antenna.
- **TI AN043 and DN007**, two printed 2.4 GHz antennas, seen in summaries. Used for one line: copy a reference antenna exactly.
- **FCC, [KDB 996369](https://apps.fcc.gov/kdb/GetAttachment.html?id=bNCiEdkFEKnHsZF9GHCNdg%3D%3D&desc=996369+D04+Module+Integration+Guide+V02&tracking_number=44637)**, module integration. See [emc-esd.md](emc-esd.md).

Our arithmetic for microstrip at an effective Dk of 3.2: wavelength 69 mm at 2.44 GHz and 30 mm at 5.5 GHz, so a twentieth is 3.4 and 1.5 mm. A quarter wave in air at 2.44 GHz is 31 mm.
