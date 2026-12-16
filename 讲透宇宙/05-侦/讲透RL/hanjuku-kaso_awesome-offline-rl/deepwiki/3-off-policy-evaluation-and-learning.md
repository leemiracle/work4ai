<!-- source: DeepWiki mcp.deepwiki.com · repo hanjuku-kaso/awesome-offline-rl · page 3 Off-Policy Evaluation and Learning · fetched 2026-12-07 -->

# Off-Policy Evaluation and Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page introduces the Off-Policy Evaluation (OPE) and Off-Policy Learning (OPL) sections of the `awesome-offline-rl` repository as organized in [`README.md`](README.md). These sections catalog research papers addressing how to estimate and optimize the performance of a **target policy** using data collected by a different **behavior policy**, without further environment interaction.

The sub-sections of this topic are covered in detail on the following pages:

- [OPE/OPL: Review and Survey Papers](#3.1)
- [OPE: Contextual Bandits](#3.2)
- [OPE: Reinforcement Learning](#3.3)
- [Off-Policy Learning](#3.4)
- [OPE/OPL: Benchmarks, Experiments, and Applications](#3.5)

For the related but distinct topic of **Offline RL** — which also uses fixed datasets but focuses on training policies via value-based methods and pessimism — see [Offline Reinforcement Learning](#2). For non-paper resources (software, blogs, workshops), see [Resources](#4).

---

## Core Problem Formulation

The OPE/OPL setting is defined by a logged dataset collected under a known or estimable **behavior policy** `π_b`. The practitioner holds:

- A dataset `D = {(x_i, a_i, r_i)}` (context, action, reward triples)
- A **target policy** `π_e` to evaluate (OPE) or a policy class to search over (OPL)

The behavior and target policies differ, so naive averaging of logged rewards is biased. All methods in this section address this distributional mismatch.

### Setting Comparison

| Setting | Decision Horizon | State Transition | Primary Challenge |
|---|---|---|---|
| OPE: Contextual Bandits | Single-step | None (stateless) | Covariate shift, variance |
| OPE: Reinforcement Learning | Sequential | Markovian | Long-horizon credit assignment + distribution shift |
| Off-Policy Learning | Any | Any | Counterfactual optimization variance |

---

## Repository Structure

The OPE/OPL content in [`README.md`](README.md) is split across two structural locations: the Review/Survey section and the Theory/Methods + Benchmarks/Applications sections.

**Relevant line ranges in `README.md`:**

| Section | Location |
|---|---|
| Table of Contents | [README.md:19-39]() |
| Review papers: OPE/OPL | [README.md:56-59]() |
| Theory/Methods header | [README.md:1648]() |
| OPE: Contextual Bandits | [README.md:1649-1778]() |
| OPE: Reinforcement Learning | [README.md:1779+]() |
| Off-Policy Learning | follows RL OPE |
| Benchmarks/Experiments | follows OPL |
| Applications | follows Benchmarks |

### Diagram: OPE/OPL Section Locations in `README.md`

```mermaid
graph TD
    README_FILE["README.md"]

    TOC_SECTION["Table of Contents\nREADME.md:19-39"]
    REVIEW_PAPERS["Review/Survey/Position Papers\nREADME.md:43-79"]
    OPE_REVIEW["Off-Policy Evaluation and Learning Reviews\nREADME.md:56-59"]

    TM_HEADER["Off-Policy Evaluation and Learning: Theory/Methods\nREADME.md:1648"]
    CB_SUBSECTION["Off-Policy Evaluation: Contextual Bandits\nREADME.md:1649-1778"]
    RL_SUBSECTION["Off-Policy Evaluation: Reinforcement Learning\nREADME.md:1779+"]
    OPL_SUBSECTION["Off-Policy Learning\nfollows OPE RL"]

    BENCH_SECTION["Benchmarks/Experiments\nfollows OPL"]
    APPS_SECTION["Applications\nfollows Benchmarks"]

    README_FILE --> TOC_SECTION
    README_FILE --> REVIEW_PAPERS
    REVIEW_PAPERS --> OPE_REVIEW
    README_FILE --> TM_HEADER
    TM_HEADER --> CB_SUBSECTION
    TM_HEADER --> RL_SUBSECTION
    TM_HEADER --> OPL_SUBSECTION
    README_FILE --> BENCH_SECTION
    README_FILE --> APPS_SECTION
```

Sources: [README.md:19-39](), [README.md:56-59](), [README.md:1648-1778]()

---

## Sub-section Summaries

### Review and Survey Papers

A single dedicated OPE/OPL review paper is cataloged in the repository at [README.md:57-58]():

- *A Review of Off-Policy Evaluation in Reinforcement Learning* — Uehara, Shi, and Kallus. arXiv, 2022.

Related reviews covering recommender systems, transformers in RL, and model-based RL also appear nearby [README.md:60-79]() and are documented in [OPE/OPL: Review and Survey Papers](#3.1).

---

### OPE: Contextual Bandits

Documented at [README.md:1649-1778](), this is the largest OPE sub-section, covering the **single-step** decision setting. It spans foundational estimators from 2011 through 2024.

**Representative methodological families:**

| Family | Core Idea | Example Entry |
|---|---|---|
| IPS / IPW | Reweight logged rewards by `π_e(a|x) / π_b(a|x)` | Dudik et al. ICML 2011 [README.md:1774]() |
| Doubly Robust (DR) | IPS + direct model as control variate | Dudik et al. ICML 2011 [README.md:1774]() |
| Slate / Ranking OPE | Handle combinatorial action spaces (slates) | Kiyohara et al. WSDM 2022 [README.md:1678]() |
| Large Action Space | Embedding-based or conjunct-effect decomposition | Saito & Joachims ICML 2022 [README.md:1680]() |
| Distributionally Robust | Minimax regret under covariate shift | Kallus & Zhou ICML 2022 [README.md:1682]() |
| Multiple Logging Policies | Optimal estimation from heterogeneous logs | Kallus et al. ICML 2021 [README.md:1714]() |
| Conformal / Anytime-Valid | Prediction intervals or sequential testing | Taufiq et al. NeurIPS 2022 [README.md:1686]() |
| Self-Normalized IPS (SNIPS) | Normalization to reduce variance | Kuzborskij et al. AISTATS 2021 [README.md:1718]() |

See [OPE: Contextual Bandits](#3.2) for the full catalog.

---

### OPE: Reinforcement Learning

Documented at [README.md:1779+](), this sub-section covers OPE in the **sequential** setting. Estimators here must correct for the full long-horizon distribution shift in state-action visitation.

**Representative methodological families:**

| Family | Core Idea | Example Entry |
|---|---|---|
| FQE (Fitted Q-Evaluation) | Iteratively regress Q-function for target policy | Hao et al. ICML 2021 [README.md:1904]() |
| Marginalized IS (MIS) | Importance weight over state-action occupancy | Pavse & Hanna NeurIPS 2023 [README.md:1786]() |
| DICE / Minimax | Stationary distribution correction via minimax | Uehara et al. NeurIPS 2023 [README.md:1783]() |
| Model-based OPE | Rollout under learned dynamics model | Zhang et al. ICLR 2021 [README.md:1908]() |
| POMDP OPE | OPE under partial observability | Shi et al. ICML 2022 [README.md:1847]() |
| Confounded OPE | Instrumental variable approaches | Xu et al. ICML 2023 [README.md:1792]() |
| Universal OPE | Arbitrary statistics beyond expected return | Chandak et al. NeurIPS 2021 [README.md:1896]() |
| Model Selection via OPE | Using OPE estimators for policy/model selection | Zitovsky et al. ICML 2023 [README.md:1800]() |

See [OPE: Reinforcement Learning](#3.3) for the full catalog.

---

### Off-Policy Learning

OPL uses the same logged datasets not for evaluation but for **policy optimization**. These methods typically embed an OPE estimator (often DR or IPS) inside a policy search objective, e.g., empirical risk minimization over `E_{π_e/π_b}[r]`.

See [Off-Policy Learning](#3.4) for the full catalog.

---

### Benchmarks, Experiments, and Applications

This section catalogs:
- Empirical comparisons of OPE estimators across settings
- Simulation environments and datasets for OPE benchmarking
- Domain-specific applications (recommender systems, healthcare, robotics)

See [OPE/OPL: Benchmarks, Experiments, and Applications](#3.5) for the full catalog.

---

## Methodological Taxonomy

### Diagram: OPE Estimator Families Mapped to `README.md` Sub-sections

```mermaid
graph TD
    OPE_ROOT["Off-Policy Evaluation"]

    CB_NODE["Contextual Bandit OPE\nREADME.md:1649-1778"]
    RL_NODE["RL Sequential OPE\nREADME.md:1779+"]

    DM["Direct Method (DM)\nFit reward model directly"]
    IPS["IPS / IPW\npi_e / pi_b reweighting\nDudik et al. ICML 2011\nREADME.md:1774"]
    DR["Doubly Robust (DR)\nDM + IPS control variate\nDudik et al. ICML 2011\nREADME.md:1774"]
    SNIPS["Self-Normalized IPS\nKuzborskij et al. AISTATS 2021\nREADME.md:1718"]
    SLATE_DR["Cascade / Slate DR\nKiyohara et al. WSDM 2022\nREADME.md:1678"]
    LARGE_ACTION["Large Action Space OPE\nSaito and Joachims ICML 2022\nREADME.md:1680"]
    FQE["FQE: Fitted Q-Evaluation\nHao et al. ICML 2021\nREADME.md:1904"]
    MIS["Marginalized IS\nPavse and Hanna NeurIPS 2023\nREADME.md:1786"]
    DICE["DICE / Minimax\nUehara et al. NeurIPS 2023\nREADME.md:1783"]
    MODELBASED["Model-Based OPE\nZhang et al. ICLR 2021\nREADME.md:1908"]

    OPE_ROOT --> CB_NODE
    OPE_ROOT --> RL_NODE

    CB_NODE --> DM
    CB_NODE --> IPS
    CB_NODE --> DR
    IPS --> SNIPS
    DR --> SLATE_DR
    DR --> LARGE_ACTION

    RL_NODE --> FQE
    RL_NODE --> MIS
    RL_NODE --> DICE
    RL_NODE --> MODELBASED
```

Sources: [README.md:1649-1778](), [README.md:1779-1910]()

---

### Diagram: OPE/OPL and Offline RL in the Offline Learning Pipeline

```mermaid
flowchart LR
    LOGGED_DATA["Logged Dataset D\ncollected by behavior policy pi_b"]

    OPE_CB["OPE: Contextual Bandits\nREADME.md:1649-1778\nIPS, DR, Slate, Embedding methods"]
    OPE_RL["OPE: Reinforcement Learning\nREADME.md:1779+\nFQE, MIS, DICE, Model-based"]
    OPL_NODE["Off-Policy Learning\nCounterfactual risk minimization"]
    OFFLINE_RL_NODE["Offline RL\nREADME.md:80-1312\nCQL, IQL, TD3+BC, Diffusion policies"]

    VALUE_ESTIMATE["Policy Value Estimate\nV_hat(pi_e)"]
    OPTIMIZED_POLICY["Optimized Policy pi_star"]

    LOGGED_DATA --> OPE_CB
    LOGGED_DATA --> OPE_RL
    LOGGED_DATA --> OPL_NODE
    LOGGED_DATA --> OFFLINE_RL_NODE

    OPE_CB --> VALUE_ESTIMATE
    OPE_RL --> VALUE_ESTIMATE
    OPL_NODE --> OPTIMIZED_POLICY
    OFFLINE_RL_NODE --> OPTIMIZED_POLICY

    VALUE_ESTIMATE -.->|"embedded as OPL objective"| OPL_NODE
    VALUE_ESTIMATE -.->|"used for hyperparameter\nselection in offline RL"| OFFLINE_RL_NODE
```

Sources: [README.md:56-59](), [README.md:80-1312](), [README.md:1648-1910]()

---

## Paper Entry Format

All OPE/OPL entries use the same format defined at [README.md:11-15]():

```
- [title](paper link) [supplementary links]
  - author1, author2, and author3. venue, year.
```

Supplementary links include `[code]`, `[video]`, `[website]`, or `[blog]` where available. Examples from this section:

- `[code]` at [README.md:1678]() (Kiyohara et al. WSDM 2022)
- `[code]` and `[video]` at [README.md:1680]() (Saito & Joachims ICML 2022)
- `[code]` at [README.md:1800]() (Zitovsky et al. ICML 2023)

---

## Relationship to Offline RL

OPE/OPL and Offline RL share the constraint of using only fixed historical data, but differ in objectives:

- **OPE** is primarily concerned with *estimation accuracy* of a fixed target policy's value
- **OPL** optimizes a policy directly under a counterfactual risk objective
- **Offline RL** trains a policy end-to-end using value iteration, pessimism, or sequence modeling

Papers that appear at the intersection — such as using OPE for offline RL model selection [README.md:1800]() or using offline RL theory to bound OPE error [README.md:1896]() — may be cataloged in either or both sections depending on their primary contribution.

Sources: [README.md:19-39](), [README.md:56-59](), [README.md:1648-1910]()

---

