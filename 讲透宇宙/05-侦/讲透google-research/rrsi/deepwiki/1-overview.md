<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/rrsi · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/rrsi_overview.png](assets/rrsi_overview.png)

</details>



The purpose of this page is to provide a high-level overview of RRSI (Regularized Recursive Self-Improvement), a framework for searching over LLM agent harnesses against fixed evaluation splits without overfitting [README.md:15-20]. This page introduces core architectural concepts, the repository layout, the `rrsi.py` CLI interface, and links to detailed child pages.

For installation instructions, per-domain virtual environments, and command-line usage, see [Getting Started and CLI](#1.1). For details on directory structures and runtime artifacts under `runs/`, see [Repository Layout and Runtime Artifacts](#1.2).

## Regularized Recursive Self-Improvement Architecture

An LLM agent's capability is largely defined by its harness: prompts, control flow, tools, memory, and context management wrapped around a frozen model [README.md:15-16]. Evolving harnesses against a fixed evolve set often causes severe overfitting, where large in-distribution gains shrink or vanish out of distribution [README.md:16-19]. RRSI maintains an open edit space while regularizing the search trajectory through proposal-side constraints and selection-side filters [README.md:19-30].

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Analysis["Analyst & Digester"]
        NL_Propose["Proposer & Annealed Budget"]
        NL_Critic["Critic Leakage Screen"]
        NL_Eval["Parallel Trial Evaluation"]
        NL_Select["Noise-Adjusted Selection"]
    end

    subgraph "Code Entity Space"
        CE_Analysis["rrsi/analyst.py:digest"]
        CE_Propose["domains/coding/rrsi.json & rrsi/propose.py"]
        CE_Critic["rrsi/critic.py:screen"]
        CE_Eval["rrsi/evaluate.py:aggregate"]
        CE_Select["rrsi/selection.py:select"]
    end

    NL_Analysis -.-> CE_Analysis
    NL_Propose -.-> CE_Propose
    NL_Critic -.-> CE_Critic
    NL_Eval -.-> CE_Eval
    NL_Select -.-> CE_Select
```

Sources: [README.md:15-30](), [README.md:42-54]()

## Repository Layout and Components

The repository is organized into core search machinery, domain-specific adapters, and vendored third-party agent harnesses [README.md:9-36]. 

```mermaid
graph TD
    Root["root"] --> RRSI["rrsi/"]
    Root --> Domains["domains/"]
    Root --> ThirdParty["third_party/"]
    Root --> Assets["assets/"]

    RRSI --> R1["rrsi.py"]
    RRSI --> R2["rrsi/schedule.py"]
    RRSI --> R3["rrsi/evaluate.py"]
    RRSI --> R4["rrsi/history.py"]

    Domains --> D1["domains/coding/"]
    Domains --> D2["domains/workspace/"]
    Domains --> D3["domains/eng/"]

    ThirdParty --> TP1["third_party/archipelago/"]
    ThirdParty --> TP2["third_party/harbor_terminus2/"]
```

Sources: [README.md:9-14](), [README.md:38-55]()

## The `rrsi.py` CLI Interface

The primary entry point for managing search loops, baselines, and evaluation rounds is the `rrsi.py` command-line utility [README.md:83-93]. Every domain shares a common set of subcommands configured via `domains/<name>/rrsi.json` [README.md:83-92].

| Subcommand | Description | Code Reference |
| :--- | :--- | :--- |
| `smoke` | Executes liveness checks (compile, construct, tasks) | [README.md:86]() |
| `baseline` | Evaluates initial harness $H_0$ and seeds frontier | [README.md:87]() |
| `run` | Executes search rounds $0 \dots T-1$ (resumable) | [README.md:88]() |
| `status` | Prints current run status and metrics | [README.md:89]() |
| `readjudicate` | Re-applies selection logic to a stored round | [README.md:92]() |
| `reevaluate` | Re-measures trials after an infrastructure failure | [README.md:92]() |
| `calibrate` | Re-estimates noise variance $\delta$ | [README.md:53]() |

Sources: [README.md:53](), [README.md:83-93]()

## Links to Child Pages

- [Getting Started and CLI](#1.1) — Detailed installation steps, domain-specific virtual environments, environment variable configuration, and full `rrsi.py` subcommand reference.
- [Repository Layout and Runtime Artifacts](#1.2) — Complete directory mapping, inspection of the `runs/<domain>/` artifact tree (`frontier.json`, `jobs/`, `worktrees/`, edit log JSONL), and tracked vs gitignored files.

Sources: [README.md:58-110]()

---

