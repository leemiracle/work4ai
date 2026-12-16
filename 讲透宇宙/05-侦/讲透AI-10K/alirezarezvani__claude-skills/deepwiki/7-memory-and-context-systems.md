<!-- source: DeepWiki mcp.deepwiki.com · repo alirezarezvani/claude-skills · page 7 Memory and Context Systems · fetched 2026-11-19 -->

# Memory and Context Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engineering/agent-memory/.claude-plugin/authoring-notes.json](engineering/agent-memory/.claude-plugin/authoring-notes.json)
- [engineering/agent-memory/.claude-plugin/plugin.json](engineering/agent-memory/.claude-plugin/plugin.json)
- [engineering/agent-memory/DESIGN.md](engineering/agent-memory/DESIGN.md)
- [engineering/agent-memory/README.md](engineering/agent-memory/README.md)
- [engineering/agent-memory/agents/cs-memory-curator.md](engineering/agent-memory/agents/cs-memory-curator.md)
- [engineering/agent-memory/commands/cs-memory.md](engineering/agent-memory/commands/cs-memory.md)
- [engineering/agent-memory/hooks/hooks.json](engineering/agent-memory/hooks/hooks.json)
- [engineering/agent-memory/hooks/session_end.py](engineering/agent-memory/hooks/session_end.py)
- [engineering/agent-memory/skills/agent-memory/scripts/memory_promote.py](engineering/agent-memory/skills/agent-memory/scripts/memory_promote.py)
- [engineering/agent-memory/skills/agent-memory/scripts/validate_examples.py](engineering/agent-memory/skills/agent-memory/scripts/validate_examples.py)
- [engineering/memory-engineering/skills/memory-engineering/SKILL.md](engineering/memory-engineering/skills/memory-engineering/SKILL.md)
- [engineering/memory-engineering/skills/memory-engineering/scripts/forgetting_policy_linter.py](engineering/memory-engineering/skills/memory-engineering/scripts/forgetting_policy_linter.py)
- [engineering/memory-engineering/skills/memory-engineering/scripts/memory_architecture_picker.py](engineering/memory-engineering/skills/memory-engineering/scripts/memory_architecture_picker.py)
- [engineering/memory-engineering/skills/memory-engineering/scripts/memory_cost_profiler.py](engineering/memory-engineering/skills/memory-engineering/scripts/memory_cost_profiler.py)
- [engineering/memory-engineering/skills/memory-engineering/scripts/memory_density_auditor.py](engineering/memory-engineering/skills/memory-engineering/scripts/memory_density_auditor.py)

</details>



## Purpose and Scope

The memory and context subsystems provide persistent, tiered, and metabolically regulated knowledge layers for agents operating within the repository. Traditional agent memory models rely on flat, unbounded instruction files (such as root `CLAUDE.md` blocks) that suffer from context bloat, staleness, and false permanence [engineering/agent-memory/DESIGN.md:31-50](). This page offers a high-level parent overview of the repository's advanced memory mechanisms:
- Hierarchical, recurrence-gated agent memory plugins (`engineering/agent-memory`)
- Deterministic memory engineering design and gating scripts (`engineering/memory-engineering`)
- Self-improving loops and context handoff utilities

For full technical depth, refer to the respective child pages: [Agent Memory Plugin (L0–L3)](#7.1), [Memory Engineering and Self-Improving Agents](#7.2), and [Context Handoff and Coaching Tools](#7.3).

---

## 7.1 Agent Memory Plugin (L0–L3)

The agent memory subsystem addresses context bloat by replacing flat memory injection with a four-tier durability ladder:
- **L0:** Raw session transcripts (`.jsonl` logs) [engineering/agent-memory/README.md:18-24]()
- **L1:** Candidate memory atoms extracted via rule-based heuristics [engineering/agent-memory/README.md:18-24]()
- **L2:** Project-scoped context rules injected at session start [engineering/agent-memory/README.md:18-24]()
- **L3:** Stable, cross-project global persona rules [engineering/agent-memory/README.md:18-24]()

Lifecycle hooks orchestrate this system asynchronously or on demand [engineering/agent-memory/hooks/hooks.json:1-39](). `hooks/session_start.py` injects L3 and L2 contexts; `hooks/user_prompt_submit.py` handles L1 recall under strict latency bounds [engineering/agent-memory/hooks/hooks.json:1-39](); and `hooks/session_end.py` asynchronously extracts, redacts, merges, and stages candidate atoms [engineering/agent-memory/hooks/session_end.py:1-24](). Promotion from L1 to L2 requires cross-session recurrence and multi-day spans, enforced deterministically by `memory_promote.py` [engineering/agent-memory/skills/agent-memory/scripts/memory_promote.py:1-26](). Curation is managed via the `/cs:memory` command set and the `cs-memory-curator` agent [engineering/agent-memory/README.md:74-75]().

For deep dives on schemas, hook contracts, constraints, and curation commands, see [Agent Memory Plugin (L0–L3)](#7.1).

### Diagram: Memory Tier Progression to Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["RawTranscripts"] --> B["CandidateAtoms"]
        B --> C["ProjectContext"]
        C --> D["GlobalPersona"]
    end
    subgraph "CodeEntitySpace"
        E["hooks/session_end.py"] --> F["memory_extract.py"]
        F --> G["AtomStore"]
        G --> H["memory_promote.py"]
        H --> I["hooks/session_start.py"]
    end
    A -.-> E
    B -.-> G
    C -.-> I
    D -.-> I
```
Sources: [engineering/agent-memory/README.md:18-24](), [engineering/agent-memory/hooks/hooks.json:1-39](), [engineering/agent-memory/skills/agent-memory/scripts/memory_promote.py:1-26]()

---

## 7.2 Memory Engineering and Self-Improving Agents

Memory engineering treats memory not merely as a storage bucket, but as a system with a metabolism focused on what it forgets [engineering/memory-engineering/skills/memory-engineering/SKILL.md:17-25](). The `memory-engineering` skill provides stdlib-only Python tools that price memory systems, architecture options, density, and forgetting policies [engineering/memory-engineering/skills/memory-engineering/SKILL.md:14-25]().

Key tooling modules include:
- `memory_architecture_picker.py`: Evaluates memory paradigms (`long_context`, `flat_rag`, `structured_rag`, `agentic`) against design constraints without relying on external LLM calls [engineering/memory-engineering/skills/memory-engineering/scripts/memory_architecture_picker.py:1-35]().
- `memory_cost_profiler.py`: Splits costs between construction and query phases, calculating cost per correct answer and amortization ratios [engineering/memory-engineering/skills/memory-engineering/scripts/memory_cost_profiler.py:1-22]().
- `forgetting_policy_linter.py`: Enforces strict non-negotiable gates—specifically **F1** (explicit forgetting rule) and **F4** (contradictions must be surfaced to a human, never auto-merged) [engineering/memory-engineering/skills/memory-engineering/scripts/forgetting_policy_linter.py:1-31]().
- `memory_density_auditor.py`: Classifies memory records into `FACT`, `SKILL`, `LOG`, or `PROSE` to eliminate low-density noise [engineering/memory-engineering/skills/memory-engineering/scripts/memory_density_auditor.py:1-28]().

For implementation details on memory-engineering scripts and self-improving feedback loops, see [Memory Engineering and Self-Improving Agents](#7.2).

### Diagram: Memory Engineering Lenses to Audit Scripts

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        J["StanfordCostLens"] --> K["CostProfilerScript"]
        L["ArchitecturalChoiceLens"] --> M["ArchitecturePickerScript"]
        N["MetabolismAndForgettingLens"] --> O["ForgettingLinterScript"]
        P["KnowledgeDensityLens"] --> Q["DensityAuditorScript"]
    end
    subgraph "CodeEntitySpace"
        K --> R["memory_cost_profiler.py"]
        M --> S["memory_architecture_picker.py"]
        O --> T["forgetting_policy_linter.py"]
        Q --> U["memory_density_auditor.py"]
    end
```
Sources: [engineering/memory-engineering/skills/memory-engineering/SKILL.md:27-35](), [engineering/memory-engineering/skills/memory-engineering/scripts/memory_cost_profiler.py:1-22](), [engineering/memory-engineering/skills/memory-engineering/scripts/memory_architecture_picker.py:1-35](), [engineering/memory-engineering/skills/memory-engineering/scripts/forgetting_policy_linter.py:1-31](), [engineering/memory-engineering/skills/memory-engineering/scripts/memory_density_auditor.py:1-28]()

---

## 7.3 Context Handoff and Coaching Tools

To maintain continuity across tool boundaries and distinct sessions, the repository implements specialized context handoff plugins (`engineering/handoff`, `productivity/handoff`) equipped with robust redaction linters and hook architectures [engineering/agent-memory/DESIGN.md:85-91](). Complementing these are compression and optimization strategies such as caveman/grill-me compression protocols, claude-coach prompt rating engines, collaboration-proof session evidence validators, and the `skillopt-sleep` background optimization loops [engineering/agent-memory/DESIGN.md:58-70]().

For a complete breakdown of handoff mechanics, compression workflows, and background optimization scripts, see [Context Handoff and Coaching Tools](#7.3).

---
Sources: [engineering/agent-memory/DESIGN.md:58-91]()

---

