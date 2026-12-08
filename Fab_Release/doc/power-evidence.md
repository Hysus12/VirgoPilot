# Finish_08 power evidence

Scope is the five-part power path around `5V_SYS`/`5V_PERIPH`: U21, U20, U22, U23 and U25. This is a read-only review of the current Finish_07 source (`Finish_07/work/p16.kicad_pcb` and `Finish_07/work/p1/`); no PCB, schematic, BOM or routing file was changed.

## Observed source chain

The board maps the chain as follows:

- Battery input is `J1` (`XT30 pigtail`) -> `F1` (`Littelfuse 0467002.NR`, 2 A fuse) -> protected battery nets -> `U20` (`LMR33620ADDAR`, 2 A buck) -> `L1` (`74438367100`, 10 uH) -> `5V_BAT`.
- USB input is `J2` (`TYPE-C-31-M-12`) `5V_USB` -> `JP3` (`OPEN default - USB power enable`) -> `5V_USB_OPTIONAL`. The board also has `U9` (`USBLC6-2SC6`) on the USB connector supply/data area.
- `U21` is `TPS2116DRLR`. Measured pad/net mapping has `5V_BAT` and `5V_USB_OPTIONAL` as the two source paths and `5V_SYS` on the output pads. Its `PWR_PRIORITY` and `PWR_BAT_STATUS` nets are present.
- `U22` and `U23` are both `AP63203WU-7`, with `5V_SYS` at VIN/EN and outputs `3V3_MAIN` and `3V3_WIFI`. These are shared `5V_SYS` loads, along with U11/U12 and local decoupling.
- `U25` is `TPS22919DCKR`: IN=`5V_SYS`, GND=GND, ON=`3V3_MAIN`, NC pin 4, QOD pin 5, VOUT=`5V_PERIPH`. `C69` is the U25 input capacitor (`1uF 10V X7R`); `C70` is the output capacitor (`10uF 10V X7R`). `5V_PERIPH` feeds J13.1 and J15.1.

These are source/netlist observations. They do not measure rail current, transient droop, junction temperature or load behavior.

## Datasheet constraints

- [TPS22919 datasheet](https://www.ti.com/lit/ds/symlink/tps22919.pdf) specifies VIN 1.6–5.5 V, 1.5 A maximum continuous current, 2.5 A pulsed current, and DCK RON of 125 mOhm maximum at 5 V/25 C (200 mOhm over the full stated temperature range). The short-current tables are condition-dependent: typical 3 A in the current-limit region, but typical 0.5 A for the hard-short region, with 30–900 mA min/max across conditions. Its QOD pin may be tied to VOUT, used with an external resistor, or left open; left open disables active output discharge.
- [TPS2116 datasheet](https://www.ti.com/lit/ds/symlink/tps2116.pdf) specifies 1.6–5.5 V inputs, 2.5 A maximum continuous output and reverse-current blocking. The product page identifies the device as a 40 mOhm 2.5 A power mux. Reverse-current blocking is a protection function, not proof that every external backfeed or system transient is harmless.
- [LMR33620ADDAR product data](https://www.ti.com/product/LMR33620/part-details/LMR33620ADDAR) identifies the installed U20 orderable as a 3.8–36 V input, 2 A synchronous buck. [AP63203 family data](https://www.diodes.com/datasheet/download/AP63200-AP63201-AP63203-AP63205.pdf) identifies U22/U23 as 2 A synchronous bucks with 3.8–32 V input.

The battery path therefore has a **2 A U20 output rating** before the shared U21/5V_SYS loads are counted. F1's 2 A value is its battery-input fuse/protection rating, not a 2 A 5 V output-current guarantee; U20 input current depends on battery voltage, efficiency and output load. The USB path has an external source limit, while U21 itself is 2.5 A. The lower system limit after U22/U23/U11/U12 load is not established by the source files.

## Calculated screening values and provisional budget

The following calculations use nominal 5 V and the installed nominal capacitor values; effective capacitance, cable capacitance and load current must be measured.

- TI's TPS22919 typical 5 V slew example is 3.2 mV/us. For C70=10 uF, `I=C*dV/dt` gives about **32 mA** capacitor-only inrush at 5 V. The analogous typical values are about 27 mA at 3.6 V and 18 mA at 1.8 V. TI's 47 uF/150 mA example is an application example, not a universal capacitance limit.
- C70 stores `0.5*C*V^2 = 125 uJ` at 5 V. A hot short can add cable and peripheral capacitance energy, so this number is only the local C70 contribution.
- For first-prototype screening, use **0.5 A continuous as an initial test ceiling for 5V_PERIPH** (2.5 W at 5 V) until the shared rail is measured. This is **not an established safe budget**, a TPS22919 rating or a guarantee of no reset. Use `I_PERIPH_allow = max(0, min(0.5 A, 1.5 A U25 continuous, I_5V_SYS_source - I_5V_SYS_board_worst))`, with the source term bounded by approximately 2.0 A U20 output on the battery path or 2.5 A at the U21 device on the USB-selected path. Reduce the ceiling if the measured existing 5V_SYS load leaves less margin.
- A practical initial rail screen is U25 IN >= **4.5 V** at the intended load (10% below nominal), ON >= **1.0 V**, and no observed 3V3_MAIN reset. 4.5 V is an engineering acceptance screen; the TI operating minimum is 1.6 V and does not establish system-level reset immunity.
- For a cold hard short, the TPS22919 hard-short current is specified as 0.5 A typical (30–900 mA range). The illustrative input dissipation at 5 V and 0.5 A is 2.5 W, so thermal limiting/cycling and 5V_SYS droop are credible. For a hot short, C70 begins charged and the external cable/load energy is additional. Test these cases separately.

## Bring-up tests

1. With power removed, check `5V_PERIPH` to GND and `5V_SYS` to GND for an unexpected hard short; account for capacitive charging when using an ohmmeter.
2. Power the board from each intended source with a current-limited bench supply. Probe U21 output/5V_SYS and U25 IN, OUT, ON and 3V3_MAIN with no external peripheral, then with a 0.25 A and 0.5 A electronic load. Record VIN droop, OUT rise time, source current and U25 temperature. Use the 4.5 V/1.0 V screens above as initial evidence only.
3. Repeat hot-plug with C70 and a controlled external load; increase external capacitance only with a current-limited fixture. Compare the measured inrush with the 32 mA C70-only calculation.
4. Apply a controlled cold short and a separately precharged hot short at the J13/J15 5 V pin. Check 5V_SYS droop, U25 thermal cycling, recovery and repeated-start behavior. Do not infer system survival from the switch's short protection.
5. With U25 OFF (`ON` low/3V3_MAIN absent), apply at most 5 V through a current-limited source to 5V_PERIPH and measure 5V_SYS, 5V_BAT and 3V3_MAIN for backfeed. TPS22919 is not being treated as a reverse-blocking load switch here.
6. U25 QOD is **deliberately floating** in `Finish_08/work/candidate-fixed`; its no-connect marker is at `(63.50,154.94)`, so active output discharge is intentionally disabled. Only the pin 5 QOD no-connect marker was added; the stale J13.MP marker was removed. Pin 4 was not changed. ERC-after has zero violations, and the candidate-fixed PCB hash is identical to the pre-fix candidate PCB hash (`C8B71933310A4483A5217675BBD55745AEB6910E94958D47DD9FB91FB7680B89`). Treat floating-QOD behavior as a documented bring-up condition rather than an unresolved release task.

## U20 feedback setpoint

The candidate netlist places `R4=100k 1%` from `5V_BAT` to `BUCK5_FB` and `R5=24.9k 1%` from `BUCK5_FB` to GND at U20 FB pin 5. TI's [LMR33620 datasheet](https://www.ti.com/lit/ds/symlink/lmr33620.pdf) gives `VOUT = VREF*(1+RFBT/RFBB)`, nominal `VREF=1 V`, and uses the same 100 kOhm/24.9 kOhm pair for its 5 V example. The calculated nominal setpoint is **5.016 V**. Combining the datasheet VFB limits (0.985–1.015 V) with independent 1% resistor extremes gives an approximate **4.86–5.17 V** component-tolerance envelope before load regulation, inductor/capacitor effects and layout drops. This is a calculated setpoint check, not a measurement of the assembled board.

## Package and capacitor sourcing notes

Measured on the p16 U25 footprint: SC-70-like 0.65 mm pitch, six F.Cu SMD pads, each approximately 1.025 x 0.350 mm. TI's [TPS22919 package addendum](https://www.ti.com/lit/ml/mpds038e/mpds038e.pdf) shows the DCK/SC-70 0.65 mm pitch and an example 0.900 x 0.400 mm land. Pitch matches; the installed custom land is longer and narrower than that example, so assembly solderability should be checked against the actual fabricator/stencil process. This comparison is not a package qualification.

The source strings for C69 and C70 are generic (`1uF 10V X7R` and `10uF 10V X7R`), not supplier orderable numbers. Candidate sourcing references, without changing the BOM, are KEMET [C0603C105K8RACTU](https://search.kemet.com/download/specsheet/C0603C105K8RACTU) for C69 and [C0805C106K8RACTU](https://search.kemet.com/download/specsheet/C0805C106K8RACTU) for C70; AEC-Q200 variants are [C0603C105K8RACAUTO](https://search.kemet.com/download/specsheet/C0603C105K8RACAUTO) and [C0805C106K8RACAUTO](https://search.kemet.com/component-documentation/download/specsheet/C0805C106K8RACAUTO). Purchasing must verify availability, voltage derating and DC-bias effective capacitance, especially for C70.

The final Finish_08 candidate disposition is intentional floating QOD, fixed NC handling, zero ERC-after violations, and unchanged PCB geometry/hash. The evidence supports only a **0.5 A initial test ceiling** for 5V_PERIPH and the above bring-up tests; it does not establish a safe continuous budget, guaranteed no-reset limit, thermal margin, or production release.
