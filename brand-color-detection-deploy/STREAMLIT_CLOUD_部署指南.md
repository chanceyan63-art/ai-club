# 🚀 Streamlit Cloud 部署指南

> 免费部署品牌色彩检测应用，5分钟上线！

---

## ⭐ 为什么选择 Streamlit Cloud？

- ✅ **完全免费**：个人项目永久免费
- ✅ **功能完整**：支持所有 AI 功能（CLIP、OCR）
- ✅ **自动部署**：连接 GitHub 后自动更新
- ✅ **无需服务器**：不需要自己配置服务器
- ✅ **快速上线**：5分钟即可完成部署

---

## 📋 部署前准备

### 1. 注册账号

需要准备以下账号：

- **GitHub 账号**：[https://github.com](https://github.com) （免费注册）
- **Streamlit Cloud 账号**：[https://streamlit.io/cloud](https://streamlit.io/cloud) （使用 GitHub 登录）

### 2. 检查文件

确保你的项目包含以下文件：

```
brand-color-detection-deploy/
├── app.py                    ✅ 主应用（必需）
├── requirements.txt          ✅ 依赖清单（必需）
├── config.yaml              ✅ 配置文件
├── .streamlit/config.toml   ✅ Streamlit配置
├── src/                      ✅ 源代码
├── data/brand_profiles/     ✅ 品牌配置
└── README.md                ✅ 项目说明
```

---

## 🎯 部署步骤（5分钟）

### 步骤 1：上传代码到 GitHub

#### 方式 A：使用 GitHub 网页（推荐新手）

1. **登录 GitHub**：[https://github.com](https://github.com)

2. **创建新仓库**：
   - 点击右上角 `+` → `New repository`
   - 仓库名：`brand-color-detection`
   - 设置为 `Public`（公开）
   - ✅ 勾选 `Add a README file`
   - 点击 `Create repository`

3. **上传文件**：
   - 点击 `Add file` → `Upload files`
   - 将 `brand-color-detection-deploy` 文件夹内的**所有文件**拖拽上传
   - 注意：上传文件夹内容，不要上传文件夹本身
   - 输入提交信息：`Initial commit`
   - 点击 `Commit changes`

#### 方式 B：使用 Git 命令行（推荐开发者）

```bash
# 1. 进入项目目录
cd brand-color-detection-deploy

# 2. 初始化 Git 仓库
git init

# 3. 添加所有文件
git add .

# 4. 提交到本地仓库
git commit -m "Initial commit: 品牌色彩检测应用"

# 5. 连接到 GitHub 远程仓库（替换成你的用户名）
git remote add origin https://github.com/你的用户名/brand-color-detection.git

# 6. 推送到 GitHub
git branch -M main
git push -u origin main
```

---

### 步骤 2：部署到 Streamlit Cloud

1. **登录 Streamlit Cloud**：
   - 访问：[https://streamlit.io/cloud](https://streamlit.io/cloud)
   - 点击 `Sign in with GitHub`
   - 授权 Streamlit 访问你的 GitHub

2. **创建新应用**：
   - 点击 `New app`
   - 或访问：[https://share.streamlit.io/deploy](https://share.streamlit.io/deploy)

3. **配置部署**：
   ```
   Repository: 你的用户名/brand-color-detection
   Branch: main
   Main file path: app.py
   ```

4. **高级设置（可选）**：
   - Python version: 3.10
   - 可以设置自定义域名

5. **点击 Deploy！**
   - 首次部署需要 5-10 分钟（下载模型）
   - 可以实时查看部署日志

---

### 步骤 3：等待部署完成

部署过程中会看到：

```
🔄 Installing dependencies...
   ↓ numpy, pandas, torch, transformers...
   ↓ easyocr, colormath, jieba...
   ✓ All dependencies installed

🔄 Downloading AI models...
   ↓ CLIP model (~600MB)
   ↓ EasyOCR models (~100MB)
   ✓ Models cached

🚀 App is live!
```

---

## 🎉 部署成功！

部署完成后，你会得到：

- **应用地址**：`https://你的应用名-xxxx.streamlit.app`
- **公开访问**：任何人都可以通过这个链接访问
- **自动更新**：推送到 GitHub 后自动重新部署

---

## 🔧 部署后配置

### 1. 自定义域名（可选）

在 Streamlit Cloud 应用设置中：
- Settings → Custom Domain
- 输入你的域名：`brand-detector.yourdomain.com`
- 按照提示配置 DNS

### 2. 设置密码保护（可选）

在项目中添加 `.streamlit/secrets.toml`：

```toml
# .streamlit/secrets.toml
password = "你的密码"
```

然后在 `app.py` 开头添加：

```python
import streamlit as st

def check_password():
    """密码验证"""
    def password_entered():
        if st.session_state["password"] == st.secrets["password"]:
            st.session_state["password_correct"] = True
            del st.session_state["password"]
        else:
            st.session_state["password_correct"] = False

    if "password_correct" not in st.session_state:
        st.text_input("密码", type="password", on_change=password_entered, key="password")
        return False
    elif not st.session_state["password_correct"]:
        st.text_input("密码", type="password", on_change=password_entered, key="password")
        st.error("密码错误")
        return False
    else:
        return True

if not check_password():
    st.stop()

# 你的应用代码继续...
```

### 3. 环境变量设置

在 Streamlit Cloud 后台：
- App settings → Secrets
- 添加需要的环境变量

---

## 🐛 常见问题

### 1. 部署失败：ModuleNotFoundError

**原因**：依赖包未正确安装

**解决**：
- 检查 `requirements.txt` 是否在仓库根目录
- 确保所有依赖包都列出了

### 2. 部署超时

**原因**：首次下载模型时间较长

**解决**：
- 等待 10-15 分钟
- 查看日志确认是否在下载模型

### 3. 内存不足错误

**原因**：免费版内存限制（1GB）

**解决**：
- 优化代码减少内存占用
- 或升级到 Streamlit Cloud 付费版

### 4. 应用休眠

**原因**：免费应用 7 天无访问会休眠

**解决**：
- 访问应用会自动唤醒
- 或设置定时访问（如使用 UptimeRobot）

### 5. GPU 不可用

**说明**：Streamlit Cloud 免费版不提供 GPU

**影响**：
- 检测速度较慢（CPU 运行）
- 功能完全正常

---

## 📊 性能优化建议

### 1. 启用缓存

代码中已使用 `@st.cache_resource` 缓存模型：

```python
@st.cache_resource
def load_clip_model():
    return CLIPModel.from_pretrained("openai/clip-vit-base-patch32")
```

### 2. 限制上传大小

在 `.streamlit/config.toml`：

```toml
[server]
maxUploadSize = 50  # MB
```

### 3. 图像预处理

上传前自动压缩大图片：

```python
if image.size[0] > 2000 or image.size[1] > 2000:
    image.thumbnail((2000, 2000))
```

---

## 🔄 更新应用

### 方式 1：GitHub 网页

1. 在 GitHub 仓库中编辑文件
2. Commit changes
3. Streamlit Cloud 自动重新部署

### 方式 2：Git 命令

```bash
# 1. 修改代码
# 2. 提交更改
git add .
git commit -m "更新说明"
git push

# 3. Streamlit Cloud 自动部署
```

---

## 📈 监控和管理

### 查看访问统计

在 Streamlit Cloud 后台：
- Analytics → 查看访问量、用户数等

### 查看日志

- Manage app → Logs
- 实时查看应用运行日志
- 调试错误

### 重启应用

- Manage app → Reboot
- 强制重启应用

---

## 💰 费用说明

### 免费版限制

- ✅ 无限制的公开应用
- ✅ 1GB 内存
- ✅ 1 CPU 核心
- ❌ 无 GPU
- ❌ 不支持私有应用

### 付费版优势（$20/月起）

- ✅ 更多内存和 CPU
- ✅ 私有应用
- ✅ 优先支持
- ✅ 自定义域名（更多）

**推荐**：免费版足够个人使用！

---

## 🎓 学习资源

- **Streamlit 文档**：[https://docs.streamlit.io](https://docs.streamlit.io)
- **Streamlit Cloud 文档**：[https://docs.streamlit.io/streamlit-community-cloud](https://docs.streamlit.io/streamlit-community-cloud)
- **Streamlit 社区**：[https://discuss.streamlit.io](https://discuss.streamlit.io)

---

## 📞 需要帮助？

### 部署问题

1. 查看 Streamlit Cloud 后台的 Logs
2. 检查 GitHub 仓库文件是否完整
3. 参考本文档的"常见问题"部分

### 应用问题

查看项目其他文档：
- `WEB_使用说明.md` - 使用教程
- `完整功能说明.md` - 功能说明
- `INDEX.md` - 项目索引

---

## ✅ 部署检查清单

部署前确认：

- [ ] GitHub 账号已注册
- [ ] Streamlit Cloud 账号已注册（使用 GitHub 登录）
- [ ] 代码已上传到 GitHub
- [ ] `requirements.txt` 在仓库根目录
- [ ] `app.py` 在仓库根目录
- [ ] 所有源代码和数据文件都已上传

部署后确认：

- [ ] 应用可以正常访问
- [ ] 可以上传图片
- [ ] 颜色检测功能正常
- [ ] OCR 文字识别正常
- [ ] 报告可以正常生成

---

## 🎉 完成！

恭喜！你的品牌色彩检测应用已经成功部署到云端！

**下一步**：
1. 分享应用链接给团队
2. 收集反馈并改进
3. 查看 `WEB_使用说明.md` 了解如何使用

---

**版本**: 2.1
**更新日期**: 2026-01-16
**开发工具**: Claude Code
