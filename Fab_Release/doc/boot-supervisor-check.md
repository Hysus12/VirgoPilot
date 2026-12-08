# BOOT0 independent supervisor verification — no design change

Source: KiCad-exported `netlist-after.net` and exact pad net fields in `work/candidate-fixed/Virgo-Pilot.kicad_pcb`.

| Item | Pin 1 | Pin 2 |
|---|---|---|
| R12, 10k | BOOT0 | GND |
| JP4 | BOOT0 | 3V3_MAIN |

Both representations agree. R12 is already a pull-down. JP4 normally open is correct for normal user-Flash boot in the open / TrustZone-disabled state. Closing JP4 is a recovery selection, not the normal assembly default. ST DS14121 Table 3: BOOT0 low uses the user boot address (default Flash); high uses ROM bootloader. Security provisioning changes the applicable boot table and must be handled separately.

A worker's initial shared-net reading incorrectly reported R12 as a pull-up. The supervisor rejected that conclusion after per-reference/per-pin extraction. A disposable label-only experiment `work/candidate-release` is **REJECTED** and excluded from publication. Current release input remains `work/candidate-fixed` with the original correct JP4 description and unchanged PCB hash c8b71933310a4483a5217675bbd55745aeb6910e94958d47dd9fb91fb7680b89.

Likewise, the raw PCB's footprint-embedded U2 keepout polygon is already in board coordinates; translating it again gave a false collision. Native save converts it to local coordinates (-24,-6.75)..(24,-27.75), translated by (36,17), confirming actual board bounds x12..60, y-10.75..10.25. Do not apply the native transform twice.

Source: [ST STM32H573 datasheet](https://www.st.com/resource/en/datasheet/stm32h573zi.pdf). No option bytes, schematic nodes, copper, or assembly defaults were changed by this check.
