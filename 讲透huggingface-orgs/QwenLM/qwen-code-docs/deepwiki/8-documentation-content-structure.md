<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/qwen-code-docs · page 8 Documentation Content Structure · fetched 2026-11-18 -->

# Documentation Content Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/content/de/index.md](website/content/de/index.md)
- [website/content/en/index.md](website/content/en/index.md)
- [website/content/zh/_meta.ts](website/content/zh/_meta.ts)
- [website/content/zh/cli/_meta.ts](website/content/zh/cli/_meta.ts)
- [website/content/zh/core/_meta.ts](website/content/zh/core/_meta.ts)
- [website/content/zh/examples/_meta.ts](website/content/zh/examples/_meta.ts)
- [website/content/zh/index.md](website/content/zh/index.md)
- [website/content/zh/tools/_meta.ts](website/content/zh/tools/_meta.ts)

</details>



## Purpose and Scope

This document describes the organization and structure of the Qwen Code documentation content stored in the `website/content/` directory. It covers the hierarchical arrangement of MDX files, the role of `_meta.ts` navigation metadata files, and the major documentation sections that make up the Qwen Code documentation site. This document focuses on the content files themselves rather than how they are rendered; for information about MDX rendering and component integration, see [MDX Content Rendering](#4.2).

The documentation supports 6 languages (English, Chinese, German, French, Russian, Japanese) with parallel content structures maintained in separate language directories.

---

## Content Directory Structure

The documentation content is organized in a hierarchical directory structure under `website/content/` with language-specific subdirectories:

```
website/content/
├── en/           # English documentation
├── zh/           # Chinese (中文) documentation
├── de/           # German (Deutsch) documentation
├── fr/           # French (Français) documentation
├── ru/           # Russian (Русский) documentation
└── ja/           # Japanese (日本語) documentation
```

Each language directory contains an identical hierarchical structure of documentation sections, with content translated to the respective language.

### Language Directory Layout

```mermaid
graph TB
    LangDir["[lang]/ directory"]
    
    IndexMD["index.md<br/>(Root landing page)"]
    MetaTS["_meta.ts<br/>(Root navigation metadata)"]
    
    TopLevel["Top-level pages:<br/>deployment.md, architecture.md,<br/>troubleshooting.md, etc."]
    
    CLIDir["cli/<br/>(CLI documentation section)"]
    CoreDir["core/<br/>(Core system section)"]
    ToolsDir["tools/<br/>(Tools reference section)"]
    ExamplesDir["examples/<br/>(Code examples section)"]
    
    CLIMeta["cli/_meta.ts"]
    CoreMeta["core/_meta.ts"]
    ToolsMeta["tools/_meta.ts"]
    ExamplesMeta["examples/_meta.ts"]
    
    CLIPages["cli/*.md<br/>(commands.md, configuration.md, etc.)"]
    CorePages["core/*.md<br/>(tools-api.md, memport.md)"]
    ToolsPages["tools/*.md<br/>(file-system.md, shell.md, etc.)"]
    ExamplesPages["examples/*.md<br/>(proxy-script.md)"]
    
    LangDir --> IndexMD
    LangDir --> MetaTS
    LangDir --> TopLevel
    
    LangDir --> CLIDir
    LangDir --> CoreDir
    LangDir --> ToolsDir
    LangDir --> ExamplesDir
    
    CLIDir --> CLIMeta
    CLIDir --> CLIPages
    
    CoreDir --> CoreMeta
    CoreDir --> CorePages
    
    ToolsDir --> ToolsMeta
    ToolsDir --> ToolsPages
    
    ExamplesDir --> ExamplesMeta
    ExamplesDir --> ExamplesPages
```

**Sources:** [website/content/en/index.md:1-41](), [website/content/zh/index.md:1-40](), [website/content/de/index.md:1-40]()

---

## Navigation Metadata System

### The `_meta.ts` File Format

Navigation structure is defined using `_meta.ts` TypeScript files that export an object mapping file/directory names to display titles. These files control:

- The order of navigation items in the sidebar
- Display titles for each section/page
- Hierarchical organization of documentation sections

#### Root Navigation Metadata

The root-level `_meta.ts` file defines the top-level navigation structure:

```typescript
// Example from website/content/zh/_meta.ts
export default {
  index: "欢迎阅读 Qwen Code 文档",
  deployment: "执行与部署",
  architecture: "架构概述",
  cli: "CLI 使用指南",
  core: "核心详情",
  tools: "工具集合",
  checkpointing: "检查点功能",
  extension: "扩展开发",
  "ide-integration": "IDE 集成",
  telemetry: "可观测性",
  examples: "示例代码",
  npm: "包管理",
  // ... additional entries
};
```

**Key characteristics:**
- Keys correspond to file/directory names (without `.md` extension)
- Values are the localized display titles
- Order of keys determines sidebar display order
- Directories (like `cli`, `core`, `tools`) require both a directory and a nested `_meta.ts` file

**Sources:** [website/content/zh/_meta.ts:1-23]()

#### Section-Level Metadata

Each major section directory contains its own `_meta.ts` file defining the navigation for that section:

| Section | Metadata File | Purpose |
|---------|---------------|---------|
| CLI | `cli/_meta.ts` | Navigation for CLI commands, configuration, authentication |
| Core | `core/_meta.ts` | Navigation for core system architecture and APIs |
| Tools | `tools/_meta.ts` | Navigation for individual tool documentation pages |
| Examples | `examples/_meta.ts` | Navigation for example code and scripts |

**Example: Tools Section Metadata**

```typescript
// website/content/zh/tools/_meta.ts
export default {
  index: "工具概述",
  "file-system": "文件系统工具",
  "multi-file": "多文件读取工具",
  shell: "Shell 工具",
  "web-fetch": "Web 获取工具",
  "web-search": "Web 搜索工具",
  memory: "内存工具",
  "todo-write": "Todo 写入工具",
  "mcp-server": "MCP 服务器",
};
```

**Sources:** [website/content/zh/tools/_meta.ts:1-12](), [website/content/zh/cli/_meta.ts:1-11](), [website/content/zh/core/_meta.ts:1-6](), [website/content/zh/examples/_meta.ts:1-4]()

### Metadata Processing Flow

```mermaid
graph LR
    Request["URL Request<br/>/zh/tools/shell"]
    
    GetPageMap["getPageMap()<br/>function"]
    
    LoadRootMeta["Load zh/_meta.ts"]
    LoadToolsMeta["Load zh/tools/_meta.ts"]
    
    BuildNav["Build navigation<br/>structure"]
    
    SidebarData["pageMap object<br/>(navigation data)"]
    
    Sidebar["Nextra Sidebar<br/>component"]
    
    Request --> GetPageMap
    GetPageMap --> LoadRootMeta
    GetPageMap --> LoadToolsMeta
    
    LoadRootMeta --> BuildNav
    LoadToolsMeta --> BuildNav
    
    BuildNav --> SidebarData
    SidebarData --> Sidebar
```

The `getPageMap` function (referenced in system architecture) loads all `_meta.ts` files for a given language and constructs a navigation tree that Nextra uses to render the sidebar.

**Sources:** System diagrams (Diagram 2, Diagram 6)

---

## Major Documentation Sections

### Root Index Page

Each language has an `index.md` file that serves as the documentation landing page. This page provides:

1. **Welcome message** introducing Qwen Code
2. **Overview** of the system architecture (REPL environment, `packages/cli`, `packages/core`)
3. **Navigation guide** listing all major documentation sections with descriptions

The index pages are structured consistently across languages but with localized content.

**English Index Structure:**

| Section | Description |
|---------|-------------|
| Lines 1-3 | Welcome header and introduction |
| Lines 5-7 | Overview explaining Qwen Code architecture |
| Lines 9-40 | Hierarchical list of documentation sections |

**Sources:** [website/content/en/index.md:1-41](), [website/content/zh/index.md:1-40](), [website/content/de/index.md:1-40]()

### CLI Documentation Section

The `cli/` directory contains comprehensive documentation for the command-line interface component (`packages/cli`):

```mermaid
graph TB
    CLIIndex["cli/index.md<br/>'CLI Overview'"]
    
    Commands["cli/commands.md<br/>'Commands Reference'"]
    Config["cli/configuration.md<br/>'Configuration Guide'"]
    Auth["cli/authentication.md<br/>'Authentication Settings'"]
    OpenAI["cli/openai-auth.md<br/>'OpenAI Authentication'"]
    TokenCache["cli/token-caching.md<br/>'Token Caching'"]
    Themes["cli/themes.md<br/>'Theme Configuration'"]
    Tutorials["cli/tutorials.md<br/>'Usage Tutorials'"]
    
    CLIIndex --> Commands
    CLIIndex --> Config
    CLIIndex --> Auth
    CLIIndex --> OpenAI
    CLIIndex --> TokenCache
    CLIIndex --> Themes
    CLIIndex --> Tutorials
```

**Key pages:**
- **commands.md**: Reference for all available CLI commands
- **configuration.md**: Configuration file options and settings
- **authentication.md**: Authentication setup and management
- **themes.md**: Terminal theme customization
- **tutorials.md**: Step-by-step usage guides

**Sources:** [website/content/en/index.md:15-22](), [website/content/zh/cli/_meta.ts:1-11]()

### Core System Documentation

The `core/` directory documents the server-side component (`packages/core`):

```mermaid
graph TB
    CoreIndex["core/index.md<br/>'Core Introduction'"]
    
    ToolsAPI["core/tools-api.md<br/>'Tools API'"]
    Memport["core/memport.md<br/>'Memory Import Processor'"]
    
    CoreIndex --> ToolsAPI
    CoreIndex --> Memport
```

**Content focus:**
- **core/index.md**: Architecture overview of the core server
- **core/tools-api.md**: How tools are managed, exposed, and invoked
- **core/memport.md**: Memory import processing system

**Sources:** [website/content/en/index.md:23-25](), [website/content/zh/core/_meta.ts:1-6]()

### Tools Documentation Section

The `tools/` directory provides detailed reference documentation for each available tool:

#### Tools Inventory

| Tool File | Tool Name | Function |
|-----------|-----------|----------|
| `file-system.md` | File System Tools | `read_file`, `write_file` operations |
| `multi-file.md` | Multi-File Read | `read_many_files` batch operations |
| `shell.md` | Shell Tool | `run_shell_command` execution |
| `web-fetch.md` | Web Fetch Tool | `web_fetch` HTTP requests |
| `web-search.md` | Web Search Tool | `web_search` functionality |
| `memory.md` | Memory Tool | `save_memory` persistence |
| `todo-write.md` | Todo Write Tool | Task management |
| `mcp-server.md` | MCP Server | Model Context Protocol integration |

**Documentation structure for each tool:**
- Tool purpose and use cases
- Function signatures and parameters
- Examples of invocation
- Configuration options
- Error handling and troubleshooting

**Sources:** [website/content/en/index.md:26-33](), [website/content/zh/tools/_meta.ts:1-12]()

### Additional Documentation Sections

#### Top-Level Pages

Several important pages exist at the root level of each language directory:

| Page | Content |
|------|---------|
| `deployment.md` | Execution and deployment instructions |
| `architecture.md` | High-level system architecture overview |
| `troubleshooting.md` | Common issues and FAQ |
| `checkpointing.md` | Checkpointing feature documentation |
| `extension.md` | Extension development guide |
| `ide-integration.md` | IDE integration setup |
| `telemetry.md` | Observability and telemetry |
| `subagents.md` | Subagent system documentation |
| `npm.md` | Package structure details |
| `tos-privacy.md` | Terms of service and privacy |

#### Examples Section

The `examples/` directory contains practical code examples:

```mermaid
graph LR
    ExamplesIndex["examples/index.md<br/>(if exists)"]
    ProxyScript["examples/proxy-script.md<br/>'Proxy Script Example'"]
    
    ExamplesIndex --> ProxyScript
```

**Sources:** [website/content/en/index.md:13-38](), [website/content/zh/examples/_meta.ts:1-4]()

---

## Multi-Language Content Coordination

### Content Synchronization

All 6 language directories maintain parallel structures:

```mermaid
graph TB
    subgraph "Content Files"
        EN_Index["en/index.md"]
        ZH_Index["zh/index.md"]
        DE_Index["de/index.md"]
        FR_Index["fr/index.md"]
        RU_Index["ru/index.md"]
        JA_Index["ja/index.md"]
    end
    
    subgraph "Navigation Metadata"
        EN_Meta["en/_meta.ts"]
        ZH_Meta["zh/_meta.ts"]
        DE_Meta["de/_meta.ts"]
        FR_Meta["fr/_meta.ts"]
        RU_Meta["ru/_meta.ts"]
        JA_Meta["ja/_meta.ts"]
    end
    
    ContentStructure["Common Content<br/>Structure"]
    
    ContentStructure --> EN_Index
    ContentStructure --> ZH_Index
    ContentStructure --> DE_Index
    ContentStructure --> FR_Index
    ContentStructure --> RU_Index
    ContentStructure --> JA_Index
    
    ContentStructure --> EN_Meta
    ContentStructure --> ZH_Meta
    ContentStructure --> DE_Meta
    ContentStructure --> FR_Meta
    ContentStructure --> RU_Meta
    ContentStructure --> JA_Meta
```

**Synchronization requirements:**
- File names must match across all languages
- Directory structures must be identical
- `_meta.ts` files must contain the same keys (with localized values)
- Internal links must use relative paths that work across languages

### Language-Specific Routing

The URL pattern `/{lang}/{path}` routes to the corresponding content file:

| URL | Resolves to |
|-----|-------------|
| `/en/tools/shell` | `content/en/tools/shell.md` |
| `/zh/tools/shell` | `content/zh/tools/shell.md` |
| `/de/cli/configuration` | `content/de/cli/configuration.md` |

This routing is handled by the `[lang]/[[...mdxPath]]` dynamic route pattern (see [Language Routing and Detection](#4.1)).

**Sources:** [website/content/en/index.md:1-41](), [website/content/zh/index.md:1-40](), [website/content/de/index.md:1-40]()

---

## Content File Characteristics

### MDX Format

All documentation files use the `.md` extension but support MDX features:
- Standard Markdown syntax (headers, lists, links, code blocks)
- React components (custom images, callouts, tabs)
- Frontmatter metadata (optional)

### Internal Link Patterns

Documentation uses relative links that preserve language context:

```markdown
<!-- From en/index.md -->
- [Execution and Deployment](./deployment.md)
- [CLI Introduction](./cli/index.md)
- [Tools Overview](./tools/index.md)
```

These relative paths automatically resolve within the current language context when rendered.

### Content Organization Principles

1. **Index-based hierarchy**: Each major section has an `index.md` serving as the section landing page
2. **Flat file structure**: Files within a section directory are not further nested
3. **Consistent naming**: File names use kebab-case (e.g., `ide-integration.md`)
4. **Metadata-driven navigation**: Display order and titles come from `_meta.ts`, not file names

**Sources:** [website/content/en/index.md:13-36]()

---

## Documentation Maintenance Workflow

### Adding a New Documentation Page

To add a new page to the documentation:

1. **Create the MDX file** in the appropriate section directory (e.g., `content/en/cli/new-feature.md`)
2. **Update the `_meta.ts`** file in that section to include the new page:
   ```typescript
   export default {
     // ... existing entries
     "new-feature": "New Feature Guide",
   };
   ```
3. **Replicate across languages**: Create translated versions in all 6 language directories
4. **Update `_meta.ts`** files for all languages with localized titles

### Adding a New Documentation Section

To add a new top-level section:

1. **Create the directory** (e.g., `content/en/new-section/`)
2. **Create `index.md`** as the section landing page
3. **Create `_meta.ts`** to define navigation within the section
4. **Update root `_meta.ts`** to include the new section:
   ```typescript
   export default {
     // ... existing entries
     "new-section": "New Section Title",
   };
   ```
5. **Replicate structure** across all language directories

**Sources:** [website/content/zh/_meta.ts:1-23](), [website/content/zh/tools/_meta.ts:1-12]()

---

## Summary

The Qwen Code documentation content is structured as a hierarchical system of MDX files organized by language and section. The `_meta.ts` metadata files define navigation structure and display titles, enabling Nextra to generate a consistent sidebar across all languages. The content covers four major areas:

1. **CLI documentation** (`cli/`) - Command-line interface usage and configuration
2. **Core documentation** (`core/`) - Server-side architecture and APIs  
3. **Tools documentation** (`tools/`) - Individual tool reference pages
4. **Examples and guides** - Practical usage examples and integration guides

This structure supports 6 languages with parallel content trees, ensuring consistent navigation and organization across all localized versions of the documentation site.

---

