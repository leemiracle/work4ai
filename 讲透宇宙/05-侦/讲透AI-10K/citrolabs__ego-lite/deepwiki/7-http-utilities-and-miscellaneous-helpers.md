<!-- source: DeepWiki mcp.deepwiki.com · repo citrolabs/ego-lite · page 7 HTTP Utilities and Miscellaneous Helpers · fetched 2026-11-19 -->

# HTTP Utilities and Miscellaneous Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [.github/workflows/main-pr-source.yml](.github/workflows/main-pr-source.yml)
- [LICENSE](LICENSE)
- [package/ego-browser/.gitignore](package/ego-browser/.gitignore)
- [package/ego-browser/README.md](package/ego-browser/README.md)
- [package/ego-browser/scripts/real-browser-e2e/cases/helper-surface.mjs](package/ego-browser/scripts/real-browser-e2e/cases/helper-surface.mjs)
- [package/ego-browser/src/env.ts](package/ego-browser/src/env.ts)
- [package/ego-browser/src/format.test.mjs](package/ego-browser/src/format.test.mjs)
- [package/ego-browser/src/format.ts](package/ego-browser/src/format.ts)
- [package/ego-browser/src/http.ts](package/ego-browser/src/http.ts)
- [package/ego-browser/src/index.test.mjs](package/ego-browser/src/index.test.mjs)

</details>



This section covers the auxiliary modules that support the `ego-lite` runtime, including fetch strategies for different environments, environment variable management, and output formatting. It also touches on the integration with the Claude and Codex plugin marketplaces.

## High-Level Overview

The `ego-lite` system provides specialized helpers to handle data fetching and environment configuration. These are designed to bridge the gap between the Node.js process and the browser instance.

### Execution Context Bridge
```mermaid
graph TD
    subgraph "Node_Process [Node.js Runtime]"
        SF["serverFetch()"]
        Format["formatCliLogValue()"]
        Env["env.ts (Environment Logic)"]
    end

    subgraph "Browser_Context [Chromium Page]"
        BF["browserFetch()"]
        PageEval["evaluate() / js()"]
    end

    SF -- "native fetch()" --> Internet["External API"]
    BF -- "page.fetch()" --> AuthenticatedAPI["Auth'd Endpoint"]
    PageEval -- "Injects" --> BF
    Format -- "Serializes" --> Stdout["CLI Output"]
```
Sources: [package/ego-browser/src/http.ts:1-52](), [package/ego-browser/src/format.ts:1-300]()

## HTTP and Fetch Helpers

The `http.ts` module exposes two primary functions for fetching data. The choice between them depends on whether the request requires the browser's authentication state (cookies, local storage) or if it should be a standalone request from the Node process.

| Helper | Execution Environment | Use Case |
| :--- | :--- | :--- |
| `serverFetch` | Node.js | Fast API calls or fetching resources that don't require page-specific auth. Uses a `Mozilla/5.0` User-Agent by default [package/ego-browser/src/http.ts:11-27](). |
| `browserFetch` | Browser (via `evaluate`) | Accessing authenticated APIs, resolving relative URLs against the current page, and inheriting browser cookies [package/ego-browser/src/http.ts:35-52](). |

For details on implementation patterns and timeout handling, see [HTTP and Fetch Helpers](#7.1).

Sources: [package/ego-browser/src/http.ts:1-52]()

## Environment and Workspace Management

The `env.ts` module (and related manifests) manages how the CLI locates its skills and configuration. It uses a hierarchy of environment variables to resolve the `agentWorkspace`, which is critical for loading site-specific learnings.

Key environment variables handled:
* `EGO_BROWSER_AGENT_WORKSPACE`: Overrides the default skill search path [package/ego-browser/src/env.ts:9-11](), [package/ego-browser/README.md:45-51]().
* `EGO_BROWSER_FFMPEG_PATH`: Locates the `ffmpeg` binary for video recording.
* `EGO_BROWSER_DEBUG_CLICKS`: Enables visual debugging of pointer events.
* `EGO_BROWSER_NAME`: Customizes the browser instance name.

For details on variable resolution and the Claude/Codex plugin manifests, see [Environment Configuration and Plugin Integration](#7.2).

Sources: [package/ego-browser/src/env.ts:1-49](), [package/ego-browser/README.md:37-57](), [.codex-plugin/plugin.json:1-36]()

## Output Formatting

The `format.ts` module provides `formatCliLogValue`, a utility used to ensure that data logged to the CLI is human-readable. It includes a comprehensive dictionary of `FUNCTION_DOCS` to provide signatures and examples for all agent-facing helpers [package/ego-browser/src/format.ts:16-300](). It also handles edge cases like `BigInt` serialization and circular references [package/ego-browser/src/format.test.mjs:90-99]().

### Formatting Logic Map
```mermaid
graph LR
    Input["Raw JS Object"] --> F["formatCliLogValue()"]
    F --> DocLookup{"In FUNCTION_DOCS?"}
    DocLookup -- "Yes" --> RichOut["Append Signature/Example"]
    DocLookup -- "No" --> StandardOut["JSON Stringify"]
    RichOut --> Final["JSON String (stdout)"]
    StandardOut --> Final
```
Sources: [package/ego-browser/src/format.ts:16-100](), [package/ego-browser/src/format.test.mjs:6-42]()

## Plugin Marketplace Integration

The repository includes manifests for major AI agent platforms to facilitate seamless integration:

* **Claude Code**: Located at `.claude-plugin/marketplace.json`, defining the `browser-skills` plugin version `1.2.5` [/.claude-plugin/marketplace.json:1-24]().
* **Codex**: Located at `.codex-plugin/plugin.json`, providing metadata for the `ego-lite` interface and capabilities like "Authenticated sessions" and "Parallel task spaces" [/.codex-plugin/plugin.json:1-36]().

---

### Child Pages
* [HTTP and Fetch Helpers](#7.1) — Details on `serverFetch` vs `browserFetch` usage and implementation.
* [Environment Configuration and Plugin Integration](#7.2) — Documentation for `env.ts`, `agentWorkspace()` resolution logic, and plugin manifests.

---

