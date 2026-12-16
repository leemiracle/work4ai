<!-- source: DeepWiki mcp.deepwiki.com · repo yamadashy/repomix · page 5 Browser Extension · fetched 2026-11-19 -->

# Browser Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [browser/.gitignore](browser/.gitignore)
- [browser/README.md](browser/README.md)
- [browser/entrypoints/background.ts](browser/entrypoints/background.ts)
- [browser/entrypoints/content.ts](browser/entrypoints/content.ts)
- [browser/entrypoints/styles.css](browser/entrypoints/styles.css)
- [browser/public/_locales/de/detailed-description.txt](browser/public/_locales/de/detailed-description.txt)
- [browser/public/_locales/de/messages.json](browser/public/_locales/de/messages.json)
- [browser/public/_locales/en/detailed-description.txt](browser/public/_locales/en/detailed-description.txt)
- [browser/tests/repomix-integration.test.ts](browser/tests/repomix-integration.test.ts)
- [browser/utils/github-navigation.ts](browser/utils/github-navigation.ts)
- [browser/wxt.config.ts](browser/wxt.config.ts)

</details>



This page documents the Repomix browser extension: its high-level purpose, core architecture, and security model. The extension is a sub-project located in the `browser/` directory of the monorepo, maintaining its own dependency tree and build lifecycle separate from the core CLI and website.

As a parent page, this document provides an architectural overview. For deep technical details, refer to the following child pages:
- [Extension Architecture and Build](#5.1) — Detail the WXT framework setup, entrypoints (`browser/entrypoints/background.ts`, `browser/entrypoints/content.ts`), multi-browser build targets, TypeScript config, and the GitHub integration mechanism (`findNavigationContainer`).
- [Extension Localization and Assets](#5.2) — Describe the multi-locale message files (`browser/public/_locales/`), promotional assets, and icon generation for the browser extension.

Sources: `[browser/README.md:1-80]`, `[browser/wxt.config.ts:1-47]()`

---

## Overview

The Repomix browser extension enhances the GitHub user experience by injecting a **"Repomix" button into repository headers**. This button provides a one-click redirect to the Repomix web platform (`https://repomix.com`), automatically encoding and passing the target repository URL (`url`) for immediate packing. It is built using the [WXT (Web Extension Toolkit)](https://wxt.dev/) and targets Manifest V3 for modern browser compliance across multiple engines.

**Key Specifications:**

| Property | Value |
|---|---|
| Location | `browser/` |
| Framework | `WXT` |
| Language | TypeScript (`esnext`) |
| Supported Browsers | Chrome, Firefox, Edge |
| Manifest Version | `MV3` |
| Node Requirement | `>=22` |

Sources: `[browser/README.md:21-21]`, `[browser/wxt.config.ts:5-43]()`

---

## Architecture and Data Flow

The extension utilizes a standard Web Extension architecture managed via WXT. It relies on `browser/entrypoints/content.ts` for DOM manipulation on GitHub and `browser/entrypoints/background.ts` for extension-wide tab orchestration and script injection.

### System Component Diagram

```mermaid
graph TD
    subgraph "GitHub_Page_Context"
        GHDOM["GitHub DOM"]
        CS["content.ts<br/>(browser/entrypoints/content.ts)"]
        BTN["Repomix Button<br/>(createRepomixButton)"]
        CSS["Styles<br/>(browser/entrypoints/styles.css)"]
    end

    subgraph "Extension_Environment"
        BS["background.ts<br/>(browser/entrypoints/background.ts)"]
        WXT_C["wxt.config.ts<br/>(browser/wxt.config.ts)"]
    end

    subgraph "External"
        WEB["Repomix Website<br/>(REPOMIX_BASE_URL)"]
    end

    CS -- "Matches github.com/*" --> GHDOM
    CS -- "Injects" --> BTN
    BTN -- "Applies" --> CSS
    BTN -- "User Click" --> CS
    CS -- "extractRepositoryInfo" --> CS
    CS -- "Redirects" --> WEB
    BS -- "injectContentToTab" --> CS
    WXT_C -- "Configures Manifest" --> BS
```
Sources: `[browser/entrypoints/content.ts:151-163]`, `[browser/entrypoints/background.ts:1-56]`, `[browser/wxt.config.ts:1-47]()`

### Logic Flow: Repository Redirect

The extension identifies the active repository by evaluating `window.location.pathname` and dynamically constructing a target redirection payload for the web platform. For implementation specifics, see [Extension Architecture and Build](#5.1).

```mermaid
sequenceDiagram
    participant U as "User"
    participant G as "GitHub Page"
    participant C as "content.ts (initRepomixIntegration)"
    participant R as "Repomix Web (https://repomix.com)"

    U->>G: "Navigate to /owner/repo"
    Note over C: "findNavigationContainer (ul[data-testid='repo-header-actions'] or ul.pagehead-actions)"
    C->>G: "addRepomixButton (Prepend to container)"
    U->>C: "Click Button"
    Note over C: "extractRepositoryInfo parsing window.location"
    C->>R: "Redirect to repomix.com/?repo=..."
```
Sources: `[browser/entrypoints/content.ts:59-74]`, `[browser/entrypoints/content.ts:102-117]`, `[browser/utils/github-navigation.ts:4-8]()`

---

## Implementation Details

The extension code is modularized into dedicated entrypoints and utility modules.
- **Background Orchestration**: Handled by `browser/entrypoints/background.ts` via `defineBackground`, managing tab query loops and runtime script insertion. `[browser/entrypoints/background.ts:1-56]()`
- **Content Integration**: Handled by `browser/entrypoints/content.ts` via `defineContentScript`, containing DOM mutation observers (`observePageChanges`) and button injectors (`addRepomixButton`). `[browser/entrypoints/content.ts:125-163]()`
- **Header Selection**: The utility `browser/utils/github-navigation.ts` resolves legacy and React-based GitHub DOM hierarchies (`findNavigationContainer`). `[browser/utils/github-navigation.ts:4-8]()`

For full details on WXT setup and build configurations, see [Extension Architecture and Build](#5.1).

Sources: `[browser/entrypoints/content.ts:1-163]`, `[browser/entrypoints/background.ts:1-56]`, `[browser/utils/github-navigation.ts:1-8]()`

---

## Build System and Asset Pipeline

Building and packaging the browser extension relies on WXT tasks defined in `browser/README.md`.
- **Cross-Browser Targets**: Supports building distinct extension artifacts for Chrome, Firefox, and Edge via `package.json` scripts. `[browser/README.md:34-41]()`
- **Localization & Assets**: Multi-locale message structures (`_locales/`) and icon generation pipelines supply branding resources. `[browser/wxt.config.ts:11-19]()`, `[browser/public/_locales/en/detailed-description.txt:1-24]()`, `[browser/public/_locales/de/detailed-description.txt:1-24]()`, `[browser/public/_locales/de/messages.json:1-10]()`

For detailed instructions on asset compilation, localization strings, and packaging pipelines, see [Extension Localization and Assets](#5.2).

Sources: `[browser/README.md:27-54]`, `[browser/wxt.config.ts:1-47]()`, `[browser/public/_locales/en/detailed-description.txt:1-24]()`, `[browser/public/_locales/de/detailed-description.txt:1-24]()`, `[browser/public/_locales/de/messages.json:1-10]()`

---

## Privacy and Security

- **Manifest V3**: Complies with modern browser security policies, employing `chrome.scripting` APIs for controlled injection. `[browser/entrypoints/background.ts:28-40]`, `[browser/README.md:68-68]`
- **Host Permissions**: Restricted strictly to `https://github.com/*` matching patterns to adhere to the principle of least privilege. `[browser/wxt.config.ts:22-22]`, `[browser/entrypoints/content.ts:152-152]`
- **Zero Data Collection**: The extension runs locally without telemetry or tracking, functioning purely as a navigation utility forwarding users to the primary web interface. `[browser/entrypoints/content.ts:108-108]`, `[browser/README.md:75-79]`

Sources: `[browser/wxt.config.ts:21-22]`, `[browser/entrypoints/content.ts:151-163]`, `[browser/README.md:75-79]()`

---

