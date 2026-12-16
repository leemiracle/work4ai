<!-- source: DeepWiki mcp.deepwiki.com · repo Piebald-AI/claude-code-system-prompts · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-first-part.md](system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-first-part.md)
- [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-second-part.md](system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-second-part.md)

</details>



This wiki documents the **claude-code-system-prompts** repository, which contains an extracted, versioned collection of all system prompts, agent prompts, tool descriptions, and configuration templates used by Claude Code. The repository serves as both reference documentation and a foundation for customization via the `tweakcc` utility.

**Scope:** This page provides a high-level introduction to Claude Code's modular prompt architecture, the five prompt categories, and how they map to the repository structure. For detailed documentation of specific subsystems, see:
- Agent architecture and delegation: [Agent Architecture](#2.2)
- Tool ecosystem and usage policies: [Tool Ecosystem](#2.3)
- Planning workflows: [Planning System](#3)
- Multi-agent coordination: [Team Coordination and Multi-Agent System](#4)

## What is Claude Code's Modular Prompt Architecture

Claude Code does not use a single monolithic system prompt. Instead, it employs a **modular architecture** where prompts are:

1. **Conditionally loaded** based on context (active mode, available tools, team state) [README.md:46-51]()
2. **Composed dynamically** from 515+ individual prompt strings [README.md:35-37]()
3. **Versioned independently** as discrete markdown files in this repository [README.md:68-70]()
4. **Extracted directly** from Claude Code's compiled JavaScript source [README.md:64-67]()

The modular approach enables:
- **Token budget management** by loading only relevant prompts [README.md:46-56]()
- **Specialized behaviors** through agent-specific prompts [README.md:72-80]()
- **Runtime adaptation** via system reminders injected based on session state [README.md:280-300]()
- **Easy customization** by patching individual prompt files with `tweakcc` [README.md:58-63]()

**Sources:** [README.md:30-67]()

## Five Prompt Categories

Claude Code's prompts are organized into five functional categories:

| Category | Purpose | Example Files | Token Range |
|----------|---------|---------------|-------------|
| **System Prompts** | Core behavioral guidelines, task execution rules, tone/style policies | `system-prompt-doing-tasks-*.md`, `system-prompt-tool-usage-*.md` | 16-1882 tks |
| **Agent Prompts** | Instructions for specialized sub-agents and utilities | `agent-prompt-explore.md`, `agent-prompt-plan-mode-enhanced.md` | 78-3230 tks |
| **Tool Descriptions** | Parameter schemas and usage guidelines for builtin tools | `tool-description-bash-*.md`, `tool-description-edit.md` | 11-2161 tks |
| **Data** | Reference documentation, SDK templates, API catalogs | `data-claude-api-reference-*.md`, `data-agent-sdk-patterns-*.md` | 292-5056 tks |
| **System Reminders** | Dynamic context injected based on runtime state | `system-reminder-plan-mode-is-active-*.md`, `system-reminder-token-usage.md` | 12-1437 tks |

**Sources:** [README.md:68-354]()

## Repository Structure to Prompt Category Mapping

The following diagram maps the five conceptual categories to their actual file paths in the repository:

```mermaid
graph TB
    subgraph Repository["Repository: claude-code-system-prompts"]
        subgraph SystemPromptsDir["./system-prompts/"]
            
            subgraph SystemPromptFiles["System Prompt Files"]
                SPDoingTasks["system-prompt-doing-tasks-*.md<br/>13 files"]
                SPToolUsage["system-prompt-tool-usage-*.md<br/>12 files"]
                SPToneStyle["system-prompt-tone-and-style-*.md<br/>3 files"]
                SPOther["system-prompt-*.md<br/>~30 other files"]
            end
            
            subgraph AgentPromptFiles["Agent Prompt Files"]
                APExplore["agent-prompt-explore.md"]
                APPlan["agent-prompt-plan-mode-enhanced.md"]
                APSecurity["agent-prompt-security-monitor-*.md"]
                APVerify["agent-prompt-verification-specialist.md"]
                APSlash["agent-prompt-*-slash-command.md"]
                APUtils["agent-prompt-*.md<br/>~20 utility agents"]
            end
            
            subgraph ToolDescFiles["Tool Description Files"]
                TDCore["tool-description-readfile.md<br/>tool-description-write.md<br/>tool-description-edit.md"]
                TDBash["tool-description-bash-*.md<br/>50+ bash guidelines"]
                TDTeam["tool-description-teammatetool.md<br/>tool-description-sendmessagetool.md<br/>tool-description-taskcreate.md"]
                TDOther["tool-description-*.md<br/>~20 other tools"]
            end
            
            subgraph DataFiles["Data Files"]
                DataSDK["data-agent-sdk-reference-*.md<br/>data-agent-sdk-patterns-*.md"]
                DataAPI["data-claude-api-reference-*.md"]
                DataCatalog["data-claude-model-catalog.md"]
                DataTemplates["data-session-memory-template.md<br/>data-github-*.md"]
            end
            
            subgraph ReminderFiles["System Reminder Files"]
                SRPlan["system-reminder-plan-mode-is-active-*.md"]
                SRTeam["system-reminder-team-coordination.md"]
                SRFile["system-reminder-file-*.md"]
                SROther["system-reminder-*.md<br/>~30 other reminders"]
            end
            
            subgraph SkillFiles["Skill Files"]
                SkillBuiltin["skill-build-with-claude-api.md<br/>skill-debugging.md<br/>skill-verification-specialist.md"]
                SkillOther["skill-*.md"]
            end
        end
        
        ChangelogFile["CHANGELOG.md<br/>249 versions tracked"]
        ReadmeFile["README.md<br/>Token counts & extraction info"]
    end
    
    SystemPromptFiles --> CategorySP["Category: System Prompts"]
    AgentPromptFiles --> CategoryAP["Category: Agent Prompts"]
    ToolDescFiles --> CategoryTD["Category: Tool Descriptions"]
    DataFiles --> CategoryData["Category: Data"]
    ReminderFiles --> CategorySR["Category: System Reminders"]
    SkillFiles --> CategorySkills["Special: Skills"]
```

**Key observations:**

1. **Granular decomposition**: System prompts are split into focused files like `system-prompt-doing-tasks-read-before-modifying.md` (46 tokens) rather than monolithic blocks [README.md:144]().
2. **Bash tool dominance**: 50+ files define bash tool guidelines, reflecting its complexity and safety requirements [README.md:214-266]().
3. **Agent specialization**: Each sub-agent (Explore, Plan, Security, Verify) has dedicated prompt files [README.md:76-80, 110-112]().
4. **Security Enforcement**: The `Agent Prompt: Security monitor` enforces hard and soft blocks against prompt injection and accidental damage [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-first-part.md:14-21]().

**Sources:** [README.md:72-354](), [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-first-part.md:6-30]()

## Prompt Composition and Runtime Loading

The following diagram illustrates how Claude Code dynamically composes its system prompt from the modular files based on runtime context:

```mermaid
graph LR
    subgraph RuntimeContext["Runtime Context"]
        SessionStart["Session Initialization"]
        UserRequest["User Request"]
        ToolCall["Tool Invocation"]
        StateChange["State Transition"]
    end
    
    subgraph LoadingLogic["Conditional Loading Logic"]
        CheckMode{"Check Mode"}
        CheckTools{"Available Tools"}
        CheckTeam{"Team Active?"}
        CheckPlan{"Plan Mode?"}
    end
    
    subgraph PromptModules["Loaded Prompt Modules"]
        CoreBehavior["Core System Prompts<br/>system-prompt-doing-tasks-*.md"]
        
        AgentModule["Agent Prompt<br/>IF spawning subagent<br/>agent-prompt-explore.md"]
        
        ToolModule["Tool Descriptions<br/>IF tool available<br/>tool-description-bash-*.md"]
        
        DataModule["Data/References<br/>IF context detected<br/>data-claude-api-reference-*.md"]
        
        ReminderModule["System Reminders<br/>IF state active<br/>system-reminder-plan-mode-*.md"]
    end
    
    subgraph ComposedPrompt["Final Composed System Prompt"]
        FinalPrompt["Concatenated Prompt String"]
    end
    
    SessionStart --> CheckMode
    UserRequest --> CheckMode
    ToolCall --> CheckTools
    StateChange --> CheckPlan
    
    CheckMode --> CoreBehavior
    CheckMode -->|auto mode| AutoModePrompt["system-prompt-auto-mode.md"]
    
    CheckTools --> ToolModule
    CheckPlan -->|yes| PlanReminder["system-reminder-plan-mode-is-active-*.md"]
    
    CoreBehavior --> FinalPrompt
    AgentModule --> FinalPrompt
    ToolModule --> FinalPrompt
    DataModule --> FinalPrompt
    ReminderModule --> FinalPrompt
    AutoModePrompt --> FinalPrompt
    PlanReminder --> FinalPrompt
```

**Conditional loading examples:**

- **Plan mode activated**: Loads `system-reminder-plan-mode-is-active-5-phase.md` (1437 tokens) or `system-reminder-plan-mode-is-active-iterative.md` (919 tokens) [README.md:296-297]().
- **Security Monitoring**: The `Security monitor` evaluates the `Assistant`'s proposed actions against a `transcript` before execution [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-first-part.md:25]().
- **Tool-specific guidance**: `Write` and `Edit` tools include read-before-overwrite requirements conditional on the active tool runtime [CHANGELOG.md:24]().

**Sources:** [README.md:46-70](), [CHANGELOG.md:24](), [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-first-part.md:25-30]()

## Extraction and Versioning

The repository maintains historical accuracy through:

1. **Direct extraction**: Prompts are extracted from Claude Code's minified JavaScript using automated scripts [README.md:64-67]().
2. **Version tracking**: [CHANGELOG.md]() documents changes across 249 versions since v2.0.14 [README.md:37]().
3. **Token counting**: Each prompt file is annotated with exact token counts in [README.md]() [README.md:72-354]().
4. **Release synchronization**: Repository updates within minutes of each Claude Code npm release [README.md:39]().

For details on the extraction system, see [Prompt Extraction System](#9.1).

**Sources:** [README.md:37-70](), [CHANGELOG.md:7-45]()

## Token Budget Breakdown

| Category | Always Loaded | Conditional Max | Total Range |
|----------|---------------|-----------------|-------------|
| System Prompts | ~2,000 tks | +3,000 tks | 2,000-5,000 tks |
| Agent Prompts | 0 tks | +3,230 tks (status line setup) | 0-3,230 tks |
| Tool Descriptions | ~1,500 tks | +4,000 tks | 1,500-5,500 tks |
| Data | 0 tks | +10,000 tks | 0-10,000 tks |
| System Reminders | ~500 tks | +2,000 tks | 500-2,500 tks |
| **Total** | **~4,000 tks** | **~22,000 tks** | **4,000-26,000 tks** |

**Sources:** [README.md:68-354]() (token counts from file listings)

## Customization with tweakcc

The modular architecture enables targeted customization:

1. Clone this repository or extract specific prompt files.
2. Modify prompt markdown files (e.g., change `system-prompt-doing-tasks-no-time-estimates.md`).
3. Use `tweakcc` to patch your local Claude Code installation [README.md:58-63]().

For details, see [Configuration and Extensibility](#6).

**Sources:** [README.md:58-63]()

---

