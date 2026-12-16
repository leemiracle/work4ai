<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/rrsi · page 5 Glossary · fetched 2026-11-24 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [domains/coding/README.md](domains/coding/README.md)
- [domains/eng/rrsi.json](domains/eng/rrsi.json)

</details>



This page defines key terms and concepts used within the RRSI codebase, providing context, implementation details, and pointers to relevant code sections.

## Harness
A harness refers to the surrounding code, prompts, control flow, tools, memory management, and context management that an LLM agent uses to interact with its environment and solve tasks. It essentially defines the agent's capabilities and behavior. RRSI focuses on evolving these harnesses.
Sources: [README.md:15-18]()

## H_0
`H_0` denotes the initial, frozen starting harness for a given domain. This is the baseline harness from which the RRSI search process begins. These harnesses are typically vendored into the `third_party/` directory.
Sources: [README.md:34](), [domains/coding/README.md:4]()

## Evolve Set
The evolve set is a fixed set of tasks or problems used to evaluate candidate harnesses during the RRSI search. The goal is to improve harness performance on this set without overfitting, which is why out-of-distribution (OOD) evaluations are also performed.
Sources: [README.md:16](), [domains/coding/README.md:3]()

## OOD (Out-of-Distribution)
OOD refers to evaluation on a set of tasks or problems that are distinct from the evolve set. This is crucial for assessing whether improvements on the evolve set generalize to new, unseen scenarios, thereby detecting overfitting.
Sources: [README.md:16](), [domains/coding/README.md:6]()

## Edit Budget `b_t`
The edit budget `b_t` is an annealed parameter that caps the number of independent edits a candidate harness may bundle in a single proposal round. It is enforced during the proposal phase to regularize the search.
Sources: [README.md:22](), [README.md:43]()

## Tried Set `T_t`
The tried set `T_t` is a historical record of all edits that have been proposed and evaluated. This history is used to prevent the proposer from redrawing falsified hypotheses and to guide exploration.
Sources: [README.md:23](), [README.md:44]()

## Stall Flag
The stall flag is a mechanism within the `History` module that indicates if the search has stalled. When a stall is detected, the search is redirected towards components that have not yet been exercised, encouraging exploration.
Sources: [README.md:24](), [README.md:45]()

## Prune Set `B_t`
The prune set `B_t` contains components that have stopped contributing positively to the harness's performance. These components are identified and handed to the proposer, which can then remove them from future candidate harnesses.
Sources: [README.md:29](), [README.md:52]()

## Novelty
Novelty (`nu_t`) refers to structural component types (e.g., `client_tool`, `skill`, `memory`, `subagent`) that have never been part of a winning edit. This concept is used to guide exploration by encouraging the proposer to try new types of components.
Sources: [README.md:24](), [README.md:51]()

## Critic
The critic is a screening mechanism that reviews every candidate harness before it is evaluated. It uses domain-specific regex denylists and LLM-based review with bounded repair to prevent the introduction of undesirable or problematic code.
Sources: [README.md:26](), [README.md:48]()

## Noise-Adjusted Floor
The noise-adjusted floor is a selection criterion that blocks gains within the evaluation variance. A candidate harness must demonstrate an improvement beyond this floor to be considered better than the incumbent, preventing the selection of changes due to random noise.
Sources: [README.md:27](), [README.md:50]()

## Delta / `delta_z`
`delta` represents the noise band, a fixed value per instance in `rrsi.json` that quantifies the evaluation variance. `delta_z` is a multiplier for `delta` used in certain selection rules. `delta` can be re-estimated using the `calibrate` command if set to `null`.
Sources: [README.md:53](), [domains/eng/rrsi.json:10-11]()

## Cost Rule
The cost rule is a selection criterion that requires any added inference tokens (or other computational costs) to be justified by a measured gain in performance. This prevents the selection of more expensive harnesses that do not offer proportional benefits.
Sources: [README.md:27](), [README.md:50]()

## Guards
Guards are non-compensatory domain-specific criteria that a candidate harness must satisfy to be considered valid. For example, in the engineering domain, guards might include limits on valid-rate drop or no-submission rise. If a candidate violates a guard, it is rejected regardless of its score.
Sources: [README.md:54](), [domains/eng/rrsi.json:24-25]()

## Worktree
A git worktree is a separate working directory that shares the same repository with other worktrees but has its own branch and working copy. In RRSI, every candidate harness is drafted, screened, and evaluated within its own git worktree, ensuring isolation and reproducibility.
Sources: [README.md:35-36]()

## `frontier.json`
`frontier.json` is a file located in `runs/<domain>/` that stores the current state of the RRSI search for a given domain. It contains information about the incumbent harness, its performance, and other metadata necessary to resume the search.
Sources: [README.md:86]()

## Harbor Job
In the coding domain, a harbor job refers to the execution of a single task within the harbor framework. Each evaluation round involves multiple harbor jobs, and their results are aggregated to determine the harness's performance.
Sources: [domains/coding/README.md:23]()

## Payload
In the engineering domain, the payload refers to the generated code or design artifact produced by the agent. The quality and validity of this payload are central to the evaluation process.
Sources: [domains/eng/rrsi.json:25]()

## `combined_score`
`combined_score` is a metric used to aggregate various performance indicators into a single score for a harness. While the primary score might be pass rate, `combined_score` can incorporate other factors like valid rate and no-payload rate.
Sources: [domains/eng/rrsi.json:2-3]()

## Valid Rate
The valid rate is a metric, particularly relevant in the engineering domain, that measures the proportion of tasks for which the harness produces a valid output or submission. A significant drop in valid rate can trigger a domain guard.
Sources: [domains/eng/rrsi.json:2-3](), [domains/eng/rrsi.json:24]()

## `EnvResolver`
`EnvResolver` is a component used in the engineering domain to manage and resolve environment variables and dependencies for tasks, particularly during the building of the frontier manifest.

## Withheld Globs
Withheld globs are patterns used to exclude certain files or directories from the initial seed payload when building the EngDesign benchmark. These files are then used for out-of-distribution evaluation.

## Code_exec Jail
The `code_exec` jail is a security mechanism, likely implemented using `bwrap` (bubblewrap), that isolates code execution environments. This prevents potentially malicious or buggy agent-generated code from affecting the host system.

## MCP Gateway
The MCP (Multi-Cloud Platform) gateway is an interface used in the engineering domain to interact with external services or resources, potentially for running evaluations or accessing specific tools.
Sources: [domains/eng/rrsi.json:27]()

### RRSI System Overview
```mermaid
graph TD
    subgraph "RRSI Search Loop"
        A[Harness H_t] --> B{Analyze(H_t, D)};
        B --> C{Propose Edits (b_t, T_t, B_t, novelty)};
        C --> D{Candidate Harness H_c};
        D --> E{Critic (Leakage Control)};
        E --> F{Evaluate (Evolve Set)};
        F --> G{Selection (Noise-Adjusted Floor, Cost Rule, Guards)};
        G --> H{Harness H_{t+1}};
        H --> I{Fast-Forward Git Branch};
        I --> A;
    end

    subgraph "Regularization Mechanisms"
        subgraph "Proposal Side"
            C -- "Edit Budget b_t" --> rrsi_schedule_edit_budget[rrsi/schedule.py:edit_budget()];
            C -- "Tried Set T_t" --> rrsi_history_History[rrsi/history.py:History];
            C -- "Stall Flag" --> rrsi_history_stall_flag[rrsi/history.py:stall_flag];
            C -- "Prune Set B_t" --> rrsi_history_prune_set[rrsi/history.py:prune_set];
            C -- "Novelty nu_t" --> rrsi_components_novelty[rrsi/components.py:novelty];
        end
        subgraph "Selection Side"
            E -- "Critic" --> rrsi_critic_Critic[rrsi/critic.py:Critic];
            G -- "Noise-Adjusted Floor" --> rrsi_selection_selection[rrsi/selection.py];
            G -- "Cost Rule" --> rrsi_selection_selection;
            G -- "Guards" --> Domain_guards[Domain.guards];
            G -- "Delta / delta_z" --> rrsi_calibrate_calibrate[rrsi/calibrate.py];
        end
    end

    subgraph "Code Entities"
        rrsi_schedule_edit_budget;
        rrsi_history_History;
        rrsi_history_stall_flag;
        rrsi_history_prune_set;
        rrsi_components_novelty;
        rrsi_critic_Critic;
        rrsi_selection_selection;
        Domain_guards;
        rrsi_calibrate_calibrate;
        rrsi_analyst_Analyst[rrsi/analyst.py];
        rrsi_propose_Proposer[rrsi/propose.py];
        rrsi_evaluate_aggregate[rrsi/evaluate.py:aggregate()];
        rrsi_gitops_worktree[rrsi/gitops.py];
    end

    B --> rrsi_analyst_Analyst;
    C --> rrsi_propose_Proposer;
    F --> rrsi_evaluate_aggregate;
    I --> rrsi_gitops_worktree;

    style rrsi_schedule_edit_budget fill:#fff,stroke:#333,stroke-width:2px
    style rrsi_history_History fill:#fff,stroke:#333,stroke-width:2px
    style rrsi_history_stall_flag fill:#fff,stroke:#333,stroke-width:2px
    style rrsi_history_prune_set fill:#fff,stroke:#333,stroke-width:2px
    style rrsi_components_novelty fill:#fff,stroke:#333,stroke-width:2px
    style rrsi_critic_Critic fill:#fff,stroke:#333,stroke-width:2px
    style rrsi_selection_selection fill:#fff,stroke:#333,stroke-width:2px
    style Domain_guards fill:#fff,stroke:#333,stroke-width:2px
    style rrsi_calibrate_calibrate fill:#fff,stroke:#333,stroke-width:2px
    style rrsi_analyst_Analyst fill:#fff,stroke:#333,stroke-width:2px
    style rrsi_propose_Proposer fill:#fff,stroke:#333,stroke-width:2px
    style rrsi_evaluate_aggregate fill:#fff,stroke:#333,stroke-width:2px
    style rrsi_gitops_worktree fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [README.md:10-29](), [README.md:43-54]()

### Domain-Specific Components and Jails
```mermaid
graph TD
    subgraph "Coding Domain"
        C1[Harness: harbor_terminus2] --> C2[Harbor Job];
        C2 --> C3[Docker Container];
        C3 --> C4[tmux Session];
        C4 --> C5[Terminal-Bench 2.1 Tasks];
        C5 --> C6[OOD: SWE-bench Verified];
    end

    subgraph "Engineering Domain"
        E1[Harness: harness_eng] --> E2[MCP Gateway];
        E2 --> E3[Code_exec Jail (bwrap)];
        E3 --> E4[EngDesign-Open Tasks];
        E4 --> E5[Payload Generation];
        E5 --> E6[Withheld Globs (OOD)];
        E7[EnvResolver] --> E4;
    end

    subgraph "Workspace Domain"
        W1[Harness: harness_workspace] --> W2[Workspace Driver];
        W2 --> W3[LLM Judge];
        W3 --> W4[Harvey LAB Tasks];
        W4 --> W5[OOD: JobBench, GDPval, APEX-Agents];
    end

    style C1 fill:#fff,stroke:#333,stroke-width:2px
    style C2 fill:#fff,stroke:#333,stroke-width:2px
    style C3 fill:#fff,stroke:#333,stroke-width:2px
    style C4 fill:#fff,stroke:#333,stroke-width:2px
    style C5 fill:#fff,stroke:#333,stroke-width:2px
    style C6 fill:#fff,stroke:#333,stroke-width:2px
    style E1 fill:#fff,stroke:#333,stroke-width:2px
    style E2 fill:#fff,stroke:#333,stroke-width:2px
    style E3 fill:#fff,stroke:#333,stroke-width:2px
    style E4 fill:#fff,stroke:#333,stroke-width:2px
    style E5 fill:#fff,stroke:#333,stroke-width:2px
    style E6 fill:#fff,stroke:#333,stroke-width:2px
    style E7 fill:#fff,stroke:#333,stroke-width:2px
    style W1 fill:#fff,stroke:#333,stroke-width:2px
    style W2 fill:#fff,stroke:#333,stroke-width:2px
    style W3 fill:#fff,stroke:#333,stroke-width:2px
    style W4 fill:#fff,stroke:#333,stroke-width:2px
    style W5 fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [domains/coding/README.md:4](), [domains/coding/README.md:10-11](), [domains/coding/README.md:23](), [domains/eng/rrsi.json:27]()