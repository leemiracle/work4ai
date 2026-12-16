<!-- source: DeepWiki mcp.deepwiki.com · repo MoonshotAI/kimi-cli · page 10 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/en/release-notes/changelog.md](docs/en/release-notes/changelog.md)
- [docs/zh/release-notes/changelog.md](docs/zh/release-notes/changelog.md)

</details>



This page provides a high-level overview of the advanced capabilities and integrations in `kimi-cli` that extend beyond basic conversational prompting and standard agent execution. Each topic summarized here is documented in depth in its respective child page. This section serves as a navigational hub and maps user-facing features to their underlying code entities.

For basic shell usage, see [Interactive Shell Basics](#2.2). For configuration options that govern these advanced subsystems, see [Configuration](#9).

---

## Feature Summary

| Feature | Entry Point | Key Code Entities | Child Page |
|---|---|---|---|
| **Thinking Mode** | `--thinking` flag, `/model` | `ModelCapability.thinking`, `LLMProvider.reasoning_key` | [Thinking Mode](#10.1) |
| **Media Input** | `Ctrl-V` paste, `ReadMediaFile` | `ImagePart`, `VideoURLPart`, `ContentPart` | [Image and Video Input](#10.2) |
| **Zsh Integration** | `zsh-kimi-cli` plugin | `Ctrl-X` widget, `KimiSoul` | [Zsh Integration](#10.3) |
| **Introspection** | `kimi vis`, `kimi info` | `wire.jsonl`, `kimi_cli.utils.logging` | [Debugging and Introspection](#10.4) |
| **Workspace Expansion**| `/add-dir`, `--add-dir` | `Config.extra_skill_dirs`, `KaosPath` | [Additional Directories](#10.5) |
| **Programmatic Usage** | `examples/` directory | `KimiSoul` subclasses, `kosong` | [Examples and Programmatic Usage](#10.6) |
| **Auto-Update** | `/update`, `/upgrade` | `ui/shell/update.py`, `CHANGELOG.md` | [Auto-Update and Migration Nudges](#10.7) |

Sources: [CHANGELOG.md:14-22](), [CHANGELOG.md:86-88]()

---

## Feature-to-Code Entity Maps

The following diagrams bridge the gap between user-facing natural language intents and the internal system code entities.

### Advanced Input & Workspace Mapping

```mermaid
graph TD
  subgraph "Natural Language Space"
    user_add[""Add custom skill directory""]
    user_paste[""Look at this screenshot""]
  end

  subgraph "Code Entity Space"
    cfg_extra[""Config.extra_skill_dirs""]
    skill_disc[""SkillDiscovery""]
    
    paste_handler[""CustomPromptSession.key_bindings""]
    content_part[""ContentPart""]
    img_part[""ImageURLPart""]
    vid_part[""VideoURLPart""]
    kaos_path[""KaosPath""]
  end

  user_add --> cfg_extra
  cfg_extra --> skill_disc
  skill_disc --> kaos_path
  
  user_paste --> paste_handler
  paste_handler --> content_part
  content_part --> img_part
  content_part --> vid_part
```

Sources: [CHANGELOG.md:67-68](), [CHANGELOG.md:82-84]()

### Reasoning & Introspection Mapping

```mermaid
graph LR
  subgraph "Natural Language Space"
    user_think[""Show me your thoughts""]
    user_debug[""Check background tasks""]
    user_upgrade[""Upgrade Kimi CLI""]
  end

  subgraph "Code Entity Space"
    think_flag[""kimi --thinking""]
    cap_think[""ModelCapability.thinking""]
    reason_key[""LLMProvider.reasoning_key""]
    
    vis_cmd[""kimi vis""]
    bg_badge[""⚙ agent: N badge""]
    bg_task[""BgTaskCounts""]

    upgrade_cmd[""/upgrade command""]
    update_gate[""ui/shell/update.py""]
    changelog_md[""CHANGELOG.md""]
  end

  user_think --> think_flag
  think_flag --> cap_think
  cap_think --> reason_key
  
  user_debug --> vis_cmd
  user_debug --> bg_badge
  bg_badge --> bg_task

  user_upgrade --> upgrade_cmd
  upgrade_cmd --> update_gate
  update_gate --> changelog_md
```

Sources: [CHANGELOG.md:19-20](), [CHANGELOG.md:74-74](), [CHANGELOG.md:86-87]()

---

## 10.1 Thinking Mode

Thinking mode instructs reasoning models to expose their internal step-by-step reasoning process before outputting final responses. This feature is integrated via the `kosong` provider abstraction layer and governed by capability flags.

- **Preserved Thinking**: History persistence ensures that reasoning blocks (`reasoning_content`) are correctly retained across conversation turns without triggering backend validation errors.
- **Adaptive Budgeting**: The system dynamically scales token completion budgets relative to the model's remaining context window limits.

For details, see [Thinking Mode](#10.1).

Sources: [CHANGELOG.md:11-15]()

---

## 10.2 Image and Video Input

Multimodal capabilities allow users to pass visual media directly to the underlying model using unified content parts.

- **Content Parts**: Structured payload abstractions (`ImageURLPart`, `VideoURLPart`) serialize media inputs for LLM requests.
- **Clipboard Integration**: Interactive shells support direct media pasting, with automatic fallbacks for headless environments.

For details, see [Image and Video Input](#10.2).

Sources: [CHANGELOG.md:67-68]()

---

## 10.3 Zsh Integration

The `zsh-kimi-cli` plugin bridges standard terminal workflows directly with the agent loop.

- **Mode Switching**: Provides keybindings such as `Ctrl-X` to quickly toggle between regular shell execution and agent assistance.
- **Status Monitoring**: Renders dedicated process badges in the prompt status bar for background tasks and active subagents.

For details, see [Zsh Integration](#10.3).

Sources: [CHANGELOG.md:74-74]()

---

## 10.4 Debugging and Introspection

`kimi-cli` provides robust observability tools for deep runtime diagnostics.

- **Visualization Dashboard**: `kimi vis` offers an inspection interface to trace step execution and event streams (`wire.jsonl`).
- **Step Retries**: Wire protocol events (`StepRetry`) provide granular insights when an LLM interaction encounters transient failure conditions.

For details, see [Debugging and Introspection](#10.4).

Sources: [CHANGELOG.md:53-54]()

---

## 10.5 Additional Directories

Workspace scopes can be programmatically expanded beyond the immediate working directory.

- **Skill Discovery**: Automatic indexing scans project-level, user-level, and extra paths, handling scope priority conflicts (`Project > User > Extra > Built-in`).
- **Path Resolution**: Filesystem tools accept cross-platform path notations for unified execution.

For details, see [Additional Directories](#10.5).

Sources: [CHANGELOG.md:52-52](), [CHANGELOG.md:82-82]()

---

## 10.6 Examples and Programmatic Usage

The codebase supplies reference scripts under `examples/` demonstrating programmatic invocation of agent internals.

- **Custom Souls**: Demonstrates subclassing `KimiSoul` and building customized event handling loops.
- **SDK Integration**: Utilizes the thin `kimi-sdk` wrapper around `kosong` for bespoke applications.

For details, see [Examples and Programmatic Usage](#10.6).

Sources: [CHANGELOG.md:1-10]()

---

## 10.7 Auto-Update and Migration Nudges

Internal routines manage software lifecycle updates and user migration paths.

- **`/upgrade` Command**: Triggers automated migration of settings and session stores to newer distributions.
- **Changelog Parsing**: Integrated changelog readers extract release notes dynamically for user-facing upgrade nudges.

For details, see [Auto-Update and Migration Nudges](#10.7).

Sources: [CHANGELOG.md:1-10](), [CHANGELOG.md:19-19]()

---

