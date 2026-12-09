<!-- source: DeepWiki mcp.deepwiki.com · repo yetone/magpie · page 13 Website & Distribution · fetched 2026-11-28 -->

# Website & Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/docs-index.sums](site/docs-index.sums)
- [site/public/docs/claude-code-models.html](site/public/docs/claude-code-models.html)
- [site/public/docs/codex-models.html](site/public/docs/codex-models.html)
- [site/public/docs/gemini-cli-models.html](site/public/docs/gemini-cli-models.html)
- [site/public/docs/ja/claude-code-models.html](site/public/docs/ja/claude-code-models.html)
- [site/public/docs/ja/codex-models.html](site/public/docs/ja/codex-models.html)
- [site/public/docs/ja/gemini-cli-models.html](site/public/docs/ja/gemini-cli-models.html)
- [site/public/docs/ja/opencode-models.html](site/public/docs/ja/opencode-models.html)
- [site/public/docs/opencode-models.html](site/public/docs/opencode-models.html)
- [site/public/docs/zh/claude-code-models.html](site/public/docs/zh/claude-code-models.html)
- [site/public/docs/zh/codex-models.html](site/public/docs/zh/codex-models.html)
- [site/public/docs/zh/gemini-cli-models.html](site/public/docs/zh/gemini-cli-models.html)
- [site/public/docs/zh/opencode-models.html](site/public/docs/zh/opencode-models.html)
- [site/public/llms-full.txt](site/public/llms-full.txt)
- [site/public/llms.txt](site/public/llms.txt)
- [site/public/search/en.json](site/public/search/en.json)
- [site/public/search/ja.json](site/public/search/ja.json)
- [site/public/search/zh.json](site/public/search/zh.json)
- [site/public/sitemap.xml](site/public/sitemap.xml)

</details>



## Purpose & Scope

The Website & Distribution subsystem handles public-facing assets, the main landing page, installation routines, import documentation, and CDN-backed edge distribution via Cloudflare Workers (`site/worker.js`). It ensures users can discover `magpie`, check system requirements, select their operating system, acquire binaries or run install scripts, and interact with import badges (`add-to-magpie`).

This is a parent page providing a high-level architectural overview. For deep implementation details, refer to the child pages:
- **Landing Page**: For details, see [Landing Page](#13.1)
- **Worker, Install Script & Import Docs**: For details, see [Worker, Install Script & Import Docs](#13.2)

```mermaid
graph TD
    UserBrowser["UserBrowser"] -->|Requests usemagpie.ai| CloudflareWorker["site/worker.js:fetch"]
    CloudflareWorker -->|Serves Landing Page| IndexHTML["site/public/index.html"]
    CloudflareWorker -->|Serves Update Feed| LatestAPI["site/worker.js:latest"]
    CloudflareWorker -->|Serves Docs| DocsPages["site/public/docs/"]

    classDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class CloudflareWorker,IndexHTML,LatestAPI,DocsPages code
```
Sources: [site/worker.js:1-51](), [site/public/index.html:1-42]()

---

## 13.1 Landing Page

The landing page (`site/public/index.html`) serves as the primary storefront for `magpie`. It highlights gateway features, supports cross-platform OS detection, hosts download buttons, and embeds rich media assets and OpenGraph meta tags [site/public/index.html:31-41](). 

A lightweight inline script initializes the theme state before the document paints, avoiding layout shifts [site/public/index.html:10-27](). It checks `localStorage` for a persisted preference or falls back to the system `prefers-color-scheme` media query via `matchMedia`, updating `document.documentElement.dataset.theme` accordingly [site/public/index.html:14-32]().

For deep technical details on the DOM structure, CSS design tokens, OS detection logic, partner lists, and asset references, see [Landing Page](#13.1).

```mermaid
graph TD
    ThemeInit["site/public/index.html:10"] -->|Reads localStorage| LocalStorageStorage["localStorage.getItem('theme')"]
    ThemeInit -->|Queries matchMedia| MediaMatch["matchMedia('(prefers-color-scheme: dark)')"]
    ThemeInit -->|Sets Attribute| DOMNode["document.documentElement.dataset.theme"]
    DOMNode -->|Applies CSS Vars| CSSStyles[":root[data-theme='dark']"]

    classDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class ThemeInit,LocalStorageStorage,MediaMatch,DOMNode,CSSStyles code
```
Sources: [site/public/index.html:10-33]()

---

## 13.2 Worker, Install Script & Import Docs

Edge distribution is managed via Cloudflare Workers (`site/worker.js`), which route incoming HTTP traffic, serve static files, and deliver update feeds (`/api/latest`, `/api/notes`) and shell-based installation scripts [site/worker.js:6-49](). The worker handles protocol rewrites, caching policies, and clean URL routing for the project domain across multiple languages (`zh`, `ja`) using `latest(ctx, env)` and release asset maps (`SHORT`) [site/worker.js:61-71](), [site/worker.js:88-100]().

Additionally, the site hosts import documentation and `add-to-magpie` badge endpoints, allowing users to share configuration presets and import third-party provider targets directly into their local gateway using custom URI schemes.

For full implementation specifics regarding worker routing rules, script execution flows, and badge rendering, see [Worker, Install Script & Import Docs](#13.2).

```mermaid
graph TD
    IncomingReq["HTTPRequest"] --> CFWorker["site/worker.js:fetch"]
    CFWorker -->|Route /api/latest| LatestAPI["site/worker.js:latest"]
    CFWorker -->|Route /download/*| DownloadRedirect["site/worker.js:SHORT"]
    CFWorker -->|Route /docs/*| DocsPages["site/worker.js:DOCS"]
    CFWorker -->|Route Static| StaticAssets["env.ASSETS.fetch"]

    classDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class CFWorker,LatestAPI,DownloadRedirect,DocsPages,StaticAssets code
```
Sources: [site/worker.js:6-74](), [site/worker.test.mjs:105-117]()

---

