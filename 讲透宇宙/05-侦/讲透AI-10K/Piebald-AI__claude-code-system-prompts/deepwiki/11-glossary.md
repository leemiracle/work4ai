<!-- source: DeepWiki mcp.deepwiki.com · repo Piebald-AI/claude-code-system-prompts · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-first-part.md](system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-first-part.md)
- [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-second-part.md](system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-second-part.md)
- [system-prompts/data-claude-model-catalog.md](system-prompts/data-claude-model-catalog.md)
- [system-prompts/data-managed-agents-endpoint-reference.md](system-prompts/data-managed-agents-endpoint-reference.md)
- [system-prompts/data-plan-artifact-html-template.md](system-prompts/data-plan-artifact-html-template.md)
- [system-prompts/data-tool-use-concepts.md](system-prompts/data-tool-use-concepts.md)
- [system-prompts/skill-building-llm-powered-applications-with-claude.md](system-prompts/skill-building-llm-powered-applications-with-claude.md)
- [system-prompts/skill-model-migration-guide.md](system-prompts/skill-model-migration-guide.md)
- [system-prompts/system-prompt-artifact-comment-list-framing.md](system-prompts/system-prompt-artifact-comment-list-framing.md)
- [system-prompts/system-prompt-artifact-comment-thread-framing.md](system-prompts/system-prompt-artifact-comment-thread-framing.md)
- [system-prompts/system-prompt-coordinator-mode-orchestration.md](system-prompts/system-prompt-coordinator-mode-orchestration.md)
- [system-prompts/system-reminder-cross-session-peer-message-authority-warning-legacy-wording.md](system-prompts/system-reminder-cross-session-peer-message-authority-warning-legacy-wording.md)
- [system-prompts/tool-description-agent-usage-notes.md](system-prompts/tool-description-agent-usage-notes.md)
- [system-prompts/tool-description-artifact.md](system-prompts/tool-description-artifact.md)
- [system-prompts/tool-description-background-monitor-streaming-events.md](system-prompts/tool-description-background-monitor-streaming-events.md)
- [system-prompts/tool-description-schedulewakeup-delay-and-reason-guidance.md](system-prompts/tool-description-schedulewakeup-delay-and-reason-guidance.md)
- [system-prompts/tool-description-sendfeedback-drafting-guidance.md](system-prompts/tool-description-sendfeedback-drafting-guidance.md)
- [system-prompts/tool-description-workflow.md](system-prompts/tool-description-workflow.md)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used within the Claude Code system prompt architecture. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow between different system components.

## Core Concepts

### System Prompt Components
Claude Code's operational framework is not a single string but a modular assembly of over 500 components.
*   **System Prompts**: High-level behavioral guidelines (e.g., tone, security policies) [README.md:149-217]().
*   **Agent Prompts**: Specialized instructions for sub-agents like `Explore` or `Plan` [README.md:72-117]().
*   **Tool Descriptions**: Parameter schemas and usage constraints for built-in capabilities like `Bash` or `Edit` [README.md:287-340]().
*   **Data**: Static reference material, such as SDK documentation or model catalogs [README.md:119-147]().
*   **System Reminders**: Dynamic context injected into the conversation based on state changes [README.md:219-259]().

### Natural Language to Code Entity Mapping

The following diagram bridges conceptual terms used in documentation with their corresponding identifiers in the codebase.

**System Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["User Task"]
        Plan["Architectural Plan"]
        Security["Security Policy"]
        Tool["Tool Action"]
    end

    subgraph "Code Entity Space"
        Task --> coordinator["system-prompt-coordinator-mode-orchestration.md"]
        Plan --> plan_agent["agent-prompt-plan-mode-enhanced.md"]
        Security --> monitor["agent-prompt-security-monitor-for-autonomous-agent-actions-first-part.md"]
        Tool --> tool_use["data-tool-use-concepts.md"]
    end

    subgraph "Implementation Details"
        coordinator --> tool_agent["tool-description-agent-usage-notes.md"]
        plan_agent --> tool_artifact["tool-description-artifact.md"]
        monitor --> env_slots["user_environment_to_replace"]
    end
```
**Sources:** [README.md:72-117](), [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-first-part.md:1-25](), [system-prompts/tool-description-artifact.md:1-12]()

## Technical Terms & Jargon

### Artifact
A default-private web page (HTML or Markdown) hosted on `claude.ai`. It is used for visual communication that exceeds terminal text capabilities.
*   **Implementation**: Generated via the `Artifact` tool which wraps content in a skeleton and applies CSS resets [system-prompts/tool-description-artifact.md:10-16]().
*   **Skills**: Often uses `${ARTIFACT_DESIGN_SKILL_NAME}` or `${ARTIFACT_DIAGRAMMING_SKILL_NAME}` for calibration [system-prompts/tool-description-artifact.md:12]().

### Compact / Compaction
The process of managing the context window by summarizing previous conversation turns to save tokens while preserving critical state.
*   **Implementation**: Managed via specialized agents and partial compaction instructions [README.md:54]().

### Managed Agents
An Anthropic API feature allowing the definition of agents and environments as version-controlled entities.
*   **Implementation**: Interacted with via the `beta` namespace in SDKs (e.g., `client.beta.agents.create`) [system-prompts/data-managed-agents-endpoint-reference.md:22-35]().
*   **Configuration**: Uses YAML applied via the `ant` CLI [system-prompts/data-managed-agents-endpoint-reference.md:10]().

### Security Monitor
An adversarial evaluator that inspects the agent's most recent tool call against a set of `HARD BLOCK` and `SOFT BLOCK` rules to prevent prompt injection or accidental damage [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-first-part.md:6-21]().
*   **Slots**: The monitor uses **Context slots**, **Trust slots**, and **Sensitivity slots** to customize rules to a specific organization's posture [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-second-part.md:8-29]().

### Tweakcc
A utility for patching local Claude Code installations. It allows developers to modify system prompt strings in the minified JS source code of the binary or npm package [README.md:59-66]().

### Ultracode
A high-intensity operational mode where the agent is instructed to use multi-agent workflows by default for every substantive task, regardless of token cost, to ensure exhaustive correctness [system-prompts/tool-description-workflow.md:38-39]().

## Tooling and Orchestration

### Workflow Scripting
A deterministic multi-subagent orchestration method using JavaScript-like syntax to define `phases`, `pipelines`, and `parallel` execution [system-prompts/tool-description-workflow.md:14-16]().

**Workflow Data Flow**
```mermaid
sequenceDiagram
    participant C as Coordinator
    participant W as Workflow Tool
    participant S as Subagent (agent())
    participant O as Output (schema)

    C->>W: Call tool with inline script
    W->>W: Persist script to session directory
    W->>S: Spawn N subagents via parallel()
    S-->>W: Return result (Text or JSON)
    W->>O: Validate against JSON Schema
    W-->>C: Return structured task results
```
**Sources:** [system-prompts/tool-description-workflow.md:40-60]()

### Tool Choice Heuristics
Claude Code uses specific `tool_choice` values to control model behavior:
*   `auto`: Model decides (default).
*   `any`: Forces at least one tool call.
*   `tool`: Forces a specific tool name.
*   `none`: Prevents tool usage.
*   `disable_parallel_tool_use`: Prevents multiple tool calls in one turn [system-prompts/data-tool-use-concepts.md:52-61]().

## Model Tiers & Capabilities

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Adaptive Thinking** | A feature allowing Claude to scale internal reasoning tokens dynamically. | [system-prompts/data-claude-model-catalog.md:24]() |
| **Effort Levels** | A ladder (`low` to `max`) that controls the compute budget for reasoning. | [system-prompts/data-managed-agents-endpoint-reference.md:52]() |
| **Refusal** | A specific `stop_reason` triggered by safety classifiers. | [system-prompts/data-claude-model-catalog.md:76]() |
| **Prompt Audit** | A skill for scanning codebases for obsolete prompt patterns or "cruft". | [system-prompts/skill-building-llm-powered-applications-with-claude.md:55]() |

**Sources:** [system-prompts/data-claude-model-catalog.md:12-35](), [system-prompts/skill-model-migration-guide.md:35](), [system-prompts/data-managed-agents-endpoint-reference.md:50-54]()