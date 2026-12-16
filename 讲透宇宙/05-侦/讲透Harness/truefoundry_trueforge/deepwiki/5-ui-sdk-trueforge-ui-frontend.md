<!-- source: DeepWiki mcp.deepwiki.com · repo truefoundry/trueforge · page 5 UI SDK (`trueforge-ui`) & Frontend · fetched 2026-11-13 -->

# UI SDK (`trueforge-ui`) & Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ui-sdk/concepts/agent-modes.mdx](docs/ui-sdk/concepts/agent-modes.mdx)
- [docs/ui-sdk/concepts/architecture.mdx](docs/ui-sdk/concepts/architecture.mdx)
- [docs/ui-sdk/get-started/quickstart.mdx](docs/ui-sdk/get-started/quickstart.mdx)
- [docs/ui-sdk/guides/layouts.mdx](docs/ui-sdk/guides/layouts.mdx)
- [docs/ui-sdk/guides/troubleshooting.mdx](docs/ui-sdk/guides/troubleshooting.mdx)
- [docs/ui-sdk/reference/atoms.mdx](docs/ui-sdk/reference/atoms.mdx)
- [docs/ui-sdk/reference/hooks.mdx](docs/ui-sdk/reference/hooks.mdx)
- [docs/ui-sdk/reference/server.mdx](docs/ui-sdk/reference/server.mdx)
- [docs/ui-sdk/reference/trueforge-ui.mdx](docs/ui-sdk/reference/trueforge-ui.mdx)
- [docs/ui-sdk/setup-custom-ui/custom-theme.mdx](docs/ui-sdk/setup-custom-ui/custom-theme.mdx)
- [packages/trueforge-ui/README.md](packages/trueforge-ui/README.md)
- [packages/trueforge-ui/src/index.ts](packages/trueforge-ui/src/index.ts)
- [packages/trueforge-ui/src/theme/defaultSlots.ts](packages/trueforge-ui/src/theme/defaultSlots.ts)
- [packages/trueforge-ui/test/publicUiExports.test.ts](packages/trueforge-ui/test/publicUiExports.test.ts)

</details>



The TrueForge UI layer consists of a themeable, composable React SDK (`packages/trueforge-ui`) built on top of `assistant-ui`, along with a lightweight reference frontend application (`packages/frontend`) [packages/trueforge-ui/README.md:1-20](). The SDK provides a complete suite of atoms, containers, and agent-specific logic designed to interface seamlessly with TrueForge backend servers or TrueFoundry control planes [packages/trueforge-ui/README.md:8-16]().

### Architecture & Component Hierarchy

The UI is structured into several layers: the **Server Adapter** (bridging the SDK to the API), the **Container/Component Layer** (managing state and layout), and the **Theme Layer** (handling visual presentation and design tokens) [packages/trueforge-ui/README.md:8-17]().

Title: "UI SDK Initialization & Context Stack bridging natural language to code entities"
```mermaid
graph TD
  subgraph "Code Entity Space: packages/trueforge-ui"
    TrueForgeUI["TrueForgeUI"] --> ShellModeProvider["ShellModeProvider"]
    ShellModeProvider --> ServerProvider["ServerProvider"]
    ServerProvider --> ThemeProvider["ThemeProvider"]
    ThemeProvider --> SlotsProvider["SlotsProvider"]
  end

  subgraph "Code Entity Space: packages/frontend"
    App["App.tsx"] --> TrueForgeUI
  end
```
Sources: [packages/trueforge-ui/src/index.ts:1-32](), [docs/ui-sdk/concepts/architecture.mdx:30-45]()

---

## 5.1 TrueForgeUI Component Architecture

The `<TrueForgeUI />` component serves as the primary entry point for the SDK [docs/ui-sdk/reference/trueforge-ui.mdx:1-8](). It manages the lifecycle of confidential chat interfaces, supporting layout modes such as `sidebar`, `drawer`, `dock`, and `widget` [docs/ui-sdk/guides/layouts.mdx:1-8](). Internally, it relies on the `ShellModeProvider` state machine and `SlotsProvider` to control navigation between chats, agent settings, and the library [packages/trueforge-ui/test/publicUiExports.test.ts:109-122]().

For full architectural details, component hierarchies, slot overrides, and session/schedule views, see [TrueForgeUI Component Architecture](#5.1).

Sources: [docs/ui-sdk/reference/trueforge-ui.mdx:49-71](), [packages/trueforge-ui/test/publicUiExports.test.ts:109-122]()

---

## 5.2 Theming & Styling

TrueForge uses a token-based theming system integrated with Tailwind CSS [packages/trueforge-ui/README.md:53-56](). The `ThemeProvider` manages semantic CSS tokens, brand presets (`trueforge`, `claude`, `chatgpt`, `gemini`), and dark/light/system color modes [docs/ui-sdk/reference/trueforge-ui.mdx:95-106](). Hosts can override individual design tokens via the `tokens` prop to customize surfaces, buttons, and typography [docs/ui-sdk/setup-custom-ui/custom-theme.mdx:1-32]().

| Feature | Description |
| :--- | :--- |
| **Theme Presets** | Built-in color schemes matching popular AI interfaces (`PRESETS`). |
| **Semantic Tokens** | Variables mapped to CSS custom properties (e.g., `primaryButtonBg` maps to `--primary-button-bg`) [docs/ui-sdk/setup-custom-ui/custom-theme.mdx:108-111](). |
| **Color Modes** | Supports light, dark, and system-default tracking via `localStorage` [docs/ui-sdk/reference/trueforge-ui.mdx:102-106](). |
| **Tailwind Pipeline** | Built on Tailwind CSS with zero-config default styling via `styles.css` [packages/trueforge-ui/README.md:53-70](). |

For implementation guides and token tables, see [Theming & Styling](#5.2).

Sources: [docs/ui-sdk/setup-custom-ui/custom-theme.mdx:1-132](), [docs/ui-sdk/reference/trueforge-ui.mdx:95-133]()

---

## 5.3 Agent Modes, Composer & Agent Library

The SDK supports four operational modes governed by the `agentConfig.mode` property [docs/ui-sdk/concepts/agent-modes.mdx:1-14](). These modes determine whether users are restricted to a single agent, can browse saved agents from a library via `AgentsLibrary`, or can author ad-hoc agents using the composer [docs/ui-sdk/concepts/agent-modes.mdx:18-24]().

*   `SingleAgent`: Pins the UI to a single named agent with selection controls hidden [docs/ui-sdk/concepts/agent-modes.mdx:26-28]().
*   `AgentLibrary`: Allows users to pick from saved agents returned by the catalog [docs/ui-sdk/concepts/agent-modes.mdx:30-32]().
*   `AgentComposer`: Enables users to assemble ad-hoc agent specifications [docs/ui-sdk/concepts/agent-modes.mdx:38-40]().
*   `AgentLibraryWithComposer`: The default hybrid mode supporting both library browsing and draft composition [docs/ui-sdk/concepts/agent-modes.mdx:48-51]().

For detailed configuration guides, drafting flows, and `SaveAgentButton` mechanics, see [Agent Modes, Composer & Agent Library](#5.3).

Sources: [docs/ui-sdk/concepts/agent-modes.mdx:1-52](), [docs/ui-sdk/reference/trueforge-ui.mdx:73-93]()

---

## 5.4 TrueForge Agent Server Adapter

The `trueforge-agent-server-adapter` plugin provides the bridge between the UI components and backend execution engines [packages/trueforge-ui/README.md:103-110](). It defines server contracts like `chatServer`, `builderServer`, and `agentSessionsServer`, handling session persistence, turn execution, streaming, and catalog management for models, skills, and MCP connectors [packages/trueforge-ui/test/publicUiExports.test.ts:168-226]().

Title: "Server Adapter & SDK Client Flow bridging natural language to code entities"
```mermaid
graph LR
  subgraph "Code Entity Space: packages/trueforge-ui"
    AgentStepsCard["AgentStepsCard"] --> chatServer["chatServer"]
    AgentConfigPanel["AgentConfigPanel"] --> builderServer["builderServer"]
  end

  subgraph "Code Entity Space: packages/trueforge-sdk"
    chatServer --> TrueForgeClient["TrueForgeClient"]
    builderServer --> TrueForgeClient
  end

  subgraph "Code Entity Space: packages/trueforge"
    TrueForgeClient --> HonoAPI["Hono HTTP Router"]
  end
```
Sources: [packages/trueforge-ui/README.md:103-110](), [packages/trueforge-ui/test/publicUiExports.test.ts:168-226]()

For complete interface definitions and custom adapter contracts, see [TrueForge Agent Server Adapter](#5.4).

---

## 5.5 Frontend Application (`packages/frontend`)

The `packages/frontend` workspace contains the thin host application that boots the UI SDK [packages/trueforge-ui/README.md:1-20](). It handles authentication gating via `authFetch`, session bootstrapping, public base path resolution, and Vite proxy configuration to serve the complete dashboard.

For details on the host app entrypoint and build configuration, see [Frontend Application (`packages/frontend`)](#5.5).

Sources: [packages/trueforge-ui/README.md:1-20]()

---

