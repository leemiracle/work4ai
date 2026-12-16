<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/awesome-diffusion-model-in-rl · page 5 Contributing · fetched 2026-12-07 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



This page covers the process for adding new papers or codebases to the `awesome-diffusion-model-in-rl` repository. It describes the fork-and-pull workflow, which files to edit, the standardized entry format, commit message conventions, and the pull request review process. For information about the structure of the paper collection itself, see [Research Papers](#3). For information about the codebase entries specifically, see [Codebases](#4).

---

## Scope of Contributions

The repository accepts two categories of contributions:

| Category | What to Add | File to Edit |
|---|---|---|
| Papers | New publications or preprints on diffusion models in RL | `README.md` |
| Codebases | Open-source implementations relevant to diffusion + RL | `README.md` |
| General improvements | Corrections, formatting fixes, new helpers | Any file |

Both types of contribution follow the same fork-and-pull request workflow described below.

Sources: [CONTRIBUTING.md:1-8](), [README.md:616-618]()

---

## Contribution Workflow

**Contribution lifecycle (fork → edit → PR → merge)**

```mermaid
sequenceDiagram
    actor Contributor
    participant Fork as "Personal Fork\n(github.com/<your_username>/awesome-diffusion-model-in-rl)"
    participant Main as "opendilab/awesome-diffusion-model-in-rl"
    actor Maintainer

    Contributor->>Main: "Identify missing paper or codebase"
    Contributor->>Main: "Fork the repository"
    Main-->>Fork: "Fork created"
    Contributor->>Fork: "git clone <fork_url>"
    Contributor->>Fork: "Edit README.md — add entry in standard format"
    Contributor->>Fork: "git add <changed_files>"
    Contributor->>Fork: "git commit -m 'add(<name>): <message>'"
    Contributor->>Fork: "git push origin <branch_name>"
    Contributor->>Main: "Open Pull Request via GitHub UI"
    Main->>Maintainer: "PR notification"
    Maintainer->>Main: "Review and merge"
    Main-->>Contributor: "Notification email on merge"
```

Sources: [CONTRIBUTING.md:10-48]()

---

### Step-by-Step Instructions

**Step 1 — Fork the repository**

Navigate to `https://github.com/opendilab/awesome-diffusion-model-in-rl` and use the GitHub Fork button to create a copy under your account.

**Step 2 — Clone your fork**

```
git clone https://github.com/<your_username>/awesome-diffusion-model-in-rl.git
```

**Step 3 — Make changes**

Edit `README.md` to add your paper or codebase entry. See the [Entry Format](#entry-format) section below for the required structure. Use `git status` to verify the changes are detected.

**Step 4 — Stage and commit**

```
git add README.md
git commit -m "add(<your_name>): <commit_message>"
```

See [Commit Message Convention](#commit-message-convention) for the exact format.

**Step 5 — Push to your fork**

```
git push origin <your_branch_name>
```

**Step 6 — Open a Pull Request**

On your fork's GitHub page, click the **Contribute** button, then **Open pull request**, then **Create pull request**. A maintainer will review and merge your changes. You will receive a notification email upon merge.

Sources: [CONTRIBUTING.md:10-48]()

---

## Entry Format

All papers and codebases are added to `README.md`. The repository enforces a standardized entry format for papers.

### Paper Entry Format

The format is defined in `README.md` at [README.md:53-61]():

```
- [title](paper link) [links]
  - author1, author2, and author3...
  - publisher
  - key 
  - code 
  - experiment environment
```

**Field descriptions:**

| Field | Required | Description |
|---|---|---|
| `title` + `paper link` | Yes | Markdown link to the paper (arXiv, OpenReview, or proceedings URL) |
| `author1, author2...` | Yes | Comma-separated author list |
| `publisher` | Yes | Venue and year (e.g., `NeurIPS 2023`, `ICML 2024`, `Arxiv`) |
| `Key` | Yes | Comma-separated research topic tags (see taxonomy in [Research Papers by Topic](#3.1)) |
| `Code` | Optional | Link labeled `[official]` or `[unofficial]` |
| `ExpEnv` | Optional | Benchmark or environment name (e.g., `D4RL`, `MuJoCo`, `Atari`) |

**Example paper entry** (from [README.md:595-600]()):

```
- [Planning with Diffusion for Flexible Behavior Synthesis](https://arxiv.org/abs/2205.09991)
  - Michael Janner, Yilun Du, Joshua B. Tenenbaum, Sergey Levine
  - Publisher:  ICML 2022 (long talk)
  - Key: Offline RL,  Model-based RL, Trajectory Optimization, Classifier-guided
  - Code: [official](https://github.com/jannerm/diffuser)
  - ExpEnv: [MuJoco](https://github.com/openai/mujoco-py), [D4RL](https://github.com/rail-berkeley/d4rl)
```

Sources: [README.md:53-61](), [README.md:595-600]()

---

### Codebase Entry Format

Codebase entries follow a similar structure. An example from [README.md:604-608]():

```
- [GenerativeRL](https://github.com/opendilab/GenerativeRL)
  - Zhang, Jinouwen and Xue, Rongkun ...
  - Publisher: GitHub
  - Key: Reinforcement Learning, Generative Model, Diffusion Model, Flow Model
  - Code: [official](https://github.com/opendilab/GenerativeRL)
```

Codebase entries go in the `## Codebase` section of `README.md` [README.md:602-614]().

Sources: [README.md:602-614]()

---

### Where to Place the Entry in `README.md`

**Entry placement by contribution type**

```mermaid
flowchart TD
    START["New Contribution"]
    START --> Q1{"Is it a paper?"}
    Q1 -->|"Yes"| Q2{"Is it a preprint\n(no venue yet)?"}
    Q1 -->|"No (codebase)"| CODEBASE["## Codebase section\nREADME.md line 602"]

    Q2 -->|"Yes"| ARXIV["### Arxiv section\nREADME.md line 63"]
    Q2 -->|"No"| VENUE["Venue + Year section\ne.g. ### NeurIPS 2024\n### ICML 2023\netc."]

    ARXIV --> FORMAT["Apply standard\npaper entry format\nREADME.md lines 53-61"]
    VENUE --> FORMAT
    CODEBASE --> CFORMAT["Apply codebase\nentry format\nREADME.md lines 604-614"]
```

Sources: [README.md:53-61](), [README.md:63](), [README.md:602-614]()

---

## Commit Message Convention

Commit messages follow a structured template defined in [CONTRIBUTING.md:33-35]():

```
Template:  add/feature/polish(<committer_name or project_name>): <commit message>
Example:   add(jrn): add one paper about VE on #neurips2021
```

| Prefix | When to Use |
|---|---|
| `add` | Adding a new paper or codebase entry |
| `feature` | Adding a new capability or section to the repository |
| `polish` | Fixing typos, formatting, or correcting existing entries |

The parenthetical after the prefix should be either your name/handle or the project name being added.

Sources: [CONTRIBUTING.md:33-35]()

---

## File Map: What Gets Edited

The diagram below maps contribution types to the exact files and sections that are modified.

**Contribution type → file + section mapping**

```mermaid
graph TD
    CONTRIB["Contribution"]

    CONTRIB --> PAPER["New Paper"]
    CONTRIB --> CODE["New Codebase"]
    CONTRIB --> FIX["Fix / Polish"]

    PAPER --> README_PAPERS["README.md\n§ Papers section\n(lines 51-601)"]
    CODE --> README_CODE["README.md\n§ Codebase section\n(lines 602-614)"]
    FIX --> ANY["README.md or\nCONTRIBUTING.md"]

    README_PAPERS --> ARXIV_SEC["### Arxiv\n(line 63)\nor venue section"]
    README_PAPERS --> VENUE_SEC["### NeurIPS / ICML /\nICLR / CVPR / ICRA\n+ year subsection"]
```

Sources: [README.md:51-614](), [CONTRIBUTING.md:1-8]()

---

## Key Topic Tags

When filling out the `Key` field of an entry, use existing topic tags where applicable. The table below shows commonly used tags derived from the paper collection:

| Tag | Example Use |
|---|---|
| `Offline RL` | Most policy-learning papers |
| `Policy Optimization` | Actor-critic, Q-learning variants |
| `Trajectory Optimization` | Diffusion-based planning papers |
| `Model-Based RL` | World model papers |
| `Imitation Learning` | Behavior cloning, imitation |
| `Data Synthesizer` | Data augmentation papers |
| `Classifier-guided` | Guidance mechanism variant |
| `Classifier-free` | Guidance mechanism variant |
| `RLHF` | Preference / human feedback alignment |
| `Multi-agent` | MARL papers |
| `Safe RL` | Constrained / safety papers |
| `Consistency Policy` | Consistency model papers |
| `Flow Matching` | Flow-based policy papers |
| `Robotics` | Manipulation / locomotion |
| `Autonomous Driving` | Driving-specific applications |

For a full breakdown of topics and which papers cover each, see [Papers by Research Topic](#3.1).

Sources: [README.md:63-614]()

---

