<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/playwright-mcp · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/release.md](.claude/skills/release.md)
- [README.md](README.md)
- [config.d.ts](config.d.ts)
- [server.json](server.json)

</details>



This glossary defines codebase-specific terms, jargon, abbreviations, and domain concepts essential for engineers working on the Playwright MCP project. It covers the Model Context Protocol (MCP) terminology, Playwright integration concepts, and specific infrastructure terms used throughout the repository.

## MCP (Model Context Protocol) Terms

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **MCP Server** | A process that implements the Model Context Protocol, exposing tools, resources, and prompts to LLM clients. | [server.json:3-4]() |
| **MCP Client** | An application (e.g., Claude Desktop, VS Code, Cursor) that connects to an MCP server to consume its capabilities. | [README.md:22]() |
| **Transport** | The communication mechanism between client and server. Supported types include `stdio`, `http/sse`, and `websocket`. | [config.d.ts:114-116](), [server.json:15-17]() |
| **Tool** | A structured function exposed by the MCP server that an LLM can invoke with specific arguments. | [README.md:3-4]() |
| **Capability** | A grouping of tools that can be enabled or disabled via configuration to control the server's surface area. | [config.d.ts:19-31]() |
| **WebMCP** | An experimental API that allows web pages to register their own tools, which the MCP server can then expose. | [config.d.ts:141-143]() |

**Sources:** [config.d.ts:19-31](), [config.d.ts:141-143](), [server.json:3-17](), [README.md:3-4](), [README.md:22]()

---

## Playwright & Browser Terms

### Accessibility Snapshot
A structured, text-based representation of the browser's accessibility tree. Unlike pixel-based screenshots, snapshots allow LLMs to "see" the page structure (roles, names, states) in a token-efficient format.
*   **Implementation:** Primary input for LLM reasoning in tools.
*   **Key Feature:** Bypasses the need for visually-tuned models by using structured data. [README.md:15-17]()

### Browser Context Management
Playwright MCP supports several modes for managing browser state:
*   **Isolated:** A mode where the browser profile is kept in memory and not saved to disk, ensuring a clean state for every session. [config.d.ts:44-46]()
*   **Persistent Profile:** Uses a `userDataDir` to save cookies, local storage, and session state between runs. [config.d.ts:49-52]()
*   **Shared Browser Context:** An optimization for HTTP/SSE transports where multiple clients share the same browser instance. [config.d.ts:145-147]()

### CDP (Chrome DevTools Protocol)
A protocol used to instrument, inspect, debug, and profile Chromium-based browsers.
*   **CDP Endpoint:** A URL (usually `http://localhost:9222`) used to connect to an existing browser instance. [config.d.ts:70-72]()
*   **Extension Mode:** A configuration where the MCP server connects to a running browser instance via the Playwright Extension instead of launching a new process. [config.d.ts:106-110]()

**Sources:** [config.d.ts:44-72](), [config.d.ts:106-110](), [config.d.ts:145-147](), [README.md:15-17]()

---

## System Architecture Mapping

The following diagrams bridge Natural Language concepts used in documentation to the specific entities and types found in the code.

### Entity Mapping: Configuration to Code
Title: Configuration to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_ServerConfig["Server Configuration"]
        NL_ToolCaps["Tool Capabilities"]
        NL_BrowserSettings["Browser Settings"]
        NL_ServerOptions["Server Options"]
        NL_NetworkOptions["Network Options"]
    end

    subgraph "Code Entity Space (config.d.ts)"
        CE_Config["type Config"]
        CE_ToolCapability["type ToolCapability"]
        CE_BrowserConfig["Config['browser']"]
        CE_ServerConfig["Config['server']"]
        CE_NetworkConfig["Config['network']"]
    end

    NL_ServerConfig --> NL_ToolCaps
    NL_ServerConfig --> NL_BrowserSettings
    NL_ServerConfig --> NL_ServerOptions
    NL_ServerConfig --> NL_NetworkOptions

    CE_Config -- "defines" --> CE_ToolCapability
    CE_Config -- "contains" --> CE_BrowserConfig
    CE_Config -- "contains" --> CE_ServerConfig
    CE_Config -- "contains" --> CE_NetworkConfig

    NL_ServerConfig -.-> CE_Config
    NL_ToolCaps -.-> CE_ToolCapability
    NL_BrowserSettings -.-> CE_BrowserConfig
    NL_ServerOptions -.-> CE_ServerConfig
    NL_NetworkOptions -.-> CE_NetworkConfig
```
**Sources:** [config.d.ts:19-33](), [config.d.ts:33-103](), [config.d.ts:112-127](), [config.d.ts:188-207]()

### Entity Mapping: Release and Versioning
Title: Release Process Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_RollPlaywright["Rolling Playwright"]
        NL_PrepareRelease["Preparing a Release"]
        NL_SemanticCommits["Semantic Commits"]
        NL_ReleaseNotes["Release Notes Generation"]
        NL_VersionBump["Version Bump"]
    end

    subgraph "Code Entity Space"
        CE_RollScript["roll.js"]
        CE_PackageJson["package.json"]
        CE_ServerJson["server.json"]
        CE_ClaudeSkills["./.claude/skills/release.md"]
        CE_GitLog["git log"]
    end

    NL_RollPlaywright -- "executed by" --> CE_RollScript
    NL_PrepareRelease -- "uses instructions from" --> CE_ClaudeSkills
    NL_PrepareRelease -- "updates" --> CE_PackageJson
    NL_PrepareRelease -- "updates" --> CE_ServerJson
    NL_VersionBump -- "modifies" --> CE_PackageJson
    NL_VersionBump -- "modifies" --> CE_ServerJson
    NL_ReleaseNotes -- "gathers info from" --> CE_GitLog
    NL_ReleaseNotes -- "guided by" --> CE_ClaudeSkills
    NL_SemanticCommits -- "reflected in" --> CE_GitLog
```
**Sources:** [.claude/skills/release.md:1-108](), [server.json:9](), [server.json:13](), [package.json:2-13]()

---

## Infrastructure & Tooling Jargon

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Rolling** | The process of updating the project's Playwright dependencies (`playwright`, `playwright-core`) to the latest alpha/stable versions. | [.claude/skills/release.md:10-12]() |
| **roll.js** | A utility script that automates the rolling process, including updating `config.d.ts` and regenerating documentation. | [.claude/skills/release.md:12]() |
| **Core Bundle** | The subset of `playwright-core` that contains the actual implementation of the MCP tools. The `playwright-mcp` repo acts as a thin wrapper around this bundle. | [README.md:3-4]() (Implied by "thin wrapper") |
| **Canary** | A pre-release version of the package published to npm, typically for early testing before a full release. | [README.md:38-40]() (Implied by `@latest` usage) |
| **ESRP** | Microsoft's Enterprise Signing Release Portal, used for signing binaries and packages in the release pipeline. | (No direct code reference in provided files, but common in Microsoft release processes) |
| **Secret Redaction** | A convenience feature that replaces sensitive plain text in tool responses with placeholders to prevent LLM exposure. | [config.d.ts:149-154]() |
| **DNS Rebinding Protection** | A security measure in the SSE server that restricts which `Host` headers are allowed via `allowedHosts`. | [config.d.ts:123-127]() |

**Sources:** [.claude/skills/release.md:10-12](), [config.d.ts:123-127](), [config.d.ts:149-154](), [README.md:3-4](), [README.md:38-40]()

---

## Tool Capability Definitions

The system uses a capability-gated architecture to expose tools via the `capabilities` configuration key.

| Capability | Description |
| :--- | :--- |
| `config` | Tools related to server configuration management. |
| `core` | Fundamental browser automation features. |
| `core-navigation` | Tools for browser navigation (e.g., `browser_navigate`). |
| `core-tabs` | Tools for managing browser tabs (e.g., `browser_tabs`). |
| `core-input` | Tools for user input simulation (e.g., `browser_fill_form`, `browser_click`). |
| `core-install` | Tools related to browser installation. |
| `network` | Monitoring and filtering network requests/origins. |
| `pdf` | PDF generation and manipulation. |
| `storage` | Access to browser storage (cookies, local storage). |
| `testing` | Assertion and testing-specific utilities. |
| `vision` | Coordinate-based interactions (mouse movements). |
| `devtools` | Developer tools and console inspection features. |

**Sources:** [config.d.ts:19-31](), [config.d.ts:131-137]()