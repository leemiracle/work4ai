<!-- source: DeepWiki mcp.deepwiki.com · repo mindfold-ai/Trellis · page 4 Platform Integration Layer · fetched 2026-11-13 -->

# Platform Integration Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/trellis-start/SKILL.md](.agents/skills/trellis-start/SKILL.md)
- [.claude/hooks/inject-subagent-context.py](.claude/hooks/inject-subagent-context.py)
- [.claude/settings.json](.claude/settings.json)
- [.codex/hooks.json](.codex/hooks.json)
- [.codex/hooks/inject-subagent-context.py](.codex/hooks/inject-subagent-context.py)
- [.cursor/hooks.json](.cursor/hooks.json)
- [.cursor/hooks/inject-subagent-context.py](.cursor/hooks/inject-subagent-context.py)
- [.trellis/scripts/common/task_context.py](.trellis/scripts/common/task_context.py)
- [.trellis/scripts/common/task_store.py](.trellis/scripts/common/task_store.py)
- [.trellis/scripts/task.py](.trellis/scripts/task.py)
- [.trellis/spec/cli/backend/platform-integration.md](.trellis/spec/cli/backend/platform-integration.md)
- [packages/cli/src/templates/claude/hooks/statusline.py](packages/cli/src/templates/claude/hooks/statusline.py)
- [packages/cli/src/templates/claude/settings.json](packages/cli/src/templates/claude/settings.json)
- [packages/cli/src/templates/codex/hooks.json](packages/cli/src/templates/codex/hooks.json)
- [packages/cli/src/templates/copilot/hooks.json](packages/cli/src/templates/copilot/hooks.json)
- [packages/cli/src/templates/cursor/hooks.json](packages/cli/src/templates/cursor/hooks.json)
- [packages/cli/src/templates/droid/settings.json](packages/cli/src/templates/droid/settings.json)
- [packages/cli/src/templates/gemini/settings.json](packages/cli/src/templates/gemini/settings.json)
- [packages/cli/src/templates/shared-hooks/inject-subagent-context.py](packages/cli/src/templates/shared-hooks/inject-subagent-context.py)
- [packages/cli/src/templates/trellis/scripts/common/task_context.py](packages/cli/src/templates/trellis/scripts/common/task_context.py)
- [packages/cli/src/templates/trellis/scripts/common/task_store.py](packages/cli/src/templates/trellis/scripts/common/task_store.py)
- [packages/cli/src/templates/trellis/scripts/task.py](packages/cli/src/templates/trellis/scripts/task.py)
- [packages/cli/test/regression.test.ts](packages/cli/test/regression.test.ts)
- [packages/cli/test/scripts/context-injection-limits.integration.test.ts](packages/cli/test/scripts/context-injection-limits.integration.test.ts)
- [packages/cli/test/templates/copilot.test.ts](packages/cli/test/templates/copilot.test.ts)
- [packages/cli/test/templates/hook-timeouts.test.ts](packages/cli/test/templates/hook-timeouts.test.ts)

</details>



The Platform Integration Layer serves as the bridge connecting Trellis's core task and workflow engines to over 20 distinct AI coding platforms [.trellis/spec/cli/backend/platform-integration.md:3-3]. By abstracting platform-specific hook lifecycles, command and agent layouts, and adapter interfaces into a unified framework [.trellis/spec/cli/backend/platform-integration.md:9-16], Trellis ensures consistent behavior whether operating inside Claude Code, Cursor, OpenCode, or other AI hosts.

Sources: [._trellis/spec/cli/backend/platform-integration.md:3-16]()

---

## 4.1 Claude Code Integration

Claude Code is integrated via a dedicated configuration structure under `.claude/` [.claude/settings.json:1-74] that defines hook lifecycles and agent definitions. Trellis deploys Python-based hook scripts like `session-start.py` and `inject-subagent-context.py` into `.claude/hooks/` [.claude/hooks/inject-subagent-context.py:1-22], managing context injection, status lines, and sub-agent task coordination.

For detailed specifications on the `.claude/` directory structure, settings, hooks, agent definitions, and slash commands, see [Claude Code Integration](#4.1).

### Claude Code Natural Language to Code Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Intent: Initialize Claude Code session"]
        NL2["Intent: Run sub-agent context injection"]
    end

    subgraph "Code Entity Space"
        CE1["".claude/hooks/session-start.py""]
        CE2["".claude/hooks/inject-subagent-context.py""]
        CE3["".claude/settings.json""]
    end

    NL1 -->|triggers hook| CE1
    NL1 -->|configured by| CE3
    NL2 -->|triggers hook| CE2
```

Sources: [.claude/settings.json:1-73](), [.claude/hooks/inject-subagent-context.py:1-22]()

---

## 4.2 OpenCode, Pi, OMP, and Other Platforms

Beyond Python hook hosts, Trellis supports JavaScript plugin systems (OpenCode), TypeScript extensions and prompts (Pi and Oh My Pi), YAML agent and config definitions (Codex), and a wide variety of skill-based platforms (such as Kiro, Qoder, Gemini, Copilot, CodeBuddy, Trae, Kimi, Droid, ZCode) [.trellis/spec/cli/backend/platform-integration.md:3-15]. Shared skills are managed centrally through the `.agents/` directory [.trellis/spec/cli/backend/platform-integration.md:16].

For complete details on plugin architectures, TypeScript extensions, Codex configurations, and the shared skills repository, see [OpenCode, Pi, OMP, and Other Platforms](#4.2).

### Multi-Platform Skill Routing

```mermaid
graph TD
    subgraph "Natural Language Space"
        NLS["Intent: Execute shared skill or extension"]
    end

    subgraph "Code Entity Space"
        CE_OPENC["".opencode/ plugin system""]
        CE_PI["".pi/ extensions""]
        CE_CODEX["".codex/config.toml""]
        CE_AGENTS["".agents/skills/""]
    end

    NLS --> CE_AGENTS
    CE_AGENTS --> CE_OPENC
    CE_AGENTS --> CE_PI
    CE_AGENTS --> CE_CODEX
```

Sources: [.trellis/spec/cli/backend/platform-integration.md:3-16]()

---

## 4.3 CLIAdapter and Platform Detection

The Python `CLIAdapter` class (`.trellis/scripts/common/cli_adapter.py`) acts as the normalization layer between Trellis commands and disparate host environments [.trellis/scripts/common/cli_adapter.py:67-202]. It provides critical functions such as `get_cli_adapter()`, `detect_platform()`, and `build_run_command()` to translate abstract operations into platform-specific file lookups and shell commands [.trellis/scripts/common/cli_adapter.py:67-202].

For an in-depth review of platform detection logic, shell session context handling, and normalization strategies, see [CLIAdapter and Platform Detection](#4.3).

### CLIAdapter Entity Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        CMD["Intent: Execute Trellis CLI Workflow"]
    end

    subgraph "Code Entity Space"
        CA["CLIAdapter (.trellis/scripts/common/cli_adapter.py)"]
        DP["detect_platform()"]
        BRC["build_run_command()"]
        GCA["get_cli_adapter()"]
    end

    CMD --> GCA
    GCA --> CA
    CA --> DP
    CA --> BRC
```

Sources: [.trellis/scripts/common/cli_adapter.py:67-202](), [packages/cli/src/templates/trellis/scripts/common/cli_adapter.py:67-202]()

---

## Child Pages Reference

- **[Claude Code Integration](#4.1)** — Detailed hook configuration, script mechanics, and slash commands.
- **[OpenCode, Pi, OMP, and Other Platforms](#4.2)** — Plugin systems, extensions, and shared `.agents/` layer.
- **[CLIAdapter and Platform Detection](#4.3)** — Deep dive into platform normalization and command builders.

---

