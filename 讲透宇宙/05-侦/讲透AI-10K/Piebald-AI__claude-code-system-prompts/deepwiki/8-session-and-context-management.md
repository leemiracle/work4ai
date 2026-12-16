<!-- source: DeepWiki mcp.deepwiki.com · repo Piebald-AI/claude-code-system-prompts · page 8 Session and Context Management · fetched 2026-11-19 -->

# Session and Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [system-prompts/agent-prompt-conversation-summarization.md](system-prompts/agent-prompt-conversation-summarization.md)
- [system-prompts/agent-prompt-recent-message-summarization.md](system-prompts/agent-prompt-recent-message-summarization.md)
- [system-prompts/system-prompt-context-compaction-summary.md](system-prompts/system-prompt-context-compaction-summary.md)
- [system-prompts/system-prompt-memory-instructions.md](system-prompts/system-prompt-memory-instructions.md)
- [system-prompts/system-prompt-partial-compaction-instructions.md](system-prompts/system-prompt-partial-compaction-instructions.md)
- [system-prompts/system-reminder-output-style-active.md](system-prompts/system-reminder-output-style-active.md)
- [system-prompts/system-reminder-task-tools-reminder.md](system-prompts/system-reminder-task-tools-reminder.md)
- [system-prompts/system-reminder-todowrite-reminder.md](system-prompts/system-reminder-todowrite-reminder.md)

</details>



## Purpose and Scope

This document describes Claude Code's sophisticated session continuity and context management system. This architecture enables knowledge persistence across conversation boundaries through structured memory, intelligent compaction agents, and real-time context window monitoring. The system ensures that critical technical details, user preferences, and active task states survive conversation summarization and remain accessible in future sessions.

For detailed technical implementations of specific sub-systems, refer to the following child pages:
- **[Memory System](#8.1)**: Details on the three-tier memory system (session, team, and private feedback) and the Dream memory consolidation agent.
- **[Session Lifecycle](#8.2)**: Documentation on session initialization, worktree handling, and cleanup procedures.
- **[Context Window Management](#8.3)**: Technical details on conversation compaction, summarization agents, and token usage tracking.
- **[Status Line Configuration](#8.4)**: Documentation on the dynamic status line setup using JSON data and `jq` extraction.

## System Architecture Overview

Claude Code implements a multi-layered approach to session continuity and context management:

1.  **Persistent Memory**: A file-based memory system storing facts, feedback, and project-specific constraints [system-prompts/system-prompt-memory-instructions.md:14-34]().
2.  **Context Compaction**: Automated agents that summarize conversation history when context limits are approached, preserving critical intent and technical details [system-prompts/agent-prompt-conversation-summarization.md:6-37]().
3.  **Real-time Monitoring**: A status line agent that tracks token usage and cache performance to provide immediate feedback to the user [system-prompts/agent-prompt-status-line-setup.md:1-20]().
4.  **Actionable Summaries**: Continuation summaries designed for immediate resumption of tasks by new model instances [system-prompts/system-prompt-context-compaction-summary.md:6-28]().

### Context and Memory Architecture

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserRequest["User Request"]
        Feedback["User Feedback"]
        ProjectGoals["Project Goals"]
    end

    subgraph "Code Entity Space (Memory & Context)"
        MemoryFiles["Memory Files<br/>(slug.md)"]
        SummaryMD["summary.md<br/>(Session Memory)"]
        CompactionAgent["Agent: Conversation Summarization<br/>agent-prompt-conversation-summarization.md"]
        StatusAgent["Agent: Status Line Setup<br/>agent-prompt-status-line-setup.md"]
    end

    UserRequest --> SummaryMD
    Feedback --> MemoryFiles
    ProjectGoals --> MemoryFiles
    
    SummaryMD --> CompactionAgent
    MemoryFiles --> CompactionAgent
    
    CompactionAgent -->|"Produces"| ActionableSummary["<summary> tag output"]
    
    StatusAgent -->|"Monitors"| TokenUsage["context_window object"]
```
**Sources:** 
- [system-prompts/system-prompt-memory-instructions.md]()
- [system-prompts/agent-prompt-conversation-summarization.md]()
- [system-prompts/agent-prompt-status-line-setup.md]()

## Memory System

Claude Code utilizes a persistent, file-based memory system where each memory is a markdown file containing a single fact with specific frontmatter [system-prompts/system-prompt-memory-instructions.md:16-27](). Memories are categorized into `user` (preferences), `feedback` (corrections), `project` (ongoing goals), and `reference` (external pointers) [system-prompts/system-prompt-memory-instructions.md:32-32]().

For details, see **[Memory System](#8.1)**.

## Session Lifecycle

Sessions are managed through defined initialization and exit procedures. The system tracks active work via reminders for task tools and ensures that worktrees are handled appropriately upon session termination.

For details, see **[Session Lifecycle](#8.2)**.

## Context Window Management

To handle long-running conversations within finite context windows, Claude Code employs specialized summarization agents. These agents analyze the conversation chronologically to identify explicit requests, technical decisions, code patterns, and security constraints [system-prompts/agent-prompt-conversation-summarization.md:9-23]().

### Compaction Workflow

```mermaid
sequenceDiagram
    participant U as User
    participant M as Main Agent
    participant S as Summarization Agent
    participant C as Context Window

    C->>M: Threshold Reached (Token Limit)
    M->>S: Trigger Compaction (agent-prompt-conversation-summarization.md)
    S->>S: Perform <analysis> of recent messages
    S->>M: Return structured <summary>
    M->>C: Replace history with Summary
    Note over C: History Compacted; Continuity Preserved
```
**Sources:** 
- [system-prompts/agent-prompt-conversation-summarization.md:6-37]()
- [system-prompts/agent-prompt-recent-message-summarization.md:6-35]()
- [system-prompts/system-prompt-partial-compaction-instructions.md:6-35]()

The system supports full conversation summarization, recent message summarization, and partial compaction [system-prompts/system-prompt-partial-compaction-instructions.md:1-5]().

For details, see **[Context Window Management](#8.3)**.

## Status Line Configuration

The user interface provides real-time visibility into the session state via a dynamic status line. This is configured by a specialized agent that converts JSON session data into a formatted string, often including token usage from the `context_window` object [system-prompts/agent-prompt-status-line-setup.md:1-20]().

For details, see **[Status Line Configuration](#8.4)**.

## Reference Table: Session Management Prompts

| Prompt Name | File Path | Purpose |
| :--- | :--- | :--- |
| **Memory Instructions** | [system-prompts/system-prompt-memory-instructions.md]() | Defines the persistent file-based memory format and rules. |
| **Conversation Summarization** | [system-prompts/agent-prompt-conversation-summarization.md]() | Full history summarization for context window management. |
| **Recent Message Summarization** | [system-prompts/agent-prompt-recent-message-summarization.md]() | Summarizes only the most recent portion of a conversation. |
| **Context Compaction Summary** | [system-prompts/system-prompt-context-compaction-summary.md]() | Generates actionable continuation summaries for the SDK. |
| **Status Line Setup** | [system-prompts/agent-prompt-status-line-setup.md]() | Configures the dynamic CLI status line. |

**Sources:** 
- [system-prompts/system-prompt-memory-instructions.md:1-13]()
- [system-prompts/agent-prompt-conversation-summarization.md:1-5]()
- [system-prompts/agent-prompt-recent-message-summarization.md:1-5]()
- [system-prompts/system-prompt-context-compaction-summary.md:1-5]()
- [system-prompts/agent-prompt-status-line-setup.md:1-5]()

---

