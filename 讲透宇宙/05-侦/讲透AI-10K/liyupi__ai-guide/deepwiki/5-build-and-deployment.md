<!-- source: DeepWiki mcp.deepwiki.com · repo liyupi/ai-guide · page 5 Build and Deployment · fetched 2026-11-19 -->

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

