# DBC 文件解析工具

用于解析和查看 CAN 总线数据库文件（DBC）的工具。

## 🌟 版本说明

本项目提供三种使用方式：

1. **🌐 Web 版本** (`app.py`) - 在线使用，无需安装，推荐！
2. **🖥️ GUI 版本** (`parse_dbc_gui.py`) - 桌面图形界面
3. **⌨️ 命令行版本** (`parse_dbc.py`) - 终端命令行工具

### 🚀 快速开始 - Web 版本（推荐）

**在线使用（无需安装）：**
- 部署到 [Streamlit Cloud](https://streamlit.io/cloud) 后获得公开链接
- 任何人都可以通过链接在浏览器中使用
- 详细部署说明请查看 [DEPLOY.md](DEPLOY.md)

**本地运行：**
```bash
pip install -r requirements_web.txt
streamlit run app.py
```

### 🖥️ GUI 版本

```bash
pip install -r requirements.txt
python parse_dbc_gui.py
```

### ⌨️ 命令行版本

```bash
pip install -r requirements.txt
python parse_dbc.py
```

## 安装依赖

首先确保已安装 Anaconda 或 Python 3.7+，然后安装依赖：

```bash
pip install -r requirements.txt
```

或者直接安装：

```bash
pip install cantools
```

## 使用方法

### 基本使用

直接运行脚本，会显示 DBC 文件的基本信息、节点列表和消息摘要：

```bash
python parse_dbc.py
```

### 查看所有信号

显示所有信号的详细信息：

```bash
python parse_dbc.py --all-signals
```

### 查看特定消息

通过消息 ID 查看：

```bash
python parse_dbc.py --message-id 0x101
# 或使用十进制
python parse_dbc.py --message-id 257
```

通过消息名称查看：

```bash
python parse_dbc.py --message-name VCU_101
```

### 导出为 JSON

将 DBC 文件内容导出为 JSON 格式：

```bash
python parse_dbc.py --export-json output.json
```

如果不指定文件名，默认会使用 DBC 文件名（扩展名为 .json）。

### 查看帮助

```bash
python parse_dbc.py --help
```

## ✨ 功能特性

### 核心功能
- ✅ 自动解析 DBC 文件
- ✅ **自动检测并修复常见错误**（信号超出消息范围等）
- ✅ 显示 DBC 文件基本信息（版本、节点数、消息数、信号数）
- ✅ 列出所有节点
- ✅ 显示消息摘要（ID、名称、长度、发送节点、信号数）
- ✅ 查看消息详细信息（包含所有信号的定义）
- ✅ 查看所有信号的详细信息
- ✅ 导出为 JSON 格式

### 错误修复
- 🔧 自动检测信号超出消息范围的错误
- 🔧 自动修复消息长度定义错误
- 🔧 支持宽松模式加载（允许部分错误）

## 📁 文件说明

- `app.py` - **Web 版本**（Streamlit，推荐用于在线部署）
- `parse_dbc_gui.py` - **GUI 版本**（桌面应用，tkinter）
- `parse_dbc.py` - **命令行版本**（终端工具）
- `fix_dbc.py` - DBC 文件修复工具（独立使用）
- `requirements.txt` - GUI/命令行版本依赖
- `requirements_web.txt` - Web 版本依赖
- `DEPLOY.md` - 部署指南（Web 版本）
- `README_WEB.md` - Web 版本详细说明

## 📖 使用示例

### Web 版本
1. 部署到 Streamlit Cloud（见 [DEPLOY.md](DEPLOY.md)）
2. 打开链接，上传 DBC 文件
3. 自动解析并显示所有信息
4. 如果文件有错误，会自动修复

### GUI 版本
1. 运行 `python parse_dbc_gui.py`
2. 点击"打开 DBC 文件"选择文件
3. 如果文件有错误，会提示是否自动修复
4. 在不同标签页查看详细信息

### 命令行版本
```bash
# 基本查看
python parse_dbc.py

# 查看所有信号
python parse_dbc.py --all-signals

# 查看特定消息
python parse_dbc.py --message-id 0x101

# 导出 JSON
python parse_dbc.py --export-json output.json
```

## 🔧 修复 DBC 文件错误

如果 DBC 文件包含错误（如信号超出消息范围），工具会自动：

1. **检测错误** - 识别问题消息和信号
2. **提示修复** - 询问是否自动修复
3. **自动修复** - 调整消息长度以容纳所有信号
4. **生成修复文件** - 保存为 `原文件名_fixed.dbc`

也可以手动使用修复工具：
```bash
python fix_dbc.py your_file.dbc
```

## 📊 输出说明

- **基本信息**: 文件版本、节点数量、消息数量、信号总数
- **节点列表**: 所有 CAN 节点名称
- **消息摘要**: 每条消息的 ID、名称、长度、发送节点和信号数量
- **消息详情**: 包含消息的所有信号定义，包括起始位、长度、单位、范围等
- **信号信息**: 每个信号的完整定义信息

## 🌐 在线部署

想要部署到 GitHub 并通过链接访问？查看 [DEPLOY.md](DEPLOY.md) 获取详细步骤。

推荐使用 **Streamlit Cloud**，完全免费，一键部署！

