# DBC 文件解析工具 - Web 版本

基于 Streamlit 的 Web 应用，可以在浏览器中直接使用，无需安装任何软件。

## 🌐 在线使用

### 方式 1: Streamlit Cloud（推荐）

1. Fork 这个仓库到你的 GitHub
2. 访问 [Streamlit Cloud](https://streamlit.io/cloud)
3. 连接你的 GitHub 仓库
4. 选择 `app.py` 作为主文件
5. 部署后即可通过链接访问

### 方式 2: 本地运行

```bash
# 安装依赖
pip install -r requirements_web.txt

# 运行应用
streamlit run app.py
```

应用会在浏览器中自动打开，通常是 `http://localhost:8501`

## 📦 部署到 GitHub Pages

由于 Streamlit 应用需要服务器运行，GitHub Pages 无法直接托管。推荐使用：

1. **Streamlit Cloud**（免费，最简单）
2. **Heroku**（免费套餐已取消）
3. **Railway**（有免费额度）
4. **Render**（有免费套餐）

## 🚀 快速开始

### Streamlit Cloud 部署步骤

1. **Fork 仓库**
   ```bash
   # 在 GitHub 上 Fork 这个仓库
   ```

2. **访问 Streamlit Cloud**
   - 访问 https://share.streamlit.io/
   - 使用 GitHub 账号登录

3. **部署应用**
   - 点击 "New app"
   - 选择你的仓库
   - Main file path: `app.py`
   - 点击 "Deploy"

4. **完成**
   - 等待部署完成
   - 获得一个公开链接，如：`https://your-app.streamlit.app`

## 📝 功能特性

- ✅ 在线解析 DBC 文件
- ✅ 自动检测并修复常见错误
- ✅ 查看节点、消息、信号详细信息
- ✅ 导出为 JSON 格式
- ✅ 响应式设计，支持移动设备
- ✅ 无需安装，直接在浏览器使用

## 🔧 本地开发

```bash
# 克隆仓库
git clone <your-repo-url>
cd <repo-name>

# 创建虚拟环境（推荐）
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements_web.txt

# 运行应用
streamlit run app.py
```

## 📄 文件说明

- `app.py` - Streamlit Web 应用主文件
- `requirements_web.txt` - Web 版本依赖
- `parse_dbc_gui.py` - 桌面 GUI 版本
- `parse_dbc.py` - 命令行版本
- `fix_dbc.py` - DBC 文件修复工具

## 🌟 使用示例

1. 打开应用链接
2. 在左侧上传 DBC 文件
3. 系统自动解析并显示信息
4. 如果文件有错误，会自动修复
5. 可以在不同标签页查看详细信息
6. 可以导出为 JSON 格式

## 📞 问题反馈

如果遇到问题，请提交 Issue 或 Pull Request。

