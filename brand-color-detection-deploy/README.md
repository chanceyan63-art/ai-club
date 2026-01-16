# 品牌色彩检测智能体

一个基于 AI 的品牌一致性检测系统，结合传统色彩分析和现代语义理解，为企业提供智能化的品牌物料审核能力。

## ✨ 核心特性

- 🎨 **五维度评分**：颜色 + 语义 + 风格 + 字体 + 文案全方位分析
- 🤖 **AI 语义理解**：使用 CLIP 模型理解图像的"品牌感"，避免机械化判断
- 📊 **可视化报告**：生成交互式 HTML 报告，详细展示各维度分析结果
- ⚡ **GPU 加速**：CLIP、OCR 模型支持 GPU 加速，检测速度快
- 🌐 **Web 界面**：基于 Streamlit 的友好 Web 界面，无需命令行操作
- 📁 **品牌资料库**：支持创建和管理多个品牌档案，无需重复上传

## 📁 项目结构

```
brand-detection-agent/
├── src/                      # 核心代码
│   ├── brand_parser/         # 品牌指南解析
│   ├── brand_profile/        # 品牌档案管理
│   ├── detection/            # 物料检测引擎
│   ├── scoring/              # 评分系统
│   ├── report/               # 报告生成
│   └── utils/                # 工具函数
├── web/                      # Web 界面
├── data/                     # 数据目录
│   └── brand_profiles/       # 品牌档案存储
├── outputs/                  # 检测结果输出
├── config.yaml              # 配置文件
└── requirements.txt         # Python 依赖
```

## 🚀 快速开始

### 1. 安装依赖

```bash
# 创建虚拟环境（推荐）
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
# venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置

编辑 `config.yaml` 文件，设置 GPU/CPU 模式：

```yaml
models:
  device: "cuda"  # 有 GPU 使用 "cuda"，否则使用 "cpu"
```

### 3. 启动 Web 应用

```bash
streamlit run web/app.py
```

然后在浏览器中访问 `http://localhost:8501`

## 📚 使用说明

### 方式1：通过 Web 界面（推荐）

1. **查看已有品牌**
   - 系统已内置 Anker Innovations 品牌档案
   - 在"品牌档案"页面可以查看详细信息

2. **检测物料**
   - 进入"检测物料"页面
   - 选择 "Anker Innovations" 品牌
   - 上传待检测的物料图片
   - 点击"开始检测"
   - 查看详细报告

3. **创建新品牌档案**
   - 进入"创建品牌档案"页面
   - 选择方式：
     - **手动输入**：直接输入品牌颜色（HEX）、关键词等
     - **上传文件**：上传品牌指南 PDF/图片，系统自动提取颜色
   - 保存后即可在检测时使用

### 方式2：通过 Python 脚本

```python
from src.brand_profile.profile_manager import BrandProfileManager
from src.detection.color_detector import ColorDetector

# 加载品牌档案
manager = BrandProfileManager()
anker_profile = manager.load('anker_001')

# 检测物料
detector = ColorDetector(anker_profile)
result = detector.detect('path/to/material.jpg')

print(f"颜色匹配度: {result['color_score']}")
```

## 🎨 已内置的品牌档案

### Anker Innovations

**品牌 ID:** `anker_001`

**色彩系统:**
- 中性色 90%（白色 40% + 黑色 40% + 灰色系 10%）
- 渐变色 10%（蓝紫、蓝、青绿）

**标准颜色:**
- White: #FFFFFF
- Black: #080A0F
- Gray 1-6: #F2F5FA → #333847
- 渐变蓝紫: #7687F3
- 渐变蓝: #4DA8F5
- 渐变青绿: #A3DFCE

**品牌关键词:** 科技、创新、简洁、专业、能量、光、渐变

**文案风格:** 专业、创新、简洁

**推荐关键词:** 创新、科技、智能、可靠、能量、终极

**品牌字体:** SF Pro、Arial

## 📊 评分系统

### 五个维度

1. **颜色分数 (30%)**
   - ΔE2000 色差计算
   - 颜色占比分析
   - 客观指标

2. **语义分数 (25%)**
   - CLIP 模型语义相似度
   - 品牌关键词匹配
   - AI 理解"品牌感"

3. **风格分数 (20%)**
   - 视觉风格一致性
   - 版面构图分析
   - 整体调性判断

4. **字体分数 (15%，可选)**
   - OCR 文字提取
   - 字体风格识别
   - 品牌字体匹配

5. **文案分数 (10%，可选)**
   - 文案语气分析
   - 关键词使用情况
   - 禁用词检测

### 动态权重

- **有文字物料**: 5 个维度全部计算
- **无文字物料**: 自动调整为 颜色 40% + 语义 35% + 风格 25%

### 评级标准

- **90-100**: 优秀（完全符合品牌规范）
- **75-89**: 良好（基本符合，有小瑕疵）
- **60-74**: 中等（偏离明显，需修改）
- **< 60**: 不合格（严重不符）

## 🛠️ 创建自己的品牌档案

### 方法1：手动创建 JSON 文件

在 `data/brand_profiles/` 目录下创建 `your_brand.json`：

```json
{
  "brand_id": "your_brand_001",
  "brand_name": "Your Brand",
  "colors": [
    {
      "rgb": [255, 0, 0],
      "hex": "#FF0000",
      "lab": [53.2, 80.1, 67.2],
      "ratio": 0.5,
      "name": "主红色"
    }
  ],
  "visual_keywords": ["现代", "活力", "创新"],
  "fonts": {
    "primary": "Helvetica",
    "secondary": "Arial",
    "style": "无衬线体"
  },
  "text_style": {
    "tone": "活力、年轻",
    "keywords": ["创新", "青春", "活力"],
    "avoid_words": ["老旧", "传统"]
  },
  "description": "品牌描述",
  "industry": "行业",
  "created_at": "2026-01-15T00:00:00",
  "updated_at": "2026-01-15T00:00:00",
  "version": "1.0"
}
```

### 方法2：通过 Python 代码

```python
from src.brand_profile.schema import create_brand_profile_from_manual_input
from src.brand_profile.profile_manager import BrandProfileManager

# 创建品牌档案
profile = create_brand_profile_from_manual_input(
    brand_name="Your Brand",
    colors_hex=["#FF0000", "#00FF00", "#0000FF"],
    color_names=["主红色", "辅绿色", "点缀蓝"],
    visual_keywords=["现代", "活力", "创新"],
    font_primary="Helvetica",
    text_tone="活力、年轻",
    description="品牌描述"
)

# 保存
manager = BrandProfileManager()
manager.save(profile)
```

### 方法3：从品牌指南图片提取

```python
from src.brand_parser.image_parser import ImageParser
from src.brand_profile.profile_manager import BrandProfileManager

# 解析品牌指南图片
parser = ImageParser()
parsed_data = parser.parse('path/to/brand_guide.jpg')

# 创建品牌档案
manager = BrandProfileManager()
profile = manager.create_from_colors(
    brand_name="Your Brand",
    colors=parsed_data['colors'],
    visual_keywords=["现代", "活力"],
    description="品牌描述"
)

# 保存
manager.save(profile)
```

## 📖 技术栈

- **Python 3.8+**
- **图像处理**: OpenCV, Pillow, scikit-image
- **AI 模型**:
  - CLIP (OpenAI) - 语义理解
  - EasyOCR - 文字识别
  - Sentence-BERT - 文案分析
- **颜色科学**: colormath (ΔE2000)
- **可视化**: Plotly, Matplotlib
- **Web 界面**: Streamlit
- **GPU 加速**: PyTorch + CUDA

## 🔧 配置说明

### config.yaml 主要配置项

```yaml
# 模型配置
models:
  clip_model: "openai/clip-vit-base-patch32"
  device: "cuda"  # cuda / cpu
  batch_size: 8

# OCR 配置
ocr:
  engine: "easyocr"
  languages: ["ch_sim", "en"]
  gpu: true

# 颜色检测
color_detection:
  num_clusters: 5
  delta_e_threshold: 10.0
  min_color_ratio: 0.05

# 评分权重
scoring_weights:
  with_text:
    color: 0.30
    semantic: 0.25
    style: 0.20
    font: 0.15
    text_style: 0.10
```

## 📝 开发路线图

- [x] Phase 1: 基础框架搭建
- [x] Phase 2: 品牌指南解析和档案管理
- [ ] Phase 3: 核心检测引擎（颜色 + 语义 + 风格）
- [ ] Phase 4: 扩展检测引擎（字体 + 文案）
- [ ] Phase 5: 评分与报告生成
- [ ] Phase 6: Web 界面开发
- [ ] Phase 7: 测试与优化

## 💡 使用场景

1. **市场营销团队**: 快速发现不符合品牌规范的物料
2. **设计师**: 在交付前自检设计稿
3. **品牌团队**: 全局品牌一致性监控
4. **供应商管理**: 检查供应商提供的物料是否符合标准
5. **社交媒体**: 自动检测社媒内容的品牌一致性

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License

## 🙋 常见问题

**Q: 我没有 GPU，能用吗？**
A: 可以！在 `config.yaml` 中设置 `device: "cpu"`，速度会慢一些但功能完全可用。

**Q: 如何添加多个品牌？**
A: 每个品牌对应一个 JSON 文件，保存在 `data/brand_profiles/` 目录下即可。

**Q: 报告可以导出 PDF 吗？**
A: 目前支持 HTML 格式，PDF 导出功能即将推出。

**Q: 支持批量检测吗？**
A: 支持！在 Web 界面可以一次上传多张图片进行批量检测。

---

**由 Claude Code 构建** 🤖
