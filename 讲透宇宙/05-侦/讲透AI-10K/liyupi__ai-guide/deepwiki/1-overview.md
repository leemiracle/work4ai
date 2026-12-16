<!-- source: DeepWiki mcp.deepwiki.com · repo liyupi/ai-guide · page 1 Overview · fetched 2026-11-19 -->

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

