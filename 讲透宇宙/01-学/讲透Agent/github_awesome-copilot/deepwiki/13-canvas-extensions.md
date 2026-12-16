<!-- source: DeepWiki mcp.deepwiki.com · repo github/awesome-copilot · page 13 Canvas Extensions · fetched 2026-11-13 -->

# Canvas Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [agents/workshop-ta.agent.md](agents/workshop-ta.agent.md)
- [eng/constants.mjs](eng/constants.mjs)
- [eng/generate-website-data.mjs](eng/generate-website-data.mjs)
- [eng/update-readme.mjs](eng/update-readme.mjs)
- [eng/yaml-parser.mjs](eng/yaml-parser.mjs)
- [extensions/accessibility-kanban/extension.mjs](extensions/accessibility-kanban/extension.mjs)
- [extensions/accessibility-kanban/public/index.html](extensions/accessibility-kanban/public/index.html)
- [extensions/arcade-canvas/assets/preview.png](extensions/arcade-canvas/assets/preview.png)
- [extensions/backlog-swipe-triage/assets/preview.png](extensions/backlog-swipe-triage/assets/preview.png)
- [extensions/backrooms-canvas/.github/plugin/plugin.json](extensions/backrooms-canvas/.github/plugin/plugin.json)
- [extensions/backrooms-canvas/README.md](extensions/backrooms-canvas/README.md)
- [extensions/backrooms-canvas/assets/icon.png](extensions/backrooms-canvas/assets/icon.png)
- [extensions/backrooms-canvas/assets/preview.png](extensions/backrooms-canvas/assets/preview.png)
- [extensions/backrooms-canvas/copilot-extension.json](extensions/backrooms-canvas/copilot-extension.json)
- [extensions/backrooms-canvas/extension.mjs](extensions/backrooms-canvas/extension.mjs)
- [extensions/backrooms-canvas/game/index.html](extensions/backrooms-canvas/game/index.html)
- [extensions/backrooms-canvas/game/webview.js](extensions/backrooms-canvas/game/webview.js)
- [extensions/backrooms-canvas/materials/carpet.jpg](extensions/backrooms-canvas/materials/carpet.jpg)
- [extensions/backrooms-canvas/materials/ceiling.jpg](extensions/backrooms-canvas/materials/ceiling.jpg)
- [extensions/chromium-control-canvas/assets/preview.png](extensions/chromium-control-canvas/assets/preview.png)
- [extensions/color-orb/extension.mjs](extensions/color-orb/extension.mjs)
- [extensions/color-orb/package-lock.json](extensions/color-orb/package-lock.json)
- [extensions/diagram-viewer/extension.mjs](extensions/diagram-viewer/extension.mjs)
- [extensions/diagram-viewer/package-lock.json](extensions/diagram-viewer/package-lock.json)
- [extensions/external.json](extensions/external.json)
- [extensions/release-notes-showcase/.github/plugin/plugin.json](extensions/release-notes-showcase/.github/plugin/plugin.json)
- [extensions/release-notes-showcase/assets/preview.png](extensions/release-notes-showcase/assets/preview.png)
- [extensions/signals-dashboard/.github/plugin/plugin.json](extensions/signals-dashboard/.github/plugin/plugin.json)
- [extensions/signals-dashboard/assets/preview.png](extensions/signals-dashboard/assets/preview.png)
- [extensions/signals-dashboard/extension.mjs](extensions/signals-dashboard/extension.mjs)
- [extensions/site-studio/assets/preview.png](extensions/site-studio/assets/preview.png)
- [extensions/site-studio/extension.mjs](extensions/site-studio/extension.mjs)
- [extensions/site-studio/package.json](extensions/site-studio/package.json)
- [extensions/token-pacman/assets/preview.png](extensions/token-pacman/assets/preview.png)
- [extensions/where-was-i/extension.mjs](extensions/where-was-i/extension.mjs)
- [extensions/work-hub/.github/plugin/plugin.json](extensions/work-hub/.github/plugin/plugin.json)
- [extensions/work-hub/README.md](extensions/work-hub/README.md)
- [extensions/work-hub/assets/preview.png](extensions/work-hub/assets/preview.png)
- [extensions/work-hub/data.mjs](extensions/work-hub/data.mjs)
- [extensions/work-hub/extension.mjs](extensions/work-hub/extension.mjs)
- [extensions/work-hub/package.json](extensions/work-hub/package.json)
- [extensions/work-hub/renderer.mjs](extensions/work-hub/renderer.mjs)
- [plugins/the-workshop/.github/plugin/plugin.json](plugins/the-workshop/.github/plugin/plugin.json)
- [plugins/the-workshop/README.md](plugins/the-workshop/README.md)
- [skills/bench-read/SKILL.md](skills/bench-read/SKILL.md)
- [skills/desk-journal/SKILL.md](skills/desk-journal/SKILL.md)
- [skills/desk-open/SKILL.md](skills/desk-open/SKILL.md)
- [skills/signal-write/SKILL.md](skills/signal-write/SKILL.md)
- [skills/workshop-create/SKILL.md](skills/workshop-create/SKILL.md)
- [website/scripts/a11y-audit.mjs](website/scripts/a11y-audit.mjs)
- [website/src/pages/extension/[id].astro](website/src/pages/extension/[id].astro)
- [website/src/pages/extensions.astro](website/src/pages/extensions.astro)
- [website/src/scripts/pages/card-render.ts](website/src/scripts/pages/card-render.ts)
- [website/src/scripts/pages/extensions-render.ts](website/src/scripts/pages/extensions-render.ts)
- [website/src/scripts/pages/extensions.ts](website/src/scripts/pages/extensions.ts)

</details>



Canvas Extensions are interactive, web-based UI experiences built using the Copilot SDK that live alongside GitHub Copilot Chat. Unlike static text responses, these extensions allow agents to present complex data, dashboards, and interactive tools directly within the IDE or web interface [AGENTS.md:24-24]().

This page provides a high-level overview of how Canvas Extensions are structured, registered, and discovered. For deep technical implementation details, see the child pages linked below.

## Core Architecture

Canvas Extensions follow a specific directory and entry-point pattern to ensure compatibility with the Copilot ecosystem.

### Entry Point and SDK Integration
Each extension must reside in its own folder under the `extensions/` directory and contain an `extension.mjs` file [AGENTS.md:87-87](). This file typically utilizes `@github/copilot-sdk/extension` to manage session lifecycles and render the interactive canvas [extensions/signals-dashboard/extension.mjs:12-12]().

Key architectural components include:
*   **Session Management**: Using `joinSession()` to connect the UI to the active agent conversation [extensions/signals-dashboard/extension.mjs:12-12]().
*   **HTTP Server**: Extensions often spin up a local node server to serve assets or handle dynamic requests from the canvas [extensions/signals-dashboard/extension.mjs:6-6]().
*   **Security**: Implementation of capability tokens and cross-site request checks to ensure safe interaction between the IDE and the extension.

For detailed architecture and SDK usage, see **[Extension Architecture and SDK](#13.1)**.

### Natural Language to Code Mapping: Extension Lifecycle

The following diagram illustrates how natural language requests for interactive views map to specific code entities and files within the extension system.

```mermaid
graph TD
    User["User: 'Open the signals dashboard'"] -- "Invokes Agent" --> TA["workshop-ta.agent.md"]
    TA -- "References Extension" --> Plugin["plugin.json"]
    
    subgraph "Code Entity Space"
        Plugin -- "points to" --> Entry["extension.mjs"]
        Entry -- "imports" --> SDK["@github/copilot-sdk/extension"]
        Entry -- "calls" --> JS["joinSession()"]
        Entry -- "calls" --> CC["createCanvas()"]
    end
    
    JS -- "Manages" --> Session["Interactive Session"]
    CC -- "Renders" --> UI["Canvas UI (React/HTML)"]

    style Entry stroke-width:2px
    style Plugin stroke-width:2px
```
**Sources:** [extensions/signals-dashboard/extension.mjs:12-12](), [agents/workshop-ta.agent.md:109-114](), [plugins/the-workshop/.github/plugin/plugin.json:28-32]()

## Registration and Metadata

Extensions are registered via a `plugin.json` file located in the `.github/plugin/` subdirectory of the extension folder [AGENTS.md:88-88](). This manifest defines the extension's identity and visual assets.

### Manifest Requirements
The repository enforces several conventions for extension metadata:
*   **`name`**: Must match the extension's folder name [CONTRIBUTING.md:147-147]().
*   **`logo`**: Must point exactly to `"assets/preview.png"` [AGENTS.md:91-91]().
*   **`extensions`**: Must be set to `"."` in the source manifest; the build system materializes this for distribution [AGENTS.md:92-92]().

### Build System Integration
The build script `eng/generate-website-data.mjs` scans the `extensions/` directory to extract metadata for the documentation site and marketplace. It specifically checks for the existence of `extension.mjs` entry points across several candidate paths [eng/generate-website-data.mjs:38-46]().

**Sources:** [CONTRIBUTING.md:143-150](), [AGENTS.md:88-96](), [eng/generate-website-data.mjs:38-46]()

## Discovery and Marketplace

Canvas Extensions are distributed as part of the broader Copilot Plugin ecosystem. Users can discover them through the website's extension gallery or install them via the Copilot CLI.

| Feature | Description | Code Reference |
| :--- | :--- | :--- |
| **Marketplace** | Extensions are aggregated into `marketplace.json` during the build process. | [AGENTS.md:127-127]() |
| **CLI Installation** | Extensions can be installed using `copilot plugin install <name>@awesome-copilot`. | [agents/workshop-ta.agent.md:118-120]() |
| **Website Preview** | The `extensions.astro` page provides a visual gallery using `assets/preview.png`. | [eng/generate-website-data.mjs:35-36]() |

### Code Mapping: Data Generation Flow

This diagram shows how source code metadata is transformed into the discovery interface.

```mermaid
graph LR
    subgraph "Source Space"
        ExtDir["extensions/signals-dashboard/"]
        Meta["plugin.json"]
        Preview["assets/preview.png"]
    end

    subgraph "Processing Space"
        GenScript["generate-website-data.mjs"]
        Parser["yaml-parser.mjs"]
    end

    subgraph "Discovery Space"
        WebData["website/public/data/"]
        Marketplace["marketplace.json"]
    end

    ExtDir --> GenScript
    Meta --> Parser
    Parser --> GenScript
    GenScript --> WebData
    GenScript --> Marketplace
```
**Sources:** [eng/generate-website-data.mjs:16-36](), [eng/yaml-parser.mjs:23-57](), [AGENTS.md:127-128]()

## Examples and Use Cases

The repository contains several reference implementations demonstrating the versatility of Canvas Extensions:
*   **Signals Dashboard**: A live dashboard for multi-agent coordination, showing desk status and "honesty gaps" [extensions/signals-dashboard/extension.mjs:1-4]().
*   **Accessibility Kanban**: An interactive board for managing accessibility-related tasks [extensions/accessibility-kanban/extension.mjs]().
*   **Backrooms Canvas**: A 3D webview-based game experience within the Copilot interface [extensions/backrooms-canvas/extension.mjs]().

For a full list of examples and their configurations, see **[Extension Examples and Use Cases](#13.2)**.

---

