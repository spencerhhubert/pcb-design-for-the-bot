# Fixtures, failures and testability: sources

Behind [diagnosis and testability](../../skills/pcb-design/testing/diagnosis-and-testability.md), which cites these IDs. Read October 2026.
Limits and settings in a source belong to the device or instrument it names.
Community reports show what one person met, not how often it happens. Pad and probe sizes in them are examples.

- **C01** Andrew Huang, [Exclave](https://www.bunniestudios.com/blog/2018/exclave-hardware-testing-in-mass-production-made-easier/), 2018. Testers that others can maintain, and a spare station.
- **C02** Geoffrey Hunter, [Test jigs](https://blog.mbedded.ninja/pcb-design/test-jigs/), 2026. Save every attempt. The author calls these notes.
- **C03** Renesas, [Test jig design](https://lpccs-docs.renesas.com/Connectivity%20Production%20Line%20Tool%20User%20Guides/test_jig_design.html), §8. Access, mechanics and reset. For their production tool.
- **C04** Hoppe's Brain, [How to build a test jig](https://hoppesbrain.com/2022/12/20/how-to-build-a-test-jig-or-test-fixture-for-your-printed-circuit-boards/), 2024. A working fixture, with probe alignment.
- **C05** Source Robotics, [How to design a test jig](https://source-robotics.com/blogs/blog/how-to-design-a-test-jig-for-your-pcb), 2024. Fixtures for motor controllers.
- **C06** r/AskElectronics, [Mass-manufactured IoT test process](https://www.reddit.com/r/AskElectronics/comments/125lipr/), 2023. Records tied to serial numbers.
- **C07** r/PrintedCircuitBoard, [DFT best practices](https://www.reddit.com/r/PrintedCircuitBoard/comments/1ffljvp/), 2024. List the probe points before layout.
- **C08** r/PrintedCircuitBoard, [PCB manufacturing stories](https://www.reddit.com/r/PrintedCircuitBoard/comments/gsmdd9/), 2020. Mirrored connectors, damage at depaneling.
- **C09** Hacker News, [PCB iteration time](https://news.ycombinator.com/item?id=40137027), 2024. An accessible carrier for prototypes.
- **C10** Rodrigo Contreras, [Diabolical footprint mistakes](https://resources.altium.com/p/diabolical-footprint-mistakes-and-how-avoid-them-altiumlive-2022), 2022. A library engineer's own failures.
- **C11** Adafruit, [Pogo pin test jig](https://learn.adafruit.com/how-to-make-a-pogo-pin-test-jig?view=all), 2025. Aligned, held down, tested in order.
- **C12** LowPowerLab, [Simple programming and test jigs](https://lowpowerlab.com/2013/06/27/illustrated-guide-to-making-simple-jigs-for-programming-and-testing/), 2013. Two boards for alignment, and separate target power.
- **C13** Memfault, [Tiny CLI shell](https://interrupt.memfault.com/blog/firmware-shell), Tyler Hoffman, 2020. A stable command interface for factory tests.
- **C14** r/techsupportgore, [A fixture designer's account](https://www.reddit.com/r/techsupportgore/comments/12t2u8v/comment/jh8n995/), 2023. Pogo pads bypassed the connector that was bad.
- **C15** Dygma, [Raise 2 board tests](https://dygma.com/blogs/product-development/how-we-test-pcbas-jig-test), 2024. A product maker's flow for LEDs and radio.
- **C16** Andrew Huang, [The factory floor, part 2](https://www.bunniestudios.com/blog/2013/the-factory-floor-part-2-of-4on-design-for-manufacturing/), 2013. Resistive joints passed a test that only looked for light.
- **C17** Jack Ganssle, [Built-in diagnostics](https://www.ganssle.com/articles/diagnost.htm), 1996. Repeatable commands and a trigger for the scope.
- **C18** Mike Shimniok, [Easy pogo pin test jigs](https://www.bot-thoughts.com/2013/01/easy-pogo-pin-test-jigs.html), 2013. Shorts, continuity, then function.
- **C19** OpenThings, [Simple testing circuit](https://openthings.io/building-a-simple-testing-circuit/), 2012. A switched load in the fixture.
- **C20** Aubrey Kagan, [Testing your test equipment](https://www.eetimes.com/testing-your-test-equipment/), 2013. A disconnected probe gave a pass.
- **C21** KS-Elektronikdesign, [USBpwrME fixture log](https://hackaday.io/project/205262-usbpwrme/log/247278-test-jig-working), 2026. The tester shorted itself through the USB shield.
- **C22** mostlyrobots, [MOSFET shield tester](https://blog.mostlyrobots.net/2023/06/11/designing-an-automated-testing-jig-for-my-iot-mosfet-shield/), 2023. Schematic, code and a planted fault. That it does not test the off state is our reading.
- **C23** Hacker News, [Regulator sourcing account](https://news.ycombinator.com/item?id=14686035), 2017. A "bad design" traced to parts bought off-channel. Unverified.
- **C24** Doug Brown, [A capacitor soldered backward at the factory](https://www.downtowndougbrown.com/2024/11/the-capacitor-that-apple-soldered-incorrectly-at-the-factory/), 2024. Polarity on a negative rail, found with a meter.
- **C25** XJTAG, [Boundary-scan FAQ](https://www.xjtag.com/support/faq/faq-jtag-boundary-scan/) and [resistor categories](https://docs.xjtag.com/xjtag/current/userguide/devicecategorisation/categoriseresistors.html). High-value resistors can void the assumed coverage.
- **C26** NIST/SEMATECH, [Lack of failures](https://www.itl.nist.gov/div898/handbook/apr/section1/apr132.htm), §8.1.3.2. Few failures say little about life.
- **C27** NIST/SEMATECH, [Constant-rate model](https://www.itl.nist.gov/div898/handbook/apr/section4/apr451.htm) and [censoring](https://www.itl.nist.gov/div898/handbook/apr/section1/apr131.htm). Count the hours actually observed.
- **C28** ADI, [Reliability handbook UG-311](https://www.analog.com/media/en/technical-documentation/user-guides/UG-311.pdf), 2014, pp. 9–16, 41. Screening weak units is not a life test. IC-level conditions.
- **C29** [COPXIE programming fixture](https://x.com/tinyledmatrix/status/1282358115078414341), 2020, a maker's post. A printed base and probe holder instead of soldered headers.
- **C30** Simon Hobbs, [Several FTDI devices](https://www.maskset.net/blog/2023/04/20/setting-up-multiple-ftdi-devices/), 2023, and the [udev manual](https://www.freedesktop.org/software/systemd/man/262/udev.html). Adapters can share an identity, so bind each by port or serial number.
- **C31** Felix Jen, [JLCPCB test run](https://fjlaboratories.com/blog/jlc-analysis), 2025, and AIM Solder, [Pin-in-paste assembly](https://www.aimsolder.com/wp-content/uploads/AIMTechnicalPaper_PininPasteAssembly.pdf), 2024. How well through holes fill. The first author discloses a fab coupon; no strength tests.
- **C32** immurok, [A close call before mass production](https://immurok.com/blog/a-close-call-before-mass-production/), 2026, and CESNET, [frequency meter](https://cesnet.github.io/ndk-fpga/release/comp/base/misc/frequency_meter/readme.html). Swapping crystals between boards showed the fault stayed with the board. Not reproduced by us.
