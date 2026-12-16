<!-- source: DeepWiki mcp.deepwiki.com · repo ZhangHanDong/harness-engineering-from-cc-to-ai-coding · page 3 Part II — Prompt Engineering: System Prompts as the Control Plane · fetched 2026-11-13 -->

# Part II — Prompt Engineering: System Prompts as the Control Plane

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/src/part2/ch05.md](book/src/part2/ch05.md)
- [book/src/part2/ch06.md](book/src/part2/ch06.md)
- [book/src/part2/ch07.md](book/src/part2/ch07.md)
- [book/src/part2/ch08.md](book/src/part2/ch08.md)

</details>



In Claude Code, the system prompt is not a static string of text; it is a sophisticated **control plane** that governs agent behavior, enforces engineering standards, and optimizes operational costs. This section explores how the codebase treats prompts as a structured architectural component, moving beyond simple "instruction writing" into "harness engineering."

The following chapters detail the lifecycle of a prompt—from its modular construction and cache-optimized delivery to the micro-level constraints embedded within individual tools.

### [Chapter 5 — System Prompt Architecture](#3.1)
This chapter examines the **Sectioned Composition Architecture** used to build the global system prompt. Instead of a monolithic block, Claude Code uses a registry of `SystemPromptSection` objects [restored-src/src/constants/systemPromptSections.ts:10-14](). 

Key architectural features include:
*   **Memoization**: The `systemPromptSection()` factory creates cached sections that only compute once per session, while `DANGEROUS_uncachedSystemPromptSection()` is used for volatile data like MCP instructions [restored-src/src/constants/prompts.ts:513-520]().
*   **Cache Splitting**: The `splitSysPromptPrefix()` function uses the `SYSTEM_PROMPT_DYNAMIC_BOUNDARY` marker [restored-src/src/constants/prompts.ts:114-115]() to divide the prompt into a "Global Static" zone (highly cacheable) and a "Session Dynamic" zone.

For details, see [Chapter 5 — System Prompt Architecture](#3.1).

### [Chapter 6 — Steering Behavior Through Prompts](#3.2)
Claude Code enforces high-level engineering principles by embedding them directly into the prompt text rather than hard-coding them into the logic. This "Prompt-as-Control-Plane" philosophy uses six distinct steering patterns to shape the model's output distribution.

Notable patterns include:
*   **Minimalism Directive**: Explicitly forbidding over-engineering (e.g., "Three similar lines of code is better than a premature abstraction") [restored-src/src/constants/prompts.ts:203]().
*   **Progressive Escalation**: A three-stage protocol—Diagnose, Adjust, then Ask—to prevent the agent from giving up too early or falling into infinite retry loops [restored-src/src/constants/prompts.ts:233]().
*   **Reversibility Awareness**: Teaching the model to calculate the "blast radius" of its actions [restored-src/src/constants/prompts.ts:258]().

For details, see [Chapter 6 — Steering Behavior Through Prompts](#3.2).

### [Chapter 7 — Model-Specific Tuning and A/B Testing](#3.3)
Not all models behave identically. Claude Code includes a sophisticated infrastructure for tuning prompts based on the model version and the user's identity.

*   **Model Launch Checklists**: Using `@[MODEL LAUNCH]` comments as a distributed checklist for engineers when updating to new frontier models [restored-src/src/constants/prompts.ts:117-118]().
*   **Internal Gating**: Features wrapped in `process.env.USER_TYPE === 'ant'` allow Anthropic engineers to test experimental prompts (like Capybara v8 mitigations) before public release [restored-src/src/constants/prompts.ts:617-619]().
*   **Feature Flags**: Integration with GrowthBook for percentage-based rollouts of prompt changes via `tengu_*` flags.

For details, see [Chapter 7 — Model-Specific Tuning and A/B Testing](#3.3).

### [Chapter 8 — Tool Prompts as Micro-Harnesses](#3.4)
While the system prompt sets the "strategy," the tool descriptions (injected into the API's `tools` array) handle the "tactics." Each tool's `prompt()` method acts as a micro-harness.

*   **BashTool**: Implements a "Git Safety Protocol" and a "Tool Preference Matrix" to steer the model away from generic shell commands toward dedicated tools [restored-src/src/tools/BashTool/prompt.ts:281-291]().
*   **FileEditTool**: Enforces a "Read-Before-Edit" constraint, informing the model that the tool will physically error out if the file hasn't been read in the current conversation [restored-src/src/tools/FileEditTool/prompt.ts:4-6]().

For details, see [Chapter 8 — Tool Prompts as Micro-Harnesses](#3.4).

---

### Mapping Prompt Architecture to Code Entities

The following diagram illustrates how the abstract "System Prompt" is physically constructed from various code modules and how it is partitioned for caching.

**Diagram: System Prompt Composition and Cache Partitioning**
```mermaid
graph TD
    subgraph "Natural Language Space (Prompt Content)"
        A["'You are Claude... (Identity)'"]
        B["'Don't create helpers... (Minimalism)'"]
        C["'CLAUDE.md content (Context)'"]
        D["'MCP Server: sqlite-utils (Capabilities)'"]
    end

    subgraph "Code Entity Space (Implementation)"
        A1["getSimpleIntroSection()"]
        B1["getSimpleSystemSection()"]
        C1["loadMemoryPrompt()"]
        D1["getMcpInstructionsSection()"]
        
        REG["STATE.systemPromptSectionCache"]
        SPLIT["splitSysPromptPrefix()"]
    end

    A1 --> A
    B1 --> B
    C1 --> C
    D1 --> D

    A1 & B1 -- "cacheBreak: false" --> REG
    D1 -- "cacheBreak: true" --> REG

    REG --> SPLIT
    SPLIT --> P1["Tier 1: Global Cache (Static)"]
    SPLIT --> P2["Tier 2: Session Cache (Dynamic)"]
    
    style P1 stroke-dasharray: 5 5
    style P2 stroke-dasharray: 5 5
```
**Sources:** [restored-src/src/constants/systemPromptSections.ts:10-85](), [restored-src/src/constants/prompts.ts:114-165](), [restored-src/src/bootstrap/state.ts:203]().

### Tool-Specific Steering Constraints

The relationship between tool definitions and the prompts that constrain them is a core part of the "Harness" design.

**Diagram: Tool-Level Behavior Steering**
```mermaid
graph LR
    subgraph "Tool Definition (Tool.ts)"
        BT["BashTool"]
        FE["FileEditTool"]
    end

    subgraph "Steering Logic (prompt.ts)"
        GCP["getCommitAndPRInstructions()"]
        PRI["getPreReadInstruction()"]
    end

    subgraph "Behavioral Outcome"
        S1["'NEVER push --force'"]
        S2["'Must Read before Edit'"]
    end

    BT --> GCP
    FE --> PRI

    GCP --> S1
    PRI --> S2

    S1 -- "Injected into" --> API["Anthropic API 'tools' field"]
    S2 -- "Injected into" --> API
```
**Sources:** [restored-src/src/tools/BashTool/prompt.ts:42-161](), [restored-src/src/tools/FileEditTool/prompt.ts:1-28](), [restored-src/src/services/claude.ts:350-400]().

---

