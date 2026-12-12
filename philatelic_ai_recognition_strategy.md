# 邮品AI图像识别策略与多模态Prompt工程指南

本指南针对**单枚邮票（Stamp）**、**小型张（Souvenir Sheet）**、**小全张（Sheetlet）**及**邮件信封（Cover / Envelope）**的自动视觉识别与分类任务设计，适用于扫描仪白底图及手机实拍图两种场景。

---

## 一、 整体图像识别架构与策略

为了兼顾推理速度、准确率与复杂版式的泛化能力，推荐采用**“视觉预处理 + 几何规则初筛 + 多模态大模型（VLM）精排”**的混合管线（Hybrid Pipeline）。

```text
输入图像 (扫描图 / 手机实拍图)
   │
   ├─► [1. 图像预处理与背景剥离] ──► 透视矫正、去噪、提取主体掩码 (Mask)
   │
   ├─► [2. 空间几何与高频特征分析] ──► 长宽比计算、边缘齿孔检测、内部嵌套检测
   │
   └─► [3. 多模态大模型 (VLM) 结构化推理] ──► 结合视觉特征与OCR语义输出JSON标签
```

### 阶段 1：图像预处理（针对手机实拍与扫描仪）
1. **前景分割与透视矫正（Deskew & Dewarp）**：
   * 使用轻量级分割模型（如 RMBG-1.4 / SAM2）或自适应阈值边缘检测（Canny + 轮廓查找）剥离桌面或扫描仪盖板背景。
   * 对手机斜拍图像执行四点透视变换，还原矩形正视图。
2. **光照与阴影归一化**：
   * 手机拍摄时信封与贴票处易产生反光或厚度阴影，需保留贴票边缘的物理阴影特征（用于区分“贴票信封”与“平印小型张”），同时抑制全局强反光。

### 阶段 2：几何规则与CV特征提取（低成本初筛）
在调用大模型前，通过 OpenCV 或轻量级目标检测模型（如 YOLOv8 / RT-DETR）提取以下量化指标作为辅助特征或前置过滤：

* **指标 A：外轮廓齿孔密度（Perforation Score）**
  * 提取主体外轮廓点集，计算局部曲率变化频率或进行一维傅里叶变换（FFT）。
  * **规则**：若四边呈现高规律性锯齿波特征，直接高置信度指向 `single_stamp`（单枚邮票或连票，无齿票除外）。
* **指标 B：载体长宽比（Aspect Ratio, $R = \max(W,H) / \min(W,H)$）**
  * $R \ge 1.8$（如常见 DL 信封 220×110mm，$R=2.0$）：高度倾向于 `postal_cover`（邮件信封）。
  * $1.0 \le R \le 1.6$：常见于 `single_stamp`、`souvenir_sheet` 或明信片/方型封。
* **指标 C：目标嵌套与面积占比（Containment & Area Ratio）**
  * 检测载体内部是否存在独立邮票单元（`stamp_unit`）：
    * 内部无独立子框，主体即邮票 $\rightarrow$ `single_stamp`
    * 内部含 1~3 枚子票，且 $\sum Area(\text{stamp}) / Area(\text{total}) \in [0.10, 0.55]$ $\rightarrow$ `souvenir_sheet`
    * 内部含 $\ge 4$ 枚规格一致的网格排列子票 $\rightarrow$ `sheetlet`（小全张/版票）
    * 右上角（或左上角）含子票，且 $Area(\text{stamp}) / Area(\text{total}) < 0.15$ $\rightarrow$ `postal_cover`

### 阶段 3：多模态大模型（VLM）精排策略
对于几何特征处于边界模糊区（如无齿小型张、首日封、大型异形票）的图像，将其输入 VLM（如 GPT-4o / Qwen2.5-VL / Gemini 1.5 Pro），通过 **思维链（CoT）+ 严格 JSON Schema** 强制模型按“物理结构 $\rightarrow$ 空间布局 $\rightarrow$ 邮政文本”的顺序推理，杜绝视觉幻觉。

---

## 二、 生产级多模态识别 Prompt 模板

### 1. System Prompt（系统角色与判定规则）

```markdown
你是一名专业的集邮文献与邮政史图像识别专家。你的任务是分析输入的邮品图像，准确判断其所属的物理载体类别，并提取关键视觉与文本证据。

### 类别定义与核心判别标准：
1. **single_stamp（单枚邮票 / 连票）**：
   - 独立存在的邮票主体，画面占满绝大部分区域，仅有极窄边框。
   - 边缘通常具有规律的锯齿状齿孔（早期无齿票或异形票除外）。
   - 画面仅包含发行国名/地区名、面值数字、年份及主题图案，无大面积装饰性边纸。

2. **souvenir_sheet（小型张）**：
   - 外边缘为平直切割的纸张（极少带齿），整体面积明显大于内部邮票。
   - 采用“画中画”平面印刷结构：在较大的装饰性边纸（Margin）内，嵌印有 1 枚或多枚带齿孔（或虚线框）的邮票单元。
   - 边纸通常印有大号主题标题、发行说明或与内票连贯的延伸背景图，**绝对不包含**收寄件人地址栏或邮政编码框。

3. **sheetlet（小全张 / 版票）**：
   - 外边缘平直，内部包含 4 枚及以上规格相同、呈矩阵整齐排列的邮票单元，边纸通常较窄，仅印有色标、版铭或主题名称。

4. **postal_cover（邮件信封 / 首日封 / 明信片）**：
   - 大尺寸信封或卡片载体，邮票仅作为局部凭证**粘贴**在右上角（偶见左上角或背面），邮票边缘可见物理粘贴的厚度差或微弱阴影。
   - 载体表面通常存在以下至少一项实寄或封片特征：收寄件人姓名与多行地址、邮政编码格、完整的圆形/波浪形日戳、挂号/航空标签、条形码，或信封左侧印有首日封（FDC）专属纪念图与“First Day of Issue / 首日封”字样。

5. **other（其他非邮品或无法识别）**：
   - 非邮政发行物、印花税票、严重残缺无法辨认的图像。

### 推理步骤要求（Chain-of-Thought）：
在给出最终分类前，你必须严格按以下四步在 `reasoning` 字段中完成分析：
- **Step 1 [边缘与载体形态]**：观察图像主体的外边缘是锯齿状还是平直切割？估算整体长宽比。
- **Step 2 [内部空间结构]**：画面是单一完整图幅，还是“大纸张内嵌小邮票”？如果是内嵌结构，内票是平面印刷在边纸中，还是物理粘贴在信封表面？内票数量是多少？
- **Step 3 [邮政实寄与文本线索 (OCR)]**：检查是否存在面值、发行标题、收寄地址、邮编框、条形码或邮戳（注意区分仅留在邮票一角的残缺戳与跨越纸张的完整日戳）。
- **Step 4 [易混淆项排除]**：如果是首日封（左侧有大图）与小型张，通过“右上角贴票物理层次感”和“信封折痕/封口特征”进行明确区分。

### 输出格式要求：
必须严格输出合法的 JSON 对象，不要包含任何 Markdown 代码块以外的额外解释文本。
```

### 2. User Prompt（单图推理指令）

```markdown
请识别这张图片中的邮品类别，并按照系统规定的四步推理逻辑输出结构化 JSON 结果。

预期输出 JSON 格式：
{
  "reasoning": {
    "step1_edge_and_shape": "描述外边缘特征（锯齿/平直）及长宽比估计",
    "step2_spatial_layout": "描述画面结构（独立单图/平面内嵌/右上角物理贴票）及内嵌邮票数量",
    "step3_ocr_and_postmarks": "提取可见关键文字（国家、面值、标题、地址）及邮戳形态",
    "step4_disambiguation": "说明排除其他易混淆类别的依据"
  },
  "category": "single_stamp | souvenir_sheet | sheetlet | postal_cover | other",
  "sub_type_hint": "例如：无齿票 / 首日封 / 实寄封 / 异形小型张 / 普通单票",
  "confidence": 0.95,
  "extracted_metadata": {
    "country_or_region": "识别出的发行国家或地区，未知填 null",
    "denomination": "识别出的面值（如 1.20元 / 50c），未知填 null",
    "stamp_count": 1,
    "is_postmarked": true
  }
}
```

---

## 三、 Python 调用与工程落地示例（OpenAI 兼容接口）

以下代码展示了如何将图像编码并结合 Structured Outputs（结构化输出）调用多模态模型，确保返回结果符合预设 Schema：

```python
import base64
import json
from openai import OpenAI

client = OpenAI(api_key="YOUR_API_KEY")

def encode_image(image_path: str) -> str:
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")

def classify_philatelic_item(image_path: str) -> dict:
    base64_image = encode_image(image_path)
    
    # 此处填入第二节的完整 System Prompt
    system_prompt = "你是一名专业的集邮文献与邮政史图像识别专家..."
    user_prompt = "请识别这张图片中的邮品类别，并严格以 JSON 格式输出。"

    response = client.chat.completions.create(
        model="gpt-4o",  # 也可替换为 qwen-vl-max 或 gemini-1.5-pro
        response_format={"type": "json_object"},
        temperature=0.1, # 低温度保证分类确定性与逻辑稳定性
        messages=[
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": user_prompt},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{base64_image}",
                            "detail": "high" # 必须开启 high 模式以看清齿孔与小字面值
                        }
                    }
                ]
            }
        ]
    )
    
    return json.loads(response.choices[0].message.content)

if __name__ == "__main__":
    result = classify_philatelic_item("sample_item.jpg")
    print(json.dumps(result, ensure_ascii=False, indent=2))
```

---

## 四、 关键调优与避坑指南

1. **图像分辨率参数（`detail: "high"`）**：
   * 识别齿孔和小型张内票面值高度依赖局部高频细节。在调用 API 时，**严禁使用低分辨率缩略图（`low` 模式）**，建议输入图像长边保持在 `1024px ~ 2048px` 之间。
2. **首日封（FDC）与小型张的防误判增强**：
   * 首日封左侧的装饰图常与小型张边纸高度相似。若业务中首日封占比较高，可在 Prompt 的 Few-Shot 示例中加入 1 组“首日封 vs 小型张”的对比图，重点提示模型关注**右上角邮票的粘贴物理阴影**以及**左侧图案下方的纪念文字排布**。
3. **批量处理成本优化**：
   * 若需处理数万张库存图，先用本地 OpenCV 脚本过滤掉 `长宽比 > 1.8 且面积较大` 的标准信封，以及 `边缘高频齿孔特征显著` 的标准单票，仅将剩余约 20%~30% 的复杂版式送入多模态大模型，可节省 **70% 以上的 API 推理成本**。
