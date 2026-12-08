# Finish_08 — 修正、驗證與首板驗收條件

2026-09-13。STM32H573 + ESP32-S3 Virgo-Pilot；不是 RT1062 Virgo-II。

## 已完成修正

- U25.5 QOD 加入正確 NC。依 TPS22919 資料表允許懸空，設計意圖為停用主動快速放電。
- 移除 J13.MP 接地焊盤殘留 NC。不是刪除 J13 的接地連線。
- ERC 由 1 error / 1 warning 變成 0 / 0；語意 netlist 不變；PCB 銅箔、placement、rules 不變。
- 以 Finish_07 的 p16 為 PCB 基準，正式發布目錄必須配對上述修正後的原理圖。不能使用舊正式目錄或直接執行舊 promote.sh。
- 撤回「約 1 A 限流」及「短路不會使主板重置」的保證。

## 電源承諾的修正

TPS22919 的 1.5 A 是連續電流額定值，不是精準的 1 A 限流設定。部分條件下限流典型值為 3 A；硬短路區另有不同規格。它的自保護不能保證共用的 5V_SYS / 3V3_MAIN 不掉電。

U20 的 2 A buck 輸出供應主板、Wi-Fi 及外部週邊。U21 的 2.5 A 額定值不會把 U20 升級成 2.5 A 電源。電池端 F1 額定電流也不能直接當成 5 V 端的可用電流。

初期以 0.25 A、0.5 A 電子負載逐步測試 5V_PERIPH；**0.5 A 只是測試上限，還不是已驗證可保證的供電預算**。先扣除主板與 Wi-Fi 最差工作負載、來源及溫度餘裕，再制定對外規格。C70 的名目 10 µF，以典型 slew 估算充電電流約 32 mA，不能代表外接模組與長線的總湧入電流。

TPS22919 在本設計不作為反向阻斷器使用。J13/J15 為電源輸出；禁止直接接入另一路有源 5 V，除非完成反灌測試及介面設計。

依據：[TI TPS22919](https://www.ti.com/lit/ds/symlink/tps22919.pdf)、[TI TPS2116](https://www.ti.com/lit/ds/symlink/tps2116.pdf)。詳見 power-evidence.md。

## 數位與銅箔檢查

- KiCad 10.99.0 重新 refill / save / DRC / schematic parity。
- 0 未連接、0 parity；未發現短路、clearance、hole-to-copper、hole-to-hole 或環寬違規。
- 仍有 2 個 courtyard error：Q1/J1、D20/J1。這是具名審查項目，不隱藏成「DRC 零錯誤」。J1 是手工線材連接區，組裝要遵守本體及線材淨空。
- 本輪依 F.Fab 外形轉換計算的間距為 3.109 / 2.159 mm；舊紀錄 2.36 / 0.89 mm 未附量測方法，不再混稱為相同測量。兩組皆為正間距；實際線材彎曲、手焊與拉力固定仍需組裝審查。
- 71 個絲印 warning：49 overlap、22 over-copper。Gerber 出圖扣除防焊開口；未聲稱位號全部清晰。維修使用組裝圖與接頭表，不依賴被擋住的位號。
- 既有 DRC 忽略項目完整列在 package-verification.json；例如 missing_courtyard、footprint filter/type 不是由這份 DRC 自動覆蓋的檢查。

## 製造前仍需明確確認

1. 板廠承接 6 層、1.60 mm、72 × 125 mm、R1.5，確認實際疊構及層序。USB 阻抗未經場求解/實測；85–90 Ω 的舊估算不是驗證證據。若要求 90 Ω ±10%，先取得板廠對現有幾何的回覆；不得未經審查直接改 Gerber。
2. 四處 SMD pad 內通孔須 IPC-4761 Type VII 樹脂填孔、電鍍蓋孔，不能只蓋綠油或普通塞孔。位置見 FAB-NOTES。無 blind / buried / microvia。
3. J2 四個電鍍長孔、分離 PTH/NPTH、J6 兩個 F.Cu 禁佈區、雙面白色絲印、黑阻焊與 ENIG 不可在 CAM 階段遺失。
4. 要求裸板依 IPC-D-356 做 100% 電測。它驗證製成銅箔符合網表，不能驗證外接線束、元件功能或原理圖本身正確。
5. BOM 含被動件通用規格，仍需組裝廠回覆實際可訂購 MPN、電容 DC-bias 降容、額定電壓/溫度及替代料。C69/C70 的候選 MPN 只列在 power-evidence.md，尚未冒充採購批准。
6. U25 的現有 0.65 mm pitch land 與 TI 範例 land 尺寸不同；由組裝廠審查 stencil / 焊接窗口。pitch 符合不等於完整焊接製程認證。
7. J13/J15 腳位依 DS-009；TX/RX 從控制板角度命名。每條實際線束仍要核對 pin 1 方向與模組電壓。其他外觀相近 JST-GH 是自訂 pinout，不能混插。

## 首板 bring-up

1. 未上電先檢查極性、錫橋與各電源對地阻值；電容充電造成的阻值變化不直接視為短路。J1 為 XT30 線材/pigtail 裝配，JP3 預設 OPEN，TP1 不貼件。
2. 先以限流工作台電源供電，不接 LiPo 或外部模組。確認 VBAT 保護、5V_BAT、5V_SYS、3V3_MAIN、3V3_WIFI、3V3_ANALOG、3V3_SD、5V_PERIPH 及溫升，再涵蓋預定 2S–4S 工作電壓範圍。
3. 使用實體 SWD rescue 路徑，先驗證 STM32 裝置 ID、erase/program/verify/reset、基本時鐘與看門狗。ESP32 先驗證 UART recovery，再測 USB 與 Wi-Fi。不要讓首刷依賴尚未驗證的無線 debug firmware。
   R12 已把 BOOT0 下拉至 GND；**JP4 正常保持 OPEN，閉合只用於拉高 BOOT0 進 recovery**。獨立逐腳驗證見 boot-supervisor-check.md；初期的相反判讀已撤回，未進入正式版本。
   Y1 是 **25 MHz 主動 oscillator**，STM32 韌體須選 HSE bypass，而不是被動晶體模式。U2 的天線禁銅區已在檔案中，但最終外殼、線束與金屬鄰近物的 RF 影響尚未驗證。
4. 示波器同步看 5V_SYS、3V3_MAIN、NRST；測 Wi-Fi 高負載、SD 寫入、CAN 與週邊負載重疊。由低負載開始，再做受控 hot-plug、cold/hot short 與恢复測試。使用限流測試治具；不要直接短接 LiPo。
5. 依接頭表逐腳量測 J13/J15，確認 MCU TX 到模組 RX、共地、5 V 供电及 3.3 V logic；再測 GNSS/PPS、I²C、IMU、barometer、CAN、PWM、encoder、ADC、logging。
6. STM32 service USB 與 ESP USB 分開驗證；不得假定兩者插任一 USB 都能提供全板電源。記錄 JP3、開關及 debug jumper 的實際狀態。

本輪交付是可追溯的原型製造資料與驗證紀錄。未完成 SI/PI、閉環穩定度、熱驗證或帶電功能測試，不能將 DRC 通過描述為產品量產合格。
