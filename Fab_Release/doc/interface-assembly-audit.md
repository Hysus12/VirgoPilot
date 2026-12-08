# Finish_08 interface and assembly audit

Result: the bounded interface and assembly checks pass for the audited p16 board, with three release review items: the release script consumes a different `20260831` validation board, FAB-NOTES still has a quantity placeholder, and C69/C70 do not carry orderable manufacturer MPNs. The two native courtyard waivers are geometrically body-clear and remain documented waivers.

Audited board: `Finish_08/work/candidate/Virgo-Pilot.kicad_pcb`, legacy format `20241229`, SHA-256 `C8B71933310A4483A5217675BBD55745AEB6910E94958D47DD9FB91FB7680B89`. The 28 P1 schematic sheets under `Finish_08/work/candidate/` were used for the selected nets. Native DRC evidence is `Finish_07/reports/drc-final.json` (0 unconnected; the two courtyard waivers; 49 silk-overlap and 22 silk-over-copper warnings).

## Interfaces

The official [Pixhawk DS-009 connector standard](https://raw.githubusercontent.com/pixhawk/Pixhawk-Standards/master/DS-009%20Pixhawk%20Connector%20Standard.pdf) uses the six-pin order VCC, TX, RX, SCL, SDA, GND. The board mappings and changed `10_10_Expansion_01.kicad_sch` agree:

| Ref | Board location / rotation | Actual board nets | Finding |
|---|---|---|---|
| J13 | (8.000, 42.000), 270 deg | 1=5V_PERIPH, 2=GNSS_UART_TX, 3=GNSS_UART_RX, 4=EXT_I2C_SCL, 5=EXT_I2C_SDA, 6=GND | PASS; no TX/RX or I2C swap |
| J15 | (8.000, 74.000), 270 deg | 1=5V_PERIPH, 2=EXT_I2C_SCL, 3=EXT_I2C_SDA, 4=GND | PASS; four-pin VCC/SCL/SDA/GND subset |

J13 and J15 use the [JST GH series](https://www.jst-mfg.com/product/pdf/eng/eGH.pdf) BM06B/BM04B footprints and corresponding MPN fields. The requested silk sanity check found no stale `3V3`, `GND`, `TX`, `RX`, `SCL`, or `SDA` pinout text: the selected footprints have F.SilkS reference/outline only, F.Fab reference text, and no B.SilkS text. Board-level `gr_text` has no J13/J15 pinout label. There is therefore no corrective UUID, text, or coordinate.

J6 maps to the [Hirose DM3D-SF](https://www.hirose.com/product/p/CL0609-0031-4-00) card order: 1=SD_D2, 2=SD_D3, 3=SD_CMD, 4=3V3_SD, 5=SD_CLK_CARD, 6=GND, 7=SD_D0, 8=SD_D1, 9=SD_CARD_DETECT, 10=GND, shields=GND. Its two board F.Cu keepout polygons match the local library geometry. Direct geometry checks found 0 top-layer segment intersections, 0 via centers, and 0 F.Cu pad centers inside the keepouts.

The four protected via-in-pad sites remain recorded as filled/cap-plated IPC-4761 Type VII at C67.1 `(45.400,101.250)`, C68.2 `(38.950,102.700)`, R60.2 `(50.700,82.200)`, and U9.2 `(10.600,107.450)` in the candidate title block, `FAB-NOTES.txt`, and checkpoint summary.

## Courtyard waivers

The final native DRC reports exactly `Q1/J1` and `D20/J1` courtyard overlaps. Transformed F.Fab body geometry gives positive body-only clearances of 3.109 mm and 2.159 mm respectively. The F.CrtYd overlap measurements are 1.377585 mm2 for Q1/J1 and 0.012102 mm2 for D20/J1, with a maximum edge penetration of about 0.191 mm. Existing release notes state 2.36 mm and 0.89 mm; those smaller values appear conservative or pad-inclusive, but the method is not recorded. Keep the existing waiver and reconcile this measurement method before fab sign-off.

## Assembly

The [TI TPS22919 datasheet](https://www.ti.com/lit/ds/symlink/tps22919.pdf) pinout agrees with U25's board nets and pin-1 marker. CPL coordinates use the normal negative board-Y convention and match the board:

| Ref | Board (X, Y, rot) | CPL (X, Y, rot, side) | Package / mapping |
|---|---|---|---|
| U25 | (4.925, 34.580, 180) | (4.925, -34.580, 180, top) | TPS22919DCKR, SOT-363; pin 1 marker and IN/GND/ON/NC/QOD/VOUT agree |
| C69 | (7.325, 32.000, 90) | (7.325, -32.000, 90, top) | C_0603; pad 1=5V_SYS, pad 2=GND; non-polar ceramic |
| C70 | (3.625, 39.250, 270) | (3.625, -39.250, -90, top) | C_0805; pad 1=5V_PERIPH, pad 2=GND; non-polar ceramic |

C69 and C70 values (`1uF 10V X7R` and `10uF 10V X7R`) are not orderable manufacturer MPNs. Procurement must assign and verify exact manufacturer, dielectric, voltage, package, and DC-bias rating.

J1, JP3, and TP1 have the intended `exclude_from_bom` / `exclude_from_pos_files` attributes; JP3 is additionally DNP and through-hole. Their occurrences in the published BOM and position CSVs are zero. The J1 pigtail, optional JP3 USB-power link, and TP1 test point are therefore documented assembly exclusions.

## Manufacturing and release risks

`FAB-NOTES.txt` records black LPI mask on both sides, white silk on both sides, ENIG, 1.60 mm stackup, the four plated J2 slots, two 0.65 mm NPTH locating holes, and the four Type VII filled/cap-plated via-in-pad sites. It still contains the literal placeholder `Quantity : (fill in)` and must be completed.

The release script at `Finish_08/scripts/build_release.py` consumes `Finish_08/validation/Virgo-Pilot.kicad_pcb`. That file exists but is SHA-256 `549B70C0F5EAEC2139193EE1D3253E6D480027B11AD795AE58B79D1FB6323889` and format `20260831`, unlike the audited p16 candidate hash and `20241229` format above. Confirm identity or rerun the native DRC/CPL checks on the actual pipeline input before promotion.
