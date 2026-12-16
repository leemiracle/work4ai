<!-- source: DeepWiki mcp.deepwiki.com · repo luongnv89/claude-howto · page 4 Persistent Context System · fetched 2026-11-19 -->

# Persistent Context System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [10-cli/README.md](10-cli/README.md)
- [INDEX.md](INDEX.md)
- [LEARNING-ROADMAP.md](LEARNING-ROADMAP.md)
- [QUICK_REFERENCE.md](QUICK_REFERENCE.md)
- [README.md](README.md)
- [claude-howto-logo.svg](claude-howto-logo.svg)
- [claude_concepts_guide.md](claude_concepts_guide.md)

</details>



## Purpose and Scope

The Persistent Context System enables Claude to retain information, preferences, and project-specific knowledge across multiple conversation sessions. This system bridges the gap between ephemeral session context (which expires when a conversation ends) and long-term memory storage, allowing Claude to maintain continuity in understanding your codebase, team standards, and development preferences.

This document provides an overview of how persistent context works in Claude Code, the architecture of the memory system, and how it integrates with other features. For detailed information about CLAUDE.md file structure, hierarchy rules, and best practices, see [Memory (CLAUDE.md Files)](#4.1).

Related topics:
- For CLI context loading behavior, see [CLI Interface](#2.1)
- For how memory integrates with Skills, see [Skills System](#5.1)
- For how memory works with Subagents, see [Subagents](#5.2)

Sources: [README.md:155-179](), [claude_concepts_guide.md:536-541]()

---

## System Architecture

### Context Persistence Model

The Persistent Context System operates on a fundamentally different principle than session context. Session context exists only during an active conversation and includes the immediate message history, current working state, and temporary variables. Persistent context, by contrast, survives session termination and is automatically reloaded in subsequent sessions.

**Persistent Context vs Session Context**

```mermaid
graph TB
    Session["Session Context<br/>(Temporary)"]
    Persistent["Persistent Context<br/>(Survives Sessions)"]
    
    Session --> MessageHistory["Message History"]
    Session --> WorkingState["Working State"]
    Session --> TempVars["Temporary Variables"]
    
    Persistent --> ProjectMemory["CLAUDE.md"]
    Persistent --> DirMemory["Directory CLAUDE.md"]
    Persistent --> PersonalMemory["~/.claude/CLAUDE.md"]
    
    MessageHistory -.->|"Lost on exit"| SessionEnd["Session End"]
    WorkingState -.->|"Lost on exit"| SessionEnd
    TempVars -.->|"Lost on exit"| SessionEnd
    
    ProjectMemory -->|"Persists"| NextSession["Next Session"]
    DirMemory -->|"Persists"| NextSession
    PersonalMemory -->|"Persists"| NextSession
```

Sources: [claude_concepts_guide.md:544-557]()

### Memory Loading Pipeline

When Claude Code starts a session, it follows a specific sequence to load persistent context. This process occurs before any user interaction and establishes the foundational knowledge Claude will use throughout the session.

**Context Loading Sequence**

```mermaid
sequenceDiagram
    participant CLI as claude CLI
    participant Loader as Context Loader
    participant FS as Filesystem
    participant Context as Active Context
    
    CLI->>Loader: "Initialize session"
    Loader->>FS: "Search for ~/.claude/CLAUDE.md"
    FS-->>Loader: "Personal memory loaded"
    
    Loader->>FS: "Search upward from CWD"
    FS-->>Loader: "Project CLAUDE.md found"
    
    Loader->>FS: "Search downward from CWD"
    FS-->>Loader: "Directory CLAUDE.md found"
    
    Loader->>Loader: "Merge memories (priority order)"
    Loader->>Context: "Load into active context"
    Context-->>CLI: "Context ready"
    CLI->>CLI: "Begin user session"
```

Sources: [claude_concepts_guide.md:583-599]()

### Integration with Execution Pipeline

Persistent context forms the foundation layer of Claude Code's execution pipeline. All other features—Skills, Subagents, Slash Commands, and MCP—operate on top of this persistent context foundation.

**Persistent Context in Execution Pipeline**

```mermaid
graph TD
    UserRequest["User Request"]
    
    subgraph "Context Layer (Foundation)"
        PersonalMem["~/.claude/CLAUDE.md<br/>(Personal Preferences)"]
        ProjectMem["./CLAUDE.md<br/>(Team Standards)"]
        DirMem["./subdir/CLAUDE.md<br/>(Directory Rules)"]
    end
    
    subgraph "Feature Layer"
        Skills["Skills Auto-Invoke"]
        Subagents["Subagent Delegation"]
        SlashCmds["Slash Commands"]
        MCP["MCP Tools"]
    end
    
    subgraph "Execution Layer"
        MainAgent["Main Agent Processing"]
        Response["Response Generation"]
    end
    
    UserRequest --> PersonalMem
    UserRequest --> ProjectMem
    UserRequest --> DirMem
    
    PersonalMem --> Skills
    ProjectMem --> Skills
    DirMem --> Skills
    
    PersonalMem --> Subagents
    ProjectMem --> Subagents
    DirMem --> Subagents
    
    PersonalMem --> SlashCmds
    ProjectMem --> SlashCmds
    
    Skills --> MainAgent
    Subagents --> MainAgent
    SlashCmds --> MainAgent
    MCP --> MainAgent
    
    MainAgent --> Response
```

Sources: [README.md:155-179](), [claude_concepts_guide.md:583-599]()

---

## Memory System Components

### CLAUDE.md File Structure

The memory system uses specially-named markdown files called `CLAUDE.md` to store persistent context. These files can exist at multiple levels of your project hierarchy, each serving different purposes and scopes.

**Memory File Hierarchy**

| Location | File Path | Scope | Priority | Shared via Git | Purpose |
|----------|-----------|-------|----------|----------------|---------|
| Project Root | `./CLAUDE.md` | Project-wide | High | Yes | Team standards, architecture |
| Project Config | `./.claude/CLAUDE.md` | Project-wide | High | Yes | Alternative project location |
| Subdirectory | `./src/api/CLAUDE.md` | Directory-specific | Medium | Yes | Directory-specific rules |
| Personal Global | `~/.claude/CLAUDE.md` | User-global | Low | No | Personal preferences |

Sources: [claude_concepts_guide.md:574-580]()

### Memory Hierarchy and Priority

When multiple CLAUDE.md files exist, Claude Code merges them following a priority order. Higher-priority memories can override or extend lower-priority ones.

**Memory Priority Resolution**

```mermaid
graph TD
    Start["Session Start"]
    
    Start --> LoadPersonal["Load ~/.claude/CLAUDE.md<br/>(Base Layer)"]
    LoadPersonal --> LoadProject["Load ./CLAUDE.md<br/>(Override Layer)"]
    LoadProject --> LoadDir["Load ./subdir/CLAUDE.md<br/>(Specific Override)"]
    
    LoadDir --> Merge["Merge with Priority:<br/>1. Directory-specific (highest)<br/>2. Project-wide (medium)<br/>3. Personal (lowest)"]
    
    Merge --> ActiveContext["Active Context Ready"]
    
    subgraph "Priority Example"
        Example["If project says 'use tabs'<br/>and directory says 'use spaces',<br/>directory wins for that location"]
    end
```

Sources: [claude_concepts_guide.md:558-572]()

### File Import References

CLAUDE.md files support importing other markdown files using the `@` syntax, enabling modular memory organization.

**Memory File Import Structure**

```mermaid
graph LR
    RootMemory["./CLAUDE.md"]
    
    RootMemory -->|"@docs/architecture.md"| ArchDoc["docs/architecture.md"]
    RootMemory -->|"@docs/api-standards.md"| APIDoc["docs/api-standards.md"]
    
    ArchDoc -->|"@docs/database-schema.md"| DBSchema["docs/database-schema.md"]
    
    subgraph "Merged Memory"
        Final["Combined context includes:<br/>- Root CLAUDE.md content<br/>- Architecture docs<br/>- API standards<br/>- Database schema"]
    end
    
    RootMemory --> Final
    ArchDoc --> Final
    APIDoc --> Final
    DBSchema --> Final
```

Sources: [claude_concepts_guide.md:605-620]()

---

## Memory in Different Claude Environments

### Claude Web and Desktop: Automatic Synthesis

In Claude Web and Claude Desktop applications, memory operates through an automatic synthesis mechanism that updates approximately every 24 hours based on conversation history.

**Claude Web/Desktop Memory Lifecycle**

```mermaid
graph LR
    Day1["Day 1:<br/>User Conversations"]
    Synthesis["24-Hour<br/>Auto-Synthesis"]
    Updated["Day 2:<br/>Memory Updated"]
    NewConv["Day 2-N:<br/>New Conversations"]
    
    Day1 -->|"24 hours"| Synthesis
    Synthesis -->|"Automatic"| Updated
    Updated -->|"Loaded in"| NewConv
    NewConv -->|"Adds to"| Synthesis
```

**Memory Synthesis Example:**
- Professional background extracted from conversations
- Project context identified and stored
- Communication preferences noted
- Current goals and priorities tracked

Sources: [claude_concepts_guide.md:863-901]()

### Claude Code: Filesystem-Based Memory

Claude Code uses explicit filesystem-based memory through CLAUDE.md files, providing manual control and version control integration.

**Feature Comparison: Web/Desktop vs Code**

| Feature | Claude Web/Desktop | Claude Code |
|---------|-------------------|-------------|
| **Synthesis** | Automatic (every 24h) | Manual file editing |
| **Cross-Project Sharing** | All projects share memory | Per-project isolation |
| **Team Access** | Shared in team workspaces | Git-tracked files |
| **Searchability** | Built-in search | Filesystem search + `/memory` command |
| **Editability** | In-chat updates | Direct file editing |
| **Version Control** | Internal versioning | Full Git integration |
| **Persistence** | 24h+ retention | Indefinite (file-based) |

Sources: [claude_concepts_guide.md:905-913]()

---

## Integration with Other Features

### Memory and Skills

Skills automatically inherit context from loaded memory files. When a skill is invoked, it operates with full awareness of project standards and preferences defined in CLAUDE.md files.

**Memory Context Flow to Skills**

```mermaid
graph TB
    ProjectMem["./CLAUDE.md<br/>'Use TypeScript'<br/>'Prefer async/await'"]
    
    UserReq["User: Review this code"]
    
    SkillInvoke["code-review Skill<br/>Auto-Invoked"]
    
    SkillLogic["Skill applies checks<br/>using memory context"]
    
    Result["Review Output:<br/>- Checks TypeScript usage<br/>- Validates async/await patterns"]
    
    ProjectMem --> SkillLogic
    UserReq --> SkillInvoke
    SkillInvoke --> SkillLogic
    SkillLogic --> Result
```

Sources: [README.md:183-203]()

### Memory and Subagents

Subagents receive the same persistent context as the main agent, ensuring consistency in how specialized agents approach tasks.

**Memory Context Inheritance by Subagents**

```mermaid
graph TD
    MemoryFiles["CLAUDE.md Files<br/>(Project Standards)"]
    
    MainAgent["Main Agent<br/>(Has memory context)"]
    
    CodeReviewer["code-reviewer Subagent<br/>(Inherits memory)"]
    TestEngineer["test-engineer Subagent<br/>(Inherits memory)"]
    
    MemoryFiles --> MainAgent
    MainAgent -->|"Delegates with context"| CodeReviewer
    MainAgent -->|"Delegates with context"| TestEngineer
    
    CodeReviewer --> ReviewOutput["Review applies<br/>project standards"]
    TestEngineer --> TestOutput["Tests follow<br/>project conventions"]
```

Sources: [README.md:209-225]()

### Memory and Slash Commands

Slash commands execute with awareness of loaded memory context, enabling commands to reference and enforce project-specific standards.

Sources: [README.md:128-150]()

---

## Use Cases and Workflows

### Team Standards Enforcement

**Scenario:** A development team wants all code reviews to follow company standards automatically.

**Implementation:**
1. Create `./CLAUDE.md` with coding standards
2. Commit to version control
3. All developers inherit standards automatically
4. Code reviews consistently apply team conventions

**Example Memory Content:**
```markdown
# Project Configuration

## Code Style
- Use Prettier for formatting
- Maximum line length: 100 characters
- Use 2-space indentation

## Testing Requirements
- Minimum 80% code coverage
- All critical paths must have tests
```

Sources: [claude_concepts_guide.md:605-696]()

### Personal Workflow Customization

**Scenario:** A developer has personal preferences for how Claude explains concepts.

**Implementation:**
1. Create `~/.claude/CLAUDE.md` with personal preferences
2. Preferences apply across all projects
3. Team standards override when conflicts exist

**Example Personal Memory:**
```markdown
# My Development Preferences

## Communication Style
- Direct explanations with examples
- Visual diagrams for complex concepts
- Code-first, then theory

## Error Handling
I prefer explicit try-catch blocks with meaningful messages.
```

Sources: [claude_concepts_guide.md:767-831]()

### Directory-Specific Rules

**Scenario:** API code has different standards than frontend code.

**Implementation:**
1. Create `./src/api/CLAUDE.md` with API-specific rules
2. Create `./src/frontend/CLAUDE.md` with frontend rules
3. Claude applies appropriate rules based on working directory

**Example Directory Memory:**
```markdown
# API Module Standards

## Request Validation
- Use Zod for schema validation
- Always validate input
- Return 400 with validation errors

## Authentication
- All endpoints require JWT token
- Token expires after 24 hours
```

Sources: [claude_concepts_guide.md:699-764]()

### Memory Updates During Session

Users can request memory updates during a conversation, and Claude will prompt for the appropriate memory file to update.

**Memory Update Interaction Flow**

```mermaid
sequenceDiagram
    participant User
    participant Claude
    participant MemoryFile as CLAUDE.md
    
    User->>Claude: "Remember: prefer React hooks"
    Claude->>User: "Which memory file?<br/>1. Project (./CLAUDE.md)<br/>2. Personal (~/.claude/CLAUDE.md)"
    User->>Claude: "Project memory"
    Claude->>MemoryFile: "Write update to ./CLAUDE.md"
    MemoryFile-->>Claude: "File saved"
    Claude->>Claude: "Reload memory context"
    Claude-->>User: "Memory saved and active!"
```

Sources: [claude_concepts_guide.md:834-859]()

---

## Technical Implementation Details

### Memory File Discovery Algorithm

Claude Code searches for CLAUDE.md files using a bidirectional search pattern:

1. **Upward Search:** From current working directory to filesystem root
2. **Downward Search:** From current working directory into subdirectories
3. **Personal Search:** Check `~/.claude/CLAUDE.md`

**Discovery Algorithm**

```mermaid
graph TD
    Start["Start in CWD:<br/>/project/src/api"]
    
    UpSearch["Search Upward:<br/>/project/src/api/CLAUDE.md<br/>/project/src/CLAUDE.md<br/>/project/CLAUDE.md<br/>/CLAUDE.md"]
    
    DownSearch["Search Downward:<br/>/project/src/api/routes/CLAUDE.md<br/>/project/src/api/models/CLAUDE.md"]
    
    PersonalSearch["Search Personal:<br/>~/.claude/CLAUDE.md"]
    
    Merge["Merge all found files<br/>with priority rules"]
    
    Start --> UpSearch
    Start --> DownSearch
    Start --> PersonalSearch
    
    UpSearch --> Merge
    DownSearch --> Merge
    PersonalSearch --> Merge
```

Sources: [claude_concepts_guide.md:558-572]()

### Memory Loading Performance

Memory files are loaded once at session start, not on every request, minimizing performance impact. Large memory files with many imports are cached to avoid repeated file system operations.

**Performance Characteristics:**

| Operation | When | Impact |
|-----------|------|--------|
| Memory file discovery | Session start | One-time scan |
| Memory file parsing | Session start | One-time parse |
| Memory context merge | Session start | One-time merge |
| Import resolution | Session start | Cached after first load |
| Memory updates | User request | Immediate reload |

Sources: [claude_concepts_guide.md:583-599]()

---

## Best Practices

### Memory File Organization

1. **Keep project memory focused:** Include only team-wide standards, not individual preferences
2. **Use imports for modularity:** Split large memory files into topical documents
3. **Version control project memory:** Commit `CLAUDE.md` to Git for team sharing
4. **Document memory changes:** Use Git commit messages to track why standards changed

### Memory Content Guidelines

1. **Be specific, not verbose:** "Use TypeScript strict mode" not "We prefer TypeScript"
2. **Include examples:** Show code snippets for standards, don't just describe
3. **Organize by topic:** Use clear headings for code style, testing, deployment, etc.
4. **Update regularly:** Keep memory current with actual practices

### Memory Hierarchy Strategy

1. **Personal memory:** Preferences that apply everywhere (communication style, explanation depth)
2. **Project memory:** Standards shared by all team members (code style, testing requirements)
3. **Directory memory:** Module-specific rules that override project defaults (API validation, frontend state management)

Sources: [claude_concepts_guide.md:663-680](), [README.md:664-680]()

---

## Comparison with Alternative Approaches

### Memory vs MCP Protocol

| Aspect | Memory (CLAUDE.md) | MCP Protocol |
|--------|-------------------|--------------|
| **Data Type** | Static context, preferences | Dynamic external data |
| **Update Frequency** | Manual edits | Real-time queries |
| **Persistence** | File-based, indefinite | Query-based, not stored |
| **Use Case** | Team standards, preferences | Live API data, databases |
| **Latency** | Loaded once per session | Query latency per request |

**Decision Guide:**
- Use Memory for: Coding standards, team conventions, project architecture
- Use MCP for: GitHub PR data, database queries, Slack messages

Sources: [claude_concepts_guide.md:1169-1183]()

### Memory vs Slash Commands

| Aspect | Memory | Slash Commands |
|--------|--------|----------------|
| **Invocation** | Automatic (always loaded) | Manual user invocation |
| **Purpose** | Persistent context | One-time actions |
| **Content Type** | Reference information | Executable instructions |
| **Scope** | Session-wide | Command execution only |

**Decision Guide:**
- Use Memory for: Context that should always be available
- Use Slash Commands for: Specific workflows triggered on demand

Sources: [claude_concepts_guide.md:24-208]()

---

## Related Concepts

- **[Memory (CLAUDE.md Files)](#4.1)** - Detailed CLAUDE.md structure and hierarchy
- **[Skills System](#5.1)** - How Skills utilize memory context
- **[Subagents](#5.2)** - How Subagents inherit memory
- **[CLI Interface](#2.1)** - CLI flags for memory loading behavior
- **[MCP Protocol](#6.1)** - Alternative for dynamic external data

---

