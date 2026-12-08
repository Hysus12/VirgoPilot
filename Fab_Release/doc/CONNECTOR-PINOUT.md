# Virgo-Pilot Rev A — Finish_08 接頭表

由已驗證 p16 PCB pad/net 映射保留。J13/J15 依 DS-009；TX/RX 是控制板視角，TX 接模組 RX。需核對線束 pin 1 與實際模組規格，不能僅憑插頭外觀判定相容。其他 JST-GH 為自訂腳位，禁止混插。

| 接頭 | 型號 | 位置 (mm) | 腳位 | DS-009 |
|---|---|---|---|---|
| **J1** | XT30 pigtail | (17, 74) | 1:VBAT_RAW / 2:GND | — |
| **J3** | ESP UART recovery 3.3V | (62, 19) | 1:GND / 2:3V3_WIFI / 3:ESP_REC_TX / 4:ESP_REC_RX | — |
| **J4** | External SWD 3.3V; remove JP1 and select DEV | (22, 40) | 1:3V3_MAIN / 2:SWDIO / 3:GND / 4:SWCLK / 5:GND / 6:SWO / 7:NRST | — |
| **J5** | STM32 USB service - battery powered; VBUS sense only | (22, 50) | 1:GND / 2:USB_DM / 3:USB_DP / 4:3V3_MAIN / 5:STM_USB_VBUS | — |
| **J6** | microSD | (65, 103) | 1:SD_D2 / 2:SD_D3 / 3:SD_CMD / 4:3V3_SD / 5:SD_CLK_CARD / 6:GND / 7:SD_D0 / 8:SD_D1 / 9:SD_CARD_DETECT / 10:GND | — |
| **J7** | JST GH 3 | (62, 42) | 1:GND / 2:CAN1_H / 3:CAN1_L | — |
| **J8** | JST GH 3 | (62, 55) | 1:GND / 2:CAN2_H / 3:CAN2_L | — |
| **J9** | JST GH 6 | (14, 115) | 1:GND / 2:PWM_OUT0 / 3:PWM_OUT1 / 4:PWM_OUT2 / 5:PWM_OUT3 / 6:GND | — |
| **J10** | JST GH 6 | (28, 115) | 1:GND / 2:PWM_OUT4 / 3:PWM_OUT5 / 4:PWM_OUT6 / 5:PWM_OUT7 / 6:GND | — |
| **J11** | JST GH 4 | (44, 115) | 1:3V3_MAIN / 2:GND / 3:ENC1_A_CONN / 4:ENC1_B_CONN | — |
| **J12** | JST GH 4 | (58, 115) | 1:3V3_MAIN / 2:GND / 3:ENC2_A_CONN / 4:ENC2_B_CONN | — |
| **J13** | JST GH 6 | (8, 42) | 1:5V_PERIPH / 2:GNSS_UART_TX / 3:GNSS_UART_RX / 4:EXT_I2C_SCL / 5:EXT_I2C_SDA / 6:GND | VCC_5V / TX / RX / SCL / SDA / GND |
| **J14** | JST GH 4 | (8, 58) | 1:3V3_MAIN / 2:GND / 3:EXT_UART_TX / 4:EXT_UART_RX | — |
| **J15** | JST GH 4 | (8, 74) | 1:5V_PERIPH / 2:EXT_I2C_SCL / 3:EXT_I2C_SDA / 4:GND | VCC_5V / SCL / SDA / GND |
| **J16** | JST GH 6 | (64, 74) | 1:3V3_MAIN / 2:GND / 3:EXT_SPI_SCK / 4:EXT_SPI_MOSI / 5:EXT_SPI_MISO / 6:EXT_SPI_NSS | — |
| **J17** | JST GH 6 | (64, 88) | 1:3V3_MAIN / 2:GND / 3:ADC_CONN0 / 4:ADC_CONN1 / 5:ADC_CONN2 / 6:ADC_CONN3 | — |
| **J18** | JST GH 6 | (8, 90) | 1:3V3_MAIN / 2:GND / 3:SPARE_GPIO0 / 4:SPARE_GPIO1 / 5:SPARE_GPIO2 / 6:SPARE_GPIO3 | — |


J13/J15 pin 1 是 U25 輸出的 5V_PERIPH。TPS22919 不是精準 1 A 限流器，也不保證週邊短路時主板不重置。不得把外部有源 5 V 反向接入。詳見 RELEASE-REVIEW.md / power-evidence.md。

TP1.1 = GNSS_PPS，(7.25,49.23)；TP1.2 = GND，(7.25,51.77)。TP1 是裸測試焊盤，不貼件。J13 不攜帶 PPS。
