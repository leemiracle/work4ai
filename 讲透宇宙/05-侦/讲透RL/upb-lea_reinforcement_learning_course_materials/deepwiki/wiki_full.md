# Page: Overview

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

# Page: Course Structure and Curriculum

# Course Structure and Curriculum

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [exercises/README.md](exercises/README.md)
- [exercises/solutions/ex12/DDPG_and_PPO.ipynb](exercises/solutions/ex12/DDPG_and_PPO.ipynb)
- [exercises/solutions/ex12/rocket_env.py](exercises/solutions/ex12/rocket_env.py)
- [exercises/templates/ex01/02_jupyter.ipynb](exercises/templates/ex01/02_jupyter.ipynb)
- [paper/paper.bib](paper/paper.bib)
- [paper/paper.md](paper/paper.md)

</details>



## Purpose and Scope

This page details the structure of the 14-lecture, 12-exercise reinforcement learning curriculum: topics covered per lecture and exercise, the three algorithmic phases, how lectures pair with exercises, and the sequence of environments used. For setup and installation instructions, see [Getting Started](#1.2). For the LaTeX lecture slide source and build pipeline, see [Lecture Materials](#2) and [Lecture Slide Build System](#2.1). For per-exercise implementation details, see [Exercises Overview](#3) and pages [3.1](#3.1) through [3.12](#3.12).

---

## Course Format

The course is a 14-week, one-semester curriculum with two sessions per week: one lecture (theory) and one exercise (hands-on implementation). It supports both formal classroom delivery and independent self-study.

| Dimension | Detail |
|-----------|--------|
| Duration | 14 weeks |
| Lectures | 14 (LaTeX → `lecture.pdf`) |
| Exercises | 12 (Jupyter `.ipynb` notebooks) |
| Exercise format | Template + Solution pairs |
| Python version | 3.12 |
| Primary RL textbook | Sutton & Barto, *RL: An Introduction* (2nd ed.) |

Exercise notebooks are organized as two parallel directory trees:
- `exercises/templates/exNN/` — student-facing notebooks with implementation blanks
- `exercises/solutions/exNN/` — complete reference implementations

Sources: [paper/paper.md:62-70](), [paper/paper.md:89-94](), [README.md:74-80]()

---

## Three-Phase Curriculum Progression

The curriculum advances through three sequential algorithmic phases, each requiring greater representational capacity from the RL agent.

| Phase | Lectures | Exercises | State Space | Action Space |
|-------|----------|-----------|-------------|--------------|
| **Tabular Methods** | 01–07 | 01–07 | Discrete | Discrete |
| **Function Approximation** | 08–11 | 08–11 | Continuous | Discrete |
| **Deep RL** | 12–14 | 12 | Continuous | Continuous |

The course README labels Phase 1 and 2 as "Part 1: RL in finite state and action spaces" and "Part 2: RL in continuous state and action spaces," respectively.

**Three-Phase Curriculum Progression with Code Entities**

```mermaid
graph TD
    P1["Phase 1: Tabular Methods (Lectures 01-07, Exercises 01-07)"] --> P2["Phase 2: Function Approximation (Lectures 08-11, Exercises 08-11)"]
    P2 --> P3["Phase 3: Deep RL (Lectures 12-14, Exercise 12)"]

    P1 --> P1E["Envs: RaceTrackEnv, Pendulum-v1 discretized"]
    P1 --> P1A["Algos: MC, TD(0), n-step Sarsa, SARSA(lambda), Dyna-Q"]

    P2 --> P2E["Envs: MountainCar-v0, LunarLander-v3"]
    P2 --> P2A["Algos: Semi-gradient TD/Sarsa with ANN, REINFORCE, Actor-Critic"]

    P3 --> P3E["Env: GoddardEnv in exercises/solutions/ex12/rocket_env.py"]
    P3 --> P3A["Algos: DDPG via DDPG_agent class, PPO via stable-baselines3"]
```

Sources: [paper/paper.md:89-132](), [README.md:68-71]()

---

## Lectures

The 14 lectures are compiled from LaTeX source into a single `lecture.pdf`. Each lecture's source is an individual `LectureXX.tex` file. See [Lecture Materials](#2) for the source structure.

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

The content follows Sutton & Barto's *Reinforcement Learning: An Introduction* (2nd edition) and draws from David Silver's UCL lecture series.

Sources: [paper/paper.md:95-113](), [README.md:22-65]()

---

## Exercises

Each exercise is a Jupyter notebook implementing one or more algorithms from the corresponding lecture. Exercise 08 serves as a bridge, introducing supervised learning with `PyTorch` and `scikit-learn` as a prerequisite for the function approximation phase.

| # | Title | Primary Algorithms | Environment |
|---|-------|-------------------|-------------|
| 01 | Python for Scientific Computing | — | — |
| 02 | Markov Chain and Decision Problems | Bellman equation, matrix inversion | Hand-crafted MDP |
| 03 | Dynamic Programming (Beer-Bachelor) | Policy evaluation, value iteration | Toy MDP |
| 04 | Race Track with Monte Carlo | First-visit MC, ε-greedy control | `RaceTrackEnv` |
| 05 | Race Track with TD Learning | TD(0), Sarsa | `RaceTrackEnv` |
| 06 | Inverted Pendulum, Multi-Step | n-step Sarsa, SARSA(λ), Q-σ | `Pendulum-v1` (discretized) |
| 07 | Inverted Pendulum, Dyna Framework | Dyna-Q | `Pendulum-v1` (discretized) |
| 08 | Predicting Electric Drive (Supervised) | Linear regression, ANN | Electric motor dataset |
| 09 | Mountain Car FA Prediction | Semi-gradient TD(0), RBF features | `MountainCar-v0` |
| 10 | Mountain Car FA Control | Semi-gradient Sarsa, ANN backprop | `MountainCar-v0` |
| 11 | Moon Landing with Actor-Critic | REINFORCE, Actor-Critic (TD(0)) | `LunarLander-v3` |
| 12 | DDPG and PPO on Rocket | DDPG, PPO | `GoddardEnv` |

Sources: [paper/paper.md:115-131](), [README.md:80-127](), [exercises/README.md:1-49]()

---

## Lecture–Exercise Pairing

Lectures and exercises with the same index address the same topic. Each lecture delivers theory; its paired exercise delivers a practical implementation on a specific environment. The two components are designed to be used together but can also be studied independently.

> **Exceptions:** Lectures 12 and 13 (Deterministic Policy Gradients; TRPO/PPO) both contribute to Exercise 12. Lecture 14 (Outlook) has no paired exercise.

**Exercise Directories Mapped to Environments and Key Code Entities**

```mermaid
graph LR
    subgraph TMPL["exercises/templates"]
        E04["ex04"]
        E05["ex05"]
        E06["ex06"]
        E07["ex07"]
        E08["ex08"]
        E09["ex09"]
        E10["ex10"]
        E11["ex11"]
        E12["ex12"]
    end

    RTE["RaceTrackEnv"]
    PV1["Pendulum-v1"]
    EDS["Electric Drive Dataset"]
    MCV0["MountainCar-v0"]
    LLV3["LunarLander-v3"]
    GE["GoddardEnv"]

    E04 --> RTE
    E05 --> RTE
    E06 --> PV1
    E07 --> PV1
    E08 --> EDS
    E09 --> MCV0
    E10 --> MCV0
    E11 --> LLV3
    E12 --> GE
```

Sources: [paper/paper.md:132-134](), [README.md:80-127](), [exercises/README.md:1-49]()

---

## Environment Progression

Environments escalate in complexity across phases, moving from hand-crafted toy MDPs to standard `gymnasium` benchmarks to a custom continuous-control problem.

| Phase | Exercises | Environment | State Dim | Action Dim | Action Type |
|-------|-----------|-------------|-----------|------------|-------------|
| Tabular | ex04, ex05 | `RaceTrackEnv` | 2D grid + velocity | Small discrete set | Discrete |
| Tabular | ex06, ex07 | `Pendulum-v1` (discretized) | 2 | Discretized bins | Discrete |
| Func. Approx | ex08 | Electric motor dataset | Multi-feature | — | Supervised |
| Func. Approx | ex09, ex10 | `MountainCar-v0` | 2 | 3 | Discrete |
| Func. Approx | ex11 | `LunarLander-v3` | 8 | 4 | Discrete |
| Deep RL | ex12 | `GoddardEnv` | 3 | 1 | Continuous `[0, 1]` |

The `GoddardEnv` class is defined in [exercises/solutions/ex12/rocket_env.py:99-135](). Its observation space covers normalized velocity, height, and mass; its action space is a 1D continuous thrust signal. The environment models Goddard's classical rocket problem (maximize altitude given fuel budget and drag).

In Exercise 12, students implement a `DDPG_agent` class ([exercises/solutions/ex12/DDPG_and_PPO.ipynb:402-574]()) built from four components: an `Actor` network, a `Critic` network, and their Polyak-averaged target copies, plus a `ReplayBuffer` ([exercises/solutions/ex12/DDPG_and_PPO.ipynb:325-366]()) for off-policy experience replay. A `stable-baselines3` PPO reference agent is also included in the notebook for performance comparison.

Sources: [paper/paper.md:115-131](), [exercises/solutions/ex12/rocket_env.py:99-135](), [exercises/solutions/ex12/DDPG_and_PPO.ipynb:287-574]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [exercises/README.md](exercises/README.md)
- [exercises/solutions/ex12/DDPG_and_PPO.ipynb](exercises/solutions/ex12/DDPG_and_PPO.ipynb)
- [exercises/solutions/ex12/rocket_env.py](exercises/solutions/ex12/rocket_env.py)
- [exercises/templates/ex01/02_jupyter.ipynb](exercises/templates/ex01/02_jupyter.ipynb)
- [requirements.txt](requirements.txt)

</details>



This page covers the steps to set up the repository locally: cloning the source, installing pinned Python dependencies, launching Jupyter notebooks for the exercises, and locating lecture slides and video recordings. For the course curriculum and exercise progression, see [Course Structure and Curriculum](#1.1). For the LaTeX lecture PDF build pipeline, see [Lecture Slide Build System](#2.1). For detailed notes on each package's role, see [Python Dependencies](#4.1).

---

## Prerequisites

- **Python 3.12** — All exercises target this version ([README.md:75]()).
- **pip** — Used to install packages from `requirements.txt`.
- **Git** — Required to clone the repository.

---

## Installing the Environment

**1. Clone the repository**

```
git clone https://github.com/upb-lea/reinforcement_learning_course_materials
cd reinforcement_learning_course_materials
```

**2. Install all dependencies**

All packages are pinned in [requirements.txt:1-14](). Install them in a single step:

```
pip install -r requirements.txt
```

No per-exercise installation is needed. The pinned versions ensure consistent behavior across all 12 exercise notebooks.

Sources: [README.md:75-78]()

**Setup workflow**

```mermaid
flowchart LR
    A["git clone"] --> B["pip install -r requirements.txt"]
    B --> C["jupyter notebook"]
    C --> D["Navigate to exercises/templates/exNN/"]
    D --> E["Open .ipynb file"]
```

Sources: [README.md:75-78]()

---

## Repository Layout

**Repository directory structure**

```mermaid
graph TD
    ROOT["reinforcement_learning_course_materials/"]
    ROOT --> REQ["requirements.txt"]
    ROOT --> README_FILE["README.md"]
    ROOT --> EXDIR["exercises/"]
    ROOT --> LECTDIR["lecture/"]
    EXDIR --> TMPL["templates/"]
    EXDIR --> SOL["solutions/"]
    TMPL --> TMPLEX["ex01/ ... ex12/"]
    SOL --> SOLEX["ex01/ ... ex12/"]
    LECTDIR --> MAINTEX["main.tex"]
    LECTDIR --> LECTTEX["Lecture01.tex ... Lecture14.tex"]
```

Sources: [README.md:80-127](), [exercises/README.md:1-50]()

| Path | Contents |
|------|----------|
| `requirements.txt` | Pinned Python package list |
| `exercises/templates/exNN/` | Student-facing notebooks with blanks to fill in |
| `exercises/solutions/exNN/` | Completed reference notebooks |
| `lecture/main.tex` | Root LaTeX file for the compiled lecture PDF |
| `lecture/LectureXX.tex` | Per-topic LaTeX source files |

---

## Running Exercises

Launch the Jupyter server from the repository root:

```
jupyter notebook
```

Navigate in the browser to `exercises/templates/exNN/` and open the `.ipynb` file for the target exercise. The `NN` placeholder is the zero-padded exercise number (e.g., `ex04`, `ex12`). Compare completed work against the corresponding notebook under `exercises/solutions/exNN/`.

### Exercise-to-Environment Reference

Each exercise operates on a specific environment or dataset. The table below maps exercise numbers to the key code entities they introduce.

| Exercise | Topic | Key Environment / Package |
|----------|-------|---------------------------|
| `ex01` | Python for Scientific Computing | `numpy`, `matplotlib`, `scipy`, `pandas` |
| `ex02` | Markov Chains and Decision Problems | `numpy` |
| `ex03` | Dynamic Programming (beer-bachelor) | `numpy` |
| `ex04` | Monte Carlo Methods | `RaceTrackEnv` (custom class) |
| `ex05` | Temporal-Difference Learning | `RaceTrackEnv` (custom class) |
| `ex06` | Multi-Step Bootstrapping | `Pendulum-v1` (gymnasium) |
| `ex07` | Planning with Dyna | `Pendulum-v1` (gymnasium) |
| `ex08` | Supervised Learning (electric drive dataset) | `pandas`, `scikit-learn`, `torch` |
| `ex09` | Function Approximation Prediction | `MountainCar-v0` (gymnasium), `scikit-learn` |
| `ex10` | Function Approximation Control | `MountainCar-v0` (gymnasium), `torch` |
| `ex11` | Policy Gradient Methods | `LunarLander-v3` (gymnasium + `Box2D`) |
| `ex12` | DDPG and PPO | `GoddardEnv` (custom class), `stable-baselines3` |

Sources: [README.md:80-127](), [exercises/README.md:1-50](), [exercises/solutions/ex12/rocket_env.py:99-130]()

---

## Lecture Slides and Video Recordings

The compiled lecture PDF is hosted on GitHub Pages. Each topic maps to a named anchor within the single PDF file. The build pipeline for this PDF is documented in [Lecture Slide Build System](#2.1).

| Topic | PDF Section Anchor |
|-------|-------------------|
| Introduction to RL | `#sec1` |
| Markov decision processes | `#sec2` |
| Dynamic programming | `#sec3` |
| Monte Carlo methods | `#sec4` |
| Temporal-difference learning | `#sec5` |
| Multi-step bootstrapping | `#sec6` |
| Planning and learning (tabular) | `#sec7` |
| Function approximation (supervised) | `#sec9` |
| On-policy prediction with function approx. | `#sec10` |
| Value-based control with function approx. | `#sec11` |
| Stochastic policy gradient | `#sec12` |
| Deterministic policy gradient | `#sec13` |
| TRPO and PPO | `#sec14` |
| Outlook and research insights | `#sec15` |

All 14 lecture topics and all 12 tutorial exercises have companion YouTube videos. Links are listed per exercise in [README.md:81-127]() and [exercises/README.md:1-50]().

Sources: [README.md:20-71]()

---

## Python Dependencies

All 14 packages are pinned in [requirements.txt:1-14](). The table below maps each package to its role and the exercises where it is primarily used.

| Package | Version | Role | Used In |
|---------|---------|------|---------|
| `numpy` | 2.1.0 | Core array and matrix operations | All exercises |
| `matplotlib` | 3.10.1 | Plotting and visualization | All exercises |
| `scipy` | 1.15.2 | Scientific algorithms, optimization | ex01, ex03 |
| `pandas` | 2.2.3 | Tabular data manipulation | ex01, ex08 |
| `openpyxl` | 3.1.5 | Excel file I/O backend for `pandas` | ex08 |
| `seaborn` | 0.13.2 | Statistical visualization | ex08 |
| `tqdm` | 4.67.1 | Progress bars in training loops | ex12 |
| `jupyter` | 1.1.1 | Notebook server for `.ipynb` files | All exercises |
| `gymnasium` | 1.1.1 | RL environment API (`Env` base class) | ex04–ex12 |
| `pygame` | 2.6.1 | Rendering backend for gymnasium environments | ex04–ex12 |
| `scikit-learn` | 1.6.1 | ML utilities, `RBFSampler` feature encoding | ex08–ex11 |
| `torch` | 2.6.0 | Neural network backend (PyTorch) | ex08–ex12 |
| `stable-baselines3` | 2.6.0 | Reference RL implementations (`PPO`, `DDPG`) | ex12 |
| `Box2D` | 2.3.10 | Physics engine for `LunarLander-v3` | ex11 |

**Key inter-package dependency relationships**

Arrows indicate "A depends on B". Several of these (e.g., `pygame`, `Box2D`, `openpyxl`) are optional or environment-specific dependencies.

```mermaid
graph LR
    SB3["stable-baselines3==2.6.0"] --> GYM["gymnasium==1.1.1"]
    SB3 --> TCH["torch==2.6.0"]
    SCI["scipy==1.15.2"] --> NP["numpy==2.1.0"]
    SKL["scikit-learn==1.6.1"] --> NP
    PD["pandas==2.2.3"] --> OPX["openpyxl==3.1.5"]
    GYM --> PG["pygame==2.6.1"]
    GYM --> B2D["Box2D==2.3.10"]
```

Sources: [requirements.txt:1-14]()

---

# Page: Lecture Materials

# Lecture Materials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lecture/main.tex](lecture/main.tex)
- [paper/paper.bib](paper/paper.bib)
- [paper/paper.md](paper/paper.md)

</details>



This page describes the LaTeX-based lecture slide system: the 14 topic areas covered, the modular file organization, the custom document class, and how the compiled output is distributed. For information about the automated build pipeline that compiles these sources into a PDF and publishes it, see [Lecture Slide Build System](#2.1). For the exercise materials that pair with each lecture, see [Exercises](#3).

---

## Overview

The course delivers 14 lectures as a single compiled Beamer presentation. All source files live under the `lecture/` directory. The entry point is `lecture/main.tex`, which pulls in individual per-lecture `.tex` files and two interstitial summary files. The compiled output (`lecture.pdf`) is published via GitHub Pages.

The slides follow Sutton & Barto's *Reinforcement Learning: An Introduction* and take structural inspiration from David Silver's UCL lecture series.

Sources: [lecture/main.tex:1-62](), [paper/paper.md:62-70]()

---

## File Structure

**Diagram: lecture/ directory structure and file relationships**

```mermaid
graph TD
    main["lecture/main.tex"]
    class_["course_template/lectureClass"]
    L01["lecture/tex/Lecture01.tex"]
    L02["lecture/tex/Lecture02.tex"]
    L03["lecture/tex/Lecture03.tex"]
    L04["lecture/tex/Lecture04.tex"]
    L05["lecture/tex/Lecture05.tex"]
    L06["lecture/tex/Lecture06.tex"]
    L07["lecture/tex/Lecture07.tex"]
    S1["lecture/tex/Summary_Part_One.tex"]
    L08["lecture/tex/Lecture08.tex"]
    L09["lecture/tex/Lecture09.tex"]
    L10["lecture/tex/Lecture10.tex"]
    L11["lecture/tex/Lecture11.tex"]
    L12["lecture/tex/Lecture12.tex"]
    L13["lecture/tex/Lecture13.tex"]
    L14["lecture/tex/Lecture14.tex"]
    S2["lecture/tex/Summary_Part_Two.tex"]

    main -->|"\\documentclass"| class_
    main -->|"\\include"| L01
    main -->|"\\include"| L02
    main -->|"\\include"| L03
    main -->|"\\include"| L04
    main -->|"\\include"| L05
    main -->|"\\include"| L06
    main -->|"\\include"| L07
    main -->|"\\include"| S1
    main -->|"\\include"| L08
    main -->|"\\include"| L09
    main -->|"\\include"| L10
    main -->|"\\include"| L11
    main -->|"\\include"| L12
    main -->|"\\include"| L13
    main -->|"\\include"| L14
    main -->|"\\include"| S2
```

Sources: [lecture/main.tex:1-62]()

---

## Document Class

`main.tex` declares:

```latex
\documentclass[CC-BY-NC-SA, unipaderborn]{../course_template/lectureClass}
```

| Element | Value |
|---|---|
| Document class | `lectureClass` (relative path: `../course_template/lectureClass`) |
| License option | `CC-BY-NC-SA` |
| Branding option | `unipaderborn` |
| Title | `Reinforcement learning` |
| Author | `Oliver Wallscheid` |

The class file resides in a `course_template/` sibling directory, keeping it reusable across other course materials independently of the `lecture/` tree.

A custom shorthand command is defined in `main.tex` for attributing figures sourced from David Silver's lecture series:

```latex
\newcommand{\SilverLectureSource}{...}
```

This command is referenced inline wherever a slide reproduces or adapts a Silver-sourced figure.

Sources: [lecture/main.tex:1-11]()

---

## Lecture Content

The 14 lectures are divided into two parts, with a summary slide set inserted between them.

**Diagram: Three-phase curriculum progression (file names mapped to topics)**

```mermaid
flowchart LR
    subgraph "Part One: Tabular Methods"
        L01["Lecture01\nIntroduction to RL"]
        L02["Lecture02\nMarkov Decision Processes"]
        L03["Lecture03\nDynamic Programming"]
        L04["Lecture04\nMonte Carlo Methods"]
        L05["Lecture05\nTemporal-Difference Learning"]
        L06["Lecture06\nMulti-Step Bootstrapping"]
        L07["Lecture07\nPlanning and Learning\nwith Tabular Methods"]
        S1["Summary_Part_One"]
    end
    subgraph "Part Two: Function Approximation and Deep RL"
        L08["Lecture08\nFunction Approximation\nwith Supervised Learning"]
        L09["Lecture09\nOn-Policy Prediction\nwith Function Approximation"]
        L10["Lecture10\nValue-Based Control\nwith Function Approximation"]
        L11["Lecture11\nStochastic Policy\nGradient Methods"]
        L12["Lecture12\nDeterministic Policy\nGradient Methods"]
        L13["Lecture13\nFurther Contemporary\nRL Algorithms (TRPO, PPO)"]
        L14["Lecture14\nOutlook and\nResearch Insights"]
        S2["Summary_Part_Two"]
    end

    L01 --> L02 --> L03 --> L04 --> L05 --> L06 --> L07 --> S1
    S1 --> L08 --> L09 --> L10 --> L11 --> L12 --> L13 --> L14 --> S2
```

Sources: [lecture/main.tex:44-60](), [paper/paper.md:95-113]()

### Lecture Index

| File | Lecture | Topic |
|---|---|---|
| `tex/Lecture01.tex` | 01 | Introduction to Reinforcement Learning |
| `tex/Lecture02.tex` | 02 | Markov Decision Processes |
| `tex/Lecture03.tex` | 03 | Dynamic Programming |
| `tex/Lecture04.tex` | 04 | Monte Carlo Methods |
| `tex/Lecture05.tex` | 05 | Temporal-Difference Learning |
| `tex/Lecture06.tex` | 06 | Multi-Step Bootstrapping |
| `tex/Lecture07.tex` | 07 | Planning and Learning with Tabular Methods |
| `tex/Summary_Part_One.tex` | — | Summary: Part One |
| `tex/Lecture08.tex` | 08 | Function Approximation with Supervised Learning |
| `tex/Lecture09.tex` | 09 | On-Policy Prediction with Function Approximation |
| `tex/Lecture10.tex` | 10 | Value-Based Control with Function Approximation |
| `tex/Lecture11.tex` | 11 | Stochastic Policy Gradient Methods |
| `tex/Lecture12.tex` | 12 | Deterministic Policy Gradient Methods |
| `tex/Lecture13.tex` | 13 | Further Contemporary RL Algorithms (TRPO, PPO) |
| `tex/Lecture14.tex` | 14 | Outlook and Research Insights |
| `tex/Summary_Part_Two.tex` | — | Summary: Part Two |

Sources: [lecture/main.tex:44-60](), [paper/paper.md:95-113]()

---

## Selective Compilation

`main.tex` includes a commented-out `\includeonly` directive [lecture/main.tex:15]():

```latex
%\includeonly{tex/Lecture02}
```

Uncommenting this line and substituting a target file name causes `pdflatex` to compile only that lecture while preserving correct cross-references and page numbers from the full document. This is useful when iterating on a single lecture without waiting for a full 14-lecture build.

Sources: [lecture/main.tex:14-16]()

---

## Lecture–Exercise Pairing

Each lecture number maps directly to the same-numbered exercise. Lectures 01–07 (tabular methods) correspond to Exercises 01–07; Lectures 08–14 (function approximation and deep RL) correspond to Exercises 08–12/13. The lecture can be studied independently of the exercises.

For the complete exercise structure and Jupyter notebook format, see [Exercises](#3).

Sources: [paper/paper.md:132-134]()

---

## Output and Distribution

The full deck is compiled into a single `lecture.pdf`. This artifact is published to GitHub Pages so that students and self-learners can access it without a local LaTeX toolchain. The build and deployment mechanics—including the `build.py` script, double `pdflatex` pass, auxiliary file cleanup, and the GitHub Actions workflow—are described in [Lecture Slide Build System](#2.1).

Sources: [paper/paper.md:134-135](), [lecture/main.tex:1-62]()

---

# Page: Lecture Slide Build System

# Lecture Slide Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/buildPDFs.yml](.github/workflows/buildPDFs.yml)
- [lecture/README.md](lecture/README.md)
- [lecture/build.py](lecture/build.py)
- [lecture/main.tex](lecture/main.tex)

</details>



## Purpose and Scope

This page documents the full build pipeline for the course's LaTeX-based lecture slides — specifically the `lecture/build.py` script and the `.github/workflows/buildPDFs.yml` GitHub Actions workflow that automates compilation and deployment.

For context on what the slides contain (lecture topics, file structure, the `lectureClass` document class), see the parent page [Lecture Materials](#2). For the CI/CD pipeline in broader context, see [CI/CD Pipeline and Deployment](#4.2).

---

## Build Overview

The build system takes `lecture/main.tex` as its entry point and produces a single handout-mode PDF at `lecture/built/lecture.pdf`. It operates in two contexts:

- **Locally**: run `python build.py` from inside the `lecture/` directory.
- **Automatically**: triggered by GitHub Actions on any push to a `.tex` file, then deployed to GitHub Pages.

**End-to-end pipeline diagram:**

```mermaid
flowchart TD
    A["push to **.tex or workflow_dispatch"] --> B["build_latex job"]
    B --> C["actions/checkout@v4"]
    C --> D["git submodule init && update"]
    D --> E["cp lectureClass.cls into lecture/"]
    E --> F["python3 build.py"]
    F --> G["Upload lecture/built/ as github-pages artifact"]
    G --> H["deploy job"]
    H --> I["actions/deploy-pages@v4"]
    I --> J["GitHub Pages site"]
```

Sources: [.github/workflows/buildPDFs.yml:1-53]()

---

## `build.py` — Local Build Script

File: `lecture/build.py`

The script performs four sequential phases:

| Phase | Code Location | Description |
|---|---|---|
| 1. Create output dir | [lecture/build.py:5]() | `os.makedirs('built', exist_ok=True)` |
| 2. Patch `main.tex` | [lecture/build.py:20-32]() | Comment out `\includeonly`, inject `handout` into beamer options |
| 3. Double `pdflatex` pass | [lecture/build.py:34-35]() | Resolves cross-references and TOC on second pass |
| 4. Clean & relocate | [lecture/build.py:37-40]() | Remove aux files, move `main.pdf` → `built/lecture.pdf` |

### Phase 2: `main.tex` Patching in Detail

`build.py` rewrites `main.tex` in-place using `fileinput.input(..., inplace=True)`. Two transformations are applied:

1. **Comment out `\includeonly`**: Any line containing `includeonly{` is prefixed with `%`. This ensures the full document is compiled rather than a subset. See [lecture/main.tex:15-16]() for the commented-out example.

2. **Inject `handout` mode**: If the `\documentclass` line contains `]{beamer}` but not the word `handout`, it replaces `]{beamer}` with `, handout]{beamer}`. This suppresses overlay animation steps, producing a clean single-frame-per-slide handout PDF. See [lecture/build.py:26-30]().

**Patch logic flowchart:**

```mermaid
flowchart TD
    start["for line in main.tex"] --> A{"contains includeonly{?"}
    A -- "yes" --> B["print '%' + line  (comment out)"]
    A -- "no" --> C{"contains ]{beamer}?"}
    C -- "no" --> D["print line unchanged"]
    C -- "yes" --> E{"contains 'handout'?"}
    E -- "yes" --> D
    E -- "no" --> F["replace ]{beamer} with  , handout]{beamer}"]
```

Sources: [lecture/build.py:20-32]()

### `clear_tex_binaries` Function

Defined at [lecture/build.py:10-15](), this function removes all files in the working directory that start with `main` but do not end with `.tex` or `.pdf`. This targets auxiliary LaTeX outputs: `.aux`, `.log`, `.synctex.gz`, `.toc`, `.out`, `.snm`, `.nav`, etc.

It is called **twice**: once before compilation (to start clean) and once after (to remove intermediates before the output is moved).

### `call_pdflatex_l` Command

Defined at [lecture/build.py:6-7](), the compile command is:

```
pdflatex -synctex=1 -interaction=nonstopmode main.tex
```

- `-synctex=1`: generates sync data (used for editor source-jump features; discarded by `clear_tex_binaries`).
- `-interaction=nonstopmode`: prevents the compiler from halting on errors, which is essential for CI use.

The command is called twice in sequence ([lecture/build.py:34-35]()) so that TOC entries, labels, and cross-references are resolved correctly on the second pass.

Sources: [lecture/build.py:1-40]()

---

## GitHub Actions Workflow — `buildPDFs.yml`

File: `.github/workflows/buildPDFs.yml`

### Trigger Conditions

```yaml
on:
  push:
    paths:
      - '**.tex'
  workflow_dispatch:
```

| Trigger | Description |
|---|---|
| `push` to `**.tex` | Any `.tex` file change anywhere in the repo triggers a rebuild |
| `workflow_dispatch` | Manual trigger from the GitHub Actions UI |

Sources: [.github/workflows/buildPDFs.yml:1-6]()

### Job 1: `build_latex`

Runs on `ubuntu-latest`. Steps in order:

| Step | Action / Command | Purpose |
|---|---|---|
| Checkout | `actions/checkout@v4` | Clones the repository |
| Submodule init | `git submodule init && git submodule update` | Fetches `course_template` submodule containing `lectureClass.cls` |
| Copy class file | `cp ../course_template/lectureClass.cls ./` | Makes `lectureClass.cls` available alongside `main.tex` |
| Compile | `python3 build.py` (via `xu-cheng/texlive-action@v2`, `scheme: full`) | Full TeX Live environment runs the build script |
| Upload artifact | `actions/upload-pages-artifact@v3` | Uploads `lecture/built/` as the `github-pages` artifact |

The `xu-cheng/texlive-action@v2` action with `scheme: full` provides a complete TeX Live installation, ensuring all packages required by `lectureClass.cls` and the slide content are available without manual package management.

Sources: [.github/workflows/buildPDFs.yml:8-33]()

### Job 2: `deploy`

Depends on `build_latex` via `needs: build_latex`. Uses `actions/deploy-pages@v4` to publish the uploaded `github-pages` artifact to the repository's GitHub Pages environment.

Required permissions are declared explicitly on the job:

| Permission | Value | Reason |
|---|---|---|
| `pages` | `write` | Allows deployment to Pages |
| `id-token` | `write` | Verifies deployment origin |

Sources: [.github/workflows/buildPDFs.yml:35-53]()

### Two-Job Dependency Diagram

```mermaid
flowchart LR
    subgraph "build_latex job"
        B1["actions/checkout@v4"]
        B2["git submodule init/update"]
        B3["cp lectureClass.cls"]
        B4["xu-cheng/texlive-action@v2\n(runs build.py)"]
        B5["actions/upload-pages-artifact@v3\n(path: lecture/built/)"]
        B1 --> B2 --> B3 --> B4 --> B5
    end

    subgraph "deploy job (needs: build_latex)"
        D1["actions/deploy-pages@v4"]
    end

    B5 --> D1
```

Sources: [.github/workflows/buildPDFs.yml:8-53]()

---

## Input/Output Summary

| Item | Path | Role |
|---|---|---|
| Entry point | `lecture/main.tex` | Root LaTeX document; patched in-place by `build.py` |
| Lecture content | `lecture/tex/LectureXX.tex` | Included via `\include{}` in `main.tex` |
| Document class | `course_template/lectureClass.cls` | Copied to `lecture/` before compilation |
| Figures | `lecture/fig/` | Referenced from `.tex` files |
| Build script | `lecture/build.py` | Orchestrates patching, compilation, cleanup |
| Output PDF | `lecture/built/lecture.pdf` | Final handout-mode PDF; deployed to GitHub Pages |

Sources: [lecture/build.py:1-40](), [lecture/main.tex:1-63](), [lecture/README.md:1-74](), [.github/workflows/buildPDFs.yml:1-53]()

---

# Page: Exercises

# Exercises

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [exercises/README.md](exercises/README.md)
- [exercises/solutions/ex12/DDPG_and_PPO.ipynb](exercises/solutions/ex12/DDPG_and_PPO.ipynb)
- [exercises/solutions/ex12/rocket_env.py](exercises/solutions/ex12/rocket_env.py)
- [exercises/templates/ex01/02_jupyter.ipynb](exercises/templates/ex01/02_jupyter.ipynb)
- [paper/paper.bib](paper/paper.bib)
- [paper/paper.md](paper/paper.md)
- [requirements.txt](requirements.txt)

</details>



This page describes the structure, format, and content of the 12 practical exercises in the reinforcement learning course. It covers the directory layout, the template/solution scheme, the Jupyter notebook format, and the overall progression of algorithms and environments across the exercise sequence.

For information on the lecture slides that accompany these exercises, see [Lecture Materials](#2). For setup and dependency installation, see [Getting Started](#1.2).

---

## Overview

The exercises form the practical component of a 14-week university course on reinforcement learning. Each exercise corresponds to a lecture of the same number, allowing students to implement and evaluate the theoretical concepts covered in lecture. Exercises are implemented as Jupyter notebooks in Python 3.12 and are designed to be completed sequentially, as later exercises build on skills and concepts introduced earlier.

The 12 exercises span three broad phases:

| Phase | Exercises | Theme |
|---|---|---|
| Tabular methods | 01–07 | Python basics, finite MDPs, tabular RL algorithms |
| Supervised learning bridge | 08 | Feature engineering and neural networks for regression/classification |
| Function approximation & deep RL | 09–12 | Semi-gradient TD, policy gradients, DDPG, PPO |

Sources: [paper/paper.md:89-132](), [README.md:74-127](), [exercises/README.md:1-49]()

---

## Directory Structure

All exercises live under the `exercises/` directory, organized into two parallel subtrees:

```
exercises/
├── templates/
│   ├── ex01/
│   ├── ex02/
│   ├── ...
│   └── ex12/
└── solutions/
    ├── ex01/
    ├── ex02/
    ├── ...
    └── ex12/
```

- **`templates/`** — Notebooks with task descriptions, scaffolding code, and blank solution cells for students to fill in.
- **`solutions/`** — Complete notebooks with reference implementations.

Each `exXX/` folder typically contains one or more `.ipynb` files plus any supporting Python modules and data files required by that exercise (e.g., custom environment definitions, datasets).

Sources: [README.md:82-127](), [exercises/README.md:1-49]()

---

## Notebook Format

Exercises use the Jupyter Notebook format (`.ipynb`). Template notebooks follow a consistent structure:

- **Markdown cells** — Task description, algorithm background, and hints.
- **Pre-filled code cells** — Supporting infrastructure (environment wrappers, plotting utilities, class skeletons) that students are not required to modify.
- **Solution cells** — Blank or stub cells marked with `### BEGIN SOLUTION` / `### END SOLUTION` delimiters, which students fill in. For example, in [exercises/solutions/ex12/DDPG_and_PPO.ipynb:426-430]() the solution cells contain the DDPG actor, critic, and replay buffer initialization.

Sources: [exercises/solutions/ex12/DDPG_and_PPO.ipynb:1-100](), [exercises/README.md:1-49]()

---

## Exercise-to-Lecture Mapping

Each exercise number aligns with the corresponding lecture topic. Exercises and lectures with the same number cover the same algorithm family, but some later lectures (12 and 13) are combined into a single exercise (12).

| Exercise | Lecture | Topic | Primary Environment |
|---|---|---|---|
| 01 | 01 | Python for Scientific Computing | — |
| 02 | 02 | Markov Chains and Decision Problems | Custom analytical |
| 03 | 03 | Dynamic Programming | Beer-bachelor scenario |
| 04 | 04 | Monte Carlo Methods | Custom `RaceTrackEnv` |
| 05 | 05 | Temporal-Difference Learning | Custom `RaceTrackEnv` |
| 06 | 06 | Multi-Step Bootstrapping | `Pendulum-v1` (discretized) |
| 07 | 07 | Planning and Learning (Dyna) | Inverted pendulum |
| 08 | 08 | Supervised Learning | Electric drive dataset |
| 09 | 09 | Function Approximation Prediction | `MountainCar-v0` |
| 10 | 10 | Function Approximation Control | `MountainCar-v0` |
| 11 | 11 | Policy Gradient Methods | `LunarLander-v3` |
| 12 | 12/13 | DDPG and PPO | `GoddardEnv` (custom) |

Sources: [paper/paper.md:95-131](), [README.md:80-127]()

---

## Environment Progression

The diagram below shows how the RL environment changes across exercises, tracking the shift from discrete tabular settings to continuous deep RL environments.

**Exercise Environment Progression**

```mermaid
flowchart LR
    ex01["ex01\nNo environment\n(Python basics)"]
    ex02["ex02\nCustom MDP\n(analytical)"]
    ex03["ex03\nBeer-bachelor\n(analytical DP)"]
    ex04["ex04\nRaceTrackEnv\n(Monte Carlo)"]
    ex05["ex05\nRaceTrackEnv\n(TD Learning)"]
    ex06["ex06\nPendulum-v1\n(discretized)"]
    ex07["ex07\nInverted pendulum\n(Dyna-Q)"]
    ex08["ex08\nElectric drive\n(supervised learning)"]
    ex09["ex09\nMountainCar-v0\n(prediction only)"]
    ex10["ex10\nMountainCar-v0\n(semi-gradient Sarsa)"]
    ex11["ex11\nLunarLander-v3\n(REINFORCE / AC)"]
    ex12["ex12\nGoddardEnv\n(DDPG / PPO)"]

    ex01 --> ex02 --> ex03
    ex03 --> ex04 --> ex05
    ex05 --> ex06 --> ex07
    ex07 --> ex08
    ex08 --> ex09 --> ex10
    ex10 --> ex11 --> ex12
```

Sources: [paper/paper.md:115-131](), [README.md:80-127]()

---

## Algorithm Progression

The diagram below maps exercises to their algorithm families and the key code/class entities introduced in each.

**Key Code Entities per Exercise**

```mermaid
flowchart TD
    subgraph "Tabular Phase"
        A["ex01\n(numpy, scipy, pandas, matplotlib)"]
        B["ex02\nBellman equation\n(matrix inversion)"]
        C["ex03\nPolicy iteration\nValue iteration"]
        D["ex04\nRaceTrackEnv\ngather_experience / learn"]
        E["ex05\nTD0, Sarsa\ninteract / learn / policy"]
        F["ex06\nn-step Sarsa\nSarsa-lambda, Q-sigma"]
        G["ex07\nDyna-Q\nlearn_planning_from_experience"]
    end

    subgraph "Supervised Learning Bridge"
        H["ex08\nNeural network regression\n(PyTorch, scikit-learn)"]
    end

    subgraph "Function Approximation Phase"
        I["ex09\nSemi-gradient TD0\nRBF features, MountainCar-v0"]
        J["ex10\nSemi-gradient Sarsa\nANN (PyTorch), featurize / learn"]
        K["ex11\nREINFORCE\nActor-Critic\nPolicyNetwork, RBFSampler\nLunarLander-v3"]
        L["ex12\nDDPG_agent\nActor, Critic, ReplayBuffer\nStochActor, RolloutBuffer\nGoddardEnv"]
    end

    A --> B --> C --> D --> E --> F --> G --> H --> I --> J --> K --> L
```

Sources: [paper/paper.md:115-131](), [exercises/solutions/ex12/DDPG_and_PPO.ipynb:287-575](), [exercises/solutions/ex12/rocket_env.py:99-135]()

---

## Key Supporting Files

Several exercises include supporting Python modules that are imported directly by the notebooks:

| File | Exercise | Purpose |
|---|---|---|
| `exercises/solutions/ex12/rocket_env.py` | ex12 | Defines `GoddardEnv`, the Goddard rocket gymnasium environment |
| `exercises/solutions/ex12/DDPG_and_PPO.ipynb` | ex12 | Main notebook implementing `DDPG_agent`, `Actor`, `Critic`, `ReplayBuffer` |

The `GoddardEnv` class in [exercises/solutions/ex12/rocket_env.py:99-135]() subclasses `gym.Env` and implements the Goddard rocket optimal control problem. The `DDPG_agent` class in [exercises/solutions/ex12/DDPG_and_PPO.ipynb:402-574]() encapsulates the actor, critic, target networks, and `ReplayBuffer`, and exposes `learn`, `policy`, `critic_loss`, and `actor_loss` methods.

Sources: [exercises/solutions/ex12/rocket_env.py:1-10](), [exercises/solutions/ex12/DDPG_and_PPO.ipynb:287-400]()

---

## Python Dependencies

All exercises use Python 3.12 with pinned package versions specified in [requirements.txt:1-14]().

| Package | Role in exercises |
|---|---|
| `numpy` | Array operations throughout all exercises |
| `matplotlib`, `seaborn` | Plotting and visualization |
| `scipy` | Scientific computing (ex01, ex02) |
| `pandas`, `openpyxl` | Data loading and analysis (ex08) |
| `gymnasium` | RL environment API (ex04–ex07, ex09–ex12) |
| `pygame` | Rendering for gymnasium environments |
| `Box2D` | Physics for `LunarLander-v3` (ex11) |
| `scikit-learn` | Feature engineering, cross-validation (ex08–ex11) |
| `torch` | Neural network training (ex08, ex10–ex12) |
| `stable-baselines3` | Reference PPO/DDPG implementations (ex12) |
| `tqdm` | Progress bars during training loops |
| `jupyter` | Notebook execution environment |

For a detailed explanation of inter-library dependencies and version pins, see [Python Dependencies](#4.1).

Sources: [requirements.txt:1-14](), [paper/paper.md:68-68]()

---

## Individual Exercise Summaries

Detailed documentation for each exercise is available on dedicated pages:

- [Exercise 01: Python for Scientific Computing](#3.1)
- [Exercise 02: Markov Chains and Decision Problems](#3.2)
- [Exercise 03: Dynamic Programming](#3.3)
- [Exercise 04: Monte Carlo Methods](#3.4)
- [Exercise 05: Temporal-Difference Learning](#3.5)
- [Exercise 06: Multi-Step Bootstrapping](#3.6)
- [Exercise 07: Planning and Learning with Dyna](#3.7)
- [Exercise 08: Supervised Learning for Electric Drive Prediction](#3.8)
- [Exercise 09: Function Approximation Prediction](#3.9)
- [Exercise 10: Function Approximation Control](#3.10)
- [Exercise 11: Policy Gradient Methods](#3.11)
- [Exercise 12/13: DDPG and PPO](#3.12)

---

# Page: Exercise 01: Python for Scientific Computing

# Exercise 01: Python for Scientific Computing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exercises/solutions/ex01/01_introduction.ipynb](exercises/solutions/ex01/01_introduction.ipynb)
- [exercises/solutions/ex01/03_python_overview.ipynb](exercises/solutions/ex01/03_python_overview.ipynb)
- [exercises/templates/ex01/01_introduction.ipynb](exercises/templates/ex01/01_introduction.ipynb)
- [exercises/templates/ex01/03_python_overview.ipynb](exercises/templates/ex01/03_python_overview.ipynb)
- [exercises/templates/ex01/04_python_detailed.ipynb](exercises/templates/ex01/04_python_detailed.ipynb)
- [exercises/templates/ex01/05_numpy.ipynb](exercises/templates/ex01/05_numpy.ipynb)
- [exercises/templates/ex01/06_matplotlib.ipynb](exercises/templates/ex01/06_matplotlib.ipynb)
- [exercises/templates/ex01/07_scipy.ipynb](exercises/templates/ex01/07_scipy.ipynb)
- [exercises/templates/ex01/08-01_pandas.ipynb](exercises/templates/ex01/08-01_pandas.ipynb)
- [exercises/templates/ex01/08-02_pandas-apply.ipynb](exercises/templates/ex01/08-02_pandas-apply.ipynb)
- [exercises/templates/ex01/Pandas_Live_Demo.ipynb](exercises/templates/ex01/Pandas_Live_Demo.ipynb)
- [exercises/templates/ex01/readme.md](exercises/templates/ex01/readme.md)

</details>



This page describes the first exercise in the reinforcement learning course: a Python crash-course covering the scientific computing tools used throughout all subsequent exercises. This exercise does not yet introduce any RL concepts — it establishes the prerequisite Python and library knowledge needed starting from Exercise 02. For an overview of how all exercises relate to the course structure, see [Exercises](#3).

---

## Purpose and Scope

Exercise 01 is a self-contained Python primer. It covers:

- Python language fundamentals (data types, collections, control flow, functions, classes)
- NumPy for numerical array computation
- Matplotlib for 2D visualization
- SciPy for scientific algorithms (interpolation, FFT, optimization)
- Pandas for tabular data manipulation
- Jupyter notebook operation

The exercise was adapted from the Python crash-course offered by the "Nachrichtentechnik" and "Elektrische Messtechnik" departments at the home institution.

Sources: [exercises/templates/ex01/readme.md:1-5](), [exercises/solutions/ex01/01_introduction.ipynb:15-21]()

---

## Directory Structure

Each exercise in the repository is split into a `templates` directory (student-facing, with solution cells removed) and a `solutions` directory (complete).

```
exercises/
├── templates/
│   └── ex01/
│       ├── 01_introduction.ipynb
│       ├── 03_python_overview.ipynb
│       ├── 04_python_detailed.ipynb
│       ├── 05_numpy.ipynb
│       ├── 06_matplotlib.ipynb
│       ├── 07_scipy.ipynb
│       ├── 08-01_pandas.ipynb
│       ├── 08-02_pandas-apply.ipynb
│       ├── Pandas_Live_Demo.ipynb
│       └── readme.md
└── solutions/
    └── ex01/
        ├── 01_introduction.ipynb
        └── 03_python_overview.ipynb
```

Template notebooks contain `# YOUR CODE HERE` / `raise NotImplementedError()` placeholders in student solution cells. Solution notebooks contain completed implementations between `### BEGIN SOLUTION` and `### END SOLUTION` markers.

Sources: [exercises/templates/ex01/03_python_overview.ipynb:795-800](), [exercises/solutions/ex01/03_python_overview.ipynb:914-918]()

---

## Notebook Sequence

**Notebook sequence and topic coverage:**

```mermaid
flowchart TD
  n01["01_introduction.ipynb\nPython vs MATLAB, library overview,\nNumPy+Matplotlib quickstart"]
  n03["03_python_overview.ipynb\nDatatypes, collections, loops,\ncomprehensions, functions, classes"]
  n04["04_python_detailed.ipynb\nOperators, variables, data types,\nstrings, control flow (extended)"]
  n05["05_numpy.ipynb\nArrays, basic ops, indexing,\nshape, linear algebra"]
  n06["06_matplotlib.ipynb\nFigure/axes, plot styles,\nsubplots, labels, legends"]
  n07["07_scipy.ipynb\nInterpolation, FFT,\ncurve fitting"]
  n0801["08-01_pandas.ipynb\nDataFrame I/O, filtering,\nstatistical operations"]
  n0802["08-02_pandas-apply.ipynb\nDataFrame.apply,\nSeries.apply, DataFrame.map"]
  n01 --> n03 --> n04 --> n05 --> n06 --> n07 --> n0801 --> n0802
```

Sources: [exercises/templates/ex01/]()

---

## Notebook Details

### `01_introduction.ipynb` — Introduction

Provides context for why Python is used over MATLAB, and demonstrates a minimal NumPy + Matplotlib workflow.

**MATLAB vs. Python comparison (as presented in notebook):**

| Feature | MATLAB | Python |
|---|---|---|
| License | Commercial | Open Source |
| Package Management | MATLAB Toolkits | `conda` or `pip` |
| Programming Paradigm | Mainly procedural | Object-oriented |
| Language Type | Mathematical language | General-purpose |
| Namespacing | No namespaces for core functions | Namespaced (e.g., `plt.plot`) |

**Common libraries listed:**

| Library | Purpose |
|---|---|
| `numpy` | Vector/matrix operations, numeric computing |
| `matplotlib` | Plotting |
| `pandas` / `polars` | Table operations |
| `scikit-learn` | Machine learning |
| `tensorflow` / `torch` | Neural networks |
| `sympy` | Symbolic computation |
| `seaborn` | Alternative plotting |

The quickstart code cell demonstrates `np.arange`, `np.sin`, `np.pi`, and `plt.plot` in a single voltage waveform example.

Sources: [exercises/solutions/ex01/01_introduction.ipynb:36-110](), [exercises/templates/ex01/01_introduction.ipynb:44-108]()

---

### `03_python_overview.ipynb` — Python Overview

Covers practical Python essentials. Template cells have `raise NotImplementedError()` placeholders; the solution notebook provides complete implementations.

**Topics and key constructs:**

| Section | Key Constructs |
|---|---|
| Jupyter shortcuts | `Shift+Tab`, `Strg+Enter`, `Shift+Enter`, `a`, `b`, `m`, `y` |
| Datatypes | `int`, `float`, `complex`, `str` (single/double/triple quote variants), f-strings |
| Arithmetic | `+`, `-`, `*`, `/`, `**`, `//` |
| Collections | `list`, `tuple`, `dict` |
| List operations | `.append()`, `.extend()`, indexing `[0]`, `[-1]`, slicing `[0:-1:2]` |
| Dict operations | `.keys()`, `.values()`, `.items()` |
| Conditions | `if`, `elif`, `else`, `and`, `or`, `is None`, `is not None` |
| Loops | `for ... in`, `range(len(...))`, `enumerate(...)` |
| Comprehensions | List: `[expr for x in l if cond]`, Dict: `{k: v for k in l if cond}` |
| Functions | `def`, positional args, keyword args, docstrings |
| Classes | `class`, `__init__`, `self`, instance methods |

**Graded exercises in `03_python_overview.ipynb`:**

1. Build a list of the first 10 alphabet letters.
2. Reverse that list.
3. Construct a `dict` with keys `'A'` (forward) and `'B'` (reversed).
4. Create tuples-of-dicts and iterate to print key/value pairs.
5. Write a `Cat` class with `__init__(breed)` and `pet()` method.
6. Write a `CrazyCatLady` class with a `cats` attribute list and a `throw()` method.

Sources: [exercises/solutions/ex01/03_python_overview.ipynb:15-1262](), [exercises/templates/ex01/03_python_overview.ipynb:18-909]()

---

### `04_python_detailed.ipynb` — Extended Python Reference

A more thorough reference notebook (no graded exercises), covering Python language semantics in detail.

**Topics:**

- Python as open-source, object-oriented, interpreter-based language
- Indentation rules and comment syntax (`#`)
- Built-in `help()` function
- Variable assignment, multi-assignment (`x = y = 1`)
- Core types: `int`, `float`, `complex`, `bool`, `str`
- Arithmetic operators: `+`, `-`, `/`, `%`, `*`, `//`, `**`
- Relational operators: `==`, `!=`, `<`, `>`, `<=`, `>=`
- Boolean/bitwise operators: `and`, `or`, `not`, `&`, `|`, `^`, `~`, `>>`, `<<`
- Integer precision: Python integers have arbitrary precision (`11**300` works; `11.0**300` raises `OverflowError`)

Sources: [exercises/templates/ex01/04_python_detailed.ipynb:1-484]()

---

### `05_numpy.ipynb` — NumPy

Demonstrates NumPy array operations used throughout all later RL exercises.

**NumPy API covered:**

```mermaid
mindmap
  root["numpy (np)"]
    ArrayCreation["Array Creation"]
      np_array["np.array()"]
      np_zeros["np.zeros()"]
      np_ones["np.ones()"]
      np_arange["np.arange()"]
      np_linspace["np.linspace()"]
    Properties["Array Properties"]
      dtype[".dtype"]
      shape[".shape"]
    Operations["Element-wise Operations"]
      arithmetic["+-*/** operators"]
      np_sin["np.sin()"]
      boolean["b < 4 (boolean array)"]
    Aggregation["Aggregation"]
      min[".min()"]
      max[".max()"]
      sum[".sum()"]
      mean[".mean()"]
    IndexingSlicing["Indexing / Slicing"]
      single["a[2,2]"]
      row["a[1,:]"]
      col["a[:,1]"]
    LinearAlgebra["numpy.linalg"]
      norm["np.linalg.norm()"]
      solve["np.linalg.solve()"]
    Reshape["Reshape"]
      reshape[".reshape()"]
```

The linear algebra section specifically demonstrates `np.linalg.solve(m, n)` for solving `m * x = n`, which is directly used in Exercise 02 (Markov chains) and Exercise 03 (dynamic programming) for matrix inversion.

Sources: [exercises/templates/ex01/05_numpy.ipynb:1-510]()

---

### `06_matplotlib.ipynb` — Matplotlib

Covers the Matplotlib `pyplot` interface used in every subsequent exercise for policy and value function visualization.

**Matplotlib workflow:**

```mermaid
flowchart LR
  A["plt.figure()"] --> B["fig.add_subplot(rows, cols, num)"]
  B --> C["ax.plot(x, y, style, label=...)"]
  C --> D["ax.set_xlim / ax.set_ylim"]
  D --> E["ax.legend()"]
  E --> F["ax.set_xlabel / ax.set_ylabel / ax.set_title"]
  F --> G["ax.grid(True)"]
  G --> H["plt.show()"]
```

**Line style string format:** `'[color][linestyle][marker]'`

| Type | Options |
|---|---|
| Color | `'r'` `'g'` `'b'` `'c'` `'m'` `'y'` `'k'` `'w'` |
| Line style | `'-'` `'--'` `':'` `'-.'` |
| Marker | `'.'` `'o'` `'^'` |

Additional topics: `ax.twinx()` for dual y-axes, `fig.add_subplot(2, 3, i+1)` grid layout with `plt.tight_layout()`.

Sources: [exercises/templates/ex01/06_matplotlib.ipynb:1-400]()

---

### `07_scipy.ipynb` — SciPy

Introduces three SciPy submodule areas.

| Submodule | Function | Use |
|---|---|---|
| `scipy.interpolate` | `interp1d(x, y, kind='linear'\|'cubic')` | Reconstruct signals between samples |
| `scipy.fftpack` | `rfft(u_t)`, `rfftfreq(size, step)` | Frequency-domain analysis of a signal |
| `scipy.optimize` | `curve_fit(test_func, x_data, y_data, p0=[...])` | Fit a parameterized function to noisy data |

The SciPy notebook does not include graded exercises; it is a demonstration notebook with annotated code cells.

Sources: [exercises/templates/ex01/07_scipy.ipynb:1-389]()

---

### `08-01_pandas.ipynb` — Pandas Introduction

Covers `pandas.DataFrame` creation, I/O, filtering, and statistics.

**Key operations demonstrated:**

| Operation | Method/Function |
|---|---|
| Read CSV | `pd.read_csv(path, sep, decimal, usecols)` |
| Read Excel | `pd.read_excel(path)` |
| Write CSV | `df.to_csv(path, sep, decimal)` |
| Filter rows | `df.query('col < value')` |
| Filter columns | `df.filter(items=[...])` |
| Sort | `df.sort_values(by=[...])` |
| Set index | `df.set_index(keys=[...])` |
| Stats | `df.sum()`, `df.mean()`, `df.median()`, `df.std()`, `df['col'].describe()` |
| Plot | `df.plot()`, `df['col'].plot()` |

Sources: [exercises/templates/ex01/08-01_pandas.ipynb:1-367]()

---

### `08-02_pandas-apply.ipynb` — Advanced Pandas: apply / map

Demonstrates functional-style operations over DataFrame rows and columns.

| Method | Axis | Description |
|---|---|---|
| `df.apply(func, axis=1)` | Row-wise | Passes each row as a `pd.Series` to `func` |
| `df.apply(func, axis=0)` | Column-wise | Passes each column to `func` |
| `df.map(func)` | Element-wise | Applies `func` to every individual cell |
| `s.apply(func)` | Element-wise on Series | Equivalent to `map` on a `pd.Series` |

The notebook demonstrates multi-output functions by returning a `pd.Series` from the applied function, resulting in a new multi-column DataFrame.

Sources: [exercises/templates/ex01/08-02_pandas-apply.ipynb:1-370]()

---

### `Pandas_Live_Demo.ipynb` — Pandas Live Demo

An additional free-form demonstration notebook (no graded exercises). Shows:

- `pd.DataFrame` construction from `np.array`
- `.iloc[:, 0:3]` and `.loc[:, ['a', 'b']]` indexing variants
- `seaborn.jointplot` for bivariate density visualization (`kind='kde'`)
- `df.corr()` for correlation matrices
- Column arithmetic: `df['X3'] = df['X1'] + 0.5*df['X2']`

Sources: [exercises/templates/ex01/Pandas_Live_Demo.ipynb:1-244]()

---

## Exercise–Library Dependency Map

The following diagram maps each notebook to the Python library it introduces and to the downstream exercises that depend on it.

```mermaid
flowchart TD
  n03["03_python_overview.ipynb\n(Python core)"]
  n05["05_numpy.ipynb\n(numpy)"]
  n06["06_matplotlib.ipynb\n(matplotlib.pyplot)"]
  n07["07_scipy.ipynb\n(scipy.interpolate,\nscipy.fftpack,\nscipy.optimize)"]
  n0801["08-01_pandas.ipynb\n(pandas.DataFrame)"]
  n0802["08-02_pandas-apply.ipynb\n(DataFrame.apply,\nSeries.apply)"]

  ex02["Ex02: Markov Chains\n(numpy arrays, matrix ops)"]
  ex03["Ex03: Dynamic Programming\n(numpy.linalg.solve)"]
  ex04["Ex04: Monte Carlo\n(numpy, matplotlib)"]
  ex08["Ex08: Supervised Learning\n(pandas, scikit-learn)"]

  n03 --> ex02
  n05 --> ex02
  n05 --> ex03
  n05 --> ex04
  n06 --> ex04
  n0801 --> ex08
  n0802 --> ex08
```

Sources: [exercises/templates/ex01/](), [exercises/solutions/ex01/]()

---

## Running the Notebooks

The `readme.md` in `exercises/templates/ex01/` describes two modes of use:

**Local (recommended):**
```
jupyter notebook
```
Requires Anaconda installation. See [Getting Started](#1.2) for environment setup and `requirements.txt` details.

**Remote (cloud options):**

| Option | Type |
|---|---|
| Paperspace Gradient | Free |
| Google Colab | Free |
| Kaggle Kernels | Free |
| AWS SageMaker | Paid |
| Google Compute Platform | Paid (full server) |

Sources: [exercises/templates/ex01/readme.md:1-33]()

---

# Page: Exercise 02: Markov Chains and Decision Problems

# Exercise 02: Markov Chains and Decision Problems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exercises/solutions/ex02/Ex2.ipynb](exercises/solutions/ex02/Ex2.ipynb)
- [exercises/templates/ex02/Ex2.ipynb](exercises/templates/ex02/Ex2.ipynb)
- [exercises/templates/ex02/Hangover_MDP_Graph.png](exercises/templates/ex02/Hangover_MDP_Graph.png)
- [exercises/templates/ex02/Hangover_MDP_Graph.svg](exercises/templates/ex02/Hangover_MDP_Graph.svg)
- [exercises/templates/ex02/Last_Beer_Graph.png](exercises/templates/ex02/Last_Beer_Graph.png)
- [exercises/templates/ex02/Last_Beer_Graph.svg](exercises/templates/ex02/Last_Beer_Graph.svg)
- [exercises/templates/ex03/Beer-Bachelor.png](exercises/templates/ex03/Beer-Bachelor.png)

</details>



This page documents the structure and content of Exercise 02, which introduces the formal mathematical foundations of Markov chains (MCs) and Markov decision processes (MDPs). Students work through two thematic scenarios — the "Last Beer" chain and the "Hangover MDP" — to build up from pure state transitions through reward processes to full policy evaluation. All computations are performed in Python using NumPy.

For the dynamic programming methods that follow from these foundations, see [Exercise 03: Dynamic Programming](#3.3). For the broader exercise overview and file layout, see [Exercises](#3).

---

## Notebook Files

| File | Purpose |
|---|---|
| `exercises/templates/ex02/Ex2.ipynb` | Student template with blank answer cells |
| `exercises/solutions/ex02/Ex2.ipynb` | Reference solution with full worked answers |
| `exercises/templates/ex02/Last_Beer_Graph.png` | State diagram for the Markov chain scenario |
| `exercises/templates/ex02/Hangover_MDP_Graph.png` | State/action diagram for the MDP scenario |
| `exercises/templates/ex02/Hangover_MDP_Graph.svg` | Editable SVG source of the MDP diagram |

Sources: [exercises/templates/ex02/Ex2.ipynb:1-20](), [exercises/solutions/ex02/Ex2.ipynb:1-20]()

---

## Problem Structure Overview

The notebook contains seven sequentially dependent problems, divided into two scenarios.

**Diagram: Problem Sequence**

```mermaid
flowchart TD
    P1["Problem 1\nMarkov Chain: P_xx matrix"]
    P2["Problem 2\nStationary distribution"]
    P3["Problem 3\nBellman state-value v_X\n(Last Beer)"]
    P4["Problem 4\nMDP: P_xx_lazy / P_xx_productive"]
    P5["Problem 5\nPolicy evaluation for lazy and productive"]
    P6["Problem 6\nAction-value q_XU (fifty-fifty policy)"]
    P7["Problem 7\nStochastic policy sweep over alpha"]

    P1 --> P2 --> P3
    P4 --> P5 --> P6 --> P7
```

Sources: [exercises/solutions/ex02/Ex2.ipynb:15-590]()

---

## Scenario 1: "Last Beer" Markov Chain (Problems 1–3)

### States

The chain has six states, encoded as the row/column indices of all matrices:

| Index | State |
|---|---|
| 0 | Initial Beer |
| 1 | Meet Friends |
| 2 | Pizza |
| 3 | Another Beer |
| 4 | "Last Beer" |
| 5 | Sleep |

### Problem 1 — State Transition Matrix `P_xx`

Students read the provided directed graph (`Last_Beer_Graph.png`) and manually define the 6×6 row-stochastic transition matrix `P_xx`. Each row represents the current state; each column represents the next state. Row sums equal 1.

The solution matrix is:

```
P_xx = [[0,   0.6, 0.3, 0,   0,   0.1],
        [0,   0,   0.4, 0.4, 0.1, 0.1],
        [0,   0,   0,   0.7, 0,   0.3],
        [0,   0,   0,   0.6, 0.3, 0.1],
        [0,   0,   0,   0,   0,   1  ],
        [0,   0,   0,   0,   0,   1  ]]
```

Sources: [exercises/solutions/ex02/Ex2.ipynb:53-65]()

### Problem 2 — Stationary Distribution

The stationary distribution satisfies `p = p @ P_xx`. Rearranging:

```
p @ (I_6 - P_xx) = 0
```

Given the chain structure, states 0–4 are transient and "Sleep" (index 5) is the single absorbing state. The solution is `p = [0, 0, 0, 0, 0, 1]`. The interpretation stated in the solution notebook is: "In the end we all go to sleep."

Sources: [exercises/solutions/ex02/Ex2.ipynb:99-126]()

### Problem 3 — State-Value via Matrix Inversion

The Bellman equation for a Markov reward process is:

```
v_X = r_X + gamma * P_xx @ v_X
```

Rearranging to closed form:

```
v_X = (I_6 - gamma * P_xx)^(-1) @ r_X
```

The reward vector used is `r_X = [+1, +1, +2, +1, -3, 0]`.

**Diagram: Bellman Matrix Inversion (Problem 3 code path)**

```mermaid
flowchart LR
    rX["r_X\nnp.array 6x1"]
    Pxx["P_xx\nnp.array 6x6"]
    gamma["gamma\nscalar 0.9 or 0.1"]
    eye["np.eye(6)"]
    inv["np.linalg.inv(...)"]
    matmul["np.matmul / @"]
    vX["v_X\nstate-value vector 6x1"]

    gamma --> matmul
    Pxx --> matmul
    eye --> matmul
    matmul --> inv
    inv --> vX
    rX --> vX
```

The Python implementation is:

```python
v_X = np.matmul(np.linalg.inv(np.eye(6) - gamma * P_xx), r_X)
```

Sources: [exercises/solutions/ex02/Ex2.ipynb:228-250]()

**Effect of gamma:**

| `gamma` | Most valuable state | Reason |
|---|---|---|
| 0.9 | Initial Beer | High expected future rewards along reachable paths |
| 0.1 | Pizza | Short-sighted evaluation; Pizza has highest immediate reward (+2) |

Sources: [exercises/solutions/ex02/Ex2.ipynb:186-199]()

---

## Scenario 2: "Hangover" MDP (Problems 4–7)

### States and Actions

| Index | State |
|---|---|
| 0 | Hangover |
| 1 | Sleep |
| 2 | More Sleep |
| 3 | Visit Lecture |
| 4 | Study |
| 5 | Pass the Exam |

Two discrete actions are available in every state:
- `u = Lazy`
- `u = Productive`

### Problem 4 — Action-Conditioned Transition Matrices

Students read `Hangover_MDP_Graph.png` and construct two separate 6×6 matrices:

- `P_xx_lazy` — transitions under the Lazy policy
- `P_xx_productive` — transitions under the Productive policy

```
P_xx_lazy =
[[0,   1,   0,   0,   0,   0  ],
 [0,   0,   1,   0,   0,   0  ],
 [0,   0,   1,   0,   0,   0  ],  # More Sleep absorbs itself (lazy)
 [0,   0,   0,   0,   0.8, 0.2],
 [0,   0,   1,   0,   0,   0  ],
 [0,   0,   0,   0,   0,   1  ]]

P_xx_productive =
[[0.7, 0,   0,   0.3, 0,   0  ],
 [0,   0,   0.4, 0.6, 0,   0  ],
 [0,   0,   0.5, 0,   0.5, 0  ],
 [0,   0,   0,   0,   1,   0  ],
 [0,   0,   0,   0,   0.1, 0.9],
 [0,   0,   0,   0,   0,   1  ]]
```

Sources: [exercises/solutions/ex02/Ex2.ipynb:303-323](), [exercises/templates/ex02/Ex2.ipynb:262-283]()

### Problem 5 — Policy Evaluation via Bellman Inversion

Reward vector: `r_X = [-1, -1, -1, -1, -1, 0]`. The -1 penalty per non-terminal step encodes a cost of time; "Pass the Exam" has zero cost.

The same matrix inversion formula is applied once for each policy:

```python
for P_xx in [P_xx_lazy, P_xx_productive]:
    v_X = np.linalg.inv(np.eye(6) - gamma * P_xx) @ r_X
    print(v_X)
```

Sample outputs (`gamma = 0.9`):

| State | Lazy | Productive |
|---|---|---|
| Hangover | -10.0 | -4.15 |
| Sleep | -10.0 | -3.05 |
| More Sleep | -10.0 | -2.72 |
| Visit Lecture | -8.2 | -1.99 |
| Study | -10.0 | -1.10 |
| Pass the Exam | 0.0 | 0.0 |

The productive policy reaches the terminal state faster, yielding less accumulated penalty.

**Bonus — Geometric Series for `More Sleep` under Lazy policy:**

The "More Sleep" state under the lazy policy is absorbing (self-loop with probability 1). The state-value is the infinite geometric sum:

```python
v_3 = -1 * 1 / (1 - 0.9)   # = -10.0
```

Sources: [exercises/solutions/ex02/Ex2.ipynb:407-469]()

### Problem 6 — Action-Value Function `q_XU`

A stochastic policy is parameterised by `alpha`:

```
π(Productive | x) = alpha
π(Lazy | x)       = 1 - alpha
```

For `alpha = 0.5` (fifty-fifty policy), the mixed transition matrix is:

```python
P_xx_mean = alpha * P_xx_productive + (1 - alpha) * P_xx_lazy
```

State-values under the mixed policy are computed first, then action-values are computed via the Bellman expectation equation:

```
q_π(x, u) = R^u_x + gamma * sum_{x'} P^u_{xx'} * v_π(x')
```

In NumPy:

```python
v_X = np.linalg.inv(np.eye(6) - gamma * P_xx_mean) @ r_X
transition_tabs = np.dstack([P_xx_lazy, P_xx_productive])
q_XU = r_X + gamma * np.squeeze(np.transpose(transition_tabs, [0, 2, 1]) @ v_X)
```

`q_XU` is a `(6, 2)` matrix — rows are states, columns are `[Lazy, Productive]`.

**Diagram: Data Flow for `q_XU` Computation**

```mermaid
flowchart TD
    Plazy["P_xx_lazy\n6x6"]
    Pprod["P_xx_productive\n6x6"]
    alpha["alpha=0.5"]
    Pmean["P_xx_mean\n= alpha*P_prod + (1-alpha)*P_lazy"]
    vX["v_X\n= inv(I - gamma*P_mean) @ r_X"]
    dstack["transition_tabs\n= np.dstack([P_lazy, P_prod])\nshape: 6x6x2"]
    qXU["q_XU\nshape: 6x2\nrows=states, cols=[Lazy, Productive]"]

    Plazy --> Pmean
    Pprod --> Pmean
    alpha --> Pmean
    Pmean --> vX
    Plazy --> dstack
    Pprod --> dstack
    dstack --> qXU
    vX --> qXU
```

Sources: [exercises/solutions/ex02/Ex2.ipynb:539-571]()

### Problem 7 — Stochastic Policy Sweep

State-values are computed for 1000 evenly spaced values of `alpha` between 0 and 1. The key observation is that the state-values of "Visit Lecture" and "Study" (dashed lines in the plot) improve monotonically as `alpha` increases — more productive behaviour leads to faster exam passage and lower total penalty.

The computation is vectorised over all `alpha` values simultaneously:

```python
alphas = alphas.reshape(-1, 1, 1)               # shape: (1000, 1, 1)
P_xx_mean = alphas * P_xx_productive + (1 - alphas) * P_xx_lazy  # (1000, 6, 6)
v_n_alpha = np.squeeze(
    np.linalg.inv(np.eye(6).reshape(1, 6, 6) - gamma * P_xx_mean) @ r_X
).T                                              # shape: (6, 1000)
```

The plot is rendered by locked code in the notebook that iterates `v_n_alpha` rows against state names:

```python
states = ["Hangover", "Sleep", "More Sleep", "Visit Lecture", "Study", "Pass Exam"]
for state, vnalp in zip(states, v_n_alpha):
    ls = '--' if state in ['Visit Lecture', 'Study'] else '-'
    plt.plot(alphas, vnalp, ls=ls, label=r"$x=${}".format(state))
```

Sources: [exercises/solutions/ex02/Ex2.ipynb:609-654](), [exercises/templates/ex02/Ex2.ipynb:559-572]()

---

## Key Variables and Their Roles

| Variable | Shape | Description |
|---|---|---|
| `P_xx` | `(6, 6)` | Markov chain transition matrix |
| `P_xx_lazy` | `(6, 6)` | MDP transition matrix under Lazy action |
| `P_xx_productive` | `(6, 6)` | MDP transition matrix under Productive action |
| `P_xx_mean` | `(6, 6)` or `(N, 6, 6)` | Mixed policy transition; `alpha * P_prod + (1-alpha) * P_lazy` |
| `r_X` | `(6, 1)` | Per-state reward vector |
| `v_X` | `(6, 1)` | State-value vector (output of Bellman inversion) |
| `q_XU` | `(6, 2)` | Action-value matrix; columns index `[Lazy, Productive]` |
| `v_n_alpha` | `(6, N)` | State-values over `N` policy interpolation points |
| `gamma` | scalar | Discount factor (0.9 or 0.1 depending on sub-question) |
| `alpha` | scalar or `(N,)` | Probability of choosing the Productive action |

Sources: [exercises/solutions/ex02/Ex2.ipynb:228-250](), [exercises/solutions/ex02/Ex2.ipynb:407-432](), [exercises/solutions/ex02/Ex2.ipynb:539-571](), [exercises/solutions/ex02/Ex2.ipynb:623-654]()

---

## Mathematical Concepts Covered

| Concept | Equation | Exercise reference |
|---|---|---|
| Stationary distribution | `p = p @ P_xx` | Problem 2 |
| Bellman state-value equation | `v = r + γ P v` | Problems 3, 5 |
| Closed-form Bellman inversion | `v = (I − γP)⁻¹ r` | Problems 3, 5 |
| Geometric series (infinite horizon) | `v = r / (1 − γ)` | Problem 5 bonus |
| Mixed policy transition | `P̄ = α P_prod + (1−α) P_lazy` | Problems 6, 7 |
| Bellman expectation equation (action-value) | `q(x,u) = R^u_x + γ Σ P^u_{xx'} v(x')` | Problem 6 |

---

# Page: Exercise 03: Dynamic Programming

# Exercise 03: Dynamic Programming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exercises/solutions/ex03/Ex3.ipynb](exercises/solutions/ex03/Ex3.ipynb)
- [exercises/templates/ex02/readme.md](exercises/templates/ex02/readme.md)
- [exercises/templates/ex03/Ex3.ipynb](exercises/templates/ex03/Ex3.ipynb)

</details>



This page documents Exercise 03, which introduces dynamic programming (DP) for solving Markov Decision Problems when a full model of the environment is available. It covers policy evaluation by matrix inversion, exhaustive policy search, deterministic value iteration, and value iteration with stochastic rewards. This exercise builds directly on the Bellman equation mechanics introduced in Exercise 02 (see [Exercise 02: Markov Chains and Decision Problems](#3.2)) and precedes the model-free methods introduced in Exercise 04 onward.

---

## Scenario: The Beer-Bachelor Problem

The exercise uses a fictional "beer-bachelor" scenario throughout all four parts. An agent starts at home, visits exactly three pubs chosen from six available venues, and returns home. At each stage, the agent picks either the "up" or "down" branch of a binary tree. This structure creates a deterministic, finite, episodic MDP with 8 states.

**State space (ordered index 0–7):**

| Index | State |
|-------|-------|
| 0 | Start: Home |
| 1 | Auld Triangle |
| 2 | Lötlampe |
| 3 | Globetrotter |
| 4 | Black Sheep |
| 5 | Limericks |
| 6 | Fat Louis |
| 7 | End: Home |

Rewards are negative values representing travel distances between locations.

**Graph structure of the MDP:**

```mermaid
graph LR
  s0["Start: Home (0)"]
  s1["Auld Triangle (1)"]
  s2["Lötlampe (2)"]
  s3["Globetrotter (3)"]
  s4["Black Sheep (4)"]
  s5["Limericks (5)"]
  s6["Fat Louis (6)"]
  s7["End: Home (7)"]

  s0 -->|"-3 (up)"| s1
  s0 -->|"-1 (down)"| s2
  s1 -->|"-2 (up)"| s3
  s1 -->|"-4 (down)"| s4
  s2 -->|"-3 (up)"| s3
  s2 -->|"-5 (down)"| s4
  s3 -->|"-4 (up)"| s5
  s3 -->|"-5 (down)"| s6
  s4 -->|"-5 (up)"| s5
  s4 -->|"-6 (down)"| s6
  s5 -->|"-6"| s7
  s6 -->|"-7"| s7
```

Sources: [exercises/solutions/ex03/Ex3.ipynb:100-145]()

---

## Part 1 — Policy Evaluation by Matrix Inversion

The 50/50 policy assigns equal probability (0.5) to taking either the "up" or "down" branch at every decision state. State values under this stochastic policy are computed via direct matrix inversion using the Bellman expectation equation:

$$v_\mathcal{X} = (I - \gamma \mathcal{P}_{xx'})^{-1} \mathcal{R}_\mathcal{X}$$

**Parameters used:**
- `gamma = 0.9`
- 8×8 state transition matrix `P_xx` (all 0.5/0.5 split at branching states)
- Expected reward vector `r_X` (computed from the 50/50 weighting of transition rewards)

**Expected reward vector under 50/50 policy:**

| State | Expected Reward |
|-------|----------------|
| Start: Home | −2.0 |
| Auld Triangle | −3.0 |
| Lötlampe | −4.0 |
| Globetrotter | −4.5 |
| Black Sheep | −5.5 |
| Limericks | −6.0 |
| Fat Louis | −7.0 |
| End: Home | 0.0 |

**Computed state values (solution output):**

| State | v(x) |
|-------|------|
| Start: Home | −13.94 |
| Auld Triangle | −12.77 |
| Lötlampe | −13.77 |
| Globetrotter | −10.35 |
| Black Sheep | −11.35 |
| Limericks | −6.00 |
| Fat Louis | −7.00 |
| End: Home | 0.00 |

The core computation uses `np.linalg.inv` and `np.matmul` applied to the `(I - gamma*P_xx)` system.

Sources: [exercises/solutions/ex03/Ex3.ipynb:176-201]()

---

## Part 2 — Exhaustive Policy Search

This part uses `gamma = 1`. At each of the three decision steps, there are exactly 2 choices, producing $N^k = 2^3 = 8$ total paths. All 8 paths are enumerated by hand and their cumulative travel-distance rewards are compared.

**All possible paths and their total rewards:**

| Path | Total Reward |
|------|-------------|
| Home → Auld Triangle → Globetrotter → Limericks | −15 |
| Home → Auld Triangle → Globetrotter → Fat Louis | −17 |
| Home → Auld Triangle → Black Sheep → Limericks | −18 |
| Home → Auld Triangle → Black Sheep → Fat Louis | −20 |
| Home → Lötlampe → Globetrotter → Limericks | −14 |
| Home → Lötlampe → Globetrotter → Fat Louis | −16 |
| Home → Lötlampe → Black Sheep → Limericks | −17 |
| Home → Lötlampe → Black Sheep → Fat Louis | −19 |

The optimal path (least negative total) is: **Home → Lötlampe → Globetrotter → Limericks** with reward **−14**.

The number of comparisons required is $N^k - 1 = 2^3 - 1 = 7$, where $k$ is the number of decision steps and $N$ is the number of options per step.

Sources: [exercises/solutions/ex03/Ex3.ipynb:241-263]()

---

## Part 3 — Deterministic Value Iteration

Rather than enumerating all paths, this part applies value iteration backwards from the terminal state using the update rule:

$$v_{i+1}^*(x_k) = \max_u \left(r_{k+1} + v_i^*(x_{k+1})\right)$$

**Key insight:** By propagating backwards from the end state, convergence is achieved in a single sweep (one policy improvement step).

**Backward computation trace (γ = 1):**

```mermaid
flowchart RL
  s7["End: Home\nv=0"]
  s5["Limericks\nv=-6"]
  s6["Fat Louis\nv=-7"]
  s3["Globetrotter\nv=-10 (choose Li)"]
  s4["Black Sheep\nv=-11 (choose Li)"]
  s1["Auld Triangle\nv=-12 (choose G)"]
  s2["Lötlampe\nv=-13 (choose G)"]
  s0["Start: Home\nv=-14 (choose Lo)"]

  s5 -->|"-6"| s7
  s6 -->|"-7"| s7
  s3 -->|"-4+(-6)=-10"| s5
  s4 -->|"-5+(-6)=-11"| s5
  s1 -->|"-2+(-10)=-12"| s3
  s2 -->|"-3+(-10)=-13"| s3
  s0 -->|"-1+(-13)=-14"| s2
```

**Comparison count:** Value comparisons at branching states only. Limericks and Fat Louis have no choice; the remaining 5 states each require one comparison, so total comparisons = $Nk - 1 = 2 \times 3 - 1 = 5$. This is significantly fewer than the 7 required by exhaustive search, and the gap grows for larger problems.

Sources: [exercises/solutions/ex03/Ex3.ipynb:302-381]()

---

## Part 4 — Value Iteration in Stochastic Environments

This part extends the scenario: pubs now offer random "happy hour" bonuses. State transitions remain deterministic (you always reach the pub you choose), but the reward at each pub is stochastic — determined by that pub's number of happy-hour days per week.

### Stochastic Reward Structure

The expected reward for a transition is computed as:

$$\mathcal{R}^u_{x} = r_{\text{way}} + p_{xr_+} \cdot r_+ + (1 - p_{xr_+}) \cdot r_-$$

where $r_- = 0$ in all cases. This is pre-computed in the solution as `expected_rewards`.

**Data arrays (rows = up action, down action; columns = states 0–6):**

| Array | Description | Code variable |
|-------|-------------|---------------|
| Fixed travel reward | Negative distance per leg | `r_ways` |
| Happy-hour probability | Per state/action | `p_xr` |
| Happy-hour bonus value | Per state/action | `r_happy` |
| Combined expected reward | Sum of above | `expected_rewards` |

### Value Iteration Algorithm (Pseudocode)

```
init: v(x) = 0 for all x; terminal state stays 0
repeat:
    Δ ← 0
    for each non-terminal state x:
        v_tilde ← v(x)
        v(x) ← max over actions of (expected_reward[action, x] + v[next_state])
        Δ ← max(Δ, |v_tilde - v(x)|)
until Δ < δ
```

The solution loop is implemented in [exercises/solutions/ex03/Ex3.ipynb:599-614](). It terminates with `delta = 0.1` and converges in 5 iterations.

### Solution Output

**Computed state values with stochastic rewards:**

| State | v(x) |
|-------|------|
| Start: Home | −2.43 |
| Auld Triangle | −5.57 |
| Lötlampe | −6.57 |
| Globetrotter | −6.29 |
| Black Sheep | −7.29 |
| Limericks | −6.00 |
| Fat Louis | −7.00 |
| End: Home | 0.00 |

**Optimal policy (stochastic reward case):** `Down` at every decision state — i.e., the high-probability happy-hour pubs along the "down" branch dominate despite their longer travel distances.

The policy extraction loop is at [exercises/solutions/ex03/Ex3.ipynb:642-656]().

---

## File Structure

```mermaid
graph TD
  ex03_template["exercises/templates/ex03/Ex3.ipynb"]
  ex03_solution["exercises/solutions/ex03/Ex3.ipynb"]
  img1["Beer-Bachelor.png"]
  img2["TreeExampleVL.PNG"]
  img3["Stochastic_Rewards.png"]
  img4["Value_Iteration_Solution.png"]

  ex03_template -->|"student starting point"| img1
  ex03_template -->|"lecture reference diagram"| img2
  ex03_template -->|"stochastic reward diagram"| img3
  ex03_solution -->|"completed solution"| img4
```

| File | Role |
|------|------|
| `exercises/templates/ex03/Ex3.ipynb` | Student-facing notebook with `raise NotImplementedError()` stubs |
| `exercises/solutions/ex03/Ex3.ipynb` | Complete reference solution with all computations |

Sources: [exercises/templates/ex03/Ex3.ipynb:1-534](), [exercises/solutions/ex03/Ex3.ipynb:1-699]()

---

## Key Concepts Summary

| Part | Technique | γ | Reward Type | Key Operation |
|------|-----------|---|-------------|---------------|
| 1 | Policy evaluation | 0.9 | Deterministic | Matrix inversion `np.linalg.inv` |
| 2 | Exhaustive search | 1.0 | Deterministic | Enumerate all $N^k$ paths |
| 3 | Value iteration (backward sweep) | 1.0 | Deterministic | Single backward pass |
| 4 | Value iteration (iterative) | 1.0 | Stochastic (happy hour) | `while error > delta` loop |

The comparison between parts 2 and 3 concretely illustrates the computational advantage of DP: exhaustive search requires $N^k - 1$ comparisons, while backward DP requires only $Nk - 1$.

Sources: [exercises/solutions/ex03/Ex3.ipynb:258-263](), [exercises/solutions/ex03/Ex3.ipynb:376-381]()

---

# Page: Exercise 04: Monte Carlo Methods

# Exercise 04: Monte Carlo Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exercises/solutions/ex04/Monte-Carlo_Methods.ipynb](exercises/solutions/ex04/Monte-Carlo_Methods.ipynb)
- [exercises/solutions/ex04/racetrack_environment.py](exercises/solutions/ex04/racetrack_environment.py)
- [exercises/solutions/ex04/solution_2.gif](exercises/solutions/ex04/solution_2.gif)
- [exercises/solutions/ex04/solution_2_2.gif](exercises/solutions/ex04/solution_2_2.gif)
- [exercises/templates/ex04/Monte-Carlo_Methods.ipynb](exercises/templates/ex04/Monte-Carlo_Methods.ipynb)
- [exercises/templates/ex04/racetrack_environment.py](exercises/templates/ex04/racetrack_environment.py)
- [exercises/templates/ex04/solution_2.gif](exercises/templates/ex04/solution_2.gif)
- [exercises/templates/ex04/solution_2_2.gif](exercises/templates/ex04/solution_2_2.gif)

</details>



## Purpose and Scope

This page documents Exercise 04, which introduces Monte Carlo (MC) methods for reinforcement learning using a custom racetrack environment. The exercise covers two tasks: first-visit MC prediction (policy evaluation) and on-policy ε-greedy MC control. The custom `RaceTrackEnv` class is introduced here and reused in subsequent exercises.

For the prior exercise using dynamic programming, see [Exercise 03: Dynamic Programming](#3.3). For the TD-learning follow-up that uses the same environment, see [Exercise 05: Temporal-Difference Learning](#3.5).

---

## The RaceTrackEnv Environment

The `RaceTrackEnv` class ([exercises/solutions/ex04/racetrack_environment.py:5-211]()) implements a grid-based racetrack following the OpenAI Gym interface (specifically, the `gymnasium` step/reset protocol).

### Course Encoding

A course is a list of strings. Each character maps to an integer stored in the `lbl2int` class attribute:

| Character | Integer | Meaning      |
|-----------|---------|--------------|
| `'o'`     | `1`     | Track (drivable) |
| `'-'`     | `0`     | Start line   |
| `'+'`     | `2`     | Finish line  |
| `'W'`     | `-1`    | Wall         |

The U-turn course used in this exercise is constructed via `build_uturn_course(_course_dim, _inner_wall_dim)` with `_course_dim = (8, 10)` and `_inner_wall_dim = (2, 6)`:

```
WWWWWWWWWWWW
WWWWW-oooooW
WWWWW-oooooW
WWWWW-oooooW
WWWWWWWWWooW
WWWWWWWWWooW
WWWWW+oooooW
WWWWW+oooooW
WWWWW+oooooW
WWWWWWWWWWWW
```

The start line (`-`) is on the left side of the upper corridor; the finish line (`+`) is on the left side of the lower corridor.

Sources: [exercises/solutions/ex04/racetrack_environment.py:16-53](), [exercises/solutions/ex04/Monte-Carlo_Methods.ipynb:135-148]()

---

### State and Action Space

**State** is a 4-tuple returned by `get_state()`:

```
(p_y, p_x, v_y, v_x)
```

where `p_y`, `p_x` are grid coordinates (row, col), and `v_y`, `v_x` are velocities clamped to `[-MAX_VELOCITY, MAX_VELOCITY]`. `MAX_VELOCITY = 5`.

The value function array shape is therefore `(bounds[0], bounds[1], 1 + 2*MAX_VELOCITY, 1 + 2*MAX_VELOCITY)` = `(rows, cols, 11, 11)`.

**Actions** are 9 integers (0–8) encoding 2D acceleration in `{-1, 0, 1}²`:

| Integer | `a_y = a//3 - 1` | `a_x = a%3 - 1` | Meaning              |
|---------|-----------------|-----------------|----------------------|
| 0       | -1              | -1              | Up-Left              |
| 1       | -1              | 0               | Up                   |
| 2       | -1              | +1              | Up-Right             |
| 3       | 0               | -1              | Left                 |
| 4       | 0               | 0               | No acceleration      |
| 5       | 0               | +1              | Right                |
| 6       | +1              | -1              | Down-Left            |
| 7       | +1              | 0               | Down                 |
| 8       | +1              | +1              | Down-Right           |

Conversion methods: `action_to_tuple(a)` and `tuple_to_action(a)`.

Sources: [exercises/solutions/ex04/racetrack_environment.py:56-125](), [exercises/solutions/ex04/racetrack_environment.py:175-205]()

---

### RaceTrackEnv Class Interface

**RaceTrackEnv key methods diagram:**

```mermaid
classDiagram
    class RaceTrackEnv {
        +int MAX_VELOCITY
        +list start_positions
        +ndarray course
        +tuple bounds
        +ndarray position
        +ndarray velocity
        +dict lbl2int
        +__init__(course)
        +step(action) tuple
        +get_state() tuple
        +reset() tuple
        +action_to_tuple(a) tuple
        +tuple_to_action(a) int
        +state_action(s, a) tuple
        +is_terminal_state() bool
        -_load_course(course)
        -_random_start_position()
        -_is_finish(pos) bool
    }
```

Sources: [exercises/solutions/ex04/racetrack_environment.py:5-211]()

---

### Step Function and Episode Termination

The `step(action)` method returns a 5-tuple `(new_state, reward, terminated, truncated, info)`.

**Termination conditions:**

| Flag         | Value  | Condition                                   | Effect                          |
|--------------|--------|---------------------------------------------|---------------------------------|
| `terminated` | `True` | Car crosses finish line (`+`)               | Episode ends                    |
| `truncated`  | `True` | Car hits wall (`W`) before finish line      | Position reset to start; episode continues in the notebook |
| Neither      | Both `False` | Car moves normally                   | Step advances normally          |

The `step` method linearly interpolates the projected path between current and next position. If the path crosses both `+` and `W`, the order determines the outcome.

The notebook handles `truncated` by calling `track.reset()` and continuing the episode loop rather than ending it:

[exercises/solutions/ex04/Monte-Carlo_Methods.ipynb:329-341]()

Sources: [exercises/solutions/ex04/racetrack_environment.py:56-126]()

---

## Task 1: First-Visit MC Prediction

### Algorithm Overview

The first-visit MC prediction algorithm evaluates a fixed policy by averaging returns over episodes. Only the first visit to each state within an episode contributes to the update.

**Algorithm flow for Task 1:**

```mermaid
flowchart TD
    A["reset environment\ntrack.reset()"] --> B["append state to states\ncheck first_visit"]
    B --> C["interact(pi, state)\ntrack.step(action)"]
    C --> D{"truncated?"}
    D -- "Yes" --> E["track.reset()\ncontinue episode"]
    D -- "No" --> F{"terminated?"}
    E --> B
    F -- "No" --> B
    F -- "Yes" --> G["end episode loop"]
    G --> H["learn(): iterate states in reverse\ncompute G = gamma*G + reward"]
    H --> I{"first_visit for state?"}
    I -- "Yes" --> J["n_dict[state] += 1\nvalues[state] += 1/N * (G - values[state])"]
    I -- "No" --> K["skip"]
    J --> L["next state"]
    K --> L
```

Sources: [exercises/solutions/ex04/Monte-Carlo_Methods.ipynb:292-378]()

---

### Function Signatures: Task 1

**`gather_experience(pi, max_episode_len)`**

Runs one complete episode under the deterministic policy `pi`.

| Parameter        | Type    | Description                                  |
|------------------|---------|----------------------------------------------|
| `pi`             | `ndarray` | Deterministic policy array, shape `(rows, cols, 11, 11)`, entries are action integers 0–8 |
| `max_episode_len`| `int`   | Maximum steps before forced termination      |

Returns: `(states, rewards, visited_states, first_visit_list)`

| Return value       | Type         | Description                                        |
|--------------------|--------------|----------------------------------------------------|
| `states`           | `list[tuple]`| All states visited in order                        |
| `rewards`          | `list[float]`| All rewards received (−1 per step)                 |
| `visited_states`   | `set`        | Unique states visited                              |
| `first_visit_list` | `list[bool]` | Whether each state was visited for the first time  |

---

**`learn(values, n_dict, states, rewards, first_visit_list, gamma)`**

Performs incremental first-visit MC value update by iterating in reverse over the episode.

| Parameter          | Type       | Description                                         |
|--------------------|------------|-----------------------------------------------------|
| `values`           | `ndarray`  | State-value array, shape `(rows, cols, 11, 11)`     |
| `n_dict`           | `dict`     | Maps state tuples to visit counts                   |
| `states`           | `list`     | Episode states                                      |
| `rewards`          | `list`     | Episode rewards                                     |
| `first_visit_list` | `list`     | First-visit flags per step                          |
| `gamma`            | `float`    | Discount factor (set to `1` in the exercise)        |

Returns: updated `(values, n_dict)`.

The incremental update formula:

```
G = gamma * G + reward
if first_visit:
    n_dict[state] += 1
    values[state] += (1 / n_dict[state]) * (G - values[state])
```

Sources: [exercises/solutions/ex04/Monte-Carlo_Methods.ipynb:345-378]()

---

### Dummy Policy (Task 1)

The deterministic policy `dummy_slow_pi` is a NumPy array of shape `(rows, cols, 11, 11)` initialized to action `4` (no acceleration) everywhere. Three regions are overridden:

| Slice                                        | Action | Description                                 |
|----------------------------------------------|--------|---------------------------------------------|
| `[:bounds[0]//2, :, 0, 0]`                   | `5`    | Accelerate right when stationary in upper half |
| `[:bounds[0]//2, -2:, 0, :]`                 | `6`    | Accelerate down-left near right wall of upper corridor |
| `[-2:, bounds[1]//2:, :, 0]`                 | `0`    | Accelerate up-left near bottom wall of lower corridor |

State values resulting from evaluation equal the (negative) number of timesteps to reach the finish line from each position under this policy.

Sources: [exercises/solutions/ex04/Monte-Carlo_Methods.ipynb:217-228]()

---

## Task 2: On-Policy ε-Greedy MC Control

### Algorithm Overview

This task extends prediction to control. The policy is now stochastic: `pi` holds action probabilities rather than deterministic actions. The shape becomes `(rows, cols, 11, 11, 9)` where the last dimension is the 9-action probability vector.

Action values (Q-values) are stored in an array of shape `(rows, cols, 11, 11, 3, 3)` (last two dims are action components after offsetting by 1).

**Algorithm flow for Task 2 (control):**

```mermaid
flowchart TD
    A["Initialize dummy_slow_stoch_pi\naction_values, n_dict"] --> B["Episode loop\ngather_experience(pi, max_episode_len, epsilon)"]
    B --> C["interact() calls policy()\nε-greedy action selection"]
    C --> D{"random < epsilon?"}
    D -- "Yes" --> E["random.choice(range(9))\nexplore"]
    D -- "No" --> F["argmax(pi[state])\nexploit"]
    E --> G["track.step(action)"]
    F --> G
    G --> H{"truncated?"}
    H -- "Yes" --> I["track.reset()\ncontinue"]
    H -- "No" --> J{"terminated?"}
    I --> C
    J -- "No" --> C
    J -- "Yes" --> K["learn(): backward pass\nupdate action_values and pi"]
    K --> L["argmax greedy update\nε-soft policy adjustment"]
    L --> B
```

Sources: [exercises/solutions/ex04/Monte-Carlo_Methods.ipynb:612-682]()

---

### Function Signatures: Task 2

**`policy(pi, state, deterministic, epsilon)`**

Selects an action for a given state.

| Parameter       | Type     | Description                                         |
|-----------------|----------|-----------------------------------------------------|
| `pi`            | `ndarray`| Stochastic policy, shape `(rows, cols, 11, 11, 9)` |
| `state`         | `tuple`  | 4-tuple `(p_y, p_x, v_y, v_x)`                     |
| `deterministic` | `bool`   | If `True`, always picks `argmax(pi[state])`         |
| `epsilon`       | `float`  | Probability of random exploration                   |

Returns: action as a 2-tuple `(a_y, a_x)`.

---

**`interact(pi, state, deterministic, epsilon)`**

Wraps `track.step()` with ε-greedy action selection.

Returns: `(next_state, reward, terminated, truncated, action)`

---

**`gather_experience(pi, max_episode_len, deterministic=False, epsilon=0.1)`**

Runs one full episode, recording state-action pairs.

| Parameter        | Type    | Description                                      |
|------------------|---------|--------------------------------------------------|
| `pi`             | `ndarray`| Stochastic policy                               |
| `max_episode_len`| `int`   | Episode step limit (suggested: 200 for control)  |
| `deterministic`  | `bool`  | Whether to suppress exploration                  |
| `epsilon`        | `float` | Exploration probability                          |

Returns: `(state_actions, rewards, visited_states, first_visit_list, pos_map)`

`state_actions` entries are built with `track.state_action(state, action)`, yielding 6-tuples `(s_y, s_x, v_y, v_x, a_y+1, a_x+1)`.

---

**`learn(pi, action_values, n_dict, state_actions, rewards, first_visit_list, gamma, epsilon)`**

Updates action values and applies ε-greedy policy improvement.

| Parameter          | Type      | Description                                          |
|--------------------|-----------|------------------------------------------------------|
| `pi`               | `ndarray` | Stochastic policy (modified in place)                |
| `action_values`    | `ndarray` | Q-table, shape `(rows, cols, 11, 11, 3, 3)`          |
| `n_dict`           | `dict`    | State-action visit counts                            |
| `state_actions`    | `list`    | State-action 6-tuples from episode                   |
| `rewards`          | `list`    | Episode rewards                                      |
| `first_visit_list` | `list`    | First-visit flags                                    |
| `gamma`            | `float`   | Discount factor                                      |
| `epsilon`          | `float`   | Exploration probability for policy update            |

Returns: updated `(pi, action_values, n_dict)`.

Sources: [exercises/solutions/ex04/Monte-Carlo_Methods.ipynb:618-682]()

---

## Data Flow and Code Entity Map

The following diagram maps the full data pipeline for one training episode:

```mermaid
flowchart LR
    subgraph "RaceTrackEnv"
        reset["reset()"]
        step["step(action)"]
        state["get_state() → (p_y,p_x,v_y,vx)"]
        action_to_tuple["action_to_tuple(a)"]
        state_action_fn["state_action(s,a)"]
    end

    subgraph "Episode Functions"
        policy_fn["policy(pi, state, det, eps)"]
        interact_fn["interact(pi, state, ...)"]
        gather_fn["gather_experience(pi, max_len, ...)"]
        learn_fn["learn(pi, Q, n_dict, ...)"]
    end

    subgraph "Data Structures"
        pi_arr["pi: ndarray\n(rows,cols,11,11) or (rows,cols,11,11,9)"]
        Q_arr["action_values: ndarray\n(rows,cols,11,11,3,3)"]
        values_arr["values: ndarray\n(rows,cols,11,11)"]
        n_dict_map["n_dict: dict\nstate → count"]
    end

    pi_arr --> policy_fn
    policy_fn --> action_to_tuple
    action_to_tuple --> step
    step --> state
    state --> gather_fn
    gather_fn --> state_action_fn
    state_action_fn --> learn_fn
    learn_fn --> Q_arr
    learn_fn --> pi_arr
    learn_fn --> values_arr
    learn_fn --> n_dict_map
    reset --> gather_fn
```

Sources: [exercises/solutions/ex04/Monte-Carlo_Methods.ipynb:265-379](), [exercises/solutions/ex04/Monte-Carlo_Methods.ipynb:614-682](), [exercises/solutions/ex04/racetrack_environment.py:128-205]()

---

## Configuration Parameters

| Parameter        | Task 1 Value | Task 2 Value | Description                                  |
|------------------|-------------|-------------|----------------------------------------------|
| `gamma`          | `1`         | `1`         | Discount factor                              |
| `no_episodes`    | `500`       | `5000`      | Number of training episodes                  |
| `max_episode_len`| `2000`      | `200`       | Max steps per episode                        |
| `epsilon`        | —           | `0.1`       | ε-greedy exploration probability             |

The shorter episode limit for Task 2 (200 steps) is necessary: without a limit, accumulated negative returns grow unbounded when the agent fails to find the goal, inflating Q-values and corrupting policy improvement.

Sources: [exercises/solutions/ex04/Monte-Carlo_Methods.ipynb:410-427](), [exercises/solutions/ex04/Monte-Carlo_Methods.ipynb:663-682]()

---

## Visualization

After Task 1, state values are collapsed over velocity dimensions using `np.min` to produce a 2D position map. Cells on walls remain at 0; reachable track cells show negative values whose magnitude equals the minimum number of steps to reach the goal.

After Task 2, trajectory animations are generated using `matplotlib.animation.FuncAnimation` and saved as GIF files (`solution_2.gif`, `solution_2_2.gif`).

Sources: [exercises/solutions/ex04/Monte-Carlo_Methods.ipynb:487-505](), [exercises/solutions/ex04/solution_2.gif:1-1]()

---

## Relationship to Other Exercises

```mermaid
flowchart LR
    ex03["Exercise 03\nDynamic Programming\n(beer-bachelor env)"]
    ex04["Exercise 04\nMonte Carlo Methods\nRaceTrackEnv"]
    ex05["Exercise 05\nTemporal-Difference\nRaceTrackEnv"]
    ex06["Exercise 06\nMulti-Step Bootstrapping\nPendulum-v1"]

    ex03 -->|"tabular value methods"| ex04
    ex04 -->|"same environment\nTD(0), Sarsa"| ex05
    ex05 -->|"n-step, eligibility traces"| ex06
```

The `RaceTrackEnv` defined in `racetrack_environment.py` is shared between exercises 04 and 05. The function interface pattern (`interact`, `gather_experience`, `learn`) introduced here is reused and extended in subsequent exercises.

Sources: [exercises/solutions/ex04/racetrack_environment.py:1-211](), [exercises/solutions/ex04/Monte-Carlo_Methods.ipynb:1-62]()

---

# Page: Exercise 05: Temporal-Difference Learning

# Exercise 05: Temporal-Difference Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exercises/solutions/ex04/utils.py](exercises/solutions/ex04/utils.py)
- [exercises/solutions/ex05/TD0_Methods.ipynb](exercises/solutions/ex05/TD0_Methods.ipynb)
- [exercises/solutions/ex05/racetrack_environment.py](exercises/solutions/ex05/racetrack_environment.py)
- [exercises/solutions/ex05/readme.md](exercises/solutions/ex05/readme.md)
- [exercises/solutions/ex05/utils.py](exercises/solutions/ex05/utils.py)
- [exercises/templates/ex05/TD0_Methods.ipynb](exercises/templates/ex05/TD0_Methods.ipynb)

</details>



## Purpose and Scope

This page documents Exercise 05, which introduces Temporal-Difference (TD) learning methods applied to the race track environment. Students implement TD(0) prediction, on-policy Sarsa control, off-policy Q-Learning control, and Double Q-Learning for stochastic environments.

The exercise builds directly on Exercise 04 (see [3.4](#3.4)), reusing the same `RaceTrackEnv` environment and the rectangular course layout. For multi-step TD extensions (n-step Sarsa, SARSA(λ)), see [3.6](#3.6).

**Notebook locations:**
- Template: `exercises/templates/ex05/TD0_Methods.ipynb`
- Solution: `exercises/solutions/ex05/TD0_Methods.ipynb`

---

## Environment Setup

The exercise reuses the `RaceTrackEnv` class from `exercises/solutions/ex05/racetrack_environment.py` and constructs the same rectangular course used in Exercise 04.

**Course construction:**

```python
_course_dim = (8, 10)
_inner_wall_dim = (2, 6)
course = build_rect_course(_course_dim, _inner_wall_dim)
track = RaceTrackEnv(course)
```

The `build_rect_course` function (from `exercises/solutions/ex05/utils.py`) produces a closed-loop rectangular track. Course cell types:

| Symbol | Meaning |
|--------|---------|
| `o` | Drivable track |
| `-` | Start line |
| `+` | Finish line |
| `W` | Wall |

The state is a 4-tuple `(y, x, vy, vx)` — grid position and velocity components. Actions are integers `0–8`, encoding 2D acceleration pairs `(ay, ax)` via `action_to_tuple()`.

Sources: `exercises/solutions/ex05/racetrack_environment.py:1-212`, `exercises/solutions/ex05/utils.py:28-55`

---

## Task Structure Overview

The notebook contains four tasks, each building on the previous.

**Task flow diagram:**

```mermaid
flowchart TD
    T1["Task 1: TD(0) Prediction\n(Policy Evaluation)"]
    T2["Task 2: On-Policy Control\n(Sarsa, epsilon-greedy)"]
    T3["Task 3: Off-Policy Control\n(Q-Learning)"]
    T4["Task 4: Double Q-Learning\n(Stochastic Environment)"]
    T1 --> T2
    T2 --> T3
    T3 --> T4
```

Sources: `exercises/solutions/ex05/readme.md:1-8`

---

## Task 1: TD(0) Prediction (Policy Evaluation)

**Goal:** Estimate state values `V(s)` under a fixed dummy policy using TD(0) bootstrapping.

### Key Functions

**`interact(pi, state)`** — Takes one step in the environment using the given policy.

| Parameter | Type | Description |
|-----------|------|-------------|
| `pi` | ndarray | Policy table indexed by state |
| `state` | tuple | Current `(y, x, vy, vx)` |

Returns: `(next_state, reward, terminated, truncated)`

Implementation: calls `track.action_to_tuple(pi[state])` then `track.step(action)`.

[exercises/solutions/ex05/TD0_Methods.ipynb:231-250]()

---

**`learn(values, state, next_state, reward, gamma, alpha)`** — Performs the TD(0) state-value update.

| Parameter | Type | Description |
|-----------|------|-------------|
| `values` | ndarray | State-value table `V(s)`, shape `[y, x, vy, vx]` |
| `state` | tuple | State before interaction |
| `next_state` | tuple | State after interaction |
| `reward` | float | Reward received |
| `gamma` | float | Discount factor |
| `alpha` | float | Step-size / learning rate |

**Update rule:**

```
V(s) ← V(s) + α [ r + γ·V(s') - V(s) ]
```

[exercises/solutions/ex05/TD0_Methods.ipynb:252-268]()

### Episode Loop

The training loop (250 episodes) resets the environment, steps through the episode until termination, and updates values at each step. On wall collision (`truncated=True`), the agent resets position and continues updating from the new state.

[exercises/solutions/ex05/TD0_Methods.ipynb:326-371]()

### Hyperparameters

| Parameter | Value |
|-----------|-------|
| `alpha` | 0.2 (default); experiment with 1.0 |
| `gamma` | 1 |
| Episodes | 250 |

Setting `alpha=1` causes the update to completely replace old values, leading to non-convergence or erratic behaviour in non-deterministic episodes.

---

## Task 2: On-Policy Sarsa Control

**Goal:** Learn action values `Q(s,a)` using on-policy Sarsa with ε-greedy exploration. No initial policy is required.

### Key Functions

**`policy(action_values, state, deterministic, epsilon)`** — Selects an action using ε-greedy or greedy selection.

| Parameter | Type | Description |
|-----------|------|-------------|
| `action_values` | ndarray | Q-table, shape `[y, x, vy, vx, 3, 3]` |
| `state` | tuple | Current state `(y, x, vy, vx)` |
| `deterministic` | bool | If True, always pick `argmax`; ignores `epsilon` |
| `epsilon` | float | Probability of random action |

When `deterministic=False`, selects `argmax(Q[state])` with probability `1-epsilon`, otherwise a uniform random action from `range(9)`.

[exercises/solutions/ex05/TD0_Methods.ipynb:460-481]()

---

**`learn(action_values, state_action, next_state_action, reward, gamma, alpha)`** — Sarsa action-value update.

| Parameter | Type | Description |
|-----------|------|-------------|
| `action_values` | ndarray | Q-table |
| `state_action` | tuple | Index tuple for `Q(s, a)` |
| `next_state_action` | tuple | Index tuple for `Q(s', a')` |
| `reward` | float | Reward received |
| `gamma` | float | Discount factor |
| `alpha` | float | Step-size |

**Update rule (Sarsa):**

```
Q(s,a) ← Q(s,a) + α [ r + γ·Q(s',a') - Q(s,a) ]
```

The key distinction from Q-Learning: `a'` is sampled from the current ε-greedy policy, making this **on-policy**.

[exercises/solutions/ex05/TD0_Methods.ipynb:484-500]()

### Hyperparameters

| Parameter | Value |
|-----------|-------|
| `epsilon` | 0.1 |
| `alpha` | 0.5 (default); experiment with 0.1, 0.9 |
| `gamma` | 1 |
| Episodes | 500 |

Lowering `alpha` slows convergence; raising it speeds convergence but can cause instability. Because Sarsa follows the soft ε-greedy policy, resulting `Q` values are biased relative to the optimal greedy policy.

### Policy Evaluation

**`evaluate_policy(action_values, n_episodes=5)`** — Runs the learned policy deterministically for 5 episodes, plotting position heatmaps.

[exercises/templates/ex05/TD0_Methods.ipynb:518-553]()

---

## Task 3: Off-Policy Q-Learning

**Goal:** Learn action values using the Q-Learning off-policy update, which bootstraps using `max Q(s', *)` instead of the next selected action.

### Key Functions

**`interact(action_values, state, epsilon)`** — Selects an ε-greedy action and steps the environment.

Returns: `(next_state, reward, terminated, truncated, action)`

[exercises/templates/ex05/TD0_Methods.ipynb:643-662]()

---

**`learn(action_values, state, action, next_state, reward, gamma, alpha)`** — Q-Learning update.

**Update rule (Q-Learning):**

```
Q(s,a) ← Q(s,a) + α [ r + γ·max_a' Q(s', a') - Q(s,a) ]
```

The `max` over next-state actions makes this **off-policy** — the update targets the greedy policy regardless of which action is selected during exploration.

[exercises/templates/ex05/TD0_Methods.ipynb:665-682]()

---

**`q_learning(epsilon, gamma, alpha, episodes, track)`** — Encapsulates the full Q-Learning training loop.

| Parameter | Description |
|-----------|-------------|
| `epsilon` | Exploration probability |
| `gamma` | Discount factor |
| `alpha` | Step-size |
| `episodes` | Number of episodes |
| `track` | `RaceTrackEnv` instance |

Returns: `(cumulated_rewards, action_values)`

[exercises/templates/ex05/TD0_Methods.ipynb:685-723]()

### Sarsa vs Q-Learning Comparison

| Property | Sarsa | Q-Learning |
|----------|-------|-----------|
| Update target | `Q(s', a')`, a' from ε-greedy | `max Q(s', *)` |
| Policy type | On-policy | Off-policy |
| Bias | Biased toward soft policy | Maximization bias |
| Convergence with deterministic rewards | Slower with small α | Equivalent |

---

## Task 4: Double Q-Learning (Stochastic Environment)

**Goal:** Address maximization bias in stochastic reward environments using two separate Q-tables.

### Stochastic Environment

**`StochRaceTrackEnv`** extends `RaceTrackEnv`. In the stochastic variant, when an action accelerates in the direction of the centrifugal acceleration map (`cam`), a Gaussian noise term `np.random.randn()` is added to the reward.

[exercises/solutions/ex05/racetrack_environment.py:214-241]()

### Double Q-Learning Concept

Maintains two separate action-value tables `Q1` and `Q2`. Updates alternate between them:

- **Select action** using `Q1 + Q2` (or either one)
- **Update Q1:** action selected via `argmax Q1(s')`, evaluated by `Q2`
- **Update Q2:** action selected via `argmax Q2(s')`, evaluated by `Q1`

This decouples action selection from value estimation, reducing maximization bias in stochastic settings.

---

## Architecture: Code Entity Map

The diagram below shows the relationships among the key code entities in this exercise.

**Code entity relationships:**

```mermaid
classDiagram
    class RaceTrackEnv {
        +MAX_VELOCITY: int
        +bounds: tuple
        +course: ndarray
        +step(action) tuple
        +reset() tuple
        +get_state() tuple
        +action_to_tuple(a) tuple
        +tuple_to_action(a) int
        +state_action(s, a) tuple
    }

    class StochRaceTrackEnv {
        +eps: float
        +cam: ndarray
        +step(action) tuple
    }

    class TD0Predict {
        +interact(pi, state) tuple
        +learn(values, state, next_state, reward, gamma, alpha) ndarray
    }

    class SarsaControl {
        +policy(action_values, state, deterministic, epsilon) int
        +learn(action_values, state_action, next_state_action, reward, gamma, alpha) ndarray
        +evaluate_policy(action_values, n_episodes) void
    }

    class QLearningControl {
        +interact(action_values, state, epsilon) tuple
        +learn(action_values, state, action, next_state, reward, gamma, alpha) ndarray
        +q_learning(epsilon, gamma, alpha, episodes, track) tuple
    }

    RaceTrackEnv <|-- StochRaceTrackEnv
    TD0Predict --> RaceTrackEnv : "calls step()"
    SarsaControl --> RaceTrackEnv : "calls step(), state_action()"
    QLearningControl --> RaceTrackEnv : "calls step()"
    QLearningControl --> SarsaControl : "reuses policy()"
```

Sources: `exercises/solutions/ex05/racetrack_environment.py:1-241`, `exercises/solutions/ex05/TD0_Methods.ipynb:231-500`

---

## Data Flow: TD(0) Prediction Episode

**TD(0) update flow within a single step:**

```mermaid
sequenceDiagram
    participant Loop as "Episode Loop"
    participant interact as "interact(pi, state)"
    participant env as "RaceTrackEnv.step()"
    participant learn as "learn(values, ...)"
    participant values as "values ndarray"

    Loop->>interact: "pi, state"
    interact->>env: "action_to_tuple(pi[state])"
    env-->>interact: "next_state, reward, terminated, truncated"
    interact-->>Loop: "next_state, reward, terminated, truncated"
    Loop->>learn: "values, state, next_state, reward, gamma, alpha"
    learn->>values: "V(s) += alpha*(r + gamma*V(s') - V(s))"
    Loop->>Loop: "state = next_state"
    Loop->>Loop: "break if terminated"
```

Sources: `exercises/solutions/ex05/TD0_Methods.ipynb:343-371`

---

## Data Flow: Sarsa Episode Step

**Sarsa on-policy update — two consecutive actions are needed per step:**

```mermaid
sequenceDiagram
    participant Loop as "Episode Loop"
    participant policy as "policy(...)"
    participant env as "RaceTrackEnv.step()"
    participant learn as "learn(action_values, ...)"
    participant Q as "action_values ndarray"

    Loop->>policy: "action_values, state, deterministic=False, epsilon"
    policy-->>Loop: "action a"
    Loop->>env: "step(action_to_tuple(a))"
    env-->>Loop: "next_state, reward, terminated, truncated"
    Loop->>policy: "action_values, next_state, deterministic=False, epsilon"
    policy-->>Loop: "next_action a'"
    Loop->>learn: "action_values, (s,a), (s',a'), reward, gamma, alpha"
    learn->>Q: "Q(s,a) += alpha*(r + gamma*Q(s',a') - Q(s,a))"
    Loop->>Loop: "state = next_state, action = next_action"
```

Sources: `exercises/solutions/ex05/TD0_Methods.ipynb:484-500`

---

## File Reference Summary

| File | Role |
|------|------|
| `exercises/templates/ex05/TD0_Methods.ipynb` | Student template with stub functions |
| `exercises/solutions/ex05/TD0_Methods.ipynb` | Reference solution with complete implementations |
| `exercises/solutions/ex05/racetrack_environment.py` | `RaceTrackEnv` and `StochRaceTrackEnv` environment classes |
| `exercises/solutions/ex05/utils.py` | `build_rect_course()`, `build_uturn_course()` track constructors |
| `exercises/solutions/ex05/readme.md` | Short task summary |

---

# Page: Exercise 06: Multi-Step Bootstrapping

# Exercise 06: Multi-Step Bootstrapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exercises/solutions/ex06/multistep_bootstrapping.ipynb](exercises/solutions/ex06/multistep_bootstrapping.ipynb)
- [exercises/solutions/ex06/readme.md](exercises/solutions/ex06/readme.md)
- [exercises/templates/ex06/multistep_bootstrapping.ipynb](exercises/templates/ex06/multistep_bootstrapping.ipynb)
- [exercises/templates/ex06/nStepSARSA_Algo.PNG](exercises/templates/ex06/nStepSARSA_Algo.PNG)
- [exercises/templates/ex06/readme.md](exercises/templates/ex06/readme.md)

</details>



This page covers the structure, algorithms, and implementation details of Exercise 06. The exercise applies multi-step bootstrapping methods — specifically n-step Sarsa, SARSA(λ), n-step tree backup, and Q-sigma — to the `Pendulum-v1` control environment. Because `Pendulum-v1` has continuous state and action spaces, the exercise also covers the continuous-to-discrete conversion pipeline required for tabular RL methods.

For background on TD(0) Sarsa (the single-step predecessor to n-step Sarsa), see [3.5](#3.5). For Dyna-Q on the same inverted pendulum environment, see [3.7](#3.7).

---

## Environment: Pendulum-v1

The `Pendulum-v1` environment from Farama Foundation's `gymnasium` library simulates an inverted pendulum on a pivot. The objective is to swing the pendulum to and hold it at the upright position (θ = 0, ω = 0).

| Property | Detail |
|---|---|
| Environment ID | `Pendulum-v1` |
| Episode length | 500 steps (custom `TimeLimit`) |
| Episodes used | 2000 |
| Terminal condition | `done = terminated or truncated` |
| Built-in time limit | Removed via `env.unwrapped`, re-applied via `TimeLimit` |

The environment's built-in time limit of 200 steps is removed and replaced with a custom limit of 500 steps:

[exercises/solutions/ex06/multistep_bootstrapping.ipynb:99-108]()

**Important note**: Episodes in `Pendulum-v1` end via truncation (not termination). For this exercise, truncation and termination are treated identically. The terminal state is wherever the episode is truncated.

Sources: [exercises/solutions/ex06/multistep_bootstrapping.ipynb:32-43](), [exercises/solutions/ex06/readme.md:1-7]()

---

## Discretization Pipeline

`Pendulum-v1` has a 3-dimensional continuous state space and a continuous 1-dimensional action space. Since the exercise algorithms are tabular (requiring discrete state/action indices), a discretization/continualization layer bridges the two representations.

### State Space

The continuous state vector has three components:

| Component | Continuous Range | Discrete Indices |
|---|---|---|
| cos(θ) | [-1, 1] | {0, 1, …, d_theta - 1} |
| sin(θ) | [-1, 1] | {0, 1, …, d_theta - 1} |
| ω (angular velocity) | [-8, 8] s⁻¹ | {0, 1, …, d_omega - 1} |

### Action Space

| Component | Continuous Range | Discrete Indices |
|---|---|---|
| Torque T | [-2, 2] N·m | {0, 1, …, d_T - 1} |

### Implementation

**Discretization pipeline diagram:**

```mermaid
flowchart LR
    A["gym Pendulum-v1\nreturns numpy array\n[cos(theta), sin(theta), omega]"]
    B["discretize_state(states)"]
    C["tuple index\n(i, j, k)"]
    D["policy table pi[i,j,k]\naction_values[i,j,k,a]"]
    E["discrete action index\na in 0..d_T-1"]
    F["continualize_action(disc_action)"]
    G["numpy array\nT in [-2, 2] Nm"]
    H["env.step(cont_action)"]

    A --> B --> C --> D --> E --> F --> G --> H --> A
```

Sources: [exercises/solutions/ex06/multistep_bootstrapping.ipynb:292-316]()

**Discretization parameters** (default values):

| Parameter | Value | Meaning |
|---|---|---|
| `d_theta` | 15 | Bins for cos(θ) and sin(θ) |
| `d_omega` | 15 | Bins for angular velocity |
| `d_T` | 15 | Bins for torque action |

An **odd** number of bins is preferred. With an odd count, the neutral state (θ=0, ω=0, T=0) maps precisely to the center bin. With an even count, zero falls on a bin boundary, causing instability near the target state.

**`discretize_state(states)`** ([exercises/solutions/ex06/multistep_bootstrapping.ipynb:296-308]()):
- Normalizes each component to [-1, 1]
- Applies floor-based binning with uniform interval lengths
- Clips to ensure the index remains in `[0, d-1]`
- Returns `np.array` of `int`

**`continualize_action(disc_action)`** ([exercises/solutions/ex06/multistep_bootstrapping.ipynb:311-316]()):
- Maps integer index `{0, …, d_T-1}` linearly to `[-2, 2]` N·m
- Returns a 1-element `numpy` array (required by `gymnasium`)

**Table shape for Q-table:**
```
action_values: shape [d_theta, d_theta, d_omega, d_T]  → (15, 15, 15, 15)
pi:            shape [d_theta, d_theta, d_omega]        → (15, 15, 15)  dtype=int
```

Sources: [exercises/solutions/ex06/multistep_bootstrapping.ipynb:278-317](), [exercises/templates/ex06/multistep_bootstrapping.ipynb:236-239]()

---

## Task 1: n-Step Sarsa

### Algorithm Overview

n-step Sarsa generalizes TD(0) Sarsa (n=1) and Monte Carlo (n=∞). At each step, the Q-value update is computed using a multi-step return that sums n discounted rewards and bootstraps from the nth future Q-value.

The key structural feature is the **lagged tau-update**: at episode time step k, the update index tau = k − n + 1 lags n steps behind. This requires buffering states, rewards, and actions.

**n-step Sarsa episode structure:**

```mermaid
flowchart TD
    INIT["Initialize episode:\nstates, actions, rewards buffers\nk=0, k_T=inf, tau=-inf"]
    INTERACT["interact(pi, action, done,\n states, rewards, actions,\n k, k_T, epsilon)\nreturns next_state, next_action,\ndone, updated buffers, k_T"]
    TAU["tau = k - n + 1"]
    CHECK_TAU["tau >= 0?"]
    LEARN["learn(action_values, pi, states, actions,\n rewards, done, k, n, tau,\n discount_array, gamma, alpha, k_T)\nreturns updated action_values, pi"]
    INC["k += 1"]
    DONE["tau == k_T - 1?"]
    END["End episode"]

    INIT --> INTERACT --> TAU --> CHECK_TAU
    CHECK_TAU -- yes --> LEARN --> INC --> DONE
    CHECK_TAU -- no --> INC --> DONE
    DONE -- no --> INTERACT
    DONE -- yes --> END
```

Sources: [exercises/templates/ex06/multistep_bootstrapping.ipynb:595-626]()

### Function Signatures

#### `policy(pi, state, deterministic, epsilon)`

[exercises/templates/ex06/multistep_bootstrapping.ipynb:488-501]()

| Argument | Type | Description |
|---|---|---|
| `pi` | ndarray | Current greedy policy table |
| `state` | tuple | Discrete state index |
| `deterministic` | bool | If true, act greedily |
| `epsilon` | float | Exploration probability |
| **Returns** | int | Chosen discrete action index |

#### `interact(pi, action, done, states, rewards, actions, k, k_T, epsilon)` (n-step version)

[exercises/templates/ex06/multistep_bootstrapping.ipynb:504-532]()

| Argument | Description |
|---|---|
| `pi` | Current policy table |
| `action` | Action decided in previous step (SARSA structure) |
| `done` | Whether episode is currently ended |
| `states` | Running list of visited states |
| `rewards` | Running list of received rewards |
| `actions` | Running list of applied actions |
| `k` | Current time index |
| `k_T` | Terminal time (initialized to `np.inf`) |
| `epsilon` | Exploration probability |
| **Returns** | `next_state, next_action, done, states, rewards, actions, k_T` |

#### `learn(action_values, pi, states, actions, rewards, done, k, n, tau, discount_array, gamma, alpha, k_T)` (n-step version)

[exercises/templates/ex06/multistep_bootstrapping.ipynb:535-558]()

| Argument | Description |
|---|---|
| `action_values` | Q-table to update |
| `pi` | Policy table to update |
| `states` | Episode state buffer |
| `actions` | Episode action buffer |
| `rewards` | Episode reward buffer |
| `k` | Current time index |
| `n` | Bootstrapping horizon |
| `tau` | Lagged update index (`k - n + 1`) |
| `discount_array` | `gamma ** np.arange(n)` (precomputed) |
| `gamma` | Discount factor |
| `alpha` | Learning rate |
| `k_T` | Terminal time |
| **Returns** | `action_values, pi` |

### Hyperparameters

| Parameter | Value |
|---|---|
| `alpha` | 0.1 |
| `gamma` | 0.9 |
| `epsilon` | 0.1 |
| `n` | 10 |
| `nb_episodes` | 2000 |
| `nb_steps` | 500 |

Sources: [exercises/templates/ex06/multistep_bootstrapping.ipynb:576-626]()

---

## Task 2: SARSA(λ) with Eligibility Traces

### Algorithm Overview

SARSA(λ) replaces the forward-view n-step return with a backward-view using **eligibility traces**. Instead of buffering future rewards, the algorithm maintains a memory of past state-action visits that decays with factor λ·γ each step.

The algorithm is structurally simpler than n-step Sarsa: it processes one step at a time with no buffering or tau lag.

**SARSA(λ) episode structure:**

```mermaid
flowchart TD
    INIT["Initialize episode:\neligibility = zeros[d_theta,d_theta,d_omega,d_T]\nstate, action from pi[state]"]
    UPDATE_E["eligibility *= lambd * gamma\neligibility[state, action] += 1.0"]
    INTERACT["interact(pi, action, deterministic, epsilon)\nreturns next_state, reward, next_action, done"]
    LEARN["learn(action_values, pi,\n state, next_state, reward,\n action, next_action,\n eligibility, lambd, gamma, alpha)\nreturns action_values, pi"]
    ADVANCE["state = next_state\naction = next_action"]
    DONE["done?"]
    END["End episode"]

    INIT --> UPDATE_E --> INTERACT --> LEARN --> ADVANCE --> DONE
    DONE -- no --> UPDATE_E
    DONE -- yes --> END
```

Sources: [exercises/templates/ex06/multistep_bootstrapping.ipynb:831-864]()

### Function Signatures

#### `interact(pi, action, deterministic, epsilon)` (SARSA(λ) version)

[exercises/templates/ex06/multistep_bootstrapping.ipynb:749-766]()

| Argument | Description |
|---|---|
| `pi` | Current policy table |
| `action` | Action already decided (SARSA structure) |
| `deterministic` | If true, select greedy action |
| `epsilon` | Exploration probability |
| **Returns** | `next_state, reward, next_action, done` |

Note: This version returns scalar `reward` and `done` directly, unlike the n-step version which appends to running buffers.

#### `learn(action_values, pi, state, next_state, reward, action, next_action, eligibility, lambd, gamma, alpha)` (SARSA(λ) version)

[exercises/templates/ex06/multistep_bootstrapping.ipynb:769-793]()

| Argument | Description |
|---|---|
| `action_values` | Q-table to update |
| `pi` | Policy table to update |
| `state` | State before interaction |
| `next_state` | State after interaction |
| `reward` | Scalar reward received |
| `action` | Action taken |
| `next_action` | Next action to take |
| `eligibility` | ndarray of shape matching `action_values` |
| `lambd` | Eligibility trace decay factor |
| `gamma` | Discount factor |
| `alpha` | Learning rate |
| **Returns** | `action_values, pi` |

### Eligibility Trace Update

The eligibility array is reset each episode and updated in the outer loop:

```python
eligibility *= lambd * gamma
eligibility[state, (action,)] += 1.0
```

[exercises/templates/ex06/multistep_bootstrapping.ipynb:843-844]()

### Hyperparameters

| Parameter | Value |
|---|---|
| `alpha` | 0.1 |
| `gamma` | 0.9 |
| `epsilon` | 0.1 |
| `lambd` | 0.8 |
| `nb_episodes` | 2000 |
| `nb_steps` | 500 |

Sources: [exercises/templates/ex06/multistep_bootstrapping.ipynb:812-864]()

---

## Comparison: n-Step Sarsa vs. SARSA(λ)

```mermaid
flowchart LR
    subgraph "n-step Sarsa"
        NS1["Forward view"]
        NS2["Buffers: states, rewards, actions lists"]
        NS3["Lagged tau-update\ntau = k - n + 1"]
        NS4["Fixed horizon n"]
        NS1 --> NS2 --> NS3 --> NS4
    end

    subgraph "SARSA(lambda)"
        SL1["Backward view"]
        SL2["eligibility ndarray\nshape = Q-table shape"]
        SL3["Immediate update\nno lag"]
        SL4["Exponential decay lambda"]
        SL1 --> SL2 --> SL3 --> SL4
    end
```

| Property | n-Step Sarsa | SARSA(λ) |
|---|---|---|
| View | Forward | Backward |
| Memory | O(n) per episode (buffers) | O(\|S\|·\|A\|) (eligibility table) |
| Update timing | Lagged by n steps | Immediate each step |
| Key parameter | `n` (horizon) | `lambd` (trace decay) |
| Code complexity | Higher | Lower |

Sources: [exercises/templates/ex06/multistep_bootstrapping.ipynb:735-741]()

---

## Additional Algorithms

The exercise also covers the **n-step tree backup** algorithm and the **Q-sigma** algorithm. These extend n-step bootstrapping to off-policy or mixed on/off-policy settings. Full implementations appear in the solutions notebook.

Sources: [exercises/solutions/ex06/multistep_bootstrapping.ipynb:1-5](), [exercises/solutions/ex06/readme.md:1-7]()

---

## File Reference

| File | Role |
|---|---|
| `exercises/templates/ex06/multistep_bootstrapping.ipynb` | Student template with stubs |
| `exercises/solutions/ex06/multistep_bootstrapping.ipynb` | Reference solutions |
| `exercises/templates/ex06/readme.md` | Exercise task summary |
| `exercises/solutions/ex06/readme.md` | Solution task summary |

---

# Page: Exercise 07: Planning and Learning with Dyna

# Exercise 07: Planning and Learning with Dyna

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exercises/solutions/ex07/LearningAndPlanning.ipynb](exercises/solutions/ex07/LearningAndPlanning.ipynb)
- [exercises/solutions/ex07/readme.md](exercises/solutions/ex07/readme.md)
- [exercises/solutions/ex09/FunctionApproximatorPrediction.ipynb](exercises/solutions/ex09/FunctionApproximatorPrediction.ipynb)
- [exercises/solutions/ex10/FunctionApproximatorControl.ipynb](exercises/solutions/ex10/FunctionApproximatorControl.ipynb)
- [exercises/templates/ex07/LearningAndPlanning.ipynb](exercises/templates/ex07/LearningAndPlanning.ipynb)
- [exercises/templates/ex09/FunctionApproximatorPrediction.ipynb](exercises/templates/ex09/FunctionApproximatorPrediction.ipynb)
- [exercises/templates/ex10/FunctionApproximatorControl.ipynb](exercises/templates/ex10/FunctionApproximatorControl.ipynb)

</details>



## Purpose and Scope

This exercise introduces the Dyna-Q algorithm, which combines model-free Q-learning with model-based planning. The student implements a tabular Dyna-Q agent on the `Pendulum-v1` gymnasium environment, comparing pure Q-learning against planning-augmented variants. A second task extends this by replacing the experience-replay model with a physics-based simulation model.

This exercise continues directly from the tabular TD/Sarsa work in [Exercise 05](#3.5) and the multi-step bootstrapping in [Exercise 06](#3.6), both of which also use the inverted pendulum. The shift to function approximation begins in [Exercise 09](#3.9).

**Notebook locations:**
- Template: `exercises/templates/ex07/LearningAndPlanning.ipynb`
- Solution: `exercises/solutions/ex07/LearningAndPlanning.ipynb`

---

## Environment and State Discretization

The environment is `Pendulum-v1` from `gymnasium`. Because tabular Q-learning requires discrete states, the continuous state and action spaces are discretized before use.

### Discretization Parameters

| Symbol | Variable | Value | Description |
|--------|----------|-------|-------------|
| `d_theta` | Angle bins | 15 | Number of discrete angle intervals |
| `d_theta` | Cosine/sine bins | 15 | (shared variable, applied to all 3 state dims) |
| `d_omega` | Angular velocity bins | 15 | Number of discrete ω intervals |
| `d_T` | Torque bins | 15 | Number of discrete torque intervals |

The state vector has three components. The `limits` list `[1, 1, 8]` normalizes each component before binning.

**`discretize_state(states)`** — maps continuous state to a 3-tuple of integers in `[0, d-1]`:

[exercises/solutions/ex07/LearningAndPlanning.ipynb:97-117]()

**`continualize_action(disc_action)`** — maps a discrete action index back to a continuous torque value in `[-2, 2]`:

[exercises/solutions/ex07/LearningAndPlanning.ipynb:113-117]()

Sources: `exercises/solutions/ex07/LearningAndPlanning.ipynb`, `exercises/templates/ex07/LearningAndPlanning.ipynb`

---

## Task 1: Dyna-Q with Experience Replay

### Algorithm Overview

Dyna-Q augments each real environment step with `n` additional Q-learning updates drawn from a stored model of past transitions. This reuses already-gathered experience, reducing the number of real environment interactions needed while holding total learning updates constant.

**Fairness constraint:** to compare fairly across different `n` values, the total number of learning steps (real + planning) is held fixed:

```
episodes × steps × (1 + n) = const
```

For example: `5000 × 500 × (1+0) = 500 × 500 × (1+9) = 2,500,000`

**Dyna-Q Control Flow Diagram**

```mermaid
flowchart TD
    A["env.reset()"] --> B["interact(env, pi, state, False, epsilon)"]
    B --> C["env.step(continualize_action(action))"]
    C --> D["discretize_state(next_state)"]
    D --> E["model[state, action] = (next_state, reward)"]
    E --> F["learn(action_values, pi, state, action, next_state, reward, gamma, alpha)"]
    F --> G{"i < n?"}
    G -- "yes" --> H["learn_planning_from_experience(action_values, pi, model, gamma, alpha)"]
    H --> G
    G -- "no" --> I{"terminated?"}
    I -- "no" --> B
    I -- "yes" --> A
```

Sources: `exercises/solutions/ex07/LearningAndPlanning.ipynb:307-354`

---

### Key Functions

**Function Relationship Diagram**

```mermaid
flowchart LR
    pDQ["pendulumDynaQ(alpha,gamma,epsilon,n,nb_episodes,nb_steps)"]
    interact_fn["interact(env,pi,state,deterministic,epsilon)"]
    learn_fn["learn(action_values,pi,state,action,next_state,reward,gamma,alpha)"]
    lpfe_fn["learn_planning_from_experience(action_values,pi,model,gamma,alpha)"]
    cont_fn["continualize_action(disc_action)"]
    disc_fn["discretize_state(states)"]

    pDQ --> interact_fn
    pDQ --> learn_fn
    pDQ --> lpfe_fn
    lpfe_fn --> learn_fn
    interact_fn --> cont_fn
    interact_fn --> disc_fn
```

Sources: `exercises/solutions/ex07/LearningAndPlanning.ipynb:208-354`

---

#### `interact`

[exercises/solutions/ex07/LearningAndPlanning.ipynb:208-236]()

- Selects action from `pi[state]` (deterministic or ε-greedy)
- Calls `env.step(continualize_action(action))`
- Returns `(next_state_discrete, reward, terminated, action)`

#### `learn`

[exercises/solutions/ex07/LearningAndPlanning.ipynb:239-268]()

Applies the standard Q-learning (off-policy TD) update:

```
Q(s, a) += α * (r + γ * max_a' Q(s', a') - Q(s, a))
pi[s] = argmax_a Q(s, a)
```

This function is reused for both real experience and simulated experience — the logic is identical regardless of data source.

#### `learn_planning_from_experience`

[exercises/solutions/ex07/LearningAndPlanning.ipynb:271-298]()

- Randomly samples one `(state, action)` key from the `model` dict
- Retrieves the stored `(next_state, reward)` tuple
- Calls `learn` with the retrieved data

The `model` dict structure:

```
model: dict[(state_tuple, action_int) -> (next_state_tuple, reward_float)]
```

#### `pendulumDynaQ`

[exercises/solutions/ex07/LearningAndPlanning.ipynb:307-354]()

Top-level training function. Initializes `action_values` as a `np.zeros([d_theta, d_theta, d_omega, d_T])` array and `pi` as a `np.zeros([d_theta, d_theta, d_omega])` array. Returns `(cumulative_reward_history, pi)`.

---

### Hyperparameters

| Parameter | Baseline Value | Description |
|-----------|---------------|-------------|
| `alpha` | 0.1 | Step size (learning rate) |
| `gamma` | 0.9 | Discount factor |
| `epsilon` | 0.1 | ε-greedy exploration probability |
| `n` | 0 or 9 | Number of planning steps per real step |
| `nb_episodes` | 5000 (n=0) / 500 (n=9) | Number of training episodes |
| `nb_steps` | 500 | Steps per episode |

Sources: `exercises/solutions/ex07/LearningAndPlanning.ipynb:477-479`, `exercises/solutions/ex07/LearningAndPlanning.ipynb:561-564`

---

### Evaluation

The `experiment` function runs the trained policy deterministically (ε=0) for `nb_steps` steps and optionally renders the result:

[exercises/solutions/ex07/LearningAndPlanning.ipynb:388-413]()

Cumulative episode reward is tracked in `cumulative_reward_history` and plotted after training to compare `n=0` versus `n=9`.

**Key observation from solutions:** Both configurations (n=0 and n=9) produce comparable policy quality with the same total learning budget. Planning is preferred when real environment interactions are costly (e.g., physical hardware), since it substitutes cheap compute for expensive data collection.

Sources: `exercises/solutions/ex07/LearningAndPlanning.ipynb:540-557`

---

## Task 2: Simulation-Based Planning

### Motivation

Storing all past `(state, action) → (next_state, reward)` transitions as in Task 1 does not scale to large state spaces. An alternative is to build an explicit forward model of the system dynamics using known physics.

### `pendulum_model` Class

Students implement a `pendulum_model` class that mimics the `gymnasium` API. It must provide at minimum:

| Method | Description |
|--------|-------------|
| `reset(initial_state=None)` | Returns initial state; uses random state if none given |
| `step(action)` | Advances simulation by one timestep; returns `(next_state, reward, ...)` |

The class uses forward Euler integration of the pendulum's equations of motion.

### Pendulum Dynamics

**Equations of motion:**

```
ω̇ = -(3g / 2l) * sin(θ + π) + (1/J) * T_u
θ̇ = ω
```

**Forward Euler integration** with sampling time `T_S = 0.05 s`:

```
x[k+1] = x[k] + T_S * ẋ(k)
```

**Physical parameters:**

| Parameter | Value | Description |
|-----------|-------|-------------|
| `g` | 10 m/s² | Gravitational acceleration |
| `m` | 1 kg | Pendulum mass |
| `l` | 1 m | Pendulum length |
| `J` | (1/3)ml² | Moment of inertia |
| `T_S` | 0.05 s | Sampling time |

**Reward function:**

```
r_{k+1} = -(θ²[k] + 0.1·ω²[k] + 0.001·T_u²[k])
```

**State and action limits:**

| Variable | Range |
|----------|-------|
| `θ` (angle) | [−π, π] |
| `ω` (angular velocity) | [−8, 8] rad/s |
| `T_u` (torque input) | [−2, 2] N·m |

### Simulation-Based Planning Integration

**Simulation Model vs. Experience Replay Comparison**

```mermaid
flowchart TD
    subgraph "Task 1 - Experience Replay"
        A1["interact(real env)"] --> B1["model dict\n(state,action) -> (next_state,reward)"]
        B1 --> C1["learn_planning_from_experience\nrandom sample from dict"]
    end
    subgraph "Task 2 - Simulation Model"
        A2["interact(real env)"] --> B2["pendulum_model.step(action)\nforward Euler integration"]
        B2 --> C2["learn\nsame Q-update"]
    end
```

The Dyna-Q loop structure is the same in both tasks. The only change is replacing the experience-replay dict with calls to `pendulum_model.step`. The simulation model integrates available domain knowledge, allowing planning in states that have never been visited.

Sources: `exercises/templates/ex07/LearningAndPlanning.ipynb:572-654`

---

## Notebook Structure Summary

```mermaid
flowchart TD
    N1["Imports & setup\n(matplotlib, numpy, gymnasium)"]
    N2["discretize_state / continualize_action\n(shared discretization utilities)"]
    N3["Task 1: Dyna-Q\ninteract / learn / learn_planning_from_experience\npendulumDynaQ"]
    N4["experiment(pi)\n(evaluation & rendering)"]
    N5["Comparison plot\nno_planning_history vs with_planning_history"]
    N6["Task 2: Simulation-based planning\npendulum_model class\nDyna-Q with model.step"]

    N1 --> N2 --> N3 --> N4 --> N5 --> N6
```

Sources: `exercises/templates/ex07/LearningAndPlanning.ipynb`, `exercises/solutions/ex07/LearningAndPlanning.ipynb`, `exercises/solutions/ex07/readme.md`

---

# Page: Exercise 08: Supervised Learning for Electric Drive Prediction

# Exercise 08: Supervised Learning for Electric Drive Prediction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exercises/solutions/ex08/SupervisedLearning.ipynb](exercises/solutions/ex08/SupervisedLearning.ipynb)
- [exercises/solutions/ex08/readme.md](exercises/solutions/ex08/readme.md)
- [exercises/solutions/ex08/reduced_emotor.zip](exercises/solutions/ex08/reduced_emotor.zip)
- [exercises/templates/ex08/SupervisedLearning.ipynb](exercises/templates/ex08/SupervisedLearning.ipynb)
- [exercises/templates/ex08/kfold-cv.png](exercises/templates/ex08/kfold-cv.png)
- [exercises/templates/ex08/readme.md](exercises/templates/ex08/readme.md)
- [exercises/templates/ex08/reduced_emotor.zip](exercises/templates/ex08/reduced_emotor.zip)

</details>



## Purpose and Scope

This page documents Exercise 08, which is a deliberate detour from the primary RL curriculum into supervised machine learning fundamentals. It uses real lab measurements from a three-phase electric motor test bench to teach data loading, exploratory data analysis (EDA), feature engineering, k-fold cross-validation, and both regression and classification with linear models and neural networks.

For the preceding RL exercises, see [Exercise 07: Planning and Learning with Dyna](#3.7). For exercises that resume the RL-specific function approximation curriculum, see [Exercise 09: Function Approximation Prediction](#3.9).

---

## Connection to Reinforcement Learning

The electric motor system has a direct RL interpretation, motivating supervised learning as a tool for system identification — the kind of world model needed for model-based RL.

| RL Concept | Motor Domain | Dataset Column(s) |
|---|---|---|
| Environment | Three-phase electric motor | — |
| State | Electrical state at step k | `id_k`, `iq_k`, `epsilon_k` |
| Action | Converter switching state at step k | `n_k` |
| Previous Action | Switching state applied before step k | `n_1k` |
| Next State | Electrical state at step k+1 | `id_k1`, `iq_k1` |

Knowing which switching state leads to which current change at each point in time is the core control problem the dataset addresses.

Sources: [exercises/templates/ex08/SupervisedLearning.ipynb:91-131]()

---

## Dataset: `reduced_emotor.zip`

The bundled dataset is a reduced, balanced version of the Kaggle electric motor system identification dataset.

- **File**: `reduced_emotor.zip` (compressed CSV)
- **Shape**: 2,450,000 rows × 7 columns
- **Records are shuffled** — only adjacent step pairs (k, k+1) are preserved, not longer time series
- **Balance**: Each switching state transition pair appears exactly 50,000 times (intentionally balanced for this exercise)

### Column Definitions

| Column | Type | Description |
|---|---|---|
| `n_1k` | int (1–7) | Elementary vector (switching state) applied between step k-1 and k |
| `id_k` | float (A) | d-axis current at step k |
| `iq_k` | float (A) | q-axis current at step k |
| `epsilon_k` | float (rad) | Rotor angle at step k, range [−π, π] |
| `n_k` | int (1–7) | Elementary vector applied between step k and k+1 |
| `id_k1` | float (A) | d-axis current at step k+1 |
| `iq_k1` | float (A) | q-axis current at step k+1 |

`n_k` and `n_1k` are categorical integer columns representing label-encoded converter switching states. The d/q notation refers to direct-quadrature (Park) transformation coordinates.

Sources: [exercises/solutions/ex08/SupervisedLearning.ipynb:109-131](), [exercises/templates/ex08/SupervisedLearning.ipynb:109-132]()

---

## Notebook Structure

The exercise is contained in a single notebook file in both template and solution forms.

**Diagram: Notebook Sections and Code Entities**

```mermaid
flowchart TD
    nb["SupervisedLearning.ipynb"]

    nb --> secA["a) Data Set"]
    secA --> a1["pd.read_csv('reduced_emotor.zip')"]
    secA --> a2["df.assign(pairs=...)"]

    nb --> secB["b) Exploratory Data Analysis"]
    secB --> b1["plot_dist(_df)"]
    secB --> b2["dist_plot(dframe, cols_to_plot)"]
    secB --> b3["df.corr() + sns.heatmap()"]
    secB --> task1["Task 1: sin_eps_k, cos_eps_k, i_norm_k, i_norm_k1"]

    nb --> secC["c) Cross Validation"]
    secC --> c1["KFold(n_splits=5, shuffle=True)"]

    nb --> secD["d) Regression"]
    secD --> d1["enriched_df"]
    d1 --> d2["ohe_df"]
    secD --> d3["LinearRegression"]
    secD --> task2["Task 2: OHE + StandardScaler"]
    secD --> d4["PyTorch Neural Network"]

    nb --> secE["e) Classification"]
    secE --> e1["Linear classifier"]
    secE --> e2["PyTorch Neural Network"]
```

Sources: [exercises/templates/ex08/readme.md:1-17](), [exercises/templates/ex08/SupervisedLearning.ipynb:1-800]()

---

## Part a: Data Set

### Loading

The compressed CSV is loaded directly with pandas:

```python
df = pd.read_csv('reduced_emotor.zip')
print(df.shape)  # (2450000, 7)
df.head()
```

Sources: [exercises/solutions/ex08/SupervisedLearning.ipynb:293-297]()

### Adding the `pairs` Feature

A composite categorical feature is added to encode switching state transitions as strings:

```python
df = df.assign(pairs=lambda r: r.n_1k.astype(str) + '->' + r.n_k.astype(str))
```

This creates labels like `"1->3"` representing the transition from switching state 1 (at k-1) to state 3 (at k). The alternative assignment via `df['col'] = ...` is shown and compared. `pairs` is used for grouping during EDA and scatter plotting.

Sources: [exercises/solutions/ex08/SupervisedLearning.ipynb:331-343](), [exercises/templates/ex08/SupervisedLearning.ipynb:226-237]()

---

## Part b: Exploratory Data Analysis

EDA proceeds in three stages: distribution visualization, scatter analysis, and linear correlation.

### Distribution Visualization

`plot_dist(_df)` generates `sns.countplot` bars for `n_1k` and `n_k`. Each switching state occurs approximately 350,000 times in this reduced dataset.

`dist_plot(dframe, cols_to_plot)` renders per-switching-state histograms for all continuous columns. It uses `dframe.groupby('n_k')` to facet rows and `sns.histplot` for each cell. Notable findings:
- `epsilon_k` has a sine-shaped histogram (range [−π, π])
- d/q currents form a semi-sphere joint distribution (lower current magnitudes are more common)

Sources: [exercises/templates/ex08/SupervisedLearning.ipynb:358-446]()

### Scatter Plots

A 7×7 grid of scatter plots shows `id_k`/`iq_k` (x-axis) vs. `id_k1`/`iq_k1` (y-axis) for each of the 49 `pairs` transitions. The DataFrame is sorted by `pairs` before grouping:

```python
df = df.sort_values(by='pairs')
for ax, (k, _df) in zip(axes.flatten(), df.groupby('pairs')):
    ax.scatter(_df.id_k, _df.id_k1, s=.5, label='d')
    ax.scatter(_df.iq_k, _df.iq_k1, s=.5, label='q')
```

Observation: transitions ending at switching state 1 show much less scatter than others, and the overall relationship appears approximately linear.

Sources: [exercises/templates/ex08/SupervisedLearning.ipynb:584-601]()

### Linear Correlation

A Pearson correlation heatmap uses:

```python
corr = df.drop(['pairs'], axis=1).corr()
sns.heatmap(corr, mask=mask, center=0, square=True)
```

Finding: features from step k are strongly linearly correlated with step k+1. Cross-time correlations dominate, confirming a non-stationary process with strong temporal dependency.

Sources: [exercises/templates/ex08/SupervisedLearning.ipynb:643-663]()

### Task 1: Add Features and Plot Distributions

Students add the following features directly to `df`:

| Feature | Formula | Purpose |
|---|---|---|
| `sin_eps_k` | `np.sin(epsilon_k)` | Periodic encoding of rotor angle |
| `cos_eps_k` | `np.cos(epsilon_k)` | Periodic encoding of rotor angle |
| `i_norm_k` | `sqrt(id_k² + iq_k²)` | Current vector amplitude at step k |
| `i_norm_k1` | `sqrt(id_k1² + iq_k1²)` | Current vector amplitude at step k+1 |

After adding these, `dist_plot` is called again with the full updated column list. `i_norm_k1` later serves as a regression target.

Sources: [exercises/templates/ex08/SupervisedLearning.ipynb:485-548]()

---

## Part c: Cross-Validation

A 5-fold cross-validation is set up once and reused for all subsequent model evaluations:

```python
from sklearn.model_selection import KFold
kf = KFold(n_splits=5, shuffle=True)
```

Since the switching state distribution is uniform, stratification is not needed. The `kf` object is iterated via `kf.split(dataframe)` inside each model training loop.

**Diagram: KFold Split and Evaluation Flow**

```mermaid
flowchart LR
    df2["ohe_df or enriched_df\n2450000 rows"]
    kf2["kf = KFold(n_splits=5, shuffle=True)"]
    df2 --> kf2

    kf2 --> tr["x_train, y_train (80%)"]
    kf2 --> te["x_test, y_test (20%)"]

    tr --> fit["model.fit(x_train, y_train)"]
    fit --> pred["model.predict(x_test)"]
    te --> eval["mean_squared_error(y_test, prediction)"]
    pred --> eval

    eval --> out["Per-fold MSE for id_k1, iq_k1, i_norm_k1"]
```

Sources: [exercises/templates/ex08/SupervisedLearning.ipynb:758-780](), [exercises/solutions/ex08/SupervisedLearning.ipynb:875-886]()

---

## Part d: Regression

### Regression Targets

| Target Column | Description |
|---|---|
| `id_k1` | d-current at next step |
| `iq_k1` | q-current at next step |
| `i_norm_k1` | Current vector norm at next step |

All three targets are predicted jointly in a multi-output regression.

### Feature Engineering (`enriched_df`)

The `enriched_df` DataFrame extends `df` with a large set of engineered features. These include polynomial, interaction, and physics-informed cross-product features (the latter sourced from an IEEE paper on this dataset):

**Diagram: Feature Engineering Transformation**

```mermaid
flowchart LR
    subgraph "Raw (from df)"
        id_k["id_k"]
        iq_k["iq_k"]
        eps_k["epsilon_k"]
        nk["n_k"]
        n1k["n_1k"]
    end

    subgraph "enriched_df additions"
        id_sqrd["id_k_sqrd = id_k**2"]
        iq_sqrd["iq_k_sqrd = iq_k**2"]
        cross["iq_x_id_k = id_k * iq_k"]
        norm2["i_norm_sqrd = i_norm_k**2"]
        id_log["id_k_log = log1p(abs(id_k))"]
        id_k_cos["id_k_cos = id_k * cos_eps_k"]
        iq_k_sin["iq_k_sin = iq_k * sin_eps_k"]
        sin2eps["sin_2eps_k = sin(2*epsilon_k)"]
        cos2eps["cos_2eps_k = cos(2*epsilon_k)"]
        id_sin2["id_k_sin_2eps_k = id_k * sin_2eps_k"]
    end

    id_k --> id_sqrd
    id_k --> cross
    iq_k --> iq_sqrd
    iq_k --> cross
    eps_k --> sin2eps
    eps_k --> cos2eps
    id_k --> id_k_cos
    iq_k --> iq_k_sin
    id_k --> id_sin2
```

Sources: [exercises/solutions/ex08/SupervisedLearning.ipynb:830-870](), [exercises/templates/ex08/SupervisedLearning.ipynb:830-870]()

### Linear Regression Baseline

`sklearn.linear_model.LinearRegression` is fit inside the KFold loop. The initial (intentionally flawed) baseline uses:

```python
model = LinearRegression()
model.fit(x_train, y_train)
prediction = model.predict(x_test)
```

MSE is reported per fold and per target. Without proper preprocessing, the error is large and the exercise asks students to diagnose why.

Sources: [exercises/solutions/ex08/SupervisedLearning.ipynb:875-886]()

### Task 2: Preprocessing Fixes

Two preprocessing steps were deliberately omitted from the initial baseline:

**1. One-Hot Encoding of categorical columns `n_k` and `n_1k`:**

```python
ohe_df = enriched_df.assign(
    **{f'n_k_{i}': (enriched_df.n_k == i).astype(int) for i in range(1, 8)},
    **{f'n_1k_{i}': (enriched_df.n_1k == i).astype(int) for i in range(1, 8)}
).drop(['n_k', 'n_1k', 'pairs'], axis=1)
```

This replaces the single integer columns `n_k` and `n_1k` with 7 binary indicator columns each: `n_k_1` through `n_k_7` and `n_1k_1` through `n_1k_7`.

**2. Feature scaling of numerical columns:**

```python
x_cols_to_scale = [c for c in x_cols if not c.startswith(('n_k', 'n_1k'))]
```

`StandardScaler` or `MinMaxScaler` from `sklearn.preprocessing` is applied. The scaler must be fit on the training fold only within each CV iteration to avoid data leakage.

The corrected pipeline is then re-run with `KFold` and `LinearRegression`, showing reduced and consistent MSE across folds.

Sources: [exercises/templates/ex08/SupervisedLearning.ipynb:920-982](), [exercises/solutions/ex08/SupervisedLearning.ipynb:968-982]()

### Neural Network Regression

A PyTorch neural network is trained on the same regression task (`ohe_df` as input, same `kf` CV). Architecture and training loop implementation are left to students, with the expectation of improved MSE over the linear baseline.

---

## Part e: Classification

The final section reframes prediction as classification: given electrical state features, predict the converter switching state `n_k` (a 7-class problem). Both linear classifiers (e.g., scikit-learn logistic regression) and a PyTorch neural network are implemented and evaluated using the same KFold scheme.

Sources: [exercises/templates/ex08/readme.md:12-14]()

---

## Key Libraries and APIs

| Library | Key Symbols Used |
|---|---|
| `pandas` | `read_csv`, `DataFrame.assign`, `DataFrame.groupby`, `value_counts`, `sort_values`, `drop`, `corr` |
| `numpy` | `np.sin`, `np.cos`, `np.sqrt`, `np.log1p`, `np.exp`, `np.zeros_like`, `np.triu_indices_from` |
| `seaborn` | `sns.countplot`, `sns.histplot`, `sns.heatmap` |
| `matplotlib` | `plt.subplots`, `ax.scatter`, `plt.tight_layout` |
| `sklearn.model_selection` | `KFold` |
| `sklearn.linear_model` | `LinearRegression` |
| `sklearn.metrics` | `mean_squared_error` (imported as `mse`) |
| `sklearn.preprocessing` | `StandardScaler`, `MinMaxScaler` |
| `torch` | Neural network regression and classification (student-implemented) |

Sources: [exercises/templates/ex08/SupervisedLearning.ipynb:59-67](), [exercises/solutions/ex08/SupervisedLearning.ipynb:59-66](), [exercises/templates/ex08/readme.md:16-17]()

---

# Page: Exercise 09: Function Approximation Prediction

# Exercise 09: Function Approximation Prediction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exercises/solutions/ex07/LearningAndPlanning.ipynb](exercises/solutions/ex07/LearningAndPlanning.ipynb)
- [exercises/solutions/ex09/FunctionApproximatorPrediction.ipynb](exercises/solutions/ex09/FunctionApproximatorPrediction.ipynb)
- [exercises/solutions/ex09/readme.md](exercises/solutions/ex09/readme.md)
- [exercises/solutions/ex10/FunctionApproximatorControl.ipynb](exercises/solutions/ex10/FunctionApproximatorControl.ipynb)
- [exercises/templates/ex07/LearningAndPlanning.ipynb](exercises/templates/ex07/LearningAndPlanning.ipynb)
- [exercises/templates/ex09/FunctionApproximatorPrediction.ipynb](exercises/templates/ex09/FunctionApproximatorPrediction.ipynb)
- [exercises/templates/ex10/FunctionApproximatorControl.ipynb](exercises/templates/ex10/FunctionApproximatorControl.ipynb)

</details>



## Purpose and Scope

This exercise introduces function approximation as a replacement for tabular methods in RL policy evaluation (prediction). It uses the `MountainCar-v0` environment from Gymnasium, which has a continuous 2D state space that makes tabular approaches impractical.

Three approximation approaches are implemented, each estimating the **state-value function** for a fixed policy:
1. **Linear function approximation** with hand-crafted features via semi-gradient TD(0)
2. **Recursive Least Squares TD (RLS-TD)** for data-efficient parameter estimation
3. **Nonlinear function approximation** using a feedforward neural network (PyTorch)

For the follow-on exercise extending this to control (action-value approximation), see [Exercise 10: Function Approximation Control](#3.10). For background on TD prediction with tabular methods, see [Exercise 05: Temporal-Difference Learning](#3.5).

---

## Notebook Files

| Path | Purpose |
|---|---|
| `exercises/templates/ex09/FunctionApproximatorPrediction.ipynb` | Student template with stubs |
| `exercises/solutions/ex09/FunctionApproximatorPrediction.ipynb` | Reference implementation |

Sources: [exercises/solutions/ex09/readme.md:1-8]()

---

## Environment: MountainCar-v0

The car starts in a valley and must reach the goal flag at the top of the right hill. It cannot climb the hill directly — it must build momentum by swinging back and forth.

| Property | Value |
|---|---|
| State dimensions | 2 (position, velocity) |
| Position range | `[-1.2, 0.6]` |
| Velocity range | `[-0.07, 0.07]` |
| Action space | Discrete: 0 (left), 1 (idle), 2 (right) |
| Reward per timestep | `-1` |
| Terminal condition | `position > 0.5` |

The exercise focuses on **prediction**: evaluating a **fixed policy**, not learning a better one. The goal is to estimate how good each state is under that fixed policy.

Sources: [exercises/solutions/ex09/FunctionApproximatorPrediction.ipynb:32-51]()

---

## Fixed Policy

The policy used throughout this exercise is pre-defined and is not changed during training:

```python
def policy(state):
    pos, vel = state
    action = 2 * int(vel > 0)
    return action
```

This policy accelerates right (action `2`) when velocity is positive and coasts/brakes left (action `0`) otherwise, implementing a basic swing-up strategy.

Sources: [exercises/solutions/ex09/FunctionApproximatorPrediction.ipynb:203-216]()

---

## Task 1: Linear Function Approximation with Semi-Gradient TD(0)

### Mathematical Formulation

The linear value estimator has the form:

$$\hat{v}(\mathbf{x}_k) = \mathbf{w}^\text{T} \tilde{\mathbf{x}}_k$$

where `w` is the weight vector and `x̃_k = feature(x_k)` is the feature vector derived from the raw state.

The **semi-gradient TD(0) update** is:

$$\delta = r_{k+1} + \gamma \hat{v}(\mathbf{x}_{k+1}) - \hat{v}(\mathbf{x}_k)$$
$$\mathbf{w} \leftarrow \mathbf{w} + \alpha \cdot \delta \cdot \tilde{\mathbf{x}}_k$$

### Key Functions

**Function Signature Overview:**

| Function | Signature | Purpose |
|---|---|---|
| `feature` | `(state) → ndarray` | Map raw state to feature vector |
| `interact` | `(state) → (next_state, reward, done)` | Step the environment using the fixed policy |
| `forward` | `(w, feat_state) → float` | Compute value estimate: `w @ feat_state` |
| `learn` | `(w, state, next_state, reward, alpha, gamma) → w` | One TD(0) weight update |

Sources: [exercises/solutions/ex09/FunctionApproximatorPrediction.ipynb:218-314]()

### Feature Engineering

The `feature` function is the key design choice. The solution implements:

```
feature_vec = [1, pos, vel, vel², sin(3·pos), cos(3·pos)] × (1 - win)
```

where `win = int(pos > 0.5)`. The multiplication by `(1 - win)` ensures the feature vector collapses to **zero at the terminal state**, so the bootstrapped value at the goal is zero — a necessary condition for correct TD prediction.

The sinusoidal terms `sin(3·pos)` and `cos(3·pos)` are motivated by the MountainCar source dynamics, which use `sin(3·pos)` in the physics equations. Including these in the feature vector lets the linear model capture the nonlinear structure of the environment.

Sources: [exercises/solutions/ex09/FunctionApproximatorPrediction.ipynb:218-235]()

### Training Loop Structure

**Diagram: Task 1 — Semi-Gradient TD(0) Training Loop**

```mermaid
flowchart TD
    A["env.reset()"] --> B["feature(state)"]
    B --> C["w = zeros(len(feature_vec))"]
    C --> D["Episode Loop (nb_episodes=500)"]
    D --> E["interact(state)\n→ next_state, reward, done"]
    E --> F["learn(w, state, next_state, reward, alpha, gamma)"]
    F --> G["feature(state)\nfeature(next_state)"]
    G --> H["forward(w, feat_state)\nforward(w, feat_next_state)"]
    H --> I["error = reward + gamma*next_value - now_value"]
    I --> J["w += alpha * error * feat_state"]
    J --> K{"done?"}
    K -->|"No"| E
    K -->|"Yes"| L["env.reset()"]
    L --> D
```

Sources: [exercises/solutions/ex09/FunctionApproximatorPrediction.ipynb:353-391]()

### Hyperparameters (Task 1)

| Parameter | Value |
|---|---|
| `alpha` (learning rate) | `0.1` |
| `gamma` (discount factor) | `0.9` |
| `nb_episodes` | `500` |
| Feature dimension | `6` |

### Value Function Visualization

After training, the solution evaluates `forward(w, feature([pos, vel]))` over a 100×100 grid of states and plots the result as a 2D color map and 3D surface. The visited states from training are overlaid to identify where the approximation is reliable.

Sources: [exercises/templates/ex09/FunctionApproximatorPrediction.ipynb:345-415]()

---

## Task 2: Recursive Least Squares TD (RLS-TD)

RLS-TD updates weights based on all past observations (not just the latest), using a covariance matrix `P` and a **forgetting factor** `λ ∈ [0, 1]`.

### Key Differences from Task 1

| Aspect | Semi-Gradient TD(0) | RLS-TD |
|---|---|---|
| Step size | `alpha` (scalar) | Replaced by `P` (covariance matrix) |
| Memory of past | None (online, single-step) | Maintained via `P` |
| Parameter | `alpha` | `_lambda` (forgetting factor) |
| Weight shape | `(n,)` row vector | `(n, 1)` column vector |

### `learn` Function Signature (Task 2)

```
learn(w, P, state, next_state, reward, _lambda, gamma, ident_mat) → (w, P)
```

- `P`: covariance matrix, initialized as `np.eye(feat_dims)`
- `w`: initialized as `np.zeros((feat_dims, 1))` (column vector)
- `ident_mat`: identity matrix of shape `(feat_dims, feat_dims)`
- The `interact` and `forward` functions from Task 1 are reused

The exercise checks stability for `_lambda ∈ {0.9, 0.99, 1.0}`.

Sources: [exercises/templates/ex09/FunctionApproximatorPrediction.ipynb:430-614]()

---

## Task 3: Nonlinear Function Approximation (ANN)

### Motivation

The linear approximator requires manual feature engineering to capture nonlinear dynamics. A neural network can learn relevant nonlinear representations directly from normalized states.

### Normalization

The `normalize(state)` function applies min-max scaling to map the raw state into `[-1, 1]`:

$$\text{normalize}(\text{pos}) \in [-1.2, 0.6] \rightarrow [-1, 1]$$
$$\text{normalize}(\text{vel}) \in [-0.07, 0.07] \rightarrow [-1, 1]$$

### Network Architecture

**Diagram: FeedForwardNetwork Architecture**

```mermaid
flowchart LR
    I["Input\n(2: pos, vel)"] --> FC1["fc1: Linear(2→16)"]
    FC1 --> R1["ReLU"]
    R1 --> FC2["fc2: Linear(16→16)"]
    FC2 --> R2["ReLU"]
    R2 --> FC3["fc3: Linear(16→1)"]
    FC3 --> O["Output\nV(state)"]
```

Sources: [exercises/templates/ex09/FunctionApproximatorPrediction.ipynb:696-730]()

### `FeedForwardNetwork` Class

Defined as a `nn.Module` subclass with three `nn.Linear` layers and `torch.relu` activations. The `forward(x)` method outputs a scalar state-value estimate.

### `learn` Function (Task 3)

```
learn(model, state, next_state, reward, gamma, optimizer, mse_loss) → loss
```

Implements the **semi-gradient TD(0) update via backpropagation**:
1. Compute the TD target: `target = reward + gamma * model(normalize(next_state)).detach()`
2. Compute current value: `value = model(normalize(state))`
3. Compute MSE loss between value and target
4. Backpropagate and update with `optimizer.step()`

The `.detach()` on the next-state value is critical — it stops gradient flow through the bootstrap target, matching the "semi-gradient" definition.

### Hyperparameters (Task 3)

| Parameter | Value |
|---|---|
| `alpha` (learning rate) | `0.0001` |
| `gamma` | `0.9` |
| `nb_episodes` | `1000` |
| Hidden layer size | `16` |

Sources: [exercises/templates/ex09/FunctionApproximatorPrediction.ipynb:694-770]()

---

## Code Entity Map

**Diagram: Code Entities by Task**

```mermaid
flowchart TD
    subgraph NB["FunctionApproximatorPrediction.ipynb"]
      subgraph T1["Task 1: Semi-Gradient TD(0)"]
        policy["policy(state)"]
        feature["feature(state)"]
        interact1["interact(state)"]
        forward["forward(w, feat_state)"]
        learn1["learn(w, state, next_state, reward, alpha, gamma)"]
      end
      subgraph T2["Task 2: RLS-TD"]
        feature2["feature(state)"]
        learn2["learn(w, P, state, next_state, reward, _lambda, gamma, ident_mat)"]
        interact2["reuse interact()"]
        forward2["reuse forward()"]
      end
      subgraph T3["Task 3: ANN"]
        normalize["normalize(state)"]
        FFN["FeedForwardNetwork(nn.Module)"]
        learn3["learn(model, state, next_state, reward, gamma, optimizer, mse_loss)"]
      end
    end
    ENV["gym.make('MountainCar-v0')"] --> interact1
    ENV --> interact2
    policy --> interact1
    feature --> learn1
    feature --> forward
    forward --> learn1
    feature2 --> learn2
    normalize --> FFN
    FFN --> learn3
```

Sources: [exercises/solutions/ex09/FunctionApproximatorPrediction.ipynb:203-391](), [exercises/templates/ex09/FunctionApproximatorPrediction.ipynb:188-730]()

---

## Comparison of Approaches

| Property | Task 1 (Linear TD) | Task 2 (RLS-TD) | Task 3 (ANN) |
|---|---|---|---|
| Approximator form | `w^T * feature(s)` | `w^T * feature(s)` | `FeedForwardNetwork` |
| Feature engineering | Required | Required | Not required (uses `normalize`) |
| Update method | Online gradient step | Matrix inversion (recursive) | Backpropagation |
| Key hyperparameter | `alpha` | `_lambda` | `alpha`, network topology |
| Weight type | `ndarray (n,)` | `ndarray (n,1)` | `nn.Module` parameters |
| Data efficiency | Low (single-step) | High (uses all past data) | Medium |

Sources: [exercises/solutions/ex09/readme.md:1-8](), [exercises/solutions/ex09/FunctionApproximatorPrediction.ipynb:1-391]()

---

## Dependencies

| Library | Usage |
|---|---|
| `numpy` | Weight vectors, feature computation, value grid evaluation |
| `gymnasium` | `MountainCar-v0` environment |
| `torch`, `torch.nn`, `torch.optim` | ANN definition and training (Task 3) |
| `matplotlib`, `mpl_toolkits.mplot3d` | 2D and 3D value function plots |
| `tqdm` | Progress display over episode loops |

Sources: [exercises/solutions/ex09/FunctionApproximatorPrediction.ipynb:86-96]()

---

# Page: Exercise 10: Function Approximation Control

# Exercise 10: Function Approximation Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exercises/solutions/ex07/LearningAndPlanning.ipynb](exercises/solutions/ex07/LearningAndPlanning.ipynb)
- [exercises/solutions/ex09/FunctionApproximatorPrediction.ipynb](exercises/solutions/ex09/FunctionApproximatorPrediction.ipynb)
- [exercises/solutions/ex10/FunctionApproximatorControl.ipynb](exercises/solutions/ex10/FunctionApproximatorControl.ipynb)
- [exercises/solutions/ex10/readme.md](exercises/solutions/ex10/readme.md)
- [exercises/solutions/ex10/utils.py](exercises/solutions/ex10/utils.py)
- [exercises/templates/ex07/LearningAndPlanning.ipynb](exercises/templates/ex07/LearningAndPlanning.ipynb)
- [exercises/templates/ex09/FunctionApproximatorPrediction.ipynb](exercises/templates/ex09/FunctionApproximatorPrediction.ipynb)
- [exercises/templates/ex10/FunctionApproximatorControl.ipynb](exercises/templates/ex10/FunctionApproximatorControl.ipynb)

</details>



## Purpose and Scope

This page documents Exercise 10, which extends function approximation from prediction to **control** using the `MountainCar-v0` environment. The exercise introduces semi-gradient Sarsa with a PyTorch ANN as the action-value estimator, then explores more capable feature representations using Radial Basis Functions (RBF) and Least Squares Policy Iteration (LSPI) with Recursive Least Squares Sarsa (RLS-Sarsa).

For the prediction-only counterpart (Exercise 09), which covers semi-gradient TD(0) and linear function approximators for state-value estimation, see [Exercise 09: Function Approximation Prediction](#3.9).

---

## Environment

The exercise reuses the `MountainCar-v0` gymnasium environment established in Exercise 09.

| Property | Value |
|---|---|
| State space | position ∈ [-1.2, 0.6], velocity ∈ [-0.07, 0.07] |
| Action space | 0 (accelerate left), 1 (idle), 2 (accelerate right) |
| Reward | −1 per timestep |
| Episode termination | goal reached (position ≥ 0.5) or 200 timesteps elapsed |
| Objective | Minimize steps to reach the goal |

The car cannot climb directly and must build momentum by oscillating. The reward structure makes shortest-path solutions optimal.

Sources: [exercises/solutions/ex10/FunctionApproximatorControl.ipynb:30-35](), [exercises/solutions/ex10/readme.md:1-8]()

---

## Exercise Structure

The exercise comprises three tasks, each adding capability over the previous:

```mermaid
flowchart TD
    T1["Task 1: ANN Semi-Gradient Sarsa
    FeedForwardNetwork + featurize"]
    T2["Task 2: RBF Feature Engineering
    RBFSampler + semi-gradient Sarsa"]
    T3["Task 3: LSPI with RLS-Sarsa
    RBFSampler + RLS update"]

    T1 --> T2
    T2 --> T3
```

Sources: [exercises/solutions/ex10/readme.md:1-8]()

---

## Task 1: ANN-Based Semi-Gradient Sarsa

### Overview

Task 1 replaces the tabular Q-table from earlier exercises with a PyTorch feedforward network. The network maps a featurized state to Q-values for all three actions simultaneously. The update rule is semi-gradient Sarsa: the target uses the bootstrapped next-state Q-value, but gradients are not propagated through the target computation.

### The `featurize` Function

[exercises/solutions/ex10/FunctionApproximatorControl.ipynb:178-192]()

`featurize(state)` applies MinMax normalization to map the raw state into `[-1, 1]²`:

- position: maps `[-1.2, 0.6]` → `[-1, 1]`
- velocity: maps `[-0.07, 0.07]` → `[-1, 1]`

Returns a `numpy` array of shape `(1, 2)` suitable for direct input to the PyTorch model.

### The `FeedForwardNetwork` Class

[exercises/solutions/ex10/FunctionApproximatorControl.ipynb:201-219]()

```
Input (2) → Linear(64) → ReLU → Linear(64) → ReLU → Linear(3)
```

The output has one logit per action; the full Q-vector for a given state is produced in a single forward pass.

| Layer | In | Out | Activation |
|---|---|---|---|
| `fc1` | 2 | 64 | ReLU |
| `fc2` | 64 | 64 | ReLU |
| `fc3` | 64 | 3 | None |

### Core Function Interfaces

**Control flow diagram:**

```mermaid
sequenceDiagram
    participant "Training Loop" as Loop
    participant "interact()" as Interact
    participant "policy()" as Policy
    participant "FeedForwardNetwork.forward()" as Model
    participant "learn()" as Learn

    Loop->>Interact: "env, state, model, deterministic, epsilon"
    Interact->>Policy: "state, model, deterministic, epsilon"
    Policy->>Model: "featurize(state) as tensor"
    Model-->>Policy: "action_values [1, 3]"
    Policy-->>Interact: "action, action_values"
    Interact-->>Loop: "next_state, reward, done, action, action_values"
    Loop->>Learn: "model, state, next_state, reward, done, action, gamma, epsilon, optimizer, loss_fn"
    Learn->>Policy: "next_state (for Sarsa target)"
    Policy-->>Learn: "next_action, next_action_values"
    Learn->>Model: "forward(featurize(state))"
    Model-->>Learn: "Q(state, :)"
    Learn-->>Loop: "loss scalar"
```

Sources: [exercises/solutions/ex10/FunctionApproximatorControl.ipynb:222-310]()

#### `policy(state, model, deterministic, epsilon)`

Performs an epsilon-greedy action selection using the ANN:

1. Converts `featurize(state)` to a `torch.float32` tensor.
2. Calls `model.forward()` with `torch.no_grad()` to get `action_values` of shape `(1, 3)`.
3. If `deterministic=True` or `random() > epsilon`: selects `argmax(action_values)`.
4. Otherwise: selects uniformly from `{0, 1, 2}`.

Returns `(action, action_values)`.

#### `interact(env, state, model, deterministic, epsilon)`

1. Calls `policy(state, model, deterministic, epsilon)` to get `action`.
2. Calls `env.step(action)` and combines `terminated or truncated` into `done`.

Returns `(next_state, reward, done, action, action_values)`.

#### `learn(model, state, next_state, reward, done, action, gamma, epsilon, optimizer, loss_function)`

Implements the semi-gradient Sarsa update:

| Condition | Target |
|---|---|
| `not done` | `reward + gamma * Q(next_state, next_action)` |
| `done` | `reward` |

The `next_action` is drawn epsilon-greedily from `policy(next_state, ...)`. The network weights update via `loss.backward()` → `optimizer.step()`, where loss is `MSELoss(Q(state, action), target)`. Gradients are **not** propagated through the target computation.

Returns `loss.item()`.

Sources: [exercises/solutions/ex10/FunctionApproximatorControl.ipynb:278-310]()

### Training Hyperparameters

[exercises/solutions/ex10/FunctionApproximatorControl.ipynb:318-386]()

| Hyperparameter | Value |
|---|---|
| `alpha` (SGD learning rate) | 0.0001 |
| `gamma` (discount factor) | 1.0 |
| `epsilon` | 0.15 |
| `nb_episodes` | 300 |
| Optimizer | `torch.optim.SGD` |
| Loss | `torch.nn.MSELoss` |

### Monitoring with `plot_surface`

The utility function `plot_surface` in [exercises/solutions/ex10/utils.py:6-42]() renders the learned greedy-policy value surface.

It:
1. Evaluates `model` over a `100×100` grid of `(position, velocity)` pairs.
2. Computes `max_a Q(state, a)` at each grid point.
3. Plots as a 3D surface of `-max Q` (negated since values are negative).
4. Overlays the visited states as red scatter points.

### Limitations of Task 1

With only 2 normalized features, the ANN generalizes aggressively. Action-values for large unvisited regions are dominated by a few observed states near the initial position. This interferes with optimistic exploration and can prevent convergence.

Sources: [exercises/solutions/ex10/FunctionApproximatorControl.ipynb:454-457]()

---

## Task 2: Feature Engineering with RBF Kernels

Task 2 addresses the underfitting limitation of Task 1 by replacing `featurize` with a higher-dimensional RBF encoding via `sklearn.kernel_approximation.RBFSampler`.

The `RBFSampler` from scikit-learn approximates an RBF kernel feature map. It is typically fit on a sample of observed states, then used to transform each state into a higher-dimensional feature vector before passing it to the network (or a linear model).

**Pipeline structure:**

```mermaid
flowchart LR
    S["raw state
    [pos, vel]"]
    N["sklearn.preprocessing.StandardScaler"]
    R["sklearn.kernel_approximation.RBFSampler"]
    M["FeedForwardNetwork or
    linear weight vector w"]
    Q["Q-values"]

    S --> N --> R --> M --> Q
```

Sources: [exercises/solutions/ex10/FunctionApproximatorControl.ipynb:70-83](), [exercises/solutions/ex10/readme.md:5-7]()

---

## Task 3: LSPI with RLS-Sarsa

Task 3 implements Recursive Least Squares Sarsa (RLS-Sarsa), a data-efficient alternative to gradient-descent-based updates. This approach is analogous to the RLS-TD used in Exercise 09 for prediction, but extended to action-value estimation under a Sarsa-style target.

Key properties of RLS-Sarsa:
- Uses a covariance matrix `P` to weight all past observations optimally.
- Controlled by a forgetting factor `λ ∈ [0, 1]` rather than a step size `α`.
- Can converge with substantially fewer environment interactions compared to SGD-based methods.

This forms the basis of Least Squares Policy Iteration (LSPI): iterating between a policy improvement step (greedy over the current Q estimate) and a policy evaluation step (RLS-Sarsa).

Sources: [exercises/solutions/ex10/readme.md:7]()

---

## File Locations

| File | Description |
|---|---|
| `exercises/templates/ex10/FunctionApproximatorControl.ipynb` | Student template with `raise NotImplementedError()` stubs |
| `exercises/solutions/ex10/FunctionApproximatorControl.ipynb` | Reference solution notebook |
| `exercises/solutions/ex10/utils.py` | `plot_surface` utility for visualizing Q-value surfaces |
| `exercises/solutions/ex10/readme.md` | Short task summary |

Sources: [exercises/solutions/ex10/readme.md:1-8](), [exercises/solutions/ex10/utils.py:1-42]()

---

## Relationship to Surrounding Exercises

```mermaid
flowchart LR
    E09["Exercise 09
    Semi-gradient TD(0)
    linear V(s)
    MountainCar prediction"]
    E10["Exercise 10
    Semi-gradient Sarsa
    ANN Q(s,a)
    MountainCar control"]
    E11["Exercise 11
    Policy Gradient / REINFORCE
    Actor-Critic
    LunarLander"]

    E09 --> E10 --> E11
```

Exercise 09 (see [Exercise 09: Function Approximation Prediction](#3.9)) covers linear `V(s)` approximation with hand-crafted features and a fixed policy. Exercise 10 moves to learning a policy by approximating `Q(s, a)` with an ANN. Exercise 11 (see [Exercise 11: Policy Gradient Methods](#3.11)) transitions to policy-gradient methods on a harder environment.

Sources: [exercises/solutions/ex10/FunctionApproximatorControl.ipynb:30-35]()

---

# Page: Exercise 11: Policy Gradient Methods

# Exercise 11: Policy Gradient Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exercises/solutions/ex11/readme.md](exercises/solutions/ex11/readme.md)
- [exercises/templates/ex11/readme.md](exercises/templates/ex11/readme.md)

</details>



## Purpose and Scope

This page documents Exercise 11, which introduces **policy gradient methods** as a means of learning control policies directly over continuous state and action spaces. The exercise uses the `LunarLander-v3` environment from OpenAI's `gymnasium` library.

The two tasks covered are:
1. Monte-Carlo policy gradient (**REINFORCE**) with a Gaussian policy
2. **Actor-Critic** with TD(0) advantage targets and a Gaussian policy

This exercise builds on function approximation concepts introduced in Exercises 09 and 10 (see [Exercise 09: Function Approximation Prediction](#3.9) and [Exercise 10: Function Approximation Control](#3.10)), but shifts from value-based approaches to direct policy optimization. For deep RL extensions (DDPG, PPO) that follow this exercise, see [Exercise 12/13: DDPG and PPO](#3.12).

Sources: [exercises/solutions/ex11/readme.md:1-8](), [exercises/templates/ex11/readme.md:1-8]()

---

## Environment: LunarLander-v3

The `LunarLander-v3` environment from `gymnasium` provides a continuous-control problem based on the classic Atari Lunar Lander arcade game.

| Property | Value |
|---|---|
| Environment ID | `LunarLander-v3` |
| State space | 8-dimensional continuous vector |
| Action space | 2-dimensional continuous vector |
| Episode termination | Landing, crash, or timeout |
| Goal | Land the spacecraft safely between flags |

The 8-dimensional state encodes position, velocity, angle, angular velocity, and leg contact signals. The 2-dimensional action encodes the main engine throttle and the lateral thruster.

The continuous action space makes tabular and simple discretization approaches impractical, motivating the policy gradient framework.

Sources: [exercises/solutions/ex11/readme.md:1-8]()

---

## Exercise File Structure

**Exercise directory layout:**

```
exercises/
├── templates/
│   └── ex11/
│       ├── readme.md
│       └── (notebook template files)
└── solutions/
    └── ex11/
        ├── readme.md
        └── (solution notebook files)
```

The templates directory contains incomplete notebooks for students to fill in, while the solutions directory contains reference implementations.

Sources: [exercises/templates/ex11/readme.md:1-8](), [exercises/solutions/ex11/readme.md:1-8]()

---

## Feature Preprocessing: RBFSampler

Before passing raw states to the policy or value networks, states are preprocessed using `RBFSampler` from `scikit-learn`. This maps the 8-dimensional raw state into a higher-dimensional feature vector using radial basis function (RBF) kernels, which can improve learning stability for linear or shallow approximators.

**Feature preprocessing pipeline diagram:**

```mermaid
flowchart LR
    envA["LunarLander-v3\n(gymnasium)"] --> rawA["raw state\n(8-dim float)"]
    rawA --> rbfA["RBFSampler\n(scikit-learn)"]
    rbfA --> featA["feature vector\n(n_components-dim)"]
    featA --> netA["PolicyNetwork /\nActorCritic"]
```

The `RBFSampler` is fit on a sample of environment observations before training begins, so its parameters are fixed during learning.

---

## Task 1: REINFORCE (Monte-Carlo Policy Gradient)

REINFORCE is the foundational policy gradient algorithm. It collects full episodes, then uses the cumulative discounted return $G_t$ as the gradient signal.

### Gaussian Policy

Rather than outputting a discrete action, the `PolicyNetwork` outputs the **mean** $\mu(s;\theta)$ and **standard deviation** $\sigma(s;\theta)$ of a Gaussian distribution over each action dimension. Actions are sampled from this distribution at each step:

$$a \sim \mathcal{N}(\mu(s;\theta),\, \sigma(s;\theta)^2)$$

### PolicyNetwork Structure

The `PolicyNetwork` class is a PyTorch neural network with:
- Input: preprocessed feature vector from `RBFSampler`
- Output: mean and (optionally log-)standard-deviation parameters for each of the 2 action dimensions
- Optimization: gradient ascent on the policy objective using log-probability weighted returns

**REINFORCE algorithm flow:**

```mermaid
flowchart TD
    A["initialize PolicyNetwork"] --> B["collect full episode\nusing Gaussian policy"]
    B --> C["compute discounted returns G_t\nfor each timestep t"]
    C --> D["for each timestep t:\ncompute log pi(a_t | s_t; theta)"]
    D --> E["compute policy gradient:\nnabla J = sum_t G_t * nabla log pi(a_t|s_t)"]
    E --> F["update theta via\ngradient ascent (Adam/SGD)"]
    F --> G{"converged?"}
    G -- No --> B
    G -- Yes --> H["done"]
```

### REINFORCE: Key Parameters

| Parameter | Role |
|---|---|
| `gamma` | Discount factor for return computation |
| `alpha` (learning rate) | Step size for policy parameter update |
| `n_components` | RBFSampler feature dimension |
| Episode length | Number of steps before gradient update |

---

## Task 2: Actor-Critic with TD(0) Targets

The Actor-Critic approach replaces the full Monte-Carlo return $G_t$ with a **TD(0) advantage estimate**, reducing variance at the cost of some bias.

### Architecture

The Actor-Critic class maintains two function approximators:
- **Actor**: parameterizes the Gaussian policy $\pi(a|s;\theta)$ — equivalent to the `PolicyNetwork` from Task 1
- **Critic**: estimates the state value $V(s;\mathbf{w})$, used to compute the TD advantage

### TD(0) Advantage Target

At each step, the advantage is approximated as:

$$\delta_t = r_t + \gamma V(s_{t+1};\mathbf{w}) - V(s_t;\mathbf{w})$$

This TD error $\delta_t$ replaces the return $G_t$ as the weighting signal for the actor's gradient update.

**Actor-Critic algorithm flow:**

```mermaid
flowchart TD
    AC_init["initialize ActorCritic\n(actor + critic networks)"] --> AC_step["observe state s_t\nfrom LunarLander-v3"]
    AC_step --> AC_sample["sample action a_t ~ pi(a|s_t; theta)\nvia Gaussian policy"]
    AC_sample --> AC_env["execute a_t, observe r_t and s_{t+1}"]
    AC_env --> AC_td["compute TD error:\ndelta = r + gamma * V(s_{t+1}) - V(s_t)"]
    AC_td --> AC_critic["update critic weights w:\nminimize delta^2"]
    AC_td --> AC_actor["update actor weights theta:\ngradient ascent with delta * log pi(a_t|s_t)"]
    AC_actor --> AC_done{"terminal?"}
    AC_done -- No --> AC_step
    AC_done -- Yes --> AC_reset["reset environment"]
    AC_reset --> AC_step
```

### Comparison: REINFORCE vs Actor-Critic

| Property | REINFORCE | Actor-Critic (TD0) |
|---|---|---|
| Update frequency | Once per episode | Every timestep |
| Gradient signal | Full return $G_t$ | TD error $\delta_t$ |
| Variance | High | Lower |
| Bias | None (unbiased) | Introduced by bootstrapping |
| Data efficiency | Lower | Higher |
| Requires critic | No | Yes |

---

## Code Entity Map

The following diagram maps the major algorithmic concepts to their corresponding code entities in the exercise:

```mermaid
flowchart LR
    subgraph env_layer ["Environment Layer"]
        LLE["LunarLander-v3\n(gymnasium.make)"]
        RBFS["RBFSampler\n(sklearn.kernel_approximation)"]
    end

    subgraph task1 ["Task 1: REINFORCE"]
        PN["PolicyNetwork\n(torch.nn.Module)"]
        REINFORCE_loop["episode_loop\n(collect, compute G_t, update)"]
    end

    subgraph task2 ["Task 2: Actor-Critic"]
        AC["ActorCritic\n(class)"]
        ACTOR["actor\n(Gaussian policy head)"]
        CRITIC["critic\n(value estimator V(s))"]
        TD0["td_error\n(delta = r + gamma*V(s') - V(s))"]
    end

    LLE --> RBFS
    RBFS --> PN
    RBFS --> AC
    AC --> ACTOR
    AC --> CRITIC
    CRITIC --> TD0
    TD0 --> ACTOR
    PN --> REINFORCE_loop
```

Sources: [exercises/solutions/ex11/readme.md:1-8](), [exercises/templates/ex11/readme.md:1-8]()

---

## Relationship to Other Exercises

| Exercise | Environment | Approach | Action Space |
|---|---|---|---|
| Ex 09 ([§3.9](#3.9)) | MountainCar-v0 | Semi-gradient TD prediction | Discrete |
| Ex 10 ([§3.10](#3.10)) | MountainCar-v0 | Semi-gradient Sarsa control (ANN) | Discrete |
| **Ex 11** | **LunarLander-v3** | **REINFORCE / Actor-Critic** | **Continuous** |
| Ex 12/13 ([§3.12](#3.12)) | Goddard Rocket | DDPG / PPO (deep RL) | Continuous |

Exercise 11 is the bridge between shallow function approximation methods and the deep RL methods of Exercise 12/13. It introduces the policy gradient framework that underlies both PPO and (the actor component of) DDPG.

Sources: [exercises/solutions/ex11/readme.md:1-8](), [exercises/templates/ex11/readme.md:1-8]()

---

# Page: Exercise 12/13: DDPG and PPO

# Exercise 12/13: DDPG and PPO

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [exercises/README.md](exercises/README.md)
- [exercises/solutions/ex11/PolicyGradients.ipynb](exercises/solutions/ex11/PolicyGradients.ipynb)
- [exercises/solutions/ex12/DDPG_and_PPO.ipynb](exercises/solutions/ex12/DDPG_and_PPO.ipynb)
- [exercises/solutions/ex12/readme.md](exercises/solutions/ex12/readme.md)
- [exercises/solutions/ex12/rocket_env.py](exercises/solutions/ex12/rocket_env.py)
- [exercises/templates/ex01/02_jupyter.ipynb](exercises/templates/ex01/02_jupyter.ipynb)
- [exercises/templates/ex11/PolicyGradients.ipynb](exercises/templates/ex11/PolicyGradients.ipynb)
- [exercises/templates/ex12/DDPG_and_PPO.ipynb](exercises/templates/ex12/DDPG_and_PPO.ipynb)
- [exercises/templates/ex12/readme.md](exercises/templates/ex12/readme.md)
- [exercises/templates/ex12/rocket_env.py](exercises/templates/ex12/rocket_env.py)

</details>



## Purpose and Scope

This exercise covers the implementation and evaluation of two deep RL algorithms for continuous control: Deep Deterministic Policy Gradient (DDPG) and Proximal Policy Optimization (PPO). Both are implemented from scratch using PyTorch and benchmarked on Goddard's rocket problem, a classical continuous-control task. A comparison against `stable-baselines3` reference implementations is included.

This exercise builds directly on the actor-critic framework introduced in Exercise 11 (see [3.11](#3.11)), extending it to off-policy deep RL (DDPG) and a clipped on-policy variant (PPO).

**Key files:**

| File | Role |
|------|------|
| `exercises/templates/ex12/DDPG_and_PPO.ipynb` | Student template with stubs |
| `exercises/solutions/ex12/DDPG_and_PPO.ipynb` | Complete reference solution |
| `exercises/templates/ex12/rocket_env.py` | Custom Gymnasium environment |
| `exercises/solutions/ex12/rocket_env.py` | Same environment (identical copy) |

Sources: `exercises/solutions/ex12/readme.md`, `exercises/templates/ex12/readme.md`

---

## The Goddard Rocket Environment

The environment models Goddard's problem: find the optimal thrust profile for a vertically ascending rocket to maximize altitude given limited fuel, aerodynamic drag, and gravity. It is implemented as `GoddardEnv` in `rocket_env.py`, a subclass of `gym.Env`.

### State, Action, and Reward

| Component | Space | Description |
|-----------|-------|-------------|
| Observation | `Box(3,)` normalized to `[0, 1]` | Velocity, height, mass |
| Action | `Box(1,)` in `[0.0, 1.0]` | Throttle ratio (0 = off, 1 = max thrust) |

| Condition | Reward |
|-----------|--------|
| Mid-episode step | `0.0` |
| Natural termination (fuel spent, descending) | `h_max - H0` (normalized maximum altitude reached) |
| Timeout (`number_of_steps >= TIMEOUT=300`) | `-1` |

The episode terminates when `is_tank_empty` and velocity turns negative. Observations are normalized inside `_observation(normalize=True)`.

### Class Hierarchy

**Diagram: `GoddardEnv` class hierarchy**

```mermaid
classDiagram
    class Rocket {
        +V0 H0 M0 M1: float
        +THRUST_MAX GAMMA DT: float
        +drag(v, h)*
        +g(h)*
    }
    class Default {
        +DT = 0.001
        +HC MC VC: constants
        +drag(v, h) "exponential"
        +g(h) "inverse square"
    }
    class SaturnV {
        +DT = 0.5
        +G = 9.81
        +M0 = 2.97e6 kg
        +THRUST_MAX = 35.1e6 N
        +drag(v, h) "quadratic"
        +g(h) "constant"
    }
    class GoddardEnv {
        +TIMEOUT = 300
        +action_space: Box
        +observation_space: Box
        +step(action)
        +reset(seed)
        +_observation(normalize)
        +maximum_altitude()
        +render(mode)
        +close()
    }
    class GoddardDefaultEnv {
        +rocket = Default()
    }
    class GoddardSaturnEnv {
        +rocket = SaturnV()
    }
    Rocket <|-- Default
    Rocket <|-- SaturnV
    GoddardEnv o-- Rocket
    GoddardEnv <|-- GoddardDefaultEnv
    GoddardEnv <|-- GoddardSaturnEnv
```

Sources: [exercises/templates/ex12/rocket_env.py:8-330]()

### Physics Simulation

`GoddardEnv.step` integrates equations of motion using Forward Euler at timestep `DT`. Per step:

1. Compute thrust from action (`THRUST_MAX * a`).
2. Compute drag from `Rocket.drag(v, h)` and gravity from `Rocket.g(h)`.
3. Update velocity, height, and mass via Euler integration.
4. Update `_h_max = max(_h_max, h_new)`.
5. Return normalized observation, reward, and termination flags.

The `Default` rocket models the dimensionless SA-2 missile with exponential drag decay (`exp(-HC*(h-H0)/H0)`) and inverse-square gravity. The `SaturnV` rocket uses real-world Saturn V first-stage parameters with constant gravity.

Sources: [exercises/templates/ex12/rocket_env.py:140-204]()

---

## Part 1: DDPG

DDPG (arXiv:1509.02971, 2015) is an off-policy, model-free algorithm for continuous action spaces. It maintains four neural networks and an experience replay buffer.

### Algorithm Overview

| Network | Role |
|---------|------|
| `Actor` (online) | Deterministic policy: `state → action` |
| `Critic` (online) | Q-function: `(state, action) → scalar` |
| `actor_target` | Slow-moving copy of `Actor`, used for target computation |
| `critic_target` | Slow-moving copy of `Critic`, used for target computation |
| `ReplayBuffer` | Circular buffer of past transitions |

**Diagram: DDPG component relationships**

```mermaid
graph TD
    env["GoddardEnv"]
    actor["Actor\nonline policy"]
    critic["Critic\nonline Q-function"]
    actor_targ["actor_target\nslow copy"]
    critic_targ["critic_target\nslow copy"]
    replay["ReplayBuffer\nstate_buf action_buf\nreward_buf next_state_buf\nterminated_buf truncated_buf"]

    env -->|"state"| actor
    actor -->|"action + Gaussian noise"| env
    env -->|"push(s,a,r,s',done)"| replay
    replay -->|"fetch(batch_size)"| critic
    replay -->|"fetch(batch_size)"| actor
    actor -->|"forward(s)"| critic
    actor_targ -->|"forward(s')"| critic_targ
    critic_targ -->|"target Q value"| critic
    critic -->|"polyak avg tau=0.005"| critic_targ
    actor -->|"polyak avg tau=0.005"| actor_targ
```

Sources: [exercises/solutions/ex12/DDPG_and_PPO.ipynb:287-574]()

### Network Components

#### `mlp` helper

`mlp(sizes, activation, output_activation=nn.Identity)` builds an `nn.Sequential` of `nn.Linear` layers, applying `activation` to all hidden layers and `output_activation` to the final layer.

Sources: [exercises/solutions/ex12/DDPG_and_PPO.ipynb:193-208]()

#### `Actor`

```
Actor(obs_dim, act_dim, hidden_sizes, activation=nn.ReLU, act_limit=1)
```

Internally constructs `mlp([obs_dim] + hidden_sizes + [act_dim], activation, nn.Sigmoid)`. The `nn.Sigmoid` output bounds actions to `(0, 1)`, matching `GoddardEnv`'s action space.

| Method | Purpose |
|--------|---------|
| `forward(state)` | Returns `act_limit * mu(state)` — tracked by autograd, used in `actor_loss` |
| `act(state)` | Returns numpy array under `torch.no_grad()` — used for environment interaction |

#### `Critic`

```
Critic(obs_dim, act_dim, hidden_sizes, activation=nn.ReLU)
```

Builds `mlp([obs_dim + act_dim] + hidden_sizes + [1], activation)`. `forward(state, action)` concatenates state and action via `torch.cat([state, action], dim=-1)` before passing through the MLP.

#### `ReplayBuffer`

```
ReplayBuffer(obs_dim, action_dim, buffer_size)
```

Pre-allocates six numpy arrays: `state_buf`, `next_state_buf`, `action_buf`, `reward_buf`, `terminated_buf`, `truncated_buf`.

| Method | Behavior |
|--------|---------|
| `push(state, action, reward, next_state, terminated, truncated)` | Writes at `ptr`, then `ptr = (ptr + 1) % max_size` (circular overwrite) |
| `fetch(batch_size=32)` | Samples random indices, returns dict of `torch.float32` tensors |

Sources: [exercises/solutions/ex12/DDPG_and_PPO.ipynb:325-366]()

### `DDPG_agent`

`DDPG_agent` orchestrates the four networks, optimizers, and replay buffer.

**Diagram: `DDPG_agent` method data flow**

```mermaid
flowchart LR
    subgraph "DDPG_agent.__init__"
        direction TB
        I1["Actor(obs_dim, act_dim, ...)"]
        I2["Critic(obs_dim, act_dim, ...)"]
        I3["ReplayBuffer(obs_dim, act_dim, buffer_size)"]
        I4["deepcopy(actor) → actor_target"]
        I5["deepcopy(critic) → critic_target"]
        I6["Adam(actor.parameters(), actor_lr)"]
        I7["Adam(critic.parameters(), critic_lr)"]
    end

    subgraph "DDPG_agent.learn"
        direction TB
        L1["replay_buffer.fetch(batch_size)"]
        L2["critic_loss(data)"]
        L3["loss.backward()"]
        L4["critic_optimizer.step()"]
        L5["freeze critic params"]
        L6["actor_loss(data)"]
        L7["loss.backward()"]
        L8["actor_optimizer.step()"]
        L9["unfreeze critic params"]
        L10["polyak update targets"]
    end

    subgraph "DDPG_agent.policy"
        direction TB
        P1["actor.act(state)"]
        P2["add noise_scale*randn"]
        P3["clip to action_space bounds"]
    end

    L1 --> L2 --> L3 --> L4 --> L5 --> L6 --> L7 --> L8 --> L9 --> L10
    P1 --> P2 --> P3
```

Sources: [exercises/solutions/ex12/DDPG_and_PPO.ipynb:402-574]()

#### Constructor Parameters

| Parameter | Description |
|-----------|-------------|
| `env` | `GoddardEnv` instance; used to read `observation_space` and `action_space` dimensions |
| `actor_hidden_size` | Width of each hidden layer in `Actor` |
| `actor_number_layers` | Number of hidden layers in `Actor` |
| `critic_hidden_size` | Width of each hidden layer in `Critic` |
| `critic_number_layers` | Number of hidden layers in `Critic` |
| `buffer_size` | Capacity of `ReplayBuffer` |
| `actor_lr` | Adam learning rate for actor |
| `critic_lr` | Adam learning rate for critic |
| `gamma` | Discount factor |
| `batch_size` | Number of transitions per `learn()` update |
| `learning_starts` | Steps before learning begins |
| `tau` | Polyak averaging coefficient for target network updates |

#### `critic_loss(data)`

Minimizes the Bellman MSE error. Target values are computed with `torch.no_grad()` using target networks:

```
q_target = critic_target(s', actor_target(s'))
backup   = r + gamma * (1 - terminated) * q_target
q_loss   = mean((critic(s, a) - backup)^2)
```

Calls `critic_optimizer.zero_grad()` internally before returning the loss.

#### `actor_loss(data)`

Maximizes expected Q-value, recast as minimization by negation:

```
loss = -mean(critic(s, actor(s)))
```

The critic is frozen (`requires_grad = False`) during this step to avoid spurious gradients.

#### `learn(number_updates_per_step=1)`

For each update iteration:

1. `replay_buffer.fetch(batch_size)` — sample a batch.
2. `critic_loss(data).backward()` → `critic_optimizer.step()`.
3. Freeze critic parameters (`requires_grad = False`).
4. `actor_loss(data).backward()` → `actor_optimizer.step()`.
5. Unfreeze critic parameters.
6. Polyak update both targets in-place:

```
p_targ ← (1 - tau) * p_targ  +  tau * p
```

Using in-place operations `mul_` and `add_` on `p_targ.data`.

#### `policy(state, deterministic=False, noise_scale=0.1)`

Calls `actor.act(state)`. If `deterministic=False`, adds `noise_scale * np.random.randn(1)` before clipping to `[action_space_low, action_space_high]`. During testing, `deterministic=True` is passed.

Sources: [exercises/solutions/ex12/DDPG_and_PPO.ipynb:499-574]()

### Training Loop

The training loop runs for `total_timesteps` steps and tests two update schedules side-by-side:

| Mode key | Update trigger |
|----------|---------------|
| `'episode'` | `learn(episode_step_count)` called at each episode end |
| `'step_wise'` | `learn(1)` called after every environment step |

Both modes wait until `j > learning_starts` (default 500) before any gradient updates, ensuring at least one complete episode exists in the buffer.

**Diagram: DDPG training loop**

```mermaid
flowchart TD
    INIT["env = Monitor(GoddardEnv())\nstate, info = env.reset()"]
    STEP["action = myDDPG_agent.policy(state)"]
    ENV["next_state, reward, terminated, truncated = env.step(action)"]
    PUSH["replay_buffer.push(state, action, reward, next_state, ...)"]
    CHK_SW{"train_freq == step_wise\nAND j > learning_starts"}
    LEARN_SW["myDDPG_agent.learn(1)"]
    CHK_DONE{"terminated or truncated?"}
    CHK_EP{"train_freq == episode\nAND j > learning_starts"}
    LEARN_EP["myDDPG_agent.learn(episode_steps)"]
    RESET["env.reset()"]

    INIT --> STEP
    STEP --> ENV --> PUSH --> CHK_SW
    CHK_SW -->|"yes"| LEARN_SW --> CHK_DONE
    CHK_SW -->|"no"| CHK_DONE
    CHK_DONE -->|"yes"| CHK_EP
    CHK_EP -->|"yes"| LEARN_EP --> RESET --> STEP
    CHK_EP -->|"no"| RESET
    CHK_DONE -->|"no"| STEP
```

Sources: [exercises/solutions/ex12/DDPG_and_PPO.ipynb:634-688]()

### Default Hyperparameters

| Parameter | Value |
|-----------|-------|
| `actor_hidden_size` | 8 |
| `actor_number_layers` | 1 |
| `critic_hidden_size` | 8 |
| `critic_number_layers` | 1 |
| `buffer_size` | 1,000,000 |
| `actor_lr` | 1e-4 |
| `critic_lr` | 1e-4 |
| `gamma` | 0.999 |
| `batch_size` | 256 |
| `learning_starts` | 500 |
| `tau` | 0.005 |
| `total_timesteps` | 20,000 |
| `repeats` | 4 (runs per update mode) |

### Performance Benchmarks

The solution defines three reference baselines as constants for plotting:

| Constant | Value | Description |
|----------|-------|-------------|
| `OPTIMAL_CONTROL` | 0.01221 | Analytically derived optimal thrust profile |
| `RANDOM_BEST` | 0.01148 | Best single episode with random actions |
| `RANDOM_AVG` | 0.00995 | Average reward with random actions |

Sources: [exercises/solutions/ex12/DDPG_and_PPO.ipynb:91-93]()

---

## Part 2: PPO

The second part of the exercise implements Proximal Policy Optimization. PPO is an on-policy algorithm that uses a clipped surrogate objective to constrain the size of policy updates, improving stability.

The implementation uses two dedicated structures not shared with DDPG:

| Class | Role |
|-------|------|
| `StochActor` | Stochastic actor network; outputs a probability distribution over actions |
| `RolloutBuffer` | On-policy buffer; stores a fixed-length trajectory before each update |

Unlike `ReplayBuffer` (used by DDPG, which samples random transitions from a large history), `RolloutBuffer` stores a single rollout and is cleared after each update, consistent with on-policy learning.

The exercise also benchmarks the hand-written PPO against `stable_baselines3.PPO` on the same `GoddardEnv`.

Sources: `exercises/solutions/ex12/DDPG_and_PPO.ipynb`, `exercises/solutions/ex12/readme.md`

---

## Part 3: Stable Baselines 3 Reference

Both algorithms are compared against `stable-baselines3` reference implementations. The following components are imported from that library:

```python
from stable_baselines3 import PPO, DDPG
from stable_baselines3.common.callbacks import BaseCallback
from stable_baselines3.common.monitor import Monitor
from stable_baselines3.common.noise import NormalActionNoise
```

The `Monitor` wrapper wraps `GoddardEnv` throughout the exercise:

```python
env = Monitor(GoddardEnv(render_mode=None))
```

`Monitor` records episode rewards and lengths, exposed via `env.get_episode_rewards()` and `env.get_episode_lengths()`, which `plot_reward_trends` uses to visualize training progress.

`NormalActionNoise` is the `stable-baselines3` mechanism for adding Gaussian exploration noise to DDPG; the hand-written `DDPG_agent.policy` replicates this behavior manually.

Sources: [exercises/solutions/ex12/DDPG_and_PPO.ipynb:78-93]()

---

## File Structure

```
exercises/
├── templates/ex12/
│   ├── DDPG_and_PPO.ipynb   # Student template (NotImplementedError stubs)
│   ├── rocket_env.py         # GoddardEnv, Default, SaturnV, Rocket
│   ├── readme.md             # Task overview
│   └── rocket_spacex.jpg     # Image asset used in notebook
└── solutions/ex12/
    ├── DDPG_and_PPO.ipynb   # Completed reference solution
    ├── rocket_env.py         # GoddardEnv (identical to template)
    └── readme.md             # Task overview
```

Sources: `exercises/templates/ex12/readme.md`, `exercises/solutions/ex12/readme.md`

---

# Page: Infrastructure and Development

# Infrastructure and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/buildPDFs.yml](.github/workflows/buildPDFs.yml)
- [.gitignore](.gitignore)
- [lecture/README.md](lecture/README.md)
- [lecture/build.py](lecture/build.py)
- [requirements.txt](requirements.txt)

</details>



This page covers the operational tooling that supports the repository: the Python dependency specification, the LaTeX build script, the GitHub Actions CI/CD pipeline, and the `.gitignore` configuration. It serves as an entry point to the two subsystems described in detail on child pages.

- For the full breakdown of each Python package and its role in the exercises, see [Python Dependencies](#4.1).
- For the full GitHub Actions workflow, artifact upload, and GitHub Pages deployment process, see [CI/CD Pipeline and Deployment](#4.2).
- For the lecture slide content and LaTeX source structure, see [Lecture Materials](#2).

---

## Repository Tooling Overview

The repository has three distinct support layers:

| Layer | Artifact / File | Purpose |
|---|---|---|
| Dependency management | `requirements.txt` | Pin all Python library versions |
| Build automation | `lecture/build.py` | Compile LaTeX slides to PDF |
| CI/CD | `.github/workflows/buildPDFs.yml` | Automate build and publish on push |
| Version control | `.gitignore` | Exclude generated files from Git |

**Repository tooling flow diagram:**

```mermaid
flowchart TD
    dev["Developer pushes .tex changes"]
    gha["GitHub Actions: buildPDFs.yml"]
    build["lecture/build.py"]
    tex["pdflatex (TeXLive full)"]
    pdf["lecture/built/lecture.pdf"]
    pages["GitHub Pages"]
    reqs["requirements.txt"]
    nb["Jupyter Notebooks (exercises)"]

    dev -->|"triggers"| gha
    gha -->|"runs"| build
    build -->|"calls"| tex
    tex -->|"outputs"| pdf
    pdf -->|"uploaded via upload-pages-artifact"| pages
    reqs -->|"installed by learner"| nb
```

Sources: [.github/workflows/buildPDFs.yml:1-52](), [lecture/build.py:1-40](), [requirements.txt:1-14]()

---

## Python Dependencies

All Python packages are pinned in `requirements.txt` with exact version numbers. This guarantees that exercises run identically across different machines.

```
numpy==2.1.0
matplotlib==3.10.1
scipy==1.15.2
pandas==2.2.3
openpyxl==3.1.5
seaborn==0.13.2
tqdm==4.67.1
jupyter==1.1.1
gymnasium==1.1.1
pygame==2.6.1
scikit-learn==1.6.1
torch==2.6.0
stable-baselines3 == 2.6.0
Box2D==2.3.10
```

**Package role diagram:**

```mermaid
flowchart LR
    reqs["requirements.txt"]

    subgraph RL_Environments["RL Environments"]
        gymnasium["gymnasium==1.1.1"]
        Box2D["Box2D==2.3.10"]
        pygame["pygame==2.6.1"]
    end

    subgraph Deep_RL["Deep RL / Reference"]
        torch["torch==2.6.0"]
        sb3["stable-baselines3==2.6.0"]
    end

    subgraph Supervised_Learning["Supervised Learning"]
        sklearn["scikit-learn==1.6.1"]
        pandas["pandas==2.2.3"]
        openpyxl["openpyxl==3.1.5"]
    end

    subgraph Numerical["Numerical / Visualisation"]
        numpy["numpy==2.1.0"]
        matplotlib["matplotlib==3.10.1"]
        scipy["scipy==1.15.2"]
        seaborn["seaborn==0.13.2"]
        tqdm["tqdm==4.67.1"]
    end

    subgraph Notebook["Notebook Runtime"]
        jupyter["jupyter==1.1.1"]
    end

    reqs --> RL_Environments
    reqs --> Deep_RL
    reqs --> Supervised_Learning
    reqs --> Numerical
    reqs --> Notebook
```

Sources: [requirements.txt:1-14]()

Notable dependency relationships:
- `stable-baselines3` depends on both `torch` and `gymnasium` at matching versions.
- `Box2D` and `pygame` are required by `gymnasium` environments that use physics rendering (e.g., `LunarLander-v3`).
- `openpyxl` is a backend for `pandas` Excel I/O, used in the electric motor dataset exercise.

For the per-package narrative, see [Python Dependencies](#4.1).

---

## LaTeX Build Script

`lecture/build.py` automates the PDF compilation steps that would otherwise require manual intervention.

**Steps performed by `build.py`:**

```mermaid
flowchart TD
    start["Start: cd lecture/"]
    mkdir["os.makedirs('built', exist_ok=True)"]
    patch1["fileinput: comment out includeonly lines in main.tex"]
    patch2["fileinput: add 'handout' option to beamer documentclass"]
    pass1["call pdflatex -interaction=nonstopmode main.tex (pass 1)"]
    pass2["call pdflatex -interaction=nonstopmode main.tex (pass 2)"]
    clean["clear_tex_binaries(): remove main.* except .tex and .pdf"]
    move["os.replace('main.pdf', 'built/lecture.pdf')"]

    start --> mkdir --> patch1 --> patch2 --> pass1 --> pass2 --> clean --> move
```

Sources: [lecture/build.py:1-40]()

Key implementation details:

| Function / Line | Action |
|---|---|
| `clear_tex_binaries()` [lecture/build.py:10-15]() | Removes all `main.*` files except `.tex` and `.pdf` |
| `fileinput.input('main.tex', inplace=True)` [lecture/build.py:20-32]() | Patches `main.tex` in-place: comments out `includeonly`, injects `handout` into the `beamer` document class |
| Two `call(call_pdflatex_l)` calls [lecture/build.py:34-35]() | Runs `pdflatex` twice to resolve cross-references |
| `os.replace(...)` [lecture/build.py:40]() | Moves `main.pdf` to `lecture/built/lecture.pdf` |

The `handout` injection [lecture/build.py:27-28]() strips animation overlays from the Beamer slides, producing a clean printable PDF.

---

## CI/CD Pipeline

The workflow file `.github/workflows/buildPDFs.yml` defines two sequential jobs.

**Job dependency diagram:**

```mermaid
flowchart TD
    trigger["on: push paths '**.tex' OR workflow_dispatch"]
    
    subgraph build_latex["Job: build_latex (ubuntu-latest)"]
        checkout["actions/checkout@v4"]
        submod["git submodule init && git submodule update"]
        copy_cls["cp ../course_template/lectureClass.cls ./"]
        texlive["xu-cheng/texlive-action@v2 (scheme: full)"]
        run_build["python3 build.py"]
        upload["actions/upload-pages-artifact@v3 path: lecture/built/"]
    end

    subgraph deploy["Job: deploy (ubuntu-latest, needs: build_latex)"]
        perm["permissions: pages write, id-token write"]
        deploy_step["actions/deploy-pages@v4"]
    end

    trigger --> build_latex
    checkout --> submod --> copy_cls --> texlive --> run_build --> upload
    build_latex --> deploy
    deploy_step
```

Sources: [.github/workflows/buildPDFs.yml:1-52]()

**Trigger conditions:**

| Trigger | Condition |
|---|---|
| `push` | Any `.tex` file anywhere in the repository (`**.tex`) |
| `workflow_dispatch` | Manual trigger from the GitHub Actions UI |

**Job summary:**

| Job | Runner | Key steps |
|---|---|---|
| `build_latex` | `ubuntu-latest` | Checkout → submodule init → copy `lectureClass.cls` → compile with full TeXLive → upload artifact |
| `deploy` | `ubuntu-latest` | Consume artifact → deploy to `github-pages` environment |

The `lectureClass.cls` file lives in the `course_template` submodule and must be copied into `lecture/` before `build.py` runs [.github/workflows/buildPDFs.yml:22-25]().

For a full narrative of these steps, see [CI/CD Pipeline and Deployment](#4.2).

---

## Version Control Configuration

`.gitignore` is organized into three groups of exclusion patterns.

**Python / notebook exclusions:**

| Pattern | What it excludes |
|---|---|
| `*.pyc` | Python bytecode files |
| `.idea/` | PyCharm project metadata |
| `.ipynb_checkpoints/` | Jupyter autosave checkpoints |
| `**/__pycache__/` | Python package cache directories |

**LaTeX auxiliary exclusions:**

Common intermediate files produced during `pdflatex` compilation — `.aux`, `.log`, `.toc`, `.nav`, `.snm`, `.synctex.gz`, `.bbl`, `.blg`, `.out`, `.fls`, `.fdb_latexmk`, and others — are excluded to keep the repository clean.

A notable pair of rules manages PDF files for the lecture directory [.gitignore:24-25]():

```
lecture/*.pdf
!lecture/built/*.pdf
```

This excludes all PDFs inside `lecture/` but re-includes anything under `lecture/built/`, which is where `build.py` writes the final `lecture.pdf`. This means the built artifact can be committed and served via GitHub Pages without tracking intermediate PDFs.

**Other exclusions:**

| Pattern | What it excludes |
|---|---|
| `**/fig/**/*-eps-converted-to.pdf` | Auto-converted EPS figure PDFs |
| `*.db` | Miscellaneous database files |
| `!.gitkeep` | Keeps empty placeholder files tracked |

Sources: [.gitignore:1-42]()

---

# Page: Python Dependencies

# Python Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This page documents the pinned Python library requirements for the course repository, including the role each package plays, the exercises that depend on each package, and the inter-library dependency relationships. The full dependency list is declared in [requirements.txt:1-14]().

For instructions on how to install these dependencies and launch the exercise notebooks, see [Getting Started](#1.2). For descriptions of the exercises that consume these libraries, see [Exercises](#3).

---

## Package Inventory

All dependencies are pinned to exact versions to ensure reproducibility across student environments.

| Package | Pinned Version | Category |
|---|---|---|
| `numpy` | 2.1.0 | Numerical core |
| `scipy` | 1.15.2 | Scientific computing |
| `pandas` | 2.2.3 | Tabular data |
| `openpyxl` | 3.1.5 | Excel I/O backend for pandas |
| `matplotlib` | 3.10.1 | Plotting |
| `seaborn` | 0.13.2 | Statistical visualization |
| `tqdm` | 4.67.1 | Progress bars |
| `jupyter` | 1.1.1 | Notebook interface |
| `gymnasium` | 1.1.1 | RL environment API |
| `pygame` | 2.6.1 | Environment rendering |
| `Box2D` | 2.3.10 | Physics simulation |
| `scikit-learn` | 1.6.1 | ML utilities and feature transforms |
| `torch` | 2.6.0 | Neural network backend |
| `stable-baselines3` | 2.6.0 | Reference RL implementations |

Sources: [requirements.txt:1-14]()

---

## Package Roles

### Numerical and Scientific Computing

- **`numpy`** — The foundational array library. Every exercise uses NumPy for state representation, Q-table storage, reward accumulation, and matrix operations such as the Bellman matrix inversion in Exercises 02 and 03.
- **`scipy`** — Provides `scipy.linalg` for linear system solutions and statistical utilities. Used in Exercise 01 as part of the scientific computing overview and in Exercises 02–03 for policy evaluation.
- **`pandas`** — Tabular data manipulation used in Exercise 08 for loading and exploring the electric motor dataset. Reads `.csv` and `.xlsx` sources.
- **`openpyxl`** — Required by `pandas` as the backend engine for reading `.xlsx` files ([requirements.txt:5]()). Not imported directly in notebooks.

### Visualization

- **`matplotlib`** — Primary plotting library. Used across all exercises for rendering learning curves, value functions, and policy maps.
- **`seaborn`** — Statistical visualization layer on top of `matplotlib`. Used in Exercise 08 for correlation heatmaps and distribution plots of the electric drive dataset.

### Development Utilities

- **`tqdm`** — Wraps training loops with progress bars, primarily in the deep RL exercises (12/13) where episode counts are large.
- **`jupyter`** — Installs the full Jupyter stack (`notebook`, `nbconvert`, `ipykernel`) to run `.ipynb` files in the `exercises/` directory.

### RL Environment Stack

- **`gymnasium`** — Provides the standard `Env` interface (`reset`, `step`, `render`) used by all RL exercises from Exercise 04 onward. Environments used include `Pendulum-v1`, `MountainCar-v0`, and `LunarLander-v3`.
- **`pygame`** — Handles pixel rendering when `gymnasium` environments call `render(mode="human")`. Also a dependency of `Box2D`-backed environments.
- **`Box2D`** — Physics engine backing gymnasium environments such as `LunarLander-v2/v3`. Required for the physics simulation underpinning the lander body dynamics.

### Machine Learning and Deep RL

- **`scikit-learn`** — Provides `RBFSampler` for state featurization in Exercises 09–11, `LinearRegression` and cross-validation utilities in Exercise 08, and preprocessing pipelines.
- **`torch`** — PyTorch serves as the neural network backend for Exercises 10–13. Used directly for `nn.Module` subclasses (policy networks, actor-critic architectures) and via `stable-baselines3`.
- **`stable-baselines3`** — Provides reference implementations of `PPO` and `DDPG` for comparison in Exercise 12/13. Internally depends on `torch`, `gymnasium`, and `numpy`.

Sources: [requirements.txt:1-14]()

---

## Inter-Library Dependency Relationships

The diagram below captures which packages depend on others within the declared set.

**Diagram: Inter-package dependency graph**

```mermaid
graph TD
    stablebaselines3["stable-baselines3==2.6.0"]
    torch["torch==2.6.0"]
    gymnasium["gymnasium==1.1.1"]
    numpy["numpy==2.1.0"]
    scipy["scipy==1.15.2"]
    pandas["pandas==2.2.3"]
    openpyxl["openpyxl==3.1.5"]
    matplotlib["matplotlib==3.10.1"]
    seaborn["seaborn==0.13.2"]
    sklearn["scikit-learn==1.6.1"]
    Box2D["Box2D==2.3.10"]
    pygame["pygame==2.6.1"]
    tqdm["tqdm==4.67.1"]
    jupyter["jupyter==1.1.1"]

    stablebaselines3 --> torch
    stablebaselines3 --> gymnasium
    stablebaselines3 --> numpy

    gymnasium --> pygame
    gymnasium --> Box2D

    seaborn --> matplotlib
    seaborn --> pandas

    sklearn --> numpy
    sklearn --> scipy

    pandas --> numpy
    pandas --> openpyxl

    scipy --> numpy
    matplotlib --> numpy
```

Sources: [requirements.txt:1-14]()

---

## Package-to-Exercise Mapping

The diagram below maps each package to the exercises and key code constructs that depend on it.

**Diagram: Packages mapped to exercises and code constructs**

```mermaid
graph LR
    numpy["numpy"]
    scipy["scipy"]
    pandas["pandas"]
    matplotlib["matplotlib"]
    seaborn["seaborn"]
    gymnasium["gymnasium"]
    sklearn["scikit-learn"]
    torch["torch"]
    sb3["stable-baselines3"]
    Box2D["Box2D"]
    pygame["pygame"]
    tqdm["tqdm"]

    numpy --> ex01["Exercise 01: Python for Scientific Computing"]
    numpy --> ex02["Exercise 02-03: MDP/DP Bellman matrices"]
    numpy --> ex04["Exercise 04: RaceTrackEnv Q-table"]
    numpy --> ex05["Exercise 05: Sarsa Q-table"]
    numpy --> ex06["Exercise 06: n-step Sarsa / Q-sigma"]

    scipy --> ex01
    scipy --> ex02["Exercise 02-03: linalg.solve policy eval"]

    pandas --> ex08["Exercise 08: electric motor dataset"]
    seaborn --> ex08

    matplotlib --> ex04
    matplotlib --> ex09["Exercise 09-10: MountainCar learning curves"]

    gymnasium --> ex04
    gymnasium --> ex05
    gymnasium --> ex06["Exercise 06: Pendulum-v1"]
    gymnasium --> ex07["Exercise 07: InvertedPendulum"]
    gymnasium --> ex09["Exercise 09: MountainCar-v0"]
    gymnasium --> ex10["Exercise 10: MountainCar-v0 ANN control"]
    gymnasium --> ex11["Exercise 11: LunarLander-v3"]
    gymnasium --> ex12["Exercise 12-13: GoddardEnv"]

    Box2D --> ex11
    pygame --> ex11
    pygame --> ex12

    sklearn --> ex08["Exercise 08: LinearRegression, cross_val_score"]
    sklearn --> ex09["Exercise 09: RBFSampler featurizer"]
    sklearn --> ex11["Exercise 11: RBFSampler featurizer"]

    torch --> ex08["Exercise 08: nn.Module regression"]
    torch --> ex10["Exercise 10: ANN action-value net"]
    torch --> ex11["Exercise 11: PolicyNetwork, ActorCritic"]
    torch --> ex12["Exercise 12-13: DDPG_agent, StochActor"]

    sb3 --> ex12["Exercise 12-13: PPO, DDPG reference"]
    tqdm --> ex12
```

Sources: [requirements.txt:1-14]()

---

## Notes on Specific Packages

### `openpyxl` as an Indirect Dependency

`openpyxl` ([requirements.txt:5]()) is the only package that is not imported directly by any notebook. It is declared explicitly to pin the version used by `pandas.read_excel()`, which would otherwise install whatever version `pip` resolves at install time.

### `stable-baselines3` and `torch` Version Coupling

`stable-baselines3==2.6.0` requires a compatible version of `torch`. Both are pinned together in [requirements.txt:12-13]() to prevent version mismatches during installation. If `torch` is upgraded independently, `stable-baselines3` may silently behave incorrectly or fail on import.

### `gymnasium` vs Legacy `gym`

The repository uses `gymnasium` (the maintained Farama Foundation fork), not the original OpenAI `gym`. Exercise notebooks import from `gymnasium`, and the `GoddardEnv` custom environment in Exercise 12/13 subclasses `gymnasium.Env` directly. See [Exercise 12/13: DDPG and PPO](#3.12) for details.

Sources: [requirements.txt:9-13]()

---

# Page: CI/CD Pipeline and Deployment

# CI/CD Pipeline and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/buildPDFs.yml](.github/workflows/buildPDFs.yml)
- [lecture/README.md](lecture/README.md)
- [lecture/build.py](lecture/build.py)

</details>



## Purpose and Scope

This page documents the GitHub Actions CI/CD workflow that automatically compiles the lecture slides from LaTeX source and publishes the resulting PDF to GitHub Pages. It covers trigger conditions, job structure, step-by-step execution, artifact handling, and Pages deployment.

For details on the LaTeX build script (`build.py`) itself — including how it patches `main.tex`, runs `pdflatex`, and cleans auxiliary files — see [Lecture Slide Build System](#2.1). For background on the lecture slide sources and directory layout, see [Lecture Materials](#2).

---

## Workflow Overview

The pipeline is defined in a single workflow file:

[.github/workflows/buildPDFs.yml:1-53]()

It contains two sequential jobs: `build_latex` and `deploy`.

**Workflow: `Build LaTeX PDFs`**

```mermaid
flowchart TD
    T1["push to any **.tex file"]
    T2["workflow_dispatch (manual)"]
    J1["job: build_latex\n(ubuntu-latest)"]
    J2["job: deploy\n(ubuntu-latest)"]

    T1 --> J1
    T2 --> J1
    J1 -->|"needs: build_latex"| J2
```

Sources: [.github/workflows/buildPDFs.yml:1-53]()

---

## Trigger Conditions

| Trigger | Description |
|---|---|
| `push` with path filter `**.tex` | Fires on any commit that modifies a `.tex` file anywhere in the repository |
| `workflow_dispatch` | Allows manual execution from the GitHub Actions UI |

The path filter `**.tex` uses a double-glob pattern, matching `.tex` files in any subdirectory depth.

Sources: [.github/workflows/buildPDFs.yml:1-6]()

---

## Job: `build_latex`

Runs on `ubuntu-latest`. Produces the compiled `lecture.pdf` and uploads it as a Pages artifact.

### Steps

| Step | Action / Command | Purpose |
|---|---|---|
| Set up Git repository | `actions/checkout@v4` | Full checkout of repo |
| Initialize and update submodules | `git submodule init && git submodule update` | Fetches `course_template` submodule containing `lectureClass.cls` |
| Compile LaTeX document | `xu-cheng/texlive-action@v2` (full scheme) | Provides a complete TeX Live environment |
| — | `cp ../course_template/lectureClass.cls ./` | Copies document class from submodule into `lecture/` |
| — | `python3 build.py` | Patches, compiles, and outputs `lecture/built/lecture.pdf` |
| Upload PDF file | `actions/upload-pages-artifact@v3` | Packages `lecture/built/` as the `github-pages` artifact |

The artifact is named `github-pages` and its path is `lecture/built/`, which contains `lecture.pdf` after a successful build.

Sources: [.github/workflows/buildPDFs.yml:9-32]()

### `build.py` Integration

The CI invokes `lecture/build.py` after copying `lectureClass.cls` into position. The script:

1. Creates `lecture/built/` if it does not exist
2. Patches `main.tex`: comments out `\includeonly` and injects the `handout` option into the `\documentclass[...]{beamer}` declaration
3. Runs `pdflatex` twice (for cross-references)
4. Removes all `main.*` auxiliary files (`.aux`, `.log`, `.synctex.gz`, etc.)
5. Moves `main.pdf` → `lecture/built/lecture.pdf`

Sources: [lecture/build.py:1-41]()

---

## Job: `deploy`

Depends on `build_latex` completing successfully (`needs: build_latex`). Publishes the uploaded artifact to GitHub Pages.

### Permissions

```yaml
permissions:
  pages: write
  id-token: write
```

- `pages: write` — required to push content to GitHub Pages
- `id-token: write` — required for OIDC-based verification that the deployment originates from an authorized workflow

### Steps

| Step | Action | Purpose |
|---|---|---|
| Deploy to GitHub Pages | `actions/deploy-pages@v4` | Fetches the `github-pages` artifact and publishes it |

The deployment URL is captured via `steps.deployment.outputs.page_url` and set as the environment URL for the `github-pages` environment.

Sources: [.github/workflows/buildPDFs.yml:35-53]()

---

## End-to-End Pipeline Diagram

The following diagram maps the workflow steps to the concrete files and actions involved.

**Full pipeline: from `.tex` commit to published PDF**

```mermaid
flowchart LR
    subgraph "Trigger"
        push[".tex push / workflow_dispatch"]
    end

    subgraph "job: build_latex"
        checkout["actions/checkout@v4"]
        submodules["git submodule init\ngit submodule update"]
        copycls["cp course_template/lectureClass.cls\nlecture/lectureClass.cls"]
        texlive["xu-cheng/texlive-action@v2\n(scheme: full)"]
        buildpy["python3 build.py\n→ lecture/built/lecture.pdf"]
        upload["actions/upload-pages-artifact@v3\npath: lecture/built/\nname: github-pages"]
    end

    subgraph "job: deploy"
        deploypages["actions/deploy-pages@v4\n→ github-pages environment"]
    end

    push --> checkout
    checkout --> submodules
    submodules --> copycls
    copycls --> texlive
    texlive --> buildpy
    buildpy --> upload
    upload --> deploypages
```

Sources: [.github/workflows/buildPDFs.yml:1-53](), [lecture/build.py:1-41]()

---

## Artifact and Deployment Path

```mermaid
flowchart LR
    src["lecture/main.tex\n+ lecture/tex/*.tex"]
    buildpy["build.py"]
    pdf["lecture/built/lecture.pdf"]
    artifact["GitHub artifact\nname: github-pages"]
    pages["GitHub Pages\n(github-pages environment)"]

    src --> buildpy
    buildpy --> pdf
    pdf --> artifact
    artifact --> pages
```

Sources: [.github/workflows/buildPDFs.yml:28-53](), [lecture/build.py:39-40]()

---

## Key Actions and Versions

| Action | Version | Role |
|---|---|---|
| `actions/checkout` | `v4` | Repository checkout |
| `xu-cheng/texlive-action` | `v2` | Full TeX Live environment for PDF compilation |
| `actions/upload-pages-artifact` | `v3` | Package build output as a Pages-compatible artifact |
| `actions/deploy-pages` | `v4` | Publish artifact to GitHub Pages |

Sources: [.github/workflows/buildPDFs.yml:13-52]()