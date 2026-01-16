# 品牌色彩检测智能体 - 项目索引

> 完整的部署包文件索引和使用指南

---

## 📂 项目结构总览

```
brand-color-detection-deploy/
│
├── 📖 快速开始文档
│   ├── INDEX.md                  ← 【你在这里】项目索引和导航
│   ├── 开始部署.md               ← 【推荐首读】快速部署3步走
│   ├── 部署说明.txt              ← 纯文本快速参考卡片
│   ├── README.md                 ← 项目介绍和功能说明
│   ├── DEPLOYMENT.md             ← 详细部署指南（生产环境）
│   ├── QUICK_START.md            ← 快速开始教程
│   ├── WEB_使用说明.md           ← Web界面使用教程
│   ├── CLIP_功能说明.md          ← CLIP模型功能详解
│   └── 完整功能说明.md           ← 所有功能详细说明
│
├── 🚀 核心应用文件
│   ├── app.py                    ← 【主入口】Streamlit Web应用
│   ├── config.yaml               ← 应用配置文件
│   ├── requirements.txt          ← Python依赖清单
│   ├── create_anker_profile.py   ← 创建品牌配置工具
│   ├── demo_detect.py            ← 命令行检测演示
│   └── list_brands.py            ← 列出品牌配置工具
│
├── 🔧 启动脚本
│   ├── start.sh                  ← Mac/Linux 启动脚本
│   ├── start.bat                 ← Windows 启动脚本
│   ├── start_web.sh             ← Web 启动脚本（Mac/Linux）
│   └── start_web.bat            ← Web 启动脚本（Windows）
│
├── 🐳 容器化部署
│   ├── Dockerfile                ← Docker镜像构建文件
│   ├── docker-compose.yml       ← Docker Compose配置
│   └── .gitignore               ← Git忽略文件配置
│
├── ⚙️ 配置目录
│   └── .streamlit/
│       ├── config.toml                    ← Streamlit默认配置（本地访问）
│       └── config-external.toml.example  ← 外网访问配置示例
│
├── 📦 源代码目录
│   └── src/
│       ├── __init__.py
│       │
│       ├── detection/            ← 检测模块
│       │   ├── __init__.py
│       │   ├── color_detector.py       ← 颜色检测
│       │   ├── text_detector.py        ← 文字检测（OCR）
│       │   ├── layout_detector.py      ← 布局检测
│       │   └── semantic_detector.py    ← 语义检测（CLIP）
│       │
│       ├── brand_parser/         ← 品牌解析模块
│       │   ├── __init__.py
│       │   ├── image_parser.py         ← 图像解析
│       │   └── color_extractor.py      ← 颜色提取
│       │
│       ├── brand_profile/        ← 品牌配置模块
│       │   ├── __init__.py
│       │   ├── profile_manager.py      ← 配置管理器
│       │   └── schema.py               ← 配置模式定义
│       │
│       ├── utils/                ← 工具函数
│       │   ├── __init__.py
│       │   ├── color_utils.py          ← 颜色工具（ΔE计算等）
│       │   ├── image_utils.py          ← 图像处理工具
│       │   └── text_utils.py           ← 文本处理工具
│       │
│       ├── scoring/              ← 评分模块
│       │   └── __init__.py
│       │
│       └── report/               ← 报告生成模块
│           └── __init__.py
│
├── 🎨 Web界面目录
│   └── web/
│       ├── components/           ← UI组件（预留）
│       └── pages/                ← 页面组件（预留）
│
├── 📊 数据目录
│   └── data/
│       └── brand_profiles/       ← 品牌配置JSON文件
│           ├── anker_001.json
│           ├── anker_brand.json
│           ├── anker_complete.json
│           ├── eufy.json
│           └── soundcore.json
│
├── 🤖 模型缓存目录
│   └── models/                   ← AI模型自动下载存储位置（首次运行自动创建）
│
└── 📤 输出目录
    └── outputs/                  ← 检测结果和报告输出（自动创建）
```

---

## 🎯 使用流程导航

### 第一次使用？从这里开始：

1. **📖 阅读部署指南**
   - 首选：`开始部署.md`（简单易懂，3步完成）
   - 详细版：`DEPLOYMENT.md`（生产环境部署）

2. **⚡ 安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

3. **🚀 启动应用**
   - 双击 `start.sh` (Mac/Linux) 或 `start.bat` (Windows)
   - 或运行：`streamlit run app.py`

4. **🌐 访问应用**
   - 浏览器访问：http://localhost:8501

5. **📚 学习使用**
   - 阅读 `WEB_使用说明.md` 了解界面操作
   - 阅读 `完整功能说明.md` 了解所有功能

---

## 📝 核心文件说明

### 1. 主程序入口
**文件**: `app.py`
**说明**: Streamlit Web应用主程序，提供可视化界面进行品牌色彩检测

**启动命令**:
```bash
streamlit run app.py
```

### 2. 依赖配置
**文件**: `requirements.txt`
**说明**: 包含所有必需的Python第三方库

**关键依赖**:
- `streamlit` - Web框架
- `torch` + `transformers` - AI模型
- `easyocr` - OCR文字识别
- `colormath` - 颜色科学计算
- `opencv-python` - 图像处理

**安装命令**:
```bash
pip install -r requirements.txt
```

### 3. 应用配置
**文件**: `config.yaml`
**说明**: 应用运行配置参数

**主要配置项**:
- 品牌配置文件路径
- 检测参数阈值
- 输出目录设置

### 4. Streamlit配置
**文件**: `.streamlit/config.toml`
**说明**: Web服务器配置

**常用设置**:
- 端口号（默认8501）
- 访问权限（本地/外网）
- 主题颜色

---

## 🔌 关键模块说明

### 检测模块 (src/detection/)

| 文件 | 功能 | 核心技术 |
|------|------|----------|
| `color_detector.py` | 颜色检测和匹配 | K-Means聚类、ΔE 2000 |
| `text_detector.py` | 文字识别 | EasyOCR |
| `layout_detector.py` | 布局分析 | OpenCV |
| `semantic_detector.py` | 语义理解 | CLIP模型 |

### 工具模块 (src/utils/)

| 文件 | 功能 |
|------|------|
| `color_utils.py` | 颜色空间转换、ΔE计算、颜色匹配 |
| `image_utils.py` | 图像预处理、尺寸调整 |
| `text_utils.py` | 文本处理、分词、关键词提取 |

---

## 🎨 品牌配置文件

**位置**: `data/brand_profiles/`

**格式**: JSON

**包含内容**:
- 品牌主色和辅助色
- 品牌关键词
- 字体和风格要求
- 视觉元素规范

**现有品牌**:
- Anker（3个版本）
- Eufy
- Soundcore

**创建新品牌配置**:
```bash
python create_anker_profile.py
```

---

## 🚀 启动方式对比

| 方式 | 命令 | 适用场景 |
|------|------|----------|
| **命令行启动** | `streamlit run app.py` | 开发调试 |
| **脚本启动** | 双击 `start.sh/bat` | 日常使用 |
| **后台运行** | `nohup streamlit run app.py &` | Linux服务器 |
| **Docker** | `docker-compose up -d` | 生产部署 |
| **Systemd** | `systemctl start brand-detection` | Linux系统服务 |

---

## 🐛 常见问题索引

| 问题 | 解决方案文档 |
|------|-------------|
| 如何安装？ | `开始部署.md` 第2步 |
| 端口被占用？ | `部署说明.txt` 常见问题 |
| 模型下载失败？ | `DEPLOYMENT.md` 故障排查 |
| 如何外网访问？ | `DEPLOYMENT.md` 外网访问配置 |
| Docker部署？ | `DEPLOYMENT.md` Docker部署 |
| 使用教程？ | `WEB_使用说明.md` |
| 功能说明？ | `完整功能说明.md` |

---

## 📞 快速参考卡片

### ⚡ 最快启动（3命令）
```bash
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

### 🌐 外网访问配置
```bash
cd .streamlit
cp config-external.toml.example config.toml
# 然后重启应用
```

### 🐳 Docker一键启动
```bash
docker-compose up -d
```

### 🔍 查看日志
```bash
# Docker
docker logs -f brand-detection

# 后台运行
tail -f app.log
```

### 🛑 停止应用
```bash
# 前台运行：Ctrl + C

# 后台运行
kill $(lsof -ti:8501)

# Docker
docker stop brand-detection
```

---

## 📚 文档阅读顺序建议

### 🌟 快速用户（10分钟上手）
1. `开始部署.md` - 安装和启动
2. `WEB_使用说明.md` - 界面操作

### 🔧 运维人员（生产部署）
1. `DEPLOYMENT.md` - 详细部署指南
2. `开始部署.md` - 快速参考
3. `部署说明.txt` - 问题速查

### 👨‍💻 开发人员（代码理解）
1. `README.md` - 项目概览
2. `完整功能说明.md` - 功能架构
3. `CLIP_功能说明.md` - AI模型说明
4. 本文档 `INDEX.md` - 代码结构

### 🎓 学习者（全面了解）
1. `README.md`
2. `QUICK_START.md`
3. `完整功能说明.md`
4. `CLIP_功能说明.md`
5. `DEPLOYMENT.md`

---

## 🎉 开始使用

**推荐路径**:

1. 阅读 `开始部署.md`
2. 运行 `pip install -r requirements.txt`
3. 执行 `streamlit run app.py`
4. 浏览器访问 http://localhost:8501
5. 查看 `WEB_使用说明.md` 学习使用

**祝你使用愉快！** 🎨🚀

---

**版本**: 2.1
**更新日期**: 2026-01-16
**开发工具**: Claude Code
