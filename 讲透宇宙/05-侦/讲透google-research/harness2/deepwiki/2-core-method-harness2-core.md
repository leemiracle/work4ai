<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/harness2 · page 2 Core Method (harness2/core) · fetched 2026-11-24 -->

# Core Method (harness2/core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness2/core/recursion.py](harness2/core/recursion.py)
- [harness2/core/schedule.py](harness2/core/schedule.py)
- [tests/test_proposer_failures.py](tests/test_proposer_failures.py)
- [tests/test_requested_mode_resume.py](tests/test_requested_mode_resume.py)
- [tests/test_stage_retry.py](tests/test_stage_retry.py)

</details>



This page provides a high-level overview of the substrate- and benchmark-independent core harnessing method in `harness2/core`. The core engine performs per-task harness adaptation over a component tree, manages execution via two recursion modes under an identical budget, executes blind answer-free selection, and maintains a per-domain experience library [harness2/core/__init__.py:15-19]().

For detailed technical specifications, implementation internals, and advanced configurations, refer to the child pages linked below.

---

### Diagram: Core Method Architecture (Natural Language to Code Entity Space)

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Recursive Harnessing Engine"]
        B["Component Tree"]
        C["Propose-Probe-Compose Loop"]
        D["Experience Library & Ledger"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        E["harness2/core/recursion.py"]
        F["harness2/core/tree.py"]
        G["harness2/core/proposer.py"]
        H["harness2/core/ledger.py"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```
*Sources: [harness2/core/__init__.py:15-19](), [harness2/core/recursion.py:15-20]()*

---

## 2.1. Recursion Modes: Parallel & Sequential

The recursive engine coordinates candidate generation and evaluation through structured phases. It implements a Propose–Probe–Compose loop that schedules rollout phases and improvement stages while handling transport retries and automatic fallbacks to base configurations [harness2/core/recursion.py:15-19](). If a proposal is invalid or fails validation, it receives a single retry before falling back to the current harness state [harness2/core/recursion.py:17-18]().

For deep dives into stage scheduling, concurrency controls, parallel vs. sequential execution paths, and error recovery policies, see [Recursion Modes: Parallel & Sequential](#2.1).

Sources: [harness2/core/recursion.py:15-70]()

---

## 2.2. Harness Tree & Editable Components

Harness configurations are structured as a hierarchical tree (`Tree`) representing the mutable surface area of the agent environment [harness2/core/recursion.py:46-47](). This editable surface encompasses system prompts, guardrails, memory structures, tool guidance, subagents, skills, scripts, and plugins as defined by `SurfaceSpec` [harness2/core/spec.py:29-30]().

For details on the tree structure, tree validation rules, autotriggers, and component schemas, see [Harness Tree & Editable Components](#2.2).

Sources: [harness2/core/recursion.py:41-48](), [harness2/core/spec.py:25-30]()

---

## 2.3. Proposer, Prompts & Selection

Candidate edits are proposed through model channels driven by prompt templates that separate domain work instructions from measurement systems [harness2/core/spec.py:36-44, 90-110](). The engine uses blind, answer-free selection mechanisms to choose the best-performing composite edits without leaking grader verdicts.

For details on channel configurations, prompt interpolation, and selection criteria, see [Proposer, Prompts & Selection](#2.3).

Sources: [harness2/core/spec.py:36-128]()

---

## 2.4. Improvement Harness Library & Ledger

To maintain continuity across runs, the framework utilizes a persistent experience library (`library_store`) to store adopted lessons and successful edits [harness2/core/__init__.py:18](). Run accounting, artifact tracking, and metadata preservation are managed via `ledger.py` and `runmark.py`.

For information on ledger schemas, run accounting, and library persistence, see [Improvement Harness Library & Ledger](#2.4).

Sources: [harness2/core/__init__.py:15-19](), [harness2/core/schedule.py:35-37]()

---

## 2.5. Judging & Reporting

Evaluation and reporting decouple execution from scoring. The core judge processes completed rollouts against benchmark criteria, aggregating data into structured reports and summary views [harness2/core/spec.py:176-189]().

For details on scoring workflows, judge interfaces, and report data flows, see [Judging & Reporting](#2.5).

Sources: [harness2/core/spec.py:176-189]()

---

