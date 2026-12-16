<!-- source: DeepWiki mcp.deepwiki.com · repo wquguru/harness-books · page 2 Book 1 — Harness Engineering: A Design Guide to Claude Code · fetched 2026-11-13 -->

# Book 1 — Harness Engineering: A Design Guide to Claude Code

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book1-claude-code/SUMMARY.md](book1-claude-code/SUMMARY.md)
- [book1-claude-code/_build/honkit/default/src/SUMMARY.md](book1-claude-code/_build/honkit/default/src/SUMMARY.md)
- [book1-claude-code/_build/honkit/en/src/SUMMARY.md](book1-claude-code/_build/honkit/en/src/SUMMARY.md)
- [book1-claude-code/chapter-09-ten-principles.md](book1-claude-code/chapter-09-ten-principles.md)
- [book1-claude-code/locales/en/SUMMARY.md](book1-claude-code/locales/en/SUMMARY.md)
- [book1-claude-code/preface.md](book1-claude-code/preface.md)
- [book2-comparing/chapter-07-convergence-and-divergence.md](book2-comparing/chapter-07-convergence-and-divergence.md)
- [book2-comparing/preface.md](book2-comparing/preface.md)

</details>



## Purpose and Scope

Book 1 establishes the core thesis that models operating in real-world engineering environments cannot be treated as autonomous, fully reliable colleagues [book1-claude-code/preface.md:1-11](). Because terminals, filesystems, and Git histories leave irreversible execution traces, a system must provide structural constraints—a *harness*—around the model [book1-claude-code/preface.md:3-9](). 

This page serves as a high-level overview of Book 1's chapter arc, breaking down how Claude Code transitions from raw LLM outputs to a disciplined, multi-layered engineering system. For granular implementation details, consult the respective child pages linked below.

---

## 2.1 Control Plane and the Query Loop

Chapters 1 through 3 examine the foundational architecture of the agent: why harness engineering is necessary, how system prompts operate as strict behavioral protocols rather than casual personas, and how the `queryLoop` execution heartbeat governs turn flow and state carryover [book1-claude-code/SUMMARY.md:5-7](). Rather than assuming a single-shot completion model, Claude Code relies on continuous state evaluation across iterations [book1-claude-code/preface.md:17-20]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserPrompt"] --> B["SystemPromptControlPlane"]
    end
    subgraph "CodeEntitySpace"
        B --> C["queryLoop"]
        C --> D["turnFlowEngine"]
        D --> E["stateCarryoverStore"]
    end
    C -->| "IterationHeartbeat" | D
    Sources: [book1-claude-code/SUMMARY.md:5-7](), [book1-claude-code/preface.md:17-20]()
```

For details, see [Control Plane and the Query Loop](#2.1).

Sources: [book1-claude-code/SUMMARY.md:5-7](), [book1-claude-code/preface.md:17-20]()

---

## 2.2 Tools, Permissions and Interrupts

Chapter 4 addresses the mechanics of tool orchestration and safety boundaries [book1-claude-code/SUMMARY.md:8-8](). Because executing shell commands and modifying files directly impacts the local environment, tool calls must pass through granular permission decision layers (`allow`, `deny`, `ask`), streaming execution monitors, and robust interrupt handlers [book2-comparing/preface.md:25-27]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ModelToolRequest"] --> B["PermissionPolicyGate"]
    end
    subgraph "CodeEntitySpace"
        B --> C["runToolsDispatcher"]
        C --> D["streamingExecutionEngine"]
        C --> E["interruptHandler"]
    end
    Sources: [book1-claude-code/SUMMARY.md:8-8](), [book2-comparing/preface.md:25-27]()
```

For details, see [Tools, Permissions and Interrupts](#2.2).

Sources: [book1-claude-code/SUMMARY.md:8-8](), [book2-comparing/preface.md:25-27]()

---

## 2.3 Context, Memory, Compaction and Recovery

Chapters 5 and 6 focus on context governance and error resiliency [book1-claude-code/SUMMARY.md:9-10](). Context is treated as a finite budgeting regime combining session memory, `CLAUDE.md` static instructions, and the `compact`/`autocompact` pipeline [book1-claude-code/SUMMARY.md:9-10](). When errors occur—such as token overflow or context limits—the recovery pipeline ensures the session can resume working rather than failing outright [book1-claude-code/chapter-09-ten-principles.md:29-35]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["TokenBudgetExhaustion"] --> B["ContextGovernanceRule"]
    end
    subgraph "CodeEntitySpace"
        B --> C["compactConversationPipeline"]
        C --> D["autocompactTrigger"]
        C --> E["errorRecoveryBranch"]
    end
    Sources: [book1-claude-code/SUMMARY.md:9-10](), [book1-claude-code/chapter-09-ten-principles.md:29-35]()
```

For details, see [Context, Memory, Compaction and Recovery](#2.3).

Sources: [book1-claude-code/SUMMARY.md:9-10](), [book1-claude-code/chapter-09-ten-principles.md:29-35]()

---

## 2.4 Multi-Agent Delegation and Verification

Chapter 7 investigates multi-agent collaboration patterns, emphasizing that scaling agent power requires role separation rather than mere task duplication [book1-claude-code/SUMMARY.md:11-11](). By enforcing a strict boundary where implementers and verifiers are separated, the harness prevents models from self-endorsing their own code changes [book1-claude-code/preface.md:22-24]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["TaskDecompositionGoal"] --> B["CoordinatorDirective"]
    end
    subgraph "CodeEntitySpace"
        B --> C["spawnSubagentLifecycle"]
        C --> D["workerImplementerNode"]
        C --> E["independentVerifierNode"]
    end
    Sources: [book1-claude-code/SUMMARY.md:11-11](), [book1-claude-code/preface.md:22-24]()
```

For details, see [Multi-Agent Delegation and Verification](#2.4).

Sources: [book1-claude-code/SUMMARY.md:11-11](), [book1-claude-code/preface.md:22-24]()

---

## 2.5 Team Landing Practices and Ten Principles

Chapters 8 and 9 translate individual agent interactions into sustainable team engineering workflows [book1-claude-code/SUMMARY.md:12-13](). Key mechanisms include layered `CLAUDE.md` documentation, executable verify commands, `SkillTool` integrations, risk-tiered approval policies, and lifecycle hooks [book1-claude-code/chapter-09-ten-principles.md:45-56](). The book concludes with the ten foundational principles of harness engineering [book1-claude-code/chapter-09-ten-principles.md:9-56]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["TeamWorkflowPolicy"] --> B["LayeredClaudeMdSpec"]
    end
    subgraph "CodeEntitySpace"
        B --> C["SkillToolRegistry"]
        C --> D["hookLifecycleDispatcher"]
        C --> E["verifyCommandRunner"]
    end
    Sources: [book1-claude-code/SUMMARY.md:12-13](), [book1-claude-code/chapter-09-ten-principles.md:45-56]()
```

For details, see [Team Landing Practices and Ten Principles](#2.5).

Sources: [book1-claude-code/SUMMARY.md:12-13](), [book1-claude-code/chapter-09-ten-principles.md:45-56]()

---

## 2.6 Book 1 Appendices: Checklists, Diagram Notes, Source Map

Appendices A through C provide concrete references: Appendix A contains actionable checklists for enforcing constraints [book1-claude-code/SUMMARY.md:14-14](), Appendix B details the underlying runtime diagram notes [book1-claude-code/SUMMARY.md:15-15](), and Appendix C provides the source map linking chapters to the underlying source modules [book1-claude-code/SUMMARY.md:16-16]().

For details, see [Book 1 Appendices: Checklists, Diagram Notes, Source Map](#2.6).

Sources: [book1-claude-code/SUMMARY.md:14-16]()

---

