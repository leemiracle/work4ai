<!-- source: DeepWiki mcp.deepwiki.com · repo trycua/cua · page 14 Integrating with Model Providers and Agent Harnesses · fetched 2026-11-19 -->

# Integrating with Model Providers and Agent Harnesses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/releases/components.json](.github/releases/components.json)
- [.github/workflows/clawhub-cua-driver.yml](.github/workflows/clawhub-cua-driver.yml)
- [libs/cua-driver/README.md](libs/cua-driver/README.md)
- [libs/cua-driver/rust/Skills/cua-driver/LINUX.md](libs/cua-driver/rust/Skills/cua-driver/LINUX.md)
- [libs/cua-driver/rust/Skills/cua-driver/README.md](libs/cua-driver/rust/Skills/cua-driver/README.md)
- [libs/cua-driver/rust/Skills/cua-driver/WINDOWS.md](libs/cua-driver/rust/Skills/cua-driver/WINDOWS.md)
- [libs/cua-driver/rust/crates/cua-driver/src/skills.rs](libs/cua-driver/rust/crates/cua-driver/src/skills.rs)
- [libs/cua-driver/rust/crates/platform-linux/protocol/keystate.xml](libs/cua-driver/rust/crates/platform-linux/protocol/keystate.xml)
- [libs/cua-driver/rust/crates/platform-linux/src/wayland/hyprland_input.rs](libs/cua-driver/rust/crates/platform-linux/src/wayland/hyprland_input.rs)
- [libs/cua-driver/rust/crates/platform-linux/src/wayland/kwin_helper.rs](libs/cua-driver/rust/crates/platform-linux/src/wayland/kwin_helper.rs)
- [libs/cua-driver/rust/crates/platform-linux/src/wayland/kwin_keystate.rs](libs/cua-driver/rust/crates/platform-linux/src/wayland/kwin_keystate.rs)
- [libs/cua-driver/rust/crates/platform-linux/src/wayland/libei.rs](libs/cua-driver/rust/crates/platform-linux/src/wayland/libei.rs)
- [libs/cua-driver/rust/crates/platform-linux/src/wayland/niri/keyboard.rs](libs/cua-driver/rust/crates/platform-linux/src/wayland/niri/keyboard.rs)
- [libs/cua-driver/rust/crates/platform-linux/src/wayland/text_keys.rs](libs/cua-driver/rust/crates/platform-linux/src/wayland/text_keys.rs)
- [libs/cua-driver/rust/crates/platform-linux/src/x11/mod.rs](libs/cua-driver/rust/crates/platform-linux/src/x11/mod.rs)
- [libs/cua/crates/cua-agent-setup/src/skills.rs](libs/cua/crates/cua-agent-setup/src/skills.rs)
- [libs/cua/skills/cua-driver/SKILL.md](libs/cua/skills/cua-driver/SKILL.md)

</details>



Cua is designed to be model-agnostic, acting as the bridge between high-level reasoning and low-level operating system control. This section covers how to connect **cua-driver** and **Cua sandboxes** to various model providers and agent harnesses.

The integration architecture follows a clear separation of concerns:
```text
Model -> Agent Harness -> Cua Driver -> Operating System
```
Sources: [libs/cua-driver/README.md:3-6]()

## High-Level Integration Model

Cua integrates with external systems primarily through the **Model Context Protocol (MCP)**. This allows any MCP-capable agent harness (like Claude Code, Codex, or Cursor) to discover and invoke Cua's computer-use tools.

### The MCP Bridge
The `cua-driver mcp` command starts a server that exposes Cua's capabilities as tools. This server handles the translation between MCP tool calls and native OS actions like clicking, typing, and screen capture.
Sources: [libs/cua-driver/README.md:3-6]()

### Permission Modes
When connecting an agent, you must select an appropriate permission mode:
*   **Standard Mode:** Default mode for normal automation, which is promptless.
*   **Bounded Mode:** Restricted mode where the agent can only interact with tools and resources defined in a reviewed manifest.
*   **Unrestricted Mode:** Requires explicit risk acceptance via `--dangerously-bypass-approvals`.

The permission mode belongs to the process that owns the runtime and is fixed at launch via `cua-driver serve` or environment variables (`CUA_DRIVER_PERMISSION_MODE`, `CUA_DRIVER_CAPABILITY_MANIFEST_FILE`, `CUA_DRIVER_CAPABILITY_MANIFEST_APPROVED`) for `cua-driver mcp` and embedding hosts.
Sources: [libs/cua-driver/README.md:76-84]()

For details on selecting and configuring these modes, see [Connecting Agents via MCP](#14.1).

### System Component Mapping: Natural Language to Code Entity Space (Runtime Dispatch)

The following diagram illustrates how natural language prompts from a user translate into structured tool executions across the driver codebase.

**Diagram: Request Flow from Natural Language to Code Entities**
```mermaid
graph TD
    User["UserPrompt(\"Open App\")"] -- "Natural Language" --> AgentHarness["AgentHarness(ClaudeCode/Codex)"]
    AgentHarness -- "MCP Tool Call" --> McpServer["cua_driver::mcp"]
    
    subgraph "CodeEntitySpace"
        McpServer -- "Dispatches" --> ToolRegistry["ToolRegistry::dispatch"]
        ToolRegistry -- "Invokes" --> ClickFn["click() / Action::Click"]
        ToolRegistry -- "Invokes" --> TypeFn["type_text() / Action::TextKey"]
        ToolRegistry -- "Invokes" --> SnapFn["get_window_state()"]
    end
    
    SnapFn -- "Platform API" --> NativeOS["x11::list_windows / win32::UIA / mac::AX"]
```
Sources: [libs/cua-driver/rust/crates/cua-driver/src/skills.rs:47-72](), [libs/cua-driver/README.md:3-6]()

## Supported Providers and Harnesses

Cua supports a wide range of model providers and agent harnesses. Agent skill packs detect environments across multiple client directories as implemented in `skills.rs`:

*   **Claude Code:** `~/.claude/skills/`
*   **Codex & Cursor:** `~/.agents/skills/`
*   **Pi:** `~/.agents/skills/` and `~/.pi/agent/skills/`
*   **Prime Agent:** `~/.prime/agent/skills/`
*   **OpenClaw:** `~/.openclaw/skills/`
*   **OpenCode:** `~/.config/opencode/skills/` (macOS/Linux) or `%APPDATA%\opencode\skills\` (Windows)
*   **Antigravity IDE & CLI:** `~/.gemini/config/skills/`, `~/.gemini/antigravity/skills/`, and `~/.gemini/antigravity-cli/skills/`
*   **Hermes:** `$HERMES_HOME/skills/` or `~/.hermes/skills/`

Sources: [libs/cua-driver/rust/crates/cua-driver/src/skills.rs:47-72]()

For detailed configuration steps for each provider and harness, see [Provider-Specific Integration Guides](#14.2).

### System Component Mapping: Skill Provisioning and Agent Registration

The following diagram maps user intent and CLI verbs to the code functions responsible for agent skill pack symlinking and prompt hydration.

**Diagram: Skill Provisioning Space to Code Entities**
```mermaid
graph LR
    UserIntent["UserPrompt(\"Connect Agent\")"] -- "CLI Command" --> SkillsCommand["cua_driver::skills::install"]
    
    subgraph "CodeEntitySpace"
        SkillsCommand -- "Resolves Paths" --> LocalDir["skills::local_skill_dir()"]
        LocalDir -- "Symlinks" --> AgentDirs["DetectedAgentDirs(~/.claude/skills, ~/.agents/skills)"]
        AgentDirs -- "Loads" --> SkillMarkdown["SKILL.md / WORKFLOW.md / RUNTIME.md"]
    end
    
    SkillMarkdown -- "Instructs LLM" --> ModelBehavior["ModelProvider(Claude/OpenAI/Gemini)"]
```
Sources: [libs/cua-driver/rust/crates/cua-driver/src/skills.rs:47-72](), [libs/cua-driver/README.md:3-6]()

## Architecture: Daemon-Proxy Pattern

Cua uses a daemon-proxy pattern to manage permissions and session identity across different platforms.

**Diagram: Daemon-Proxy Relationship**
```mermaid
graph LR
    subgraph "ClientProcess"
        Harness["AgentHarness"] -- "stdio" --> Proxy["cua_driver::mcp"]
    end

    subgraph "PrivilegedProcess"
        Proxy -- "UnixSocket / NamedPipe" --> Daemon["cua_driver::serve"]
        Daemon -- "TCC/UIPI Authority" --> Desktop["InteractiveDesktop"]
    end
```
Sources: [libs/cua-driver/README.md:3-6]()

## Child Pages

*   [Connecting Agents via MCP](#14.1) — Detailed guide on generating MCP configurations, choosing permission modes (Standard vs. Bounded), capability manifests, skills packs, and the no-foreground contract.
*   [Provider-Specific Integration Guides](#14.2) — Step-by-step setup for Claude, Codex, Gemini, Grok, Qwen, Kimi, and local runtime harness configurations.

Sources: [libs/cua-driver/rust/crates/cua-driver/src/skills.rs:47-72]()

---

