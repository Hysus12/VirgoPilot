# Virgo-Pilot

[繁體中文](README.md) · English

Virgo-Pilot is a prototype flight controller for firmware development and system integration testing. It combines sensing, control, data logging, and Wi-Fi on one board to support testing, data analysis, and over-the-air (OTA) firmware updates.

- **Sensing and logging**. Onboard inertial and barometric sensors measure motion and pressure. An external GNSS module can provide positioning, and a microSD card stores test logs.
- **Control and integration**. The STM32H573 is the main controller. The board provides PWM outputs, encoder feedback, and analog inputs, with CAN for connecting external modules.
- **Over-the-air firmware updates**. The ESP32-S3’s Wi-Fi is intended as the primary way to load new firmware during development, including after installation in an enclosure. The full OTA workflow still needs validation. USB provides wired service access, and SWD is available for initial programming and low-level debugging when needed.

The board measures 72 × 125 mm and uses a six-layer PCB.

![Isometric render of the Virgo-Pilot board](Finish_11/render/virgo-iso.png)

## Hardware gallery

| Front | Back |
| --- | --- |
| ![Front 3D render](Finish_11/render/virgo-top.png) | ![Back 3D render](Finish_11/render/virgo-bottom.png) |

| Front copper (F.Cu) | Back copper (B.Cu, same viewing orientation) |
| --- | --- |
| ![Front copper and PCB routing](docs/readme-images/pcb-front-copper.png) | ![Back copper and PCB routing](docs/readme-images/pcb-back-copper.png) |

### Schematic layout previews

Two trial sheets group components by function and show the two Wi-Fi supply bypass capacitors wired in parallel. The trial and released schematics match across 240 nets and 262 components. Both passed KiCad ERC with zero violations.

**ESP32-S3 Wi-Fi module, supply bypass, and boot and service circuitry**

![ESP32-S3 Wi-Fi module schematic](docs/readme-images/schematic-wifi-compact.png)

**BMI088 inertial sensor and BMP390 barometric pressure sensor**

![BMI088 and BMP390 sensor schematic](docs/readme-images/schematic-sensors-compact.png)

[Complete released schematic (PDF)](Fab_Release/doc/schematic.pdf)

## Current revisions

- **Finish_10** is the current hardware and prototype fabrication package. It updates the ground copper and grounding vias around three switching regulators. [Hardware changes and verification](Finish_10/CHANGES.md)
- **Finish_11** adds a geometry-based signal integrity (SI) screening report and board renders. The PCB, schematics, and BOM are carried forward from Finish_10. [SI screening report](Finish_11/reports/si-screen.txt) · [Analysis script](Finish_11/scripts/si_screen.py)

## Project files

| Resource | File |
| --- | --- |
| KiCad design source | [Schematic and PCB project](Current_Project/Virgo-Pilot.kicad_pro) |
| Validation copy | [Project with copper zones refilled in KiCad 10.99](Native_Validation/Virgo-Pilot.kicad_pro) |
| Prototype fabrication files | [Finish_10 bare-board package](Fab_Release/_submit/Virgo-Pilot-Finish10-bare-board.zip) · [Finish_10 assembly package](Fab_Release/_submit/Virgo-Pilot-Finish10-assembly.zip) |
| Connectors and fabrication notes | [Connector pinout](Fab_Release/doc/CONNECTOR-PINOUT.md) · [Fabrication review](Fab_Release/doc/RELEASE-REVIEW.md) |
| Component reference | [TI LMR33620 datasheet](https://www.ti.com/lit/ds/symlink/lmr33620.pdf) |

The Finish_10 DRC report records zero unconnected items, zero schematic-to-PCB mismatches, two reviewed courtyard violations, and 80 silkscreen warnings. Before ordering prototypes, confirm the fabricator’s stackup, the Type VII process for four via-in-pad locations, and the assembly part numbers. First-board bring-up and functional testing are pending. [Finish_10 verification results](Finish_10/CHANGES.md)

## License

Original Virgo-Pilot designs, documentation, and tools may be used, modified, shared, and prototyped for noncommercial purposes under the project license. Commercial use requires separate prior written permission from the copyright holder. Third-party material is subject to its own terms. [Full license](LICENSE.md) · [Commercial licensing contact](https://github.com/Hysus12)
