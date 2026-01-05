# 部署指南

## 🚀 部署到 Streamlit Cloud（推荐，最简单）

### 步骤 1: 准备 GitHub 仓库

1. 将所有文件推送到 GitHub 仓库
2. 确保包含以下文件：
   - `app.py` - Web 应用主文件
   - `requirements_web.txt` - 依赖文件
   - `.streamlit/config.toml` - Streamlit 配置（可选）

### 步骤 2: 部署到 Streamlit Cloud

1. **访问 Streamlit Cloud**
   - 打开 https://share.streamlit.io/
   - 使用 GitHub 账号登录

2. **创建新应用**
   - 点击右上角 "New app"
   - 选择你的 GitHub 账号和仓库
   - Main file path: 输入 `app.py`
   - App URL: 可以自定义（可选）

3. **部署**
   - 点击 "Deploy" 按钮
   - 等待部署完成（通常 1-2 分钟）

4. **完成**
   - 部署完成后会获得一个公开链接
   - 例如：`https://your-app-name.streamlit.app`
   - 可以分享这个链接给任何人使用

### 步骤 3: 更新应用

每次你推送代码到 GitHub，Streamlit Cloud 会自动重新部署。

## 📱 其他部署方式

### Railway

1. 访问 https://railway.app
2. 使用 GitHub 登录
3. 创建新项目，选择 GitHub 仓库
4. 添加环境变量（如果需要）
5. 部署

### Render

1. 访问 https://render.com
2. 创建新的 Web Service
3. 连接 GitHub 仓库
4. 设置：
   - Build Command: `pip install -r requirements_web.txt`
   - Start Command: `streamlit run app.py --server.port=$PORT --server.address=0.0.0.0`
5. 部署

## 🔗 获取公开链接

部署完成后，你会得到一个公开链接，例如：
- Streamlit Cloud: `https://your-app.streamlit.app`
- Railway: `https://your-app.railway.app`
- Render: `https://your-app.onrender.com`

任何人都可以通过这个链接访问你的应用，无需安装任何软件！

## ✅ 部署检查清单

- [ ] 所有文件已推送到 GitHub
- [ ] `requirements_web.txt` 包含所有依赖
- [ ] `app.py` 是主应用文件
- [ ] 测试本地运行：`streamlit run app.py`
- [ ] 部署到云平台
- [ ] 测试在线应用功能
- [ ] 分享链接给用户

## 🐛 常见问题

### 问题 1: 部署失败

**解决方案：**
- 检查 `requirements_web.txt` 是否正确
- 查看部署日志中的错误信息
- 确保 Python 版本兼容（通常需要 3.8+）

### 问题 2: 应用无法加载

**解决方案：**
- 检查 `app.py` 文件路径是否正确
- 查看 Streamlit Cloud 的日志
- 确保所有依赖都已安装

### 问题 3: 文件上传失败

**解决方案：**
- 检查文件大小限制（Streamlit 默认 200MB）
- 确保文件格式正确（.dbc）

## 📞 需要帮助？

如果遇到问题，请：
1. 查看 Streamlit Cloud 的日志
2. 检查 GitHub Issues
3. 提交新的 Issue 描述问题

