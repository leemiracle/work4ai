<!-- source: DeepWiki mcp.deepwiki.com · repo liyupi/ai-guide · page 2 Content Organization · fetched 2026-11-19 -->

# Content Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vuepress/sidebars/ai.ts](.vuepress/sidebars/ai.ts)
- [AI/README.md](AI/README.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [LICENSE-CODE](LICENSE-CODE)
- [README.md](README.md)

</details>



This document describes the hierarchical content structure of the `ai-guide` repository (`https://github.com/liyupi/ai-guide`), which serves as a comprehensive platform for AI knowledge sharing. The repository organizes content into several major branches, mapping natural language documentation topics directly to repository directories and configuration files such as `AI/README.md` and `.vuepress/sidebars/ai.ts`.

For details on technical architecture and configuration, see [Technical Architecture](#3).

## 1. Multi-Branch Content Architecture

The repository is organized into primary content branches, each serving distinct user personas and learning paths. The main entry point `README.md` acts as a hub directing users to these branches.

### Repository Content Structure
```mermaid
graph TB
    ROOT["README.md<br/>\"Entry Point\""]
    AI_ROOT["AI/<br/>\"AI/README.md\""]
    AI_TS[".vuepress/sidebars/ai.ts<br/>\"Sidebar Config\""]
    VIBE["Vibe Coding 零基础教程/<br/>\"Zero-Foundation Tutorial\""]
    OPENCLAW["OpenClaw 保姆级教程/<br/>\"Agent Platform Docs\""]
    
    ROOT --> VIBE
    ROOT --> AI_ROOT
    ROOT --> OPENCLAW
    AI_ROOT --> AI_TS
    
    AI_TS --> G["鱼皮的 AI 指南"]
    AI_TS --> P["AI项目教程"]
    AI_TS --> DS["关于DeepSeek / 资源汇总"]
    AI_TS --> N["AI行业资讯"]
```
Sources: [README.md:34-157](), [AI/README.md:1-47](), [.vuepress/sidebars/ai.ts:2-48]()

The major branches serve different learning and reference objectives across the platform:

- **AI Knowledge Base**: General AI concepts, project tutorials, and industry applications. For details, see [AI Knowledge Base](#2.2).
- **DeepSeek Documentation**: Comprehensive technical and practical guides for DeepSeek models. For details, see [DeepSeek Documentation](#2.3).
- **Industry News Archive**: Monthly archive of AI sector developments. For details, see [Industry News Archive](#2.4).
- **OpenClaw Tutorial**: Documentation for the open-source AI agent platform. For details, see [OpenClaw Tutorial](#2.5).
- **Vibe Coding Zero-Basis Tutorial**: Structured learning path for zero-foundation programming. For details, see [Vibe Coding Zero-Basis Tutorial](#2.6).
- **Translations**: English and Traditional Chinese localization tree. For details, see [Translations (en / zh-TW)](#2.7).

---

## 2.2 AI Knowledge Base

The general AI knowledge base (`AI/` directory) covers foundational guides, practical projects, and domain-specific applications. Content is indexed in `AI/README.md` and structured via [.vuepress/sidebars/ai.ts]().

- **鱼皮的 AI 指南**: Fundamental concepts, core definitions, and early guides [AI/README.md:5-16]().
- **AI项目教程**: Hands-on mini-projects including AI Sea Turtle Soup, Relative Calculator, Mock Interview System, and enterprise agent applications [AI/README.md:17-28]().
- **AI应用场景**: Practical application guides spanning content creation (video generation), office efficiency (automated PPT, diagramming), creative design, finance, and programming.

For details, see [AI Knowledge Base](#2.2).

Sources: [AI/README.md:5-28](), [.vuepress/sidebars/ai.ts:5-25]()

---

## 2.3 DeepSeek Documentation

DeepSeek documentation spans dedicated sections within the knowledge base, focusing on model architecture, practical deployment, and interaction techniques.

- **关于DeepSeek**: Overview of the founding team, development history, and core model attributes [AI/README.md:29-36]().
- **DeepSeek资源汇总**: Official links, open-source projects, and curated learning materials [AI/README.md:37-46]().
- **技术解析**: Deep dives into advanced training and inference paradigms such as GRPO (Group Relative Policy Optimization), MoE (Mixture of Experts), and V3/R1 training pipelines.
- **使用指南 & 提问技巧**: Practical tutorials covering local deployment, API integration, effective prompt engineering, and reducing "AI flavor" in generated text.

For details, see [DeepSeek Documentation](#2.3).

Sources: [AI/README.md:29-46](), [.vuepress/sidebars/ai.ts:27-44]()

---

## 2.4 Industry News Archive

The AI industry news branch (`AI/AI行业资讯/`) maintains a temporal archive of major developments, structured monthly from February through November 2025.

### Industry News Pipeline
```mermaid
graph LR
    RAW["Monthly Markdown Files<br/>\"AI行业资讯/2025-XX/\""] --> TS["Sidebar Mapping<br/>\".vuepress/sidebars/ai.ts\""]
    TS --> RENDER["VuePress Static Site<br/>\"ai.codefather.cn\""]
```
Sources: [AI/README.md:47-158](), [.vuepress/sidebars/ai.ts:46-176]()

This section tracks model releases, funding rounds, regulatory updates, and ecosystem shifts through chronological summaries. For details, see [Industry News Archive](#2.4).

Sources: [AI/README.md:47-158](), [.vuepress/sidebars/ai.ts:46-176]()

---

## 2.5 OpenClaw Tutorial

The OpenClaw Tutorial section comprises 19 detailed files covering the open-source AI agent platform (ClawdBot). It spans foundational guides through advanced production operations.

- **OpenClaw Installation and Deployment**: Covers local setup, one-click installation scripts, cloud deployment, deployment platform guides, uninstallation scripts, and initial configuration docs.
- **OpenClaw Advanced Features**: Documents the skills system, tool management, multimedia support, multi-Agent collaboration, scheduled tasks, memory management, cost control, model switching, IM integrations (WeChat, QQ, 飞书), and security hardening.

For details, see [OpenClaw Tutorial](#2.5).

Sources: [README.md:34-42]()

---

## 2.6 Vibe Coding Zero-Basis Tutorial

The Vibe Coding Zero-Basis Tutorial is a 159-file comprehensive curriculum designed to take learners from zero background to product monetization using AI-driven development.

### Vibe Coding Curriculum Mapping
```mermaid
graph TB
    VIBE_ROOT["Vibe Coding 零基础教程/<br/>\"Root Directory\""]
    
    VIBE_ROOT --> M00["00 简介"]
    VIBE_ROOT --> M01["01 快速上手"]
    VIBE_ROOT --> M10["10 编程工具<br/>\"Tools & Editors\""]
    VIBE_ROOT --> M15["15 模型动态<br/>\"Benchmarks\""]
    VIBE_ROOT --> M20["20 项目实战<br/>\"Practical Projects\""]
    VIBE_ROOT --> M30["30 经验技巧<br/>\"Techniques\""]
    VIBE_ROOT --> M40["40 编程学习<br/>\"Learning Paths\""]
    VIBE_ROOT --> M50["50 产品变现<br/>\"Monetization\""]
    VIBE_ROOT --> M60_90["60-90 资源与FAQ"]
```
Sources: [README.md:48-60]()

- **AI Programming Tools**: Covers tool collections, model selection, code editors, CLI tools, IDE plugins, and deep dives into Cursor, Claude Code, Codex, DeepSeek Harness, TRAE SOLO, Gemini CLI, OpenCode, Dify, Agent Skills, Remotion, and Spec-kit/OpenSpec. For details, see [AI Programming Tools](#2.6.1).
- **Techniques and Model Dynamics**: Covers core methods, dialogue engineering, context management, hallucination handling, efficiency practices, code quality, and model benchmark evaluations. For details, see [Techniques and Model Dynamics](#2.6.2).
- **Projects, Learning Paths and Monetization**: Details practical project builds, learning roadmaps, tech stack cheatsheets, MCP service development, resume templates, and monetization strategies. For details, see [Projects, Learning Paths and Monetization](#2.6.3).

Sources: [README.md:48-60]()

---

## 2.7 Translations (en / zh-TW)

The `translations/` directory mirrors the Vibe Coding tutorial structure across 320 files in English (`en/`) and Traditional Chinese (`zh-TW/`). 

- **Directory Convention**: Mirrored folder and file hierarchies maintain correspondence with the Simplified Chinese source.
- **Synchronization**: Translation clusters align per-file content to keep multilingual versions consistent with ongoing updates.

For details, see [Translations (en / zh-TW)](#2.7).

Sources: [README.md:26-29](), [CONTRIBUTING.md:13-13]()

---

