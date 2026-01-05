# 🚀 快速部署指南（3 步完成）

## 最简单的方法：使用 GitHub Desktop

### 第 1 步：安装 GitHub Desktop
1. 下载：https://desktop.github.com/
2. 安装并登录你的 GitHub 账号

### 第 2 步：发布到 GitHub
1. 打开 GitHub Desktop
2. 点击 "File" -> "Add Local Repository"
3. 选择这个文件夹：`D:\Users\Administrator\Desktop\debug`
4. 点击 "Publish repository" 按钮
5. 输入仓库名称：`dbc-parser`（或你喜欢的名字）
6. 选择 Public（公开）或 Private（私有）
7. 点击 "Publish Repository"

### 第 3 步：部署到 Streamlit Cloud
1. 访问：https://share.streamlit.io/
2. 点击 "Sign in with GitHub" 登录
3. 点击 "New app"
4. 选择你刚创建的仓库
5. Main file path 输入：`app.py`
6. 点击 "Deploy"
7. 等待 1-2 分钟，完成！

**完成！** 你会得到一个链接，例如：`https://your-app.streamlit.app`

---

## 或者：使用命令行（如果你熟悉 Git）

### 第 1 步：在 GitHub 创建仓库
1. 访问：https://github.com/new
2. 输入仓库名称：`dbc-parser`
3. **不要**勾选任何选项
4. 点击 "Create repository"

### 第 2 步：推送代码
在项目文件夹运行：

```bash
git add .
git commit -m "Initial commit: DBC parser tool"
git branch -M main
git remote add origin https://github.com/你的用户名/dbc-parser.git
git push -u origin main
```

（替换 `你的用户名` 为你的 GitHub 用户名）

### 第 3 步：部署到 Streamlit Cloud
同上

---

## ✅ 检查清单

部署前确保：
- [x] 所有文件已准备好
- [x] `app.py` 存在
- [x] `requirements_web.txt` 存在
- [x] Git 仓库已初始化

## 🎉 完成后的链接

部署完成后，你会得到类似这样的链接：
- `https://dbc-parser.streamlit.app`
- 或 `https://your-username-dbc-parser.streamlit.app`

任何人都可以通过这个链接使用你的工具！

## ❓ 遇到问题？

查看 `SETUP_GITHUB.md` 获取详细说明。

