<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/mcode-stack · page 6 MCode Engineering Notes · fetched 2026-12-14 -->

# MCode Engineering Notes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notes/05-prefix-cache.md](notes/05-prefix-cache.md)
- [notes/README.md](notes/README.md)
- [stacks/ronny/checklists/context-tax.md](stacks/ronny/checklists/context-tax.md)
- [stacks/ronny/skills/context-tax-audit/SKILL.md](stacks/ronny/skills/context-tax-audit/SKILL.md)
- [stacks/ronny/skills/harness-experiment/SKILL.md](stacks/ronny/skills/harness-experiment/SKILL.md)

</details>



The `notes/` column represents technical reflections and engineering notes authored by the MiniMax Code team on the core mechanics of coding agents. Each article in the column addresses a specific architectural constraint or trade-off in agent design, paired directly with runnable skills and plain-text checklists located in `stacks/ronny/` [notes/README.md:1-15]().

As a parent page, this section provides a high-level architectural overview of the engineering notes and their corresponding companion skills. For deep-dive technical explorations, implementation details, and step-by-step guides, refer to the child pages:
- For Notes 01 and 02, see [Notes 01–02: Subagents and Tool Context](#6.1).
- For Notes 03, 04, and 05, see [Notes 03–05: Compaction, Background Bash, Prefix Cache](#6.2).

Sources: [notes/README.md:1-15]()

---

## 6.1 Notes 01–02: Subagents and Tool Context

Notes 01 and 02 explore the outer boundaries of agent resource consumption: how context degrades when scaling subagents indiscriminately, and how expanding a tool catalog bloats per-turn request overhead. 

### Overview of Note 01: Subagents vs. Context Management
Note 01 ("More subagents isn't better: manage context first, then parallelize") establishes that spawning subagents to bypass context limits often backduplicates state, fragments reasoning, and increases overall token costs without raising success rates. Instead, agents must master single-session context hygiene, leveraging skills like `independent-review` and `subagent-split-check` to determine when parallel decomposition is mathematically justified. Changes to agent harness layouts should always be evaluated via controlled experiments (`harness-experiment`) [stacks/ronny/skills/harness-experiment/SKILL.md:1-11]().

### Overview of Note 02: Tool Budgets and PTC
Note 02 ("Too many tools will eat your context: from tool search to PTC") addresses tool definition bloat. Injecting dozens of exhaustive tool schemas into every request drains the context window and degrades instruction-following. This note maps directly to `tool-budget-audit`, which inventories tool definitions and implements dynamic loading strategies.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N1[""SubagentContextTradeoff""]
        N2[""ToolDefinitionBloat""]
    end
    subgraph "CodeEntitySpace"
        S1[""notes/README.md""]
        S2[""stacks/ronny/skills/harness-experiment/SKILL.md""]
        S3[""stacks/ronny/skills/context-tax-audit/SKILL.md""]
    end
    N1 -->|"implementedBy"| S2
    N2 -->|"auditedBy"| S3
    S1 -->|"indexes"| S2
```
*Diagram 1: Mapping Subagent and Tool Constraints to Harness Skills*

For detailed breakdowns of token allocation, subagent delegation thresholds, and tool budgeting mechanics, see [Notes 01–02: Subagents and Tool Context](#6.1).

Sources: [notes/README.md:7-10](), [stacks/ronny/skills/harness-experiment/SKILL.md:1-11]()

---

## 6.2 Notes 03–05: Compaction, Background Bash, Prefix Cache

Notes 03, 04, and 05 address long-running session state, asynchronous process control, and prompt caching efficiency.

### Overview of Notes 03–05
- **Note 03 (Compaction vs. Memory):** Examines how long sessions degrade due to lossy history compaction, advocating for structured handoff documents (`handoff-doc`) and periodic session health audits (`long-session-check`) [notes/README.md:11]().
- **Note 04 (Background Bash):** Analyzes foreground blocking versus asynchronous task delegation for long-running shell commands, mapped to `long-command-check` [notes/README.md:12]().
- **Note 05 (Prefix Cache & Time Injection):** Expl tackles the problem of prompt cache invalidation caused by volatile system injections—most notably, stuffing the current timestamp directly into the system prompt [stacks/ronny/skills/context-tax-audit/SKILL.md:8-16](), [notes/05-prefix-cache.md:1-10]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N3[""PrefixCacheInvalidation""]
        N4[""TimeInjectionConstraint""]
    end
    subgraph "CodeEntitySpace"
        C1[""notes/05-prefix-cache.md""]
        C2[""stacks/ronny/skills/context-tax-audit/SKILL.md""]
        C3[""stacks/ronny/checklists/context-tax.md""]
    end
    N3 -->|"analyzedIn"| C1
    N4 -->|"remediatedBy"| C2
    C2 -->|"enforcedBy"| C3
```
*Diagram 2: Mapping Prefix Cache and Time Injection to Context Tax Audit Skills*

For in-depth discussions on memory compaction strategies, background shell supervision, and prompt prefix optimization, see [Notes 03–05: Compaction, Background Bash, Prefix Cache](#6.2).

Sources: [notes/README.md:11-13](), [notes/05-prefix-cache.md:1-14](), [stacks/ronny/skills/context-tax-audit/SKILL.md:8-16](), [stacks/ronny/checklists/context-tax.md:1-4]()

---

