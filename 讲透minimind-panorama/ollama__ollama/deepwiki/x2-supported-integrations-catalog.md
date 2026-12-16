<!-- source: DeepWiki mcp.deepwiki.com · repo ollama/ollama · extra page Supported Integrations Catalog · fetched 2026-11-26 -->

# Supported Integrations Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/launch/claude.go](cmd/launch/claude.go)
- [cmd/launch/claude_test.go](cmd/launch/claude_test.go)
- [cmd/launch/cline.go](cmd/launch/cline.go)
- [cmd/launch/cline_test.go](cmd/launch/cline_test.go)
- [cmd/launch/codex.go](cmd/launch/codex.go)
- [cmd/launch/codex_test.go](cmd/launch/codex_test.go)
- [cmd/launch/context_window_test.go](cmd/launch/context_window_test.go)
- [cmd/launch/deepseek_harness.go](cmd/launch/deepseek_harness.go)
- [cmd/launch/deepseek_harness_test.go](cmd/launch/deepseek_harness_test.go)
- [cmd/launch/droid.go](cmd/launch/droid.go)
- [cmd/launch/droid_test.go](cmd/launch/droid_test.go)
- [cmd/launch/hermes.go](cmd/launch/hermes.go)
- [cmd/launch/hermes_test.go](cmd/launch/hermes_test.go)
- [cmd/launch/kimi.go](cmd/launch/kimi.go)
- [cmd/launch/kimi_code_test.go](cmd/launch/kimi_code_test.go)
- [cmd/launch/kimi_test.go](cmd/launch/kimi_test.go)
- [cmd/launch/model_inventory_test.go](cmd/launch/model_inventory_test.go)
- [cmd/launch/muse.go](cmd/launch/muse.go)
- [cmd/launch/openclaw.go](cmd/launch/openclaw.go)
- [cmd/launch/openclaw_test.go](cmd/launch/openclaw_test.go)
- [cmd/launch/opencode.go](cmd/launch/opencode.go)
- [cmd/launch/opencode_context_test.go](cmd/launch/opencode_context_test.go)
- [cmd/launch/opencode_test.go](cmd/launch/opencode_test.go)
- [cmd/launch/runner_exec_only_test.go](cmd/launch/runner_exec_only_test.go)
- [cmd/launch/test_config_helpers_test.go](cmd/launch/test_config_helpers_test.go)
- [docs/capabilities/embeddings.mdx](docs/capabilities/embeddings.mdx)
- [docs/capabilities/structured-outputs.mdx](docs/capabilities/structured-outputs.mdx)
- [docs/integrations/claude-code.mdx](docs/integrations/claude-code.mdx)
- [docs/integrations/codex.mdx](docs/integrations/codex.mdx)
- [docs/integrations/copilot-cli.mdx](docs/integrations/copilot-cli.mdx)
- [docs/integrations/deepseek-harness.mdx](docs/integrations/deepseek-harness.mdx)
- [docs/integrations/droid.mdx](docs/integrations/droid.mdx)
- [docs/integrations/hermes-desktop.mdx](docs/integrations/hermes-desktop.mdx)
- [docs/integrations/hermes.mdx](docs/integrations/hermes.mdx)
- [docs/integrations/marimo.mdx](docs/integrations/marimo.mdx)
- [docs/integrations/onyx.mdx](docs/integrations/onyx.mdx)
- [docs/integrations/openclaw.mdx](docs/integrations/openclaw.mdx)
- [docs/integrations/opencode.mdx](docs/integrations/opencode.mdx)
- [docs/integrations/roo-code.mdx](docs/integrations/roo-code.mdx)
- [docs/integrations/vscode.mdx](docs/integrations/vscode.mdx)
- [docs/styling.css](docs/styling.css)

</details>



## Purpose and Scope

This page provides full technical documentation for the third-party integrations supported by Ollama’s launcher subsystem (`cmd/launch/`). It details the implementation, credential injection mechanisms, configuration file handlers, and environment setup for each integrated AI assistant, IDE extension, and desktop environment, including Claude Code, Claude Desktop, Codex and ChatGPT desktop app, OpenCode, OpenClaw, Pi, Kimi, Droid, Cline, Hermes, DeepSeek harness, Goose, JetBrains, and VS Code.

---

## 1. Integration Framework and Core Interfaces

Ollama models are exposed to external applications through standard OpenAI and Anthropic compatibility layers, supplemented by specialized launcher plugins that automate installation, configuration generation, and process execution.

The launcher subsystem defines several core Go interfaces that integrations implement depending on their capabilities [cmd/launch/openclaw_test.go:20-36]():
* `Runner`: Executes the target integration binary with environment variables and command-line flags.
* `Editor`: Modifies local configuration files or generates inline configurations to inject Ollama as a model provider [cmd/launch/opencode.go:21-26]().
* `ManagedSingleModel`: Manages a single active model state for tools that require explicit model selection [cmd/launch/hermes_test.go:90-92]().
* `RestorableIntegration`: Supports restoring original configuration state when Ollama integration is disabled [cmd/launch/codex.go:25-29]().

Title: Integration Architecture and Interface Routing
```mermaid
graph TD
    CLI["cmd/launch CLI"] -->|Dispatches| Runner["launch.Runner"]
    CLI -->|Modifies| Editor["launch.Editor"]
    Runner -->|Configures| Claude["launch.Claude"]
    Runner -->|Configures| OpenCode["launch.OpenCode"]
    Runner -->|Configures| Openclaw["launch.Openclaw"]
    Editor -->|Writes Config| Codex["launch.Codex"]
    Editor -->|Rewrites YAML| Hermes["launch.Hermes"]
    
    subgraph "Code Entity Space"
        Claude
        OpenCode
        Openclaw
        Codex
        Hermes
    end

    Sources: cmd/launch/claude.go:15-18, cmd/launch/opencode.go:21-26, cmd/launch/openclaw.go:26-28, cmd/launch/codex.go:20-23, cmd/launch/hermes.go:69-71
```
*Sources: cmd/launch/claude.go:15-18, cmd/launch/opencode.go:21-26, cmd/launch/openclaw.go:26-28, cmd/launch/codex.go:20-23, cmd/launch/hermes.go:69-71*

---

## 2. Terminal and CLI Coding Assistants

### 2.1 Claude Code
The `Claude` struct implements the `Runner` interface to launch Anthropic’s `claude` CLI [cmd/launch/claude.go:15-18](). 

* **Implementation & Data Flow**: `Run()` resolves the `claude` binary by checking `PATH` and fallback locations (`~/.local/bin/claude` or `~/.claude/local/claude`), verifies installer dependencies (`curl`, `bash`, or `powershell` on Windows), optionally runs the official installer script if missing, and executes the command with injected environment variables [cmd/launch/claude.go:29-65, 90-169]().
* **Environment Injection**: `envVars()` overrides API routing by setting `ANTHROPIC_BASE_URL` to the local Ollama instance (`envconfig.Host().String()`), nullifying `ANTHROPIC_API_KEY`, setting `ANTHROPIC_AUTH_TOKEN=ollama`, and mapping model tiers (`ANTHROPIC_DEFAULT_OPUS_MODEL`, `ANTHROPIC_DEFAULT_SONNET_MODEL`, `ANTHROPIC_DEFAULT_HAIKU_MODEL`, `CLAUDE_CODE_SUBAGENT_MODEL`) to the requested Ollama model [cmd/launch/claude.go:67-88, 179-198]().

*Sources: cmd/launch/claude.go:15-198*

### 2.2 OpenCode
`OpenCode` implements both `Runner` and `Editor` to integrate OpenCode with Ollama [cmd/launch/opencode.go:21-26]().

* **Implementation & Data Flow**: Rather than writing permanent configuration files to disk during run execution, `OpenCode` builds a JSON configuration payload in `Edit()` and passes it at execution time via the `OPENCODE_CONFIG_CONTENT` environment variable [cmd/launch/opencode.go:21-26, 62-64]().
* **Model State Sync**: It formats vision capabilities (`modalities.input`) and thinking parameters (`reasoningEffort`) based on model metadata [cmd/launch/opencode_test.go:165-208]().

*Sources: cmd/launch/opencode.go:21-228, cmd/launch/opencode_test.go:165-208*

### 2.3 OpenClaw
`Openclaw` manages OpenClaw agent instances, handling security prompts, daemon setup, and gateway lifecycle management [cmd/launch/openclaw.go:26-153]().

* **Implementation & Data Flow**: On first launch, it prompts the user regarding risk mitigation, executes `openclaw onboard --auth-choice ollama`, and configures base URLs using `envconfig.Host()` [cmd/launch/openclaw.go:30-92]().
* **Gateway Management**: `ensureGatewayReady()` checks port status (default port `18789`), restarts daemon instances via `openclaw daemon restart` to pick up configuration changes, or spawns a background gateway process (`openclaw gateway run --force`) before launching the terminal UI (`openclaw tui`) [cmd/launch/openclaw.go:139-213]().

*Sources: cmd/launch/openclaw.go:26-213*

### 2.4 Codex CLI
`Codex` implements `Runner` and `RestorableIntegration` to manage OpenAI Codex CLI sessions [cmd/launch/codex.go:20-29]().

* **Implementation & Data Flow**: `Run()` verifies version compatibility, ensures a local profile configuration exists under `~/.codex/ollama-launch.config.toml`, builds a model catalog JSON file containing tool-capable Ollama models, and executes `codex` with the `--profile ollama-launch` argument [cmd/launch/codex.go:38-82]().
* **Restoration**: `Restore()` removes the managed profile configuration and cleans up unused model catalog files, supporting rollback via `ollama launch codex --restore` [cmd/launch/codex.go:84-148]().

*Sources: cmd/launch/codex.go:20-148*

### 2.5 Hermes Agent and Hermes Desktop
`Hermes` and `HermesDesktop` integrate the Nous Research Hermes agent [cmd/launch/hermes.go:69-71, 89-93]().

* **Implementation & Data Flow**: Hermes reads its primary model and provider definitions from configuration files. `Configure()` rewrites YAML configurations, mapping the `ollama-launch` provider to `http://127.0.0.1:11434/v1` with a placeholder API key (`ollama`), and injects toolsets [cmd/launch/hermes_test.go:132-195]().
* **Interactive Setup**: Users can run `ollama launch hermes` to automatically verify dependencies, prompt for installation, and initiate the agent gateway [cmd/launch/hermes.go:73-87]().

*Sources: cmd/launch/hermes.go:69-152, cmd/launch/hermes_test.go:132-195*

### 2.6 Additional CLI Tools (Pi, Kimi, Droid, Cline, DeepSeek Harness, Goose)
Ollama provides launcher modules for several other terminal agents:
* **Pi / Kimi / Droid**: Configure environment overrides and direct API base URL redirection to Ollama's OpenAI compatibility endpoints (`/v1`).
* **Cline / DeepSeek Harness / Goose**: Inject configuration files into agent directories establishing local model parameters and endpoint routing.

*Sources: cmd/launch/pi.go, cmd/launch/kimi.go, cmd/launch/droid.go, cmd/launch/cline.go, cmd/launch/deepseek_harness.go*

---

## 3. Desktop and IDE Integrations

### 3.1 Codex and ChatGPT Desktop App
`Codex` (and related desktop integrations) integrate Ollama models into desktop applications using model catalog injection and profile redirection [cmd/launch/codex.go:20-82]().

* **Implementation & Data Flow**: 
  1. Reads native configuration files [cmd/launch/codex.go:84-88]().
  2. Generates a combined model catalog merging Ollama models with native entries [cmd/launch/codex_test.go:70-103]().
  3. Writes routing profiles processed by the launcher to route model invocations back to local Ollama endpoints [cmd/launch/codex.go:178-189]().

Title: Natural Language Space to Code Entity Space Routing for Codex
```mermaid
graph TD
    User["NaturalLanguagePrompt"] -->|CodexDesktop| App["Codex / ChatGPT Desktop App"]
    App -->|HTTPS Request| Config["launch.Codex Config File"]
    Config -->|Base URL Routing| OllamaServer["api.Client /v1"]
    OllamaServer -->|Inference Execution| Runner["llm.LlamaServer"]

    subgraph "Code Entity Space"
        Config
        OllamaServer
        Runner
    end

    Sources: cmd/launch/codex.go:38-82, api/client.go:1-50
```
*Sources: cmd/launch/codex.go:38-82, api/client.go:1-50*

### 3.2 Claude Desktop
Claude Desktop routing is managed by normalizing incoming desktop traffic through `internal/proxy`, translating Anthropic message formats and tool calls into Ollama native schema or OpenAI compatibility layers.

*Sources: internal/proxy/*

### 3.3 VS Code and JetBrains Extensions
The VS Code and JetBrains extensions discover local models via `http://127.0.0.1:11434` and inject them into IDE language model APIs [docs/integrations/vscode.mdx:1-25]().

* **Context Length Handling**: Because extensions may report maximum model context limits even when Ollama allocates smaller run-time windows, users configure memory bounds via Ollama settings [docs/integrations/vscode.mdx:43-48](). Troubleshooting commands query health endpoints directly [docs/integrations/vscode.mdx:51-58]().

*Sources: docs/integrations/vscode.mdx:1-58*

---

## Summary of Integration Parameters

| Integration | Configuration File / Env Var | Default Endpoint | Key Target Struct |
| :--- | :--- | :--- | :--- |
| **Claude Code** | `ANTHROPIC_BASE_URL` | `http://127.0.0.1:11434` | `launch.Claude` [cmd/launch/claude.go:16]() |
| **OpenCode** | `OPENCODE_CONFIG_CONTENT` | `http://127.0.0.1:11434/v1` | `launch.OpenCode` [cmd/launch/opencode.go:30]() |
| **OpenClaw** | `~/.openclaw/openclaw.json` | `http://127.0.0.1:11434` | `launch.Openclaw` [cmd/launch/openclaw.go:26]() |
| **Codex CLI** | `~/.codex/config.toml` | `http://127.0.0.1:11434/v1` | `launch.Codex` [cmd/launch/codex.go:21]() |
| **Hermes Agent** | `~/.hermes/config.yaml` | `http://127.0.0.1:11434/v1` | `launch.Hermes` [cmd/launch/hermes.go:69]() |
| **VS Code** | Extension Settings | `http://127.0.0.1:11434` | VS Code Language Model API |

*Sources: cmd/launch/claude.go:16, cmd/launch/opencode.go:30, cmd/launch/openclaw.go:26, cmd/launch/codex.go:21, cmd/launch/hermes.go:69, docs/integrations/vscode.mdx:20-25*

---

