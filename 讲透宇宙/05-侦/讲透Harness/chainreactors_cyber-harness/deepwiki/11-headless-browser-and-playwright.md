<!-- source: DeepWiki mcp.deepwiki.com · repo chainreactors/cyber-harness · page 11 Headless Browser and Playwright · fetched 2026-11-13 -->

# Headless Browser and Playwright

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/integration.md](docs/integration.md)
- [examples/acp/client/client.go](examples/acp/client/client.go)
- [examples/acp/client/client_test.go](examples/acp/client/client_test.go)
- [examples/acp/client/main.go](examples/acp/client/main.go)
- [examples/acp/server/main.go](examples/acp/server/main.go)
- [examples/rmcp/main.go](examples/rmcp/main.go)
- [examples/rmcp/main_test.go](examples/rmcp/main_test.go)
- [pkg/exts/browser/extension_test.go](pkg/exts/browser/extension_test.go)
- [tools/katana/katana.go](tools/katana/katana.go)
- [tools/katana/katana_test.go](tools/katana/katana_test.go)
- [tools/playwright/browser.go](tools/playwright/browser.go)
- [tools/playwright/recorder.go](tools/playwright/recorder.go)
- [tools/playwright/recorder_test.go](tools/playwright/recorder_test.go)
- [tools/scan/capability_katana.go](tools/scan/capability_katana.go)
- [tools/scan/capability_katana_test.go](tools/scan/capability_katana_test.go)

</details>



This page provides a high-level overview of the headless browser automation subsystem within the `aiscan` platform. This subsystem is crucial for security testing scenarios that involve client-side JavaScript, dynamic content, and complex user interactions. It comprises two main components: the `pkg/headless` engine, which provides a Go-based API for browser automation, and the `tools/playwright` integration, which offers a command-line interface for interactive browser control, session management, and recording.

The `pkg/headless` engine, built upon the `go-rod` library, enables programmatic control over a Chromium-based browser. It supports a wide range of page actions, request interception, and template-driven automation flows, making it suitable for automated vulnerability scanning and data extraction from web applications.

The `tools/playwright` component extends this capability by providing an interactive shell for browser-based security testing. It allows users to manually control a browser, record actions for later replay or template generation, and manage persistent browser sessions. This integration bridges the gap between automated scanning and manual exploration, offering a powerful environment for web security assessments.

For detailed information on the `pkg/headless` engine, including its architecture, page actions, and template execution, refer to [Headless Engine and Page Actions](#11.1). For specifics on the `tools/playwright` integration, such as session management, recording, and interactive commands, see [Playwright Tool Integration](#11.2).

## Headless Engine (`pkg/headless`)

The `pkg/headless` package provides the core functionality for headless browser automation. It leverages the `go-rod` library, a high-level driver for the Chrome DevTools Protocol (CDP), to interact with a Chromium instance. This engine is designed to execute sequences of browser actions defined in templates, enabling complex web interactions for security testing.

The central component is the `headless.Engine` struct, which manages the lifecycle of the browser instance, including launching, connecting, and closing it [pkg/headless/engine.go:21-32](). It can operate with an internally managed browser or connect to an externally provided one. The `headless.Page` struct wraps a `go-rod` page and is responsible for executing individual actions [pkg/headless/page.go:36-46](). It maintains state, including variables for template interpolation and a history of network requests.

A key feature of the `headless` engine is its ability to intercept and modify network requests and responses. This is achieved through `rod.HijackRouter` for modifications and a native CDP Fetch-domain based `headless.Hijack` for capture-only scenarios [pkg/headless/page.go:48-52](), allowing for advanced manipulation of web traffic during automation flows.

The engine supports a rich set of browser actions, such as navigation, clicking elements, typing text, taking screenshots, executing JavaScript, and waiting for various page events [pkg/headless/action_types.go:15-66](). These actions can be combined into complex sequences within templates, enabling sophisticated automation scenarios. Expressions within action arguments are evaluated using `neutron`'s DSL engine, allowing for dynamic values and functions [pkg/headless/expressions.go:20-26]().

For details on engine initialization, page lifecycle, action types, expression evaluation, and request interception, see [Headless Engine and Page Actions](#11.1).

### Headless Engine Architecture
```mermaid
graph TD
    subgraph "Headless Engine (pkg/headless)"
        E[headless.Engine] --> B(rod.Browser)
        E -- "Manages" --> I(headless.Instance)
        I -- "Creates" --> P(headless.Page)
        P -- "Executes" --> A(headless.Action)
        P -- "Intercepts" --> HR(rod.HijackRouter)
        P -- "Captures" --> H(headless.Hijack)
        A -- "Resolves expressions" --> EX(evaluateExpression)
        A -- "Uses selectors" --> S(selectorBy)
        P -- "Stores" --> HE(HistoryEntry)
        E -- "Configured by" --> HO(HeadlessOptions)
        E -- "Uses" --> HC(HTTP Client)
    end

    subgraph "External Libraries"
        B --> "Chrome DevTools Protocol"
        HR --> "Chrome DevTools Protocol"
        H --> "Chrome DevTools Protocol"
        EX --> "neutron/common.Evaluate"
    end

    style E fill:#f9f,stroke:#333,stroke-width:2px
    style P fill:#bbf,stroke:#333,stroke-width:2px
    style A fill:#ccf,stroke:#333,stroke-width:2px
    style HR fill:#cfc,stroke:#333,stroke-width:2px
    style H fill:#cfc,stroke:#333,stroke-width:2px
    style EX fill:#ffc,stroke:#333,stroke-width:2px
    style S fill:#ffc,stroke:#333,stroke-width:2px
    style HE fill:#eee,stroke:#333,stroke-width:1px
    style HO fill:#eee,stroke:#333,stroke-width:1px
    style HC fill:#eee,stroke:#333,stroke-width:1px
```
Sources:
- [pkg/headless/engine.go:21-32]()
- [pkg/headless/page.go:36-46]()
- [pkg/headless/page.go:48-52]()
- [pkg/headless/action_types.go:15-66]()
- [pkg/headless/expressions.go:20-26]()

## Playwright Tool Integration (`tools/playwright`)

The `tools/playwright` package provides a command-line interface for interacting with the headless browser engine, offering capabilities for interactive security testing, session management, and action recording. This tool is designed to be a full-build-only feature, meaning it's available only in `aiscan-full` builds due to its dependency on a Chromium browser binary. The `playwright` command is registered as a tool within the `cyber` framework [pkg/exts/browser/extension_test.go:26-28]().

The `playwright.Command` struct implements the `commands.Command` interface, allowing it to be invoked as a pseudo-command within the `aiscan` agent [tools/playwright/browser.go:34-53](). It manages multiple browser sessions, each represented by a `playwright.Session` struct, enabling multi-step interactive workflows. Users can open, close, list, and attach to browser sessions, controlling them through a rich set of subcommands.

Key functionalities include:
- **Interactive Control**: Commands like `click`, `fill`, `evaluate`, `screenshot`, and `network` allow users to interact with web pages, extract data, and capture visual evidence [tools/playwright/browser.go:135-162]().
- **Session Management**: Persistent browser sessions can be created and managed, allowing for complex, multi-page interactions without losing state [tools/playwright/browser.go:110-124]().
- **Action Recording**: The tool can record user interactions and generate `nuclei`-compatible headless templates, facilitating the conversion of manual testing steps into automated scans [tools/playwright/recorder.go:20-31](). This feature is crucial for creating reproducible test cases and integrating manual findings into automated workflows.
- **Network Interception**: It provides commands to start, dump, and stop network traffic capture for a session, aiding in the analysis of web requests and responses [tools/playwright/browser.go:105]().

The `playwright` tool integrates with the `pkg/headless` engine by using `go-rod` for browser control. It translates user commands into `go-rod` operations and, when recording, maps them to `headless.ActionType` values for template generation [tools/playwright/recorder.go:117-178]().

For a detailed breakdown of browser session management, interactive commands, recording capabilities, and its role as a full-build-only feature, refer to [Playwright Tool Integration](#11.2).

### Playwright Tool Command Flow
```mermaid
graph TD
    subgraph "AIScan Agent"
        A[Agent Loop] --> C(playwright.Command)
        C -- "Executes" --> S(playwright.Session)
    end

    subgraph "Playwright Tool (tools/playwright)"
        C -- "Manages" --> S
        S -- "Wraps" --> P(rod.Page)
        S -- "Records actions" --> R(playwright.recorder)
        R -- "Generates" --> T(headless.Template)
        C -- "Configures" --> B(rod.Browser)
        C -- "Sets proxy" --> B
        C -- "Sets browser mode" --> B
    end

    subgraph "Headless Engine (pkg/headless)"
        T --> HE(headless.Engine)
        HE -- "Executes" --> P
    end

    subgraph "User Interaction"
        U[User Input] --> C
    end

    style C fill:#f9f,stroke:#333,stroke-width:2px
    style S fill:#bbf,stroke:#333,stroke-width:2px
    style P fill:#ccf,stroke:#333,stroke-width:2px
    style R fill:#cfc,stroke:#333,stroke-width:2px
    style T fill:#ffc,stroke:#333,stroke-width:2px
    style B fill:#eee,stroke:#333,stroke-width:1px
    style HE fill:#eee,stroke:#333,stroke-width:1px
```
Sources:
- [pkg/exts/browser/extension_test.go:26-28]()
- [tools/playwright/browser.go:34-53]()
- [tools/playwright/browser.go:135-162]()
- [tools/playwright/recorder.go:20-31]()
- [tools/playwright/recorder.go:117-178]()

---

