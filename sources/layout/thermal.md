# Thermal: sources

Behind [thermal](../../skills/pcb-design/layout/thermal.md). Read October 2026. Motor-driver losses are in
[primary-sources.md](../testing/primary-sources.md#motor-driver-losses-and-current-ratings).

- **TI, [AN-2020, Thermal design by insight, not hindsight](https://www.ti.com/lit/pdf/snva419)**, SNVA419C, with measured boards.
  - Use a datasheet's θJA to compare packages, not to predict your board.
  - About 15 cm² of two-sided copper per watt for a 40 °C rise in still air; four layers improve that by up to 30 %.
  - A 12 mil via with thin plating is about 261 °C/W. A cut across the heat flow costs more than one along it.
  - 1 oz copper at least for converters, 2 oz above 3 W. A heatsink under the board beats one on a plastic top.
- **TI, [SLVA959, Board layout of motor drivers](https://www.ti.com/lit/pdf/slva959)**. The pad is the heat path: solid via connections, wide continuous pours, no mask over
  thermal vias. Its 5.7 °C/W for one via treats the via as solid copper and is far too hopeful.
- **TI, [SLOA122, QFN layout guidelines](https://www.ti.com/lit/an/sloa122/sloa122.pdf)**, 2006. Vias of 0.3 mm or less on a 1 mm pitch, no relief spokes, voids under 50 %.
- **ROHM** ([switching-regulators.md](switching-regulators.md)). Small vias, 0.3 mm on a 1.2 mm pitch, so they do not drain the solder.
- **Sensirion, [Humidity and temperature sensor design guide](https://sensirion.com/media/documents/FC5BED84/662B494D/Sensirion_Humidity_Temperature_Design_Guide.pdf)**. Isolate the sensor with slots, thin traces and distance. Known to us from summaries.
- **Cornell Dubilier, [Aluminum electrolytic application guide](https://www.ielogical.com/assets/M-125/ElectroAppGUIDE_CDE.pdf)** (a copy). Life doubles for every 10 °C cooler. Known to us from a summary.

Our arithmetic for a plated via through 1.6 mm: 0.3 mm drill with 20 µm plating 204 °C/W, with 25 µm 161; 0.2 mm drill 297. This agrees with AN-2020. The JEDEC test board size is from general knowledge of JESD51-7.
