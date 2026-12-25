# Bring-up: sources

Behind [design for bring-up](../../skills/pcb-design/bring-up/design-for-bring-up.md) and [first power-on](../../skills/pcb-design/bring-up/first-power-on.md). Read October 2026.

## Practitioners' guides

- Mark Harris, [Safely powering up your new PCB](https://resources.altium.com/p/expert-tips-safely-powering-your-new-pcb-first-time). Hardware engineer, on a CAD vendor's site. Measure rail resistance first. Limit
  current to about 30 % above the estimate, or 50 to 100 mA to start. At the limit with almost no voltage means a short. Look for heat with a thermal camera.
- Brien East (Blue Clover Devices), [A hardware designer's notes](https://bcdevices.com/blogs/the-watershed/a-hardware-designers-notes-ramblings-on-pcb-design-and-testing). Cuttable traces, solder jumpers and 0 Ω links on doubtful circuits.
  Test points of 1 mm with 2 mm between probes, and as many for ground as for power.
- MacroFab, [Improve your next PCB prototype](https://www.macrofab.com/blog/improve-pcb-prototype), 2024. Contract manufacturer. Debug header, status and rail LEDs, current-measuring links, and a UART that can be swapped.

## Threads

- [Favorite features for bring-up](https://www.reddit.com/r/PrintedCircuitBoard/comments/usf186/what_are_some_of_your_favorite_features_to_add_to/). Headers on buses, ground loops, spare pins to test points, unfitted options, a UART somewhere.
- [What goes into board bring-up?](https://www.reddit.com/r/embedded/comments/jw6xww/what_all_goes_into_a_board_bringup_activity/) Start with the vendor's demo code. Check power, clocks and reset, then each peripheral, marking off the schematic as you go.
- [Bringing up an nRF52810](https://www.reddit.com/r/PrintedCircuitBoard/comments/1llnsaq/board_bringup/). SWDIO and SWCLK were swapped. A grounded antenna reads as a short at DC, and that is normal.
- [Problem board under a thermal camera](https://www.reddit.com/r/PrintedCircuitBoard/comments/ivyb79/inspecting_a_problem_board_with_a_thermal_camera/). A warm diode led to a regulator fitted wrong.
- [RK3566 board, lessons learned](https://www.reddit.com/r/embedded/comments/1wd30zr/my_first_ever_linux_based_board_rk3566_lessons/). A second way in (Wi-Fi) rescued bring-up when Ethernet failed.
- [Owning up to mistakes](https://www.reddit.com/r/PrintedCircuitBoard/comments/j1iatg/discussion_owning_up_to_mistakes_and_dealing_with/). Plan two spins, and find everything on the first.
- [Wrong regulator](https://www.reddit.com/r/AskElectronics/comments/1c25x4c/my_pcb_designer_picked_the_wrong_component_caused/) and [magic smoke](https://www.reddit.com/r/AskElectronics/comments/1m62ws6/first_pcb_magic_smoke_and_fried_components_can/). Power a rail before connecting what it feeds; bring stages up one at a time.
- [Will my design work?](https://www.reddit.com/r/PrintedCircuitBoard/comments/1nkz43a/how_do_i_know_if_my_pcb_design_in_kicad_will/) Try risky circuits on small boards first.
- Symptoms used as examples: [USB resistors in kΩ](https://www.reddit.com/r/KiCad/comments/1n0xkkg/rp2040_dont_show_up_as_usb_device/), [floating GPIO0](https://www.reddit.com/r/AskElectronics/comments/1t4brjt/first_custom_pcb_esp32s3_cold_boot_fails_but/),
  [open feedback pin](https://www.reddit.com/r/AskElectronics/comments/1oc1ams/why_is_the_output_voltage_of_my_buck_converter/), [brownouts that depend on plug order](https://www.reddit.com/r/PrintedCircuitBoard/comments/1u96xu4/help_with_brownoutsboot_issue_on_esphx711/).
