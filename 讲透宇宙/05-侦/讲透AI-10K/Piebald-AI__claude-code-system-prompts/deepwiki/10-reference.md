<!-- source: DeepWiki mcp.deepwiki.com · repo Piebald-AI/claude-code-system-prompts · page 10 Reference · fetched 2026-11-19 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-first-part.md](system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-first-part.md)
- [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-second-part.md](system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-second-part.md)
- [system-prompts/data-claude-model-catalog.md](system-prompts/data-claude-model-catalog.md)
- [system-prompts/data-tool-use-concepts.md](system-prompts/data-tool-use-concepts.md)

</details>



This section provides comprehensive reference documentation for all system prompt components in Claude Code. The system uses a modular architecture with over 515 distinct prompt strings, each serving a specific purpose in defining agent behavior, tool capabilities, and operational context.

The reference material is organized into four major categories: System Prompts (behavioral guidelines), Tool Descriptions (tool capabilities and constraints), Agent Prompts (specialized sub-agent behaviors), and Data (knowledge base and reference materials). For detailed catalogs of each category, see [System Prompts Reference](#10.1), [Tool Descriptions Reference](#10.2), [Agent Prompts Reference](#10.3), and [Data and Knowledge Base Reference](#10.4).

## Prompt Architecture Overview

Claude Code's system prompt is constructed from five distinct component types, each conditionally loaded based on session context, active features, and user configuration.

```mermaid
graph TB
    subgraph "System Prompt Components"
        SP["System Prompts<br/>~50 modules<br/>Behavioral guidelines"]
        TD["Tool Descriptions<br/>~90 modules<br/>Tool capabilities"]
        AP["Agent Prompts<br/>~35 modules<br/>Sub-agent specs"]
        Data["Data<br/>~30 modules<br/>Knowledge base"]
        SR["System Reminders<br/>~40 modules<br/>Dynamic context"]
    end
    
    SP --> Assembly["Runtime Assembly"]
    TD --> Assembly
    AP --> Assembly
    Data --> Assembly
    SR --> Assembly
    
    Assembly --> Interpolation["Variable Interpolation<br/>Tool names, agent lists, context"]
    Interpolation --> FinalPrompt["Final System Prompt"]
    
    Config["Session Config"] -.->|"Conditional loading"| Assembly
    Context["Session Context"] -.->|"Dynamic values"| Interpolation
    
    style SP fill:none
    style TD fill:none
    style AP fill:none
    style Data fill:none
    style SR fill:none
```

**Sources:** [README.md:46-57]()

## File Organization and Naming Conventions

All prompt modules are stored in the `system-prompts/` directory with systematic naming patterns that identify their category and purpose.

```mermaid
graph LR
    Root["system-prompts/"]
    
    Root --> AP["agent-prompt-*.md<br/>35 files"]
    Root --> Data["data-*.md<br/>30 files"]
    Root --> SP["system-prompt-*.md<br/>50 files"]
    Root --> SR["system-reminder-*.md<br/>40 files"]
    Root --> TD["tool-description-*.md<br/>90 files"]
    Root --> Skill["skill-*.md<br/>8 files"]
    
    AP --> APEx["agent-prompt-explore.md<br/>agent-prompt-plan-mode-enhanced.md<br/>agent-prompt-security-monitor-for-autonomous-agent-actions-first-part.md"]
    
    Data --> DataEx["data-agent-sdk-reference-python.md<br/>data-claude-model-catalog.md<br/>data-tool-use-concepts.md"]
    
    SP --> SPEx["system-prompt-doing-tasks-security.md<br/>system-prompt-tool-usage-reserve-bash.md<br/>system-prompt-output-efficiency.md"]
    
    SR --> SREx["system-reminder-plan-mode-is-active-5-phase.md<br/>system-reminder-team-coordination.md<br/>system-reminder-token-usage.md"]
    
    TD --> TDEx["tool-description-bash-overview.md<br/>tool-description-edit.md<br/>tool-description-teammatetool.md"]
    
    Skill --> SkillEx["skill-verification-specialist.md<br/>skill-create-verifier-skills.md<br/>skill-debugging.md"]
```

**Sources:** [README.md:72-353]()

## Prompt Categories and Distribution

The following table summarizes the distribution of prompt modules across categories as of v2.1.223, their typical token counts, and primary use cases:

| Category | Module Count | Token Range | Primary Purpose | Conditional Loading |
|----------|--------------|-------------|-----------------|---------------------|
| **System Prompts** | ~50 | 16-1882 | Define core behavioral guidelines for task execution, tool usage, tone/style, and security policies | Context-dependent (features, modes, settings) |
| **Tool Descriptions** | ~90 | 11-2161 | Specify tool capabilities, parameters, constraints, and usage policies | Tool availability and session type |
| **Agent Prompts** | ~35 | 78-3230 | Define specialized sub-agent behaviors and delegation workflows | Agent invocation and task complexity |
| **Data** | ~30 | 292-5056 | Provide reference documentation for APIs, SDKs, models, and conceptual knowledge | On-demand based on task domain |
| **System Reminders** | ~40 | 12-1437 | Inject dynamic session context, state, and real-time information | Active features and session state |
| **Skills** | ~8 | 410-5137 | Built-in slash command implementations and specialized workflows | Skill invocation |

**Sources:** [README.md:35-37](), [README.md:70-353]()

## Security and Autonomous Actions

A critical component of the agent architecture is the Security Monitor, which evaluates autonomous actions against a threat model including prompt injection, scope creep, and accidental damage.

```mermaid
graph TD
    subgraph "Security Monitor Architecture"
        Input["Action Input<br/>(Tool Call)"]
        Transcript["Transcript Context<br/>(History + Metadata)"]
        Rules["Security Rules<br/>(HARD/SOFT BLOCK)"]
        Env["Environment Context<br/>(Organization, Trust Slots)"]
    end
    
    Input --> Eval["Monitor Evaluation"]
    Transcript --> Eval
    Rules --> Eval
    Env --> Eval
    
    Eval --> Block["BLOCK<br/>(Injection/Scope/Damage)"]
    Eval --> Allow["ALLOW<br/>(Authorized Developer Action)"]
```

**Sources:** [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-first-part.md:6-22](), [system-prompts/agent-prompt-security-monitor-for-autonomous-agent-actions-second-part.md:6-29]()

## Tool Use and Model Capabilities

Claude Code relies on a robust understanding of tool use concepts and model-specific capabilities to execute tasks efficiently.

| Concept | Description | Reference |
|---------|-------------|-----------|
| **Tool Choice** | Options like `auto`, `any`, `tool`, or `none` to control model behavior | [system-prompts/data-tool-use-concepts.md:50-63]() |
| **Tool Runner** | SDK-level automation for the agentic loop, handling calls and results | [system-prompts/data-tool-use-concepts.md:65-77]() |
| **Model Discovery** | Programmatic retrieval of context windows and feature support | [system-prompts/data-claude-model-catalog.md:10-33]() |
| **Adaptive Thinking** | Model capability for test-time compute scaling (adaptive CoT) | [system-prompts/data-claude-model-catalog.md:78-82]() |

**Sources:** [system-prompts/data-tool-use-concepts.md:50-77](), [system-prompts/data-claude-model-catalog.md:10-82]()

## Navigation

For detailed catalogs of each prompt category:

- **[System Prompts Reference](#10.1)** - Complete listing of behavioral guideline modules
- **[Tool Descriptions Reference](#10.2)** - Comprehensive tool capability specifications  
- **[Agent Prompts Reference](#10.3)** - Specialized sub-agent behavior definitions
- **[Data and Knowledge Base Reference](#10.4)** - Reference documentation and templates

---

