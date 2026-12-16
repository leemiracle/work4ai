<!-- source: DeepWiki mcp.deepwiki.com · repo upb-lea/reinforcement_learning_course_materials · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.zenodo.json](.zenodo.json)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [exercises/README.md](exercises/README.md)
- [exercises/solutions/ex12/DDPG_and_PPO.ipynb](exercises/solutions/ex12/DDPG_and_PPO.ipynb)
- [exercises/solutions/ex12/rocket_env.py](exercises/solutions/ex12/rocket_env.py)
- [exercises/templates/ex01/02_jupyter.ipynb](exercises/templates/ex01/02_jupyter.ipynb)
- [paper/paper.bib](paper/paper.bib)
- [paper/paper.md](paper/paper.md)

</details>



This wiki documents the `upb-lea/reinforcement_learning_course_materials` repository — a complete, open-source university-level course on reinforcement learning. The repository contains LaTeX lecture slides, Python/Jupyter exercise notebooks, a published JOSS paper, and associated tooling. It is intended for use by students (self-learning), instructors (adapting the material), and contributors.

For the structure of the 14 lectures and 12 exercises, see [Course Structure and Curriculum](#1.1). For setup instructions, see [Getting Started](#1.2). For details on the LaTeX slide build system, see [Lecture Materials](#2) and the [Lecture Slide Build System](#2.1). For deep dives into individual exercises, see the [Exercises](#3) section and its subsections.

---

## What the Repository Contains

The repository is structured around four main artefact types:

**Repository component overview:**

```mermaid
graph TD
    repo["reinforcement_learning_course_materials"]
    repo --> lectures["lectures/\n(LaTeX source)"]
    repo --> exercises["exercises/\n(Jupyter notebooks)"]
    repo --> paper["paper/\n(JOSS paper)"]
    repo --> infra["Infrastructure\n(CI/CD, requirements)"]

    lectures --> pdf["lecture.pdf\n(GitHub Pages)"]
    exercises --> templates["exercises/templates/\n(student-facing)"]
    exercises --> solutions["exercises/solutions/\n(instructor/reference)"]
    paper --> papersrc["paper/paper.md\n+ paper/paper.bib"]
    infra --> req["requirements.txt"]
    infra --> cicd[".github/workflows/buildPDFs.yml"]
```

Sources: [README.md:1-146](), [paper/paper.md:1-148]()

---

## Course Summary

The course spans one university semester: 14 lectures and 12 programming exercises. Each lecture pairs with an exercise covering the same topic. The course progresses through three broad phases:

| Phase | Lectures | Exercises | Topics |
|-------|----------|-----------|--------|
| Tabular Methods | 01–07 | 01–07 | Intro, MDPs, DP, MC, TD, Multi-step, Planning |
| Function Approximation | 08–10 | 08–10 | Supervised learning, Semi-gradient TD/Sarsa |
| Deep RL | 11–14 | 11–12 | Policy gradients, DDPG, PPO, Outlook |

Sources: [paper/paper.md:91-132]()

### Lecture Topics

| # | Topic |
|---|-------|
| 01 | Introduction to Reinforcement Learning |
| 02 | Markov Decision Processes |
| 03 | Dynamic Programming |
| 04 | Monte Carlo Methods |
| 05 | Temporal-Difference Learning |
| 06 | Multi-Step Bootstrapping |
| 07 | Planning and Learning with Tabular Methods |
| 08 | Function Approximation with Supervised Learning |
| 09 | On-Policy Prediction with Function Approximation |
| 10 | Value-Based Control with Function Approximation |
| 11 | Stochastic Policy Gradient Methods |
| 12 | Deterministic Policy Gradient Methods |
| 13 | Further Contemporary RL Algorithms (TRPO, PPO) |
| 14 | Outlook and Research Insights |

Sources: [paper/paper.md:96-113]()

### Exercise Topics

| # | Topic | Key Environment |
|---|-------|----------------|
| 01 | Basics of Python for Scientific Computing | — |
| 02 | Basic Markov Chain, Reward and Decision Problems | — |
| 03 | Dynamic Programming (beer-bachelor) | Custom grid |
| 04 | Race Track with Monte Carlo Learning | `RaceTrackEnv` |
| 05 | Race Track with Temporal-Difference Learning | `RaceTrackEnv` |
| 06 | Inverted Pendulum with Tabular Multi-Step Methods | `Pendulum-v1` |
| 07 | Inverted Pendulum within Dyna Framework | `Pendulum-v1` |
| 08 | Predicting Electric Drive with Supervised Learning | Electric motor dataset |
| 09 | Evaluate Agents in Mountain Car (Function Approximation) | `MountainCar-v0` |
| 10 | Mountain Car Using Semi-Gradient Sarsa | `MountainCar-v0` |
| 11 | Moon Landing with REINFORCE and Actor-Critic | `LunarLander-v3` |
| 12 | DDPG & PPO on Goddard's Rocket Problem | `GoddardEnv` |

Sources: [paper/paper.md:115-131](), [README.md:80-127]()

---

## Repository Layout and Key Artefacts

```mermaid
graph LR
    subgraph "exercises/"
        tmpl["templates/ex01 ... ex12"]
        soln["solutions/ex01 ... ex12"]
    end

    subgraph "lectures/"
        maintex["main.tex"]
        lecs["Lecture01.tex ... Lecture14.tex"]
        cls["lectureClass.cls"]
    end

    subgraph "paper/"
        papmd["paper.md"]
        pabbib["paper.bib"]
    end

    subgraph "Infrastructure"
        rqtxt["requirements.txt"]
        wf[".github/workflows/buildPDFs.yml"]
        build["build.py"]
    end

    maintex --> lecs
    maintex --> cls
    wf --> build
    build --> pdf2["lecture.pdf"]
```

Sources: [README.md:1-146](), [paper/paper.md:134-135]()

---

## Authors and Affiliation

The course was created and is maintained by researchers from the **Department of Power Electronics and Electrical Drives, Paderborn University** (and more recently also the University of Siegen). Authors include:

| Author | ORCID |
|--------|-------|
| Wilhelm Kirchgässner | 0000-0001-9490-1843 |
| Maximilian Schenke | 0000-0001-5427-9527 |
| Oliver Wallscheid | 0000-0001-9362-8777 |
| Daniel Weber | 0000-0003-3367-5998 |
| Barnabas Haucke-Korber | 0000-0003-0862-2069 |
| Darius Jakobeit | 0009-0002-1576-2465 |
| Marvin Meyer | 0009-0008-2879-7118 |
| Hendrik Vater | 0009-0005-0654-8741 |
| Ali Hassan Ali Abdelwanis | 0009-0001-5853-5900 |

The course has been held annually since summer term 2020. Yearly revisions are preserved in the repository's Git history.

Sources: [paper/paper.md:15-57](), [.zenodo.json:1-66]()

---

## Academic Foundation

The lecture content follows:
- Sutton & Barto, *Reinforcement Learning: An Introduction*, 2nd ed. (MIT Press, 2018)
- David Silver, *UCL Course on Reinforcement Learning*, 2015

Exercises use third-party environments primarily from the **Gymnasium** library (the maintained successor to OpenAI Gym).

Sources: [README.md:139-146](), [paper/paper.md:67-68]()

---

## Licensing

All material is released under the **Creative Commons Attribution 4.0 International (CC BY 4.0)** license.

This means:
- Free to use, share, and adapt for any purpose (including commercial)
- Attribution to the original authors is required
- No additional restrictions may be placed on recipients

The full license text is in [LICENSE:1-340]().

---

## Key Python Dependencies

Exercises require Python 3.12 and the packages pinned in `requirements.txt`. Major dependencies:

| Package | Role |
|---------|------|
| `gymnasium` | RL environment API and standard environments |
| `torch` (PyTorch) | Neural network backend for Exercises 10–12 |
| `stable-baselines3` | Reference RL algorithm implementations (Exercise 12) |
| `scikit-learn` | ML utilities, RBF features, cross-validation (Exercises 08–11) |
| `pandas` | Tabular data handling (Exercise 08) |
| `matplotlib`, `seaborn` | Visualization throughout |
| `box2d-py`, `pygame` | Physics rendering for LunarLander and Goddard environments |

Sources: [README.md:75-78](), [paper/paper.md:68]()

---

## Material Flow Diagram

This diagram shows how the primary artefact types relate to learner-facing outputs:

```mermaid
flowchart TD
    subgraph "Source"
        latex["lectures/*.tex\n(LaTeX source)"]
        nb_t["exercises/templates/\n(Jupyter notebooks)"]
        nb_s["exercises/solutions/\n(Jupyter notebooks)"]
        vid["YouTube recordings\n(external)"]
    end

    subgraph "Build / Tooling"
        buildpy["build.py"]
        gha[".github/workflows/buildPDFs.yml"]
        req["requirements.txt"]
    end

    subgraph "Learner Outputs"
        slidepdf["lecture.pdf\n(GitHub Pages)"]
        student["Student exercises\n(templates)"]
        reference["Reference solutions"]
        video["Video walkthroughs"]
    end

    latex --> buildpy --> gha --> slidepdf
    nb_t --> student
    nb_s --> reference
    vid --> video
    req --> student
    req --> reference
```

Sources: [README.md:1-146](), [paper/paper.md:133-135]()

---

## Wiki Navigation Guide

| Section | Contents |
|---------|----------|
| [1.1 Course Structure and Curriculum](#1.1) | 14-lecture / 12-exercise progression detail |
| [1.2 Getting Started](#1.2) | Clone, install, launch notebooks |
| [2 Lecture Materials](#2) | LaTeX slide structure, `lectureClass`, `main.tex` |
| [2.1 Lecture Slide Build System](#2.1) | `build.py`, GitHub Actions workflow, GitHub Pages deploy |
| [3 Exercises](#3) | All exercises overview, directory structure |
| [3.1–3.12](#3.1) | Per-exercise documentation |
| [4 Infrastructure and Development](#4) | Dependencies, CI/CD, version control |
| [4.1 Python Dependencies](#4.1) | Pinned packages and their roles |
| [4.2 CI/CD Pipeline and Deployment](#4.2) | `buildPDFs.yml` workflow details |

---

