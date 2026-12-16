<!-- source: DeepWiki mcp.deepwiki.com · repo hanjuku-kaso/awesome-offline-rl · page 2 Offline Reinforcement Learning · fetched 2026-12-07 -->

# Offline Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page covers the **Offline Reinforcement Learning** section of the `awesome-offline-rl` repository. It explains what offline RL is, describes the structure of the four offline RL sub-sections in `README.md`, and summarizes the algorithmic themes catalogued under each. For background on the repository structure itself (entry format, contribution process), see [Overview](#1). For the companion topic of evaluating and improving policies from logged data without full offline RL training, see [Off-Policy Evaluation and Learning](#3).

---

## What Is Offline Reinforcement Learning?

Offline RL (also called **batch RL**) is the problem of learning a policy exclusively from a **fixed historical dataset** of transitions, without any further interaction with the environment during training.

| Property | Online RL | Offline RL |
|---|---|---|
| Environment access during training | Yes | No |
| Data collection | Adaptive (agent explores) | Fixed (pre-collected) |
| Core challenge | Exploration–exploitation | Distribution shift / OOD actions |
| Common data sources | Simulator rollouts | Human demonstrations, system logs, prior deployments |

The fundamental difficulty is **distributional shift**: the learned policy may query action-values at state–action pairs that are absent from the training dataset, causing value function overestimation and policy degradation. Most methods in this collection address this through some form of conservatism, pessimism, or behavior regularization.

---

## Structure in the Repository

The offline RL papers in `README.md` are organized under four sub-sections. The table below maps each sub-section to its README anchor and approximate line range.

| Sub-section | README Header | Location | Wiki Page |
|---|---|---|---|
| Review / Survey Papers | `#### Offline RL` | [README.md:44-54]() | [Offline RL: Review and Survey Papers](#2.1) |
| Theory / Methods | `### Offline RL: Theory/Methods` | [README.md:80-1312]() | [Offline RL: Theory and Methods](#2.2) |
| Benchmarks / Experiments | `### Offline RL: Benchmarks/Experiments` | [README.md:1314-1390]() | [Offline RL: Benchmarks and Experiments](#2.3) |
| Applications | `### Offline RL: Applications` | [README.md:1392-1646]() | [Offline RL: Applications](#2.4) |

The paper entry format used throughout all four sub-sections is defined at [README.md:11-15]():

```
format:
- [title](paper link) [links]
  - author1, author2, and author3. arXiv/conferences/journals/, year.
```

Sources: [README.md:19-27]()

---

## Diagram: README Section Hierarchy for Offline RL

**README.md Offline RL Section Hierarchy**

```mermaid
graph TD
    README["README.md"]
    PAPERS["## Papers\n[README.md:41]"]
    REVIEWS["### Review/Survey/Position Papers\n[README.md:43]"]
    ORL_REVIEWS["#### Offline RL\n[README.md:44-54]"]
    TM["### Offline RL: Theory/Methods\n[README.md:80-1312]"]
    BE["### Offline RL: Benchmarks/Experiments\n[README.md:1314-1390]"]
    APP["### Offline RL: Applications\n[README.md:1392-1646]"]

    README --> PAPERS
    PAPERS --> REVIEWS
    PAPERS --> TM
    PAPERS --> BE
    PAPERS --> APP
    REVIEWS --> ORL_REVIEWS
```

Sources: [README.md:41-1646]()

---

## Problem Setting

The offline RL problem is formally defined as follows. A fixed dataset `D = {(s, a, r, s')}` is collected under some behavior policy `β`. The learner must extract a policy `π` from `D` alone. Key challenges:

- **Out-of-distribution (OOD) actions**: `π` may select actions not covered by `D`, producing unreliable Q-value estimates.
- **Bootstrapping error amplification**: Bellman updates compound errors from OOD queries.
- **Dataset quality and coverage**: Performance depends heavily on how `β` covered the state–action space.

---

## Algorithmic Taxonomy

The Theory/Methods sub-section ([README.md:80-1312]()) spans papers from 2005 through early 2024. The following diagram maps the major algorithmic families represented in the collection to their defining characteristics.

**Offline RL Algorithm Families in the Collection**

```mermaid
graph LR
    DATASET["Fixed Dataset D"]

    DATASET --> BC["Behavior Constraint\n(BCQ, TD3+BC, BRAC, BEAR)"]
    DATASET --> CONS["Conservative Value Estimation\n(CQL, CSVE, MILDLY-CQL)"]
    DATASET --> MB["Model-Based\n(MOPO, MOReL, COMBO, MBOP)"]
    DATASET --> SEQ["Sequence Modeling\n(Decision Transformer, Trajectory Transformer)"]
    DATASET --> DIFF["Diffusion-Based\n(Diffuser, IDQL, SfBC)"]
    DATASET --> SAFE["Safe / Constrained\n(CPO, COptiDICE, CDT)"]
    DATASET --> MULTI["Multi-Agent\n(AlberDICE, OMAR, ICQL)"]
    DATASET --> META["Meta-RL\n(MAML-offline, FOCAL, MACAW)"]
    DATASET --> O2O["Offline-to-Online\n(IQL, Cal-QL, PEX, AWAC)"]

    BC --> POLICY["Learned Policy π"]
    CONS --> POLICY
    MB --> POLICY
    SEQ --> POLICY
    DIFF --> POLICY
    SAFE --> POLICY
    MULTI --> POLICY
    META --> POLICY
    O2O --> POLICY
```

Sources: [README.md:80-1312]()

---

## Diagram: Key Paper Entries Mapped to README Format Fields

The following diagram shows how the standardized paper entry format (`README.md` lines 11–15) maps to each metadata component, using concrete representative papers as examples.

**Paper Entry Format → Metadata Fields**

```mermaid
graph LR
    ENTRY["Paper Entry\n[README.md:11-15]"]

    ENTRY --> TITLE["Title + Hyperlink\ne.g. Conservative Q-Learning\n[README.md:1227]"]
    ENTRY --> SUPPLINKS["Supplementary Links\ne.g. website, code, blog\n[README.md:1227]"]
    ENTRY --> AUTHORS["Authors\ne.g. Aviral Kumar et al.\n[README.md:1228]"]
    ENTRY --> VENUE["Venue\ne.g. NeurIPS, ICML, arXiv\n[README.md:1228]"]
    ENTRY --> YEAR["Year\ne.g. 2020\n[README.md:1228]"]
```

Sources: [README.md:11-15](), [README.md:1227-1228]()

---

## Sub-section Summaries

### Review and Survey Papers

[README.md:44-54]() lists five foundational survey texts. The most-cited is:

- **"Offline Reinforcement Learning: Tutorial, Review, and Perspectives on Open Problems"** — Levine, Kumar, Tucker, Fu. arXiv, 2020. This is the canonical entry-point reference for the field.
- **"A Survey on Offline Reinforcement Learning: Taxonomy, Review, and Open Problems"** — Prudencio et al. arXiv, 2022. A systematic taxonomy covering problem formulations and method families.

For the full annotated list, see [Offline RL: Review and Survey Papers](#2.1).

Sources: [README.md:44-54]()

---

### Theory and Methods

The largest sub-section, spanning [README.md:80-1312](), contains several hundred papers. Coverage spans:

| Theme | Representative Papers |
|---|---|
| Conservative Q-Learning | CQL [README.md:1227-1228](), IQL [README.md:897-898]() |
| Model-Based Pessimism | MOPO [README.md:1231-1232](), MOReL [README.md:1233-1234](), COMBO [README.md:1089-1090]() |
| Sequence / Transformer Models | Decision Transformer [README.md:1023-1024](), Trajectory Transformer [README.md:1069-1070]() |
| Behavior Constraint | BCQ [README.md:1271-1272](), TD3+BC [README.md:1057-1058](), BEAR [README.md:1269-1270]() |
| Diffusion Policies | Diffuser [README.md:521-522](), IDQL [README.md:285-286]() |
| Safe Offline RL | COptiDICE [README.md:883-884](), VOCE [README.md:435-436]() |
| Offline-to-Online | AWAC [README.md:1169-1170](), Cal-QL [README.md:383-384](), IQL [README.md:897-898]() |
| Distributional Robustness | RAMBO-RL [README.md:797-798](), DROMO [README.md:985-986]() |

For the full annotated list, see [Offline RL: Theory and Methods](#2.2).

Sources: [README.md:80-1312]()

---

### Benchmarks and Experiments

[README.md:1314-1390]() catalogs papers that introduce standardized datasets and evaluation environments. Key entries:

| Name | Description | README Lines |
|---|---|---|
| D4RL | Standard offline RL dataset suite (MuJoCo, AntMaze, Adroit) | [README.md:1385-1386]() |
| RL Unplugged | DeepMind offline benchmark suite | [README.md:1387-1388]() |
| NeoRL | Near real-world offline RL benchmark | [README.md:1361-1362]() |
| d3rlpy | Offline deep RL library with standard comparisons | [README.md:1371-1372]() |
| CORL | Research-oriented offline RL library | [README.md:1331-1332]() |

For the full annotated list, see [Offline RL: Benchmarks and Experiments](#2.3).

Sources: [README.md:1314-1390]()

---

### Applications

[README.md:1392-1646]() covers applied offline RL across many domains. The table below summarizes the application areas represented.

| Domain | Example Papers |
|---|---|
| Robotics / Manipulation | Pre-training for robots [README.md:1503-1504](), Real Robot Challenge [README.md:1433-1434]() |
| Healthcare | Sepsis treatment [README.md:1579-1580](), Blood glucose control [README.md:1529-1530]() |
| Dialogue Systems | CHAI chatbot [README.md:1527-1528](), Human-centric dialog [README.md:1625-1626]() |
| Recommender Systems | Offline RL for RecSys [README.md:1607-1608](), CIRS [README.md:1531-1532]() |
| Autonomous Driving | Safe driving [README.md:1593-1594](), Highway driving [README.md:1535-1536]() |
| Traffic Control | Traffic signal control [README.md:1459-1460](), Road traffic [README.md:1541-1542]() |
| Energy / Industrial | Thermal power [README.md:1587-1588](), EV charging [README.md:1627-1628]() |
| Language Models | RAFT fine-tuning [README.md:1435-1436](), ILQL [README.md:1489-1490]() |

For the full annotated list, see [Offline RL: Applications](#2.4).

Sources: [README.md:1392-1646]()

---

## Relationship to Off-Policy Evaluation

Offline RL and Off-Policy Evaluation (OPE) both operate on fixed logged data, but differ in goal:

```mermaid
graph LR
    DATA["Fixed Dataset D"]

    DATA --> ORL["Offline RL\nGoal: learn π* from D\n[README.md:80-1646]"]
    DATA --> OPE["Off-Policy Evaluation\nGoal: estimate V(π_new) using D\n[README.md:1648+]"]

    ORL -. "uses OPE\nfor model selection" .-> OPE
    OPE -. "gradient of\nestimator yields OPL" .-> ORL
```

The two areas share techniques (importance sampling, pessimism, density ratio estimation) and many papers appear at their intersection. See [Off-Policy Evaluation and Learning](#3) for the OPE/OPL sections.

Sources: [README.md:19-40]()

---

