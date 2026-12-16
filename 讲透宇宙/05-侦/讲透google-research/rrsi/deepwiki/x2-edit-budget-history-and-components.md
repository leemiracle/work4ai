<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/rrsi · extra page Edit Budget, History and Components · fetched 2026-11-24 -->

# Edit Budget, History and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page details the proposal-side regularization mechanisms in RRSI, which constrain how the search trajectory moves through the open harness edit space without restricting the content of the harnesses themselves [README.md:19-23](). Specifically, it covers the annealed edit budget $b_t$ implemented in `rrsi/schedule.py`, the tracking of edit histories, tried sets, stall flags, and prune sets in `rrsi/history.py`, and the component tagging and structural novelty calculations in `rrsi/components.py` [README.md:42-53]().

Sources: [README.md:19-53]()

---

## 1. Annealed Edit Budget ($b_t$)

The edit budget caps the number of independent edits a single candidate harness may bundle during a round [README.md:22-23](). As the search progresses over rounds $t$, the budget anneals to control the complexity of proposed modifications [README.md:22-23]().

* **Implementation:** Managed by `rrsi/schedule.py` via the `edit_budget` function [README.md:43-43]().
* **Enforcement:** The budget limit is checked and enforced within the proposer's termination logic (`done()`) [README.md:43-43]().

```mermaid
graph TD
    A["RoundIndex_t"] --> B["rrsi/schedule.py:edit_budget"]
    B --> C["AnnealedBudget_b_t"]
    C --> D["ProposerDoneCheck"]
    D --> E["ProposeEdits"]
```

Sources: [README.md:22-23](), [README.md:42-43]()

---

## 2. Edit History, Tried Set, Stall Flag, and Prune Set

To prevent redundant exploration and manage ineffective machinery, RRSI maintains a structured edit history and auxiliary sets [README.md:23-29]() in `rrsi/history.py` [README.md:44-45]().

### History and Tried Set ($T_t$)
* **Data Structure:** Maintained by `rrsi/history.py: History`, recording one JSONL record per edit [README.md:44-44]().
* **Attribution:** Acceptance indicator $a = 1$ is recorded exclusively for edits belonging to the candidate that becomes $H_{t+1}$ [README.md:44-44]().
* **Tried Set ($T_t$):** Tracks attempted hypotheses to ensure falsified hypotheses are not redrawn by the proposer [README.md:23-24]().

### Stall Flag and Exploration Directives
* **Stall Detection:** The `stall_flag` in `rrsi/history.py` monitors recent yield $g_t$ [README.md:45-45]().
* **Exploration Redirects:** When a run stalls, exploration directives force the proposer to target components that have never been exercised [README.md:24-25](). These reserved slots are enforced directly in `rrsi/propose.py` [README.md:45-45]().

### Prune Set ($B_t$)
* **Identification:** `History.prune_set` identifies structural components or machinery that have stopped helping the agent over time [README.md:29-29]().
* **Removal:** The prune set $B_t$ is handed to the proposer alongside accepted machinery to explicitly guide their removal from the candidate harness [README.md:52-52]().

```mermaid
graph TD
    A["EditHistory_L_t"] --> B["rrsi/history.py:History"]
    B --> C["TriedSet_T_t"]
    B --> D["StallFlag_and_Yield"]
    B --> E["PruneSet_B_t"]
    D --> F["rrsi/propose.py"]
    E --> F
```

Sources: [README.md:23-29](), [README.md:44-45](), [README.md:52-52]()

---

## 3. Component Tagging and Novelty

Proposal generation relies on strict structural tagging and novelty metrics defined in `rrsi/components.py` [README.md:47-51]().

### Tagging and Validation
* **Metadata Tags:** Proposers tag each proposed edit with a `component`, a `hypothesis`, and a `diff` [README.md:47-47]().
* **Validation:** `rrsi/components.py` validates these tags directly against the generated git diff to ensure consistency and prevent hallucinated metadata [README.md:47-47]().

### Structural Novelty ($\nu_t$)
* **Definition:** Novelty $\nu_t$ measures structural component types that have never appeared in a winning edit [README.md:51-51]().
* **Component Space ($K_{\text{str}}$):** Evaluated over the set of structural categories $K_{\text{str}} = \{\text{client\_tool}, \text{skill}, \text{memory}, \text{subagent}\}$ [README.md:51-51]().

```mermaid
graph TD
    A["ProposerOutput"] --> B["rrsi/components.py:validate_tags"]
    B --> C["TagValidation"]
    A --> D["rrsi/components.py:novelty"]
    D --> E["StructuralNovelty_nu_t"]
```

Sources: [README.md:47-51]()

---

## 4. System Architecture and Data Flow

The following diagram bridges the natural language concepts of budget annealing, history tracking, and component novelty to their concrete code entities within the `rrsi` codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["AnnealedEditBudget"]
        NL2["TriedSetAndHistory"]
        NL3["StallDetectionAndPruning"]
        NL4["ComponentNoveltyAndTags"]
    end

    subgraph "CodeEntitySpace"
        CE1["rrsi/schedule.py:edit_budget"]
        CE2["rrsi/history.py:History"]
        CE3["rrsi/history.py:prune_set"]
        CE4["rrsi/components.py:novelty"]
        CE5["rrsi/propose.py:done"]
    end

    NL1 --> CE1
    NL1 --> CE5
    NL2 --> CE2
    NL3 --> CE2
    NL3 --> CE3
    NL4 --> CE4
```

Sources: [README.md:42-53]()

---

