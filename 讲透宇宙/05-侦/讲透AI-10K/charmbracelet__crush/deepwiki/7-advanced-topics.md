<!-- source: DeepWiki mcp.deepwiki.com · repo charmbracelet/crush · page 7 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/agenttest/coordinator.go](internal/agent/agenttest/coordinator.go)
- [internal/agent/hooked_tool.go](internal/agent/hooked_tool.go)
- [internal/agent/hooked_tool_test.go](internal/agent/hooked_tool_test.go)
- [internal/agent/hooks_test.go](internal/agent/hooks_test.go)
- [internal/agent/turn_hooks.go](internal/agent/turn_hooks.go)
- [internal/app/hooks.go](internal/app/hooks.go)
- [internal/app/hooks_test.go](internal/app/hooks_test.go)
- [internal/config/hooks.go](internal/config/hooks.go)
- [internal/config/hooks_test.go](internal/config/hooks_test.go)
- [internal/config/reload_hooks_test.go](internal/config/reload_hooks_test.go)
- [internal/config/resolve.go](internal/config/resolve.go)
- [internal/config/resolve_test.go](internal/config/resolve_test.go)
- [internal/env/env.go](internal/env/env.go)
- [internal/env/env_test.go](internal/env/env_test.go)
- [internal/hooks/config.go](internal/hooks/config.go)
- [internal/hooks/events.go](internal/hooks/events.go)
- [internal/hooks/hooks.go](internal/hooks/hooks.go)
- [internal/hooks/hooks_test.go](internal/hooks/hooks_test.go)
- [internal/hooks/input.go](internal/hooks/input.go)
- [internal/hooks/runner.go](internal/hooks/runner.go)
- [internal/shell/comparison_test.go](internal/shell/comparison_test.go)
- [internal/shell/doc.go](internal/shell/doc.go)

</details>



This section collects topics that extend beyond typical day-to-day usage of Crush. These are important for power users, contributors, and developers integrating Crush into complex workflows.

For detailed coverage of specific advanced subsystems, see the child pages linked below.

## Variable Resolution

Crush supports dynamic configuration values through a variable resolution system. The `VariableResolver` interface [internal/config/resolve.go:16-18]() and its primary implementation `shellVariableResolver` [internal/config/resolve.go:52-55]() resolve environment variables and shell commands within `ProviderConfig`, `MCP`, and `LSP` fields via `shell.ExpandValue` [internal/config/resolve.go:68]() and pluggable custom resolvers.

**Diagram: Configuration Variable Resolution**

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        "EnvironmentVariable"
        "CommandSubstitution"
    end

    subgraph "CodeEntitySpace"
        [VariableResolver] --> [shellVariableResolver]
        [shellVariableResolver] --> [shell.ExpandValue]
    end
```
Sources: [internal/config/resolve.go:16-18](), [internal/config/resolve.go:52-55](), [internal/config/resolve.go:68]()

For details, see [Variable Resolution](#7.1).

## Cross-Platform Support

Crush provides first-class support across macOS, Linux, and Windows by abstracting platform-specific behaviors. This includes POSIX shell emulation on Windows via `mvdan.cc/sh`, bundled coreutils, line-ending normalization in `fsext`, named pipes versus Unix sockets, clipboard variations, notification backends, DNS fallback, and the `CGO_ENABLED=0` build strategy for fully static binaries.

Sources: [internal/config/load.go:14-14]()

For details, see [Cross-Platform Support](#7.2).

## Telemetry and Analytics

Crush includes an event telemetry subsystem handled via `event.Init`, `event.Send`, and `event.Error`. It integrates with PostHog, respects the `DisableMetrics` configuration flag, collects usage data, and supports the `crush stats` command paired with an interactive HTML dashboard.

Sources: [schema.json:1-938]()

For details, see [Telemetry and Analytics](#7.3).

## Project Initialization and Skills

Crush manages project onboarding flows and project detection using the `projects` package, supporting `initializeProject` prompts and the `InitializeAs` option. It also implements Agent Skills via the `SKILL.md` format, discovery through configured `skills_paths`, builtin skills, tracking, and validation subsystems.

**Diagram: Project Initialization and Skills Discovery**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        "SkillDefinitionFile"
        "OnboardingPrompt"
    end

    subgraph "CodeEntitySpace"
        [projects.Service] --> [InitializeAs]
        [projects.Service] --> [AgentSkills]
        [AgentSkills] --> [skills_paths]
    end
```
Sources: [internal/config/config.go:25-25]()

For details, see [Project Initialization and Skills](#7.4).

## Hooks System

The PreToolUse and PostToolUse hook systems allow defining shell-based hooks using `Hook` and `HookConfig` types. Hooks are managed by a runner execution model (`Runner` defined in [internal/hooks/runner.go:40-47]()) that processes input payloads (`Payload` defined in [internal/hooks/input.go:25-40]()), output envelopes, exit code semantics, timeouts, and wraps agent tools via `hookedTool` [internal/agent/hooked_tool.go:18-21]() to integrate with permissions.

**Diagram: Hook Execution and Tool Interception**

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        "HookCommandScript"
        "ToolExecutionPayload"
    end

    subgraph "CodeEntitySpace"
        [Runner] --> [Payload]
        [hookedTool] --> [Runner]
    end
```
Sources: [internal/hooks/runner.go:40-47](), [internal/hooks/input.go:25-40](), [internal/agent/hooked_tool.go:18-21]()

For details, see [Hooks System](#7.5).

## Herdr Integration and Updates

Crush integrates with the `herdr` terminal multiplexer by reporting agent state over a Unix socket using a defined event vocabulary and app wiring. Additionally, it implements self-update checks via `internal/update`.

Sources: [internal/config/store.go:1-26]()

For details, see [Herdr Integration and Updates](#7.6).

## Authentication and OAuth Flows

Crush provides login and logout TUIs and manages OAuth flows for providers such as OpenAI, GitHub Copilot, Hyper, and MCP servers. It runs local callback servers for auth redirects and handles token storage, refresh, and single-flighting within `ConfigStore` [internal/config/store.go:117-118]().

Sources: [internal/config/load.go:108-110](), [internal/config/store.go:117-118]()

For details, see [Authentication and OAuth Flows](#7.7).

---

