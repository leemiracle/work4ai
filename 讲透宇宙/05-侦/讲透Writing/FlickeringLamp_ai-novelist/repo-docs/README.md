[English](README_EN.md) | **中文**

# 青烛 v0.2.0

## 项目介绍
- 青烛(正式名)是一个文本创作工具，主要探索AI在文本创作领域的应用。
- 可用平台：ubuntu24.04,windows11
- 尊重不同用户的使用习惯，不提供预制的“一键功能”，
- 期待能让AI融入写作流程,提升效率，延伸作者的思考，而非代替作者


# 核心功能
## 0. 内置管家agent
允许AI操作后端API,直接代替用户操作（暂时处在早期阶段）

---

## 1. 工具调用
和cursor/ cline/ roo code/ opencode/ kilo code等核心逻辑保持一致，部分设计有所出入

支持人在回路,鼓励用户频繁介入AI的内容生成，及时纠偏

也可以打开自动批准，让AI完全自动执行任务

!1

---

## 2. 主题
支持日间/夜间模式，以及自定义主题配色

!2

---

## 3. rag知识库
允许ai检索需要的信息，提升效果

!8

- 两步rag: 指的是在调用AI前，将用户消息作为输入，检索相关信息，和其他上下文一并返回给AI
- agentic rag: 赋予AI两个知识库工具，让AI自主决定是否查询数据

---

## 4. 普通搜索

文本编辑器标配功能

允许用户检索文本

!4

---

## 5. 存档点

文本编辑器标配功能

允许用户将文件内容存档，回档，以及查看不同存档点之间的差异

!5

---

## 6. 提供商适配

支持11种提供商

支持自定义提供商(openai兼容)

内置一个嵌入模型,开箱即用

!6

---

## 7. mcp客户端

支持接入mcp服务器

!10

---

## 8. skills支持

可以接入各种skill，和openclaw,claude code类似

!3

---

## 9. 其他：
*   **命令执行**： 允许ai直接执行命令，比如python,npm等
*   **终端**： 类似vscode等编辑器的终端面板，可执行命令行
......

# 技术栈

## 前端技术
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white)
![React](https://img.shields.io/badge/React-61DAFB?style=for-the-badge&logo=react&logoColor=black)
![Redux](https://img.shields.io/badge/Redux-764ABC?style=for-the-badge&logo=redux&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind%20CSS-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white)
![Monaco Editor](https://img.shields.io/badge/Monaco%20Editor-007ACC?style=for-the-badge&logo=visualstudiocode&logoColor=white)
![React DnD](https://img.shields.io/badge/React%20DnD-FF9900?style=for-the-badge&logo=react&logoColor=white)
![XTerm.js](https://img.shields.io/badge/XTerm.js-000000?style=for-the-badge&logo=windowsterminal&logoColor=white)

## 后端技术
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)
![ChromaDB](https://img.shields.io/badge/ChromaDB-333333?style=for-the-badge&logo=chromadb&logoColor=white)
![LiteLLM](https://img.shields.io/badge/LiteLLM-1E1E1E?style=for-the-badge&logo=openai&logoColor=white)
![MCP](https://img.shields.io/badge/MCP-000000?style=for-the-badge&logo=protocols.io&logoColor=white)
![Llama.cpp](https://img.shields.io/badge/Llama.cpp-6C757D?style=for-the-badge&logo=ollama&logoColor=white)
![GitPython](https://img.shields.io/badge/GitPython-F05032?style=for-the-badge&logo=git&logoColor=white)

## 开发与构建工具
![Electron](https://img.shields.io/badge/Electron-47848F?style=for-the-badge&logo=electron&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-646CFF?style=for-the-badge&logo=vite&logoColor=white)

Total : 215 files,  18327 codes, 3673 comments, 3443 blanks, all 25443 lines

## Languages
| language | files | code | comment | blank | total |
| :--- | ---: | ---: | ---: | ---: | ---: |
| TypeScript JSX | 76 | 8,329 | 627 | 1,022 | 9,978 |
| Python | 63 | 4,458 | 2,210 | 1,349 | 8,017 |
| TypeScript | 38 | 3,060 | 632 | 587 | 4,279 |
| Markdown | 11 | 946 | 0 | 276 | 1,222 |
| JavaScript | 10 | 489 | 91 | 91 | 671 |
| YAML | 3 | 470 | 59 | 37 | 566 |
| PostCSS | 4 | 185 | 19 | 30 | 234 |
| JSON | 3 | 167 | 0 | 2 | 169 |
| PowerShell | 1 | 64 | 11 | 15 | 90 |
| Skill | 2 | 62 | 0 | 21 | 83 |
| pip requirements | 1 | 34 | 0 | 0 | 34 |
| JSON with Comments | 1 | 29 | 19 | 7 | 55 |
| Ignore | 1 | 20 | 5 | 5 | 30 |
| HTML | 1 | 14 | 0 | 1 | 15 |

## 快速开始

### 安装&启动

1.  **克隆仓库**:
    ```bash
    git clone git@github.com:FlickeringLamp/ai-novelist.git
    cd ai-novelist
    ```


2.  **安装前端依赖**:
    进入前端目录 (`frontend/`) 并安装依赖,构建前端，启动：
    ```bash
    cd frontend
    npm install
    npm run build
    npm start
    ```


3.  **安装后端依赖**:
    从根目录(`ai-novelist`)创建虚拟环境，激活，并安装后端依赖,回到根目录，启动：
    ```bash
    python -m venv backend_env
    backend_env\Scripts\activate
    cd backend
    pip install -r requirements.lock
    cd ..
    python main.py
    ```

    > **注意**：使用 `requirements.lock` 可确保所有依赖版本完全锁定，避免兼容性问题。开发环境如需最新版本，可使用 `requirements.txt`。

4. **浏览器访问**：
    浏览器访问http://localhost:3000

5. **其他启动方式**:
    从根目录开始
    ```bash
    cd frontend
    npm run electron-dev
    ```

    **注意**：
    electron-dev启动时，可以使用终端功能，web端没有Node.js主进程，故无法使用终端功能。


## 贡献

我们欢迎各种形式的贡献！如果您发现 Bug、有功能建议或希望提交代码，请随时通过 GitHub Issues 或 Pull Requests 参与。

详细指南请参阅：
- [贡献指南](CONTRIBUTING.md) - 如何提交 Issue、PR 等工作流程
- [开发规范](DEVELOPMENT.md) - 代码风格、项目结构等规范

我们不反对AI辅助编程，但是请确保您的agent理解这个文件要求，以及确保您理解AI在写什么，否则可能无法合并
- [agent守则](AGENT.md)

为了保持项目的健康发展，请确保：
- 提交的代码与 MIT 协议 兼容
- 遵循 [开发规范](DEVELOPMENT.md) 中的约定

感谢每一位贡献者的支持！

## 许可证

本项目采用 MIT 许可证。


---

## 致谢 (Acknowledgements)

本项目的开发在一定程度上借鉴了 `opencode` 和 `roo-code` 项目。我们对这些项目的开发者们表示衷心的感谢。

- `opencode` 项目基于 MIT 协议开源，您可以在 `LICENSE-opencode.txt` 文件中查看。
- `roo-code` 项目基于 Apache License 2.0 开源，您可以在 `LICENSE-roo-code.txt` 文件中查看。
