<!-- source: DeepWiki mcp.deepwiki.com · repo strands-agents/harness-sdk · page 11 Strands CLI (Terminal Agent) · fetched 2026-11-13 -->

# Strands CLI (Terminal Agent)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/harness-cli-integration-test.yml](.github/workflows/harness-cli-integration-test.yml)
- [.github/workflows/harness-cli-security-audit.yml](.github/workflows/harness-cli-security-audit.yml)
- [.github/workflows/harness-cli-test-lint.yml](.github/workflows/harness-cli-test-lint.yml)
- [.github/workflows/harness-cli-test-package-pack.yml](.github/workflows/harness-cli-test-package-pack.yml)
- [.github/workflows/python-check-markdown-links.yml](.github/workflows/python-check-markdown-links.yml)
- [.github/workflows/python-pr-and-push.yml](.github/workflows/python-pr-and-push.yml)
- [.github/workflows/release-harness-cli.yml](.github/workflows/release-harness-cli.yml)
- [harness-py/README.md](harness-py/README.md)
- [harness-py/src/strands_harness/defaults.py](harness-py/src/strands_harness/defaults.py)
- [harness-py/tests/test_config.py](harness-py/tests/test_config.py)
- [harness-py/tests/test_models.py](harness-py/tests/test_models.py)
- [harness-ts/README.md](harness-ts/README.md)
- [harness-ts/src/defaults.ts](harness-ts/src/defaults.ts)
- [harness-ts/test/config.test.ts](harness-ts/test/config.test.ts)
- [harness-ts/test/models.test.ts](harness-ts/test/models.test.ts)
- [site/src/config/navigation.yml](site/src/config/navigation.yml)
- [site/src/content/docs/user-guide/harness/versioning.mdx](site/src/content/docs/user-guide/harness/versioning.mdx)
- [strands-cli/README.md](strands-cli/README.md)
- [strands-cli/package-lock.json](strands-cli/package-lock.json)
- [strands-cli/package.json](strands-cli/package.json)
- [strands-cli/scripts/copy-python-runtime.js](strands-cli/scripts/copy-python-runtime.js)
- [strands-cli/src/tui/project/export.ts](strands-cli/src/tui/project/export.ts)
- [strands-cli/test/ink-text-cache.test.ts](strands-cli/test/ink-text-cache.test.ts)
- [strands-cli/test/tui-agent-configuration.test.ts](strands-cli/test/tui-agent-configuration.test.ts)
- [strands-cli/test/tui-agent-project.test.ts](strands-cli/test/tui-agent-project.test.ts)
- [team/COMPATIBILITY.md](team/COMPATIBILITY.md)
- [team/FEATURE_LIFECYCLE.md](team/FEATURE_LIFECYCLE.md)
- [team/README.md](team/README.md)

</details>



## Purpose and Scope

The `strands-cli` package (`@strands-agents/cli`) provides a command-line interface and interactive terminal user interface (TUI) for the Strands harness (`@strands-agents/harness`). It enables users to run conversational AI agents directly from the terminal without writing code, offering multiple execution modes ranging from full-screen Ink-based TUI chats to one-shot scripting and Agent Client Protocol (ACP) server hosting.

For details on the underlying React component tree and rendering optimizations, see [TUI Architecture & Views](#11.2). For details on setup wizards, provider package resolution, and project exports, see [CLI Setup, Providers & Projects](#11.3).

Sources: `strands-cli/package.json:1-51`(), `strands-cli/README.md:33-46`()

---

## Modes of Operation

The CLI automatically detects the appropriate execution mode based on command-line flags, standard input/output streams, and terminal capabilities. 

| Mode | Selected when | Behavior |
| --- | --- | --- |
| **Ink** | `stdin` and `stdout` are interactive terminals | Full-screen interactive UI with panels, slash commands, mouse support, and streaming updates |
| **Plain** | `stdin` is a terminal, but `stdout` is redirected | Readline chat with unstyled output; initial request answered before prompting |
| **Print** | `--print` flag is set, or `stdin` is piped | One-shot request execution, then immediate exit |
| **ACP server** | `--acp-server` flag is set | Serves the agent over newline-delimited Agent Client Protocol on `stdin`/`stdout` |

```mermaid
graph TD
    User["User Terminal Input"] --> CLI["bin/strands.js"]
    CLI --> Detect{"Stream & Flag Detection"}
    
    Detect -->|Interactive TTY| Ink["Ink TUI Interface"]
    Detect -->|Redirected Stdout| Plain["Plain Readline Chat"]
    Detect -->|--print or Piped Stdin| Print["One-Shot Print Mode"]
    Detect -->|--acp-server| ACP["ACP Server Mode"]

    style Ink fill:none,stroke:#000,stroke-width:2px
    style Plain fill:none,stroke:#000,stroke-width:2px
    style Print fill:none,stroke:#000,stroke-width:2px
    style ACP fill:none,stroke:#000,stroke-width:2px
```

*Figure 1: Natural Language Space to Code Entity Space mapping execution modes to CLI runtime entrypoints.*

Sources: `strands-cli/package.json:6-8`(), `strands-cli/README.md:110-128`()

---

## Architecture & Core Components

The CLI package architecture bridges user intent in natural language with the underlying harness SDK components (`@strands-agents/harness`). Key subsystems include:

* **Entrypoint & Binary**: The CLI binary is registered via `bin/strands.js`, initializing the Commander CLI parser and routing execution modes [strands-cli/package.json:6-8]().
* **Configuration Store (`CliConfigStore`)**: Manages user profiles, model preferences, and environment configurations without writing raw API keys to disk [strands-cli/test/tui-agent-project.test.ts:18]().
* **Project Export/Import (`writeAgentProject`)**: Packages agent configurations into exportable zip archives or workspace files for Python and TypeScript runtimes [strands-cli/test/tui-agent-project.test.ts:16-17]().

```mermaid
graph TD
    CLI_Bin["bin/strands.js"] --> ConfigStore["CliConfigStore"]
    ConfigStore --> Harness["@strands-agents/harness"]
    Harness --> Agent["strands.Agent"]
    
    CLI_Bin --> Export["writeAgentProject"]
    Export --> Zip["Agent Project Zip"]

    style CLI_Bin fill:none,stroke:#000,stroke-width:2px
    style ConfigStore fill:none,stroke:#000,stroke-width:2px
    style Harness fill:none,stroke:#000,stroke-width:2px
    style Export fill:none,stroke:#000,stroke-width:2px
```

*Figure 2: Mapping CLI commands and configuration stores to the underlying harness agent runtime.*

Sources: `strands-cli/package.json:6-8`(), `strands-cli/test/tui-agent-project.test.ts:16-18`()

---

## Child Pages

- [TUI Architecture & Views](#11.2) — Ink React component tree: app/chat-root/transcript, panels (model, sessions, settings, agents), command palette, themes, prompt editor, and rendering/caching optimizations.
- [CLI Setup, Providers & Projects](#11.3) — Setup wizard and provider package resolution, model/provider configuration, project export, session storage, permissions, workspace, skills, voice and ACP integration in the CLI.

Sources: `strands-cli/README.md:33-139`()

---

