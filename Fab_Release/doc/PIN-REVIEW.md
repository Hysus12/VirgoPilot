# Virgo-Pilot Rev A — 腳位級複審

2026-09-13。對象：`Current_Project/`（PCB sha256 `c8b71933…`）。

## 方法

不靠記憶。三個機器可讀的權威來源交叉比對：

| 檢查 | 依據 |
|---|---|
| LQFP-144 腳號 → 腳名 | KiCad 官方 `MCU_ST_STM32H5.kicad_sym` 的 `STM32H573ZITx`（由 ST CubeMX 資料庫產生） |
| 腳名 → 可用的外設功能與 AF 編號 | `embassy-rs/stm32-data-generated` 的 `STM32H573ZI.json`（同樣源自 CubeMX） |
| 腳名 → 網路 | 專案自己的 `.kicad_pcb` + 符號庫 |

腳本：`Finish_08/scripts/{pinmap,check_mcu_pins,af_review}.py`
原始輸出：`Finish_08/reports/{pinmap-U1,af-review}.txt`

---

## 最大的風險已排除

專案用的 `Virgo-Pilot:MCU` 是**手工畫的符號**。如果它的腳號和真實封裝對不上，
整張原理圖就是錯的，而 ERC / DRC / parity **完全驗不出來**——它們只證明板子
和原理圖一致，不證明原理圖對應到真實晶片。

> **144 支腳全部比對，0 個不符。**

包含 H5 專有的 VDDIO2（pin 121）與兩支 VCAP（pin 70、142）；此型號沒有 SMPS
腳位，官方符號也確實沒有。

## 功能腳位：50 條網路，0 個錯誤

每一條有功能意義的網路都落在支援該功能的腳位上：

| 功能 | 腳位 | 外設 / AF |
|---|---|---|
| GNSS UART | PA2 / PA3 | USART2 TX/RX, AF7 |
| ESP UART | PA9 / PA10 | USART1, AF7 |
| 外部 UART | PD8 / PD9 | USART3, AF7 |
| 外部 I²C（J13/J15） | PF0 / PF1 | I2C2 SDA/SCL, AF4 |
| 氣壓計 I²C | PB8 / PB9 | I2C1, AF4 |
| 外部 SPI | PE2/PE4/PE5/PE6 | SPI4, AF5 |
| ESP SPI | PB10/PB12/PB14/PB15 | SPI2, AF5 |
| IMU SPI | PG12/PG13/PG14 | SPI6, AF5 |
| CAN1 / CAN2 | PD0,PD1 / PB5,PB6 | FDCAN1 / FDCAN2, AF9 |
| microSD 4-bit | PC8-PC12, PD2 | SDMMC1, AF12 |
| USB | PA11 / PA12 | USB DM/DP, AF10 |
| PWM0-3 | PE9/PE11/PE13/PE14 | TIM1 CH1-4, AF1 |
| PWM4-5 | PC6 / PC7 | TIM3 **或 TIM8** CH1-2 |
| PWM6-7 | PF6 / PF7 | TIM16 / TIM17 CH1, AF1 |
| 編碼器 1 / 2 | PA6,PA7 / PD12,PD13 | TIM3 / TIM4 CH1-2, AF2 |
| ADC ×5 | PA0, PC0-PC3 | ADC1/ADC2 |

三組 SPI 用三個不同實例、兩組 I²C 用兩個不同實例、三組 UART 用三個不同實例、
兩路 CAN 用兩個實例——沒有互搶。

---

## 必須知道的三件事（板子沒問題，是韌體會踩的坑）

### 1. PWM4/5 一定要用 TIM8，不能用 TIM3 ← 最容易中的

`ENC1_A/B` 在 PA6/PA7。這兩腳能做的只有 TIM3_CH1/CH2；另外的 TIM13/TIM14 是
單通道計時器，做不了正交解碼。所以**編碼器 1 佔死 TIM3**。

而 `PWM4/PWM5` 在 PC6/PC7，可以是 TIM3_CH1/CH2（AF2）**或** TIM8_CH1/CH2（AF3）。

> CubeMX 預設常常挑 TIM3。挑下去，編碼器 1 和兩路 PWM 互相蓋掉，
> 而且不會有任何錯誤訊息——只會有兩路馬達不動、或編碼器讀不到。
> **PWM4/PWM5 必須設成 TIM8（AF3）。**

### 2. HSE 必須設 bypass

Y1 是 25 MHz **主動** oscillator。板子端已經驗證接法正確：
`PH0 = HSE_BYPASS_IN`（pin 23），**`PH1` (pin 24) 空接**——這正是 bypass 模式
該有的接法，不是石英晶體的接法。

韌體要 `RCC_CR.HSEBYP = 1`（CubeMX 選 "BYPASS Clock Source"）。
設成晶體模式的話 HSE 永遠不會起振。

### 3. USB 要先開 `PWR_USBSCR.USB33SV`

STM32H5 的 VDDUSB 是獨立供電域，**必須用軟體宣告它有效**，收發器才會動：

```
PWR->USBSCR |= PWR_USBSCR_USB33DEN;   // 電壓偵測器
PWR->USBSCR |= PWR_USBSCR_USB33SV;    // 宣告 VDDUSB 有效
// 等 PWR->VMSR 的 USB33RDY
```

板子端 VDDUSB（pin 106）= 3V3_MAIN，正確。少了這兩個位元，USB 完全沒反應。

### 附帶好消息：VDDIO2 不需要軟體致能

L4 / U5 上 PORTG 要先設 `PWR_CR2.IOSV` 才會動。查過 H5 的 PWR 暫存器定義，
只有唯讀的 `VMSR.VDDIO2RDY` 狀態位元，**沒有對應的致能位元**。
所以 PG12/13/14（IMU 的 SPI6）一上電就能用。

---

## 支援電路逐項確認（都對）

| 項目 | 實作 |
|---|---|
| VCAP | pin 70、142 各自獨立 2.2 µF（C27、C35） |
| 類比電源 | 3V3_MAIN → 磁珠 L4 → 3V3_ANALOG，100 nF + 1 µF ×2；VDDA 與 VREF+ 同軌 |
| NRST | 10 k 上拉 + 100 nF |
| BOOT0 | 10 k 下拉 + JP4（常開） |
| ESP32 EN | 10 k + 1 µF 上電重置 RC + JP7 |
| ESP32 IO0 | 10 k 上拉 + JP6 |
| ESP32 strapping | IO3 / IO45 / IO46 空接，靠內部下拉取得 N8 模組（3.3 V flash）的正確預設 |
| USB-C | CC1 / CC2 各 5.1 kΩ 1%，device 端正確 |
| USB ESD | USBLC6-2SC6 |
| PWM 輸出鏈 | MCU → SN74LVC244（3V3）→ 100 Ω 串阻 → 10 k 下拉 → PESD3V3 → 接頭；OE 由或閘控制，具失效安全 |
| IMU / 氣壓計 | VDD = 2.8 V，**VDDIO = 3.3 V** — 分軌用法正確，與 MCU 無準位落差 |
| BMI088 | PS = GND（SPI 模式），加速度/陀螺各自 CS，SDO1+SDO2 併到 MISO |
| BMP390 | CSB = 3V3（I²C），SA0 = GND（位址 0x76） |
| I²C 上拉 | 外部匯流排 4.7 k ×2、氣壓計匯流排 4.7 k ×2，皆拉到 3V3 |
| 狀態 LED | PC13 → LED → 2.2 kΩ → GND ≈ 0.6 mA，**在 PC13 約 3 mA 的驅動上限內** |
| microSD | 電源由 TPS22919 切換，資料線 47 k ×5 上拉，CD 10 k 上拉 |
| CAN | 每路 120 Ω 終端各自藏在跳線後面（只在匯流排末端裝） |

## 設計層面的兩點提醒

- **PWM 輸出是 3.3 V**（緩衝器吃 3V3_MAIN），不是 5 V。現代電變都吃得下，
  老式類比舵機可能要 5 V。
- **J13/J15 的 I²C 是 3.3 V 邏輯**，ESD 箝位是 PESD3V3，上拉拉到 3V3。
  標準 Pixhawk 週邊（3.3 V 邏輯）沒問題；若接到會把匯流排拉到 5 V 的裝置，
  D105/D106 會箝住，匯流排會壞掉。

---

## 結論

這一輪沒有找到任何需要改板的錯誤。支援電路的品質比我預期的高——
PC13 的驅動限制、感測器分軌 VDDIO、PWM 的失效安全 OE、SD 電源切換，
這些都是有人想過才會有的細節。

風險從「腳位可能整排錯」降到「韌體要知道三件事」。
