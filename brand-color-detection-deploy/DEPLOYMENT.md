# 品牌色彩检测智能体 - 部署指南

## 📦 系统要求

### 硬件要求
- **CPU**: 2核以上
- **内存**: 4GB 以上（推荐 8GB）
- **存储**: 5GB 以上可用空间（用于模型缓存）
- **GPU**: 可选（有 GPU 会显著提升速度）

### 软件要求
- **操作系统**: Windows 10+, macOS 10.14+, Ubuntu 18.04+
- **Python**: 3.9 - 3.11（推荐 3.10）
- **网络**: 首次运行需要下载模型（约 700MB）

---

## 🚀 快速部署（3分钟启动）

### 1. 解压部署包
```bash
# 解压到目标目录
unzip brand-color-detection.zip
cd brand-color-detection
```

### 2. 创建 Python 虚拟环境（推荐）
```bash
# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
# macOS/Linux:
source venv/bin/activate

# Windows:
venv\Scripts\activate
```

### 3. 安装依赖
```bash
pip install -r requirements.txt
```

**注意**: 首次安装可能需要 5-10 分钟，请耐心等待。

### 4. 启动应用
```bash
streamlit run app.py
```

应用将自动在浏览器中打开，默认地址：**http://localhost:8501**

---

## 🔧 高级部署选项

### 选项 1: 后台运行（Linux/macOS）
```bash
# 使用 nohup 后台运行
nohup streamlit run app.py --server.port 8501 --server.headless true > app.log 2>&1 &

# 查看日志
tail -f app.log

# 停止应用
ps aux | grep streamlit | grep -v grep | awk '{print $2}' | xargs kill
```

### 选项 2: 使用 systemd 服务（Linux）
创建 `/etc/systemd/system/brand-detection.service`:

```ini
[Unit]
Description=Brand Color Detection Service
After=network.target

[Service]
Type=simple
User=your_username
WorkingDirectory=/path/to/brand-color-detection
Environment="PATH=/path/to/venv/bin"
ExecStart=/path/to/venv/bin/streamlit run app.py --server.port 8501 --server.headless true
Restart=always

[Install]
WantedBy=multi-user.target
```

启动服务:
```bash
sudo systemctl daemon-reload
sudo systemctl start brand-detection
sudo systemctl enable brand-detection  # 开机自启
sudo systemctl status brand-detection
```

### 选项 3: Docker 部署（推荐生产环境）
```bash
# 构建镜像
docker build -t brand-detection:latest .

# 运行容器
docker run -d \
  --name brand-detection \
  -p 8501:8501 \
  -v $(pwd)/data:/app/data \
  brand-detection:latest

# 查看日志
docker logs -f brand-detection

# 停止容器
docker stop brand-detection
```

---

## 🌐 外网访问配置

### 修改配置文件
创建 `.streamlit/config.toml`:

```toml
[server]
port = 8501
headless = true
enableCORS = false
enableXsrfProtection = false

[browser]
gatherUsageStats = false
serverAddress = "0.0.0.0"
```

### 防火墙设置
```bash
# Ubuntu/CentOS
sudo ufw allow 8501/tcp
# 或
sudo firewall-cmd --permanent --add-port=8501/tcp
sudo firewall-cmd --reload
```

### Nginx 反向代理（推荐）
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8501;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

---

## 📊 性能优化

### 1. 使用 GPU 加速
如果服务器有 NVIDIA GPU：
```bash
# 安装 CUDA 版本的 PyTorch
pip uninstall torch torchvision
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

### 2. 模型预加载
首次启动时会自动下载以下模型：
- **CLIP**: openai/clip-vit-base-patch32 (~600MB)
- **EasyOCR**: 中英文模型 (~100MB)

缓存位置：
- CLIP: `~/.cache/huggingface/transformers/`
- EasyOCR: `~/.EasyOCR/`

可以提前下载并拷贝到服务器以节省时间。

### 3. 资源限制（Docker）
```bash
docker run -d \
  --name brand-detection \
  --memory="4g" \
  --cpus="2.0" \
  -p 8501:8501 \
  brand-detection:latest
```

---

## 🔐 安全建议

### 1. 启用身份验证
修改 `.streamlit/config.toml`:
```toml
[server]
enableCORS = true
enableXsrfProtection = true
```

### 2. 使用 HTTPS（生产环境必须）
通过 Nginx + Let's Encrypt 配置 SSL：
```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

### 3. 限制访问 IP（可选）
在 Nginx 配置中添加：
```nginx
location / {
    allow 192.168.1.0/24;  # 允许内网
    deny all;               # 拒绝其他
    proxy_pass http://localhost:8501;
}
```

---

## 🐛 故障排查

### 问题 1: 端口 8501 已被占用
```bash
# 查找占用进程
lsof -ti:8501

# 杀掉进程
kill -9 $(lsof -ti:8501)

# 或使用其他端口
streamlit run app.py --server.port 8502
```

### 问题 2: 模型下载失败（SSL 证书错误）
已在代码中处理，如仍有问题：
```bash
export CURL_CA_BUNDLE=""
export REQUESTS_CA_BUNDLE=""
```

### 问题 3: 内存不足
```bash
# 限制 Streamlit 进程数
streamlit run app.py --server.maxUploadSize=50
```

### 问题 4: GPU 不可用
检查 CUDA 是否正确安装：
```python
import torch
print(torch.cuda.is_available())  # 应该返回 True
```

---

## 📝 更新部署

### 更新代码
```bash
# 停止应用
kill $(lsof -ti:8501)

# 拉取最新代码
git pull  # 如果使用 git

# 更新依赖
pip install -r requirements.txt --upgrade

# 重启应用
streamlit run app.py
```

---

## 💡 生产环境检查清单

- [ ] Python 虚拟环境已创建
- [ ] 所有依赖已正确安装
- [ ] 模型已提前下载并缓存
- [ ] 防火墙规则已配置
- [ ] Nginx 反向代理已配置
- [ ] HTTPS 证书已安装
- [ ] 日志记录已启用
- [ ] 自动重启机制已配置（systemd/supervisor）
- [ ] 资源监控已部署（可选）
- [ ] 备份策略已制定

---

## 📞 技术支持

- **文档**: 查看 README.md 和 完整功能说明.md
- **快速开始**: 查看 QUICK_START.md
- **Web 使用**: 查看 WEB_使用说明.md

---

**版本**: 2.1  
**最后更新**: 2026-01-16  
**开发工具**: Claude Code
