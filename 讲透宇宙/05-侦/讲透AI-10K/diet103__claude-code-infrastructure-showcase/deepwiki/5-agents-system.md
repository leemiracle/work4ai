<!-- source: DeepWiki mcp.deepwiki.com · repo diet103/claude-code-infrastructure-showcase · page 5 Agents System · fetched 2026-11-19 -->

# Agents System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/auto-error-resolver.md](.claude/agents/auto-error-resolver.md)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the agents system: specialized AI task executors that perform complex, multi-step operations beyond what skills and hooks provide. Agents are standalone markdown files that define focused workflows with specific objectives, instructions, and success criteria.

For information about development guidelines and patterns, see [Skills System](#4). For automated event-driven behaviors, see [Hooks System](#3). For the complete error resolution workflow that integrates hooks and agents, see [Error Detection and Resolution Workflow](#9).

---

## What Are Agents?

Agents are specialized AI assistants defined in markdown files located in [.claude/agents/]() that execute complex tasks requiring multiple steps, decision-making, and verification. Unlike skills (which provide reference guidelines) and hooks (which automate responses to events), agents are **invoked explicitly** to perform specific work.

### Key Characteristics

| Characteristic | Description |
|----------------|-------------|
| **Invocation** | `claude --agent <agent-name>` from command line |
| **Structure** | Markdown file with instructions, tools, and success criteria |
| **Scope** | Single focused task (review code, fix errors, generate docs) |
| **State** | Can read from cache files, write results, make multiple edits |
| **Integration** | Standalone or hook-triggered (e.g., via `trigger-build-resolver.sh`) |

### File Structure Pattern

Agents follow a consistent markdown structure:

```
# Agent Name

## Purpose
Clear statement of what this agent does

## Instructions
Step-by-step process the agent should follow

## Tools Available
Which Claude Code tools the agent can use

## Success Criteria
How to verify the task is complete

## Examples (optional)
Sample scenarios or common patterns
```

**Sources:** [README.md:173-190](), [README.md:56-65]()

---

## Agents vs Other Component Types

Understanding how agents differ from other components helps determine when to use each:

| Aspect | Skills | Hooks | Agents | Commands |
|--------|--------|-------|--------|----------|
| **Activation** | Auto-suggested by hooks | Event-triggered (user prompt, tool use, stop) | Manual invocation: `claude --agent` | Manual: `/command-name` |
| **Purpose** | Reference guidelines and patterns | Automate responses to events | Execute complex multi-step tasks | Quick utilities and shortcuts |
| **Scope** | Broad domain knowledge (backend, frontend) | Single event response | Specific objective (review, fix, test) | Single focused action |
| **State** | Read-only reference | Read/write cache files | Read/write files and cache | Varies by command |
| **Customization** | Path patterns in `skill-rules.json` | None for essential, heavy for optional | Hardcoded paths may need updates | Minimal to moderate |
| **Integration Time** | 10 minutes per skill | 15 minutes for essential hooks | 5 minutes per agent | 5 minutes per command |

**Sources:** [README.md:144-199](), Diagram 1 from high-level architecture

---

## Agent Catalog

The repository provides 10 production-tested agents organized by function:

### Review and Planning Agents

| Agent | File | Purpose | Typical Use Case |
|-------|------|---------|------------------|
| `code-architecture-reviewer` | [.claude/agents/code-architecture-reviewer.md]() | Review code for architectural consistency against established patterns | Before merging features to verify layer separation |
| `plan-reviewer` | [.claude/agents/plan-reviewer.md]() | Analyze development plans for completeness and risk | Before starting complex features |
| `refactor-planner` | [.claude/agents/refactor-planner.md]() | Create detailed refactoring strategies with risk assessment | Planning large-scale code reorganization |

### Error Resolution Agents

| Agent | File | Purpose | Typical Use Case |
|-------|------|---------|------------------|
| `auto-error-resolver` | [.claude/agents/auto-error-resolver.md]() | Auto-fix TypeScript errors by reading from `.claude/tsc-cache/` | After Stop event when `trigger-build-resolver.sh` detects errors |
| `frontend-error-fixer` | [.claude/agents/frontend-error-fixer.md]() | Debug and fix frontend-specific errors (React, MUI, state) | Runtime errors in React components |

### Testing and Debugging Agents

| Agent | File | Purpose | Typical Use Case |
|-------|------|---------|------------------|
| `auth-route-tester` | [.claude/agents/auth-route-tester.md]() | Test authenticated API endpoints with proper tokens | Verify protected routes after implementation |
| `auth-route-debugger` | [.claude/agents/auth-route-debugger.md]() | Debug authentication and authorization issues | 401/403 errors or auth middleware problems |

### Documentation and Refactoring Agents

| Agent | File | Purpose | Typical Use Case |
|-------|------|---------|------------------|
| `documentation-architect` | [.claude/agents/documentation-architect.md]() | Generate comprehensive documentation for systems | Document new features or legacy systems |
| `code-refactor-master` | [.claude/agents/code-refactor-master.md]() | Execute complex refactoring operations | Implement refactoring plans with verification |

### Research Agent

| Agent | File | Purpose | Typical Use Case |
|-------|------|---------|------------------|
| `web-research-specialist` | [.claude/agents/web-research-specialist.md]() | Research technical issues using web search | Investigate library updates or unfamiliar errors |

**Sources:** [README.md:173-190](), [.claude/agents/README.md]()

---

## Agent Invocation Patterns

### Manual Invocation

The standard pattern for using agents:

```bash
# From project root
claude --agent agent-name

# Examples
claude --agent code-architecture-reviewer
claude --agent auto-error-resolver
claude --agent auth-route-tester
```

Agents execute in the current working directory and have access to all files in scope.

### Hook-Triggered Invocation

Some agents integrate with hooks for automated execution. The primary example is the error resolution workflow:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Claude as "Claude Code"
    participant Hook as "trigger-build-resolver.sh"
    participant Agent as "auto-error-resolver"
    participant Cache as ".claude/tsc-cache/"
    
    Dev->>Claude: "Hits Stop button"
    Claude->>Hook: "Stop event triggered"
    Hook->>Hook: "Check git status in services"
    
    alt "Uncommitted changes detected"
        Hook->>Claude: "Launch: claude --agent build-error-resolver"
        Claude->>Agent: "Agent starts execution"
        
        Agent->>Cache: "Read last-errors.txt<br/>(error details)"
        Agent->>Cache: "Read affected-repos.txt<br/>(repo list)"
        Agent->>Cache: "Read tsc-commands.txt<br/>(validation commands)"
        
        Agent->>Agent: "Categorize errors<br/>(imports, types, other)"
        Agent->>Agent: "Apply fixes in priority order"
        Agent->>Agent: "Run tsc validation"
        
        Agent-->>Dev: "Report: X errors fixed"
    else "No uncommitted changes"
        Hook-->>Dev: "Skip agent launch"
    end
```

**Diagram: Hook-Triggered Agent Invocation Pattern**

**Sources:** [.claude/hooks/trigger-build-resolver.sh](), [.claude/agents/auto-error-resolver.md:11-36](), Diagram 4 from high-level architecture

---

## Agent Architecture and Data Flow

The following diagram shows how agents fit into the broader system architecture and their interaction with the cache layer:

```mermaid
graph TB
    subgraph "Event Layer"
        UserPrompt["UserPromptSubmit"]
        ToolUse["PostToolUse"]
        Stop["Stop"]
    end
    
    subgraph "Hook Layer"
        SAP["skill-activation-prompt"]
        PTUT["post-tool-use-tracker"]
        TSC["tsc-check.sh"]
        TBR["trigger-build-resolver.sh"]
    end
    
    subgraph "Cache Layer"
        Cache[".claude/tsc-cache/[session_id]/<br/>last-errors.txt<br/>affected-repos.txt<br/>tsc-commands.txt<br/>modified_files.txt"]
    end
    
    subgraph "Agent Layer - 10 Agents"
        direction TB
        BER["auto-error-resolver<br/>(reads cache)"]
        FEF["frontend-error-fixer"]
        CAR["code-architecture-reviewer"]
        RP["refactor-planner"]
        CRM["code-refactor-master"]
        DA["documentation-architect"]
        ART["auth-route-tester"]
        ARD["auth-route-debugger"]
        PR["plan-reviewer"]
        WRS["web-research-specialist"]
    end
    
    subgraph "Manual Invocation"
        DevCmd["Developer runs:<br/>claude --agent <name>"]
    end
    
    UserPrompt --> SAP
    ToolUse --> PTUT
    Stop --> TSC
    Stop --> TBR
    
    PTUT --> Cache
    TSC --> Cache
    TBR --> BER
    
    BER --> Cache
    
    DevCmd --> FEF
    DevCmd --> CAR
    DevCmd --> RP
    DevCmd --> CRM
    DevCmd --> DA
    DevCmd --> ART
    DevCmd --> ARD
    DevCmd --> PR
    DevCmd --> WRS
    DevCmd --> BER
```

**Diagram: Agent System Architecture and Integration Points**

**Sources:** Diagram 2 and Diagram 4 from high-level architecture, [README.md:173-190](), [.claude/agents/auto-error-resolver.md:11-14]()

---

## When to Use Agents

### Decision Matrix

| Scenario | Use Agent? | Which Agent? | Alternative |
|----------|-----------|--------------|-------------|
| Need to review architecture before merge | ✅ Yes | `code-architecture-reviewer` | Manual review |
| TypeScript errors after editing | ✅ Yes (if auto-triggered) | `auto-error-resolver` | Manual fixing |
| Planning major refactoring | ✅ Yes | `refactor-planner` → `code-refactor-master` | Wing it (risky) |
| Testing auth-protected endpoints | ✅ Yes | `auth-route-tester` | Manual curl/Postman |
| Need coding patterns/guidelines | ❌ No | N/A | Use skills instead |
| Want automatic skill suggestions | ❌ No | N/A | Use hooks instead |
| Simple file operations | ❌ No | N/A | Manual editing |
| Documenting new system | ✅ Yes | `documentation-architect` | Manual writing |
| Frontend runtime errors | ✅ Yes | `frontend-error-fixer` | Console debugging |
| Researching library issues | ✅ Yes | `web-research-specialist` | Manual Google search |

### Agent Selection Guidelines

1. **Complexity threshold**: Use agents for tasks requiring >3 steps or multiple file edits
2. **Verification needs**: Use agents when results need validation (testing, error checking)
3. **Pattern matching**: Use agents when similar patterns repeat across codebase
4. **Risk mitigation**: Use review agents before major changes
5. **Time savings**: Use agents when manual work would take >15 minutes

**Sources:** [README.md:56-65](), [README.md:173-190]()

---

## Integration and Customization

### Integrating Agents into Your Project

Agents are the easiest component to integrate:

**Steps:**
1. Copy desired agent file from [.claude/agents/]() to your `.claude/agents/` directory
2. Review agent instructions for hardcoded paths or assumptions
3. Update any project-specific paths (rare - most agents are generic)
4. Test with `claude --agent <agent-name>`

**Time investment:** ~5 minutes per agent

### Common Customization Points

Most agents work without modification, but some may reference:

| Customization Point | Agents Affected | Fix Required |
|---------------------|-----------------|--------------|
| Cache file paths (`~/.claude/tsc-cache/[session_id]/`) | `auto-error-resolver` | Update if cache location differs |
| Service names (frontend, form, email, users, projects, uploads) | `auto-error-resolver` | Update if different service names |
| PM2 log paths | `auto-error-resolver` | Update log file locations |
| Test token sources | `auth-route-tester`, `auth-route-debugger` | Update token acquisition method |
| Documentation templates | `documentation-architect` | Customize output format |

### Best Practices

1. **Start with review agents**: `code-architecture-reviewer` and `plan-reviewer` provide value immediately
2. **Test error agents manually first**: Run `auto-error-resolver` manually before enabling automatic triggering
3. **Customize error categories**: Adjust error prioritization in `auto-error-resolver` for your codebase patterns
4. **Document agent workflows**: Create internal docs for which agent to use in which scenario
5. **Verify agent assumptions**: Check that agents' assumed project structure matches yours

**Sources:** [README.md:286-289](), [README.md:238-261]()

---

## Agent-Specific Details

### auto-error-resolver

The most sophisticated agent, designed to work with the error detection pipeline. See [auto-error-resolver](#5.1) for detailed documentation.

**Key features:**
- Reads error information from `~/.claude/tsc-cache/[session_id]/last-errors.txt`
- Reads affected repositories from `~/.claude/tsc-cache/[session_id]/affected-repos.txt`
- Gets validation commands from `~/.claude/tsc-cache/[session_id]/tsc-commands.txt`
- Categorizes errors: Missing Imports → Type Mismatches → Property Errors
- Uses MultiEdit for batch fixes across multiple files
- Verifies fixes by running the correct tsc command for each repository
- Can check PM2 service logs for runtime errors

**Process flow:**
1. Read cached error information from tsc-cache
2. Analyze errors systematically and group by type
3. Prioritize cascading errors (missing type definitions first)
4. Apply fixes starting with import errors, then type errors
5. Verify each fix by running `tsc` commands from `tsc-commands.txt`
6. Report completion with summary of fixes

**Supported repositories:**
- Frontend: Uses `npx tsc --project tsconfig.app.json --noEmit`
- Backend services (form, email, users, projects, uploads): Use `npx tsc --noEmit`
- Project references: Use `npx tsc --build --noEmit`

**Invocation:**
```bash
# Manual
claude --agent auto-error-resolver

# Automatic (via trigger-build-resolver.sh)
# Launches automatically on Stop if errors detected
```

**Sources:** [.claude/agents/auto-error-resolver.md:1-97]()

### frontend-error-fixer

Specializes in React/MUI/TypeScript frontend issues.

**Handles:**
- Component lifecycle errors
- State management bugs
- MUI theme/styling issues
- TypeScript prop type mismatches
- React hooks violations

**Does not handle:** Backend API errors (use `auto-error-resolver` instead)

**Sources:** [README.md:182]()

### auth-route-tester and auth-route-debugger

Paired agents for authentication workflows:

- **auth-route-tester**: Tests endpoints with valid tokens
- **auth-route-debugger**: Investigates auth failures (401, 403)

**Common workflow:**
1. Implement protected route
2. Run `claude --agent auth-route-tester` to verify success case
3. If failures occur, run `claude --agent auth-route-debugger` to diagnose

**Sources:** [README.md:187-188]()

### code-architecture-reviewer and plan-reviewer

Preventative agents that catch issues before implementation:

- **code-architecture-reviewer**: Checks layer separation, dependency flow, pattern adherence
- **plan-reviewer**: Validates development plans for completeness, identifies risks

**Use before:**
- Merging feature branches
- Starting complex multi-file changes
- Refactoring core systems

**Sources:** [README.md:179](), [README.md:184]()

### refactor-planner and code-refactor-master

Two-phase refactoring workflow:

1. **refactor-planner**: Analyze code, create strategy, identify risks
2. **code-refactor-master**: Execute plan with verification steps

**Sequential usage:**
```bash
# Phase 1: Planning
claude --agent refactor-planner

# Review generated plan, make adjustments

# Phase 2: Execution
claude --agent code-refactor-master
```

**Sources:** [README.md:180](), [README.md:185]()

### documentation-architect

Generates comprehensive system documentation.

**Outputs:**
- Architecture overviews
- Component interaction diagrams
- Data flow documentation
- API reference (if applicable)

**Best for:** New features, legacy systems, onboarding materials

**Sources:** [README.md:181]()

### web-research-specialist

Uses MCP web search to investigate technical issues.

**Common uses:**
- Library version compatibility
- Error message investigation
- Best practice research
- Framework update guidance

**Requires:** MCP server with web search capability configured in `settings.json`

**Sources:** [README.md:186]()

---

## Summary

Agents are specialized task executors that handle complex workflows requiring multiple steps, validation, and decision-making. Unlike skills (which provide reference) and hooks (which automate responses), agents are explicitly invoked to perform focused work.

**Key takeaways:**

1. **10 production-tested agents** covering review, error resolution, testing, and documentation
2. **Standalone design**: Copy agent files, minimal customization needed
3. **Integration options**: Manual invocation or hook-triggered (e.g., `auto-error-resolver`)
4. **Complementary to skills**: Skills provide patterns, agents execute tasks
5. **Time-efficient**: ~5 minutes to integrate, saves hours on complex operations

**Next steps:**
- For detailed error resolution workflow, see [Error Detection and Resolution Workflow](#9)
- For agent-specific deep dive, see [auto-error-resolver](#5.1) and [Other Agents](#5.2)
- For integration instructions, see [Integration Guide](#7)

**Sources:** [README.md:56-65](), [README.md:173-190](), [README.md:286-289](), All high-level system diagrams

---

