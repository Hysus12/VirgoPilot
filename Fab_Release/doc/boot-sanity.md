# Finish_08 boot sanity

Candidate: `Finish_08\work\candidate-fixed`  
Scope: first-boot essentials only; no design files were modified.

Result: no proven first-boot blocker in the checked scope. The earlier BOOT0 concern was withdrawn after an exact per-reference/per-pin lookup: `R12.1=BOOT0`, `R12.2=GND`; `JP4.1=BOOT0`, `JP4.2=3V3_MAIN`. `R12=10k` therefore holds BOOT0 low for normal user-flash boot, while closing the normally-open JP4 selects the high recovery state.

The checked paths are electrically coherent:

- U1 `STM32H573ZIT6` maps to the LDO `LQFP-144` pinout: all listed `VDD`, `VDDUSB`, `VDDIO2`, and `VBAT` pins are on `3V3_MAIN`; `VSSA`/`VSS` are on `GND`; `VDDA` and `VREF+` are on `3V3_ANALOG`. `VCAP` pins 70 and 142 each have a `2.2uF` capacitor to ground (`C27`, `C35`). No SMPS pins are applicable to this no-Q LDO variant.
- NRST pin 25 has `R11=10k` to `3V3_MAIN`, `C42=100nF` to ground, JP5 reset access, and J4 exposure. J4 is a physical 1x07 through-hole header: 3V3, SWDIO, GND, SWCLK, GND, SWO, NRST.
- Y1 is `ECS-2520MV-250-CN-TR`, a 25.000MHz HCMOS oscillator: OE high, VDD at 3V3, GND, and output through `R13=33R` to U1 PH0/HSE bypass. It is not a passive crystal, so no external crystal load capacitors are required. ESP32-S3-WROOM-1-N8 uses its integrated 40MHz crystal.
- U2 power and startup paths are present: pin 2 at `3V3_WIFI`, pins 1/40/41 at GND, EN with 10k/1uF reset timing, and IO0 with 10k pull-up plus JP6 recovery access. IO45/IO46 are NC with documented weak pulldown defaults. The footprint's embedded all-layer keepout resolves to world `(12..60, -10.75..10.25) mm`; raw scan found no vias, segment bboxes, or other footprint anchors in it, and native DRC reported no U2 keepout item. Final 15mm/baseboard RF clearance and throughput remain pending mechanical/RF review.

Essential pending assumptions are firmware HSE-bypass configuration, JP4 recovery accessibility/assembly intent, and final ESP antenna/RF clearance. U25 QOD remains intentionally floating with the corrected no-connect and is excluded from this audit.

Evidence: `Finish_08\reports\netlist-after.net`; `Finish_08\work\candidate-fixed\Virgo-Pilot.kicad_pcb`; fixed schematics under `Finish_08\work\candidate-fixed`.

Primary sources: [STM32H573 datasheet](https://www.st.com/resource/en/datasheet/stm32h573zi.pdf), [ST AN5711](https://www.st.com/resource/en/application_note/an5711-getting-started-with-stm32h5-mcu-hardware-development-stmicroelectronics.pdf), [ESP32-S3-WROOM-1 datasheet](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf), [Espressif PCB guidelines](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/pcb-layout-design.html), and [ECS-2520MV datasheet](https://ecsxtal.com/store/pdf/ECS-2520MV.pdf).

PCB SHA-256: c8b71933310a4483a5217675bbd55745aeb6910e94958d47dd9fb91fb7680b89.
