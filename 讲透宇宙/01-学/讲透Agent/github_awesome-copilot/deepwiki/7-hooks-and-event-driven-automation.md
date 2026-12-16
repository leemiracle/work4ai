<!-- source: DeepWiki mcp.deepwiki.com · repo github/awesome-copilot · page 7 Hooks and Event-Driven Automation · fetched 2026-11-13 -->

# Hooks and Event-Driven Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.hooks.md](docs/README.hooks.md)
- [docs/README.instructions.md](docs/README.instructions.md)
- [hooks/attester-import-check/README.md](hooks/attester-import-check/README.md)
- [hooks/attester-import-check/check-imports.py](hooks/attester-import-check/check-imports.py)
- [hooks/attester-import-check/hooks.json](hooks/attester-import-check/hooks.json)
- [hooks/tool-guardian/README.md](hooks/tool-guardian/README.md)
- [hooks/tool-guardian/guard-tool.sh](hooks/tool-guardian/guard-tool.sh)
- [hooks/tool-guardian/hooks.json](hooks/tool-guardian/hooks.json)
- [instructions/attester-verify-packages.instructions.md](instructions/attester-verify-packages.instructions.md)
- [website/src/content/docs/learning-hub/agentic-workflows.md](website/src/content/docs/learning-hub/agentic-workflows.md)
- [website/src/content/docs/learning-hub/agents-and-subagents.md](website/src/content/docs/learning-hub/agents-and-subagents.md)
- [website/src/content/docs/learning-hub/automating-with-hooks.md](website/src/content/docs/learning-hub/automating-with-hooks.md)
- [website/src/content/docs/learning-hub/before-after-customization-examples.md](website/src/content/docs/learning-hub/before-after-customization-examples.md)
- [website/src/content/docs/learning-hub/building-custom-agents.md](website/src/content/docs/learning-hub/building-custom-agents.md)
- [website/src/content/docs/learning-hub/copilot-configuration-basics.md](website/src/content/docs/learning-hub/copilot-configuration-basics.md)
- [website/src/content/docs/learning-hub/creating-effective-skills.md](website/src/content/docs/learning-hub/creating-effective-skills.md)
- [website/src/content/docs/learning-hub/defining-custom-instructions.md](website/src/content/docs/learning-hub/defining-custom-instructions.md)
- [website/src/content/docs/learning-hub/github-copilot-terminology-glossary.md](website/src/content/docs/learning-hub/github-copilot-terminology-glossary.md)
- [website/src/content/docs/learning-hub/installing-and-using-plugins.md](website/src/content/docs/learning-hub/installing-and-using-plugins.md)
- [website/src/content/docs/learning-hub/understanding-copilot-context.md](website/src/content/docs/learning-hub/understanding-copilot-context.md)
- [website/src/content/docs/learning-hub/understanding-mcp-servers.md](website/src/content/docs/learning-hub/understanding-mcp-servers.md)
- [website/src/content/docs/learning-hub/using-copilot-coding-agent.md](website/src/content/docs/learning-hub/using-copilot-coding-agent.md)
- [website/src/content/docs/learning-hub/what-are-agents-skills-instructions.md](website/src/content/docs/learning-hub/what-are-agents-skills-instructions.md)

</details>



Hooks provide deterministic automation triggered by GitHub Copilot agent session lifecycle events. Unlike agents (which use AI reasoning) or skills (which provide AI-consumable instructions), hooks execute predefined scripts at specific points in the agent workflow to enforce validation gates, run checks, and implement governance policies.

This page covers hook architecture, lifecycle events, configuration format, and implementation patterns. For AI-powered automation workflows, see [Agentic Workflows](#6). For bundling hooks with agents and skills, see [Plugin System](#8).

---

## Hook Architecture and Execution Model

Hooks operate as validation gates and automation triggers within the Copilot agent session lifecycle. Each hook directory contains a `hooks.json` configuration file that declares scripts to execute at specific lifecycle events.

### Core Concepts

| Concept | Description |
|---------|-------------|
| **Lifecycle Events** | Predefined events that fire during agent sessions (e.g., `sessionStart`, `preToolUse`, `agentStop`) [website/src/content/docs/learning-hub/automating-with-hooks.md:85-101]() |
| **Hook Scripts** | Bash or PowerShell scripts that execute when events fire [website/src/content/docs/learning-hub/automating-with-hooks.md:28-33]() |
| **Exit Code Protocol** | `0` = approve/continue, non-zero = deny/block [website/src/content/docs/learning-hub/automating-with-hooks.md:141-141]() |
| **Deterministic** | Hooks run predefined logic, not AI reasoning [website/src/content/docs/learning-hub/automating-with-hooks.md:25-25]() |
| **Validation Gates** | Hooks can block agent actions based on script results [website/src/content/docs/learning-hub/automating-with-hooks.md:30-30]() |

### Hook Directory Structure

In the `awesome-copilot` repository, hooks are organized into folders for documentation purposes, though in practice, they can be simplified to JSON files in `.github/hooks/` [website/src/content/docs/learning-hub/automating-with-hooks.md:52-61]().

```
hooks/
  my-validation-hook/
    hooks.json          # Configuration manifest
    scripts/            # Optional bundled scripts
      validate.sh
    README.md           # Documentation with frontmatter
```

**Diagram: Hook Execution Flow**

```mermaid
graph TB
    ["Agent Session Start"] --> ["Lifecycle Event Fires"]
    ["Lifecycle Event Fires"] --> ["Read hooks.json"]
    ["Read hooks.json"] --> ["Select Script<br/>(bash or powershell)"]
    ["Select Script<br/>(bash or powershell)"] --> ["Execute Script<br/>(cwd, env, timeout)"]
    ["Execute Script<br/>(cwd, env, timeout)"] --> ExitCode{"Exit Code?"}
    ExitCode -->|0| ["Approve/Continue"]
    ExitCode -->|1-255| ["Deny/Block"]
    ["Approve/Continue"] --> ["Next Event/Action"]
    ["Deny/Block"] --> ["Halt Session"]
```
Sources: [website/src/content/docs/learning-hub/automating-with-hooks.md:28-33](), [docs/README.hooks.md:10-13]()

---

## Lifecycle Events

Hooks respond to several lifecycle events that fire at specific points during GitHub Copilot agent sessions. Each event provides context and allows hooks to approve, deny, or observe the action. For details, see [Hook Architecture and Events](#7.1).

### Event Catalog

| Event | Fires When | Common Use Cases |
|-------|-----------|------------------|
| `sessionStart` | Agent session begins or resumes | Initialize environments, log starts, inject `additionalContext` [website/src/content/docs/learning-hub/automating-with-hooks.md:90-90]() |
| `userPromptSubmitted` | User submits a prompt | Audit requests, inject `additionalContext` (v1.0.65+), or bypass LLM with a direct `response` [website/src/content/docs/learning-hub/automating-with-hooks.md:92-92]() |
| `preToolUse` | Before the agent uses any tool | **Approve or deny** tool executions, enforce security policies [website/src/content/docs/learning-hub/automating-with-hooks.md:93-93]() |
| `postToolUse` | After a tool successfully completes | Log results, track usage, format code after edits [website/src/content/docs/learning-hub/automating-with-hooks.md:94-94]() |
| `postToolUseFailure` | When a tool call fails with an error | Log errors for debugging, send alerts [website/src/content/docs/learning-hub/automating-with-hooks.md:95-95]() |
| `PermissionRequest` | When CLI shows a permission prompt | Programmatically approve/deny in CI/headless environments [website/src/content/docs/learning-hub/automating-with-hooks.md:96-96]() |
| `agentStop` | Main agent finishes responding | Run final linters/formatters, validate complete changes [website/src/content/docs/learning-hub/automating-with-hooks.md:97-97]() |
| `errorOccurred` | An error occurs during execution | Log errors, send notifications [website/src/content/docs/learning-hub/automating-with-hooks.md:101-101]() |

### Event Flow Sequence

**Diagram: Session Lifecycle Event Sequence**

```mermaid
sequenceDiagram
    participant User
    participant Agent
    participant Hooks as "Hook System"
    participant Tool as "Tool (e.g. edit)"
    
    User->>Agent: Start session
    Agent->>Hooks: sessionStart
    Hooks-->>Agent: ✅ additionalContext
    
    User->>Agent: Submit prompt
    Agent->>Hooks: userPromptSubmitted
    Hooks-->>Agent: ✅ Approve
    
    Agent->>Agent: Reason about response
    Agent->>Hooks: preToolUse(tool=edit)
    Hooks-->>Agent: ✅ Approve
    
    Agent->>Tool: Invoke tool
    Tool-->>Agent: Tool results
    
    Agent->>Hooks: postToolUse(results)
    Hooks-->>Agent: ✅ Continue
    
    Agent->>Hooks: agentStop
    Hooks-->>Agent: ✅ Approve
    
    Agent->>Hooks: sessionEnd
    Hooks-->>Agent: ✅ Complete
    
    Agent-->>User: Final response
```
Sources: [website/src/content/docs/learning-hub/automating-with-hooks.md:85-101](), [docs/README.hooks.md:21-24]()

---

## Hook Configuration Format

Hooks are configured via a `hooks.json` file. The configuration supports platform-specific scripts, execution context settings, and timeout controls. For detailed options, see [Hook Configuration and Scripts](#7.2).

### `hooks.json` Example

```json
{
  "version": 1,
  "hooks": {
    "postToolUse": [
      {
        "type": "command",
        "bash": "npx prettier --write .",
        "cwd": ".",
        "timeoutSec": 30
      }
    ]
  }
}
```
Sources: [website/src/content/docs/learning-hub/automating-with-hooks.md:68-82](), [hooks/attester-import-check/hooks.json:1-16]()

### Configuration Fields

| Field | Description |
|-------|-------------|
| `type` | The type of execution (usually `command`) [website/src/content/docs/learning-hub/automating-with-hooks.md:74-74]() |
| `bash` | Command or path to bash script (Unix-like systems) [website/src/content/docs/learning-hub/automating-with-hooks.md:75-75]() |
| `powershell` | Command or path to PowerShell script (Windows) [docs/README.hooks.md:36-36]() |
| `cwd` | Working directory for script execution [website/src/content/docs/learning-hub/automating-with-hooks.md:76-76]() |
| `timeoutSec` | Maximum execution time in seconds [website/src/content/docs/learning-hub/automating-with-hooks.md:77-77]() |
| `env` | Environment variables to inject [hooks/attester-import-check/hooks.json:9-11]() |

---

## Context Injection and Approval Logic

Hooks can do more than just block; they can actively shape the session by injecting context or providing direct responses. For more details, see [Hook Configuration and Scripts](#7.2).

### Additional Context Injection
The `sessionStart` and `userPromptSubmitted` (v1.0.65+) hooks support an `additionalContext` field in their JSON output. When a hook writes `{"additionalContext": "..."}` to stdout, that text is prepended to the model prompt [website/src/content/docs/learning-hub/automating-with-hooks.md:105-126]().

### Exit Code Protocol
Hooks communicate approval or denial through exit codes.
- **`0`**: ✅ Approve/Continue.
- **Non-zero**: ❌ Deny/Block. The agent will stop execution [website/src/content/docs/learning-hub/automating-with-hooks.md:30-30]().

---

## Hook Implementation Patterns

Hooks enforce governance and safety policies across common use cases. For more examples, see [Examples and Patterns](#7.3).

### Practical Examples in Repository

| Hook | Purpose | Events |
|------|---------|--------|
| **Attester Import Check** | Verifies package names against an oracle to block hallucinated dependencies | `preToolUse` [docs/README.hooks.md:34-34]() |
| **Tool Guardian** | Blocks dangerous operations (destructive file ops, force pushes, DB drops) | `preToolUse` [docs/README.hooks.md:41-41]() |
| **Secrets Scanner** | Scans modified files for leaked credentials at the end of a session | `sessionEnd` [docs/README.hooks.md:38-38]() |
| **Session Logger** | Logs all session activity for audit and analysis | `sessionStart`, `sessionEnd`, `userPromptSubmitted` [docs/README.hooks.md:40-40]() |
| **Session Auto-Commit** | Automatically commits and pushes changes when a session ends | `sessionEnd` [docs/README.hooks.md:39-39]() |

### Pattern: Tool Governance via `preToolUse`
The `preToolUse` hook is the most powerful tool for security. It allows for fine-grained control, such as checking a proposed `bash` command against a denylist or validating the `edit` tool's target file path [website/src/content/docs/learning-hub/automating-with-hooks.md:103-104]().

**Diagram: Governance Logic**

```mermaid
graph LR
    ["Agent proposes Tool Call"] --> ["preToolUse Hook"]
    ["preToolUse Hook"] --> Check{"Is Command Safe?"}
    Check -->|Yes| ["Exit 0"]
    Check -->|No| ["Exit 1"]
    ["Exit 0"] --> ["Execute Tool"]
    ["Exit 1"] --> ["Block & Notify User"]
```
Sources: [hooks/tool-guardian/guard-tool.sh:1-100](), [website/src/content/docs/learning-hub/automating-with-hooks.md:93-93]()

---

## Integration and Best Practices

Hooks are often bundled with other resources to create complete solutions.

### Plugin Bundling
Hooks can be bundled into plugins alongside agents and skills. The `plugin.json` manifest declares the hook locations, allowing them to be shared across teams via the plugin marketplace [website/src/content/docs/learning-hub/installing-and-using-plugins.md:29-38]().

### Best Practices
1.  **Keep hooks fast**: Hooks execute synchronously; the agent waits for them to complete [website/src/content/docs/learning-hub/automating-with-hooks.md:29-29]().
2.  **Deterministic Logic**: Use hooks for things you don't want to depend on the AI remembering to do [website/src/content/docs/learning-hub/automating-with-hooks.md:46-46]().
3.  **Permissions**: Ensure bundled scripts are executable (`chmod +x`) [docs/README.hooks.md:17-17]().
4.  **Security**: Workspace-level hooks are loaded only after folder trust is confirmed [website/src/content/docs/learning-hub/understanding-mcp-servers.md:73-73]().

Sources: [website/src/content/docs/learning-hub/automating-with-hooks.md:25-34](), [docs/README.hooks.md:15-18]()

---

