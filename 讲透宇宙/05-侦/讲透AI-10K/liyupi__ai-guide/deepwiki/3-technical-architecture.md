<!-- source: DeepWiki mcp.deepwiki.com · repo liyupi/ai-guide · page 3 Technical Architecture · fetched 2026-11-19 -->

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

