<!-- source: DeepWiki mcp.deepwiki.com · repo dair-ai/Prompt-Engineering-Guide · page 2 Documentation Platform Architecture · fetched 2026-11-19 -->

# Documentation Platform Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [components/CopyPageDropdown.tsx](components/CopyPageDropdown.tsx)
- [components/TabsComponent.tsx](components/TabsComponent.tsx)
- [img/agents/simple-dr-agent.png](img/agents/simple-dr-agent.png)
- [img/introduction/sky.png](img/introduction/sky.png)
- [img/llama-1.png](img/llama-1.png)
- [middleware.js](middleware.js)
- [next.config.js](next.config.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [pages/_meta.ar.json](pages/_meta.ar.json)
- [pages/_meta.en.json](pages/_meta.en.json)
- [pages/about.en.mdx](pages/about.en.mdx)
- [pages/agents/_meta.en.json](pages/agents/_meta.en.json)
- [pages/agents/context-engineering.en.mdx](pages/agents/context-engineering.en.mdx)
- [pages/api/getPageContent.ts](pages/api/getPageContent.ts)
- [pages/applications/generating.en.mdx](pages/applications/generating.en.mdx)
- [pages/index.ar.mdx](pages/index.ar.mdx)
- [pages/introduction.en.mdx](pages/introduction.en.mdx)
- [pages/models/collection.kr.mdx](pages/models/collection.kr.mdx)
- [pages/models/flan.kr.mdx](pages/models/flan.kr.mdx)
- [pages/models/gpt-4.kr.mdx](pages/models/gpt-4.kr.mdx)
- [pages/models/llama.kr.mdx](pages/models/llama.kr.mdx)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [theme.config.tsx](theme.config.tsx)
- [tsconfig.json](tsconfig.json)

</details>



## Purpose and Scope

This document covers the technical infrastructure powering the Prompt Engineering Guide documentation platform. It details the build system, framework configuration, custom components, API routes, and internationalization system that enable the static site generation and interactive features.

For information about the content organization and educational material structure, see [Overview](#1). For details on internationalization content patterns, see [Internationalization System](#2.3).

## Technology Stack Overview

The platform is built on Next.js 13 with Nextra as the static site generator framework. The following diagram shows the core dependencies and their relationships:

**Dependency Architecture**

```mermaid
graph TB
    subgraph "Framework Layer"
        Next["next@13.5.6"]
        Nextra["nextra@2.13.2"]
        Theme["nextra-theme-docs@2.13.2"]
    end
    
    subgraph "UI Libraries"
        React["react@18.2.0"]
        ReactDOM["react-dom@18.2.0"]
        FontAwesome["@fortawesome/*"]
    end
    
    subgraph "Build Tools"
        TypeScript["typescript@4.9.5"]
        SVGR["@svgr/webpack@8.1.0"]
        Git["@napi-rs/simple-git@0.1.19"]
    end
    
    subgraph "Utilities"
        Clsx["clsx@2.1.0"]
        Katex["katex@0.16.27"]
        Analytics["@vercel/analytics@0.1.11"]
    end
    
    Next --> React
    Next --> ReactDOM
    Nextra --> Next
    Theme --> Nextra
    Theme --> React
    
    Next -.uses.-> TypeScript
    Next -.uses.-> SVGR
    Next -.uses.-> Git
    
    Theme -.uses.-> Clsx
    Theme -.uses.-> Katex
    Next -.uses.-> Analytics
```

**Key Dependencies Table**

| Category | Package | Version | Purpose |
|----------|---------|---------|---------|
| Framework | `next` | 13.5.6 | React framework with SSR/SSG |
| Generator | `nextra` | 2.13.2 | MDX-based documentation generator |
| Theme | `nextra-theme-docs` | 2.13.2 | Documentation theme for Nextra |
| Runtime | `react` | 18.2.0 | UI library |
| Build | `typescript` | 4.9.5 | Type checking and compilation |
| Math | `katex` | 0.16.27 | LaTeX math rendering |
| Icons | `@fortawesome/fontawesome-svg-core` | 6.5.1 | Icon system |
| Utils | `clsx` | 2.1.0 | Conditional className utilities |

Sources: [package.json:1-40](), [pnpm-lock.yaml:1-60]()

## Build System Architecture

The build system uses `pnpm` as the package manager with Next.js scripts for development and production builds.

**Build Pipeline**

```mermaid
graph LR
    subgraph "Development Flow"
        DevCmd["pnpm dev"]
        NextDev["next dev"]
        LiveReload["Live Reload<br/>localhost:3000"]
    end
    
    subgraph "Production Flow"
        BuildCmd["pnpm build"]
        NextBuild["next build"]
        StaticOutput[".next/<br/>Static Output"]
    end
    
    subgraph "Deployment"
        StartCmd["pnpm start"]
        NextStart["next start"]
        Server["Production Server"]
    end
    
    DevCmd --> NextDev --> LiveReload
    BuildCmd --> NextBuild --> StaticOutput
    StartCmd --> NextStart --> Server
    StaticOutput -.used by.-> NextStart
```

**Build Scripts**

| Script | Command | Purpose |
|--------|---------|---------|
| `dev` | `next dev` | Start development server with hot reload |
| `build` | `next build` | Build optimized production bundle |
| `start` | `next start` | Start production server |

**Next.js Configuration with Nextra Integration**

The build is configured through `withNextra` wrapper that adds MDX processing and theme support:

```mermaid
graph TB
    NextConfig["next.config.js"]
    WithNextra["withNextra()"]
    NextraConfig["Nextra Config Object"]
    ExportedConfig["Exported Config"]
    
    NextConfig --> WithNextra
    WithNextra --> NextraConfig
    
    NextraConfig --> Theme["theme: 'nextra-theme-docs'"]
    NextraConfig --> ThemeConfig["themeConfig: './theme.config.tsx'"]
    NextraConfig --> Latex["latex: true"]
    
    NextraConfig --> I18nConfig["i18n config"]
    NextraConfig --> WebpackConfig["webpack() customization"]
    
    I18nConfig --> Locales["locales: [14 languages]"]
    I18nConfig --> DefaultLocale["defaultLocale: 'en'"]
    
    WebpackConfig --> SVGRule["SVG loader for icons"]
    
    WithNextra --> ExportedConfig
```

Sources: [next.config.js:1-27](), [package.json:5-8]()

## Theme Configuration System

The `theme.config.tsx` file defines the documentation theme behavior, branding, and custom components through the `DocsThemeConfig` interface.

**Theme Configuration Structure**

```mermaid
graph TB
    ThemeConfig["theme.config.tsx<br/>DocsThemeConfig"]
    
    ThemeConfig --> Logo["logo: JSX Element"]
    ThemeConfig --> I18n["i18n: LocaleConfig[]"]
    ThemeConfig --> Head["head: UseHead()"]
    ThemeConfig --> Project["project.link"]
    ThemeConfig --> Chat["chat.link"]
    ThemeConfig --> Footer["footer.text"]
    ThemeConfig --> Search["search.placeholder"]
    ThemeConfig --> GitTimestamp["gitTimestamp()"]
    ThemeConfig --> Components["components.pre"]
    ThemeConfig --> Main["main()"]
    ThemeConfig --> Navbar["navbar.extraContent"]
    
    Logo --> SVG["Custom SVG<br/>3 circles"]
    Logo --> Text["'Prompt Engineering Guide'"]
    
    I18n --> Locale1["en: English"]
    I18n --> Locale2["zh: 中文"]
    I18n --> Locale3["kr: 한국어"]
    I18n --> LocaleN["...11 more"]
    
    Head --> Title["Dynamic title"]
    Head --> Meta["OG meta tags"]
    Head --> Favicon["SVG favicons<br/>light + dark"]
    
    Components --> Pre["Pre component<br/>code blocks"]
    
    Main --> CopyDropdown["CopyPageDropdown<br/>English pages only"]
    
    Navbar --> ServicesButton["Services button<br/>/services link"]
    
    GitTimestamp --> Sponsor["SerpAPI sponsor"]
```

**Key Configuration Values**

| Property | Value | Purpose |
|----------|-------|---------|
| `theme` | `'nextra-theme-docs'` | Uses Nextra documentation theme |
| `themeConfig` | `'./theme.config.tsx'` | Points to theme configuration file |
| `latex` | `true` | Enables LaTeX/KaTeX math rendering |
| `project.link` | `'https://github.com/dair-ai/...'` | GitHub repository link |
| `chat.link` | `'https://discord.gg/YbMT8k6GfX'` | Discord community link |
| `docsRepositoryBase` | `'https://github.com/dair-ai/.../tree/main/'` | Edit page base URL |

**Internationalization Configuration**

The theme supports 14 locales configured in the `i18n` array:

```typescript
i18n: [
  { locale: 'en', text: 'English' },
  { locale: 'zh', text: '中文' },
  { locale: 'jp', text: '日本語'},
  { locale: 'pt', text: 'Português' },
  { locale: 'it', text: 'Italian' },
  { locale: 'tr', text: 'Türkçe' },
  { locale: 'es', text: 'Español' },
  { locale: 'fr', text: 'Français' },
  { locale: 'kr', text: '한국어' },
  { locale: 'ca', text: 'Català' },
  { locale: 'fi', text: 'Finnish' },
  { locale: 'ru', text: 'Русский' },
  { locale: 'de', text: 'Deutsch' },
  { locale: 'ar', text: 'العربية' }
]
```

Sources: [theme.config.tsx:1-150](), [next.config.js:8-11]()

## Custom React Components

The platform includes custom React components that extend Nextra's default functionality for enhanced user experience.

**Component Architecture**

```mermaid
graph TB
    subgraph "Custom Components"
        CopyDropdown["CopyPageDropdown"]
        TabsComp["TabsComponent"]
        Pre["Pre"]
    end
    
    subgraph "CopyPageDropdown Features"
        Dropdown["Dropdown Menu"]
        CopyMD["Copy as Markdown"]
        ViewMD["View as Markdown"]
        OpenClaude["Open in Claude"]
        OpenChatGPT["Open in ChatGPT"]
    end
    
    subgraph "API Integration"
        GetContent["/api/getPageContent"]
        GitHub["GitHub Raw Content"]
    end
    
    subgraph "External Services"
        ClaudeAI["claude.ai/new"]
        ChatGPTCom["chatgpt.com"]
    end
    
    CopyDropdown --> Dropdown
    Dropdown --> CopyMD
    Dropdown --> ViewMD
    Dropdown --> OpenClaude
    Dropdown --> OpenChatGPT
    
    CopyMD --> GetContent
    ViewMD --> GetContent
    GetContent --> GitHub
    
    OpenClaude --> ClaudeAI
    OpenChatGPT --> ChatGPTCom
```

### CopyPageDropdown Component

This component provides multiple ways to export or share documentation pages with AI assistants.

**State Management**

| State Variable | Type | Purpose |
|----------------|------|---------|
| `isOpen` | `boolean` | Controls dropdown visibility |
| `showMarkdownModal` | `boolean` | Controls markdown preview modal |
| `markdownContent` | `string` | Stores fetched markdown content |
| `copyStatus` | `'idle' \| 'copying' \| 'success'` | Tracks copy operation status |
| `hoveredButton` | `string \| null` | Tracks which button is hovered |

**Cross-Platform Copy Implementation**

The component implements a robust clipboard copy with fallbacks for mobile browsers:

```mermaid
graph TB
    CopyFunc["copyToClipboard(text)"]
    
    CopyFunc --> CheckAPI{"navigator.clipboard<br/>available?"}
    
    CheckAPI -->|Yes| ModernAPI["navigator.clipboard<br/>.writeText()"]
    CheckAPI -->|No| Fallback["Fallback Method"]
    
    Fallback --> CreateTextarea["Create textarea element"]
    CreateTextarea --> CheckIOS{"iOS device?"}
    
    CheckIOS -->|Yes| IOSSelect["createRange() +<br/>getSelection()"]
    CheckIOS -->|No| StandardSelect["select() +<br/>setSelectionRange()"]
    
    IOSSelect --> ExecCopy["document.execCommand('copy')"]
    StandardSelect --> ExecCopy
    
    ModernAPI --> Success["Success"]
    ExecCopy --> Success
```

**API Integration Flow**

```mermaid
sequenceDiagram
    participant User
    participant CopyDropdown as CopyPageDropdown
    participant API as /api/getPageContent
    participant GitHub as GitHub Raw
    
    User->>CopyDropdown: Click "Copy as Markdown"
    CopyDropdown->>CopyDropdown: getPagePath()
    Note over CopyDropdown: Converts route to<br/>.en.mdx path
    
    CopyDropdown->>API: GET ?pagePath=guides/deep-research.en.mdx
    API->>GitHub: fetch raw content
    GitHub-->>API: MDX content
    
    API->>API: Clean content:<br/>- Remove imports<br/>- Remove exports<br/>- Remove frontmatter
    
    API-->>CopyDropdown: { content, pagePath }
    CopyDropdown->>CopyDropdown: copyToClipboard(content)
    CopyDropdown-->>User: Show "Copied!" status
```

**Render Conditions**

The component only renders on English pages (excluding the index):

```typescript
// theme.config.tsx lines 93-95
const isEnglishPage = router.locale === 'en' && router.pathname !== '/';

{isEnglishPage && (
  <CopyPageDropdown />
)}
```

Sources: [components/CopyPageDropdown.tsx:1-547](), [theme.config.tsx:92-114]()

### TabsComponent

Provides multi-model code comparison tabs for showing different OpenAI API usage examples.

**Component Interface**

```typescript
interface TabInfo {
    model: string;
    max_tokens: number;
    messages: Array<{ role: string; content: string }>;
}

interface TabsComponentProps {
    tabsData: TabInfo[];
}
```

**Rendering Logic**

The component generates Python code snippets dynamically:

```mermaid
graph LR
    TabsData["tabsData: TabInfo[]"]
    RenderFunc["renderCodeBlock(tab)"]
    CodeTemplate["Python code template"]
    
    TabsData --> Map["map() over tabs"]
    Map --> RenderFunc
    RenderFunc --> CodeTemplate
    
    CodeTemplate --> Model["model: tab.model"]
    CodeTemplate --> Messages["messages: JSON.stringify()"]
    CodeTemplate --> MaxTokens["max_tokens: tab.max_tokens"]
```

Sources: [components/TabsComponent.tsx:1-45]()

### Pre Component

Custom code block component referenced in theme configuration for syntax highlighting.

Sources: [theme.config.tsx:5](), [theme.config.tsx:90]()

## API Routes

The platform includes Next.js API routes for server-side functionality.

**API Route: /api/getPageContent**

This route fetches and cleans MDX content from GitHub for the CopyPageDropdown component.

```mermaid
graph TB
    Request["GET /api/getPageContent<br/>?pagePath=..."]
    
    Request --> Validate{"pagePath valid?"}
    Validate -->|No| Error400["400: Page path required"]
    Validate -->|Yes| CheckExt{"Ends with .en.mdx?"}
    
    CheckExt -->|No| Error400Lang["400: Only English<br/>pages supported"]
    CheckExt -->|Yes| BuildURL["Build GitHub URL"]
    
    BuildURL --> GitHubURL["https://raw.githubusercontent.com/<br/>dair-ai/Prompt-Engineering-Guide/<br/>main/pages/{pagePath}"]
    
    GitHubURL --> Fetch["fetch() from GitHub"]
    
    Fetch --> CheckResponse{"Response OK?"}
    CheckResponse -->|No| Error404["404: Page not found"]
    CheckResponse -->|Yes| GetText["response.text()"]
    
    GetText --> Clean["Clean content"]
    
    Clean --> RemoveImports["Remove import statements<br/>regex: /^import\s+.*?from\s+.../gm"]
    RemoveImports --> RemoveExports["Remove export statements<br/>regex: /^export\s+.*?;?/gm"]
    RemoveExports --> RemoveFrontmatter["Remove YAML frontmatter<br/>regex: /^---\s*\n[\s\S]*?\n---/m"]
    RemoveFrontmatter --> Trim["trim()"]
    
    Trim --> Response200["200: { content, pagePath }"]
```

**Content Cleaning Process**

| Step | Regex Pattern | Purpose |
|------|---------------|---------|
| 1 | `/^import\s+.*?from\s+['"].*?['"];?\s*$/gm` | Remove MDX import statements |
| 2 | `/^export\s+.*?;?\s*$/gm` | Remove export statements |
| 3 | `/^---\s*\n[\s\S]*?\n---\s*\n/m` | Remove YAML frontmatter |
| 4 | `.trim()` | Remove extra whitespace |

**Error Responses**

| Status | Condition | Error Message |
|--------|-----------|---------------|
| 400 | Missing pagePath | `"Page path is required"` |
| 400 | Non-.en.mdx file | `"Only English pages are supported"` |
| 404 | GitHub fetch fails | `"Page not found"` (includes attempted URL) |
| 500 | Server error | `"Failed to fetch page content"` |

Sources: [pages/api/getPageContent.ts:1-58]()

## TypeScript Configuration

The project uses TypeScript 4.9.5 with configuration optimized for Next.js.

**TypeScript Compiler Options**

| Option | Value | Purpose |
|--------|-------|---------|
| `target` | `"es5"` | Compile to ES5 for broad compatibility |
| `lib` | `["dom", "dom.iterable", "esnext"]` | Include DOM and ESNext type definitions |
| `jsx` | `"preserve"` | Preserve JSX for Next.js to handle |
| `module` | `"esnext"` | Use ESNext module system |
| `moduleResolution` | `"node"` | Use Node.js module resolution |
| `strict` | `false` | Disable strict type checking |
| `noEmit` | `true` | Don't emit compiled files (Next.js handles this) |
| `esModuleInterop` | `true` | Enable CommonJS/ESM interop |
| `resolveJsonModule` | `true` | Allow importing JSON files |
| `isolatedModules` | `true` | Ensure each file can be safely transpiled |

Sources: [tsconfig.json:1-20]()

## Development Workflow

**Local Development Process**

```mermaid
graph TB
    Start["Developer starts work"]
    
    Start --> Install["pnpm install"]
    Install --> Dev["pnpm dev"]
    
    Dev --> NextDev["next dev starts"]
    NextDev --> Compile["TypeScript compilation"]
    NextDev --> Nextra["Nextra MDX processing"]
    
    Compile --> Server["Dev server<br/>localhost:3000"]
    Nextra --> Server
    
    Server --> Watch["File watcher"]
    
    Watch --> EditMDX{"Edit .mdx file?"}
    Watch --> EditConfig{"Edit config?"}
    Watch --> EditComponent{"Edit component?"}
    
    EditMDX -->|Yes| HMR1["Hot Module Reload<br/>Update page"]
    EditConfig -->|Yes| Restart["Server restart"]
    EditComponent -->|Yes| HMR2["Hot Module Reload<br/>Update component"]
    
    HMR1 --> Watch
    HMR2 --> Watch
    Restart --> Server
```

**Ignored Files and Directories**

The `.gitignore` configuration excludes:

| Pattern | Purpose |
|---------|---------|
| `.next/` | Next.js build output |
| `node_modules/` | npm dependencies |
| `*.swp` | Vim swap files |
| `.env`, `.env.local` | Environment variables |
| `.DS_Store` | macOS system files |
| `.vscode/` | VS Code settings |
| `notebooks/.ipynb_checkpoints/` | Jupyter checkpoints |
| `content_suggestions/` | Draft content |
| `.claude/`, `.qodo/` | AI tool directories |

Sources: [.gitignore:1-29](), [package.json:5-8]()

## SVG Handling

The platform includes custom webpack configuration for SVG files used in the icon system.

**SVG Processing Pipeline**

```mermaid
graph TB
    WebpackConfig["webpack(config)"]
    
    WebpackConfig --> DefineRegex["allowedSvgRegex<br/>/components\/icons\/.+\.svg$/"]
    
    DefineRegex --> FindRule["Find existing .svg rule"]
    FindRule --> FileLoaderRule["Default file-loader rule"]
    
    FileLoaderRule --> ExcludeIcons["Exclude icons/ directory"]
    
    WebpackConfig --> AddRule["Add new rule"]
    AddRule --> IconRule["test: allowedSvgRegex"]
    IconRule --> SVGRLoader["use: @svgr/webpack"]
    
    SVGRLoader --> ReactComponent["Import as React component"]
```

This configuration allows icons in `components/icons/` to be imported as React components while other SVGs are handled as static assets.

Sources: [next.config.js:12-25]()

## Navigation and Metadata

**Navigation Structure**

The site navigation is defined through `_meta.*.json` files for each locale:

```mermaid
graph LR
    subgraph "Navigation Files"
        MetaEN["_meta.en.json"]
        MetaZH["_meta.zh.json"]
        MetaKR["_meta.kr.json"]
        MetaOther["_meta.*.json<br/>(11 more)"]
    end
    
    subgraph "Navigation Sections"
        Index["index: Prompt Engineering"]
        Intro["introduction"]
        Techniques["techniques"]
        Agents["agents"]
        Guides["guides"]
        Apps["applications"]
        Prompts["prompts"]
        Models["models"]
        Risks["risks"]
        Research["research"]
        Papers["papers"]
        Tools["tools"]
        Notebooks["notebooks"]
        Datasets["datasets"]
        Readings["readings"]
        Courses["courses (menu)"]
        About["about"]
    end
    
    MetaEN --> Index
    MetaEN --> Intro
    MetaEN --> Techniques
    MetaEN --> Agents
    MetaEN --> Guides
    MetaEN --> Apps
    MetaEN --> Prompts
    MetaEN --> Models
    MetaEN --> Risks
    MetaEN --> Research
    MetaEN --> Papers
    MetaEN --> Tools
    MetaEN --> Notebooks
    MetaEN --> Datasets
    MetaEN --> Readings
    MetaEN --> Courses
    MetaEN --> About
```

**Courses Menu Configuration**

The courses section uses a special menu type with external links to Thinkific:

```json
"courses": {
  "title": "🎓 Courses",
  "type": "menu",
  "items": {
    "intro-prompt-engineering": {
      "title": "Intro to Prompt Engineering",
      "href": "https://dair-ai.thinkific.com/courses/introduction-prompt-engineering"
    },
    // ... more courses
  }
}
```

Sources: [pages/_meta.en.json:1-57](), [pages/agents/_meta.en.json:1-9]()

## Content File Naming Convention

Documentation pages follow the pattern: `{section}/{page}.{locale}.mdx`

Examples:
- `pages/introduction.en.mdx` - English introduction
- `pages/models/flan.kr.mdx` - Korean FLAN model documentation  
- `pages/models/gpt-4.kr.mdx` - Korean GPT-4 documentation
- `pages/applications/generating.en.mdx` - English data generation guide

Sources: [pages/introduction.en.mdx:1](), [pages/models/flan.kr.mdx:1](), [pages/models/gpt-4.kr.mdx:1](), [pages/applications/generating.en.mdx:1]()

---

