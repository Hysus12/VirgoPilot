# Virgo-Pilot Rev A — 首次上韌體前必讀

這三件事在板子上都是對的，但**韌體沒設就不會動**，而且都不會給你錯誤訊息。
每一條都足以浪費一整天。依據見 `Finish_08/reports/PIN-REVIEW.md`。

---

## 1. PWM4 / PWM5 必須用 TIM8，不可用 TIM3

`ENC1_A` / `ENC1_B` 在 **PA6 / PA7**，這兩腳能做正交解碼的只有 **TIM3**
（PA6 的 TIM13、PA7 的 TIM14 都是單通道，做不了編碼器）。編碼器 1 因此佔死 TIM3。

`PWM4` / `PWM5` 在 **PC6 / PC7**，可以選 TIM3_CH1/CH2（AF2）或
**TIM8_CH1/CH2（AF3）**。

> CubeMX 自動配置時常常挑 TIM3。一旦挑下去，編碼器 1 與這兩路 PWM 互相覆蓋，
> 沒有任何警告——症狀是兩路馬達不動，或編碼器讀不到值，或兩者都有。

**設定：PC6 / PC7 → TIM8_CH1 / TIM8_CH2，AF3。**

其餘計時器沒有衝突：PWM0-3 = TIM1_CH1-4（PE9/PE11/PE13/PE14），
PWM6/7 = TIM16_CH1 / TIM17_CH1（PF6/PF7），ENC2 = TIM4_CH1/CH2（PD12/PD13）。

---

## 2. HSE 必須設成 BYPASS，不是石英晶體

**Y1 是 25 MHz 主動 oscillator**，不是被動晶體。

板子接法已驗證：`PH0`(pin 23) = `HSE_BYPASS_IN`，**`PH1`(pin 24) 完全空接**。
這是 bypass 模式該有的接法；石英晶體會同時用到 PH0 和 PH1。

```c
RCC->CR |= RCC_CR_HSEBYP;     /* 先設 bypass */
RCC->CR |= RCC_CR_HSEON;      /* 再開 HSE */
```

CubeMX：RCC → High Speed Clock (HSE) → **BYPASS Clock Source**（不要選
Crystal/Ceramic Resonator）。選錯的話 HSE 永遠等不到 ready，系統會停在
預設的 HSI 上或卡死在時鐘初始化。

---

## 3. USB 要先宣告 VDDUSB 有效

STM32H5 的 `VDDUSB` 是獨立供電域。板子上它接到 3V3_MAIN（pin 106，正確），
但**收發器預設是隔離的**，要用軟體打開：

```c
PWR->USBSCR |= PWR_USBSCR_USB33DEN;          /* VDDUSB 電壓偵測器 */
PWR->USBSCR |= PWR_USBSCR_USB33SV;           /* 宣告 VDDUSB 有效 */
while (!(PWR->VMSR & PWR_VMSR_USB33RDY)) { } /* 等就緒 */
```

少了這段，USB 完全沒有反應——枚舉不到、D+ 上拉不會出現，很容易被誤判成
硬體壞掉或線材問題。

---

## 不需要擔心的一項

`VDDIO2`（pin 121，供應 PORTG）在 STM32L4 / U5 上要先設 `PWR_CR2.IOSV` 才會動。
**STM32H5 不用**——查過 H5 的 PWR 暫存器定義，只有唯讀的 `VMSR.VDDIO2RDY`
狀態位元，沒有對應的致能位元。所以 PG12/13/14（IMU 的 SPI6）一上電就能用。

---

## 其他上電前要知道的

| 項目 | 說明 |
|---|---|
| PWM 準位 | 輸出經 SN74LVC244 緩衝，是 **3.3 V**，不是 5 V。現代電變可以，老式類比舵機可能不行。 |
| PWM 失效安全 | `MCU_OUTPUT_DISABLE`(PE7) 經或閘控制 244 的 OE。重置期間輸出為高阻，靠 10 k 下拉保持低電位。 |
| 狀態 LED | 在 **PC13**，該腳驅動能力約 3 mA、速度受限。板上用 2.2 kΩ 約 0.6 mA，會亮但偏暗，這是刻意的。不要改大電流。 |
| BMI088 | PS 接地 = SPI 模式。加速度與陀螺各有 CS（PA4 / PB0），SDO1+SDO2 併在同一條 MISO。 |
| BMP390 | CSB 接 3V3 = I²C 模式，SA0 接地 → 位址 **0x76**。 |
| 感測器供電 | VDD = 2.8 V，但 **VDDIO = 3.3 V**，所以匯流排準位就是 3.3 V，不需要準位轉換。 |
| microSD | 電源由 U10 (TPS22919) 切換，`SD_POWER_EN` = PB1。要重新插拔卡片請用它斷電再上電。 |
| J13 / J15 的 5 V | 是**輸出**，由 U25 供應。**不可以從外面灌另一路 5 V 進來**——U25 沒有反灌阻斷。 |
| J13 / J15 的 I²C | 3.3 V 邏輯，上拉到 3V3，ESD 箝位是 3.3 V 等級。不要接會把匯流排拉到 5 V 的裝置。 |
