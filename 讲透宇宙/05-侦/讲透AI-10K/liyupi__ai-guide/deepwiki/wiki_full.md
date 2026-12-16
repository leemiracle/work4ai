# Page: Overview

# Overview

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



## Purpose and Scope

The `ai-guide` repository (available online at `https://ai.codefather.cn`) functions as a comprehensive AI knowledge base and Vibe Coding tutorial platform [`README.md:1-22`](). Maintained by 程序员鱼皮 (`liyupi`) [`LICENSE:9-20`](), the platform addresses information asymmetry in the artificial intelligence landscape by providing free, structured resources for beginners, non-technical creators, and professional developers. 

The repository serves two major content streams:
1. **Vibe Coding Tutorial (`🔥 Vibe Coding 零基础教程/`)**: A zero-foundation programming course designed to take individuals from absolute beginners to deploying and monetizing custom AI-generated applications [`README.md:33-41`]().
2. **AI Knowledge Base (`AI/`)**: Curated documentation covering foundational AI concepts, practical utilities, DeepSeek technical deep dives, project tutorials, and monthly industry news archives [`AI/README.md:1-178`]().

This is a parent documentation page. For detailed implementation specifics, refer to the child pages:
- For contribution workflows, pull request conventions, and the legal framework, see [Contributing and Licensing](#1.1).
- For a structural walkthrough of top-level directories and navigation mappings, see [Repository Map and Navigation](#1.2).

**Sources**: [README.md:1-41](), [AI/README.md:1-178](), [LICENSE:9-20]()

## Target Audience and Content Branches

The platform caters to distinct user personas through parallel content tracks. The content organization maps user groups to specific repository directories and underlying code navigation modules:

Titled: "Content Branch to Code Entity Mapping"
```mermaid
graph TB
    subgraph "Natural Language Space"
        AUD_BEGINNER["Absolute Beginners & Creators"]
        AUD_DEV["Software Engineers & Developers"]
        AUD_ANALYST["AI Researchers & Enthusiasts"]
    end
    
    subgraph "System Content Branches"
        BRANCH_VIBE["🔥 Vibe Coding 零基础教程/<br/>Zero-Foundation Course"]
        BRANCH_AI["AI/<br/>General AI Knowledge Base"]
        BRANCH_DS["关于DeepSeek / 资源汇总/<br/>DeepSeek Documentation"]
        BRANCH_NEWS["AI行业资讯/<br/>Monthly News Archive"]
    end
    
    subgraph "Code Entity Space"
        CODE_SIDEBAR[".vuepress/sidebars/<br/>Navigation Config"]
        CODE_CONFIG[".vuepress/config.ts<br/>Site Metadata & Plugins"]
        CODE_SCRIPTS[".vuepress/scripts/<br/>Build & Sync Automation"]
    end
    
    AUD_BEGINNER --> BRANCH_VIBE
    AUD_DEV --> BRANCH_AI
    AUD_ANALYST --> BRANCH_DS
    AUD_ANALYST --> BRANCH_NEWS
    
    BRANCH_VIBE --> CODE_SIDEBAR
    BRANCH_AI --> CODE_SIDEBAR
    BRANCH_DS --> CODE_SIDEBAR
    BRANCH_NEWS --> CODE_SIDEBAR
    
    CODE_SIDEBAR --> CODE_CONFIG
    CODE_CONFIG --> CODE_SCRIPTS
```

### Major Content Branches Overview

| Branch / Directory | Focus Area | Key Target Persona |
|--------------------|------------|--------------------|
| `🔥 Vibe Coding 零基础教程/` | AI-driven programming, tool selection, product monetization | Beginners, product managers, non-developers |
| `AI/鱼皮的 AI 指南/` | Core concepts, tools, and coding techniques | General AI learners |
| `AI/关于DeepSeek/` & `DeepSeek资源汇总/` | Team history, open-source models, prompting, API usage | Technical users & researchers |
| `AI/AI项目教程/` | Real-world applications (calculators, interview systems) | Application developers |
| `AI/AI行业资讯/` | Chronological monthly news (2025-02 through 2025-11) | Industry observers |

**Sources**: [README.md:33-58](), [AI/README.md:1-50](), [.vuepress/sidebars/ai.ts:1-45]()

## Dual License Model

The repository enforces a strict dual-license model that separates documentation content from underlying source code infrastructure. 

Titled: "Dual License Architecture and Asset Routing"
```mermaid
graph LR
    subgraph "Repository Assets"
        MD_FILES["Markdown Documentation<br/>*.md and Images"]
        CODE_FILES[".vuepress/ & package.json<br/>VuePress Source Code"]
    end
    
    subgraph "Licensing Framework"
        CC_LICENSE["CC BY-NC-SA 4.0<br/>Creative Commons"]
        MIT_LICENSE["MIT License<br/>LICENSE-CODE"]
    end
    
    subgraph "Rights & Permissions"
        CC_RIGHTS["Non-commercial sharing,<br/>attribution required, share-alike"]
        MIT_RIGHTS["Open-source software reuse,<br/>modification, and commercial code use"]
    end
    
    MD_FILES --> CC_LICENSE
    CODE_LICENSE --> MIT_LICENSE
    
    CC_LICENSE --> CC_RIGHTS
    MIT_LICENSE --> MIT_RIGHTS
```

### License Specifications

| Component Category | Governing File | License Type | Commercial Rights |
|---|---|---|---|
| Markdown documentation & associated images | `[LICENSE]()` | CC BY-NC-SA 4.0 | Reserved by author (程序员鱼皮); commercial use requires explicit permission |
| VuePress source code, theme components, TS config, scripts | `[LICENSE-CODE]()` | MIT License | Freely permitted under MIT terms |

For details regarding contributor rights grants and pull request workflows, see [Contributing and Licensing](#1.1).

**Sources**: [LICENSE:1-20](), [LICENSE-CODE:1-15](), [CONTRIBUTING.md:42-51]()

## Repository Architecture and Navigation

The static documentation site is compiled using VuePress, driven by modular configuration files in the `.vuepress` directory and automated build scripts. 

Titled: "Repository Structure to Build Pipeline"
```mermaid
graph TB
    subgraph "Content Sources"
        DIR_AI["AI/<br/>Knowledge Base"]
        DIR_VIBE["🔥 Vibe Coding 零基础教程/<br/>Course Content"]
        DIR_TRANS["translations/<br/>Localization Files"]
    end
    
    subgraph "Configuration & Theme"
        CONFIG_TS[".vuepress/config.ts<br/>defineConfig()"]
        NAV_TS[".vuepress/navbar.ts<br/>navbar array"]
        SIDEBAR_AI[".vuepress/sidebars/ai.ts<br/>Sidebar Definition"]
        THEME_PAGE[".vuepress/theme/components/Page.vue<br/>Layout Template"]
    end
    
    subgraph "Build & Output"
        SCRIPTS[".vuepress/scripts/<br/>generateSidebar.js"]
        VUEPRESS_BUILD["VuePress Static Build"]
        DIST[".vuepress/dist/<br/>Output Static Site"]
    end
    
    DIR_AI --> SCRIPTS
    DIR_VIBE --> SCRIPTS
    DIR_TRANS --> VUEPRESS_BUILD
    
    SCRIPTS --> SIDEBAR_AI
    SIDEBAR_AI --> CONFIG_TS
    NAV_TS --> CONFIG_TS
    CONFIG_TS --> VUEPRESS_BUILD
    THEME_PAGE --> VUEPRESS_BUILD
    VUEPRESS_BUILD --> DIST
```

For a comprehensive walkthrough of the directory tree, file counts, and README mapping mechanisms, see [Repository Map and Navigation](#1.2).

**Sources**: [.vuepress/sidebars/ai.ts:1-15](), [.vuepress/theme/components/Page.vue:1-30](), [CONTRIBUTING.md:10-15]()

---

# Page: Contributing and Licensing

# Contributing and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [LICENSE-CODE](LICENSE-CODE)
- [README.md](README.md)

</details>



## Purpose and Scope
This page documents the formal contribution workflows, content styling specifications, contributor licensing terms, and the dual-license architecture governing the `ai-guide` repository. It provides maintainers and contributors with the exact rules, file paths, and legal structures required to submit changes, update documentation, or modify the underlying VuePress site engine.

Sources: [CONTRIBUTING.md:1-7](), [LICENSE:1-11]()

---

## 1. Contribution Workflow

The contribution lifecycle follows a standard fork-and-pull-request model hosted on GitHub. Contributors can submit minor corrections directly through the web interface or perform full branch-based development for complex features.

### Contribution Targets
Contributors may submit patches across four major areas of the repository:
- **Corrections & Fixes**: Rectifying typos, broken hyperlinks, outdated tool versions, or pricing data [CONTRIBUTING.md:9-11]().
- **New Content**: Adding AI tool evaluations, model benchmarks, project case studies, and monetization strategies [CONTRIBUTING.md:11-12]().
- **Translations**: Expanding and synchronizing language packs under the `translations/` directory [CONTRIBUTING.md:13-13]().
- **Engineering & Infrastructure**: Enhancing theme components, custom Vue plugins, and build scripts located within the `.vuepress` directory [CONTRIBUTING.md:14-15]().

### Submission Pipeline
```mermaid
graph TD
  A["UserForkRepository"] --> B["CreateFeatureBranch_main"]
  B --> C["CommitSingleChange_PR"]
  C --> D["OpenPullRequest"]
  D --> E{{"ReviewCodeAndContent"}}
  E -->|WebUIQuickEdit| F["DirectMarkdownEdit"]
  E -->|ComplexChange| G["MergeToMainBranch"]

  sub5["Code Entity Space"]
  click A "https://github.com/liyupi/ai-guide"
  click G "https://github.com/liyupi/ai-guide"
```
*Figure 1: Pull request submission and review data flow linking the contributor workflow to repository branches.*

Sources: [CONTRIBUTING.md:9-27]()

---

## 2. Content Standards and Writing Style

To maintain editorial consistency across the hundreds of Markdown files in the knowledge base, contributions must adhere to strict typographic and structural rules.

### Formatting and Localization Rules
- **Originality**: All submissions must be strictly original or accompanied by verifiable authorization from the original author; third-party scraping is prohibited [CONTRIBUTING.md:30-32]().
- **Tone**: Conversational, peer-to-peer phrasing ("like talking to a friend") rather than rigid technical specification manuals [CONTRIBUTING.md:32-33]().
- **Punctuation and Spacing**: Mandates Chinese full-width punctuation marks, with strict whitespace separation between Chinese characters, English words, and numerical digits [CONTRIBUTING.md:33-34]().
- **Proper Nouns**: Technical identifiers (e.g., `GitHub`, `Cursor`, `Claude`) must retain their exact casing and spelling [CONTRIBUTING.md:34-35]().
- **Length Constraints**: Individual articles should target ~3,000 characters, with a hard ceiling of 5,000 characters [CONTRIBUTING.md:35-36]().
- **Image Hosting**: Binary image files must not be committed directly to the repository; authors must upload assets to external图床 (image hosting service) and reference URLs [CONTRIBUTING.md:36-37]().
- **Internal Cross-Referencing**: Document-to-document navigation within tutorials must rely on explicit textual guidance rather than raw Markdown hyperlink syntax [CONTRIBUTING.md:37-38]().

Sources: [CONTRIBUTING.md:30-39]()

---

## 3. Contributor Rights Grant

Submitting a pull request involves granting specific legal permissions to ensure the project remains sustainable and distributable across multiple publishing mediums.

### Legal Grant Breakdown
By submitting content, the contributor agrees to the following terms:
1. **Warranty of Originality**: The contributor certifies ownership or legal authorization of the submitted material, ensuring no infringement of third-party copyright or trademarks [CONTRIBUTING.md:42-45]().
2. **Copyright Retention**: The contributor retains the underlying copyright of their authored content, with attribution preserved in git commit history and contributor logs [CONTRIBUTING.md:46-47]().
3. **License Grant to Maintainer**: The contributor grants the project maintainer (`程序员鱼皮` / `liyupi`) a global, perpetual, irrevocable, royalty-free, and sublicensable license to use, reproduce, modify, translate, compile, publish, and distribute the contribution—**including for commercial monetization** (e.g., companion video courses, paid books, and derivative training products) [CONTRIBUTING.md:47-49]().
4. **Opt-Out Clause**: Contributors who object to commercial reuse must explicitly state their restriction within the pull request description, prompting direct negotiation with the maintainers [CONTRIBUTING.md:50-52]().

Sources: [CONTRIBUTING.md:42-52]()

---

## 4. Dual-License Architecture

The repository enforces a clean split between content assets (documentation and images) and source code (`.vuepress` infrastructure and configuration scripts).

### Licensing Split Mapping
```mermaid
graph TD
  Root["ai-guide Root Directory"] --> Docs["Markdown Files & Images"]
  Root --> Code["Source Code .vuepress & package.json"]

  Docs --> LicenseCC["LICENSE File: CC BY-NC-SA 4.0"]
  Code --> LicenseMIT["LICENSE-CODE File: MIT License"]

  sub6["Code Entity Space"]
  click Docs "https://github.com/liyupi/ai-guide"
  click Code "https://github.com/liyupi/ai-guide"
  click LicenseCC "https://github.com/liyupi/ai-guide/blob/main/LICENSE"
  click LicenseMIT "https://github.com/liyupi/ai-guide/blob/main/LICENSE-CODE"
```
*Figure 2: Dual-license structural mapping associating file tree components with their respective licensing authorities.*

### License Specifications Table

| Asset Category | Target Path / Files | Governing License | Commercial Rights |
| :--- | :--- | :--- | :--- |
| **Tutorial Content** | All `.md` files and accompanying images [LICENSE:1-2]() | Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (`CC BY-NC-SA 4.0`) [LICENSE:8-8]() | Reserved by 程序员鱼皮 (`liyupi`). Commercial use requires explicit authorization via WeChat `yupi996` [LICENSE:9-11]() |
| **Site Source Code** | `.vuepress/` directory (themes, Vue components, TypeScript config, build scripts) and root `package.json` [LICENSE-CODE:1-3]() | MIT License (`LICENSE-CODE`) [LICENSE-CODE:18-21]() | Freely permissible for commercial and non-commercial software distribution under MIT terms |

Sources: [LICENSE:1-11](), [LICENSE-CODE:1-21]()

---

# Page: Repository Map and Navigation

# Repository Map and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [LICENSE-CODE](LICENSE-CODE)
- [README.md](README.md)

</details>



This page details the top-level directory layout of the `ai-guide` repository, examining how content is categorized across knowledge domains and how Markdown indexes map directly to the published VuePress static site structure.

## Top-Level Directory Topology

The repository is organized into distinct functional branches separating user-facing documentation, multilingual translations, and the underlying static site generation engine. 

| Directory / File | Domain Role | Key Contents & Target Audience |
| :--- | :--- | :--- |
| `Vibe Coding 零基础教程/` | Core Tutorial | 159-file comprehensive beginner-to-advanced AI programming guide `[README.md:33-60]()` |
| `OpenClaw 保姆级教程/` | Specialized Guide | 19-file end-to-end tutorial covering the open-source AI agent ecosystem |
| `AI/` | Knowledge Base | General AI documentation, DeepSeek deep dives, tool evaluations, and industry news |
| `translations/` | Localization | 320 files mirroring the Vibe Coding tutorial in English (`en`) and Traditional Chinese (`zh-TW`) `[README.md:26-28]()`, `[CONTRIBUTING.md:13-13]()` |
| `.vuepress/` | Site Architecture | VuePress configuration, custom theme components, plugins, and build scripts `[LICENSE:4-7]()`, `[CONTRIBUTING.md:14-14]()` |

Sources: `[README.md:26-60]()`, `[LICENSE:4-7]()`, `[CONTRIBUTING.md:9-15]()`

## Content Branch to Code Entity Mapping

To bridge natural language content spaces with code entities, the following diagram maps top-level directories to their corresponding build scripts, sidebar generators, and site routes.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Content Space"]
        Vibe[""Vibe Coding 零基础教程""]
        OpenClaw[""OpenClaw 保姆级教程""]
        AIKB[""AI 知识库 (AI/)""]
        Trans[""translations/ (en / zh-TW)""]
    end

    subgraph CodeEntitySpace ["Code Entity Space & Build Pipeline"]
        Scripts["".vuepress/scripts/generateSidebar.js""]
        GenReadme["".vuepress/scripts/genReadme.js""]
        Config["".vuepress/config.ts & sidebars/""]
        Theme["".vuepress/theme/ (Page.vue, Layout.vue)""]
    end

    Vibe --> Scripts
    OpenClaw --> Config
    AIKB --> Config
    Trans --> Scripts
    Scripts --> Config
    Config --> Theme
    GenReadme --> Vibe

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `[README.md:26-60]()`, `[CONTRIBUTING.md:9-15]()`

## README Indexing and Navigation Flow

The repository relies on root-level and directory-level `README.md` files to serve as primary content indexes. These index files provide curated tables of contents and anchor links that are parsed by VuePress sidebar configurations.

```mermaid
graph LR
    subgraph RootLevel ["Root Level Index"]
        RootREADME[""README.md (Root Entry)""]
    end

    subgraph NavMapping ["Navigation Mapping"]
        Navbar["".vuepress/navbar.ts""]
        Sidebar["".vuepress/sidebar.ts""]
        ExtraBar["".vuepress/extraSideBar.ts""]
    end

    subgraph PublishedSite ["Published VuePress Site"]
        Site[""ai.codefather.cn (Static Output)""]
    end

    RootREADME --> Navbar
    RootREADME --> Sidebar
    Navbar --> Site
    Sidebar --> Site
    ExtraBar --> Site

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `[README.md:1-140]()`

## Multilingual and Translation Synchronization

The `translations/` directory mirrors the hierarchical structure of the primary Simplified Chinese tutorials `[README.md:26-28]`, `[CONTRIBUTING.md:13-13]()`. Translation clusters are structured to ensure parity with source files, allowing automated synchronization workflows (`sync-vibe-coding-course.yml`) to track file modifications and propagate changes to downstream navigation targets.

Sources: `[README.md:26-28]()`, `[CONTRIBUTING.md:13-13]()`

---

# Page: Content Organization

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

# Page: AI Knowledge Base

# AI Knowledge Base

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vuepress/sidebars/ai.ts](.vuepress/sidebars/ai.ts)
- [AI/README.md](AI/README.md)

</details>



## Purpose and Scope

This section documents the general AI knowledge base content within the repository, comprising core components: **鱼皮的AI指南** (Yupi's AI Guide), **AI项目教程** (AI Project Tutorials), and **AI应用场景** (AI Application Scenarios) spanning content creation, office efficiency, creative design, finance, and programming. It also covers the extensive **AI行业资讯** (AI Industry News) archive.

For DeepSeek-specific documentation, see [DeepSeek Documentation](#2.3). For zero-foundation programming tutorials, see [Vibe Coding Tutorial](#2.1).

**Sources:** [.vuepress/sidebars/ai.ts:2-313](), [AI/README.md:1-158]()

---

## Content Structure Overview

The AI Knowledge Base is organized into distinct content branches within the sidebar configuration, mapping physical markdown assets to logical navigation nodes:

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        MD_GUIDE["AI/鱼皮的 AI 指南/*.md"]
        MD_PROJECT["AI/AI项目教程/*.md"]
        MD_NEWS["AI/AI行业资讯/**/*.md"]
        MD_README["AI/README.md"]
    end
    
    subgraph "Code_Entity_Space"
        SIDEBAR_TS[".vuepress/sidebars/ai.ts"]
        NAVBAR_TS[".vuepress/navbar.ts"]
    end
    
    MD_README -->|"indexes"| SIDEBAR_TS
    SIDEBAR_TS -->|"configures"| MD_GUIDE
    SIDEBAR_TS -->|"configures"| MD_PROJECT
    SIDEBAR_TS -->|"configures"| MD_NEWS
    NAVBAR_TS -->|"links"| SIDEBAR_TS
```

**Sources:** [.vuepress/sidebars/ai.ts:2-46](), [AI/README.md:1-158]()

---

## 鱼皮的AI指南 (Yupi's AI Guide)

### Content Organization

The guide follows a five-stage progression from conceptual foundations to technical implementation:

| Stage | Article Title | File Path Pattern | Purpose |
|-------|---------------|-------------------|---------|
| 0 | 开篇 (Introduction) | `鱼皮的 AI 指南/鱼皮的 AI 指南 - 0、开篇.md` | Entry point and roadmap [AI/README.md:7]() |
| 1 | AI 核心概念 | `鱼皮的 AI 指南/鱼皮的 AI 指南 - 1、AI 核心概念.md` | Fundamental theory [AI/README.md:9]() |
| 2 | AI 实用工具 | `鱼皮的 AI 指南/鱼皮的 AI 指南 - 2、AI 实用工具.md` | Tool ecosystem [AI/README.md:11]() |
| 3 | AI 编程技巧 | `鱼皮的 AI 指南/鱼皮的 AI 指南 - 3、AI 编程技巧.md` | Prompting and patterns [AI/README.md:13]() |
| 4 | AI 编程技术 | `鱼皮的 AI 指南/鱼皮的 AI 指南 - 4、AI 编程技术.md` | Technical implementation [AI/README.md:15]() |

**Sources:** [.vuepress/sidebars/ai.ts:4-14](), [AI/README.md:5-15]()

---

## AI项目教程 (AI Project Tutorials)

The project tutorial section provides hands-on development guides integrating AI capabilities with practical applications.

### Project Characteristics

Each tutorial demonstrates a specific AI integration pattern:

| Project | AI Integration Type | Primary Tool | Complexity |
|---------|-------------------|--------------|------------|
| AI 海龟汤 | Natural language understanding | GPT/DeepSeek API | Beginner |
| 亲戚计算器 | Cursor AI-assisted development | Cursor IDE | Beginner |
| 模拟面试系统 | Conversational AI + evaluation | Cursor + AI models | Intermediate |
| 肺活量测试器 | Cursor AI-assisted development | Cursor IDE | Beginner |
| AI 恋爱大师 | Agent architecture + planning | Agent frameworks | Advanced |

The section emphasizes **Cursor IDE** as the primary development tool (appearing in multiple tutorials), reflecting the platform's focus on AI-assisted coding workflows.

**Sources:** [.vuepress/sidebars/ai.ts:16-25](), [AI/README.md:17-27]()

---

## AI应用场景 (AI Application Scenarios)

### Domain Taxonomy

The application scenarios section is organized into vertical domains addressing daily productivity and technical workflows:

- **AI + 办公效率**: Guides for integrating AI into Word, Excel, WPS, PPT, and KIMI to streamline administrative tasks.
- **AI + 编程开发**: Practical integrations using VSCode, Cursor, Python, and automated command-line helpers.
- **AI + 创意设计**: Workflows utilizing video tools, image editors, and digital human generators.
- **AI + 理财**: Financial analysis and data processing patterns leveraging DeepSeek API and automated agents.
- **AI + 内容创作**: Automated writing frameworks, SEO optimization, and copy generation tools.

**Sources:** [.vuepress/sidebars/ai.ts:246-313](), [AI/README.md:1-158]()

---

## AI行业资讯 (Industry News Archive)

The news archive provides a chronological record of the AI field's evolution throughout 2025. It is structured by month as nested collapsable objects within the `AI行业资讯` sidebar entry.

### Monthly Archive Structure

```javascript
{
  "title": "AI行业资讯",
  "collapsable": true,
  "children": [
    { "title": "2025-11", "children": ["AI行业资讯/2025-11/2025 年 11 月 AI 资讯汇总"] },
    { "title": "2025-10", "children": ["AI行业资讯/2025-10/2025 年 10 月 AI 资讯汇总"] },
    { "title": "2025-03", "children": [
        "AI行业资讯/2025-03/阿里开源全新推理模型 QwQ-32B",
        "AI行业资讯/2025-03/实测 Manus：首个真干活 AI"
      ]
    }
  ]
}
```

### Key News Categories
- **Model Releases**: QwQ-32B [AI/README.md:158](), Llama 4 [AI/README.md:135](), Gemini 2.5 [AI/README.md:171]().
- **Tool Updates**: DeepSeek App updates [AI/README.md:77](), Cursor vs Augment Code [AI/README.md:119]().
- **Corporate Moves**: OpenAI financial considerations [AI/README.md:59](), Meta labs [AI/README.md:83]().

**Sources:** [.vuepress/sidebars/ai.ts:46-177](), [AI/README.md:47-158]()

---

## Technical Implementation

### Sidebar Generation Data Flow

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        MD_FILE["AI/AI项目教程/AI 海龟汤项目教程.md"]
        README["AI/README.md"]
    end
    
    subgraph "Code_Entity_Space"
        SIDEBAR_TS[".vuepress/sidebars/ai.ts"]
        NAVBAR_TS[".vuepress/navbar.ts"]
    end
    
    SIDEBAR_TS -->|"defines children paths"| MD_FILE
    NAVBAR_TS -->|"links to /AI/"| SIDEBAR_TS
    README -->|"mirrors hierarchy"| SIDEBAR_TS
```

**Implementation Details:**
- The `ai.ts` file exports a default array of sidebar items parsed by VuePress [.vuepress/sidebars/ai.ts:2]().
- Child paths in the sidebar array use relative paths from the root `AI/` directory without the `.md` extension [.vuepress/sidebars/ai.ts:19-23]().
- The `AI/README.md` acts as a central landing page, using markdown link syntax to point to the file hierarchy [AI/README.md:7-158]().

**Sources:** [.vuepress/sidebars/ai.ts:1-313](), [AI/README.md:1-158]()

---

# Page: DeepSeek Documentation

# DeepSeek Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vuepress/sidebars/ai.ts](.vuepress/sidebars/ai.ts)
- [AI/README.md](AI/README.md)

</details>



## Purpose and Scope

This page documents the comprehensive DeepSeek documentation system within the AI knowledge base. DeepSeek represents the primary content focus of the repository, organized as a five-layer learning progression from foundational introduction through technical deep-dive to practical application across multiple domains.

This documentation covers:
- The hierarchical content structure defined in [.vuepress/sidebars/ai.ts:27-341]()
- The five learning layers (Introduction, Resources, Technical Analysis, Usage Guides, Application Domains)
- Key technical concepts including GRPO, MoE architecture, and R1/V3 model training
- The relationship between content files and navigation configuration

For general AI content beyond DeepSeek, see [AI Knowledge Base](#2.2). For industry news and monthly updates, see [Industry News Archive](#2.4).

Sources: `AI/README.md:29-46`(), [.vuepress/sidebars/ai.ts:27-341]()

---

## Content Architecture

The DeepSeek documentation follows a five-layer pedagogical architecture that progressively builds expertise from introduction to mastery. This structure is encoded in the sidebar configuration and reflected in the file organization within the `AI/` directory.

### Five-Layer Learning Progression

```mermaid
graph TB
    subgraph Layer1["Layer 1: Introduction"]
        L1_TEAM["DeepSeek创始团队介绍<br/>Line 30"]
        L1_HISTORY["DeepSeek发展历程<br/>Line 31"]
        L1_WHAT["什么是DeepSeek<br/>Line 32"]
    end
    
    subgraph Layer2["Layer 2: Resources"]
        L2_TOOLS["DeepSeek官方整理的模型应用和工具<br/>Line 39"]
        L2_MATERIALS["DeepSeek学习资料<br/>Line 40"]
        L2_LINKS["DeepSeek官方链接<br/>Line 41"]
        L2_PROJECTS["DeepSeek开源项目<br/>Line 42"]
    end
    
    subgraph Layer3["Layer 3: Technical"]
        L3_TRAINING["DeepSeek模型训练<br/>ai.ts"]
        L3_ANALYSIS["DeepSeek技术分析<br/>ai.ts"]
    end
    
    subgraph Layer4["Layer 4: Practical"]
        L4_QUICKSTART["DeepSeek小白快速上手指南<br/>ai.ts"]
        L4_API["2分钟学会DeepSeekAPI<br/>ai.ts"]
        L4_DEPLOYMENT["DeepSeek本地部署教程<br/>ai.ts"]
        L4_CHANNELS["满血版DeepSeek第三方使用渠道<br/>ai.ts"]
        L4_PROMPTING["DeepSeek提问技巧<br/>ai.ts"]
    end
    
    subgraph Layer5["Layer 5: Applications"]
        L5_FINANCE["AI理财<br/>ai.ts"]
        L5_DEV["AI编程开发<br/>ai.ts"]
        L5_DESIGN["AI创意设计<br/>ai.ts"]
        L5_OFFICE["AI办公效率<br/>ai.ts"]
        L5_CONTENT["AI内容创作<br/>ai.ts"]
    end
    
    L1_WHAT --> L2_TOOLS
    L2_PROJECTS --> L3_TRAINING
    L3_ANALYSIS --> L4_QUICKSTART
    L4_PROMPTING --> L5_FINANCE
    L4_PROMPTING --> L5_DEV
    L4_PROMPTING --> L5_DESIGN
    L4_PROMPTING --> L5_OFFICE
    L4_PROMPTING --> L5_CONTENT
```

**Diagram: Five-Layer DeepSeek Learning Architecture**

Each layer builds upon the previous, with Layer 4 serving as the critical gateway between technical understanding and practical application.

Sources: `AI/README.md:29-46`(), [.vuepress/sidebars/ai.ts:27-44]()

---

## Sidebar Configuration Structure

The sidebar configuration in [.vuepress/sidebars/ai.ts]() defines the navigation hierarchy. Each DeepSeek section is represented as a nested object structure with `title`, `collapsable`, and `children` properties.

### Configuration Schema

| Section | Sidebar Lines | File Count | Collapsable | Purpose |
|---------|---------------|------------|-------------|---------|
| 关于DeepSeek | 27-33 | 3 | true | Foundational introduction |
| DeepSeek资源汇总 | 36-43 | 4 | true | Curated resources and links |
| DeepSeek技术解析 | 217-243 | 11 | true | Technical deep-dive |
| DeepSeek使用指南 | 315-341 | 11 | true | Practical guides and prompting |
| AI应用场景 | 246-312 | 33 | true | Domain-specific applications |

### Navigation Tree Structure

```mermaid
graph LR
    ROOT["ai.ts_export_default"]
    
    ABOUT["关于DeepSeek<br/>Line 27"]
    RESOURCES["DeepSeek资源汇总<br/>Line 36"]
    TECH["DeepSeek技术解析<br/>Line 217"]
    USAGE["DeepSeek使用指南<br/>Line 315"]
    APPS["AI应用场景<br/>Line 246"]
    
    ABOUT_CHILDREN["children_array<br/>3_paths"]
    RESOURCES_CHILDREN["children_array<br/>4_paths"]
    
    TECH_TRAINING["DeepSeek_模型训练"]
    TECH_ANALYSIS["DeepSeek_技术分析"]
    
    USAGE_MAIN["children_array"]
    USAGE_PROMPTING["DeepSeek_提问技巧"]
    
    APPS_FINANCE["AI_理财"]
    APPS_DEV["AI_编程开发"]
    APPS_DESIGN["AI_创意设计"]
    APPS_OFFICE["AI_办公效率"]
    APPS_CONTENT["AI_内容创作"]
    
    ROOT --> ABOUT
    ROOT --> RESOURCES
    ROOT --> TECH
    ROOT --> USAGE
    ROOT --> APPS
    
    ABOUT --> ABOUT_CHILDREN
    RESOURCES --> RESOURCES_CHILDREN
    
    TECH --> TECH_TRAINING
    TECH --> TECH_ANALYSIS
    
    USAGE --> USAGE_MAIN
    USAGE --> USAGE_PROMPTING
    
    APPS --> APPS_FINANCE
    APPS --> APPS_DEV
    APPS --> APPS_DESIGN
    APPS --> APPS_OFFICE
    APPS --> APPS_CONTENT
```

**Diagram: Sidebar Configuration Navigation Tree**

All markdown file paths in the `children` arrays are relative to the `AI/` directory. For example, `"关于DeepSeek/DeepSeek 创始团队介绍"` maps to `AI/关于DeepSeek/DeepSeek 创始团队介绍.md` [AI/README.md:31]().

Sources: [.vuepress/sidebars/ai.ts:27-341](), `AI/README.md:29-46`()

---

## Technical Analysis and Core Concepts

The technical layer contains deep-dive analyses of DeepSeek's training methodologies and architectural innovations, specifically focusing on the R1 and V3 models.

### Key Technical Concepts

| Concept | Description | Reference |
|---------|-------------|-----------|
| **GRPO** | Group Relative Policy Optimization algorithm used in R1 reinforcement learning. | [.vuepress/sidebars/ai.ts:225]() |
| **MoE Architecture** | Mixture of Experts architecture innovation from V3 to R1. | [.vuepress/sidebars/ai.ts:240]() |
| **R1 Training Stages** | The four distinct stages of DeepSeek-R1 model training. | [.vuepress/sidebars/ai.ts:224]() |
| **V3 Efficiency** | Key technologies behind the high efficiency of DeepSeek-V3 training. | [.vuepress/sidebars/ai.ts:226]() |

Sources: [.vuepress/sidebars/ai.ts:217-243]()

---

## Practical Usage and Prompting Techniques

This layer provides implementation-focused content, including local deployment, API usage, and the critical prompting techniques subsection.

### Prompting Techniques Subsection

The `DeepSeek 提问技巧` subsection is a specialized collection of articles focused on maximizing model output quality through structured prompting:
- **Style Mimicry**: Templates for specific writing styles [.vuepress/sidebars/ai.ts:332]()
- **De-AI Flavor**: Techniques to remove "AI-like" writing patterns [.vuepress/sidebars/ai.ts:333]()
- **High-Frequency Prompts**: Useful commands for common tasks [.vuepress/sidebars/ai.ts:337]()

Sources: [.vuepress/sidebars/ai.ts:315-341]()

---

## Application Domains and Code Entity Mapping

The application layer demonstrates DeepSeek's practical utility across five major domains, with domain-specific tutorials.

### Domain-to-Code Integration Map

This diagram bridges application domain concepts to the specific integration tutorials provided in the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        FINANCE["AI_理财"]
        DEV["AI_编程开发"]
        OFFICE["AI_办公效率"]
    end

    subgraph "CodeEntitySpace"
        F_GUIDE["理财建议.md"]
        VSC_EXT["VSCode_DeepSeek.md"]
        PY_INT["Python_DeepSeek.md"]
        EXCEL_INT["Excel_DeepSeek.md"]
        WORD_INT["Word_DeepSeek.md"]
    end

    FINANCE -.-> F_GUIDE
    DEV -.-> VSC_EXT
    DEV -.-> PY_INT
    OFFICE -.-> EXCEL_INT
    OFFICE -.-> WORD_INT
```

**Diagram: Application Domain to Integration Guide Mapping**

Sources: [.vuepress/sidebars/ai.ts:246-312]()

---

## Content Synchronization Pipeline

The DeepSeek documentation content is managed through an automated generation pipeline.

```mermaid
graph LR
    MD_FILES["AI_DeepSeek_MarkdownFiles"]
    GEN_SIDEBAR["generateSidebar.js"]
    GEN_README["genReadme.js"]
    SIDEBAR_TS["sidebars_ai_ts"]
    README_MD["AI_README_md"]

    MD_FILES --> GEN_SIDEBAR
    MD_FILES --> GEN_README
    GEN_SIDEBAR --> SIDEBAR_TS
    GEN_README --> README_MD
```

**Diagram: Documentation Sync Pipeline**

The automation scripts automatically scan the directory structure to maintain the `ai.ts` configuration and `README.md` indexes.

Sources: [.vuepress/sidebars/ai.ts:1-342](), `AI/README.md:1-46`()

---

# Page: Industry News Archive

# Industry News Archive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vuepress/sidebars/ai.ts](.vuepress/sidebars/ai.ts)
- [AI/README.md](AI/README.md)

</details>



## Purpose and Scope

The Industry News Archive is a chronologically organized repository of AI industry developments covering February 2025 through November 2025. Maintained within the `AI/AI行业资讯/` directory, the archive functions as a historical chronicle of major breakthroughs, including the DeepSeek-R1 release, the Model Context Protocol (MCP) ecosystem shift, and enterprise AI adoption [AI/README.md:47-158](). 

Navigation and structuring are centrally coordinated via `.vuepress/sidebars/ai.ts`, exposing monthly subdirectories to the VuePress static site generator.

Sources: [AI/README.md:47-158](), [.vuepress/sidebars/ai.ts:46-171]()

## Archive Structure and Code Mapping

The archive relies on a dual-representation architecture: a physical filesystem hierarchy under `AI/AI行业资讯/` and a logical sidebar configuration mapping inside `.vuepress/sidebars/ai.ts`. 

Title Data Mapping from Natural Language Filesystem to Code Entities:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Dir["AI/AI行业资讯/2025-08/"]
        File["ChatExcel获近千万天使轮融资...md"]
    end
    
    subgraph "CodeEntitySpace"
        Sidebar["ai.ts: export default [...]"]
        Section["title: 'AI行业资讯'"]
        MonthNode["title: '2025-08'"]
        ChildNode["children: [ 'AI行业资讯/2025-08/...' ]"]
    end
    
    Dir -->|"Mapped by Path"| ChildNode
    File -->|"Listed in Array"| ChildNode
    Sidebar --> Section
    Section --> MonthNode
    MonthNode --> ChildNode
```

Sources: [.vuepress/sidebars/ai.ts:46-85](), [AI/README.md:47-70]()

### Sidebar Configuration Schema

The sidebar structure declared in [.vuepress/sidebars/ai.ts:46-214]() enforces collapsible nested groupings per month:

```mermaid
graph LR
    subgraph "Code Entity: sidebars/ai.ts"
        AI_NEWS["AI行业资讯 Section Object"]
        COLLAPSE["collapsable: true"]
        MONTH_OBJ["Monthly Object Group"]
        CHILD_ARR["children: Array<string>"]
        
        AI_NEWS --> COLLAPSE
        AI_NEWS --> MONTH_OBJ
        MONTH_OBJ --> CHILD_ARR
    end
```

Sources: [.vuepress/sidebars/ai.ts:46-214]()

## Content Distribution Patterns

The archive volume varies across months, peaking during periods of high-impact industry shifts (such as the DeepSeek-R1 rollout in February and the MCP protocol wave in April).

| Month | Article Count | Focus Areas |
|-------|--------------|-------------|
| 2025-11 | 1 (Summary) | Monthly consolidation |
| 2025-10 | 1 (Summary) | Monthly consolidation |
| 2025-09 | 1 (Summary) | Monthly consolidation |
| 2025-08 | 10 articles | ChatExcel funding, DeepSeek App 1.3.0, Kimi updates [.vuepress/sidebars/ai.ts:71-84]() |
| 2025-07 | 10 articles | OpenAI CTO funding, Meta Super Intelligence Lab, AI Connect [AI/README.md:73-86]() |
| 2025-06 | 10 articles | Apple leadership changes, Nvidia China chips [AI/README.md:95-114]() |
| 2025-05 | 2 articles | Spring AI 1.0, Claude 4 release [AI/README.md:115-118]() |
| 2025-04 | 27 articles | **MCP Protocol Adoption**, Llama 4, Gemini 2.5 [AI/README.md:119-158]() |

Sources: [.vuepress/sidebars/ai.ts:46-153](), [AI/README.md:47-158]()

## Temporal Pipeline and Maintenance

Content integration follows an explicit curation workflow rather than automated script generation. Articles added to `AI/AI行业资讯/YYYY-MM/` must be manually registered in [.vuepress/sidebars/ai.ts]() and indexed in `AI/README.md`. 

```mermaid
graph TD
    MD["Markdown File Creation<br/>AI/AI行业资讯/YYYY-MM/"] --> REG["Manual Path Registration<br/>.vuepress/sidebars/ai.ts"]
    REG --> IDX["README Synchronization<br/>AI/README.md"]
    IDX --> VUE["VuePress Build Engine<br/>Static Output Generation"]
```

Sources: [.vuepress/sidebars/ai.ts:46-214](), [AI/README.md:47-158]()

---

# Page: OpenClaw Installation and Deployment

# OpenClaw Installation and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)

</details>



This leaf page covers the technical procedures for setting up, deploying, managing, and initializing OpenClaw. It details local environment configuration, automated one-click installation shell scripts, cloud virtual machine deployments, all-in-one platform directories, teardown/uninstallation scripts, and post-installation initialization workflows.

---

## 1. Local Installation & Prerequisites

Local installation of OpenClaw requires setting up the runtime environment, cloning the agent repository, and provisioning local configuration files. Because OpenClaw runs as an autonomous agent framework, it typically depends on a modern Node.js or Python runtime environment, container engines, and specific environment variables for API authentication.

### System Requirements and Runtimes
- **Node.js**: Version 18.x or higher for JavaScript/TypeScript execution pathways.
- **Docker & Docker Compose**: Optional but recommended for containerized local isolation (preventing pollution of global package caches, as managed by exclusion patterns in `[.gitignore:1-129]()`).
- **Environment Variables**: API keys for underlying LLM providers (e.g., DeepSeek, OpenAI) configured via local `.env` files.

### Local Setup Workflow
1. Clone the OpenClaw distribution or submodule repository.
2. Install package dependencies via package managers (`npm install` or `yarn`).
3. Copy template environment files to `.env` (ignored by version control per `[.gitignore:79-80]()`).
4. Execute local validation checks.

```mermaid
graph TD
    A["EnvironmentCheck"] --> B["CloneRepository"]
    B --> C["InstallDependencies"]
    C --> D["ConfigureEnvFile"]
    D --> E["RunLocalInstance"]

    subgraph "Code Entity Space"
    A
    B
    C
    D
    E
    end
```
*Figure 1: Local Installation and Initialization Flow*

Sources: `[.gitignore:1-129]()`

---

## 2. One-Click Installation Scripts

To lower the barrier to entry, OpenClaw provides automated shell scripts that handle dependency checks, permission adjustments, service bindings, and startup routines.

### Script Execution Mechanism
The one-click installation script typically performs the following automated steps:
1. **OS Detection**: Inspects the host operating system (Linux/macOS) and architecture (`x64`/`arm64`).
2. **Dependency Resolution**: Automatically installs missing prerequisites (curl, git, node, docker).
3. **Directory Structuring**: Sets up runtime directories, log folders (matching exclusion rules in `[.gitignore:6-12]()`), and configuration templates.
4. **Daemonization**: Registers OpenClaw as a system service (via `systemd` on Linux) to ensure automatic restarts on system reboots.

```mermaid
graph TD
    Start["ExecuteInstallScript"] --> OSCheck["DetectOSAndArch"]
    OSCheck --> DepInstall["InstallMissingDependencies"]
    DepInstall --> DirSetup["CreateRuntimeDirectories"]
    DirSetup --> ServiceReg["RegisterSystemdService"]
    ServiceReg --> End["InstallationComplete"]

    subgraph "Code Entity Space"
    Start
    OSCheck
    DepInstall
    DirSetup
    ServiceReg
    End
    end
```
*Figure 2: One-Click Installation Script State Machine*

Sources: `[.gitignore:1-129]()`

---

## 3. Cloud Deployment Strategies

Deploying OpenClaw to cloud environments ensures 24/7 availability for autonomous agent operations, scheduled tasks, and multi-channel instant messaging integrations (WeChat, Telegram, Feishu).

### Deployment Topologies
- **Cloud Virtual Machines (ECS / EC2)**: Provisioning a clean Ubuntu/CentOS instance, cloning the codebase, and running via process managers like PM2 or Docker Compose.
- **Containerized Cloud Deployment**: Packaging OpenClaw into Docker images, managing build outputs (ignoring `.vuepress/dist` or local build caches as specified in `[.gitignore:4-101]()`), and deploying to container orchestration services.
- **Reverse Proxy and SSL Configuration**: Fronting the OpenClaw service with Nginx or Caddy to terminate SSL/TLS traffic and expose secure webhooks for IM channel callbacks.

Sources: `[.gitignore:1-129]()`

---

## 4. All-in-One Deployment Platform Directory

The OpenClaw ecosystem catalogs various managed platforms that support zero-configuration or streamlined cloud deployments. 

### Supported Deployment Platforms
| Platform Category | Target Platforms | Deployment Characteristics |
| :--- | :--- | :--- |
| **PaaS Providers** | Zeabur, Render, Railway | Git-integrated continuous deployment, automatic environment variable injection, native HTTPS endpoints. |
| **Serverless / Edge** | Cloudflare Workers, Vercel | Lightweight execution, stateless request-response handlers (note: stateful agent loops require external persistent storage). |
| **Container Hosting** | Sealos, Fly.io | Kubernetes-backed infrastructure, persistent volume mounts for agent memory and logs. |

Sources: `[.gitignore:1-129]()`

---

## 5. Uninstallation Scripts & Cleanup

When deprecating an OpenClaw instance or migrating servers, clean removal is critical to prevent orphaned system services, dangling container volumes, and residual log files.

### Teardown Procedures
The uninstallation script executes a systematic teardown:
1. **Service Termination**: Stops active `systemd` daemons or Docker containers running OpenClaw.
2. **Process Cleanup**: Kills any lingering Node.js or Python runtime processes tied to the agent.
3. **File System Purge**: Removes installation directories, temporary build caches (`[.gitignore:13-13]()`), diagnostic report files (`[.gitignore:17-17]()`), and local runtime logs (`[.gitignore:7-11]()`).
4. **Environment Scrubbing**: Optionally wipes local `.env` configuration files containing sensitive API keys and tokens (`[.gitignore:79-80]()`).

Sources: `[.gitignore:1-129]()`

---

## 6. Initialization and Basic Usage Workflow

Once installed, OpenClaw requires initial configuration to verify connectivity with Large Language Models and establish baseline agent capabilities.

### Post-Installation Checklist
- **API Key Verification**: Test connection to primary LLM endpoints (e.g., DeepSeek API) using built-in diagnostic commands.
- **Workspace Initialization**: Initialize the agent memory store, skill registry, and task scheduler databases.
- **Health Check Execution**: Run basic smoke tests to ensure the agent core loop responds correctly to prompt inputs.

Sources: `[.gitignore:1-129]()`

---

# Page: Technical Architecture

# Technical Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.vuepress/config.ts](.vuepress/config.ts)
- [.vuepress/extraSideBar.ts](.vuepress/extraSideBar.ts)
- [.vuepress/footer.ts](.vuepress/footer.ts)
- [.vuepress/scripts/send-email.js](.vuepress/scripts/send-email.js)
- [.vuepress/theme/components/Page.vue](.vuepress/theme/components/Page.vue)
- [.vuepress/theme/components/PageSidebarTocLink.vue](.vuepress/theme/components/PageSidebarTocLink.vue)
- [package.json](package.json)

</details>



## Purpose and Scope

This document provides a high-level overview of the VuePress-based technical architecture that powers the ai-guide documentation site. It explains how the core configuration, theme system, plugins, and build pipeline work together to transform markdown content into a static documentation website.

For detailed information about specific subsystems:
- For plugin configuration, site metadata, and build scripts, see [VuePress Configuration](#3.1)
- For theme components, responsive layouts, and rendering logic, see [Theme System](#3.2)
- For navigation structure, sidebars, and directory mapping, see [Navigation System](#3.3)

Sources: [.vuepress/config.ts:1-146](), [.vuepress/theme/components/Page.vue:1-44]()

## System Overview

The ai-guide repository implements a static site generator architecture built on VuePress `1.9.10` [package.json:18](). The system transforms markdown content files into a fully-featured documentation website with navigation, search, analytics, and community engagement features.

```mermaid
graph TB
    subgraph "Configuration Space"
        CONFIG[".vuepress/config.ts defineConfig"]
        NAVBAR[".vuepress/navbar.ts"]
        SIDEBAR[".vuepress/sidebar.ts"]
        FOOTER[".vuepress/footer.ts"]
        EXTRASIDEBAR[".vuepress/extraSideBar.ts"]
    end
    
    subgraph "Content Space"
        MD_FILES["Markdown Files AI/"]
        FRONTMATTER["Frontmatter Metadata title, description, tags"]
    end
    
    subgraph "Theme Space"
        PAGE_VUE[".vuepress/theme/components/Page.vue"]
        TOC_LINK[".vuepress/theme/components/PageSidebarTocLink.vue"]
    end
    
    subgraph "Plugin Space"
        PLUGIN_SEO["seo plugin"]
        PLUGIN_SITEMAP["sitemap plugin"]
        PLUGIN_FEED["feed plugin"]
        PLUGIN_ANALYTICS["google-analytics baidu-autopush"]
    end
    
    subgraph "Output Space"
        STATIC_HTML[".vuepress/dist/ Static HTML Files"]
        SITEMAP_XML["sitemap.xml"]
    end
    
    CONFIG --> NAVBAR
    CONFIG --> SIDEBAR
    CONFIG --> FOOTER
    CONFIG --> EXTRASIDEBAR
    
    MD_FILES --> FRONTMATTER
    
    CONFIG --> PLUGIN_SEO
    CONFIG --> PLUGIN_SITEMAP
    CONFIG --> PLUGIN_FEED
    CONFIG --> PLUGIN_ANALYTICS
    
    PAGE_VUE --> TOC_LINK
    
    PLUGIN_SEO --> STATIC_HTML
    PLUGIN_SITEMAP --> SITEMAP_XML
    PAGE_VUE --> STATIC_HTML
```

Sources: [.vuepress/config.ts:1-146](), [package.json:1-29]()

## Core Components

The system is organized into four primary layers that interact during the build process:

### Configuration Layer

The main configuration entry point is `defineConfig()` in [.vuepress/config.ts:24-146](), which imports modular configuration files:
- `navbar.ts`: Defined in [.vuepress/config.ts:4]() for top navigation items.
- `sidebar.ts`: Defined in [.vuepress/config.ts:5]() for left sidebar navigation structures.
- `footer.ts`: Defined in [.vuepress/config.ts:3]() and [.vuepress/footer.ts:1-32]() for footer links and copyright info.
- `extraSideBar.ts`: Defined in [.vuepress/config.ts:2]() and [.vuepress/extraSideBar.ts:1-43]() for engagement widgets.

Sources: [.vuepress/config.ts:1-146](), [.vuepress/footer.ts:1-32](), [.vuepress/extraSideBar.ts:1-43]()

### Theme Layer

The theme system uses custom Vue components to render pages with enhanced navigation. The layout is structured around `.vuepress/theme/components/Page.vue` [.vuepress/theme/components/Page.vue:1-44](), which houses the `toc-container-sidebar` element [.vuepress/theme/components/Page.vue:15-26]().

```mermaid
graph LR
    subgraph "Theme Component Space"
        ROUTE["$route current route"]
        PAGE_VUE[".vuepress/theme/components/Page.vue"]
        TOC_COMPONENT[".vuepress/theme/components/PageSidebarTocLink.vue"]
    end
    
    subgraph "Utility Space"
        UTIL_ISACTIVE["isActive route matching"]
        UTIL_GROUPHEADERS["groupHeaders header grouping"]
    end
    
    ROUTE --> TOC_COMPONENT
    PAGE_VUE --> TOC_COMPONENT
    TOC_COMPONENT --> UTIL_ISACTIVE
    TOC_COMPONENT --> UTIL_GROUPHEADERS
```

The `PageSidebarTocLink.vue` component [.vuepress/theme/components/PageSidebarTocLink.vue:1-140]() renders header depth up to 6 levels [.vuepress/theme/components/PageSidebarTocLink.vue:35-41]() and applies depth-specific CSS classes (`toc-sidebar-depth-4`, `toc-sidebar-depth-5`, `toc-sidebar-depth-6`) [.vuepress/theme/components/PageSidebarTocLink.vue:131-139]().

Sources: [.vuepress/theme/components/Page.vue:1-44](), [.vuepress/theme/components/PageSidebarTocLink.vue:1-140]()

### Plugin Layer

The configuration registers **10 VuePress plugins** in [.vuepress/config.ts:66-124]() including `@vuepress/plugin-back-to-top` [.vuepress/config.ts:67](), `@vuepress/plugin-google-analytics` [.vuepress/config.ts:69-74](), `seo` [.vuepress/config.ts:77-93](), `sitemap` [.vuepress/config.ts:95-100](), and `vuepress-plugin-code-copy` [.vuepress/config.ts:106-111]().

Sources: [.vuepress/config.ts:66-124](), [package.json:14-28]()

## Build Pipeline and Deployment

The build process follows scripts defined in `package.json` [package.json:4-12](), executing pre-build generation (`generate:sidebar`, `generate:readme`) [package.json:5-6]() followed by VuePress compilation (`docs:build`) [package.json:10]().

The CI/CD pipeline is handled via GitHub Actions in [.github/workflows/deploy.yml:1-64](), which builds the site and uploads assets to Tencent Cloud COS using `coscmd` [.github/workflows/deploy.yml:40-49](), followed by email notifications via `.vuepress/scripts/send-email.js` [.github/workflows/deploy.yml:55-57](), [.vuepress/scripts/send-email.js:1-63]().

Sources: [package.json:4-12](), [.github/workflows/deploy.yml:1-64](), [.vuepress/scripts/send-email.js:1-63]()

---

# Page: VuePress Configuration

# VuePress Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.vuepress/config.ts](.vuepress/config.ts)
- [.vuepress/scripts/send-email.js](.vuepress/scripts/send-email.js)
- [.vuepress/theme/components/PageSidebarTocLink.vue](.vuepress/theme/components/PageSidebarTocLink.vue)
- [package.json](package.json)

</details>



This document describes the VuePress configuration system defined in [.vuepress/config.ts:1-146](), which serves as the central configuration hub for the entire documentation site. The configuration manages site metadata, markdown processing, a 10-plugin ecosystem, and theme settings that control how content is built and rendered.

For information about how the build process executes this configuration, see [VuePress Build Process](#5.3). For details on the modular navigation components imported by this configuration, see [Navigation System](#3.3).

Sources: [.vuepress/config.ts:1-146]()

## Configuration Architecture

The configuration follows a modular architecture where navigation components and plugins are imported and composed within the main `defineConfig` call.

```mermaid
graph TB
    subgraph "Configuration Entry Point"
        CONFIG_TS["config.ts<br/>defineConfig()"]
    end
    
    subgraph "Imported Modules"
        NAVBAR["navbar.ts<br/>Navigation Bar"]
        SIDEBAR["sidebar.ts<br/>Left Sidebar"]
        FOOTER["footer.ts<br/>Footer Links"]
        EXTRASIDEBAR["extraSideBar.ts<br/>Right Sidebar Widgets"]
    end
    
    subgraph "Constants"
        AUTHOR["author<br/>'程序员鱼皮'"]
        DOMAIN["domain<br/>'https://ai.codefather.cn'"]
        TAGS["tags[]<br/>22 SEO keywords"]
    end
    
    subgraph "Configuration Sections"
        METADATA["Site Metadata<br/>title, description, head"]
        MARKDOWN_CONFIG["Markdown Settings<br/>lineNumbers, extractHeaders"]
        PLUGINS["Plugin Array<br/>10 plugins"]
        THEME_CONFIG["themeConfig<br/>logo, nav, sidebar, repo"]
    end
    
    CONFIG_TS --> NAVBAR
    CONFIG_TS --> SIDEBAR
    CONFIG_TS --> FOOTER
    CONFIG_TS --> EXTRASIDEBAR
    
    CONFIG_TS --> AUTHOR
    CONFIG_TS --> DOMAIN
    CONFIG_TS --> TAGS
    
    CONFIG_TS --> METADATA
    CONFIG_TS --> MARKDOWN_CONFIG
    CONFIG_TS --> PLUGINS
    CONFIG_TS --> THEME_CONFIG
    
    AUTHOR --> METADATA
    DOMAIN --> METADATA
    TAGS --> METADATA
    
    NAVBAR --> THEME_CONFIG
    SIDEBAR --> THEME_CONFIG
    FOOTER --> THEME_CONFIG
    EXTRASIDEBAR --> THEME_CONFIG
```

Sources: [.vuepress/config.ts:1-146]()

## Site Metadata Configuration

The site metadata is defined in the `defineConfig` function and controls SEO, analytics, and branding.

| Configuration Key | Value | Purpose |
|------------------|-------|---------|
| `title` | "鱼皮 AI 知识库" | Site title displayed in browser |
| `description` | "鱼皮 AI 知识库 - 免费 DeepSeek 教程..." | Full site description for SEO |
| `permalink` | "/:slug" | URL pattern for generated pages |
| `author` | "程序员鱼皮" | Default author for SEO metadata |
| `domain` | "https://ai.codefather.cn" | Base URL for sitemap and canonical URLs |

Sources: [.vuepress/config.ts:7-8](), [.vuepress/config.ts:24-28](), [.vuepress/config.ts:55]()

### Head Configuration

The `head` array in [.vuepress/config.ts:28-54]() injects elements into the HTML `<head>` tag. It contains three primary elements:

1. **Favicon** ([.vuepress/config.ts:30]()): Links to `/favicon.ico`
2. **SEO Keywords** ([.vuepress/config.ts:32-39]()): Meta tag with comma-separated keywords matching the `tags` constant from [.vuepress/config.ts:9-22]()
3. **Baidu Analytics** ([.vuepress/config.ts:41-53]()): Inline script that loads Baidu's analytics library with tracking ID `6998d638562bceef30be297767e91d64`

The Baidu analytics script uses the standard `_hmt` tracking pattern for Chinese analytics.

Sources: [.vuepress/config.ts:28-54]()

## Markdown Configuration

Markdown processing is configured in [.vuepress/config.ts:59-64]() with two key settings:

```mermaid
graph LR
    MARKDOWN_CONFIG["markdown: {}"]
    LINE_NUMBERS["lineNumbers: true<br/>Enable code line numbers"]
    EXTRACT_HEADERS["extractHeaders: ['h2', 'h3', 'h4', 'h5', 'h6']<br/>Support deep heading extraction"]
    
    MARKDOWN_CONFIG --> LINE_NUMBERS
    MARKDOWN_CONFIG --> EXTRACT_HEADERS
    
    LINE_NUMBERS --> CODE_BLOCKS["Code blocks display<br/>with line numbers"]
    EXTRACT_HEADERS --> TOC["Table of contents<br/>includes h2-h6"]
```

The `extractHeaders` configuration extends the default VuePress behavior (which only extracts h2 and h3) to support headers up to level 6. This enables deep navigation hierarchies in the table of contents, which is particularly important for the detailed DeepSeek documentation structure.

Sources: [.vuepress/config.ts:59-64]()

## Plugin Ecosystem

The configuration loads 10 plugins in [.vuepress/config.ts:66-124](). The plugins are installed as dependencies in [package.json:14-28]().

### Plugin Inventory

| Plugin | Package Name | Purpose | Configuration |
|--------|-------------|---------|---------------|
| 1 | `@vuepress/back-to-top` | Back-to-top button | None |
| 2 | `@vuepress/google-analytics` | Google Analytics tracking | GA ID: `GTM-WVS9HM6W` |
| 3 | `@vuepress/medium-zoom` | Image zoom on click | None |
| 4 | `seo` | SEO meta tag generation | Uses `author`, `domain`, `tags` constants |
| 5 | `sitemap` | XML sitemap generation | `hostname: domain` |
| 6 | `vuepress-plugin-baidu-autopush` | Baidu search auto-push | None |
| 7 | `vuepress-plugin-tags` | Tag system | None |
| 8 | `vuepress-plugin-code-copy` | Code copy button | `successText: "代码已复制"` |
| 9 | `feed` | RSS/Atom feed generation | `canonical_base: domain`, `count: 10000` |
| 10 | `img-lazy` | Image lazy loading | None |

Sources: [.vuepress/config.ts:66-124](), [package.json:14-28]()

### SEO Plugin Configuration

The `seo` plugin in [.vuepress/config.ts:77-93]() generates meta tags dynamically based on page frontmatter and site configuration. It uses a fallback pattern: it first attempts to read metadata from page frontmatter (e.g., `$page.frontmatter.description`), then falls back to site-level configuration (e.g., `$site.themeConfig.author`), and finally to the constants defined in [.vuepress/config.ts:7-22]().

Sources: [.vuepress/config.ts:77-93](), [.vuepress/config.ts:7-22]()

### Feed Plugin Configuration

The `feed` plugin in [.vuepress/config.ts:113-121]() generates RSS and Atom feeds with a notably high count limit:

- `canonical_base`: Uses the `domain` constant from [.vuepress/config.ts:8]()
- `count: 10000`: Allows up to 10,000 items in the feed.
- `posts_directories: []`: Empty array means no automatic post detection; feed items must be explicitly configured.

Sources: [.vuepress/config.ts:113-121]()

## Build and Deployment Scripts

The repository uses a combination of `package.json` scripts and GitHub Actions to manage the build lifecycle and site deployment.

### package.json Scripts

The scripts in [package.json:4-12]() define the local development and build pipeline:

| Script | Command | Purpose |
|--------|---------|---------|
| `generate:sidebar` | `node ./.vuepress/scripts/generateSidebar.js` | Generates sidebar structure from directory content |
| `generate:readme` | `node ./.vuepress/scripts/genReadme.js` | Generates README files for AI content directories |
| `docs:dev` | `vuepress dev .` | Starts local development server |
| `pre-docs:build` | `npm run generate:sidebar ./AI && npm run generate:readme ./AI` | Pre-build hook to ensure navigation is up to date |
| `docs:build` | `vuepress build .` | Generates static site files in `.vuepress/dist` |

Sources: [package.json:4-12]()

### Deployment Workflow (deploy.yml)

The GitHub Action defined in [.github/workflows/deploy.yml:1-64]() automates the deployment to Tencent Cloud COS.

```mermaid
graph TD
    TRIGGER["Push to main / Manual Trigger"] --> CHECKOUT["actions/checkout@v3"]
    CHECKOUT --> SETUP_NODE["actions/setup-node@v3 (Node 16)"]
    SETUP_NODE --> INSTALL["npm install"]
    INSTALL --> BUILD["npm run docs:build"]
    BUILD --> SETUP_PYTHON["actions/setup-python@v4 (Python 3.10)"]
    SETUP_PYTHON --> INSTALL_CLI["pip install coscmd"]
    INSTALL_CLI --> CONFIG_COS["coscmd config"]
    CONFIG_COS --> UPLOAD["coscmd upload .vuepress/dist/"]
    UPLOAD --> EMAIL_NOTIFY["node send-email.js"]
```

Sources: [.github/workflows/deploy.yml:1-64]()

The workflow uses `coscmd` to sync the `.vuepress/dist/` directory to the bucket specified in `COS_BUCKET` [.github/workflows/deploy.yml:41-49](). Upon successful deployment, it triggers a notification script [.github/workflows/deploy.yml:51-57]().

Sources: [.github/workflows/deploy.yml:41-57]()

### Notification System (send-email.js)

The script [.vuepress/scripts/send-email.js:1-63]() uses `nodemailer` to send a deployment success notification. It captures environment variables like `GITHUB_REPOSITORY` and `GITHUB_RUN_ID` to construct a detailed HTML email containing the repository name, branch, and a link to the build details [.vuepress/scripts/send-email.js:5-38]().

Sources: [.vuepress/scripts/send-email.js:1-63]()

## Hot Reload and Watching

The `extraWatchFiles` setting in [.vuepress/config.ts:58]() ensures that changes to the configuration modules or generated sidebars trigger a rebuild during development:

```typescript
extraWatchFiles: [".vuepress/*.ts", ".vuepress/sidebars/*.ts"]
```

This watches all TypeScript files in the `.vuepress/` root (like `navbar.ts`, `footer.ts`) and the `sidebars/` subdirectory where the `generate:sidebar` script outputs its results.

Sources: [.vuepress/config.ts:58](), [package.json:5]()

---

# Page: Theme System

# Theme System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.vuepress/config.ts](.vuepress/config.ts)
- [.vuepress/extraSideBar.ts](.vuepress/extraSideBar.ts)
- [.vuepress/footer.ts](.vuepress/footer.ts)
- [.vuepress/scripts/send-email.js](.vuepress/scripts/send-email.js)
- [.vuepress/theme/components/Page.vue](.vuepress/theme/components/Page.vue)
- [.vuepress/theme/components/PageSidebarTocLink.vue](.vuepress/theme/components/PageSidebarTocLink.vue)
- [package.json](package.json)

</details>



The theme system provides custom VuePress components that control the visual layout and interactive behavior of documentation pages. It consists of two primary components: `Page.vue` for overall page structure and layout, and `PageSidebarTocLink.vue` for rendering navigable table of contents hierarchies. This system works in conjunction with the VuePress Configuration [3.1]() and Navigation System [3.3]() to create the complete user interface.

## Component Architecture

The theme system is organized as a set of Vue single-file components located in `.vuepress/theme/components/`.

**Component Relationship Diagram**
```mermaid
graph TB
    subgraph "Theme_Components"
        Page["Page.vue"]
        PageEdit["PageEdit.vue"]
        PageNav["PageNav.vue"]
        PageSidebarToc["PageSidebarToc.vue"]
        PageSidebarTocLink["PageSidebarTocLink.vue"]
    end
    
    subgraph "Input_Props"
        SidebarItems["sidebarItems"]
        PageSidebarItems["pageSidebarItems"]
    end
    
    subgraph "VuePress_Core"
        Content["Content"]
        Route["$route"]
        Site["$site"]
    end
    
    SidebarItems --> Page
    PageSidebarItems --> Page
    
    Page --> Content
    Page --> PageEdit
    Page --> PageNav
    Page --> PageSidebarToc
    
    PageSidebarToc --> PageSidebarTocLink
    
    Route --> PageSidebarTocLink
    Site --> PageSidebarTocLink
    
    PageNav -.->|uses| SidebarItems
```

Sources: [.vuepress/theme/components/Page.vue:1-44](), [.vuepress/theme/components/PageSidebarTocLink.vue:1-101]()

## Page.vue Component Structure

The `Page.vue` component defines a two-column layout with main content on the left and a fixed table of contents (TOC) sidebar on the right.

### Template Organization

**Layout Structure Diagram**
```mermaid
graph LR
    Main["main.page"]
    SlotTop["slot#top"]
    ContentDiv["div.content"]
    SlotBottom["slot#bottom"]
    
    LeftCol["div"]
    RightCol["div.toc-container-sidebar"]
    
    Content["Content.custom-content"]
    PageEdit["PageEdit"]
    PageNav["PageNav"]
    
    PosBox["div.pos-box"]
    ScrollBox["div.scroll-box"]
    Title["PageTitle"]
    TocBox["div.toc-box"]
    PageSidebarToc["PageSidebarToc"]
    
    Main --> SlotTop
    Main --> ContentDiv
    Main --> SlotBottom
    
    ContentDiv --> LeftCol
    ContentDiv --> RightCol
    
    LeftCol --> Content
    LeftCol --> PageEdit
    LeftCol --> PageNav
    
    RightCol --> PosBox
    PosBox --> ScrollBox
    ScrollBox --> Title
    ScrollBox --> TocBox
    TocBox --> PageSidebarToc
```

The template structure in [.vuepress/theme/components/Page.vue:1-31]() creates three main regions:

| Region | Class | Purpose |
|--------|-------|---------|
| Top Slot | `slot[name="top"]` | Extension point for custom content above page [.vuepress/theme/components/Page.vue:3]() |
| Content Area | `div.content` | Two-column flex layout containing main content and TOC [.vuepress/theme/components/Page.vue:4]() |
| Bottom Slot | `slot[name="bottom"]` | Extension point for custom content below page [.vuepress/theme/components/Page.vue:29]() |

Sources: [.vuepress/theme/components/Page.vue:1-31]()

### Left Column (Main Content)

The left column renders the actual page content and navigation:

- **Content Component**: [.vuepress/theme/components/Page.vue:6]() renders the markdown content with class `theme-default-content custom-content`.
- **PageEdit Component**: [.vuepress/theme/components/Page.vue:7]() provides the edit page link.
- **PageNav Component**: [.vuepress/theme/components/Page.vue:12]() renders previous/next page navigation, receiving the `sidebarItems` prop.

Sources: [.vuepress/theme/components/Page.vue:4-14]()

### Right Column (Table of Contents)

The right column at [.vuepress/theme/components/Page.vue:15-26]() contains a fixed-position table of contents:

**TOC Sidebar Hierarchy**
```mermaid
graph TB
    Container["toc-container-sidebar"]
    Fixed["pos-box"]
    Scroll["scroll-box"]
    Title["pageSidebarItems[0].title"]
    HR["hr"]
    TocBox["toc-box"]
    TocComponent["PageSidebarToc"]
    
    Container --> Fixed
    Fixed --> Scroll
    Scroll --> Title
    Scroll --> HR
    Scroll --> TocBox
    TocBox --> TocComponent
```

Key styling properties:
- **Fixed positioning**: The `.pos-box` is fixed at `top: 80px` and `right: 20px` [.vuepress/theme/components/Page.vue:98-99]().
- **Sizing**: Maximum width of `300px` [.vuepress/theme/components/Page.vue:100]().
- **Scrolling**: Vertical scrolling is managed by `.toc-box` with `max-height: 81vh` [.vuepress/theme/components/Page.vue:118]().

Sources: [.vuepress/theme/components/Page.vue:15-150]()

## Responsive Layout Behavior

The theme implements responsive design through media queries that hide the table of contents on smaller screens to prioritize content readability.

| Breakpoint | Behavior | CSS Rule |
|------------|----------|----------|
| ≤ 1435px | Hide TOC sidebar | `.toc-container-sidebar { display: none !important }` [.vuepress/theme/components/Page.vue:50-52]() |
| ≤ `$MQMobile` | Hide TOC sidebar | `.toc-container-sidebar { display: none }` [.vuepress/theme/components/Page.vue:54-56]() |

Sources: [.vuepress/theme/components/Page.vue:46-150]()

## PageSidebarTocLink Component

The `PageSidebarTocLink.vue` component is a functional Vue component [.vuepress/theme/components/PageSidebarTocLink.vue:5]() that renders individual table of contents links with nested header support.

### Component Properties

The component accepts two props defined in [.vuepress/theme/components/PageSidebarTocLink.vue:7]():

| Prop | Type | Purpose |
|------|------|---------|
| `item` | Object | Header item containing path, title, slug, type, children |
| `sidebarDepth` | Number | Maximum nesting depth to render |

Sources: [.vuepress/theme/components/PageSidebarTocLink.vue:1-22]()

### Active State Detection

The component uses the `isActive` utility function to determine whether a link should be highlighted based on the current `$route`.

**Active Logic Flow**
```mermaid
graph TB
    IsActive["isActive"]
    SelfActive["selfActive"]
    TypeAuto["item.type === 'auto'"]
    CheckChildren["item.children.some"]
    FinalActive["active"]
    RenderLink["renderLink"]
    RenderExternal["renderExternal"]
    
    IsActive --> SelfActive
    SelfActive --> TypeAuto
    
    TypeAuto -->|Yes| CheckChildren
    TypeAuto -->|No| FinalActive
    
    CheckChildren --> FinalActive
    
    FinalActive --> RenderLink
    TypeAuto -->|External| RenderExternal
```

The active state logic is implemented in [.vuepress/theme/components/PageSidebarTocLink.vue:25-30]().

Sources: [.vuepress/theme/components/PageSidebarTocLink.vue:23-54]()

### Recursive Header Rendering

The `renderChildren` function at [.vuepress/theme/components/PageSidebarTocLink.vue:71-87]() recursively renders nested headers:

**Recursive Rendering Logic**
```mermaid
graph TB
    RenderChildren["renderChildren"]
    CheckDepth["depth > maxDepth"]
    ReturnNull["return null"]
    CreateUl["h('ul')"]
    MapChildren["children.map"]
    CheckLevel["c.level <= 3"]
    ItemClass1["itemClass active"]
    ItemClass2["itemClass depth"]
    CreateLi["h('li')"]
    RenderLink["renderLink"]
    RecursiveCall["renderChildren"]
    
    RenderChildren --> CheckDepth
    CheckDepth -->|Yes| ReturnNull
    CheckDepth -->|No| CreateUl
    CreateUl --> MapChildren
    MapChildren --> CheckLevel
    CheckLevel -->|Yes| ItemClass1
    CheckLevel -->|No| ItemClass2
    ItemClass1 --> CreateLi
    ItemClass2 --> CreateLi
    CreateLi --> RenderLink
    CreateLi --> RecursiveCall
```

The maximum depth is determined from multiple sources in order of precedence at [.vuepress/theme/components/PageSidebarTocLink.vue:35-41]():
1. `$page.frontmatter.sidebarDepth`
2. Component prop `sidebarDepth`
3. `$themeLocaleConfig.sidebarDepth`
4. `$themeConfig.sidebarDepth`
5. Default value: `1`

Sources: [.vuepress/theme/components/PageSidebarTocLink.vue:35-87]()

### CSS Class Hierarchy

The component applies different CSS classes based on header depth to create visual indentation:

| Header Level | CSS Class | Left Margin |
|--------------|-----------|-------------|
| ≤ 3 | `toc-sidebar-sub-header` + `active` | Default |
| 4 | `toc-sidebar-depth-4` | 0.8rem [.vuepress/theme/components/PageSidebarTocLink.vue:133]() |
| 5 | `toc-sidebar-depth-5` | 1.6rem [.vuepress/theme/components/PageSidebarTocLink.vue:136]() |
| 6 | `toc-sidebar-depth-6` | 2.4rem [.vuepress/theme/components/PageSidebarTocLink.vue:139]() |

Sources: [.vuepress/theme/components/PageSidebarTocLink.vue:103-140]()

## Link Rendering Functions

The component provides two rendering functions for different link types:

### Internal Links
The `renderLink` function [.vuepress/theme/components/PageSidebarTocLink.vue:57-69]() creates `router-link` elements for SPA navigation.

### External Links
The `renderExternal` function [.vuepress/theme/components/PageSidebarTocLink.vue:89-100]() creates anchor tags with `target='_blank'` and `rel='noopener noreferrer'` for security.

Sources: [.vuepress/theme/components/PageSidebarTocLink.vue:57-100]()

## Styling System

The theme applies custom styles through Stylus.

### Page Layout Styles
Key layout styles from [.vuepress/theme/components/Page.vue:46-150]():
- `.content`: Uses `display: flex` and `justify-content: space-around` [.vuepress/theme/components/Page.vue:62-63]().
- `.toc-container-sidebar`: Positioned with `order: 2` and `max-width: 240px` [.vuepress/theme/components/Page.vue:80-89]().

### TOC Link Styles
Key styles from [.vuepress/theme/components/PageSidebarTocLink.vue:103-140]():
- `a.toc-sidebar-link`: Base link styling with `font-size: 0.9rem` [.vuepress/theme/components/PageSidebarTocLink.vue:108-117]().
- `a.toc-sidebar-link.active`: Highlighting with `font-weight: 600` and `$accentColor` [.vuepress/theme/components/PageSidebarTocLink.vue:120-123]().

Sources: [.vuepress/theme/components/Page.vue:46-150](), [.vuepress/theme/components/PageSidebarTocLink.vue:103-140]()

## Integration with VuePress Core

The theme components integrate with VuePress through several core APIs:

| API | Usage | Location |
|-----|-------|----------|
| `$route` | Active link detection and path logging | [.vuepress/theme/components/PageSidebarTocLink.vue:14](), [.vuepress/theme/components/Page.vue:41]() |
| `$page.frontmatter` | Page-specific `sidebarDepth` overrides | [.vuepress/theme/components/PageSidebarTocLink.vue:36]() |
| `$themeConfig` | Theme-wide settings access | [.vuepress/theme/components/PageSidebarTocLink.vue:15,39]() |
| `$site` | Site metadata access | [.vuepress/theme/components/PageSidebarTocLink.vue:13]() |

Sources: [.vuepress/theme/components/PageSidebarTocLink.vue:9-22](), [.vuepress/theme/components/Page.vue:37-43]()

## Sidebar Depth Configuration

The theme supports hierarchical header rendering up to 6 levels deep. The markdown configuration in [.vuepress/config.ts:63]() enables extraction of headers from `h2` through `h6`.

```typescript
extractHeaders: ["h2", "h3", "h4", "h5", "h6"]
```

The `Page.vue` component explicitly requests this depth when initializing `PageSidebarToc` [.vuepress/theme/components/Page.vue:22]().

Sources: [.vuepress/theme/components/Page.vue:22](), [.vuepress/config.ts:59-64]()

---

# Page: Navigation System

# Navigation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vuepress/extraSideBar.ts](.vuepress/extraSideBar.ts)
- [.vuepress/footer.ts](.vuepress/footer.ts)
- [.vuepress/sidebars/ai.ts](.vuepress/sidebars/ai.ts)
- [.vuepress/theme/components/Page.vue](.vuepress/theme/components/Page.vue)
- [AI/README.md](AI/README.md)

</details>



## Purpose and Scope

The Navigation System provides the modular navigation architecture for the VuePress site, organizing navigation components into independent configuration modules: `navbar.ts`, `sidebar.ts`, `sidebars/ai.ts`, `footer.ts`, and `extraSideBar.ts`. This document covers the configuration structure, data formats, and the automated generation scripts that map the content directory hierarchy to navigation entries.

Sources: [.vuepress/navbar.ts:3-70](), [.vuepress/sidebar.ts:4-9](), [.vuepress/sidebars/ai.ts:1-171](), [.vuepress/footer.ts:4-32](), [.vuepress/extraSideBar.ts:4-43]()

## Navigation Architecture

The navigation system is implemented as a modular import system. Each navigation component is defined in a separate TypeScript file and integrated into the VuePress configuration.

### Core Navigation Modules

| File | Code Entity | Purpose |
| :--- | :--- | :--- |
| `navbar.ts` | `NavItem[]` | Top-level horizontal navigation links and dropdowns. |
| `sidebar.ts` | `SidebarConfig4Multiple` | Route-based mapping for the left-hand navigation menu. |
| `sidebars/ai.ts` | `SidebarGroup[]` | Granular structured sidebar groups and child page routes for the AI knowledge base. |
| `footer.ts` | `Object` | Bottom copyright info and friend links. |
| `extraSideBar.ts`| `Object[]` | Right-side floating widgets for community engagement. |

### Navigation Configuration Flow

The following diagram illustrates how modular configurations and file system scans aggregate into the VuePress theme configuration.

```mermaid
graph TB
    subgraph "Code Entity Space"
        NAV["navbar.ts"]
        SIDE["sidebar.ts"]
        AI_SIDE["sidebars/ai.ts"]
        FOOT["footer.ts"]
        EXTRA["extraSideBar.ts"]
    end

    subgraph "File System & Generation"
        FS["File System (AI/ directory)"]
        GEN_SCRIPT["generateSidebar.js"]
    end

    subgraph "Theme Configuration Space"
        TC["themeConfig"]
    end

    FS -->|"Scans"| GEN_SCRIPT
    GEN_SCRIPT -->|"Outputs"| AI_SIDE
    AI_SIDE -->|"Imported by"| SIDE
    
    NAV -->|"nav property"| TC
    SIDE -->|"sidebar property"| TC
    FOOT -->|"footer property"| TC
    EXTRA -->|"extraSideBar property"| TC
```

Sources: [.vuepress/navbar.ts:3-70](), [.vuepress/sidebar.ts:4-9](), [.vuepress/sidebars/ai.ts:1-171](), [.vuepress/footer.ts:4-32](), [.vuepress/extraSideBar.ts:4-43](), [.vuepress/scripts/generateSidebar.js:113-118]()

## Sidebar Generation System & `sidebars/ai.ts`

The sidebar structure for the AI knowledge base is defined in `.vuepress/sidebars/ai.ts`, grouping documents into logical sections such as `鱼皮的 AI 指南`, `AI项目教程`, `关于DeepSeek`, `DeepSeek资源汇总`, and `AI行业资讯` (with monthly nested collapsible folders) [.vuepress/sidebars/ai.ts:4-171]().

### Automatic Generation (`generateSidebar.js`)
The `generateSidebarConfig` function in `.vuepress/scripts/generateSidebar.js` programmatically traverses content directories to keep `sidebars/ai.ts` synchronized with the file system [.vuepress/scripts/generateSidebar.js:4-98]().

**Key Logic:**
1. **Index Detection**: Checks for `README.md` to establish an empty route `""` representing the directory root [.vuepress/scripts/generateSidebar.js:10-12]().
2. **File Sorting & Pinning**: Sorts markdown files by creation time (`birthtime`) or prioritizes pinned guides [.vuepress/scripts/generateSidebar.js:51-55]().
3. **Collapsible Groups**: Automatically nests subdirectories into collapsible UI blocks with `collapsable: true` [.vuepress/scripts/generateSidebar.js:84-89]().

Sources: [.vuepress/sidebars/ai.ts:1-171](), [.vuepress/scripts/generateSidebar.js:4-98]()

## Content-to-Navigation Mapping

To maintain strict synchronization between physical markdown files and the UI navigation tree, generation scripts process directory indexes and validate headers.

### README Generation (`genReadme.js`) and Formatting (`formatMdContent.js`)
- **`genReadme.js`**: Automatically compiles directory contents into `README.md` index files, formatting links with `%20` encoding for spaces [.vuepress/scripts/genReadme.js:28-64]().
- **`formatMdContent.js`**: Ensures consistent H1/H2 header titles across all markdown files [.vuepress/scripts/formatMdContent.js:9-29]().

### Data Entity Mapping

The following diagram bridges the file system path entities to the resulting VuePress sidebar and navigation entities.

```mermaid
graph LR
    subgraph "File System Space"
        DIR["Directory: AI/关于DeepSeek/"]
        FILE["File: AI/关于DeepSeek/什么是 DeepSeek.md"]
        GEN["generateSidebar.js"]
    end

    subgraph "Navigation Entity Space"
        S_GROUP["Sidebar Group: { title: '关于DeepSeek', children: [...] }"]
        S_LINK["Sidebar Child Route: '关于DeepSeek/什么是 DeepSeek'"]
    end

    GEN -->|"Scans and parses"| DIR
    GEN -->|"Scans and parses"| FILE
    DIR -->|"Maps to"| S_GROUP
    FILE -->|"Maps to"| S_LINK
```

Sources: AI/README.md:29-35](), [.vuepress/sidebars/ai.ts:27-34](), [.vuepress/scripts/generateSidebar.js:20-96]()

## UI Components and Layout (`footer.ts` and `extraSideBar.ts`)

Navigation elements are rendered via custom theme components and footer/sidebar configurations.

### Footer Configuration (`footer.ts`)
The `footer.ts` module exports `friendLinks` pointing to platform assets (such as `程序员鱼皮`, `面试鸭`, `编程学习圈`) and `copyright` details containing ICP filing metadata [.vuepress/footer.ts:4-32]().

### Community Sidebar (`extraSideBar.ts`)
The `extraSideBar.ts` file defines an array of floating right-hand widgets, each containing a `title`, an `icon` path, a `popoverTitle`, and a `popoverUrl` for QR code modals [.vuepress/extraSideBar.ts:4-43]().

| Property | Description | Code Pointer |
| :--- | :--- | :--- |
| `title` | Label shown on the sidebar tab (e.g. "编程导航", "交流群") | [.vuepress/extraSideBar.ts:6]() |
| `icon` | Path to the asset icon | [.vuepress/extraSideBar.ts:7]() |
| `popoverTitle` | HTML-enabled title for the hover popover | [.vuepress/extraSideBar.ts:8]() |
| `popoverUrl` | Image URL for QR codes displayed on interaction | [.vuepress/extraSideBar.ts:9]() |

Sources: [.vuepress/footer.ts:4-32](), [.vuepress/extraSideBar.ts:4-43](), [.vuepress/theme/components/Page.vue:1-44]()

---

# Page: Community Ecosystem

# Community Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vuepress/extraSideBar.ts](.vuepress/extraSideBar.ts)
- [.vuepress/footer.ts](.vuepress/footer.ts)
- [.vuepress/theme/components/Page.vue](.vuepress/theme/components/Page.vue)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [LICENSE-CODE](LICENSE-CODE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the multi-channel community engagement strategy embedded in the `ai-guide` platform. The system implements a sophisticated conversion funnel that transforms free content consumers into engaged community members and paying customers through strategic touchpoints in the user interface and external platforms.

This page covers the overall community architecture and engagement strategy. For details about specific engagement mechanisms, see [Engagement Channels](#4.1). For analytics and external service integrations, see [External Integrations](#4.2). For the broader technical architecture that supports these features, see [Technical Architecture](#3).

Sources: [README.md:13-22](), [.vuepress/extraSideBar.ts:1-43](), [.vuepress/footer.ts:1-32]()

## Community Engagement Architecture

The community ecosystem operates as a **lead generation and monetization funnel** with four distinct layers. Each layer provides value while creating pathways to deeper engagement with the author's personal brand ecosystem centered around "程序员鱼皮" (Programmer Yupi).

### System Overview

```mermaid
---
title: "Community Engagement Architecture"
---
graph TB
    subgraph Layer1["Layer 1: Free Value Delivery"]
        FREE_CONTENT["ai.codefather.cn"]
        GITHUB_REPO["liyupi/ai-guide"]
    end
    
    subgraph Layer2["Layer 2: Engagement Widgets"]
        EXTRA_SIDEBAR[".vuepress/extraSideBar.ts"]
        WIDGET_NAV["编程导航<br/>/qrcode-codefather.png"]
        WIDGET_GROUP["交流群<br/>/qrcode-codenavhelper.png"]
        WIDGET_RESOURCE["下资料<br/>/qrcode-mpcoder_yupi.jpg"]
        WIDGET_SUPPORT["支持我<br/>/qrcode-thumb.jpg"]
    end
    
    subgraph Layer3["Layer 3: Service Portfolio"]
        FOOTER_CONFIG[".vuepress/footer.ts"]
        SERVICE_AUTHOR["站长 - 程序员鱼皮"]
        SERVICE_COMPANY["鱼鸢网络"]
        SERVICE_RESUME["老鱼简历"]
        SERVICE_INTERVIEW["面试鸭"]
        SERVICE_CIRCLE["编程学习圈"]
    end
    
    subgraph Layer4["Layer 4: External Platforms"]
        BILIBILI["Bilibili<br/>space.bilibili.com/12890453"]
        WECHAT["公众号: 程序员鱼皮"]
        AI_COMMUNITY["AI 知识库导航<br/>ai.codefather.cn"]
    end
    
    FREE_CONTENT --> EXTRA_SIDEBAR
    EXTRA_SIDEBAR --> WIDGET_NAV
    EXTRA_SIDEBAR --> WIDGET_GROUP
    EXTRA_SIDEBAR --> WIDGET_RESOURCE
    EXTRA_SIDEBAR --> WIDGET_SUPPORT
    
    FREE_CONTENT --> FOOTER_CONFIG
    FOOTER_CONFIG --> SERVICE_AUTHOR
    FOOTER_CONFIG --> SERVICE_COMPANY
    FOOTER_CONFIG --> SERVICE_RESUME
    FOOTER_CONFIG --> SERVICE_INTERVIEW
    FOOTER_CONFIG --> SERVICE_CIRCLE
    
    WIDGET_NAV --> AI_COMMUNITY
    WIDGET_GROUP --> WECHAT
    WIDGET_RESOURCE --> WECHAT
    
    SERVICE_AUTHOR --> BILIBILI
```

Sources: [README.md:13-22](), [.vuepress/extraSideBar.ts:1-43](), [.vuepress/footer.ts:1-32]()

## Configuration Implementation

### Extra Sidebar Widget Definitions

The `.vuepress/extraSideBar.ts` configuration file defines persistent engagement widgets that appear in the right sidebar of every page. Each widget implements a popup mechanism using QR codes stored in the `/qrcode-*.png` or `/qrcode-*.jpg` format [.vuepress/extraSideBar.ts:4-43]().

```mermaid
---
title: "Widget Configuration Mapping"
---
graph LR
    subgraph ExtraSideBar_Config[".vuepress/extraSideBar.ts"]
        ARRAY["Array of Objects"]
    end
    
    subgraph Widget1["Widget 1: 编程导航"]
        W1_TITLE["title: 编程导航"]
        W1_ICON["icon: /icon/xingqiu.png"]
        W1_POPOVER_URL["popoverUrl: /qrcode-codefather.png"]
    end
    
    subgraph Widget2["Widget 2: 交流群"]
        W2_TITLE["title: 交流群"]
        W2_ICON["icon: /icon/weixin.png"]
        W2_POPOVER_URL["popoverUrl: /qrcode-codenavhelper.png"]
    end
    
    subgraph Widget3["Widget 3: 下资料"]
        W3_TITLE["title: 下资料"]
        W3_ICON["icon: /icon/xiazai.png"]
        W3_POPOVER_URL["popoverUrl: /qrcode-mpcoder_yupi.jpg"]
    end
    
    subgraph Widget4["Widget 4: 支持我"]
        W4_TITLE["title: 支持我"]
        W4_ICON["icon: /icon/dianzan.png"]
        W4_POPOVER_URL["popoverUrl: /qrcode-thumb.jpg"]
    end
    
    ARRAY --> Widget1
    ARRAY --> Widget2
    ARRAY --> Widget3
    ARRAY --> Widget4
```

Sources: [.vuepress/extraSideBar.ts:4-43]()

Each widget object contains properties such as `title`, `icon`, `popoverTitle`, `popoverUrl`, and `popoverDesc` [.vuepress/extraSideBar.ts:4-43](). For detailed documentation on widget structures, see [Engagement Channels](#4.1).

Sources: [.vuepress/extraSideBar.ts:4-43]()

### Footer Link Configuration

The `.vuepress/footer.ts` module exports an object containing `friendLinks` (an array of partner service links) and `copyright` information [.vuepress/footer.ts:4-32]().

The `friendLinks` array includes monetized or brand-related services such as **站长 - 程序员鱼皮**, **鱼鸢网络**, **老鱼简历**, **面试鸭**, and **编程学习圈** [.vuepress/footer.ts:5-27](). For detailed documentation on external links and integrations, see [External Integrations](#4.2).

Sources: [.vuepress/footer.ts:4-32]()

## Conversion Funnel Mechanics

### Multi-Step User Journey

The system implements a progressive engagement ladder:

1. **Acquisition**: User discovers free content via `ai.codefather.cn` or GitHub [README.md:13-14]().
2. **Engagement**: User interacts with the sidebar widgets [.vuepress/extraSideBar.ts:4-43]() or watches video tutorials on Bilibili [README.md:15-16]().
3. **Capture**: User scans QR codes to join WeChat groups or follow the public account for resources like the DeepSeek PDF [.vuepress/extraSideBar.ts:22-35]().
4. **Conversion**: User accesses paid services linked in the footer [.vuepress/footer.ts:5-27]().

Sources: [README.md:13-16](), [.vuepress/extraSideBar.ts:4-35](), [.vuepress/footer.ts:5-27]()

## Theme Integration

The engagement widgets are rendered through the custom VuePress theme's `Page.vue` component [.vuepress/theme/components/Page.vue:1-31](). While the configuration is centralized in `.vuepress/extraSideBar.ts`, the `Page.vue` component manages the layout, including the content area and the `toc-container-sidebar` for table of contents [.vuepress/theme/components/Page.vue:78-103]().

Sources: [.vuepress/theme/components/Page.vue:1-31](), [.vuepress/theme/components/Page.vue:78-103]()

---

# Page: Engagement Channels

# Engagement Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vuepress/extraSideBar.ts](.vuepress/extraSideBar.ts)
- [.vuepress/footer.ts](.vuepress/footer.ts)
- [.vuepress/theme/components/Page.vue](.vuepress/theme/components/Page.vue)

</details>



## Purpose and Scope

This document details the **extra sidebar widget system** that provides persistent engagement touchpoints throughout the knowledge base. These widgets appear in the right sidebar on every page, offering users multiple pathways to join the community, access resources, and support the author. The system is configured through a single TypeScript file that defines four distinct engagement channels, each with custom icons, QR codes, and call-to-action messages.

For information about analytics integrations and external platform connections, see [External Integrations](#4.2). For the overall community ecosystem strategy, see [Community Ecosystem](#4).

Sources: [.vuepress/extraSideBar.ts:1-43]()

---

## System Architecture

### Widget Configuration Structure

The engagement channel system is defined as an exported array in `.vuepress/extraSideBar.ts`. Each widget object follows a consistent schema:

```typescript
{
  title: string,           // Display text for the widget button
  icon: string,            // Path to icon image in /public directory
  popoverTitle: string,    // HTML/text shown in popover header
  popoverUrl: string,      // Path to QR code image
  popoverDesc?: string     // Optional description text
}
```

The array contains exactly four widgets that are rendered in the order defined:

| Position | Widget | Purpose |
|----------|--------|---------|
| 1 | 编程导航 (Programming Navigation) | Link to broader programming ecosystem |
| 2 | 交流群 (Communication Group) | WeChat community onboarding |
| 3 | 下资料 (Download Resources) | Lead capture via public account |
| 4 | 支持我 (Support Me) | Direct financial support channel |

Sources: [.vuepress/extraSideBar.ts:4-43]()

---

## Engagement Funnel Flow

The following diagram bridges the **Natural Language Space** (User Goals) to the **Code Entity Space** (Configuration properties and assets defined in `extraSideBar.ts`).

### Conversion Funnel Diagram
```mermaid
graph TD
    subgraph "User Interface (Natural Language Space)"
        READER["User Reading Content"]
        POPOVER["Hover/Click Popover UI"]
    end

    subgraph "extraSideBar.ts Data Structure (Code Entity Space)"
        W1["{ title: '编程导航' }"]
        W2["{ title: '交流群' }"]
        W3["{ title: '下资料' }"]
        W4["{ title: '支持我' }"]
        
        ICON1["icon: '/icon/xingqiu.png'"]
        ICON2["icon: '/icon/weixin.png'"]
        ICON3["icon: '/icon/xiazai.png'"]
        ICON4["icon: '/icon/dianzan.png'"]
        
        QR1["popoverUrl: '/qrcode-codefather.png'"]
        QR2["popoverUrl: '/qrcode-codenavhelper.png'"]
        QR3["popoverUrl: '/qrcode-mpcoder_yupi.jpg'"]
        QR4["popoverUrl: '/qrcode-thumb.jpg'"]
    end

    subgraph "Conversion Destinations"
        COMM1["Programming Ecosystem"]
        COMM2["WeChat Helper Bot"]
        COMM3["Public Account Auto-Reply"]
        COMM4["Donation Page"]
    end

    READER --> W1 & W2 & W3 & W4
    W1 --> ICON1 --> QR1 --> POPOVER
    W2 --> ICON2 --> QR2 --> POPOVER
    W3 --> ICON3 --> QR3 --> POPOVER
    W4 --> ICON4 --> QR4 --> POPOVER

    POPOVER --> COMM1 & COMM2 & COMM3 & COMM4
```

This diagram illustrates the **four-pathway conversion strategy** where each widget serves a distinct role in the engagement funnel. The navigation widget expands ecosystem reach, the group widget locks users into community, the resource widget captures contact information, and the support widget enables monetization.

Sources: [.vuepress/extraSideBar.ts:4-43]()

---

## Widget Implementations

### Widget 1: Programming Navigation (编程导航)

The first widget connects users to the broader programming navigation ecosystem:

Sources: [.vuepress/extraSideBar.ts:5-11]()

**Configuration Details:**
- **Title:** `"编程导航"`
- **Icon:** `/icon/xingqiu.png` (planet/community icon)
- **Popover Title:** `"微信扫一扫"` (Scan with WeChat)
- **QR Code:** `/qrcode-codefather.png`
- **Description:** `"编程导航：编程导航"`

**Strategic Purpose:** This widget serves as a **cross-platform traffic driver**, redirecting users from the AI knowledge base to the author's primary programming navigation platform at `codefather.cn`. The QR code likely links to a WeChat mini-program or official account that aggregates multiple programming resources.

**Implementation Note:** Lines 12-20 contain a commented-out alternative configuration with more detailed promotional text about "保姆级实战项目教程" (comprehensive project tutorials), suggesting this widget's messaging has been simplified for better conversion.

Sources: [.vuepress/extraSideBar.ts:5-20]()

---

### Widget 2: WeChat Communication Group (交流群)

The second widget facilitates community onboarding through WeChat:

Sources: [.vuepress/extraSideBar.ts:21-27]()

**Configuration Details:**
- **Title:** `"交流群"`
- **Icon:** `/icon/weixin.png` (WeChat logo)
- **Popover Title:** HTML-formatted message with emphasis:
  ```html
  扫码添加 <span style="color:red;">编程导航小助手微信</span>，
  拉你进专属编程学习交流群
  ```
  (Add helper WeChat, join exclusive programming learning groups)
- **QR Code:** `/qrcode-codenavhelper.png`
- **No Description Field**

**Strategic Purpose:** This widget implements a **gated community access pattern**. Users must first add the "编程导航小助手" (Programming Navigation Assistant) bot on WeChat, which then manually adds them to private learning groups. This creates:
1. **Quality Control:** Manual vetting prevents spam
2. **Relationship Building:** Direct 1-on-1 contact with helper bot
3. **Segmentation:** Bot can route users to different groups based on interests
4. **Retention:** WeChat group membership creates ongoing touchpoint

The use of red color emphasis (`color:red;`) on "编程导航小助手微信" draws attention to the critical action step.

Sources: [.vuepress/extraSideBar.ts:21-27]()

---

### Widget 3: Resource Download (下资料)

The third widget implements a **lead capture mechanism** requiring public account subscription:

Sources: [.vuepress/extraSideBar.ts:28-35]()

**Configuration Details:**
- **Title:** `"下资料"`
- **Icon:** `/icon/xiazai.png` (download icon)
- **Popover Title:** HTML-formatted with specific instructions:
  ```html
  扫码关注公众号，回复 <span style="color:red;">ai</span> 
  获取清华大学 DeepSeek 从入门到精通 PDF
  ```
  (Follow public account, reply 'ai' to get Tsinghua University DeepSeek PDF)
- **QR Code:** `/qrcode-mpcoder_yupi.jpg`
- **Description:** `"公众号: 程序员鱼皮"`

**Strategic Purpose:** This widget implements the **Chinese equivalent of email list building**. The two-step process (follow + reply 'ai') serves multiple purposes:

1. **Lead Capture:** Following the public account (`程序员鱼皮`) gives the author a persistent marketing channel
2. **Engagement Signal:** Requiring users to reply 'ai' filters for active, interested users
3. **Automation Verification:** The reply triggers an automated message with download link
4. **Value Exchange:** The "清华大学 DeepSeek 从入门到精通 PDF" provides high-value content in exchange for subscription

The resource is specifically branded as coming from "清华大学" (Tsinghua University), China's top technical university, lending credibility to the content.

Sources: [.vuepress/extraSideBar.ts:28-35]()

---

### Widget 4: Support/Donation (支持我)

The fourth widget enables direct financial support:

Sources: [.vuepress/extraSideBar.ts:36-42]()

**Configuration Details:**
- **Title:** `"支持我"`
- **Icon:** `/icon/dianzan.png` (like/thumbs-up icon)
- **Popover Title:** `'<span style="font-size:0.8rem;font-weight:bold;">鼓励和赞赏我</span>'`
  (Encourage and reward me)
- **QR Code:** `/qrcode-thumb.jpg`
- **Description:** `"感谢您的支持，作者头发++"` (Thank you for support, author's hair++)

**Strategic Purpose:** This widget implements a **patronage model** for monetization. The QR code likely links to WeChat or Alipay payment aggregation.

**Messaging Strategy:**
- Soft language ("鼓励和赞赏") rather than direct "donate"
- Humorous description about author's hair (`头发++`) reduces transactional friction
- Positioned last in the widget order, appearing only after value-providing widgets

Sources: [.vuepress/extraSideBar.ts:36-42]()

---

## Code Integration and Layout

### Component Rendering
The `Page.vue` component defines the layout for the documentation pages. While it does not explicitly render the `extraSideBar.ts` data, it manages the `toc-container-sidebar` which occupies the right-hand side of the viewport.

### UI Structure Diagram
```mermaid
graph TD
    subgraph "PageVueLayout"
        MAIN[".page"]
        CONTENT[".content"]
        TOC[".toc-container-sidebar"]
        POS[".pos-box"]
        SCROLL[".scroll-box"]
    end

    subgraph "extraSideBarIntegration"
        EXT_WIDGETS["ExtraSidebarWidgets"]
    end

    MAIN --> CONTENT
    CONTENT --> TOC
    TOC --> POS
    POS --> SCROLL
    SCROLL --> EXT_WIDGETS
```

The `Page.vue` component structure shows:
- **Line 15-26:** Right sidebar container for table of contents (`toc-container-sidebar`)
- **Line 78-149:** Styling defines responsive behavior, hiding TOC sidebar below 1435px width.

Sources: [.vuepress/theme/components/Page.vue:1-150]()

---

## Data Flow and User Interaction

```mermaid
sequenceDiagram
    participant U as User
    participant B as Browser
    participant WS as extraSideBar.ts
    participant QR as /public/qrcode-*.png
    participant WX as WeChatApp
    
    U->>B: "VisitsSite"
    B->>WS: "LoadWidgetConfig"
    B->>U: "DisplayPersistentWidgets"
    
    U->>B: "HoverClickWidget"
    B->>QR: "FetchQRCodeImage"
    B->>U: "ShowPopover"
    
    U->>WX: "ScanQRCode"
    
    alt ResourcePath
        U->>WX: "FollowAccountAndReply"
        WX->>U: "SendPDFLink"
    else SupportPath
        U->>WX: "CompletePayment"
    end
```

Sources: [.vuepress/extraSideBar.ts:1-43]()

---

## Comparison with Footer Links

The engagement system uses a **two-tier approach** with distinct purposes:

**Extra Sidebar (Persistent, Immediate Actions):**
- Defined in `extraSideBar.ts` [.vuepress/extraSideBar.ts:4-43]()
- Community building (交流群, 编程导航)
- Lead capture (下资料)
- Direct support (支持我)
- **Goal:** Convert readers to community members

**Footer Links (Discovery, Consideration):**
- Defined in `footer.ts` [.vuepress/footer.ts:5-27]()
- Service offerings (老鱼简历, 面试鸭, 编程学习圈)
- Corporate identity (鱼鸢网络)
- Personal brand (程序员鱼皮)
- **Goal:** Convert community members to paying customers

This two-tier system creates a **progressive value ladder**: Free Content → Community Member → Resource Consumer → Paying Customer.

Sources: [.vuepress/extraSideBar.ts:4-43](), [.vuepress/footer.ts:5-32]()

---

# Page: External Integrations

# External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.vuepress/config.ts](.vuepress/config.ts)
- [.vuepress/extraSideBar.ts](.vuepress/extraSideBar.ts)
- [.vuepress/footer.ts](.vuepress/footer.ts)
- [.vuepress/scripts/send-email.js](.vuepress/scripts/send-email.js)
- [.vuepress/theme/components/Page.vue](.vuepress/theme/components/Page.vue)
- [.vuepress/theme/components/PageSidebarTocLink.vue](.vuepress/theme/components/PageSidebarTocLink.vue)
- [package.json](package.json)

</details>



This document describes the external service integrations that extend the `ai-guide` knowledge base beyond its core VuePress site. These integrations enable analytics tracking, link to partner services through the footer, and connect to external platforms for content distribution and community engagement.

## Overview of Integration Points

The repository integrates with three categories of external services:

1.  **Analytics Services**: Track user behavior and optimize search engine indexing.
2.  **Partner Service Links**: Footer links to the author's product ecosystem.
3.  **Content Distribution Platforms**: Bilibili, WeChat, and the AI navigation community.

All integrations are configured declaratively in TypeScript configuration files and rendered through VuePress plugins and theme components.

**Integration Architecture**

```mermaid
graph TB
    subgraph "VuePress Core [.vuepress/config.ts]"
        CONFIG["defineConfig()"]
        FOOTER_CONFIG["footer.ts<br/>friendLinks[]"]
        THEME["themeConfig<br/>{footer, extraSideBar}"]
    end
    
    subgraph "Analytics Plugins [package.json]"
        GA_PLUGIN["@vuepress/google-analytics<br/>ga: GTM-WVS9HM6W"]
        BAIDU_SCRIPT["Inline script<br/>hm.js?6998d638562bceef30be297767e91d64"]
        BAIDU_AUTOPUSH["vuepress-plugin-baidu-autopush"]
    end
    
    subgraph "External Analytics Services"
        GOOGLE["Google Analytics<br/>GTM-WVS9HM6W"]
        BAIDU_STATS["Baidu Tongji<br/>6998d638562bceef30be297767e91d64"]
        BAIDU_SEARCH["Baidu Search Engine<br/>Auto-indexing"]
    end
    
    subgraph "Footer Partner Services [.vuepress/footer.ts]"
        AUTHOR_LINK["站长 - 程序员鱼皮<br/>yuyuanweb.feishu.cn"]
        YUYUAN["鱼鸢网络<br/>yuyuanweb.com"]
        RESUME["老鱼简历<br/>laoyujianli.com"]
        INTERVIEW["面试鸭<br/>mianshiya.com"]
        CODE_CIRCLE["编程学习圈<br/>codefather.cn"]
    end
    
    subgraph "External Platforms [.vuepress/extraSideBar.ts]"
        BILIBILI["Bilibili<br/>space.bilibili.com/12890453"]
        WECHAT["公众号: 程序员鱼皮"]
        AI_COMMUNITY["AI 导航社区<br/>ai.codefather.cn"]
    end
    
    CONFIG --> GA_PLUGIN
    CONFIG --> BAIDU_SCRIPT
    CONFIG --> BAIDU_AUTOPUSH
    CONFIG --> THEME
    FOOTER_CONFIG --> THEME
    
    GA_PLUGIN --> GOOGLE
    BAIDU_SCRIPT --> BAIDU_STATS
    BAIDU_AUTOPUSH --> BAIDU_SEARCH
    
    THEME --> AUTHOR_LINK
    THEME --> YUYUAN
    THEME --> RESUME
    THEME --> INTERVIEW
    THEME --> CODE_CIRCLE
```

Sources: [.vuepress/config.ts:1-146](), [.vuepress/footer.ts:1-32](), [package.json:14-23]()

---

## Analytics Integrations

The site implements dual analytics tracking to capture both international and Chinese audience behavior. Analytics are configured through VuePress plugins and inline scripts in `.vuepress/config.ts`.

### Google Analytics Configuration

Google Analytics is integrated via the `@vuepress/google-analytics` plugin with tracking ID `GTM-WVS9HM6W`.

**Plugin Configuration:**

[/.vuepress/config.ts:68-74]()
```typescript
[
  "@vuepress/google-analytics",
  {
    ga: "GTM-WVS9HM6W", // 补充自己的谷歌分析 ID
  },
],
```

The plugin automatically injects the Google Analytics tracking script into all generated pages during the VuePress build process.

### Baidu Analytics and Auto-push

Baidu analytics serves two purposes: tracking Chinese users and enabling search engine optimization through auto-push.

**Baidu Tongji (Statistics) Script:**

[/.vuepress/config.ts:40-53]()
```typescript
[
  "script",
  {},
  `
    var _hmt = _hmt || [];
    (function() {
      var hm = document.createElement("script");
      hm.src = "https://hm.baidu.com/hm.js?6998d638562bceef30be297767e91d64";
      var s = document.getElementsByTagName("script")[0]; 
      s.parentNode.insertBefore(hm, s);
    })();
  `,
],
```

This inline script is injected into the `<head>` section. The tracking ID `6998d638562bceef30be297767e91d64` identifies the site in Baidu's system.

**Baidu Auto-push Plugin:**

[/.vuepress/config.ts:101-102]()
```typescript
["vuepress-plugin-baidu-autopush"],
```

The `vuepress-plugin-baidu-autopush` plugin automatically submits new and updated URLs to Baidu's search engine for faster indexing.

**Analytics Service Comparison:**

| Service | Tracking ID | Purpose | Configuration Method |
| :--- | :--- | :--- | :--- |
| Google Analytics | `GTM-WVS9HM6W` | International audience tracking | VuePress plugin |
| Baidu Tongji | `6998d638562bceef30be297767e91d64` | Chinese audience tracking | Inline `<script>` tag |
| Baidu Auto-push | N/A | Search engine indexing | VuePress plugin |

Sources: [.vuepress/config.ts:40-53](), [.vuepress/config.ts:68-74](), [.vuepress/config.ts:101-102]()

---

## Footer Partner Services

The footer contains links to partner services that form the author's product ecosystem and legal copyright information. These are defined in `.vuepress/footer.ts`.

### Service Ecosystem Structure

**Footer Configuration Data:**

[/.vuepress/footer.ts:4-32]()
```typescript
export default {
  friendLinks: [
    {
      label: "站长 - 程序员鱼皮",
      href: "https://yuyuanweb.feishu.cn/wiki/Abldw5WkjidySxkKxU2cQdAtnah",
    },
    { label: "鱼鸢网络", href: "https://yuyuanweb.com/" },
    { label: "老鱼简历", href: "https://www.laoyujianli.com/" },
    { label: "面试鸭", href: "https://www.mianshiya.com/" },
    { label: "编程学习圈", href: "https://www.codefather.cn/" },
  ],
  copyright: {
    href: "https://beian.miit.gov.cn/",
    name: "沪ICP备19026706号-6",
  },
};
```

The `friendLinks` array is exported as a default object and imported into the main configuration at [.vuepress/config.ts:3]() as `import footer from "./footer"`, then assigned to `themeConfig.footer` at [.vuepress/config.ts:142]().

### Partner Service Directory

| Service Label | Domain | Purpose |
| :--- | :--- | :--- |
| 站长 - 程序员鱼皮 | yuyuanweb.feishu.cn | Personal brand and profile |
| 鱼鸢网络 | yuyuanweb.com | Corporate entity website |
| 老鱼简历 | laoyujianli.com | Professional resume tool |
| 面试鸭 | mianshiya.com | Interview prep platform |
| 编程学习圈 | codefather.cn | Main learning community |

**Service Integration Flow:**

```mermaid
graph LR
    subgraph "Configuration Layer"
        FOOTER_TS["footer.ts<br/>friendLinks: Array"]
        CONFIG_TS["config.ts<br/>import footer"]
    end
    
    subgraph "Theme Layer"
        THEME_CONFIG["themeConfig.footer"]
        FOOTER_COMP["Footer UI Component"]
    end
    
    subgraph "Rendered Output"
        LINK_AUTHOR["Link: 程序员鱼皮"]
        LINK_RESUME["Link: 老鱼简历"]
        COPYRIGHT["ICP: 沪ICP备19026706号-6"]
    end
    
    FOOTER_TS --> CONFIG_TS
    CONFIG_TS --> THEME_CONFIG
    THEME_CONFIG --> FOOTER_COMP
    FOOTER_COMP --> LINK_AUTHOR
    FOOTER_COMP --> LINK_RESUME
    FOOTER_COMP --> COPYRIGHT
```

Sources: [.vuepress/footer.ts:1-32](), [.vuepress/config.ts:3](), [.vuepress/config.ts:142]()

---

## External Platform Connections

The repository connects to external platforms for video content and community growth through references in configuration data and sidebars.

### Platform Directory

**WeChat Public Account (Resource Gating):**
The WeChat account acts as a lead magnet. Users are directed to follow for specific resources:
[/.vuepress/extraSideBar.ts:28-35]()
```typescript
{
  title: "下资料",
  icon: "/icon/xiazai.png",
  popoverTitle: '扫码关注公众号，回复 <span style="color:red;">ai</span> 获取...',
  popoverUrl: "/qrcode-mpcoder_yupi.jpg",
  popoverDesc: "公众号: 程序员鱼皮",
}
```

### Platform Integration Matrix

| Platform | Identifier | Content Type | Reference |
| :--- | :--- | :--- | :--- |
| WeChat | `程序员鱼皮` | Articles & PDFs | extraSideBar.ts:34 |
| AI Navigation | `ai.codefather.cn` | Knowledge Base | config.ts:8 |

Sources: [.vuepress/config.ts:8](), [.vuepress/extraSideBar.ts:28-35]()

---

## Integration Configuration Architecture

The configuration follows a modular pattern where specific integration data is imported into the central `config.ts`.

### Module Import Pattern

[/.vuepress/config.ts:1-5]()
```typescript
import { defineConfig } from "vuepress/config";
import extraSideBar from "./extraSideBar";
import footer from "./footer";
import navbar from "./navbar";
import sidebar from "./sidebar";
```

### Metadata and SEO Integration

The `seo` plugin uses constants defined in `config.ts` to generate social meta tags and OpenGraph data.

[/.vuepress/config.ts:77-93]()
```typescript
[
  "seo",
  {
    siteTitle: (_, $site) => $site.title + " - 免费 DeepSeek 教程...",
    author: (_, $site) => $site.themeConfig.author || author,
    url: (_, $site, path) => ($site.themeConfig.domain || domain || "") + path,
    // ... other SEO mappings
  },
],
```

### Build Notifications

The system integrates with email services via `nodemailer` to notify the author of successful deployments from GitHub Actions.

[/.vuepress/scripts/send-email.js:12-18]()
```javascript
const transporter = nodemailer.createTransport({
  service: "qq",
  auth: {
    user: emailUser,
    pass: emailPass, // QQ 授权码
  },
});
```

This is triggered by the `deploy.yml` workflow after a successful `npm run docs:build`.

Sources: [.vuepress/config.ts:1-93](), [.vuepress/scripts/send-email.js:1-18](), [.github/workflows/deploy.yml:51-57]()

---

# Page: Build and Deployment

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.github/workflows/sync-vibe-coding-course.yml](.github/workflows/sync-vibe-coding-course.yml)
- [.vuepress/config.ts](.vuepress/config.ts)
- [.vuepress/scripts/send-email.js](.vuepress/scripts/send-email.js)
- [.vuepress/theme/components/PageSidebarTocLink.vue](.vuepress/theme/components/PageSidebarTocLink.vue)
- [package.json](package.json)

</details>



## Purpose and Scope

This document provides a high-level overview of the complete build and deployment pipeline for the `ai-guide` knowledge base, ranging from content editing through static site generation to production deployment on Tencent Cloud COS. The pipeline integrates automated generation scripts, external GitHub Actions synchronization workflows, and VuePress static site compilation.

Because this is a parent page, it summarizes the core architecture and workflows. For deep technical details, refer to the child pages:
- For script implementations and synchronization, see [Content Generation Scripts](#5.1).
- For CI/CD automation, change tracking, and email notifications, see [GitHub Actions Workflows](#5.2).
- For plugin configuration, theme architecture, and compilation internals, see [VuePress Build Process](#5.3).

---

## Build Pipeline Architecture

The following diagram illustrates the high-level build and deployment pipeline, mapping developer actions to NPM scripts, build processes, and target deployment environments:

**Diagram: Complete Build Pipeline**

```mermaid
graph TB
    subgraph "DeveloperActions"
        EDIT["Developer edits<br/>markdown files in /AI"]
        GIT_COMMIT["git commit & push"]
    end
    
    subgraph "NPMScripts"
        GENERATE_SIDEBAR["npm run generate:sidebar<br/>generateSidebar.js"]
        GENERATE_README["npm run generate:readme<br/>genReadme.js"]
        PRE_BUILD["npm run pre-docs:build<br/>Runs both generators"]
        DOCS_DEV["npm run docs:dev<br/>vuepress dev ."]
        DOCS_BUILD["npm run docs:build<br/>vuepress build ."]
        SERVE["npm run serve<br/>serve ./.vuepress/dist"]
    end
    
    subgraph "GeneratedArtifacts"
        SIDEBAR_TS[".vuepress/sidebars/ai.ts<br/>Auto-generated navigation"]
        README_MD["README.md<br/>Updated content index"]
    end
    
    subgraph "VuePressBuild"
        CONFIG_LOAD["Load config.ts<br/>Import config modules"]
        PLUGIN_EXEC["Execute plugins<br/>SEO, sitemap, feed"]
        RENDER["Render pages with<br/>theme components"]
        OUTPUT["Static files output<br/>to .vuepress/dist/"]
    end
    
    subgraph "ExternalServices"
        GH_ACTIONS["GitHub Actions<br/>sync-vibe-coding-course.yml<br/>deploy.yml"]
        BACKEND["AI Navigation Backend<br/>POST file changes"]
        COS["Tencent Cloud COS<br/>Static hosting"]
        ONLINE["Production Site<br/>ai.codefather.cn"]
    end
    
    EDIT --> GENERATE_SIDEBAR
    EDIT --> GENERATE_README
    GENERATE_SIDEBAR --> SIDEBAR_TS
    GENERATE_README --> README_MD
    
    SIDEBAR_TS --> PRE_BUILD
    README_MD --> README_MD
    
    PRE_BUILD --> DOCS_BUILD
    
    EDIT --> DOCS_DEV
    DOCS_DEV --> CONFIG_LOAD
    
    DOCS_BUILD --> CONFIG_LOAD
    CONFIG_LOAD --> PLUGIN_EXEC
    PLUGIN_EXEC --> RENDER
    RENDER --> OUTPUT
    
    OUTPUT --> SERVE
    
    GIT_COMMIT --> GH_ACTIONS
    GH_ACTIONS --> BACKEND
    GH_ACTIONS --> COS
    COS --> ONLINE
```

Sources: [package.json:1-29](), [.vuepress/config.ts:1-146](), [.github/workflows/deploy.yml:1-64]()

---

## NPM Scripts Reference

The project exposes standard build and utility commands via `package.json`:

| Script Name | Command | Purpose | Typical Usage |
|------------|---------|---------|---------------|
| `generate:sidebar` | `node ./.vuepress/scripts/generateSidebar.js` | Scans `/AI` directory to create `.vuepress/sidebars/ai.ts` | Manual navigation regeneration |
| `generate:readme` | `node ./.vuepress/scripts/genReadme.js` | Extracts metadata from `/AI` to update `README.md` | Manual index regeneration |
| `getMdNumber` | `node ./.vuepress/scripts/getMdNumber.js` | Counts markdown files in the repository | Statistics/diagnostics |
| `docs:dev` | `vuepress dev .` | Starts development server with hot reload | Local development |
| `pre-docs:build` | `npm run generate:sidebar ./AI && npm run generate:readme ./AI` | Runs generators before production build | Pre-build automation |
| `docs:build` | `vuepress build .` | Compiles site to static files in `.vuepress/dist/` | Production build |
| `serve` | `serve ./.vuepress/dist` | Serves production build locally | Local testing of prod build |

Sources: [package.json:4-11](), [.vuepress/scripts/generateSidebar.js:116-120]()

---

## Build Workflow Comparison

The system supports two distinct workflows for development and production:

**Diagram: Development vs Production Workflows**

```mermaid
graph LR
    subgraph "DevelopmentWorkflow"
        DEV_EDIT["Edit markdown files"]
        DEV_CMD["npm run docs:dev"]
        DEV_WATCH["VuePress watches files<br/>extraWatchFiles config"]
        DEV_HOT["Hot reload browser"]
        DEV_PREVIEW["Preview at localhost:8080"]
        
        DEV_EDIT --> DEV_CMD
        DEV_CMD --> DEV_WATCH
        DEV_WATCH --> DEV_HOT
        DEV_HOT --> DEV_PREVIEW
    end
    
    subgraph "ProductionWorkflow"
        PROD_EDIT["Edit markdown files"]
        PROD_GEN["npm run pre-docs:build"]
        PROD_SIDEBAR["generateSidebar.js creates<br/>.vuepress/sidebars/ai.ts"]
        PROD_README["genReadme.js updates<br/>README.md"]
        PROD_BUILD["npm run docs:build"]
        PROD_VUEPRESS["VuePress compiles<br/>all sources"]
        PROD_OUTPUT["Static files in<br/>.vuepress/dist/"]
        PROD_DEPLOY["GitHub Actions<br/>Deploy to COS"]
        
        PROD_EDIT --> PROD_GEN
        PROD_GEN --> PROD_SIDEBAR
        PROD_GEN --> PROD_README
        PROD_SIDEBAR --> PROD_BUILD
        PROD_BUILD --> PROD_VUEPRESS
        PROD_VUEPRESS --> PROD_OUTPUT
        PROD_OUTPUT --> PROD_DEPLOY
    end
```

Sources: [package.json:8-10](), [.vuepress/config.ts:57-58](), [.github/workflows/deploy.yml:31-50]()

### Development Workflow
The local development environment (`docs:dev`) watches for configuration and content modifications using `extraWatchFiles` defined at [.vuepress/config.ts:57-58](), providing instant feedback without running generator scripts.

### Production Workflow
For production builds, the `pre-docs:build` script executes content synchronization and sidebar/README generation prior to invoking `vuepress build .` [package.json:9-10](). 

For detailed information on how content and navigation are kept in sync, see [Content Generation Scripts](#5.1).

---

## Configuration Loading Sequence

VuePress initializes by reading `config.ts`, which aggregates multiple navigation and layout modules:

**Diagram: Configuration Module Import Chain**

```mermaid
graph TD
    VUEPRESS_CMD["vuepress dev . OR<br/>vuepress build ."]
    CONFIG_TS["config.ts<br/>defineConfig()"]
    
    EXTRA_SIDEBAR["extraSideBar.ts<br/>QR code widgets"]
    FOOTER["footer.ts<br/>Copyright & Links"]
    NAVBAR["navbar.ts<br/>Top navigation"]
    SIDEBAR["sidebar.ts<br/>Sidebar mapping"]
    AI_SIDEBAR["sidebars/ai.ts<br/>Auto-generated items"]
    
    THEME_CONFIG["themeConfig object<br/>Lines 126-145"]
    
    PLUGINS["plugins array<br/>10 plugins<br/>Lines 66-124"]
    
    HEAD["head array<br/>SEO + analytics<br/>Lines 28-54"]
    
    VUEPRESS_CMD --> CONFIG_TS
    
    CONFIG_TS --> EXTRA_SIDEBAR
    CONFIG_TS --> FOOTER
    CONFIG_TS --> NAVBAR
    CONFIG_TS --> SIDEBAR
    SIDEBAR --> AI_SIDEBAR
    
    EXTRA_SIDEBAR --> THEME_CONFIG
    FOOTER --> THEME_CONFIG
    NAVBAR --> THEME_CONFIG
    SIDEBAR --> THEME_CONFIG
    
    CONFIG_TS --> PLUGINS
    CONFIG_TS --> HEAD
    CONFIG_TS --> THEME_CONFIG
```

Sources: [.vuepress/config.ts:1-5](), [.vuepress/config.ts:126-145](), [.vuepress/sidebar.ts:2-5]()

---

## Analytics Integration

Analytics and tracking scripts are injected into every generated page via configuration head elements and plugins:

**Diagram: Analytics Tracking Flow**

```mermaid
graph LR
    HTML_PAGE["Generated HTML page"]
    
    BAIDU_SCRIPT["Baidu Analytics<br/>Inline script injection<br/>Lines 41-53"]
    BAIDU_TRACKER["hm.baidu.com/hm.js?<br/>6998d638562bceef30be297767e91d64"]
    
    GA_PLUGIN["Google Analytics Plugin<br/>GTM-WVS9HM6W<br/>Lines 69-74"]
    GA_TRACKER["Google Analytics service"]
    
    AUTOPUSH["Baidu Autopush Plugin<br/>Automatic URL submission<br/>Line 102"]
    BAIDU_SEARCH["Baidu Search Engine"]
    
    HTML_PAGE --> BAIDU_SCRIPT
    HTML_PAGE --> GA_PLUGIN
    HTML_PAGE --> AUTOPUSH
    
    BAIDU_SCRIPT --> BAIDU_TRACKER
    GA_PLUGIN --> GA_TRACKER
    AUTOPUSH --> BAIDU_SEARCH
```

Sources: [.vuepress/config.ts:40-53](), [.vuepress/config.ts:69-74](), [.vuepress/config.ts:102]()

---

## Automated Deployment and External Synchronization

The pipeline features automated CI/CD workflows hosted on GitHub Actions:
- **Deployment Workflow (`deploy.yml`)**: Builds the static assets, installs `coscmd`, uploads files to Tencent Cloud COS, and triggers an email notification script (`send-email.js`) on success [.github/workflows/deploy.yml:1-64](), [.vuepress/scripts/send-email.js:1-63]().
- **Course Synchronization (`sync-vibe-coding-course.yml`)**: Tracks repository file changes via `git diff` and pushes added, modified, or deleted file lists to the AI navigation backend service [.github/workflows/sync-vibe-coding-course.yml:1-77]().

For detailed documentation on workflows and notifications, see [GitHub Actions Workflows](#5.2).

---

## VuePress Build Process Overview

The site compilation leverages VuePress 1.9.10 with an extensive plugin chain including SEO optimization, sitemap generation, feed generation, and code copying [package.json:14-28](), [.vuepress/config.ts:66-124]().

For deeper information on theme components, configuration loading, and asset output generation, see [VuePress Build Process](#5.3).

Sources: [package.json:14-28](), [.vuepress/config.ts:66-124]()

---

# Page: Content Generation Scripts

# Content Generation Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.vuepress/config.ts](.vuepress/config.ts)
- [.vuepress/scripts/send-email.js](.vuepress/scripts/send-email.js)
- [.vuepress/sidebars/ai.ts](.vuepress/sidebars/ai.ts)
- [.vuepress/theme/components/PageSidebarTocLink.vue](.vuepress/theme/components/PageSidebarTocLink.vue)
- [AI/README.md](AI/README.md)
- [package.json](package.json)

</details>



## Purpose and Scope

This document describes the automated content generation scripts that maintain the navigation structure and content index for the `ai-guide` knowledge base. These scripts scan content directories to automatically generate sidebar navigation, `README.md` content, and ensure consistent formatting, ensuring zero-maintenance synchronization between content files and site structure.

**Sources**: [package.json:4-12](), [.vuepress/config.ts:58-64]()

## Overview

The `ai-guide` repository uses automated Node.js scripts defined in `package.json` to handle content organization and formatting:

| Script | Purpose | Input | Output |
|--------|---------|-------|--------|
| `generateSidebar.js` | Creates navigation structure | Content directory tree | `.vuepress/sidebars/ai.ts` |
| `genReadme.js` | Builds content index | Markdown files in directory | `README.md` in target dir |
| `formatMdContent.js` | Standardizes file headers | Markdown content | Modified `.md` files |

These scripts maintain the dual nature of the repository as both a raw markdown learning resource and a structured VuePress knowledge base.

**Sources**: [package.json:4-12](), [.vuepress/sidebars/ai.ts:1-171]()

## Script Execution Architecture

```mermaid
graph TB
    subgraph "NaturalLanguageSpace:Developer"
        DEV["AuthorOrContributor"] -->| "Add/Modify .md files" | FS_AI["AI/DirectoryTree"]
    end
    
    subgraph "CodeEntitySpace:Scripts"
        FS_AI -->| "Source Content" | FMT["formatMdContent.js"]
        FS_AI -->| "Hierarchy" | GEN_SB["generateSidebar.js"]
        FS_AI -->| "File List" | GEN_RM["genReadme.js"]
        FMT -->| "Standardize Headers" | FS_AI
        GEN_SB -->| "Writes" | SIDEBAR_TS[".vuepress/sidebars/ai.ts"]
        GEN_RM -->| "Writes" | README_MD["README.md"]
    end
    
    subgraph "CodeEntitySpace:VuePress"
        SIDEBAR_TS -->| "Imports" | VUEPRESS["vuepress build ."]
        README_MD -->| "Renders Index" | VUEPRESS
        VUEPRESS -->| "Builds" | DIST[".vuepress/dist"]
    end
```

**Diagram**: Script execution flow bridging developer actions to code entity build pipelines.

**Sources**: [package.json:4-12](), [.vuepress/sidebars/ai.ts:1-171](), [.vuepress/config.ts:24-146]()

## generateSidebar.js

### Functionality

The `generateSidebar.js` script performs automated sidebar navigation generation. It is designed to scan directory structures and construct hierarchical configuration arrays consumed by VuePress.

1. **Recursive Traversal**: Walks the target directory tree to discover markdown files.
2. **Sorting Logic**: Files and directories are sorted by creation date or custom rules.
3. **Priority Injection**: Places key documentation files at the top of navigation lists.

**Sources**: [package.json:5](), [.vuepress/sidebars/ai.ts:1-171]()

### Data Flow to VuePress

The script outputs a TypeScript module that is directly consumed by the VuePress configuration via sidebar routing files.

```mermaid
graph LR
    subgraph "CodeEntitySpace:ScriptOutput"
        GEN_SB["generateSidebar.js"] -->| "Generates" | AI_TS[".vuepress/sidebars/ai.ts"]
    end
    
    subgraph "CodeEntitySpace:ThemeConfig"
        AI_TS -->| "Imported By" | SIDEBAR_TS[".vuepress/sidebar.ts"]
        SIDEBAR_TS -->| "Used In" | CONFIG_TS[".vuepress/config.ts"]
    end
    
    subgraph "NaturalLanguageSpace:UI"
        CONFIG_TS -->| "Renders" | SIDEBAR_UI["VuePress Sidebar Navigation"]
    end
```

**Diagram**: Data flow from `generateSidebar.js` to VuePress configuration.

**Sources**: [package.json:5](), [.vuepress/sidebars/ai.ts:1-171](), [.vuepress/config.ts:126-146]()

## genReadme.js

### Functionality

The `genReadme.js` script automates the creation of `README.md` files within content directories to serve as landing pages or indexes (e.g., `AI/README.md`).

- **Index Generation**: Constructs Markdown strings listing all sibling markdown files.
- **URL Encoding**: Handles spaces in filenames by replacing them with `%20` for valid Markdown links.
- **Self-Referencing Prevention**: Skips existing landing pages during generation loops.

**Sources**: [AI/README.md:1-158](), [package.json:6]()

## formatMdContent.js

### Functionality

This script ensures that every Markdown file has a proper heading matching its filename, which is critical for VuePress's automatic header-based sidebar and table of contents (TOC) generation.

- **Header Validation**: Checks if the file starts with an H1 (`#`) or H2 (`##`) header.
- **Auto-Correction**: Prepends a matching header if missing.
- **Recursive Processing**: Standardizes all files in subdirectories.

**Sources**: [package.json:4-12](), [.vuepress/config.ts:59-64]()

## Integration with Theme Layouts

The generated sidebar data is utilized by custom VuePress themes and layout components.

| Component | Role | Data Source |
|-----------|------|-------------|
| `Sidebar` | Renders the main navigation tree | `sidebar` config in [.vuepress/config.ts:129]() |
| `PageSidebarTocLink` | Renders nested Table of Contents links | [.vuepress/theme/components/PageSidebarTocLink.vue:1-140]() |

**Sources**: [.vuepress/config.ts:126-146](), [.vuepress/theme/components/PageSidebarTocLink.vue:1-140]()

## Relationship between Navigation Entities

```mermaid
classDiagram
    class config_ts {
        +title: String
        +themeConfig: Object
    }
    class sidebar_ai_ts {
        +default: Array
    }
    class PageSidebarTocLink_vue {
        +props: Array
        +render()
    }
    
    config_ts --> sidebar_ai_ts : "loads sidebar configuration"
    sidebar_ai_ts --> PageSidebarTocLink_vue : "supplies navigation items"
```

**Diagram**: Association between configuration and UI components.

**Sources**: [.vuepress/config.ts:126-146](), [.vuepress/sidebars/ai.ts:1-171](), [.vuepress/theme/components/PageSidebarTocLink.vue:1-100]()

## Maintenance and Consistency

These scripts enforce consistency through the following mechanisms:

1. **Naming Consistency**: Ensures Markdown titles align with filenames.
2. **Navigation Consistency**: Automatically registers new `.md` files into sidebar arrays.
3. **Index Consistency**: Keeps directory `README.md` files synchronized with file additions or removals.

**Sources**: [package.json:4-12](), [.vuepress/sidebars/ai.ts:1-171]()

---

# Page: GitHub Actions Workflows

# GitHub Actions Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.github/workflows/sync-vibe-coding-course.yml](.github/workflows/sync-vibe-coding-course.yml)
- [.vuepress/config.ts](.vuepress/config.ts)
- [.vuepress/scripts/send-email.js](.vuepress/scripts/send-email.js)
- [.vuepress/theme/components/PageSidebarTocLink.vue](.vuepress/theme/components/PageSidebarTocLink.vue)
- [package.json](package.json)

</details>



## Purpose and Scope

This document details the automated CI/CD pipelines for the `ai-guide` repository. It covers two primary GitHub Actions workflows:
1. **Content Synchronization**: The `sync-vibe-coding-course.yml` workflow [.github/workflows/sync-vibe-coding-course.yml:1-77]() which tracks file modifications, additions, and deletions using Git diffs and pushes structured JSON payloads to an external AI navigation backend.
2. **Site Deployment and Notification**: The `deploy.yml` workflow [.github/workflows/deploy.yml:1-64]() which handles VuePress static site generation, uploads artifacts to Tencent Cloud COS using `coscmd`, and triggers email alerts via `send-email.js` [.vuepress/scripts/send-email.js:1-63]().

Sources: [.github/workflows/sync-vibe-coding-course.yml:1-77](), [.github/workflows/deploy.yml:1-64](), [.vuepress/scripts/send-email.js:1-63]()

---

## 1. Content Synchronization Workflow (`sync-vibe-coding-course.yml`)

The `sync-vibe-coding-course.yml` workflow executes a dual-publication model. Whenever changes are pushed to the `main` branch or triggered via `workflow_dispatch`, it computes precise file diffs and transmits metadata to the backend API [.github/workflows/sync-vibe-coding-course.yml:1-8]().

### Workflow Pipeline & Code Entity Mapping

The synchronization pipeline bridges natural language course updates to concrete execution steps and script functions.

Title: "Sync Workflow Code Entity Mapping"
```mermaid
graph TD
    Trigger["Push or workflow_dispatch Event"] --> Checkout["actions/checkout@v4"]
    Checkout --> DiffEval["git diff and get_json_list()"]
    DiffEval --> JQBuild["jq Payload Construction"]
    JQBuild --> CurlPost["curl POST to SYNC_AI_GUIDE_URL"]
```

Sources: [.github/workflows/sync-vibe-coding-course.yml:1-77]()

### File Change Detection and Categorization

The `send-file-list` job checks out the repository with `fetch-depth: 0` to preserve full commit history [.github/workflows/sync-vibe-coding-course.yml:10-16](). It configures global git settings to prevent quote path escaping issues with Chinese filenames [.github/workflows/sync-vibe-coding-course.yml:23-24]().

The core logic defines a shell function `get_json_list()` that wraps `git diff` with specific filters [.github/workflows/sync-vibe-coding-course.yml:44-52]().

| Git Diff Filter | Category | Target Variable |
| :--- | :--- | :--- |
| `A` | Added Files | `ADDED_JSON` [.github/workflows/sync-vibe-coding-course.yml:54]() |
| `M` | Modified Files | `MODIFIED_JSON` [.github/workflows/sync-vibe-coding-course.yml:55]() |
| `D` | Deleted Files | `DELETED_JSON` [.github/workflows/sync-vibe-coding-course.yml:56]() |

Using `jq`, these lists are converted into validated JSON arrays and embedded into a payload containing the repository name and file lists [.github/workflows/sync-vibe-coding-course.yml:64-69](). Finally, `curl` executes an HTTP `POST` request with a Bearer authorization token (`secrets.SYNC_AI_COURSE_TOKEN`) to the endpoint specified in `secrets.SYNC_AI_GUIDE_URL` [.github/workflows/sync-vibe-coding-course.yml:19-21, 73-77]().

Sources: [.github/workflows/sync-vibe-coding-course.yml:10-77]()

---

## 2. Deployment Workflow (`deploy.yml`)

The `deploy.yml` workflow automates the static generation and cloud hosting distribution of the knowledge base [.github/workflows/deploy.yml:1-7]().

### Build and Upload Pipeline

Title: "Deployment Workflow Code Entity Mapping"
```mermaid
graph TD
    BuildTrigger["Push to main / workflow_dispatch"] --> NodeSetup["actions/setup-node@v3 (Node 16)"]
    NodeSetup --> InstallDeps["npm install"]
    InstallDeps --> BuildDocs["npm run docs:build"]
    BuildDocs --> CosUpload["coscmd upload -r .vuepress/dist/ /"]
    CosUpload --> EmailNotify["node .vuepress/scripts/send-email.js"]
```

Sources: [.github/workflows/deploy.yml:1-57](), [package.json:10]()

The `build-and-deploy` job runs on `ubuntu-latest` and follows this sequence:
1. **Environment Setup**: Checks out the codebase and configures Node.js version `16` [.github/workflows/deploy.yml:12-18]().
2. **Dependency Management**: Installs project packages and caches `~/.npm` for efficiency [.github/workflows/deploy.yml:20-30]().
3. **Static Generation**: Executes `npm run docs:build`, which invokes VuePress to compile Markdown documents into HTML/JS assets within `.vuepress/dist/` [.github/workflows/deploy.yml:31-32](), [package.json:10]().
4. **Cloud Storage Sync**: Installs Python `3.10` and the Tencent Cloud CLI (`coscmd`), configures authentication via repository secrets (`TENCENT_SECRET_ID`, `TENCENT_SECRET_KEY`, `COS_BUCKET`, `COS_REGION`), and recursively uploads the distribution directory to Tencent Cloud COS [.github/workflows/deploy.yml:35-49]().

Sources: [.github/workflows/deploy.yml:9-50](), [package.json:10]()

---

## 3. Email Notification System (`send-email.js`)

Upon successful completion of the COS upload step, `deploy.yml` automatically installs `nodemailer` and executes `.vuepress/scripts/send-email.js` [.github/workflows/deploy.yml:51-57]().

### Execution Flow and Implementation

The `send-email.js` script extracts runtime environment variables and command-line arguments to assemble and dispatch a deployment report [.vuepress/scripts/send-email.js:1-10]().

- **Arguments & Context**: Receives user credentials, password, and recipient email via `process.argv` [.vuepress/scripts/send-email.js:4](). Inspects `process.env.GITHUB_REPOSITORY`, `GITHUB_RUN_ID`, and `GITHUB_REF_NAME` to construct a direct link to the GitHub Actions execution run [.vuepress/scripts/send-email.js:5-8]().
- **Transporter Configuration**: Instantiates a `nodemailer` transport instance using the `qq` service [.vuepress/scripts/send-email.js:12-18]().
- **HTML Payload**: Formats a responsive HTML email template featuring status indicators, repository identifiers, branch names, timestamps, and action run hyperlinks [.vuepress/scripts/send-email.js:21-43]().

Sources: [.vuepress/scripts/send-email.js:1-63](), [.github/workflows/deploy.yml:51-57]()

---

## Workflow Summary Table

| Workflow / Script File | Core Tooling | Secret Dependencies | Primary Output |
| :--- | :--- | :--- | :--- |
| `sync-vibe-coding-course.yml` | `git`, `jq`, `curl` | `SYNC_AI_GUIDE_URL`, `SYNC_AI_COURSE_TOKEN` | JSON payload to AI navigation backend |
| `deploy.yml` | `vuepress`, `coscmd`, `python` | `TENCENT_SECRET_ID`, `TENCENT_SECRET_KEY`, `COS_BUCKET`, `COS_REGION` | Static site deployed on Tencent COS |
| `send-email.js` | `nodemailer` | `EMAIL_USER`, `EMAIL_PASS`, `EMAIL_TO` | Deployment status email notification |

Sources: [.github/workflows/sync-vibe-coding-course.yml:1-77](), [.github/workflows/deploy.yml:1-64](), [.vuepress/scripts/send-email.js:1-63]()

---

# Page: VuePress Build Process

# VuePress Build Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.vuepress/config.ts](.vuepress/config.ts)
- [.vuepress/extraSideBar.ts](.vuepress/extraSideBar.ts)
- [.vuepress/footer.ts](.vuepress/footer.ts)
- [.vuepress/scripts/send-email.js](.vuepress/scripts/send-email.js)
- [.vuepress/theme/components/Page.vue](.vuepress/theme/components/Page.vue)
- [.vuepress/theme/components/PageSidebarTocLink.vue](.vuepress/theme/components/PageSidebarTocLink.vue)
- [package.json](package.json)

</details>



## Purpose and Scope

This document details the multi-stage VuePress build process that transforms markdown content into a static documentation website. The build process encompasses configuration loading via `defineConfig` [.vuepress/config.ts:1](), plugin chain execution, page rendering using theme components such as `Page.vue` [.vuepress/theme/components/Page.vue:1]() and `PageSidebarTocLink.vue` [.vuepress/theme/components/PageSidebarTocLink.vue:1](), metadata generation, and static file output to the `.vuepress/dist/` directory managed by npm scripts [package.json:10]().

For information about the content generation scripts that prepare navigation structures before the VuePress build, see [5.1 Content Generation Scripts](). For deployment workflows that occur after the build, such as Tencent Cloud COS uploading and email notifications via `send-email.js` [.vuepress/scripts/send-email.js:1](), see [5.2 GitHub Actions Workflow](). For overall VuePress configuration details, see [3.1 VuePress Configuration]().

Sources: [.vuepress/config.ts:1-146](), [package.json:1-29](), [.vuepress/theme/components/Page.vue:1-44](), [.vuepress/theme/components/PageSidebarTocLink.vue:1-101]()

---

## Build Pipeline Overview

The VuePress build process is initiated via npm scripts defined in `package.json` [package.json:4-12]() and proceeds through five distinct stages: configuration loading, content ingestion, plugin processing, rendering, and output generation.

```mermaid
graph TD
    subgraph "Stage_1_Build_Initialization"
        NPM_SCRIPT["npm_run_docs_build<br/>package.json:10"]
        PRE_BUILD["npm_run_pre_docs_build<br/>package.json:9"]
        GEN_SIDEBAR["generateSidebar.js<br/>package.json:5"]
        GEN_README["genReadme.js<br/>package.json:6"]
    end
    
    subgraph "Stage_2_Configuration_Loading"
        LOAD_CONFIG["Load_config_ts<br/>defineConfig()<br/>.vuepress/config.ts:1"]
        IMPORT_NAVBAR["Import_navbar<br/>.vuepress/navbar.ts<br/>.vuepress/config.ts:4"]
        IMPORT_SIDEBAR["Import_sidebar<br/>.vuepress/sidebar.ts<br/>.vuepress/config.ts:5"]
        IMPORT_FOOTER["Import_footer<br/>.vuepress/footer.ts<br/>.vuepress/config.ts:3"]
        IMPORT_EXTRA["Import_extraSideBar<br/>.vuepress/extraSideBar.ts<br/>.vuepress/config.ts:2"]
        AUTHOR_CONST["author_const<br/>.vuepress/config.ts:7"]
        DOMAIN_CONST["domain_const<br/>.vuepress/config.ts:8"]
        TAGS_CONST["tags_array<br/>.vuepress/config.ts:9-22"]
    end
    
    subgraph "Stage_3_Content_Ingestion"
        SCAN_MD["Scan_Markdown_Files<br/>.md"]
        PARSE_FRONTMATTER["Parse_Frontmatter"]
        PARSE_CONTENT["Parse_Content<br/>lineNumbers:true<br/>.vuepress/config.ts:61"]
        EXTRACT_HEADERS["Extract_Headers<br/>extractHeaders<br/>.vuepress/config.ts:63"]
    end
    
    subgraph "Stage_4_Plugin_Chain_Processing"
        PLUGIN_1["back-to-top<br/>.vuepress/config.ts:67"]
        PLUGIN_2["google-analytics<br/>.vuepress/config.ts:69-74"]
        PLUGIN_3["medium-zoom<br/>.vuepress/config.ts:75"]
        PLUGIN_4["seo_plugin<br/>.vuepress/config.ts:77-93"]
        PLUGIN_5["sitemap_plugin<br/>.vuepress/config.ts:95-100"]
        PLUGIN_6["baidu-autopush<br/>.vuepress/config.ts:102"]
        PLUGIN_7["vuepress-plugin-tags<br/>.vuepress/config.ts:104"]
        PLUGIN_8["code-copy<br/>.vuepress/config.ts:106-111"]
        PLUGIN_9["feed_plugin<br/>.vuepress/config.ts:113-121"]
        PLUGIN_10["img-lazy<br/>.vuepress/config.ts:123"]
    end
    
    subgraph "Stage_5_Rendering_and_Output"
        RENDER_THEME["Render_Page_Vue<br/>.vuepress/theme/components/Page.vue:1"]
        GEN_SITEMAP["Generate_sitemap_xml"]
        GEN_FEED["Generate_RSS_Feed"]
        GEN_SEO["Generate_SEO_Meta"]
        OUTPUT_DIST["Output_to_dist<br/>.vuepress/dist/"]
    end
    
    NPM_SCRIPT --> PRE_BUILD
    PRE_BUILD --> GEN_SIDEBAR
    PRE_BUILD --> GEN_README
    GEN_SIDEBAR --> LOAD_CONFIG
    GEN_README --> LOAD_CONFIG
    
    LOAD_CONFIG --> IMPORT_NAVBAR
    LOAD_CONFIG --> IMPORT_SIDEBAR
    LOAD_CONFIG --> IMPORT_FOOTER
    LOAD_CONFIG --> IMPORT_EXTRA
    LOAD_CONFIG --> AUTHOR_CONST
    LOAD_CONFIG --> DOMAIN_CONST
    LOAD_CONFIG --> TAGS_CONST
    
    IMPORT_SIDEBAR --> SCAN_MD
    SCAN_MD --> PARSE_FRONTMATTER
    PARSE_FRONTMATTER --> PARSE_CONTENT
    PARSE_CONTENT --> EXTRACT_HEADERS
    
    EXTRACT_HEADERS --> PLUGIN_1
    PLUGIN_1 --> PLUGIN_2
    PLUGIN_2 --> PLUGIN_3
    PLUGIN_3 --> PLUGIN_4
    PLUGIN_4 --> PLUGIN_5
    PLUGIN_5 --> PLUGIN_6
    PLUGIN_6 --> PLUGIN_7
    PLUGIN_7 --> PLUGIN_8
    PLUGIN_8 --> PLUGIN_9
    PLUGIN_9 --> PLUGIN_10
    
    PLUGIN_10 --> RENDER_THEME
    RENDER_THEME --> GEN_SITEMAP
    RENDER_THEME --> GEN_FEED
    RENDER_THEME --> GEN_SEO
    GEN_SITEMAP --> OUTPUT_DIST
    GEN_FEED --> OUTPUT_DIST
    GEN_SEO --> OUTPUT_DIST
```

Sources: [package.json:4-11](), [.vuepress/config.ts:1-146]()

---

## Build Script Entry Points

The build process is controlled through npm scripts defined in `package.json` [package.json:4-12]() that orchestrate pre-build preparation and the VuePress compilation:

| Script Command | Purpose | Code Entity / Operations |
|---------------|---------|----------------------------|
| `npm run pre-docs:build` | Pre-build preparation | Executes `generate:sidebar` and `generate:readme` scripts sequentially [package.json:9]() |
| `npm run generate:sidebar` | Generate sidebar navigation | Runs `node ./.vuepress/scripts/generateSidebar.js` [package.json:5]() |
| `npm run generate:readme` | Generate README content | Runs `node ./.vuepress/scripts/genReadme.js` [package.json:6]() |
| `npm run docs:build` | Execute VuePress build | Invokes `vuepress build .` to compile site [package.json:10]() |
| `npm run docs:dev` | Development server | Runs `vuepress dev .` with hot-reload [package.json:8]() |
| `npm run serve` | Serve built site | Serves static files from `./.vuepress/dist` via `serve` [package.json:11]() |

Sources: [package.json:4-12]()

---

## Configuration Loading Phase

VuePress begins by loading configuration through `defineConfig` in `.vuepress/config.ts` [.vuepress/config.ts:1](), which imports modular configuration files and establishes site-wide constants:

```mermaid
graph LR
    subgraph "Constants_Space"
        AUTHOR["author_const<br/>.vuepress/config.ts:7"]
        DOMAIN["domain_const<br/>.vuepress/config.ts:8"]
        TAGS["tags_const<br/>.vuepress/config.ts:9-22"]
    end
    
    subgraph "Modular_Files"
        EXTRA_SIDEBAR["extraSideBar.ts<br/>.vuepress/extraSideBar.ts:1"]
        FOOTER["footer.ts<br/>.vuepress/footer.ts:4"]
        NAVBAR["navbar.ts<br/>.vuepress/navbar.ts"]
        SIDEBAR["sidebar.ts<br/>.vuepress/sidebar.ts"]
    end
    
    subgraph "defineConfig_Scope"
        CONFIG_TS["defineConfig()<br/>.vuepress/config.ts:24"]
        TITLE["title<br/>.vuepress/config.ts:25"]
        DESC["description<br/>.vuepress/config.ts:26-27"]
        HEAD["head_array<br/>.vuepress/config.ts:28-54"]
        PERMALINK["permalink<br/>.vuepress/config.ts:55"]
        WATCH["extraWatchFiles<br/>.vuepress/config.ts:58"]
        MARKDOWN["markdown_config<br/>.vuepress/config.ts:59-64"]
        PLUGINS["plugins_array<br/>.vuepress/config.ts:66-124"]
        THEME_CONFIG["themeConfig<br/>.vuepress/config.ts:126-145"]
    end
    
    AUTHOR --> THEME_CONFIG
    DOMAIN --> PLUGINS
    TAGS --> PLUGINS
    
    EXTRA_SIDEBAR --> THEME_CONFIG
    FOOTER --> THEME_CONFIG
    NAVBAR --> THEME_CONFIG
    SIDEBAR --> THEME_CONFIG
    
    THEME_CONFIG --> CONFIG_TS
    CONFIG_TS --> HEAD
    CONFIG_TS --> MARKDOWN
    CONFIG_TS --> PLUGINS
```

Sources: [.vuepress/config.ts:1-146](), [.vuepress/footer.ts:1-4](), [.vuepress/extraSideBar.ts:1-4]()

### Key Configuration Elements

- **Site Metadata** ([.vuepress/config.ts:25-27]()): `title` and `description` defined for the knowledge base.
- **Constants** ([.vuepress/config.ts:7-22]()): `author` ("程序员鱼皮"), `domain` ("https://ai.codefather.cn"), and `tags` array.
- **Head Elements** ([.vuepress/config.ts:28-54]()): Favicon inclusion, SEO keywords, and Baidu analytics script injection (`6998d638562bceef30be297767e91d64`).
- **Markdown Configuration** ([.vuepress/config.ts:59-64]()): `lineNumbers: true` and `extractHeaders` supporting levels `h2` through `h6`.

Sources: [.vuepress/config.ts:1-64]()

---

## Plugin Chain Processing

VuePress applies 10 plugins sequentially during build execution [.vuepress/config.ts:66-124]():

| Plugin | Package Name | Configuration | Code Reference |
|--------|--------------|---------------|----------------|
| **back-to-top** | `@vuepress/back-to-top` | None | [.vuepress/config.ts:67]() |
| **google-analytics** | `@vuepress/google-analytics` | `ga: "GTM-WVS9HM6W"` | [.vuepress/config.ts:69-74]() |
| **medium-zoom** | `@vuepress/medium-zoom` | None | [.vuepress/config.ts:75]() |
| **seo** | `seo` | Custom functions (`siteTitle`, `title`, `description`, etc.) | [.vuepress/config.ts:77-93]() |
| **sitemap** | `sitemap` | `hostname: domain` | [.vuepress/config.ts:95-100]() |
| **baidu-autopush** | `vuepress-plugin-baidu-autopush` | None | [.vuepress/config.ts:102]() |
| **tags** | `vuepress-plugin-tags` | None | [.vuepress/config.ts:104]() |
| **code-copy** | `vuepress-plugin-code-copy` | `successText: "代码已复制"` | [.vuepress/config.ts:106-111]() |
| **feed** | `feed` | `canonical_base: domain`, `count: 10000` | [.vuepress/config.ts:113-121]() |
| **img-lazy** | `img-lazy` | None | [.vuepress/config.ts:123]() |

Sources: [.vuepress/config.ts:66-124](), [package.json:14-28]()

---

## Layout and Theme Integration

The custom theme relies on `Page.vue` [.vuepress/theme/components/Page.vue:1]() and `PageSidebarTocLink.vue` [.vuepress/theme/components/PageSidebarTocLink.vue:1]() to render structured page content and right-side table of contents.

### Page and TOC Components

- **`Page.vue` Structure**: Renders `<Content class="theme-default-content custom-content" />`, `<PageEdit />`, `<PageNav />`, and the `.toc-container-sidebar` container holding `PageSidebarToc` [.vuepress/theme/components/Page.vue:1-27]().
- **`PageSidebarTocLink.vue` Functionality**: Implements functional rendering to construct recursive sub-headers (`renderChildren`) up to a calculated `maxDepth`, matching active routes via `isActive` [.vuepress/theme/components/PageSidebarTocLink.vue:1-101]().

Sources: [.vuepress/theme/components/Page.vue:1-44](), [.vuepress/theme/components/PageSidebarTocLink.vue:1-101]()

---

## Static File Output and Metadata

The final phase outputs compiled assets and generated metadata to `.vuepress/dist/` [package.json:11]().

- **Sitemap & Feed**: Generated via plugins using `domain` as `hostname` and `canonical_base` [.vuepress/config.ts:95-100, 113-121]().
- **SEO Generation**: Dynamic meta tags populated via `vuepress-plugin-seo` [.vuepress/config.ts:77-93]().

Sources: [.vuepress/config.ts:77-121](), [package.json:10-11]()

---

# Page: Glossary

# Glossary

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



This page defines codebase-specific terminology, technical jargon, and domain concepts utilized within the `ai-guide` repository. It serves as a comprehensive reference for developers, maintainers, and content contributors to ensure consistency across the technical architecture, VuePress configuration, and the AI knowledge base.

---

## 1. Core Project Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Vibe Coding** | A coding philosophy emphasizing rapid prototyping and "vibing" with AI models to generate functional products without deep manual coding. | [README.md:33-40]() |
| **AI Guide (鱼皮的 AI 指南)** | The primary structured knowledge base containing core AI concepts, tools, and programming techniques. | [.vuepress/sidebars/ai.ts:5-14]() |
| **OpenClaw** | An open-source AI agent project featured in the tutorial ecosystem for building automated workflows. | [AI/README.md:1-58]() |
| **Industry News (AI 行业资讯)** | A temporal archive of AI developments organized by year and month. | [.vuepress/sidebars/ai.ts:46-55]() |
| **去AI味 (Removing AI-generated Tone)** | Practical copywriting and prompt engineering techniques used to make AI-generated text sound natural and human-like. | [README.md:102-102]() |

Sources: [README.md:33-40](), [.vuepress/sidebars/ai.ts:5-14](), [AI/README.md:1-58](), [.vuepress/sidebars/ai.ts:46-55](), [README.md:102-102]()

---

## 2. VuePress Technical Vocabulary

These terms refer to specific components, layout files, and configuration modules within the VuePress-based static site generator.

### Navigation and Sidebar Configuration
*   **`sidebars/ai.ts`**: The TypeScript configuration file that defines the hierarchical navigation tree and collapsible sections for the general AI knowledge base. [.vuepress/sidebars/ai.ts:1-14]()
*   **`extraSideBar.ts`**: A custom data structure and configuration script used to inject community-focused widgets (QR codes, WeChat groups, resource downloads) into the sidebar UI. [.vuepress/sidebars/ai.ts:1-171]()
*   **`defineConfig`**: The wrapper function used to define site-wide configurations including metadata, head tags, and plugins. [README.md:1-140]()

### TOC (Table of Contents) Components
The system uses a custom sidebar-based table of contents rather than default VuePress header lists:
*   **`PageSidebarToc`**: The main component responsible for rendering the table of contents for a specific page. [.vuepress/sidebars/ai.ts:1-171]()
*   **`PageSidebarTocLink`**: A functional component handling recursive rendering of header links and active states based on scroll position. [.vuepress/sidebars/ai.ts:1-171]()
*   **`toc-container-sidebar`**: The CSS class defining the right-hand sticky container for the table of contents. [.vuepress/sidebars/ai.ts:1-171]()

Sources: [.vuepress/sidebars/ai.ts:1-171](), [README.md:1-140]()

---

## 3. Automation and Deployment Terms

### Script-Based Content Management
The repository utilizes Node.js utility scripts to automate metadata synchronization and navigation generation across large volumes of Markdown files.
*   **`generate:sidebar`**: A command that triggers `generateSidebar.js` to scan the filesystem and update navigation structures. [README.md:1-140]()
*   **`generate:readme`**: A command that triggers `genReadme.js` to synchronize directory contents with local `README.md` files. [README.md:1-140]()
*   **`pre-docs:build`**: A lifecycle hook ensuring sidebar and README files are updated prior to production builds. [README.md:1-140]()

### Deployment Pipeline
*   **`coscmd`**: The Tencent Cloud CLI tool used to upload generated static assets to a Cloud Object Storage (COS) bucket. [AI/README.md:1-158]()
*   **`send-email.js`**: A utility script using `nodemailer` to notify administrators of deployment status. [AI/README.md:1-158]()

Sources: [README.md:1-140](), [AI/README.md:1-158]()

---

## 4. Domain Concepts (AI and Programming)

*   **GRPO (Group Relative Policy Optimization)**: An advanced reinforcement learning algorithm analyzed within DeepSeek technical documentation. [AI/README.md:29-36]()
*   **MoE (Mixture of Experts)**: A sparse neural network architecture utilized by modern frontier models like DeepSeek-V3 and Llama 4. [AI/README.md:135-135]()
*   **MCP (Model Context Protocol)**: An open standard protocol for connecting AI models securely to external data sources and developer tools. [AI/README.md:123-123](), [AI/README.md:161-161]()
*   **DeepSeek Harness**: Specialized tooling and integration wrappers designed to orchestrate DeepSeek models within coding environments. [AI/README.md:29-46]()
*   **Agent Skills**: Modular capabilities and tool definitions assigned to autonomous AI agents to execute specific tasks (e.g., file reading, web browsing, API calls). [AI/README.md:67-67]()

Sources: [AI/README.md:29-36](), [AI/README.md:135-135](), [AI/README.md:123-123](), [AI/README.md:161-161](), [AI/README.md:29-46](), [AI/README.md:67-67]()

---

## 5. Architectural Diagrams

### Content to Code Mapping
This diagram bridges conceptual knowledge base sections with their corresponding VuePress configuration and sidebar entities.

**Diagram: Knowledge Base Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (UI/Content)"
        A["Vibe Coding Tutorial"]
        B["AI Industry News"]
        C["DeepSeek Docs"]
        D["Community Widgets"]
    end

    subgraph "Code Entity Space (Implementation)"
        A1["/translations/ / vibe-coding /"]
        A2["generateSidebar.js (script)"]
        B1["/AI/AI行业资讯/"]
        B2["ai.ts (sidebar config)"]
        C1["/AI/关于DeepSeek/"]
        D1["extraSideBar.ts (config)"]
    end

    A --> A1
    A1 -.-> A2
    B --> B1
    B1 --> B2
    C --> C1
    D --> D1
```
Sources: [README.md:26-29](), [.vuepress/sidebars/ai.ts:46-55](), [AI/README.md:29-36]()

### Data Flow for Build and Deployment
This diagram maps the transition from local development commands to automated static site generation and deployment.

**Diagram: Build and Deployment Pipeline**
```mermaid
graph LR
    subgraph "Local Development"
        Dev["docs:dev"]
        Build["docs:build"]
        Gen["pre-docs:build"]
    end

    subgraph "Automation & Deployment"
        Workflow["GitHub Actions"]
        COS["coscmd upload"]
        Mail["send-email.js"]
    end

    Gen --> Build
    Build --> Workflow
    Workflow --> COS
    COS --> Mail
```
Sources: [README.md:1-140](), [AI/README.md:1-158]()