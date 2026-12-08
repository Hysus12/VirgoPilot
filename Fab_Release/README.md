# Virgo-Pilot Rev A — Finish_10 原型製造包

Finish_10（2026-09-25）；72 × 125 mm、6 層、R1.5 mm、1.60 mm、STM32H573 + ESP32-S3。

262 個 footprint 物件，**255 個組裝位置**；CPL/BOM reference 集合完全相同。H1–H4、J1 線材連接區、JP3 solder jumper、TP1 裸測試點不在機器貼裝清單。共 71 行分組 BOM；244 個 SMD 位置、其餘 11 個依 all-pos 處理，不可只拿 smd-pos 當完整裝配表。

本包已修正 U25.5 QOD / J13.MP NC 標記，與新版 PCB 對應。ERC 0；DRC 0 unconnected / 0 parity，保留 2 個已具名審查 courtyard error 與 80 個絲印 warning。不能稱為所有檢查零錯誤。

請先閱讀 **doc/RELEASE-REVIEW.md**、**FAB-NOTES.txt** 與 **doc/CONNECTOR-PINOUT.md**。

- 四個 pad 內通孔必須 Type VII 填孔＋蓋鍍，J2 電鍍長孔與 NPTH 不可混淆。
- 黑阻焊、ENIG、雙面白色絲印；6 層疊構及實際阻抗須由板廠確認。
- BOM 通用被動料規格需映射至實際訂購 MPN；確認 DC bias、極性與 placement rotation。
- 5V_PERIPH 的額定、短路、自保護與系統不掉電是不同問題；本包沒有保證 1 A 精準限流或短路不重置。
- 裸板請按 data/Virgo-Pilot.d356 做 100% 電測；裝配後依首板測試表 bring-up。

## 檔案

gerber/：13 個 Gerber 層及 gbrjob；drill/：PTH、NPTH、長孔與鑽孔圖。
assembly/：完整 all-pos CPL、smd-only 參考、逐件/分組 BOM、組裝圖。
doc/：原理圖、板層 PDF、製造圖、STEP、接頭表、獨立審查與首板計畫。
data/：IPC-D-356、IPC-2581、ODB++。

組裝圖 bottom 是從背面觀看的鏡射圖；CPL 保持原生座標。PDF 使用自動縮放，勿以印刷尺寸量測。STEP 缺 J2/Y1/U20/J1 四個模型，不能用於完整機構碰撞驗收，見 doc/drawing-review.md。

_submit/Virgo-Pilot-Finish10-bare-board.zip 是裸板包；
_submit/Virgo-Pilot-Finish10-assembly.zip 是完整組裝交付包。
兩者都包含版本與製程說明。裸板包不代表可直接自動採購組裝。

release-manifest.json 綁定 raw/native PCB、修正後原理圖及所有非 ZIP 交付檔雜湊。ZIP 容器不納入這份清單。

尚未完成帶電功能、SI/PI、熱或短路瞬態驗證；這是原型工程交付，不是量產資格聲明。
