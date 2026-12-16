<!-- source: DeepWiki mcp.deepwiki.com · repo agentscope-ai/QwenPaw · page 10 Website & Documentation Portal · fetched 2026-11-19 -->

# Website & Documentation Portal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/index.html](website/index.html)
- [website/public/blog/qwenpaw-developer-day-collection.en.md](website/public/blog/qwenpaw-developer-day-collection.en.md)
- [website/public/blog/qwenpaw-developer-day-collection.zh.md](website/public/blog/qwenpaw-developer-day-collection.zh.md)
- [website/public/blog/qwenpaw-memory-tags.en.md](website/public/blog/qwenpaw-memory-tags.en.md)
- [website/public/blog/qwenpaw-memory-tags.zh.md](website/public/blog/qwenpaw-memory-tags.zh.md)
- [website/public/blog/qwenpaw-multimodal-memory.en.md](website/public/blog/qwenpaw-multimodal-memory.en.md)
- [website/public/blog/qwenpaw-multimodal-memory.zh.md](website/public/blog/qwenpaw-multimodal-memory.zh.md)
- [website/public/blog/qwenpaw-plugin-picks-1.en.md](website/public/blog/qwenpaw-plugin-picks-1.en.md)
- [website/public/blog/qwenpaw-plugin-picks-1.zh.md](website/public/blog/qwenpaw-plugin-picks-1.zh.md)
- [website/public/font/Inter.woff2](website/public/font/Inter.woff2)
- [website/public/font/Newsreader.woff2](website/public/font/Newsreader.woff2)
- [website/scripts/spa-fallback-pages.mjs](website/scripts/spa-fallback-pages.mjs)
- [website/src/App.tsx](website/src/App.tsx)
- [website/src/components/Footer.tsx](website/src/components/Footer.tsx)
- [website/src/components/Icon/index.tsx](website/src/components/Icon/index.tsx)
- [website/src/components/Icon/luckyBagIcon.tsx](website/src/components/Icon/luckyBagIcon.tsx)
- [website/src/components/Nav.tsx](website/src/components/Nav.tsx)
- [website/src/components/NavCommunityBenefits.tsx](website/src/components/NavCommunityBenefits.tsx)
- [website/src/config.ts](website/src/config.ts)
- [website/src/i18n/SiteLanguageContext.tsx](website/src/i18n/SiteLanguageContext.tsx)
- [website/src/i18n/index.ts](website/src/i18n/index.ts)
- [website/src/i18n/locales/en.json](website/src/i18n/locales/en.json)
- [website/src/i18n/locales/pt-BR.json](website/src/i18n/locales/pt-BR.json)
- [website/src/i18n/locales/zh.json](website/src/i18n/locales/zh.json)
- [website/src/lib/analytics.ts](website/src/lib/analytics.ts)
- [website/src/pages/Blog/Post.tsx](website/src/pages/Blog/Post.tsx)
- [website/src/pages/Blog/blogData.ts](website/src/pages/Blog/blogData.ts)
- [website/src/pages/Blog/index.tsx](website/src/pages/Blog/index.tsx)
- [website/src/pages/Docs/navigation.ts](website/src/pages/Docs/navigation.ts)
- [website/src/pages/Home/components/Hero.tsx](website/src/pages/Home/components/Hero.tsx)
- [website/src/pages/Home/components/WhatYouCanDo.tsx](website/src/pages/Home/components/WhatYouCanDo.tsx)
- [website/src/pages/Home/components/WorksForYou.tsx](website/src/pages/Home/components/WorksForYou.tsx)
- [website/vite.config.ts](website/vite.config.ts)

</details>



The QwenPaw Website and Documentation Portal serve as the primary public-facing interface and documentation system for the project. Built as a React Single Page Application (SPA) within the `website/` directory, it provides a localized, interactive experience for users to explore features, download desktop application packages, and access technical guides. Deployment and static hosting synchronization are handled automatically via GitHub Actions `[.github/workflows/deploy-website.yml:1-36]()`.

---

## System Architecture & Content Engine

The portal is architected to handle high-performance rendering of Markdown-based documentation while maintaining a rich, animated home page. It relies on `react-router-dom` for client-side routing, `i18next` for internationalization support, and `Vite` as the build system `[website/vite.config.ts:1-10]()`.

### Documentation & Content Rendering Flow

The portal dynamically processes documentation content using custom navigation mapping configurations `[website/src/pages/Docs/navigation.ts:11-95]()` and pre-renders static fallback pages for static hosting compatibility `[website/scripts/spa-fallback-pages.mjs:7-63]()`.

Title: "Documentation Rendering Architecture"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DOCS_MD["MarkdownDocs \"website/public/docs/*.md\""]
        BLOG_MD["BlogPosts \"website/public/blog/*.md\""]
        LOCALES["LocalesJSON \"website/src/i18n/locales/*.json\""]
    end

    subgraph "CodeEntitySpace"
        Router["BrowserRouter \"website/src/App.tsx\""]
        DocsComp["DocsComponent \"website/src/pages/Docs/index.tsx\""]
        BlogComp["BlogPostComponent \"website/src/pages/Blog/Post.tsx\""]
        DocGroups["DOC_GROUPS \"website/src/pages/Docs/navigation.ts:11-95\""]
        FetchContent["fetchDocContent \"website/src/pages/Docs/navigation.ts:151-175\""]
        SpaFallback["spaFallbackScript \"website/scripts/spa-fallback-pages.mjs:7-63\""]
    end

    Router -->|"path /docs/:slug"| DocsComp
    Router -->|"path /blog/:slug"| BlogComp
    DocsComp -->|Nav Mapping| DocGroups
    DocsComp -->|Fetch| FetchContent
    FetchContent -->|Load| DOCS_MD
    BlogComp -->|Load| BLOG_MD
    SpaFallback -->|Static Build| Router
    LOCALES -->|i18next| Router
```
Sources:
- `[website/src/pages/Docs/navigation.ts:11-95]()`
- `[website/src/App.tsx:74-86]()`
- `[website/scripts/spa-fallback-pages.mjs:7-63]()`

---

## Core Components & Routing

### 1. Website Structure & Routing
The application manages top-level navigation and configuration injection.
- **Routing**: Defined using `Routes` and `Route` from `react-router-dom`, mapping paths like `/docs/:slug`, `/blog`, and `/downloads` `[website/src/App.tsx:74-86]()`.
- **SPA Fallback**: A custom build script `spa-fallback-pages.mjs` generates `index.html` copies for all doc and blog slugs to support static hosting (e.g., GitHub Pages) without requiring a dedicated Node server `[website/scripts/spa-fallback-pages.mjs:7-63]()`.
- **Styling**: Uses Tailwind CSS with a custom theme defining "Newsreader" and "Inter" typography `[website/src/index.css:5-23]()`.
- **Navigation & UI**: Components such as `Nav` (`[website/src/components/Nav.tsx:69-126]()`) and `Hero` (`[website/src/pages/Home/components/Hero.tsx:28-102]()`) handle responsive layouts, mascot animations, and direct links to the AgentScope platform.

### 2. Documentation & Blog System
- **Blog Metadata**: Managed in `blogData.ts`, defining slugs and cover images for articles such as "QwenPaw Long-Term Memory" and "Loop Engineering" `[website/src/pages/Blog/blogData.ts:8-105]()`. The blog also features a collection of "Developer Day" recordings `[website/public/blog/qwenpaw-developer-day-collection.en.md:1-151]()`, `[website/public/blog/qwenpaw-developer-day-collection.zh.md:1-183]()`.
- **Content Prefetching**: Markdown files are cached in memory via `fetchDocContent()` to ensure near-instant navigation across documentation pages `[website/src/pages/Docs/navigation.ts:151-175]()`.

Sources:
- `[website/src/pages/Blog/blogData.ts:8-105]()`
- `[website/public/blog/qwenpaw-developer-day-collection.en.md:1-151]()`
- `[website/public/blog/qwenpaw-developer-day-collection.zh.md:1-183]()`
- `[website/src/pages/Docs/navigation.ts:151-175]()`
- `[website/src/index.css:5-23]()`
- `[website/scripts/spa-fallback-pages.mjs:7-63]()`

---

## Internationalization (i18n)

QwenPaw uses a JSON-based localization system managed via `i18next`, supporting English (`en`), Chinese (`zh`), and Portuguese (`pt-BR`) `[website/src/i18n/locales/en.json:1-13]()`, `[website/src/i18n/locales/zh.json:1-13]()`, `[website/src/i18n/locales/pt-BR.json:1-13]()`.

Title: "Internationalization Subsystem Mapping"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        ZH["zhJson \"website/src/i18n/locales/zh.json\""]
        EN["enJson \"website/src/i18n/locales/en.json\""]
        PT["ptJson \"website/src/i18n/locales/pt-BR.json\""]
    end

    subgraph "CodeEntitySpace"
        I18N["i18nextInstance \"website/src/i18n/index.ts\""]
        SiteLang["SiteLanguageContext \"website/src/i18n/SiteLanguageContext.tsx\""]
        Hook["useTranslation \"website/src/components/Nav.tsx:72\""]
        UI["ReactUI \"website/src/components/Nav.tsx\""]
    end

    ZH --> I18N
    EN --> I18N
    PT --> I18N
    I18N --> SiteLang
    SiteLang --> Hook
    Hook -->|"t('nav.docs')"| UI
```
The system supports localized strings for all UI elements, project slogans, and technical terminology `[website/src/i18n/locales/en.json:28-38]()`, handling SEO metadata via localized `og:description` tags in the root HTML document `[website/index.html:7-46]()`.

Sources:
- `[website/src/i18n/SiteLanguageContext.tsx:1-20]()`
- `[website/src/i18n/locales/en.json:1-38]()`
- `[website/index.html:7-46]()`

---

## Sub-topics & Child Pages

This is a parent page. For deep technical details on agent persona files, workspace file editors, and community contribution pipelines, explore the following child pages:

- [Agent Persona & Workspace Files](#10.1) — Detailed specifications on agent identity files (`SOUL.md`, `AGENTS.md`, `PROFILE.md`, `HEARTBEAT.md`), prompt contributor pipelines, the workspace file editor, and recursive file watchers.
- [Contributing & Community](#10.2) — Guidelines for contributing code and documentation, PR and issue templates, pre-commit hooks, release duty rotations, real-behavior-proof policies, and instructions for integrating new providers and channels.

Sources:
- `[website/public/docs/console.en.md:212-241]()`
- `[website/public/docs/console.zh.md:210-241]()`

---

