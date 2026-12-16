<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/minimax-code · page 4 User Interfaces · fetched 2026-12-14 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tui-capabilities.md](docs/tui-capabilities.md)
- [packages/tui/src/cli/main.ts](packages/tui/src/cli/main.ts)
- [packages/tui/src/cli/network-proxy.ts](packages/tui/src/cli/network-proxy.ts)
- [packages/tui/src/tui/app.ts](packages/tui/src/tui/app.ts)
- [packages/tui/test/unit/network-proxy-socks5.test.ts](packages/tui/test/unit/network-proxy-socks5.test.ts)
- [packages/tui/test/unit/network-proxy.test.ts](packages/tui/test/unit/network-proxy.test.ts)
- [packages/tui/test/unit/tui-app.test.ts](packages/tui/test/unit/tui-app.test.ts)
- [release/public-source.json](release/public-source.json)
- [test/vitest-suites.json](test/vitest-suites.json)

</details>



This page provides a high-level overview of the user interface components within the `minimax-code` project, primarily focusing on the `packages/tui` directory [packages/tui/src/tui/app.ts:63-141](). It covers the interactive Terminal User Interface (TUI), headless execution modes, the Agent Client Protocol (ACP) adapter, and shared command-line interface (CLI) plumbing [packages/tui/src/cli/main.ts:86-173](). Deeper technical details for each of these areas are covered in their respective child pages.

Sources:
- [packages/tui/src/tui/app.ts:63-141]()
- [packages/tui/src/cli/main.ts:86-173]()

## Interactive TUI

The interactive TUI, assembled via `createTuiApp` in `packages/tui/src/tui/app.ts`, serves as the primary user-facing component for direct interaction with the MiniMax coding agent [packages/tui/src/tui/app.ts:63-141](). It provides a rich terminal experience for users to initiate sessions, observe agent progress via `TuiChatController`, and interact with the agent's responses [packages/tui/src/tui/app.ts:132-141](). This includes rendering components, managing product context, and handling update and check-in flows [packages/tui/src/tui/app.ts:48-50]().

For details, see [Interactive TUI](#4.1).

Sources:
- [packages/tui/src/tui/app.ts:48-141]()

## Headless and ACP Modes

Beyond the interactive TUI, `minimax-code` supports non-interactive execution through headless mode (`runExec` in `packages/tui/src/cli/main.ts`) and integration via the Agent Client Protocol (`runAcp`) [packages/tui/src/cli/main.ts:141-156](). Headless mode allows the agent to run without a direct user interface for automated tasks or scripting [packages/tui/src/cli/main.ts:141-149](). The ACP adapter provides a programmatic interface for external systems to communicate with and control the agent [packages/tui/src/cli/main.ts:150-156]().

For details, see [Headless and ACP Modes](#4.2).

Sources:
- [packages/tui/src/cli/main.ts:141-156]()

## Observability, Analytics and Telemetry

The observability subsystem handles monitoring and data collection within the application, implemented via modules like `TuiObservability` [packages/tui/test/unit/tui-app.test.ts:133-160](). This includes session analytics, error reporting, and telemetry. The system features privacy redaction safeguards to exclude sensitive information before diagnostic uploads or event streams are processed.

For details, see [Observability, Analytics and Telemetry](#4.3).

Sources:
- [packages/tui/test/unit/tui-app.test.ts:133-160]()

## User Interface Architecture Overview

The user interface layer acts as the entry point for user interaction, translating CLI flags and terminal inputs into actions processed by application services and runtimes.

### Diagram: User Interface Component Flow

```mermaid
graph TD
    User["UserInteraction"] --> TUI["createTuiApp(packages/tui/src/tui/app.ts)"]
    User --> CLI["runTuiCli(packages/tui/src/cli/main.ts)"]
    ExternalSystem["ExternalSystem"] --> ACP["runAcpAdapter(packages/code-acp)"]

    TUI --> CliService["CliService"]
    CLI --> CliService
    ACP --> CliService

    CliService --> LocalApplications["LocalRuntimeV2(packages/local-runtime-v2)"]
    LocalApplications --> SessionTurnAgentServices["SessionTurnAgentServices"]
    SessionTurnAgentServices --> PiModelProvidersLocalTools["PiModelProvidersLocalTools"]

    subgraph UserInterfaceLayer
        TUI
        CLI
        ACP
    end

    subgraph CoreRuntime
        CliService
        LocalApplications
        SessionTurnAgentServices
        PiModelProvidersLocalTools
    end
```
Sources:
- [packages/tui/src/tui/app.ts:63-141]()
- [packages/tui/src/cli/main.ts:86-173]()

### Diagram: CLI and Runtime Plumbing

This diagram illustrates how proxy configuration and CLI entry points route requests into the core chat controller and runtime layers.

```mermaid
graph TD
    Process["ProcessEnv"] --> ConfigureProxy["configureTuiNetworkProxy(packages/tui/src/cli/network-proxy.ts)"]
    ConfigureProxy --> ResolveConfig["resolveTuiProxyConfiguration"]
    ResolveConfig --> RunCli["runTuiCli(packages/tui/src/cli/main.ts)"]
    RunCli --> LaunchTui["launchTui(packages/tui/src/tui/launcher.ts)"]
    LaunchTui --> CreateApp["createTuiApp(packages/tui/src/tui/app.ts)"]
    CreateApp --> Controller["TuiChatController(packages/tui/src/tui/controller/chat-controller.ts)"]

    subgraph CLIPlumbing
        Process
        ConfigureProxy
        ResolveConfig
        RunCli
    end

    subgraph TUIExecution
        LaunchTui
        CreateApp
        Controller
    end
```
Sources:
- [packages/tui/src/cli/main.ts:86-173]()
- [packages/tui/src/cli/network-proxy.ts:69-120]()
- [packages/tui/src/tui/app.ts:63-141]()

---

