<!-- source: DeepWiki mcp.deepwiki.com · repo hanjuku-kaso/awesome-offline-rl · page 4 Resources · fetched 2026-12-07 -->

# Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page describes the non-paper resources in the `awesome-offline-rl` repository. These resources complement the paper catalog by pointing to runnable implementations, informal explanations, community events, and recorded learning materials relevant to offline RL and off-policy evaluation.

For paper-based content, see the [Offline Reinforcement Learning](#2) and [Off-Policy Evaluation and Learning](#3) pages. This page covers everything in the repository **outside** the Papers section: the Open Source Software/Implementations section, the Blog/Podcast section, the Related Workshops section, and the Tutorials/Talks/Lectures section, as organized in [README.md:34-39]().

---

## Structure of the Resources Section

The repository organizes resources into four distinct categories under the main `README.md` table of contents.

**Taxonomy of the Resources Section in `README.md`**

```mermaid
graph TD
  README["README.md"]
  OSS["Open Source Software /\nImplementations"]
  BLOG["Blog / Podcast"]
  WORKSHOPS["Related Workshops"]
  TUTORIALS["Tutorials / Talks / Lectures"]

  BLOG --> BLOG_BLOG["Blog"]
  BLOG --> BLOG_PODCAST["Podcast"]

  README --> OSS
  README --> BLOG
  README --> WORKSHOPS
  README --> TUTORIALS
```

Sources: [README.md:19-39]()

---

## 4.1 Open Source Software and Implementations

This section of the repository catalogs publicly available libraries, datasets, and tools that implement or support offline RL and OPE methods. Implementations are also referenced inline throughout the Papers section using `[[code]]`, `[[software]]`, and `[[dataset]]` annotation tags.

### Key Software Implementations

The following table summarizes notable codebases referenced directly in the `README.md` paper entries. Each row cites the inline reference where the link appears.

| Tool / Library | GitHub Path (as referenced) | Role | Source Line |
|---|---|---|---|
| `d3rlpy` | `github.com/takuseno/d3rlpy` | General offline deep RL library | [README.md:1371-1372]() |
| `CORL` | `github.com/corl-team/CORL` | Research-oriented offline RL library | [README.md:1331-1332]() |
| `D4RL` | `github.com/rail-berkeley/d4rl` | Benchmark datasets for offline RL | [README.md:1385-1386]() |
| `RLDS` | `github.com/google-research/rlds` | RL dataset generation and sharing | [README.md:1379-1380]() |
| `dice_rl` | `github.com/google-research/dice_rl` | DICE-based OPE software | [README.md:1167]() |
| `CQL` | `github.com/aviralkumar2907/CQL` | Conservative Q-Learning implementation | [README.md:1227-1228]() |
| `BEAR` | `github.com/aviralkumar2907/BEAR` | Bootstrapping error reduction for offline RL | [README.md:1269-1270]() |
| `MOPO` | `github.com/tianheyu927/mopo` | Model-based offline policy optimization | [README.md:1231-1232]() |
| `neorl` | `agit.ai/Polixir/neorl` | Near real-world offline RL benchmark | [README.md:1361-1362]() |
| `exorl` | `github.com/denisyarats/exorl` | Exploratory data for offline RL | [README.md:1349-1350]() |
| `rl_unplugged` | `github.com/deepmind/deepmind-research/tree/master/rl_unplugged` | Offline RL benchmark suite | [README.md:1387-1388]() |
| `PLAS` | `github.com/Wenxuan-Zhou/PLAS` | Latent action space offline RL | [README.md:1253-1254]() |
| `COG` | `github.com/avisingh599/cog` | Connecting new skills to past experience | [README.md:1249-1250]() |
| `OfflineRL` | `github.com/ml-jku/OfflineRL` | Dataset characteristics study codebase | [README.md:1373-1374]() |
| `RL4RS` | `github.com/fuxiAIlab/RL4RS` | Real-world RL recommender benchmark | [README.md:1559-1560]() |
| `HyQ` | `github.com/yudasong/HyQ` | Hybrid offline+online RL | [README.md:551-552]() |
| `vip` | `github.com/facebookresearch/vip` | Visual reward and representation pre-training | [README.md:537-538]() |
| `PTR` | `github.com/Asap7772/PTR` | Pre-training for robots with offline RL | [README.md:1503-1504]() |
| `POR` | `github.com/ryanxhr/POR` | Policy-guided imitation for offline RL | [README.md:823-824]() |
| `MCAC` | `github.com/albertwilcox/mcac` | Monte Carlo augmented actor-critic | [README.md:773-774]() |
| `CIRS` | `github.com/chongminggao/CIRS-codes` | Counterfactual interactive recommender | [README.md:1531-1532]() |
| `EGPO` | `github.com/decisionforce/EGPO` | Expert-guided policy optimization | [README.md:1593-1594]() |
| `cwbc` | `github.com/tung-nd/cwbc` | Conservative behavioral cloning | [README.md:659-660]() |
| `offline-glucose` | `github.com/hemerson1/offline-glucose` | Offline RL for blood glucose control | [README.md:1529-1530]() |
| `DCUR` | `github.com/DanielTakeshi/DCUR` | Data curriculum for RL teaching | [README.md:983-984]() |
| `RC-OfflineRL` | `github.com/JayanthRR/RC-OfflineRL` | Resource-constrained offline RL | [README.md:977-978]() |
| `CUSUM-RL` | `github.com/limengbinggz/CUSUM-RL` | RL in nonstationary environments | [README.md:743-744]() |
| `rgb_stacking` | `github.com/deepmind/rgb_stacking` | Robotic stacking with offline RL | [README.md:929-930]() |

### Key OPE-Specific Tools

| Tool | GitHub Path | Role | Source Line |
|---|---|---|---|
| `MultipleLoggers` | `github.com/CausalML/MultipleLoggers` | OPE from multiple logging policies | [README.md:1714-1715]() |
| `NaturalStochasticOPE` | `github.com/CausalML/NaturalStochasticOPE` | Efficient OPE for stochastic policies | [README.md:1217-1218]() |
| `wsdm2022-cascade-dr` | `github.com/aiueola/wsdm2022-cascade-dr` | Doubly robust OPE for ranking | [README.md:1678-1679]() |
| `icml2022-mips` | `github.com/usaito/icml2022-mips` | OPE for large action spaces via embeddings | [README.md:1680-1681]() |
| `SBV` | `github.com/jzitovsky/SBV` | Bellman error-based offline model selection | [README.md:1800-1801]() |
| `CausalMARL` | `github.com/RunzheStat/CausalMARL` | Multi-agent RL framework for OPE | [README.md:1886-1887]() |
| `oef` | `github.com/SecurityGames/oef` | Offline equilibrium finding | [README.md:1353-1354]() |

**Software Implementation Categories and Notable Examples**

```mermaid
graph LR
  subgraph "Offline RL Libraries"
    D3RLPY["d3rlpy\n(takuseno/d3rlpy)"]
    CORL_LIB["CORL\n(corl-team/CORL)"]
  end

  subgraph "Algorithm Implementations"
    CQL_CODE["CQL\n(aviralkumar2907/CQL)"]
    BEAR_CODE["BEAR\n(aviralkumar2907/BEAR)"]
    MOPO_CODE["MOPO\n(tianheyu927/mopo)"]
    PLAS_CODE["PLAS\n(Wenxuan-Zhou/PLAS)"]
  end

  subgraph "Datasets and Benchmarks"
    D4RL_CODE["D4RL\n(rail-berkeley/d4rl)"]
    RLDS_CODE["RLDS\n(google-research/rlds)"]
    NEORL_CODE["neorl\n(Polixir/neorl)"]
    RLUNPLUGGED["rl_unplugged\n(deepmind-research)"]
  end

  subgraph "OPE Tools"
    DICE_CODE["dice_rl\n(google-research/dice_rl)"]
    MIPS_CODE["icml2022-mips\n(usaito/icml2022-mips)"]
    MULTI_LOG["MultipleLoggers\n(CausalML/MultipleLoggers)"]
  end

  D3RLPY -->|"wraps"| CQL_CODE
  D3RLPY -->|"wraps"| BEAR_CODE
  D4RL_CODE -->|"used by"| CQL_CODE
  D4RL_CODE -->|"used by"| MOPO_CODE
```

Sources: [README.md:1167](), [README.md:1227-1228](), [README.md:1231-1232](), [README.md:1253-1254](), [README.md:1269-1270](), [README.md:1331-1332](), [README.md:1371-1372](), [README.md:1379-1380](), [README.md:1385-1386](), [README.md:1387-1388](), [README.md:1361-1362](), [README.md:1680-1681](), [README.md:1714-1715]()

---

## 4.2 Blogs, Podcasts, Workshops, and Tutorials

This section covers informal and educational resources. Specific blog and podcast links are also embedded inline within paper entries in the Papers section of the README, using `[[blog]]` and `[[podcast]]` annotation tags.

### Blogs

Several blog posts are referenced directly in paper entries. The Berkeley AI Research (BAIR) blog is the most heavily cited source for accessible offline RL write-ups.

| Post Topic | URL Pattern | Associated Paper Entry |
|---|---|---|
| AWAC: Offline datasets for online RL | `bair.berkeley.edu/blog/2020/09/10/awac/` | [README.md:1169]() |
| DisCor: Distribution correction | `bair.berkeley.edu/blog/2020/03/16/discor/` | [README.md:1221]() |
| CQL and COG: Offline RL | `bair.berkeley.edu/blog/2020/12/07/offline/` | [README.md:1227](), [README.md:1249]() |
| BEAR: Stabilizing off-policy Q-learning | `bair.berkeley.edu/blog/2019/12/05/bear/` | [README.md:1269]() |
| D4RL datasets | `bair.berkeley.edu/blog/2020/06/25/D4RL/` | [README.md:1385]() |
| Optimistic perspective on offline RL | `ai.googleblog.com/2020/04/an-optimistic-perspective-on-offline.html` | [README.md:1619]() |
| Stacking robots (DeepMind) | `deepmind.com/blog/article/stacking-our-way-to-more-general-robots` | [README.md:929]() |

Sources: [README.md:929](), [README.md:1169](), [README.md:1221](), [README.md:1227](), [README.md:1249](), [README.md:1269](), [README.md:1385](), [README.md:1619]()

### Podcasts

Podcast episodes are referenced inline with `[[podcast]]` tags in relevant paper entries.

| Podcast | Episode Topic | Associated Paper Entry |
|---|---|---|
| TWIML AI (`twimlai.com`) | MOReL: Model-based offline RL | [README.md:1233]() |
| TalkRL (`talkrl.com`) | DeepThermal with Xianyuan Zhan | [README.md:1587]() |

Sources: [README.md:1233](), [README.md:1587]()

### Related Workshops

The repository includes a dedicated section listing academic workshops at major ML/AI conferences related to offline RL and off-policy evaluation. These are listed in the README under the `Related Workshops` heading per the table of contents at [README.md:38]().

### Tutorials, Talks, and Lectures

Video resources including conference talks, YouTube lectures, and tutorial presentations are cataloged under the `Tutorials/Talks/Lectures` heading [README.md:39](). Individual paper entries throughout the README also link to associated talks and videos using `[[video]]` and `[[talk]]` annotation tags.

Notable video links embedded in paper entries include:

| Topic | URL Pattern | Source Line |
|---|---|---|
| Is Pessimism Provably Efficient for Offline RL? | `youtube.com/watch?v=vCQsZ5pzHPk` | [README.md:1107]() |
| Bridging offline RL and imitation learning | `youtube.com/watch?v=T1Am0bGzH4A` | [README.md:1071]() |
| Bellman-consistent pessimism for offline RL | `youtube.com/watch?v=g_yD6Yw8MLQ` | [README.md:1095]() |
| Exponential lower bounds for batch RL | `youtube.com/watch?v=YktnEdsxYfc` | [README.md:1127]() |
| Model-based offline planning | `youtube.com/watch?v=nxGGHdZOFts` | [README.md:1133]() |
| Offline RL fundamentals | `youtube.com/watch?v=FkkphMeFapg` | [README.md:1145]() |
| Near-optimal offline RL | `youtube.com/watch?v=uOIvo1wQ_RQ` | [README.md:1029]() |
| Offline RL: Fundamental barriers | `youtu.be/QS2xVHgBg-k` | [README.md:955]() |
| Fast rates for regret of offline RL | `youtube.com/watch?v=eGZ-2JU9zKE` | [README.md:1051]() |
| OPE for large action spaces via embeddings | `youtu.be/Hrqhv-AsMRE` | [README.md:1680]() |

Sources: [README.md:875](), [README.md:877](), [README.md:955](), [README.md:1029](), [README.md:1051](), [README.md:1071](), [README.md:1095](), [README.md:1107](), [README.md:1127](), [README.md:1133](), [README.md:1145](), [README.md:1680]()

---

## Relationship of Resources to the Paper Catalog

The Resources section extends the paper catalog with supplementary materials. The diagram below shows how inline annotation tags in paper entries bridge the Papers section and the Resources section.

**Inline Annotation Tags Linking Papers to Resources**

```mermaid
flowchart LR
  subgraph "Paper Entry Structure"
    TITLE["Title\n(paper link)"]
    CODE_TAG["[[code]] tag"]
    BLOG_TAG["[[blog]] tag"]
    PODCAST_TAG["[[podcast]] tag"]
    VIDEO_TAG["[[video]] tag"]
    WEBSITE_TAG["[[website]] tag"]
    DATASET_TAG["[[dataset]] tag"]
    SOFTWARE_TAG["[[software]] tag"]
  end

  subgraph "Resources Section"
    OSS_SECTION["Open Source Software /\nImplementations"]
    BLOG_SECTION["Blog / Podcast"]
    TUTORIAL_SECTION["Tutorials / Talks /\nLectures"]
  end

  CODE_TAG -->|"links to GitHub repo"| OSS_SECTION
  SOFTWARE_TAG -->|"links to library"| OSS_SECTION
  DATASET_TAG -->|"links to dataset"| OSS_SECTION
  BLOG_TAG -->|"links to write-up"| BLOG_SECTION
  PODCAST_TAG -->|"links to episode"| BLOG_SECTION
  VIDEO_TAG -->|"links to recording"| TUTORIAL_SECTION
  WEBSITE_TAG -->|"links to project page"| TUTORIAL_SECTION
```

Sources: [README.md:11-15](), [README.md:34-39](), [README.md:537](), [README.md:551](), [README.md:929](), [README.md:1169](), [README.md:1233](), [README.md:1371](), [README.md:1587]()

The standard entry format used throughout the README is defined at [README.md:11-15]():

```
format:
- [title](paper link) [links]
  - author1, author2, and author3. arXiv/conferences/journals/, year.
```

The `[links]` placeholder may include any combination of `[[code]]`, `[[blog]]`, `[[podcast]]`, `[[video]]`, `[[website]]`, `[[dataset]]`, and `[[software]]` tags, each pointing to an external resource. The dedicated Resources section of the README provides a consolidated listing of the most important of these external resources independent of any single paper.

Sources: [README.md:11-15](), [README.md:34-39]()

---

