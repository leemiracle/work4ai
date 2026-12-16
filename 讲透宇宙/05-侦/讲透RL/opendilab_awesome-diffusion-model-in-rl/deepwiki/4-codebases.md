<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/awesome-diffusion-model-in-rl · page 4 Codebases · fetched 2026-12-07 -->

# Codebases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the notable open-source implementations listed in the repository's **Codebase** section. These projects provide executable, research-ready code for applying diffusion and flow models to reinforcement learning problems. They complement the paper listings in the repository by offering reusable implementations rather than one-off research artifacts.

For background on the research themes these codebases implement, see [Diffusion Models in Reinforcement Learning](#2). For the collection of research papers they relate to, see [Research Papers](#3).

---

## At a Glance

Both codebases are listed at [README.md:602-614]() and share the same broad research scope.

| Field | GenerativeRL | CleanDiffuser |
|---|---|---|
| **Organization** | opendilab | CleanDiffuserTeam |
| **Repository** | `opendilab/GenerativeRL` | `CleanDiffuserTeam/CleanDiffuser` |
| **Authors** | Zhang, Jinouwen; Xue, Rongkun; Niu, Yazhe; Chen, Yun; Chen, Xinyan; Wang, Ruiheng; Liu, Yu | Dong, Zibin; Yuan, Yifu; Hao, Jianye; Ni, Fei; Ma, Yi; Li, Pengyi; Zheng, Yan |
| **Primary Keys** | Reinforcement Learning, Generative Model, Diffusion Model, Flow Model | Reinforcement Learning, Generative Model, Diffusion Model, Flow Model |
| **Hosted On** | GitHub | GitHub |

Sources: [README.md:602-614]()

---

## Repository Relationship

The following diagram shows where these codebases sit within the overall repository structure and how they relate to the paper collection.

**Diagram: Codebase Section in Repository Context**

```mermaid
graph TD
    README["README.md"]

    README --> PAPERS["Papers Section\n[README.md:51-601]"]
    README --> CODEBASE["Codebase Section\n[README.md:602-614]"]
    README --> CONTRIBUTING["Contributing Section\n[README.md:616-618]"]

    CODEBASE --> GRL["GenerativeRL\n[README.md:604-608]"]
    CODEBASE --> CD["CleanDiffuser\n[README.md:610-614]"]

    GRL --> GRL_ORG["opendilab organization"]
    CD --> CD_ORG["CleanDiffuserTeam organization"]
```

Sources: [README.md:602-614]()

---

## GenerativeRL

**Listed at:** [README.md:604-608]()

GenerativeRL is a general-purpose library for applying generative models — including diffusion models and flow models — to reinforcement learning. It is maintained by the [opendilab](https://github.com/opendilab) organization, which also maintains the `awesome-diffusion-model-in-rl` repository itself.

### Key Details

| Field | Value |
|---|---|
| **GitHub path** | `opendilab/GenerativeRL` |
| **Research keys** | Reinforcement Learning, Generative Model, Diffusion Model, Flow Model |
| **Authors** | Zhang Jinouwen, Xue Rongkun, Niu Yazhe, Chen Yun, Chen Xinyan, Wang Ruiheng, Liu Yu |

### Research Themes Addressed

Based on its listed keys, `GenerativeRL` is positioned to support work across:

- **Diffusion Model** — iterative denoising-based generative models applied to RL (trajectory planning, policy representation)
- **Flow Model** — continuous normalizing flows and related flow-matching methods as alternatives to diffusion
- **Generative Model** — broader generative modeling infrastructure for RL use cases

---

## CleanDiffuser

**Listed at:** [README.md:610-614]()

CleanDiffuser is a clean, modular implementation focused on diffusion-based policies and generative models for RL research. Its authorship overlaps with several papers in the repository's NeurIPS and ICLR sections — notably AlignDiff (Dong, Zibin et al.), which appears at both [README.md:164-167]() and [README.md:468-473]().

### Key Details

| Field | Value |
|---|---|
| **GitHub path** | `CleanDiffuserTeam/CleanDiffuser` |
| **Research keys** | Reinforcement Learning, Generative Model, Diffusion Model, Flow Model |
| **Authors** | Dong Zibin, Yuan Yifu, Hao Jianye, Ni Fei, Ma Yi, Li Pengyi, Zheng Yan |

### Research Themes Addressed

`CleanDiffuser` targets the same four topic areas as GenerativeRL:

- **Diffusion Model** — implementations of diffusion-based policies (offline RL, behavior cloning, conditional generation)
- **Flow Model** — flow-matching policy methods
- **Generative Model** — general generative modeling components for RL pipelines

---

## Shared Purpose and Scope

**Diagram: Research Theme Coverage of Both Codebases**

```mermaid
graph LR
    GRL["GenerativeRL\nopendilab/GenerativeRL"]
    CD["CleanDiffuser\nCleanDiffuserTeam/CleanDiffuser"]

    GRL --> DM["Diffusion Model"]
    GRL --> FM["Flow Model"]
    GRL --> GM["Generative Model"]
    GRL --> RL["Reinforcement Learning"]

    CD --> DM
    CD --> FM
    CD --> GM
    CD --> RL

    DM --> ROLE1["Trajectory Planner\n(Janner et al.)"]
    DM --> ROLE2["Policy Representation\n(Wang et al.)"]

    FM --> ROLE3["Flow Matching\nPolicy Learning"]
```

Sources: [README.md:602-614]()

---

## Author Overlap with Listed Papers

Several authors of these codebases also appear as co-authors on papers catalogued in this repository. This indicates the codebases are intended as reference implementations for the research lines surveyed here.

| Codebase Author | Related Paper(s) in Repository |
|---|---|
| Dong, Zibin | AlignDiff ([README.md:164-167](), [README.md:468-473]()) |
| Yuan, Yifu | AlignDiff ([README.md:164-167](), [README.md:468-473]()) |
| Ni, Fei | AlignDiff; MetaDiffuser; Goal-Conditioned Imitation Learning |
| Hao, Jianye | AlignDiff; MetaDiffuser |
| Zheng, Yan | AlignDiff; MADiff ([README.md:174-177]()) |

Sources: [README.md:164-167](), [README.md:174-177](), [README.md:468-473](), [README.md:527-531](), [README.md:610-614]()

---

## Adding a Codebase

To add a new codebase entry to this section, follow the contribution workflow described in [Contributing](#5). New codebase entries follow the same list format used for papers:

```
- [ProjectName](github_link)
  - author1 and author2 ...
  - Publisher: GitHub
  - Key: topic1, topic2, ...
  - Code: [official](github_link)
```

This format is visible at [README.md:602-614]().

---

