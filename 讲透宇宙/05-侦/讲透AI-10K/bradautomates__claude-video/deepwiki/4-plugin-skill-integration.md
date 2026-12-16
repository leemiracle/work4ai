<!-- source: DeepWiki mcp.deepwiki.com · repo bradautomates/claude-video · page 4 Plugin & Skill Integration · fetched 2026-11-19 -->

# Plugin & Skill Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [skills/watch/SKILL.md](skills/watch/SKILL.md)

</details>



The `claude-video` repository is designed as a multi-surface integration that allows Claude to "see" and "hear" video content across different environments. By utilizing a unified core of Python scripts, the repository exposes the `/watch` command through four distinct integration layers: a **Claude Code plugin**, a **claude.ai skill**, **Codex**, and the **Agent Skills ecosystem**.

This architecture ensures that the core logic for video downloading, frame extraction, and transcription remains consistent, while the manifest files and entry points adapt to the specific requirements of each platform.

## Integration Architecture

The following diagram illustrates how the various integration surfaces interface with the core logic and how the LLM interacts with the resulting data.

### Surface-to-Code Mapping
```mermaid
graph TD
    subgraph "Natural Language Space (LLM)"
        LLM["Claude (LLM)"]
        USR["User Prompt: /watch <url>"]
    end

    subgraph "Integration Surfaces"
        CC["Claude Code Plugin"]
        CAS["claude.ai Skill"]
        CP["Codex / Agent Skills"]
    end

    subgraph "Entry Points & Manifests"
        M1[".claude-plugin/plugin.json"]
        M2["SKILL.md"]
        M3[".codex-plugin/plugin.json"]
        M4[".agents/plugins/marketplace.json"]
    end

    subgraph "Code Entity Space (Core Logic)"
        WP["scripts/watch.py"]
        SP["scripts/setup.py"]
    end

    USR --> CC
    USR --> CAS
    USR --> CP

    CC --> M1
    CAS --> M2
    CP --> M3
    CP --> M4

    M2 -- "Step 0: setup.py --json" --> SP
    M2 -- "Step 2: watch.py" --> WP
    
    WP -- "Outputs Frame Paths" --> LLM
    LLM -- "tool_use: Read" --> LLM
```
**Sources:** [.claude-plugin/plugin.json:1-12](), [SKILL.md:1-11](), [.codex-plugin/plugin.json:1-24](), [SKILL.md:43-47](), [SKILL.md:113-125]().

---

## Supported Surfaces

### Claude Code Plugin
The Claude Code integration allows the `/watch` command to be used directly within the Claude Code CLI. Unlike older implementations, the command is now derived directly from the `SKILL.md` frontmatter (`name: watch` and `user-invocable: true`) rather than a separate command shim.

*   **Manifest:** `.claude-plugin/plugin.json` defines the plugin name, version, and capabilities [[.claude-plugin/plugin.json:1-12]()].
*   **Marketplace:** `.claude-plugin/marketplace.json` provides the listing information for the Claude Code registry.
*   **Command Definition:** The `/watch` command is automatically registered by the harness because of the `user-invocable: true` flag in the skill manifest [[SKILL.md:11-11]()].

For details, see [Claude Code Plugin](#4.1).

### claude.ai Skill (SKILL.md)
The `claude.ai` skill integration is the primary contract for the web-based Claude environment. It uses `SKILL.md` as a runtime instruction set that Claude reads to understand how to execute the video processing pipeline.

*   **Contract:** `SKILL.md` defines the `allowed-tools` (Bash, Read, AskUserQuestion) and the step-by-step execution flow [[SKILL.md:1-15]()].
*   **Path Resolution:** It uses a harness-agnostic `SKILL_DIR` resolution logic (replacing the Claude-Code-specific `CLAUDE_SKILL_DIR`) to find the absolute path of the scripts regardless of where the plugin is installed [[SKILL.md:18-37]()].
*   **Execution Flow:** Claude is instructed to perform a preflight check using `scripts/setup.py` before invoking `scripts/watch.py` [[SKILL.md:39-66]()].

For details, see [claude.ai Skill (SKILL.md contract)](#4.2).

### Codex & Agent Skills Plugin
This repository supports the Codex/generic-skills surface and the Agent Skills marketplace, allowing it to be used in agents that support the `npx skills add` ecosystem.

*   **Codex Manifest:** `.codex-plugin/plugin.json` contains extended metadata, including `capabilities` and `defaultPrompt` examples [[.codex-plugin/plugin.json:25-42]()].
*   **Agent Skills:** The `skills` key in the Codex manifest points the Agent Skills CLI to the self-contained skill folder [[.codex-plugin/plugin.json:24-24]()].
*   **Marketplace:** The `.agents/plugins/marketplace.json` file enables discovery in the agents marketplace [[.agents/plugins/marketplace.json:1-20]()].

For details, see [Codex & Agent Skills Plugin](#4.3).

---

## Cross-Surface Comparison

| Feature | Claude Code | claude.ai Skill | Codex / Agents |
| :--- | :--- | :--- | :--- |
| **Primary Manifest** | `.claude-plugin/plugin.json` | `SKILL.md` | `.codex-plugin/plugin.json` |
| **Invocable Via** | `/watch` | `/watch` | `/watch` |
| **Tooling Requirements** | Bash, Read | Bash, Read, AskUserQuestion | Bash, Read |
| **Path Resolution** | `SKILL_DIR` | `SKILL_DIR` | `SKILL_DIR` |
| **Setup Mechanism** | `scripts/setup.py` | `scripts/setup.py` | `scripts/setup.py` |

### Shared Execution Logic
Regardless of the surface, all integrations eventually converge on the same execution pattern:
1.  **Preflight:** Verify binaries (`ffmpeg`, `yt-dlp`) and API keys via `scripts/setup.py --json` or `--check` [[SKILL.md:43-66]()].
2.  **Orchestration:** Execute `scripts/watch.py` with the user-provided URL or path [[SKILL.md:113-125]()].
3.  **Consumption:** The LLM uses the `Read` tool to ingest the JPEGs generated in the temporary directory as specified in the output report [[SKILL.md:144-145]()].

**Sources:** [SKILL.md:1-150](), [.claude-plugin/plugin.json:1-12](), [.codex-plugin/plugin.json:1-43](), [.agents/plugins/marketplace.json:1-20]().

---

