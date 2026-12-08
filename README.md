# Virgo-Pilot

繁體中文 · [English](README.en.md)

Virgo-Pilot 是用於飛控韌體開發與系統整合測試的主控板原型。設計目的是在同一塊板上整合感測、控制、資料記錄與 Wi-Fi，支援測試和資料分析，並為無線韌體更新（OTA）提供硬體基礎。

- **感測與記錄**：板載慣性與氣壓感測器提供運動與氣壓資料，可外接 GNSS 取得定位，並透過 microSD 保存測試紀錄。
- **控制與整合**：以 STM32H573 為主控，提供 PWM 輸出、編碼器回授和類比輸入，並透過 CAN 連接外部模組。
- **無線韌體更新（OTA）**：日常韌體迭代預計以 ESP32-S3 的 Wi-Fi OTA 為主，板卡裝入機構後也能更新。完整更新流程仍待驗證。板上另保留 USB 維護介面與 SWD，供初始燒錄、底層除錯或 OTA 無法使用時依情況選用。

板尺寸為 72 × 125 mm，採六層 PCB。

![Virgo-Pilot 板卡等角渲染圖](Finish_11/render/virgo-iso.png)

## 硬體圖集

| 板卡正面 | 板卡背面 |
| --- | --- |
| ![板卡正面 3D 渲染](Finish_11/render/virgo-top.png) | ![板卡背面 3D 渲染](Finish_11/render/virgo-bottom.png) |

| 頂層佈線（F.Cu） | 底層佈線（B.Cu，同方向對照） |
| --- | --- |
| ![頂層銅箔與走線](docs/readme-images/pcb-front-copper.png) | ![底層銅箔與走線](docs/readme-images/pcb-back-copper.png) |

### 原理圖排版試作

兩頁局部試作依功能排列元件，並在 Wi-Fi 供電區直接畫出兩顆旁路電容的並聯關係。試作與正式版的 240 個網路及 262 個元件資料相符，兩版 ERC 都是零項違規。

**ESP32-S3 無線模組、供電旁路與啟動／維護電路**

![ESP32-S3 無線模組原理圖](docs/readme-images/schematic-wifi-compact.png)

**BMI088 慣性與 BMP390 氣壓感測器原理圖**

![BMI088 與 BMP390 感測電路原理圖](docs/readme-images/schematic-sensors-compact.png)

[正式版完整原理圖 PDF](Fab_Release/doc/schematic.pdf)

## 目前版本

- **Finish_10** 是目前的硬體與原型製造包版本。這版更新了三組開關電源的接地銅箔與接地過孔。[硬體變更與驗證](Finish_10/CHANGES.md)
- **Finish_11** 新增訊號完整性（SI）幾何初篩與板卡渲染圖，PCB、原理圖與 BOM 沿用 Finish_10。[SI 初篩報告](Finish_11/reports/si-screen.txt) · [分析腳本](Finish_11/scripts/si_screen.py)

## 專案資料

| 資料 | 入口 |
| --- | --- |
| KiCad 設計來源 | [原理圖與 PCB 專案](Current_Project/Virgo-Pilot.kicad_pro) |
| 驗證副本 | [KiCad 10.99 重填銅後的專案](Native_Validation/Virgo-Pilot.kicad_pro) |
| 原型製造資料 | [Finish_10 裸板包](Fab_Release/_submit/Virgo-Pilot-Finish10-bare-board.zip) · [Finish_10 組裝包](Fab_Release/_submit/Virgo-Pilot-Finish10-assembly.zip) |
| 接頭與文件 | [接頭腳位表](Fab_Release/doc/CONNECTOR-PINOUT.md) · [製造審查](Fab_Release/doc/RELEASE-REVIEW.md) |
| 元件資料 | [TI LMR33620 原廠資料表](https://www.ti.com/lit/ds/symlink/lmr33620.pdf) |

Finish_10 的 DRC 記錄有 0 個未連接項目、0 處原理圖與 PCB 不一致、2 項已審查的元件外框違規及 80 項絲印警告。打樣前需確認板廠疊構、四處 Type VII 焊盤內過孔製程與組裝料號。首板上電與功能驗證仍待完成。[Finish_10 驗證紀錄](Finish_10/CHANGES.md)

## 授權

Virgo-Pilot 原創設計、文件與工具可依授權條款做非商業使用、修改、分享與打樣。商業使用須事先取得著作權人另行書面授權。第三方素材依各自條款提供。[授權全文](LICENSE.md) · [商用授權洽詢](https://github.com/Hysus12)
