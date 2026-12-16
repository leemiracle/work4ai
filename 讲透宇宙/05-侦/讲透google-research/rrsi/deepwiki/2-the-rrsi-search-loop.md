<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/rrsi · page 2 The RRSI Search Loop · fetched 2026-11-24 -->

# The RRSI Search Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page provides an overview of the core search loop in **Regularized Recursive Self-Improvement (RRSI)**. Each round of the search loop executes a disciplined cycle to evolve agent harnesses without overfitting to the evaluation split [README.md:15-20](). 

This is a **PARENT page**. For detailed technical implementations, algorithms, and parameter configurations, please refer to the child pages linked in each section below.

---

## 1. The Round Lifecycle Overview

At each round $t$, the RRSI loop advances the incumbent harness $H_t$ through a structured sequence: analyzing past trial traces, proposing structural edits under an annealed budget, screening candidates via regex and LLM critics, evaluating performance across parallel trials, selecting the best candidate using noise-adjusted floors and cost rules, and fast-forwarding the git worktree [README.md:33-53]().

```mermaid
graph TD
    A["Analyze Traces"] --> B["Propose Candidates"]
    B --> C["Critic Screening"]
    C --> D["Parallel Evaluation"]
    D --> E["Selection & Calibration"]
    E --> F["Fast-Forward Worktree"]
    F --> A
```

Sources: [README.md:38-55]()

---

## 2. Sub-Stages of the RRSI Loop

### 2.1 Proposal Side: Analyst, Digester, Proposer
The proposal phase begins by digesting execution traces from previous rounds to identify failure modes and bottlenecks. The proposer then generates candidate modifications governed by an annealed edit budget, an edit history that prevents redrawing falsified hypotheses, and exploration directives for stalled runs [README.md:22-24]().

For deep dives into trace summarization and budget scheduling, see the child page:
* [Proposal Side: Analyst, Digester, Proposer](#2.1)

Sources: [README.md:42-47]()

### 2.2 Screening: Critic and Leakage Control
Before any candidate harness is evaluated on tasks, it undergoes rigorous screening to prevent test set leakage, prompt injection, or logic violations. This includes domain-specific regex denylists and LLM-based code reviews with bounded repair loops [README.md:25-26]().

For details on the critic pattern implementation, see the child page:
* [Screening: Critic and Leakage Control](#2.2)

Sources: [README.md:48-48]()

### 2.3 Evaluation and Aggregation
Candidates passing the critic are deployed across parallel evaluation trials. Per-trial rewards are aggregated, and robustness checks handle missing or invalid runs by assigning zero rewards while maintaining appropriate denominators [README.md:26-27]().

For details on trial aggregation and parallel execution, see the child page:
* [Evaluation and Aggregation](#2.3)

Sources: [README.md:42-49]()

### 2.4 Selection, Guards and Calibration
Once evaluated, candidate scores are weighed against the incumbent using a noise-adjusted floor, token-cost rules, within-band comparison rules, and non-compensatory domain guards. Concurrently, calibration steps estimate performance noise deltas ($\delta$) [README.md:27-29]().

For details on selection mechanics and noise calibration, see the child page:
* [Selection, Guards and Calibration](#2.4)

Sources: [README.md:50-54]()

### 2.5 Git Worktree Orchestration and Driver
The execution infrastructure isolates every candidate in an independent git worktree and branch. The driver coordinates round execution in a resume-safe manner, interfacing with LLM client wrappers and configuration loaders [README.md:35-36]().

For details on worktree isolation and orchestrating drivers, see the child page:
* [Git Worktree Orchestration and Driver](#2.5)

Sources: [README.md:35-36]()

---

