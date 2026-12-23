# 《欧洲的桥》第 201 页 · 定稿归档记录

- 定稿日期：2026-12-23（Pacific/Auckland）
- 用户明确指令：**“定稿。制作下页”**，针对已审阅的 **R3**。
- 定稿件：**R3 字节不变归档为 Final**；没有重排、重绘、重新压缩或回退到R1/R2。R1、R2保留为历史工作稿，不删改。
- 原图编号：0201；主题：奥地利 · 格蒙登 Schloss Ort（奥特城堡）木桥；两枚风景明信片校正件。

## 1. 定稿文件与校验

| 用途 | 文件 | 大小 | SHA-256 |
|---|---|---:|---|
| 定稿 A4 PDF | `Europe-201-Final-A4-eb3871db1a3d362f.pdf` | 14,244,778 bytes | `eb3871db1a3d362fc9d006c2238187cccc7a9943d321a381b99574044c4cf1fd` |
| 定稿预览 JPG | `Europe-201-Final-A4-preview-efe55a78198e285e.jpg` | 561,693 bytes | `efe55a78198e285e45ad11bde2f3f352dc08756a4e0215d7e6f9caea2621f46e` |
| 经用户定稿的制版稿 | `Europe-201-R3.pdf` | 14,244,778 bytes | `eb3871db1a3d362fc9d006c2238187cccc7a9943d321a381b99574044c4cf1fd` |
| R3 预览 | `Europe-201-R3.jpg` | 561,693 bytes | `efe55a78198e285e45ad11bde2f3f352dc08756a4e0215d7e6f9caea2621f46e` |

Final PDF与R3 PDF、Final预览与R3 JPG均哈希逐字节相同。`manifest-201.json` 已按本系列 `name / original / sha256` 登记。

成品复验：PDF **1页，595.2756×841.8898 pt = 210.00×297.00 mm，A4纵向**；5个图像资源，其中两卡各 **2440×1760 px**；文字层326字符；预览 **1654×2339 px，200 dpi**。标题、双语图注、页眉、页脚201、系列水印均保留R3审定样。

## 2. 定稿内容要点（= R3）

- 两枚用户原藏奥地利格蒙登Traunsee风景明信片，经透视校正、裁直及等规格化后入册；保留原卡画面、原 `Schloss Ort` 红字及底部 `GMUNDEN · FERIENREGION TRAUNSEE` 印字；不改作别的现代风景、不补造发行资料。
- 两片整卡同为 **2440×1760 px = 122×88 mm**；各自图芯同为 **2280×1600 px = 114×80 mm**；上、下、左、右纸边各 **80 px = 4.00 mm**，纸边暖象牙白，极细古铜灰内框线。
- 下片照片与题字带边界经垂直错切校正为水平（最终实测斜率0.000136，R2残余0.022627）；题字全部字形保留。
- 两芯由原始640×853照经 **EDSR ×4** 超分母版重新裁取；温和gamma0.90提亮、饱和度×1.045及明度反锐化（radius1.15 px、amount58%、threshold2）。成品置入标称 **508 dpi**；上/下芯平均亮度分别提升约6.2%/9.4%，Laplacian方差分别提升约23%/34%。超分为图像增强，不等同恢复未知真实细节。
- 定稿沿用系列古铜双线页框、四角蓝金卷草、`欧洲的桥 / Bridges of Europe` 页眉、Schloss Ort小景装饰、页题 **奥地利 · 格蒙登 奥特城堡桥** / *Austria · Gmunden · Schloss Ort Bridge*、两组中英图注、菱形分隔线、轻水印“张东望制作”。

## 3. 发布

- Final PDF：https://github.com/sswinston/-/releases/download/albums-v1/Europe-201-Final-A4-eb3871db1a3d362f.pdf
- Final 预览：https://github.com/sswinston/-/releases/download/albums-v1/Europe-201-Final-A4-preview-efe55a78198e285e.jpg

本次为定稿归档，尚未收到单独的“出图”指令：不制作最终300 dpi逐页ZIP或全册合订。后续若说“出图”，再从本定稿PDF输出归档。
