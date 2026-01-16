# 🎨 品牌色彩检测智能体

> 基于 AI 的品牌视觉规范检测工具，自动分析图片是否符合品牌色彩标准

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://你的应用地址.streamlit.app)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

---

## ✨ 功能特点

### 🎯 核心检测能力

- **🎨 颜色检测** - 精确识别图片主色调和辅助色，使用 K-Means 聚类 + ΔE 2000 色差计算
- **📝 文字识别** - 基于 EasyOCR 的中英文 OCR，检测品牌文字是否规范
- **🤖 AI 语义分析** - 使用 CLIP 模型理解图片内容和品牌契合度
- **📊 智能评分** - 综合颜色、文字、布局多维度评分，生成详细报告

### 💎 产品优势

- ✅ **开箱即用** - 预置 Anker、Eufy、Soundcore 等品牌配置
- ✅ **可视化界面** - 简洁美观的 iOS 风格 Web 界面
- ✅ **科学准确** - ΔE 2000 色差标准，Lab 色彩空间计算
- ✅ **报告详实** - 可视化颜色分布、匹配度分析、改进建议

---

## 🚀 快速开始

### 在线体验（推荐）

访问在线 Demo：**[https://你的应用地址.streamlit.app](https://你的应用地址.streamlit.app)**

### 本地运行

```bash
# 1. 克隆仓库
git clone https://github.com/你的用户名/brand-color-detection.git
cd brand-color-detection

# 2. 安装依赖
pip install -r requirements.txt

# 3. 启动应用
streamlit run app.py
```

访问 `http://localhost:8501` 即可使用

---

## 📸 功能演示

### 上传图片检测

<img src="https://via.placeholder.com/800x400/667eea/ffffff?text=上传图片界面" alt="上传界面" width="600">

### 检测结果展示

<img src="https://via.placeholder.com/800x400/764ba2/ffffff?text=检测结果展示" alt="检测结果" width="600">

### 详细分析报告

<img src="https://via.placeholder.com/800x400/f093fb/ffffff?text=分析报告" alt="分析报告" width="600">

---

## 🛠️ 技术架构

### 核心技术栈

| 技术 | 用途 | 版本 |
|------|------|------|
| **Streamlit** | Web 框架 | 1.28+ |
| **PyTorch** + **Transformers** | AI 模型基础 | 2.1+ / 4.35+ |
| **CLIP** | 图像语义理解 | openai/clip-vit-base-patch32 |
| **EasyOCR** | 文字识别 | 1.7+ |
| **ColorMath** | 颜色科学计算 | 3.0+ |
| **OpenCV** | 图像处理 | 4.8+ |
| **scikit-learn** | K-Means 聚类 | 1.3+ |

### 项目结构

```
brand-color-detection/
├── app.py                      # 🚀 Streamlit 主应用
├── requirements.txt            # 📦 依赖清单
├── config.yaml                # ⚙️ 配置文件
├── src/                       # 📁 源代码
│   ├── detection/             #   - 检测模块（颜色/文字/语义）
│   ├── brand_parser/          #   - 品牌解析
│   ├── brand_profile/         #   - 品牌配置管理
│   └── utils/                 #   - 工具函数
├── data/brand_profiles/       # 🏷️ 品牌配置 JSON
└── .streamlit/                # ⚙️ Streamlit 配置
```

---

## 📖 使用说明

### 1. 选择品牌

在下拉菜单中选择要检测的品牌（如 Anker）

### 2. 上传图片

支持 JPG、PNG、JPEG 格式，建议分辨率不超过 2000x2000

### 3. 查看结果

- **颜色分析**：主色调提取、品牌色匹配度
- **文字检测**：识别的文字内容、品牌关键词匹配
- **语义分析**：图片内容理解、品牌契合度
- **综合评分**：0-100 分评分 + 改进建议

### 4. 导出报告

点击"导出报告"按钮，下载 PDF/Excel 格式报告

---

## 🎯 支持的品牌

当前预置品牌配置：

- ✅ **Anker** - 科技感、可靠、创新
- ✅ **Eufy** - 智能家居、简约、舒适
- ✅ **Soundcore** - 音乐、活力、年轻

### 自定义品牌

可以通过 JSON 配置文件添加新品牌：

```json
{
  "brand_name": "YourBrand",
  "primary_colors": ["#FF6B6B"],
  "secondary_colors": ["#4ECDC4", "#FFE66D"],
  "keywords": ["创新", "科技", "未来"],
  "description": "品牌描述..."
}
```

---

## 🌐 部署指南

### Streamlit Cloud（推荐，免费）

详见 `STREAMLIT_CLOUD_部署指南.md`

### Docker

```bash
docker build -t brand-detection .
docker run -p 8501:8501 brand-detection
```

### 云服务器

查看 `DEPLOYMENT.md` 了解详细部署步骤

---

## 📊 检测算法说明

### 颜色检测

1. **颜色提取**：K-Means 聚类提取主要颜色
2. **色差计算**：使用 ΔE 2000 标准（CIE Lab 色彩空间）
3. **匹配判定**：
   - ΔE < 10：完全匹配 ✅
   - 10 ≤ ΔE < 20：接近匹配 ⚠️
   - ΔE ≥ 20：不匹配 ❌

### 文字检测

1. **OCR 识别**：EasyOCR 中英文识别
2. **关键词提取**：jieba 分词 + TF-IDF
3. **品牌匹配**：关键词与品牌词库对比

### 语义分析

1. **CLIP 编码**：图像 + 文本双塔编码
2. **相似度计算**：余弦相似度
3. **场景识别**：预定义场景模板匹配

---

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

### 开发环境设置

```bash
# 克隆仓库
git clone https://github.com/你的用户名/brand-color-detection.git

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装开发依赖
pip install -r requirements.txt
```

### 提交规范

- 功能添加：`feat: 添加XXX功能`
- 问题修复：`fix: 修复XXX问题`
- 文档更新：`docs: 更新XXX文档`

---

## 📝 文档索引

- 📚 **[项目索引](INDEX.md)** - 完整项目结构和文件说明
- 🚀 **[快速开始](QUICK_START.md)** - 5分钟上手教程
- 🌐 **[Streamlit Cloud 部署](STREAMLIT_CLOUD_部署指南.md)** - 免费云端部署
- 🔧 **[详细部署指南](DEPLOYMENT.md)** - 服务器部署完整方案
- 💡 **[Web 使用说明](WEB_使用说明.md)** - Web 界面操作指南
- 📖 **[完整功能说明](完整功能说明.md)** - 所有功能详细介绍
- 🤖 **[CLIP 功能说明](CLIP_功能说明.md)** - AI 模型技术细节

---

## ❓ 常见问题

### 模型下载失败？

首次运行会自动下载 CLIP 和 EasyOCR 模型（约 700MB），请确保网络畅通。

### 检测速度慢？

- 推荐使用 GPU 加速（需 NVIDIA 显卡）
- 或压缩图片到 1000x1000 以下

### 如何添加新品牌？

参考 `data/brand_profiles/` 中的 JSON 文件格式创建新配置。

---

## 📄 开源协议

本项目采用 [MIT License](LICENSE) 开源协议

---

## 🙏 致谢

- **OpenAI CLIP** - 强大的视觉语言模型
- **EasyOCR** - 简单易用的 OCR 库
- **Streamlit** - 优秀的 Python Web 框架
- **ColorMath** - 专业的颜色科学计算库

---

## 📞 联系方式

- **Issues**: [GitHub Issues](https://github.com/你的用户名/brand-color-detection/issues)
- **Email**: your.email@example.com
- **Website**: https://yourwebsite.com

---

## ⭐ Star History

如果这个项目对你有帮助，欢迎 Star ⭐

[![Star History Chart](https://api.star-history.com/svg?repos=你的用户名/brand-color-detection&type=Date)](https://star-history.com/#你的用户名/brand-color-detection&Date)

---

**开发工具**: Claude Code
**版本**: 2.1
**最后更新**: 2026-01-16

---

<div align="center">
  <sub>Built with ❤️ by Claude Code</sub>
</div>
