<!-- source: DeepWiki mcp.deepwiki.com · repo wquguru/harness-books · page 3 Book 2 — Claude Code vs Codex Harness Philosophies · fetched 2026-11-13 -->

# Book 2 — Claude Code vs Codex Harness Philosophies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book1-claude-code/README.md](book1-claude-code/README.md)
- [book1-claude-code/index.md](book1-claude-code/index.md)
- [book2-comparing/chapter-00-reading-map.md](book2-comparing/chapter-00-reading-map.md)
- [book2-comparing/chapter-01-why-this-comparison.md](book2-comparing/chapter-01-why-this-comparison.md)
- [book2-comparing/chapter-08-how-to-choose-or-build.md](book2-comparing/chapter-08-how-to-choose-or-build.md)
- [book2-comparing/locales/en/preface.md](book2-comparing/locales/en/preface.md)

</details>



## Purpose and Scope

Book 2 provides a comparative analysis of two prominent AI coding harnesses: **Claude Code** and **Codex**. While Book 1 treats Claude Code as a single-system specimen to extract general Harness Engineering principles [book2-comparing/chapter-00-reading-map.md:5-15] (), Book 2 performs comparative anatomy [book2-comparing/chapter-00-reading-map.md:7-8] (). Both systems confront the fundamental unreliability of language models [book2-comparing/locales/en/preface.md:7-15] (), but they anchor engineering order in different structural layers: Claude Code relies on runtime discipline and loop continuity [book2-comparing/chapter-00-reading-map.md:32-34], whereas Codex emphasizes explicit, typed control planes and structured instruction fragments [book2-comparing/chapter-00-reading-map.md:26-30].

This parent page outlines the five core comparison axes and structural chapters of Book 2. For detailed technical examinations, refer to the child pages linked below.

- [Two Control Planes](#3.1)
- [Continuity: Loop vs Thread and Rollout](#3.2)
- [Tools, Sandbox and Exec Policy](#3.3)
- [Skills, Hooks and Local Governance](#3.4)
- [Delegation, Verification and State](#3.5)
- [Convergence, Divergence and How to Choose or Build](#3.6)
- [Book 2 Appendices: Source Map and Checklists](#3.7)

Sources: [book2-comparing/chapter-00-reading-map.md:1-92](), [book2-comparing/locales/en/preface.md:1-39]()

---

### Diagram: Harness Philosophy Mapping to Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["DynamicPromptAssembly"]
        B["RuntimeHeartbeat"]
        C["ExplicitControlPlane"]
        D["TypedSubstrate"]
    end

    subgraph "CodeEntitySpace"
        E["prompts.ts / systemPrompt.ts"]
        F["query.ts / toolOrchestration.ts"]
        G["fragment.rs / user_instructions.rs"]
        H["thread_manager / state_db_bridge"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```
Sources: [book2-comparing/chapter-00-reading-map.md:26-36](), [book2-comparing/chapter-01-why-this-comparison.md:36-39]()

---

## 3.1 Two Control Planes

Claude Code operates primarily as a dynamic prompt assembly line, pushing order into runtime prompt construction, context window management, and session state (`prompts.ts`, `systemPrompt.ts`, `claudemd.ts`) [book2-comparing/chapter-00-reading-map.md:26-29]. In contrast, Codex treats control as an explicit, structured layer using instruction fragments, markers, and strict precedence rules (`fragment.rs`, `user_instructions.rs`) [book2-comparing/chapter-00-reading-map.md:30-31]. 

For details, see [Two Control Planes](#3.1).

Sources: [book2-comparing/chapter-00-reading-map.md:26-31](), [book2-comparing/chapter-01-why-this-comparison.md:36-39]()

---

## 3.2 Continuity: Loop vs Thread and Rollout

Maintaining agent continuity across turns represents a core divergence between the two harnesses. Claude Code anchors continuity inside the main query loop (`query.ts`), emphasizing heartbeat discipline and error carryover [book2-comparing/chapter-00-reading-map.md:32-35]. Codex decomposes continuity into explicit state structures (`thread.id`, session indexing, rollouts, and state bridges) to ensure persistence and recoverability [book2-comparing/chapter-00-reading-map.md:32-37].

For details, see [Continuity: Loop vs Thread and Rollout](#3.2).

Sources: [book2-comparing/chapter-00-reading-map.md:32-37]()

---

## 3.3 Tools, Sandbox and Exec Policy

Tool safety and execution boundaries separate runtime interception from static policy enforcement. Claude Code focuses on runtime tool orchestration, approval prompts (`ask`/`allow`/`deny`), and interrupt handling [book2-comparing/chapter-00-reading-map.md:38-41]. Codex relies on rigid tool schemas (`additional_properties=false`) and a dedicated execution policy parser (`execpolicy`) to evaluate rules and decisions deterministically [book2-comparing/chapter-00-reading-map.md:42-43].

For details, see [Tools, Sandbox and Exec Policy](#3.3).

Sources: [book2-comparing/chapter-00-reading-map.md:38-43](), [book2-comparing/chapter-01-why-this-comparison.md:38-42]()

---

## 3.4 Skills, Hooks and Local Governance

Local governance dictates how repositories enforce rules. Claude Code utilizes field memory and `CLAUDE.md` to capture local working conventions [book2-comparing/chapter-00-reading-map.md:44-46]. Codex implements system-skill installations (`install_system_skills`, asset fingerprints) alongside a structured hooks engine capable of intercepting lifecycle events across pre- and post-run paths [book2-comparing/chapter-00-reading-map.md:47-49].

For details, see [Skills, Hooks and Local Governance](#3.4).

Sources: [book2-comparing/chapter-00-reading-map.md:44-49]()

---

## 3.5 Delegation, Verification and State

Multi-agent coordination requires strict lifecycle boundaries. Claude Code implements runtime sub-agent delegation (`spawn_agent`, `send_input`, `wait_agent`, `close_agent`) emphasizing independent verification stages [book2-comparing/chapter-00-reading-map.md:50-53]. Codex manages delegation via typed worker threads and persistent state bridges, avoiding cascading closes and orphan subprocesses.

For details, see [Delegation, Verification and State](#3.5).

Sources: [book2-comparing/chapter-00-reading-map.md:50-54]()

---

## 3.6 Convergence, Divergence and How to Choose or Build

Chapters 7 and 8 synthesize the comparative findings, evaluating the three context-governance paths (working memory vs structured units vs container bloating) and presenting team-shape diagnostics and staged builder checklists [book2-comparing/chapter-00-reading-map.md:83-86, book2-comparing/chapter-08-how-to-choose-or-build.md:52-78]. 

For details, see [Convergence, Divergence and How to Choose or Build](#3.6).

Sources: [book2-comparing/chapter-00-reading-map.md:83-86](), [book2-comparing/chapter-08-how-to-choose-or-build.md:1-108]()

---

### Diagram: Context Governance Three Paths Comparison

```mermaid
graph TD
    subgraph "ContextGovernancePaths"
        X["ClaudeCodeWorkingMemory"]
        Y["CodexStructuredUnits"]
        Z["OpenClawContainerBloat"]
    end

    subgraph "CodeEntitySpace2"
        W1["compact.ts / memory.ts"]
        W2["fragment.rs / thread_manager"]
        W3["bootstrap_files / raw_prompt_dump"]
    end

    X --> W1
    Y --> W2
    Z --> W3
```
Sources: [book2-comparing/chapter-08-how-to-choose-or-build.md:84-88]()

---

## 3.7 Book 2 Appendices: Source Map and Checklists

The final appendix section maps upstream source files to book chapters and provides invariant checklists, token thresholds, and event-ordering rules for custom harness builders [book2-comparing/chapter-00-reading-map.md:90-93].

For details, see [Book 2 Appendices: Source Map and Checklists](#3.7).

Sources: [book2-comparing/chapter-00-reading-map.md:78-92]()

---

