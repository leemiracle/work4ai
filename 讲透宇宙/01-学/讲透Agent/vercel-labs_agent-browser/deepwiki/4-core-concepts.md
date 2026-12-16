<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/agent-browser · page 4 Core Concepts · fetched 2026-11-13 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skill-data/core/SKILL.md](skill-data/core/SKILL.md)

</details>



This page explains the fundamental concepts that underpin `agent-browser`'s architecture and operation. Understanding these concepts is essential for effective use of the tool, especially when building AI agents that need reliable browser automation.

For details on session types and state persistence, see [Sessions and State](#4.1).
For details on the element reference system, see [Element References (Refs)](#4.2).
For details on accessibility tree extraction and filtering, see [Snapshots](#4.3).
For details on the end-to-end execution pipeline, see [Command Execution Flow](#4.4).
For details on the skill registry and plugin protocol, see [Skills and Plugins](#4.5).

---

## Sessions and State

`agent-browser` provides multiple ways to manage browser state, ranging from ephemeral one-off runs to persistent, encrypted profiles. Each session maintains its own browser instance, cookies, and storage.

### Session Persistence Models

```mermaid
graph TB
    subgraph "Natural Language Space"
        S1["'Log me into GitHub'"]
        S2["'Open a fresh tab'"]
        S3["'Save my progress'"]
    end

    subgraph "Code Entity Space"
        direction LR
        S_NAMED["AGENT_BROWSER_SESSION"]
        S_PERSIST["--profile"]
        S_DEFAULT["Default Session"]
        
        DAEMON["daemon.rs"]
        VAULT["AuthProfile"]
        STATE["state_save / state_load"]
    end

    S1 --> VAULT
    S2 --> S_DEFAULT
    S3 --> S_PERSIST
    S3 --> STATE
    
    S_DEFAULT --> DAEMON
    S_NAMED --> DAEMON
    S_PERSIST --> DAEMON
```
Title: "Session Persistence and State Mapping"

*   **Ephemeral Sessions**: The default mode where state is lost when the browser closes. Ideal for stateless scraping.
*   **Named Sessions**: Use `AGENT_BROWSER_SESSION` to isolate browser instances. The default session is shared and persists across conversations unless closed [skill-data/core/SKILL.md:36-44]().
*   **Encrypted State**: Manual state exports via `state save` and `auth save` can be protected using AES-256-GCM encryption [skill-data/core/SKILL.md:36-44]().
*   **MCP Isolation**: The MCP server uses a `session` argument to map tool calls to specific isolated browser environments [skill-data/core/SKILL.md:75-84]().

For details, see [Sessions and State](#4.1).

Sources: [skill-data/core/SKILL.md:36-84]()

---

## Element References (Refs)

Element references (refs) are stable identifiers (e.g., `@e1`, `@e2`) assigned to interactive elements during a snapshot. They solve the problem of fragile CSS selectors by providing a semantic handle that AI agents can use reliably.

### Ref Resolution Pipeline

```mermaid
graph LR
    subgraph "Natural Language Space"
        USER_CMD["'Click the Submit button'"]
    end

    subgraph "Code Entity Space"
        REF["Ref identifier: @e1"]
        REF_MAP["RefMap"]
        CDP_CALL["Accessibility.getFullAXTree"]
        INTERACT["interaction.rs dispatch"]
    end

    USER_CMD --> REF
    REF --> REF_MAP
    REF_MAP --> CDP_CALL
    CDP_CALL --> INTERACT
```
Title: "Ref Resolution Pipeline"

*   **Stable Identifiers**: Refs are generated during the `snapshot` command, mapping a compact ID to a specific element in the accessibility tree [skill-data/core/SKILL.md:9-10]().
*   **Context-Efficient**: Using refs in text-based accessibility trees uses ~200-400 tokens compared to thousands for raw HTML [skill-data/core/SKILL.md:9-10]().
*   **Lifecycle**: Refs become **stale the moment the page changes** (e.g., after a click, navigation, or dynamic re-render). Agents must re-snapshot before the next interaction [skill-data/core/SKILL.md:28-34]().

For details, see [Element References (Refs)](#4.2).

Sources: [skill-data/core/SKILL.md:9-34]()

---

## Snapshots

Snapshots are the primary way an AI agent "sees" the web page. Instead of raw HTML, `agent-browser` generates a compact accessibility tree derived from the browser's internal accessibility implementation via CDP.

| Feature | Description | Code Reference |
| :--- | :--- | :--- |
| **AXTree Extraction** | Uses `Accessibility.getFullAXTree` via CDP. | [skill-data/core/SKILL.md:9-10]() |
| **Interactive Filtering** | Limits output to interactive elements via `-i` flag. | [skill-data/core/SKILL.md:29-29]() |
| **Annotation Mode** | Overlays numbered labels on a screenshot for visual grounding. | [skill-data/core/SKILL.md:55-58]() |
| **Compact Mode** | Removes structural noise to save tokens via `-c` flag. | [skill-data/core/SKILL.md:95-95]() |

For details, see [Snapshots](#4.3).

Sources: [skill-data/core/SKILL.md:9-95]()

---

## Command Execution Flow

The journey of a command starts at the CLI, travels through a native daemon, and ends with low-level protocol messages sent to the browser.

1.  **Parsing**: The Rust CLI parses arguments and flags into a command structure [skill-data/core/SKILL.md:13-21]().
2.  **Routing**: The command is sent to the native daemon, which persists between commands for performance [skill-data/core/SKILL.md:71-71]().
3.  **Execution**: The daemon dispatches the action to specialized handlers (e.g., `interaction.rs`).
4.  **CDP Dispatch**: Handlers communicate directly with Chrome via the Chrome DevTools Protocol (CDP) [skill-data/core/SKILL.md:9-10]().
5.  **Output Formatting**: Results are returned to the CLI, protected against untrusted content injection [skill-data/core/SKILL.md:23-23]().

### Security and Observability
*   **Content Boundaries**: Uses CSPRNG nonces to wrap page content, ensuring untrusted content cannot spoof the boundary delimiter [skill-data/core/SKILL.md:23-23]().
*   **Output Truncation**: Prevents LLM context overflow by truncating large outputs.
*   **Observability**: Real-time activity and screencasting can be monitored via the observability dashboard [skill-data/core/SKILL.md:71-84]().

For details, see [Command Execution Flow](#4.4).

Sources: [skill-data/core/SKILL.md:9-84]()

---

## Skills and Plugins

`agent-browser` features an agent skill registry (`skill-data/`, `skills/`, `cli/src/skills.rs`) that packages specialized behavior and tools for different execution environments (such as Slack, Electron, Vercel Sandbox, and AgentCore). In addition, out-of-process plugin protocols allow extending capabilities modularly.

*   **Skill Registry**: Centralized repository of markdown-defined skills and capabilities loaded by agents at runtime.
*   **Skill Packs**: Pre-configured bundles for platforms like Slack or Vercel Sandbox.
*   **Plugin Protocol**: Inter-process communication mechanism enabling custom extensions to hook into command execution and event streams.

For details, see [Skills and Plugins](#4.5).

Sources: [skill-data/core/SKILL.md:11-87]()

---

