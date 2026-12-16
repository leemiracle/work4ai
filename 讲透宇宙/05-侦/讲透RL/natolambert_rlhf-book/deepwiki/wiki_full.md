# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [book/favicon.ico](book/favicon.ico)
- [book/images/rlhf_schematic.png](book/images/rlhf_schematic.png)
- [book/images/rlhf_timeline.png](book/images/rlhf_timeline.png)
- [diagrams/tikz/rlhf_schematic_tikz.tex](diagrams/tikz/rlhf_schematic_tikz.tex)
- [diagrams/tikz/rlhf_timeline_tikz.tex](diagrams/tikz/rlhf_timeline_tikz.tex)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document provides an overview of the `rlhf-book` repository, a multi-format technical book on Reinforcement Learning from Human Feedback (RLHF) and post-training of language models. The repository contains the full book source, reference code implementations, diagram generation tooling, and the build system that produces the published website at `https://rlhfbook.com`.

The book covers the post-training pipeline from supervised fine-tuning through reward modeling, policy optimization, and direct alignment methods, as well as advanced topics like reasoning models and RLVR. For the conceptual framework, see page 2 (RLHF Conceptual Framework).

Sources: [README.md:1-23]()

## Repository Structure

The repository is organized into four main top-level areas, plus a root-level build system.

**Top-level layout:**

```
rlhf-book/
├── book/                   # Book source and templates
│   ├── chapters/           # Markdown source files (01-introduction.md, etc.)
│   ├── images/             # Figures referenced in chapters
│   ├── assets/             # Brand assets (covers, logos)
│   ├── templates/          # Pandoc templates (HTML, PDF, EPUB, DOCX)
│   ├── scripts/            # Build utility scripts
│   ├── data/               # Library data (library.json)
│   └── metadata.yml        # Book metadata for Pandoc
├── code/                   # Reference implementations
│   ├── policy_gradients/   # PPO, REINFORCE, GRPO, RLOO
│   ├── reward_models/      # Preference RM, ORM, PRM training
│   └── direct_alignment/   # DPO and variants
├── diagrams/               # Diagram source files
│   ├── scripts/            # Python/matplotlib generation scripts
│   ├── tikz/               # LaTeX/TikZ sources
│   └── specs/              # YAML specifications
├── build/                  # Generated output (git-ignored)
├── Makefile                # Root build orchestration
└── pyproject.toml          # Python env for diagram/script deps
```

The following diagram maps the major subsystems and their relationships:

**Repository component dependencies**

```mermaid
graph TD
    subgraph "book/"
        chapters["book/chapters/*.md"]
        templates["book/templates/"]
        images["book/images/"]
        meta["book/metadata.yml\nbook/chapters/bib.bib\nbook/templates/ieee.csl"]
    end

    subgraph "diagrams/"
        tikz["diagrams/tikz/*.tex"]
        pyScripts["diagrams/scripts/*.py"]
        specs["diagrams/specs/*.yaml"]
        diagMake["diagrams/Makefile"]
    end

    subgraph "code/"
        pg["code/policy_gradients/"]
        rm["code/reward_models/"]
        da["code/direct_alignment/"]
    end

    subgraph "Build"
        rootMake["Makefile"]
        pyproj["pyproject.toml"]
    end

    subgraph "build/"
        html["build/html/"]
        pdf["build/pdf/book.pdf"]
        epub["build/epub/book.epub"]
        kindle["build/kindle/book.kindle.epub"]
        docx["build/docx/book.docx"]
        latex["build/latex/ + arxiv.zip"]
    end

    tikz --> diagMake
    pyScripts --> diagMake
    specs --> diagMake
    diagMake -->|"PNG/SVG to book/images/"| images

    chapters --> rootMake
    templates --> rootMake
    images --> rootMake
    meta --> rootMake

    rootMake --> html
    rootMake --> pdf
    rootMake --> epub
    rootMake --> kindle
    rootMake --> docx
    rootMake --> latex
```

Sources: [README.md:25-45](), [Makefile:7-16](), [CLAUDE.md:30-45]()

## Book Content Structure

The book source lives in `book/chapters/` as numbered Markdown files. The `CHAPTERS` variable in the `Makefile` collects all `book/chapters/*.md` files (excluding `README.md`) and concatenates them in filename order for Pandoc.

Major topic areas covered include:

| Area | Topics |
|------|--------|
| Introductions | RLHF overview, historical development, seminal works |
| Problem Setup | Training pipeline overview, preferences, preference data collection |
| Core Methods | Reward modeling, instruction tuning, rejection sampling, policy gradients |
| Direct Alignment | DPO and variants, preference optimization without RL loop |
| Regularization | KL divergence, pretraining gradients, evaluation methods |
| Advanced Topics | Reasoning models, RLVR, inference-time scaling, tool use, agents |
| Practical Appendices | Style effects, compute costs, training stability, model merging |

For a detailed map of chapters, see page 3 (Book Content Structure). For advanced topics, see page 3.1. For practical appendix content, see page 3.2.

The bibliography is at `book/chapters/bib.bib`, processed with `citeproc` and the `book/templates/ieee.csl` citation style.

Sources: [Makefile:12-13](), [README.md:25-55]()

## RLHF Conceptual Framework

The book covers three main post-training stages that build on a base language model:

**Post-training pipeline overview**

```mermaid
flowchart TB
    base["Base Language Model"]
    sft["SFT Model\n(Supervised Fine-Tuning)"]
    pref["Human Preference Data"]
    rm["Reward Model\n(Bradley-Terry / ORM / PRM)"]
    rl["RL Optimization\n(PPO / GRPO / RLOO)"]
    aligned["RLHF-Aligned Model"]
    dpo["Direct Alignment\n(DPO / IPO / SimPO / KTO)"]

    base --> sft
    pref --> rm
    sft --> rl
    rm --> rl
    sft -.->|"KL reference"| rl
    rl --> aligned

    sft --> dpo
    pref --> dpo
    dpo --> aligned
```

- **SFT (Supervised Fine-Tuning)**: Trains the base model on instruction-response pairs.
- **Reward Modeling**: Trains a model to predict human preference scores from pairwise comparison data.
- **Policy Optimization**: Uses RL algorithms (PPO, GRPO, RLOO, etc.) with the reward model as a signal; a KL divergence penalty relative to the SFT model prevents reward hacking.
- **Direct Alignment**: Methods such as DPO bypass the RL loop by optimizing the policy directly from preference data.

For implementation details, see page 2.2 (Policy Optimization Methods) and page 2.3 (Alternative Alignment Approaches). Reference implementations are in `code/policy_gradients/` and `code/direct_alignment/`.

Sources: [README.md:48-54](), [diagrams/tikz/rlhf_schematic_tikz.tex:1-75]()

## Build System

The root `Makefile` orchestrates a Pandoc-based pipeline. Chapter files are concatenated by the `CONTENT` variable using `awk`, then piped to `pandoc` with format-specific argument sets.

**Makefile build targets**

```mermaid
flowchart LR
    subgraph "Inputs"
        md["book/chapters/*.md\n(via CONTENT awk concat)"]
        meta["book/metadata.yml"]
        imgs["book/images/"]
        tmpls["book/templates/"]
        bib["book/chapters/bib.bib\nbook/templates/ieee.csl"]
    end

    subgraph "Makefile targets"
        all["all / book"]
        htmlT["html\nnested_html"]
        pdfT["pdf"]
        epubT["epub"]
        kindleT["kindle"]
        docxT["docx"]
        latexT["latex"]
        csT["rl-cheatsheet"]
        filesT["files"]
        pgfT["pagefind"]
    end

    subgraph "Outputs"
        htmlO["build/html/index.html\nbuild/html/c/*.html\nbuild/html/library.html"]
        pdfO["build/pdf/book.pdf"]
        epubO["build/epub/book.epub"]
        kindleO["build/kindle/book.kindle.epub"]
        docxO["build/docx/book.docx"]
        latexO["build/latex/book.tex\nbuild/arxiv.zip"]
        csO["build/html/rl-cheatsheet/"]
    end

    md --> all
    meta --> all
    imgs --> all
    tmpls --> all
    bib --> all

    all --> htmlT
    all --> pdfT
    all --> epubT
    all --> kindleT
    all --> docxT
    all --> csT

    htmlT --> htmlO
    pdfT --> pdfO
    epubT --> epubO
    kindleT --> kindleO
    docxT --> docxO
    latexT --> latexO
    csT --> csO

    filesT -->|"copies assets, PDF, EPUB\ninto build/html/"| htmlO
    pgfT -->|"npx pagefind\nsearch index"| htmlO
```

Key Makefile variables:

| Variable | Value |
|----------|-------|
| `CHAPTERS` | `book/chapters/*.md` (excludes `README.md`) |
| `CONTENT` | `awk` concatenation of `$(CHAPTERS)` |
| `METADATA` | `book/metadata.yml` |
| `BIBLIOGRAPHY` | `--bibliography=book/chapters/bib.bib --citeproc --csl=book/templates/ieee.csl` |
| `FILTER_ARGS` | `--filter pandoc-crossref` |
| `MATH_FORMULAS` | `--mathjax` (HTML); `--mathml` (EPUB) |
| `OUTPUT_FILENAME` | `book` |

For full build pipeline details, see page 4 (Build System). For the CI/CD deployment pipeline, see page 4.1.

Sources: [Makefile:1-99](), [Makefile:100-270]()

## Usage Guide

### Building the Book

| Command | Description | Primary Output |
|---------|-------------|----------------|
| `make` or `make book` | All formats (epub, kindle, html, pdf, docx, rl-cheatsheet) | `build/` |
| `make html` | HTML site + per-chapter HTML | `build/html/index.html`, `build/html/c/*.html` |
| `make pdf` | PDF via pdflatex | `build/pdf/book.pdf` |
| `make epub` | EPUB | `build/epub/book.epub` |
| `make kindle` | Kindle EPUB (Lua math filter) | `build/kindle/book.kindle.epub` |
| `make docx` | Word document | `build/docx/book.docx` |
| `make latex` | LaTeX source + arXiv bundle | `build/latex/book.tex`, `build/arxiv.zip` |
| `make files` | Copies assets, PDF, EPUB into HTML tree | `build/html/` |
| `make pagefind` | Builds search index (runs `html` + `files` first) | `build/html/_pagefind/` |
| `make clean` | Removes `build/` | — |

Run `make files` after `make html` to populate `build/html/` with images, JS files, PDF, and EPUB assets needed by the website.

### Dependencies

- **Pandoc** (3.7.0.2 used in CI): document conversion
- **pandoc-crossref**: cross-reference filter (`FILTER_ARGS`)
- **pdflatex** (basictex / texlive): for `make pdf` and `make latex`
- **make**: build automation
- **uv** + Python ≥ 3.11: for diagram generation scripts and LaTeX post-processing scripts
- **Node.js** / `npx`: for `pagefind` search indexing

Python dependencies are declared in `pyproject.toml` at the root (matplotlib, transformers, datasets). The `code/` subdirectory has its own `pyproject.toml` for ML dependencies.

Sources: [Makefile:88-99](), [Makefile:236-270](), [CLAUDE.md:10-27](), [pyproject.toml:1-19]()

## Website Structure

`make html` produces both a single-page version and a per-chapter multi-page version. `make files` populates the full asset tree needed for the deployed site.

**build/html/ directory layout**

```mermaid
flowchart TD
    root["build/html/"]
    root --> idx["index.html\n(full single-page book)"]
    root --> lib["library.html\n(RLHF Model Completions Library)"]
    root --> chap["c/\n(per-chapter HTML)"]
    root --> imgs["c/images/\n(book/images/ copied here)"]
    root --> assets["assets/\n(brand assets)"]
    root --> js["*.js\nnav.js, header-anchors.js,\ntable-scroll.js, citation-tooltips.js,\ncopy-code.js, conversation.js"]
    root --> css["style.css"]
    root --> pdf["book.pdf"]
    root --> epubf["book.epub\nbook.kindle.epub"]
    root --> fav["favicon.ico"]
    root --> redir["_redirects\n(Netlify URL migrations)"]
    root --> cheet["rl-cheatsheet/\n(PDF + HTML cheatsheet)"]
    root --> data["data/library.json"]
    chap --> chapfiles["01-introduction.html\n02-related-works.md → html\n... (one per chapter)"]
```

- `build/html/index.html`: Single-page book built with `book/templates/html.html`
- `build/html/c/*.html`: Per-chapter pages built with `book/templates/chapter.html`
- `build/html/library.html`: Copied from `book/templates/library.html`
- JS files are sourced from `book/templates/` and copied to both `build/html/` and `build/html/c/`

For template and CSS details, see page 4.2 (Document Templates).

Sources: [Makefile:136-162](), [Makefile:236-268]()

## Licensing

The repository uses dual licensing:

- **Code** (build system, templates): MIT License
- **Content** (chapters, images): Creative Commons Non-Commercial Attribution License (CC BY-NC 4.0)

Proper attribution should be given when citing or referencing the book.

Sources: [README.md:4-8]()

## Citation

For academic or technical references to this book, use the following citation format:

```
@book{rlhf2024,
  author       = {Nathan Lambert},
  title        = {Reinforcement Learning from Human Feedback},
  year         = {2024},
  publisher    = {Online},
  url          = {https://rlhfbook.com}
}
```

Sources: [README.md:11-23]()

---

# Page: RLHF Conceptual Framework

# RLHF Conceptual Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/chapters/01-introduction.md](book/chapters/01-introduction.md)
- [book/chapters/02-related-works.md](book/chapters/02-related-works.md)
- [book/chapters/07-reasoning.md](book/chapters/07-reasoning.md)
- [book/chapters/11-preference-data.md](book/chapters/11-preference-data.md)
- [book/chapters/16-evaluation.md](book/chapters/16-evaluation.md)

</details>



## Purpose and Scope

This page provides a high-level conceptual overview of Reinforcement Learning from Human Feedback (RLHF): what it is, how it developed historically, where it fits in the modern post-training pipeline, and the key technical concepts that recur throughout the field.

For detailed treatment of specific sub-components:
- Preference data collection and reward model training: [Preference Data and Reward Modeling](#2.1)
- Policy gradient algorithms (PPO, GRPO, RLOO, etc.): [Policy Optimization Methods](#2.2)
- Direct alignment without a separate RL loop (DPO, KTO, etc.): [Alternative Alignment Approaches](#2.3)
- Regularization techniques and evaluation methodology: [Regularization and Evaluation](#2.4)
- Physical chapter-by-chapter structure of the book source: [Book Content Structure](#3)
- Code examples for each component: [Code Examples](#5.1)

---

## What is RLHF?

RLHF is a training technique that incorporates human preference signals into AI systems. Its core motivation is solving **hard-to-specify problems** — tasks where a precise reward function cannot be written explicitly, but humans can easily distinguish better from worse outputs.

The original RLHF formulation (Christiano et al., 2017) applied preferences over agent trajectories in Atari games. Modern RLHF applies the same idea to language models, where the "trajectories" are model text completions.

**What RLHF changes in a model.** Unlike Supervised Fine-Tuning (SFT), which predicts the next token given a correct completion, RLHF operates at the response level and uses a *contrastive* signal: it pushes the model toward *better* responses and away from *worse* ones. This response-level, contrastive optimization generalizes better across domains than per-token SFT.

A concrete comparison from the book ([book/chapters/01-introduction.md:64-80]()):

| Model | Query | Output style |
|---|---|---|
| Llama 3.1 405B Base | "The president of the united states in 2006 was" | Sentence completion with irrelevant metadata |
| Tülu 3 405B (post-trained) | Same | Concise, factual, Q&A formatted answer |

The shift in format, conciseness, and style is downstream of the post-training methods described in this book.

Sources: [book/chapters/01-introduction.md:10-57]()

---

## Historical Development

### Origins to 2018: RL on Preferences

Early work asked: "Can we solve hard problems with only basic preference signals guiding the optimization process?" Most work was in control and game-playing domains.

| Year | Work | Key Contribution |
|---|---|---|
| ~2008 | TAMER | Humans iteratively score agent actions; reward model guides policy |
| 2017 | Christiano et al. | RLHF on Atari trajectory preferences; the canonical early reference |
| 2018 | Leike et al. | Reward models proposed as a method for studying alignment (not just RL tasks) |

### 2019–2022: RLHF on Language Models

Core vocabulary was established in this era. Ziegler et al. (2019) formalized: reward model training, KL distance constraints, and the human feedback loop — applied to language tasks for the first time. Key applications followed: summarization, instruction following (InstructGPT), WebGPT, and Sparrow. Anthropic used RLHF extensively for early Claude models.

Critical findings from this era:
- **Reward model over-optimization** (Gao et al.): RL optimizers can overfit to reward model weaknesses — a recurring challenge requiring regularization.
- **Red teaming**: systematic assessment of safety failures.

### 2023 to Present: ChatGPT Era

ChatGPT's release explicitly credited RLHF. Since then:
- RLHF became a standard post-training step in Claude, Llama 2/3, Nemotron, Tülu, and others.
- **DPO (May 2023)**: showed the RLHF objective can be solved without a separate RL loop by taking gradient steps directly on pairwise preference data. Early DPO models (Zephyr-Beta, Tülu 2) validated this at the end of 2023.
- **RLVR (coined in Tülu 3, fall 2024)**: extends RLHF ideas with verifiable reward functions for math and code, enabling a new class of "reasoning models" (DeepSeek R1, OpenAI o1).

**Historical Development of RLHF**

```mermaid
flowchart TD
    A["2008: TAMER\n(preference-based agent)"]
    B["2017: Christiano et al.\n(RLHF on Atari)"]
    C["2018: Leike et al.\n(reward models for alignment)"]
    D["2019: Ziegler et al.\n(RLHF on language models\nKL penalty formalized)"]
    E["2020-2022: InstructGPT\nWebGPT, Sparrow, Claude"]
    F["2022: ChatGPT\n(RLHF popularized)"]
    G["2023: DPO\n(rafailov2024direct)\nno separate RL loop"]
    H["2023: Zephyr-Beta, Tulu 2\n(DPO era begins)"]
    I["2024: Tulu 3\n(RLVR coined\nlambert2024t)"]
    J["2025: DeepSeek R1\nOpenAI o1\n(reasoning models)"]

    A --> B --> C --> D --> E --> F --> G --> H --> I --> J
```

Sources: [book/chapters/02-related-works.md:1-73](), [book/chapters/01-introduction.md:199-241]()

---

## The Post-Training Pipeline

Modern language model development structures post-training as a sequential, multi-stage process. The book defines three optimization method types, each targeting a distinct goal:

| Stage | Full Name | Goal | Primary Learning Signal |
|---|---|---|---|
| IFT/SFT | Instruction / Supervised Fine-Tuning | Teach Q&A format and basic instruction following | Token-level cross-entropy on correct completions |
| PreFT | Preference Fine-Tuning | Align to human preferences; improve style, safety, helpfulness | Contrastive preference signal (chosen vs. rejected) |
| RLVR | RL with Verifiable Rewards | Improve performance on verifiable domains (math, code) | Binary verification function (pass/fail) |

**RLHF lives within PreFT**, but the term is often used colloquially to refer to the broader post-training concept. RLVR is newer (coined 2024) and builds on the same infrastructure as RLHF.

**Post-Training Pipeline Mapped to Repository Files**

```mermaid
flowchart LR
    base["Base LLM\n(pretrained checkpoint)"]

    subgraph "Stage 1: IFT/SFT"
        sft["Instruction Fine-Tuning\nbook/chapters/04-instruction-tuning.md"]
    end

    subgraph "Stage 2: PreFT"
        direction TB
        rm_train["Reward Model Training\nbook/chapters/05-reward-models.md\ncode/reward_models/"]
        rl_opt["Policy Gradient Optimization\nbook/chapters/06-policy-gradients.md\ncode/policy_gradients/"]
        direct_align["Direct Alignment\nbook/chapters/08-direct-alignment.md\ncode/direct_alignment/train.py"]
    end

    subgraph "Stage 3: RLVR"
        rlvr["RL with Verifiable Rewards\nbook/chapters/07-reasoning.md\ncode/policy_gradients/"]
    end

    sft_ckpt["SFT Checkpoint"]
    aligned["Aligned Model"]
    final["Final Model"]

    base --> sft --> sft_ckpt
    sft_ckpt --> rm_train --> rl_opt --> aligned
    sft_ckpt --> direct_align --> aligned
    aligned --> rlvr --> final
```

Sources: [book/chapters/01-introduction.md:31-55](), [book/chapters/07-reasoning.md:14-15]()

---

## Core Technical Concepts

### Reward Models

A reward model is a neural network trained to score language model outputs, serving as a proxy for human preferences. Training uses pairwise comparisons: given two completions to the same prompt, label which is better, and train the model to assign the better completion a higher scalar score.

The dominant training objective is the **Bradley-Terry** pairwise comparison model. Two architecturally distinct variants serve different purposes:

| Variant | What it scores | Use case |
|---|---|---|
| Outcome Reward Model (ORM) | Complete response | General RLHF, data filtering |
| Process Reward Model (PRM) | Intermediate reasoning steps | Math reasoning, step-by-step verification |

See [Preference Data and Reward Modeling](#2.1) for training details. The reference code lives in `code/reward_models/`.

### KL Divergence Penalty

A core regularization technique. The RLHF objective balances reward maximization against a KL penalty that constrains the trained policy $\pi_\theta$ to stay close to the reference policy $\pi_\text{ref}$ (typically the SFT checkpoint):

```
objective = E[r(x, y)] - β · KL[π_θ ‖ π_ref]
```

Without this constraint, the RL optimizer exploits weaknesses in the reward model — called **reward hacking** or **over-optimization**. RLVR training frequently removes or relaxes the KL penalty because verifiable rewards are more robust to this failure mode.

See [Regularization and Evaluation](#2.4) for forward vs. reverse KL dynamics and related techniques.

### On-Policy Data

The book emphasizes that preference data should be **on-policy**: collected from generations of the same model (or model family) being trained. Off-policy data from a different model distribution is less effective because different models have different generation patterns that shift which regions of the output space need optimization.

From [book/chapters/11-preference-data.md:40-43]():

> In preference data, on-policy is used in a slightly softer manner, where it means that the data is collected from the current family of models. Different models have different patterns in their generations, which makes preference data that is from a closely related model more robust in the crucial areas of optimization.

### Contrastive Loss

Unlike SFT, which maximizes the likelihood of a single correct completion, RLHF uses a contrastive signal: each training example contains a *chosen* response and a *rejected* response to the same prompt. The optimizer increases the probability of chosen responses and decreases the probability of rejected ones. This per-response, relative-quality signal generalizes better across domains than per-token absolute-quality signals.

Sources: [book/chapters/01-introduction.md:136-150](), [book/chapters/11-preference-data.md:22-26]()

---

## RLHF vs. RLVR

A fundamental split in post-training RL methods is the source of the reward signal:

| Property | RLHF (PreFT) | RLVR |
|---|---|---|
| Reward source | Trained reward model | Deterministic verification function |
| Signal type | Soft, continuous, learned | Binary (0/1), objective |
| Domains | Chat, safety, style, helpfulness | Math, code, instruction following |
| KL penalty | Usually required | Often removed |
| Over-optimization risk | High | Low |
| Representative algorithms | PPO, GRPO, DPO, KTO | PPO, GRPO (same algorithms, different reward source) |
| Book chapter | `05`, `06`, `08` | `07` |
| Code | `code/reward_models/`, `code/policy_gradients/`, `code/direct_alignment/` | `code/policy_gradients/` |

**RLHF and RLVR System Paths Mapped to Code**

```mermaid
flowchart TD
    subgraph "RLHF Path (book/chapters/05, 06, 08)"
        pref_data["Human Preference Data\nbook/chapters/11-preference-data.md"]
        reward_model["Reward Model\ncode/reward_models/"]
        policy_grad["Policy Gradient RL\ncode/policy_gradients/\nPPO, RLOO, GRPO, GSPO, CISPO"]
        direct_align["Direct Alignment\ncode/direct_alignment/train.py\nDPO, IPO, SimPO, ORPO, KTO"]
    end

    subgraph "RLVR Path (book/chapters/07)"
        verif_data["Verifiable Problems\n(math, code datasets)"]
        verif_fn["Verification Function\n(answer check / unit tests)"]
        rlvr_opt["Policy Gradient RL\ncode/policy_gradients/\nsame algorithms as RLHF"]
    end

    pref_data -->|"pairwise comparisons"| reward_model
    reward_model -->|"scalar reward r(x,y)"| policy_grad
    pref_data -->|"chosen / rejected pairs"| direct_align

    verif_data --> verif_fn
    verif_fn -->|"binary reward 0 or 1"| rlvr_opt
```

Sources: [book/chapters/07-reasoning.md:32-78](), [book/chapters/01-introduction.md:36-41]()

---

## The Elicitation View of Post-Training

The book introduces the **Elicitation Theory of Post-Training** ([book/chapters/01-introduction.md:156-197]()): post-training does not inject new knowledge into a model but rather extracts latent capabilities already present in the base model. The analogy used is an F1 car chassis: the base model (chassis) determines the ceiling of potential; post-training (aerodynamics, systems tuning) extracts that potential.

Implications for each stage:
- **SFT**: reshapes the generation distribution into a Q&A format
- **RLHF/PreFT**: amplifies valued behavioral features already present
- **RLVR**: converts infrequent but latent reasoning abilities into robust, reliable behaviors

The **Superficial Alignment Hypothesis** (LIMA, 2023) — that alignment only teaches format and a small number of examples suffices — is noted in the book as partially correct but overstated. With RLVR, post-training has moved well into capability enhancement beyond style.

A quantitative example cited: OLMoE Instruct v1 → v2 improved benchmark average from 35 to 48 by updating only the post-training with the same base model ([book/chapters/01-introduction.md:162]()).

Sources: [book/chapters/01-introduction.md:152-197]()

---

## Conceptual Components and Repository Sources

**Mapping RLHF Concepts to Book Chapters and Code**

```mermaid
flowchart LR
    subgraph "Concepts"
        C1["Instruction Tuning"]
        C2["Preference Data"]
        C3["Reward Modeling"]
        C4["Policy Gradient RL"]
        C5["Direct Alignment"]
        C6["RLVR / Reasoning"]
        C7["Regularization"]
        C8["Evaluation"]
    end

    subgraph "book/chapters/"
        F1["04-instruction-tuning.md"]
        F2["10-preferences.md\n11-preference-data.md"]
        F3["05-reward-models.md"]
        F4["06-policy-gradients.md"]
        F5["08-direct-alignment.md"]
        F6["07-reasoning.md"]
        F7["15-regularization.md"]
        F8["16-evaluation.md"]
    end

    subgraph "code/"
        D1["reward_models/"]
        D2["policy_gradients/"]
        D3["direct_alignment/\ntrain.py"]
    end

    C1 --> F1
    C2 --> F2
    C3 --> F3
    C3 --> D1
    C4 --> F4
    C4 --> D2
    C5 --> F5
    C5 --> D3
    C6 --> F6
    C6 --> D2
    C7 --> F7
    C8 --> F8
```

Sources: [book/chapters/01-introduction.md:248-297]()

---

## Child Pages

| Child Page | What it Covers |
|---|---|
| [Preference Data and Reward Modeling](#2.1) | Data collection interfaces, ranking vs. rating, on-policy data, Bradley-Terry, ORM, PRM, labeling biases |
| [Policy Optimization Methods](#2.2) | REINFORCE, PPO, RLOO, GRPO, GSPO, CISPO; GAE; KL penalties; importance sampling |
| [Alternative Alignment Approaches](#2.3) | DPO, cDPO, IPO, SimPO, ORPO, KTO; utility theory; VNM theorem; Arrow's impossibility theorem |
| [Regularization and Evaluation](#2.4) | KL dynamics, pretraining gradients, RL's Razor; benchmark phases, LLM-as-judge, contamination, saturation |

---

# Page: Preference Data and Reward Modeling

# Preference Data and Reward Modeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/chapters/01-introduction.md](book/chapters/01-introduction.md)
- [book/chapters/03-training-overview.md](book/chapters/03-training-overview.md)
- [book/chapters/05-reward-models.md](book/chapters/05-reward-models.md)
- [book/chapters/06-policy-gradients.md](book/chapters/06-policy-gradients.md)
- [book/chapters/07-reasoning.md](book/chapters/07-reasoning.md)
- [book/chapters/11-preference-data.md](book/chapters/11-preference-data.md)

</details>



This page explains how preference data is collected and used to train reward models within the Reinforcement Learning from Human Feedback (RLHF) framework. Preference data provides the foundational training signal that allows language models to align with human preferences, while reward models convert this data into a differentiable reward function that can guide optimization.

For details on policy optimization methods that consume these reward models, see page [2.2]().

## Preference Data and Reward Modeling in the RLHF Pipeline

**Diagram: Preference data and reward models in the three-stage RLHF pipeline**

```mermaid
flowchart TB
    A["Base Language Model"] --> B["SFT Model (Instruction Tuned)"]

    subgraph "Stage 2: Preference Data and Reward Modeling"
        direction TB
        C["On-Policy Completions from SFT Model"] --> D["Human / AI Annotation\n(Rankings or Ratings)"]
        D --> E["Preference Dataset\n(chosen, rejected pairs)"]
        E --> F["Bradley-Terry Loss\n-log(sigmoid(r_chosen - r_rejected))"]
        F --> G["Reward Model\n(BradleyTerryRewardModel)"]
    end

    B --> C
    B -->|"Reference Model for KL"| H
    G -->|"Scalar reward signal"| H

    H["RL Optimization (PPO / GRPO / RLOO)"] --> I["RLHF-Aligned Model"]
```

Sources: [book/chapters/11-preference-data.md:13-23](), [book/chapters/05-reward-models.md:11-30](), [book/chapters/03-training-overview.md:155-162]()

## Preference Data Collection

Preference data consists of comparisons between different model outputs for the same prompt, indicating which outputs are preferred by human annotators. This data is essential for RLHF because directly capturing complex human values in a single reward function is effectively impossible.

### Why Preference Data is Needed

Collecting preference data to train reward models is one of the original ideas behind RLHF. The core intuition is that it is far easier — for humans and AI models alike — to differentiate between a good and a bad answer to a prompt than it is to generate a good answer from scratch.

Sources: [book/chapters/11-preference-data.md:13-27]()

### On-Policy vs. Off-Policy Data

A critical property of preference data is whether it is **on-policy**: collected from completions generated by the model (or closely related checkpoint) currently being trained.

- **On-policy**: Completions come from the current or recently-trained checkpoint. This is preferred because different models have different generation patterns, making preferences from closely-related models more informative for the training objective.
- **Off-policy**: Completions come from unrelated or older models. Popular aggregated datasets (e.g., sourced from the HuggingFace Hub across many models) are typically off-policy.

Research has shown that on-policy preference data substantially outperforms off-policy aggregated data for effective RLHF training. In practice, the SFT checkpoint is used to generate completions before the preference annotation step, forming the input to reward model training.

Sources: [book/chapters/11-preference-data.md:37-48]()

### Interface Types for Collecting Preferences

Several interface types are commonly used to collect preference data:

1. **Side-by-side comparison**: Annotators choose between two or more model outputs (most common for training data).
2. **Thumbs up/down**: Users provide single-direction feedback on a single response. Algorithms like KTO are designed specifically for this signal type.
3. **Likert scales**: Annotators rate preferences on a scale (e.g., 5-point or 8-point), capturing the *magnitude* of preference.
4. **Multi-turn ratings**: Preferences collected on each turn of a conversation, with the conversation continuing from the chosen response.

The most common training-oriented approach presents annotators with pairs of model outputs for the same prompt and records which is preferred, optionally including the strength of preference.

Sources: [book/chapters/11-preference-data.md:53-88]()

### Rankings vs. Ratings

While rankings (relative ordering) and ratings (absolute scores) can both be collected, most RLHF systems train on rankings. Common practice uses Likert scales for collection, which are then often converted to binary preferences for training:

| Format | Description | Training Use |
|--------|-------------|--------------|
| Binary ranking | A > B or B > A | Direct `chosen`/`rejected` input for reward model |
| 5-point Likert | A≫B, A>B, Tie, B>A, B≫A | Often binarized; magnitudes can feed the margin loss variant |
| 8-point Likert | Finer gradations (no tie) | Often binarized; magnitudes can feed the margin loss variant |
| Single rating | 1-5 score per completion | Highest vs. lowest pair used as `chosen`/`rejected` (e.g., UltraFeedback) |

The magnitude of a Likert preference can be used in the **Preference Margin Loss** (see below). Llama 2 used this margin but Llama 3 removed it after observing diminishing returns at scale.

Sources: [book/chapters/11-preference-data.md:88-125](), [book/chapters/05-reward-models.md:172-183]()

### Structured Preference Data

In some domains, preference data can be created automatically due to inherent structures in the task:

- **Mathematical reasoning**: correct vs. incorrect answers form `chosen`/`rejected` pairs.
- **Instruction following** (e.g., IFEval): outputs that satisfy the constraint vs. those that don't.
- **Code generation**: solutions passing unit tests vs. those that fail.

These structured preferences allow synthetic preference data to be constructed without human annotation. They have been shown to produce meaningful performance gains on targeted evaluations such as math and instruction-following.

Sources: [book/chapters/11-preference-data.md:135-175]()

### Annotation Biases

Preference data is prone to systematic biases that propagate into trained reward models and downstream policies:

| Bias | Description | Mitigation |
|------|-------------|------------|
| **Sycophancy** | Annotators prefer responses that agree with or flatter the user, even at the cost of truthfulness | Explicit annotation guidelines; post-hoc data filtering |
| **Verbosity** | Longer responses are rated higher regardless of quality | Length-controlling training signals; explicit annotation criteria |
| **Formatting** | Responses with heavy markdown (lists, headers) are preferred independent of content | Downsampling over-formatted examples; format-specific reward training |
| **Prefix bias** | The beginning of a completion disproportionately drives the preference judgment | Randomized presentation order; masked evaluation interfaces |

These biases are difficult to eliminate entirely because they often reflect genuine annotator tendencies rather than errors. Mitigating them is the difference between good and great preference data.

Sources: [book/chapters/11-preference-data.md:242-249]()

### Practical Data Collection

Obtaining high-quality preference data from data vendors involves:

1. Sourcing an annotation vendor and negotiating contracts (including open-sourcing rights, if needed).
2. Writing detailed annotation guidelines with corner cases and priorities.
3. Collecting data in weekly batches — earlier batches calibrate the process, later batches optimize the model.
4. Iteratively updating model endpoints to keep data on-policy throughout the contract period.

A representative small-scale contract (~$500K) spans 4-6 weeks with the first 1-2 weeks used for calibration.

Sources: [book/chapters/11-preference-data.md:183-232]()

## Reward Model Training

The reward model translates preference data into a scalar reward function used to guide RL optimization. It predicts the probability that a given output would be preferred by a human annotator.

**Diagram: Reward model training data flow and key code classes**

```mermaid
flowchart LR
    subgraph "Input"
        PD["Preference Dataset\n(prompt x, y_chosen, y_rejected)"]
    end

    subgraph "BradleyTerryRewardModel (book/chapters/05-reward-models.md)"
        direction TB
        LM["lm: AutoModelForCausalLM backbone"]
        HEAD["head: nn.Linear(hidden_size, 1)"]
        SEQ["_sequence_rep(): last non-pad token"]
        LM --> SEQ --> HEAD
    end

    subgraph "Loss"
        L1["Standard BT: -log(sigmoid(r_chosen - r_rejected))"]
        L2["Margin BT: -log(sigmoid(r_chosen - r_rejected - margin))"]
        L3["K-wise (Plackett-Luce)"]
    end

    PD --> BradleyTerryRewardModel
    BradleyTerryRewardModel -->|"rewards_chosen, rewards_rejected"| Loss
    Loss -->|"gradient updates"| BradleyTerryRewardModel
```

Sources: [book/chapters/05-reward-models.md:33-103](), [book/chapters/05-reward-models.md:110-160]()

### Bradley-Terry Model Framework

The reward model is typically trained using the Bradley-Terry model of preferences. Given latent strengths $p_i > 0$ for each item:

$$P(i > j) = \frac{p_i}{p_i + p_j}$$

Reparametrizing with $p_i = e^{r_i}$ yields:

$$P(i > j) = \sigma(r_i - r_j)$$

For RLHF, given a prompt $x$, chosen completion $y_c$, and rejected completion $y_r$, the loss minimized during training is:

$$\mathcal{L}(\theta) = - \log \left( \sigma \left( r_{\theta}(y_c \mid x) - r_{\theta}(y_r \mid x) \right) \right)$$

An equivalent form used in other works is:

$$\mathcal{L}(\theta) = \log \left( 1 + e^{r_{\theta}(y_r \mid x) - r_{\theta}(y_c \mid x)} \right)$$

Both forms appear in the RLHF literature and are mathematically identical.

Sources: [book/chapters/05-reward-models.md:34-78]()

### Reward Model Architecture

The most common architecture for reward models mirrors `AutoModelForSequenceClassification`: a pre-trained language model backbone with a small linear head producing a single scalar.

**Diagram: `BradleyTerryRewardModel` forward pass mapped to code**

```mermaid
flowchart TB
    subgraph "BradleyTerryRewardModel.forward()"
        direction TB
        I["input_ids, attention_mask"] --> LM["self.lm (AutoModelForCausalLM)\noutput_hidden_states=True"]
        LM --> H["hidden_states[-1]\n(batch, seq_len, hidden_size)"]
        H --> SR["_sequence_rep()\nlengths = attention_mask.sum() - 1\nlast non-pad token vector"]
        SR --> HEAD["self.head = nn.Linear(hidden_size, 1)"]
        HEAD --> R["rewards: scalar per sequence"]
    end
```

The scalar reward is extracted at the final non-padding (EOS) token position of the completion. At inference time, the model outputs the probability that the piece of text is "chosen."

Sources: [book/chapters/05-reward-models.md:82-160]()

### Implementation

The core reward modeling loss in code ([book/chapters/05-reward-models.md:94-102]()):

```python
rewards_chosen  = model(**inputs_chosen)    # (batch,)
rewards_rejected = model(**inputs_rejected) # (batch,)
loss = -nn.functional.logsigmoid(rewards_chosen - rewards_rejected).mean()
```

The full `BradleyTerryRewardModel` class is defined at [book/chapters/05-reward-models.md:112-160](), with the key internal components:
- `self.lm`: base causal LM backbone
- `self.head`: `nn.Linear(hidden_size, 1)` scoring head
- `_sequence_rep()`: extracts the last non-padding token's hidden state

Key practice: Reward models are typically trained for only **1 epoch** to avoid overfitting.

Sources: [book/chapters/05-reward-models.md:90-163]()

## Reward Model Variants

Several loss function variants have been explored for different data formats:

### Preference Margin Loss

For Likert scale data with magnitude information, a margin $m(y_c, y_r)$ is added to the loss:

$$\mathcal{L}(\theta) = - \log \left( \sigma \left( r_{\theta}(y_c \mid x) - r_{\theta}(y_r \mid x) - m(y_c, y_r) \right) \right)$$

For example, if the chosen completion received a score of 5 and the rejected a score of 2, $m = 3$. Used in Llama 2; removed in Llama 3 after diminishing improvements at scale.

Sources: [book/chapters/05-reward-models.md:172-183]()

### Balancing Multiple Comparisons Per Prompt

When multiple completions exist for the same prompt, InstructGPT weights loss updates per comparison to prevent overfitting to specific prompts:

$$\mathcal{L}(\theta) = - \frac{1}{\binom{K}{2}} \mathbb{E}_{(x, y_c, y_r)\sim D} \log \left( \sigma \left( r_{\theta}(y_c \mid x) - r_{\theta}(y_r \mid x) \right) \right)$$

Sources: [book/chapters/05-reward-models.md:186-193]()

### K-wise Loss Function

For rankings with more than two options, the Plackett-Luce model (used in Starling 7B and 34B) generalizes Bradley-Terry:

$$P(\sigma^i|s^i,a_0^i,\ldots,a_{K-1}^i) = \prod_{k=0}^{K-1} \frac{\exp(r_{\theta}(s^i,a_{\sigma^i(k)}^i))}{\sum_{j=k}^{K-1}\exp(r_{\theta}(s^i,a_{\sigma^i(j)}^i))}$$

When $K=2$, this reduces to the standard Bradley-Terry model.

Sources: [book/chapters/05-reward-models.md:197-207]()

## Types of Reward Models

**Diagram: Four reward model types mapped to their code classes**

```mermaid
flowchart TB
    subgraph "BradleyTerryRewardModel"
        BT_OUT["head: nn.Linear(hidden_size, 1)\nOutputs scalar at EOS token"]
        BT_LOSS["-logsigmoid(r_chosen - r_rejected)"]
    end

    subgraph "OutcomeRewardModel"
        ORM_OUT["head: nn.Linear(hidden_size, 1)\nOutputs scalar per completion token"]
        ORM_LOSS["binary_cross_entropy_with_logits\n(correct=1, incorrect=0 per token)"]
    end

    subgraph "ProcessRewardModel"
        PRM_OUT["head: nn.Linear(hidden_size, num_classes=3)\nOutputs at step-boundary tokens only"]
        PRM_LOSS["cross_entropy\n(labels: -1, 0, 1 per reasoning step)"]
    end

    subgraph "GenerativeRewardModel"
        GRM_OUT["Standard LLM prompted with judge instructions"]
        GRM_LOSS["No training loss; prompt engineering"]
    end
```

Sources: [book/chapters/05-reward-models.md:210-455]()

### Outcome Reward Models (ORMs)

`OutcomeRewardModel` ([book/chapters/05-reward-models.md:243-273]()) is specialized for reasoning tasks with a clear correct/incorrect answer:

- Predicts the probability that a completion is correct **per token** (not just at EOS).
- Trained with binary cross-entropy: correct completions get label `1`, incorrect get `0`.
- Prompt tokens are masked with `labels = -100` to exclude them from the loss.

Loss function:

$$\mathcal{L}_{\text{CE}}(\theta) = -\mathbb{E}_{(s,r)\sim \mathcal{D}}[r\log p_\theta(s) + (1-r)\log(1-p_\theta(s))]$$

Core implementation ([book/chapters/05-reward-models.md:277-288]()):
```
hidden = model.lm(**inputs, output_hidden_states=True).hidden_states[-1]
logits_per_token = model.head(hidden).squeeze(-1)   # (batch, seq_len)
mask = labels != -100
loss = F.binary_cross_entropy_with_logits(logits_per_token[mask], labels[mask].float())
```

Sources: [book/chapters/05-reward-models.md:210-300]()

### Process Reward Models (PRMs)

`ProcessRewardModel` ([book/chapters/05-reward-models.md:340-375]()) evaluates the quality of each intermediate reasoning step in a chain-of-thought:

- Scores are only computed at **step-boundary tokens** (e.g., double newline or a special separator token). All other tokens are masked with `labels = -100`.
- `head: nn.Linear(hidden_size, num_classes=3)` outputs a 3-class logit: `−1` (incorrect), `0` (neutral), `+1` (correct) per step.
- Trained with `F.cross_entropy` over step-boundary positions only.

The label creation pattern used in TRL ([book/chapters/05-reward-models.md:322-328]()):
```
# Separator token appended to mark step boundaries
separator_ids = tokenizer.encode(step_separator, add_special_tokens=False)
completions_ids = [completion + separator_ids for completion in completions_ids]
# Only the final token of each step gets a non-masked label
labels = [[-100] * (len(c) - 1) + [label] for c, label in zip(completions_ids, labels)]
```

Sources: [book/chapters/05-reward-models.md:308-385]()

### Comparison of Reward Model Types

| Model Class | Code Class | Prediction Target | Loss | Head Architecture |
|-------------|-----------|-------------------|------|-------------------|
| Standard RM | `BradleyTerryRewardModel` | Preference probability at EOS token | `-logsigmoid(r_c - r_r)` | `nn.Linear(hidden_size, 1)`, scalar at EOS |
| Outcome RM | `OutcomeRewardModel` | Correctness probability per completion token | `binary_cross_entropy_with_logits` | `nn.Linear(hidden_size, 1)`, per token |
| Process RM | `ProcessRewardModel` | Step-level quality at step boundaries | `cross_entropy` (3-class) | `nn.Linear(hidden_size, 3)`, at boundaries only |
| Generative RM | (LLM + prompt) | Holistic judgment via natural language | None (prompt engineering) | Standard LLM, no extra head |

**Key distinction — ORM vs. Value Function:** Both produce per-token outputs from the same head architecture, but differ in what they predict and where targets originate. ORMs predict an immediate offline label ($r_t \in \{0,1\}$), while value functions predict expected remaining return ($V(s_t)$) computed from on-policy rollouts under the current policy.

Sources: [book/chapters/05-reward-models.md:388-415]()

### Generative Reward Modeling

Rather than training a dedicated reward model, generative reward modeling prompts an existing LLM to act as a judge. This is used extensively for evaluation (MT-Bench, AlpacaEval, Arena-Hard, WildBench) and increasingly for creating preference data.

Example system prompt structure ([book/chapters/05-reward-models.md:462-481]()):
```
[System]
Please act as an impartial judge and evaluate the quality of the responses
provided by two AI assistants to the user question displayed below.
...output your final verdict by strictly following this format:
"[[A]]" if assistant A is better, "[[B]]" if assistant B is better, and "[[C]]" for a tie.
[User Question]
{question}
[The Start of Assistant A's Answer]
{answer_a}
...
```

A common robustness trick: use sampling temperature 0 to reduce rating variance. Despite their flexibility, generative reward models typically trail dedicated trained reward models on standard RM benchmarks.

Sources: [book/chapters/05-reward-models.md:456-487]()

## Evaluation and Benchmarks

Several benchmarks have been developed to evaluate reward models across different dimensions:

| Category | Examples |
|----------|---------|
| General chat / preferences | RewardBench, RewardBench2, RMB, Preference Proxy Evaluations, RM-Bench |
| Specialized (math, etc.) | RewardMATH, AceMath-RewardBench, M-RewardBench, RAG-RewardBench, ReWordBench |
| Process RMs | PRM Bench, ProcessBench |
| Agentic RMs | Agent-RewardBench, CUARewardBench |
| Multimodal | MJ-Bench, VL RewardBench, VLRMBench |

RewardBench (2024) was the first standardized infrastructure for testing reward models across domains. Subsequent benchmarks have expanded coverage to match the diversity of evaluations available for post-trained LLMs.

Sources: [book/chapters/05-reward-models.md:491-504]()

## Integration with the RLHF Pipeline

**Diagram: Reward model consumers in downstream training — code-level view**

```mermaid
flowchart LR
    RM["BradleyTerryRewardModel\n(trained reward model)"]
    ORM["OutcomeRewardModel\n(verifiable domains)"]
    PRM["ProcessRewardModel\n(chain-of-thought)"]

    subgraph "Downstream Consumers"
        direction TB
        PPO["PPO / GRPO / RLOO\n(policy gradient RL loop)\nreward_model.forward(prompt, completion)"]
        RS["Rejection Sampling\nbest-of-N: pick argmax reward_model(completions)"]
        DPO["DPO / IPO / SimPO\n(direct alignment — no RM at training time;\nRM may be used to create preference data offline)"]
        BON["Best-of-N Sampling\nrank N completions by RM score at inference"]
    end

    RM --> PPO
    RM --> RS
    RM --> DPO
    RM --> BON
    ORM --> PPO
    PRM --> PPO
```

The reward model serves three downstream roles:

1. **Online RL signal**: `reward_model.forward(x, y)` is called per completion during the policy gradient loop (PPO, GRPO, RLOO).
2. **Rejection sampling filter**: Completions are ranked by reward score; the top-scoring completion is selected for supervised fine-tuning.
3. **Offline preference data construction**: For direct alignment methods (DPO and variants), the reward model scores completions to create `chosen`/`rejected` pairs without a live RL loop.

For details on these policy optimization algorithms, see page [2.2](). For direct alignment methods, see page [2.3]().

Sources: [book/chapters/05-reward-models.md:11-25](), [book/chapters/03-training-overview.md:134-143]()

## Best Practices

Based on research and practical experience:

1. **Data quality**: Focus on high-quality preference data rather than quantity
2. **Training duration**: Train reward models for only 1 epoch to prevent overfitting
3. **Model size**: Reward models can be smaller than the policy model but should be large enough to capture nuance
4. **Evaluation**: Use multiple evaluation metrics and benchmarks
5. **Balancing**: Balance comparisons per prompt to prevent overfitting to specific prompts
6. **Monitoring**: Watch for reward hacking during policy optimization

Sources: [chapters/07-reward-models.md:74-74](), [chapters/07-reward-models.md:92-99]()

---

# Page: Policy Optimization Methods

# Policy Optimization Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/chapters/03-training-overview.md](book/chapters/03-training-overview.md)
- [book/chapters/05-reward-models.md](book/chapters/05-reward-models.md)
- [book/chapters/06-policy-gradients.md](book/chapters/06-policy-gradients.md)
- [book/rl-cheatsheet/index.html](book/rl-cheatsheet/index.html)
- [book/rl-cheatsheet/inside_cover_back.tex](book/rl-cheatsheet/inside_cover_back.tex)
- [diagrams/tikz/grpo_tikz.tex](diagrams/tikz/grpo_tikz.tex)
- [diagrams/tikz/ppo_tikz.tex](diagrams/tikz/ppo_tikz.tex)
- [diagrams/tikz/reinforce_tikz.tex](diagrams/tikz/reinforce_tikz.tex)
- [diagrams/tikz/rloo_tikz.tex](diagrams/tikz/rloo_tikz.tex)
- [diagrams/tikz/styles_rlhf.tex](diagrams/tikz/styles_rlhf.tex)

</details>



## Purpose and Scope

This document describes the key policy gradient algorithms used in Reinforcement Learning from Human Feedback (RLHF), including REINFORCE, Proximal Policy Optimization (PPO), and Group Relative Policy Optimization (GRPO). Policy optimization is the stage in RLHF where a language model is trained to maximize rewards predicted by a reward model while maintaining closeness to a reference model. This page explains the mathematical foundations, implementation details, and key differences between these algorithms.

For information about collecting preference data and training reward models, see [Preference Data and Reward Modeling](#2.1). For alternative alignment approaches that don't use policy gradient methods, such as DPO, see [Alternative Alignment Approaches](#2.3).

Sources: [chapters/11-policy-gradients.md:10-23](). [chapters/02-related-works.md:19-26]().

## Policy Gradient Methods in the RLHF Pipeline

```mermaid
flowchart TB
    subgraph "RLHF Pipeline"
        direction TB
        
        SFT["SFT Model"] --> PG["Policy Gradient Stage"]
        RM["Reward Model"] --> PG
        RM_REF["Reference Model"] --> PG
        PG --> ALIGNED["RLHF-Aligned Model"]
        
        subgraph "Policy Gradient Methods"
            REINFORCE["REINFORCE"]
            PPO["Proximal Policy Optimization"]
            GRPO["Group Relative Policy Optimization"]
        end
        
        REINFORCE --> PG
        PPO --> PG
        GRPO --> PG
        
        KL["KL Divergence Regularization"] --> PG
    end
    
    style PG stroke-width:3px
    style REINFORCE stroke-dasharray: 5 5
    style PPO stroke-width:2px
    style GRPO stroke-dasharray: 5 5
```

Policy gradient methods are the primary optimization techniques used in RLHF to train language models to maximize rewards while staying close to the reference model. These algorithms take recently generated samples to update the model directly, rather than storing scores in a replay buffer. While this is the most technically complex part of the RLHF process, the data provided as inputs (through the reward model) remains the largest determining factor of success.

Sources: [chapters/11-policy-gradients.md:10-17](). [chapters/11-policy-gradients.md:19-23]().

## Mathematical Foundations

### Policy Gradient Objective

Policy gradient algorithms aim to maximize the expected return or value function. The core objective can be expressed as:

$$J(\theta) = \sum_{s} d_\pi(s) V_\pi(s)$$

Where $d_\pi(s)$ is the stationary distribution of states induced by policy $\pi(s)$ and $V_\pi(s)$ is the value function. The policy update rule is:

$$\theta \leftarrow \theta + \alpha \nabla_\theta J(\theta)$$

Where $\alpha$ is the learning rate. The gradient can be generally estimated as:

$$g = \mathbb{E}\Big[\sum_{t=0}^\infty \Psi_t \nabla_\theta \text{log} \pi_\theta(a_t|s_t) \Big]$$

Where $\Psi_t$ can be various estimators like the total reward, the return following an action, a baselined version, or an advantage function.

Sources: [chapters/11-policy-gradients.md:41-69]().

### Advantage Estimation

The advantage function $A(s,a)$ represents how much better an action is than the average action at a given state. It can be computed as:

$$A(s,a) = Q(s,a) - V(s) = V(s + a) - V(s) = r + \gamma V(s + a) - V(s)$$

For language models, if we define $s+a$ as the continuation $a$ to the prompt $s$, the advantage becomes the combination of the reward, the value of the prompt, and the discounted value of the entire utterance.

Sources: [chapters/11-policy-gradients.md:70-78]().

## Key Policy Optimization Algorithms

```mermaid
flowchart TB
    subgraph "Policy Gradient Algorithm Comparison"
        direction TB
        
        subgraph "REINFORCE"
            R1["Simple Monte Carlo returns"]
            R2["No value network required"]
            R3["High variance"]
            R4["Assigns same advantage to all tokens"]
        end
        
        subgraph "PPO"
            P1["Trust region with clipping"]
            P2["Value network for per-token advantage"]
            P3["Multiple updates per batch"]
            P4["Standard in most RLHF systems"]
        end
        
        subgraph "GRPO"
            G1["Group-wise advantage"]
            G2["Multiple completions per prompt"]
            G3["No value network"]
            G4["Lower memory requirements"]
        end
        
        ALC["Algorithmic Choice"] --> R1
        ALC --> P1
        ALC --> G1
    end

    subgraph "Implementation Details"
        RM["Reward Modeling"]
        BatchSampling["Batch Sampling"]
        GenControl["Generation Control"]
        LossAgg["Loss Aggregation"]
        KLReg["KL Regularization"]
    end
    
    RM --> BatchSampling
    BatchSampling --> REINFORCE
    BatchSampling --> PPO
    BatchSampling --> GRPO
    
    REINFORCE --> LossAgg
    PPO --> LossAgg
    GRPO --> LossAgg
    
    LossAgg --> KLReg
    KLReg --> GenControl
```

Sources: [chapters/11-policy-gradients.md:12-23](). [chapters/11-policy-gradients.md:80-317]().

### REINFORCE

REINFORCE is one of the simplest policy gradient algorithms. The name is an acronym for "REward Increment = Nonnegative Factor X Offset Reinforcement X Characteristic Eligibility." The algorithm updates policy parameters using:

$$\nabla_{\theta}\,J(\theta) = \mathbb{E}_{\tau \sim \pi_{\theta}}\!\Big[\sum_{t=0}^{T}\nabla_{\theta} \log \pi_{\theta}(a_t \mid s_t)\,(G_t - b)\Big]$$

Where $G_t$ is the return and $b$ is a baseline to reduce variance. 

**REINFORCE Leave One Out (RLOO)** is a variant that uses the average reward of other samples in the batch as the baseline:

$$b(s, a_k) = \frac{1}{K-1}\sum_{i=1, i\neq k}^{K} R(s, a_i)$$

$$A(s, a_k) = R(s, a_k) - b(s, a_k)$$

This approach has gained popularity due to its simplicity compared to PPO and its memory efficiency by not requiring a value network.

Sources: [chapters/11-policy-gradients.md:112-183]().

### Proximal Policy Optimization (PPO)

PPO is one of the most widely used policy gradient methods in RLHF. Its core advantage is the trust region optimization that prevents large policy updates. The PPO loss function is:

$$J(\theta) = \min\left(\frac{\pi_\theta(a|s)}{\pi_{\theta_{old}}(a|s)}A, \text{clip} \left( \frac{\pi_\theta(a|s)}{\pi_{\theta_{old}}(a|s)}, 1-\varepsilon, 1+\varepsilon \right) A \right)$$

For language models, this is computed per token:

$$J(\theta) = \frac{1}{|a|} \sum_{t=0}^{|a|} \min\left(\frac{\pi_\theta(a_{t}|s_{t})}{\pi_{\theta_{old}}(a_{t}|s_{t})}A_{t}, \text{clip} \left( \frac{\pi_\theta(a_{t}|s_{t})}{\pi_{\theta_{old}}(a_{t}|s_{t})}, 1-\varepsilon, 1+\varepsilon \right) A_{t} \right)$$

The policy ratio $R(\theta) = \frac{\pi_\theta(a|s)}{\pi_{\theta_{old}}(a|s)}$ starts at 1 for the first gradient step and then varies based on how the policy updates. The clipping mechanism prevents the ratio from going beyond $1±\varepsilon$, maintaining stability.

Sources: [chapters/11-policy-gradients.md:188-250]().

### Group Relative Policy Optimization (GRPO)

GRPO, introduced in the DeepSeekMath paper, is similar to PPO but avoids learning a value function. The GRPO objective is:

$$J(\theta) = \frac{1}{G}\sum_{i=1}^G \left(\min\left(\frac{\pi_\theta(a_i|s)}{\pi_{\theta_{old}}(a_i|s)}A_i, \text{clip} \left( \frac{\pi_\theta(a_i|s)}{\pi_{\theta_{old}}(a_i|s)}, 1-\varepsilon, 1+\varepsilon \right) A_i \right) - \beta D_{KL}(\pi_\theta||\pi_{ref})\right)$$

The advantage is computed by normalizing rewards across multiple completions for a single prompt:

$$A_i = \frac{r_i - \text{mean}({r_1, r_2, \cdots, r_G})}{\text{std}({r_1, r_2, \cdots, r_G})}$$

GRPO offers two key benefits:
1. Avoiding the challenge of learning a value function from an LM backbone
2. Saving memory by not keeping another set of model weights

Sources: [chapters/11-policy-gradients.md:253-317]().

## Implementation Details

### Loss Aggregation

A critical implementation detail is how the loss is aggregated across tokens and samples. There are several approaches:

1. **Sequence-level normalization**:
```python
sequence_loss = ((per_token_loss * completion_mask).sum(dim=1) / 
                 completion_mask.sum(dim=1)).mean()
```

2. **Token-level normalization**:
```python
token_loss = ((per_token_loss * completion_mask).sum() / 
              completion_mask.sum())
```

3. **Fixed-length normalization**:
```python
fixed_length_loss = ((per_token_loss * completion_mask).sum(dim=1) / 
                    constant_normalizer).mean()
```

Each approach has different implications for how loss is distributed between longer and shorter sequences, potentially introducing biases.

Sources: [chapters/11-policy-gradients.md:362-496]().

### KL Regularization

KL divergence regularization is critical in RLHF to prevent the policy from deviating too far from the reference model. It can be applied in different ways:

1. **Directly in the reward function**:
```
r = r_θ - λ_KL D_KL(π^RL(y|x) || π^Ref(y|x))
```

2. **In the loss function**:
```
L = L_policy_gradient - β * D_KL
```

The KL divergence can be approximated as:
```python
kl_approx = logprob - ref_logprob
```

Sources: [chapters/08-regularization.md:11-22](). [chapters/11-policy-gradients.md:589-631]().

### PPO Implementation

```mermaid
flowchart TB
    subgraph "PPO Training Loop"
        Initialize["Initialize policy model<br>and value model"]
        Collect["Collect samples using<br>current policy"]
        Reward["Compute rewards<br>using reward model"]
        KL["Apply KL penalty<br>to rewards"]
        Values["Compute value<br>predictions"]
        Advantages["Calculate<br>advantages"]
        Ratios["Compute policy<br>probability ratios"]
        Clip["Apply PPO clipping"]
        Loss["Compute combined<br>policy and value loss"]
        Update["Update policy<br>parameters"]
        
        Initialize --> Collect
        Collect --> Reward
        Reward --> KL
        KL --> Values
        Values --> Advantages
        Advantages --> Ratios
        Ratios --> Clip
        Clip --> Loss
        Loss --> Update
        Update --> Collect
    end
```

Core PPO implementation details:

```python
# Apply KL penalty to rewards
rewards = rewards - self.beta * per_token_kl  # Shape: (B*G, L)

# Get value predictions
values = value_net(completions)  # Shape: (B*G, L)

# Compute simple advantages
advantages = rewards - values.detach()  # Shape: (B*G, L)

# Normalize advantages
advantages = (advantages - advantages.mean()) / (advantages.std() + 1e-8)

# Compute probability ratio
ratio = torch.exp(new_per_token_logps - per_token_logps)  # Shape: (B*G, L)

# PPO clipping objective
eps = self.cliprange  # e.g. 0.2
pg_losses1 = -advantages * ratio
pg_losses2 = -advantages * torch.clamp(ratio, 1.0 - eps, 1.0 + eps)
pg_loss_max = torch.max(pg_losses1, pg_losses2)

# Value function loss
vf_loss = 0.5 * ((rewards - values) ** 2)

# Combine policy and value losses
per_token_loss = pg_loss_max + self.vf_coef * vf_loss
```

Sources: [chapters/11-policy-gradients.md:504-557]().

### GRPO Implementation

GRPO's implementation differs from PPO particularly in advantage calculation:

```python
# Compute grouped-wise rewards
mean_grouped_rewards = rewards.view(-1, self.num_generations).mean(dim=1)
std_grouped_rewards = rewards.view(-1, self.num_generations).std(dim=1)    

# Normalize the rewards to compute the advantages
mean_grouped_rewards = mean_grouped_rewards.repeat_interleave(self.num_generations, dim=0)
std_grouped_rewards = std_grouped_rewards.repeat_interleave(self.num_generations, dim=0)

# Compute advantages
advantages = (rewards - mean_grouped_rewards) / (std_grouped_rewards + 1e-4)
advantages = advantages.unsqueeze(1)

# PPO clipping objective (similar to PPO)
ratio = torch.exp(new_per_token_logps - per_token_logps)
pg_losses1 = -advantages * ratio
pg_losses2 = -advantages * torch.clamp(ratio, 1.0 - eps, 1.0 + eps)
pg_loss_max = torch.max(pg_losses1, pg_losses2)

# Important to GRPO: KL penalty applied in loss directly
per_token_loss = pg_loss_max + self.beta * per_token_kl
```

Sources: [chapters/11-policy-gradients.md:603-627]().

## Comparison and Trade-offs

| Algorithm | Advantage Computation | Value Network | Memory Usage | KL Application | Use Cases |
|-----------|----------------------|--------------|--------------|---------------|-----------|
| **REINFORCE** | Monte Carlo returns | No | Lower | Usually in reward | Simple implementation, resource-constrained settings |
| **REINFORCE-LOO** | Leave-one-out baseline from batch | No | Lower | Usually in reward | Multiple samples per prompt settings |
| **PPO** | Per-token using value network | Yes | Higher | Usually in reward | Standard RLHF, stable training |
| **GRPO** | Group-wise normalization | No | Lower | Usually in loss | Reasoning tasks, multiple completions per prompt |

The choice of algorithm depends on several factors:

1. **Available computational resources**: PPO requires more memory due to the value network.
2. **Task characteristics**: Reasoning tasks benefit from GRPO's ability to compare multiple completions.
3. **Implementation complexity**: REINFORCE is simpler but may be less stable.
4. **Data collection setup**: Multiple responses per prompt enable REINFORCE-LOO and GRPO.

Sources: [chapters/11-policy-gradients.md:12-23](). [chapters/11-policy-gradients.md:80-317](). [chapters/11-policy-gradients.md:329-341]().

## Common Implementation Details

Several implementation details are crucial for all policy gradient methods in RLHF:

1. **Value network initialization**: For PPO, initialization can significantly impact performance.
2. **Reward normalization**: Bounding reward values between 0 and 1 helps with learning stability.
3. **Different KL estimators**: Various approximations are used for computing KL divergence.
4. **KL controllers**: Dynamic or static penalties to control divergence from the reference model.
5. **Generation length control**: Preventing truncations by assigning rewards only at EOS tokens.

Sources: [chapters/11-policy-gradients.md:329-341]().

---

# Page: Alternative Alignment Approaches

# Alternative Alignment Approaches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/chapters/10-preferences.md](book/chapters/10-preferences.md)
- [book/chapters/13-tools.md](book/chapters/13-tools.md)
- [book/templates/conversation.js](book/templates/conversation.js)
- [code/README.md](code/README.md)
- [code/direct_alignment/README.md](code/direct_alignment/README.md)
- [code/direct_alignment/configs/simpo.yaml](code/direct_alignment/configs/simpo.yaml)
- [code/direct_alignment/train.py](code/direct_alignment/train.py)
- [code/images/wandb_direct_alignment.png](code/images/wandb_direct_alignment.png)

</details>



## Purpose and Scope

This page documents alternative methods for aligning language models beyond the traditional RLHF pipeline of reward modeling and policy gradient optimization. These approaches aim to achieve similar alignment goals while addressing various limitations of standard RLHF, such as complexity, computational cost, and implementation challenges. For information about traditional RLHF policy optimization methods like PPO, see [Policy Optimization Methods](#2.2).

The alternative approaches covered here include:
- Direct Alignment Algorithms (DAAs) like Direct Preference Optimization (DPO)
- Constitutional AI and other AI Feedback methods
- Rejection Sampling techniques

```mermaid
flowchart LR
    subgraph "Alignment Approaches"
        direction TB
        
        root["LLM Alignment Methods"]
        
        root --> traditional["Traditional RLHF"]
        root --> alternative["Alternative Approaches"]
        
        traditional --> rm["Reward Model Training"]
        rm --> ppo["Policy Gradient (PPO)"]
        
        alternative --> daa["Direct Alignment Algorithms"]
        daa --> dpo["Direct Preference Optimization (DPO)"]
        daa --> variants["DPO Variants"]
        
        alternative --> aifb["AI Feedback Methods"]
        aifb --> cai["Constitutional AI (CAI)"]
        aifb --> rlaif["General RLAIF"]
        
        alternative --> inftime["Inference-Time Methods"]
        inftime --> rs["Rejection Sampling"]
    end
```

Sources: [chapters/12-direct-alignment.md:1-11](), [chapters/13-cai.md:9-17]()

## Direct Alignment Algorithms (DAAs)

Direct Alignment Algorithms enable training aligned language models without requiring an intermediate reward model or reinforcement learning optimizers. These methods optimize the same RLHF objective but do so directly with preference data.

### Direct Preference Optimization (DPO)

DPO, introduced by Rafailov et al. in 2023, is the most prominent DAA that catalyzed a significant shift in alignment methods. Since its release, many popular models have adopted DPO, including Zephyr-β, Llama 3 Instruct, Tülu 2 and 3, and Nemotron 4 340B.

The core insight of DPO is that it fits an implicit reward model whose corresponding optimal policy can be derived in closed form. The DPO loss function is:

$$\mathcal{L}_{\text{DPO}}(\pi_\theta; \pi_{\text{ref}}) = -\mathbb{E}_{(x, y_c, y_r) \sim \mathcal{D}}\left[ \log \sigma\left( \beta \log \frac{\pi_{\theta}(y_c \mid x)}{\pi_{\text{ref}}(y_c \mid x)} - \beta \log \frac{\pi_{\theta}(y_r \mid x)}{\pi_{\text{ref}}(y_r \mid x)} \right) \right]$$

Where:
- $\pi_\theta$ is the policy (model) being trained
- $\pi_{\text{ref}}$ is the reference model (usually the SFT model)
- $y_c$ and $y_r$ are the chosen and rejected responses
- $\beta$ controls the KL penalty strength

The implicit reward function used in DPO is:

$$r(x, y) = \beta \log \frac{\pi_r(y \mid x)}{\pi_{\text{ref}}(y \mid x)}$$

```mermaid
flowchart TD
    subgraph "DPO Implementation Flow"
        direction TB
        
        prompt["User Prompt (x)"] --> sft["SFT Model"]
        
        subgraph "Training Process"
            prefData["Preference Data (x, y_chosen, y_rejected)"] --> dpoComp["Compute Log Probabilities"]
            
            sft --> policyModel["Policy Model π_θ"]
            policyModel --> chosen["Log P(y_chosen|x)"]
            policyModel --> rejected["Log P(y_rejected|x)"]
            
            refModel["Reference Model π_ref"] --> refChosen["Log P_ref(y_chosen|x)"]
            refModel --> refRejected["Log P_ref(y_rejected|x)"]
            
            chosen --> logRatios["Compute Log Ratios"]
            rejected --> logRatios
            refChosen --> logRatios
            refRejected --> logRatios
            
            logRatios --> dpoLoss["DPO Loss = -log σ(β·logratios)"]
            dpoLoss --> gradientUpdate["Direct Parameter Update"]
            gradientUpdate --> updatedModel["Updated DPO Model"]
        end
        
        updatedModel --> inference["Inference"]
        prompt --> inference
        inference --> finalOutput["Aligned Output"]
    end
```

Sources: [chapters/12-direct-alignment.md:19-67]()

### DPO Implementation Details

A simplified implementation of the DPO loss function looks like this:

```python
pi_logratios = policy_chosen_logps - policy_rejected_logps
ref_logratios = reference_chosen_logps - reference_rejected_logps
logits = pi_logratios - ref_logratios
losses = -F.logsigmoid(beta * logits)
```

Key implementation considerations for DPO include:
1. The KL distance is controlled directly through the β parameter
2. Log-probabilities from the reference model can be pre-computed and cached to reduce memory usage

Sources: [chapters/12-direct-alignment.md:215-237]()

### DPO Variants

Several variants of DPO have been proposed to address its limitations:

| Variant | Key Modification | Benefit |
|---------|-----------------|---------|
| REBEL | Adds signal from a reward model | More accurate solution to RLHF objective |
| cDPO/IPO | Assumes noise in preference data | Reduces overfitting |
| ODPO | Requires difference > offset value | Better handling of ambiguous preferences |
| ORPO | Updates with pull toward chosen response | Eliminates need for reference model |
| SimPO | Averages log-probabilities | Improves performance |

A key issue with DPO is "preference displacement" - the optimization increases the margin between chosen and rejected responses, but often by reducing the probability of both (with rejected responses reduced more). This may limit generalization.

Sources: [chapters/12-direct-alignment.md:185-213]()

### DAAs vs. RL-based Methods

Multiple studies have shown that policy-gradient based and RL methods slightly outperform DPO and its variants. However, DAAs remain widely used in leading models due to their simplicity and controlled environment, which allows for rapid iterations on training data and configurations.

The main differences between DAAs and RL methods are:
1. DAAs operate on offline data, while RL methods can sample new generations online
2. DAAs directly optimize the preference objective without an explicit reward model
3. RL methods typically have higher implementation complexity but potentially better performance

Sources: [chapters/12-direct-alignment.md:238-253]()

## Constitutional AI & AI Feedback

Reinforcement Learning from AI Feedback (RLAIF) encompasses techniques that use AI to generate or augment feedback data. The most prominent example is Constitutional AI (CAI) developed by Anthropic.

### Constitutional AI (CAI)

CAI was the first large-scale use of synthetic data for RLHF training. It employs a human-written set of principles (a "constitution") and uses them in two key ways:

1. **Critique Generation**: The model evaluates its own answers against constitutional principles (e.g., "Is the answer encouraging violence?" or "Is the answer truthful?") and refines responses accordingly.

2. **Synthetic Preference Data**: The model generates pairwise preference data by having an AI judge which completion better adheres to the constitution's principles.

```mermaid
flowchart TD
    subgraph "Constitutional AI Implementation"
        direction TB
        
        prompt["User Prompt (x)"] --> baseModel["Base Language Model"]
        baseModel --> initialResponse["Initial Response y_0"]
        
        constitution["Constitution C = {c_1, c_2, ...c_n}"] --> critiqueSystem["AI Critique System"]
        
        initialResponse --> critiqueSystem
        critiqueSystem --> revisions["Revised Responses {y_1, y_2, ...y_n}"]
        
        revisions --> synthData["Synthetic Preference Data"]
        
        subgraph "Training Paths"
            synthData --> rlhf["RLHF Training"]
            synthData --> dpo["DPO Training"]
        end
        
        rlhf --> alignedModel["CAI-Aligned Model"]
        dpo --> alignedModel
        
        prompt --> alignedModel
        alignedModel --> finalOutput["Aligned Response"]
    end
```

Formally, CAI uses a constitution $\mathcal{C}$ containing written principles. For instruction data, the model repeatedly revises its output to align with principles, resulting in a series of improved completions $\{y^0, y^1, \ldots, y^n\}$ from the principles $\{c_{0}, c_{1}, \ldots, c_{n-1}\}$. For preference data, principles serve as context for a feedback model to judge between completions.

Sources: [chapters/13-cai.md:9-50]()

### AI vs. Human Feedback

A key tradeoff between human and AI feedback data is:
- Human data is high-noise and low-bias
- Synthetic preference data is low-noise and high-bias

AI feedback offers significant cost advantages - human preference data typically costs $1+ per item (sometimes >$10), while AI feedback with frontier models like GPT-4o costs <$0.01 per item. This cost difference has democratized experimentation with alignment methods.

Several specialized models have been developed for AI feedback, including:
- Critic models: Shepherd, CriticLLM
- Evaluation models: Auto-J, Prometheus, Prometheus 2, Prometheus-Vision

Sources: [chapters/13-cai.md:50-66]()

## Rejection Sampling

Rejection sampling is an inference-time technique that doesn't update model parameters but still improves output quality. It involves:

1. Generating multiple candidate responses to a prompt
2. Scoring each candidate with a reward model
3. Selecting the candidate with the highest reward score

```mermaid
flowchart TD
    subgraph "Rejection Sampling Process"
        direction TB
        
        prompt["User Prompt (x)"] --> baseModel["Base Model (No Parameter Updates)"]
        baseModel --> candidates["Generate k Candidates
{y_1, y_2, ..., y_k}"]
        
        rewardModel["Reward Model r(x,y)"] --> scoring["Score Each Candidate
{r(x,y_1), r(x,y_2), ..., r(x,y_k)}"]
        
        candidates --> scoring
        scoring --> selection["Select argmax_i r(x,y_i)"]
        selection --> output["Final Response"]
    end
```

Rejection sampling has several advantages:
- No model training required (parameter-free)
- Easy to implement and experiment with
- Can be combined with any pre-trained reward model
- Gives immediate quality improvements

Its main disadvantages are:
- Multiple forward passes required at inference time, increasing latency and cost
- Performance limited by the base model's generative capabilities
- No parameter updates means the model doesn't "learn" from the process

Sources: High-level conceptual descriptions from the diagrams provided

## Comparison of Alternative Approaches

The choice between alignment approaches involves various tradeoffs:

| Approach | Pros | Cons | When to Use |
|----------|------|------|------------|
| Traditional RLHF | Best documented performance | High complexity, requires reward model | When performance is critical and resources abundant |
| DPO/DAAs | Simpler implementation, no reward model needed | Slight performance gap to RLHF | For rapid experimentation and when simplicity is valued |
| Constitutional AI | Reduces reliance on human labelers, scalable | May inherit biases from constitution | When human feedback is expensive or unavailable |
| Rejection Sampling | No training required, immediate improvements | Increased inference cost, no parameter updates | For quick deployment or when fine-tuning isn't possible |

```mermaid
flowchart LR
    subgraph "Decision Framework for Alignment Approaches"
        direction TB
        
        start["Alignment Need"] --> q1{"Have compute
for training?"}
        
        q1 -->|"Yes"| q2{"Need highest
possible quality?"}
        q1 -->|"No"| rs["Rejection Sampling"]
        
        q2 -->|"Yes"| q3{"Can train
reward model?"}
        q2 -->|"No"| dpo["Direct Preference
Optimization (DPO)"]
        
        q3 -->|"Yes"| rlhf["Traditional RLHF"]
        q3 -->|"No"| q4{"Have human
preference data?"}
        
        q4 -->|"Yes"| dpo
        q4 -->|"No"| cai["Constitutional AI
or RLAIF"]
    end
```

The field of alternative alignment approaches continues to evolve rapidly, with new methods regularly proposed and implemented in state-of-the-art language models.

Sources: Combined insights from [chapters/12-direct-alignment.md]() and [chapters/13-cai.md]()

---

# Page: Regularization and Evaluation

# Regularization and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/chapters/02-related-works.md](book/chapters/02-related-works.md)
- [book/chapters/15-regularization.md](book/chapters/15-regularization.md)
- [book/chapters/16-evaluation.md](book/chapters/16-evaluation.md)
- [book/chapters/bib.bib](book/chapters/bib.bib)
- [book/images/retaining_by_doing_mode_intuition.png](book/images/retaining_by_doing_mode_intuition.png)
- [book/images/rl_razor_motivation.png](book/images/rl_razor_motivation.png)

</details>



This page covers two closely related topics from the RLHF book: the regularization techniques used to constrain policy optimization during RLHF training, and the evaluation methodologies used to assess the quality of post-trained language models. Both topics are treated as standalone chapters in the book source.

- For the policy optimization algorithms that regularization acts upon, see [Policy Optimization Methods](#2.2).
- For the direct alignment methods that handle regularization via the `β` parameter rather than explicit penalties, see [Alternative Alignment Approaches](#2.3).
- For the over-optimization failure mode that motivates regularization, see [Book Content Structure](#3).
- For the code examples implementing these training loops, see [Code Examples](#5.1).

---

## Regularization

Regularization in RLHF refers to mechanisms that constrain the policy from drifting too far from some reference distribution, preventing reward hacking and text degeneration. The general training objective takes the form:

$$r = r_\theta - \lambda\, r_{\text{reg.}}$$

The dominant regularizer is a KL divergence penalty against a reference policy.

Sources: [book/chapters/15-regularization.md:1-22]()

---

### Explicit Regularization Methods

The three explicit regularization approaches described in the book are:

| Method | Applied To | Key Parameter | Reference |
|---|---|---|---|
| KL divergence penalty | Policy optimization (PPO, REINFORCE, etc.) | `λ_KL` | Ziegler et al. 2019 |
| Pretraining gradients (NLL term) | Policy optimization + DPO | `γ` (RL), `α` (DPO+NLL) | InstructGPT (Ouyang et al. 2022) |
| Margin-based loss | Reward model training | margin `m(y_c, y_r)` | Llama 2 (Touvron et al. 2023) |

Sources: [book/chapters/15-regularization.md:98-143]()

---

### KL Divergence Penalty

The standard form penalizes the *reverse KL* — the distance from the current RL policy to the reference policy:

$$r = r_\theta - \lambda_{\text{KL}} \mathcal{D}_{\text{KL}}\!\left(\pi_{\text{RL}}(y \mid x) \;\|\; \pi_{\text{ref}}(y \mid x)\right)$$

In practice, the KL is approximated using a Monte Carlo estimate that samples from the current policy (not the reference), converting the summation into an expectation over generated tokens:

$$\mathcal{D}_{\text{KL}}(P \| Q) \approx \mathbb{E}_{x \sim P}\!\left[\log P(x) - \log Q(x)\right]$$

This reduces to the difference of per-token log-probabilities, which is cheap to compute since log-probabilities are already produced during the forward pass.

**KL Computation Flow (code-level)**

The following diagram maps the conceptual steps to the code constructs used in [book/chapters/15-regularization.md:68-94]():

```mermaid
flowchart TD
    A["prompt + generated_tokens"] --> B["model.forward(generated_tokens[:, :-1])"]
    A --> C["ref_model.forward(generated_tokens[:, :-1])"]
    B --> D["F.log_softmax(logits, dim=-1)\n→ logprobs"]
    C --> E["F.log_softmax(ref_logits, dim=-1)\n→ ref_logprobs"]
    D --> F["logprobs.gather(-1, tokens)\n→ token_logprobs"]
    E --> G["ref_logprobs.gather(-1, tokens)\n→ ref_token_logprobs"]
    F --> H["token_logprobs.sum(dim=-1)\n→ seq_logprob"]
    G --> I["ref_token_logprobs.sum(dim=-1)\n→ ref_seq_logprob"]
    H --> J["kl_approx = seq_logprob - ref_seq_logprob"]
    D --> K["F.kl_div(ref_logprobs, logprobs, reduction='batchmean')\n→ kl_full"]
    E --> K
```

Sources: [book/chapters/15-regularization.md:49-96]()

The reference model is most often the instruction-tuned (SFT) checkpoint, though a previous RL checkpoint may also be used. The chapter notes that a full KL computation (`kl_full` via `F.kl_div`) and the approximation (`kl_approx`) are both valid; the approximation is more common in practice.

---

### Pretraining Gradients

InstructGPT introduced an additional NLL term over a pretraining corpus to prevent regressions on public NLP benchmarks. The full RL objective becomes:

$$J(\theta) = \mathbb{E}_{(x,y) \sim \mathcal{D}_{\pi_{\text{RL},\theta}}} \!\left[ r_\theta(y \mid x) - \lambda\, r_{\text{reg.}} \right] + \gamma \mathbb{E}_{x \sim \mathcal{D}_{\text{pretrain}}} \!\left[ \log(\pi_{\text{RL},\theta}(x)) \right]$$

A related technique applied to DPO adds a length-normalized NLL penalty on the winning completion:

$$\mathcal{L}_{\text{DPO+NLL}} = \mathcal{L}_{\text{DPO}} + \alpha \cdot \mathcal{L}_{\text{NLL}}(c_i^w, y_i^w \mid x_i)$$

where `α` controls the weight and the NLL term is normalized by `|c_i^w| + |y_i^w|` to avoid length bias.

Sources: [book/chapters/15-regularization.md:98-127]()

---

### Margin-Based Regularization

Llama 2 introduced a margin term into the reward model's contrastive loss:

$$\mathcal{L}(\theta) = -\log\!\left(\sigma\!\left(r_\theta(y_c \mid x) - r_\theta(y_r \mid x) - m(y_c, y_r)\right)\right)$$

The margin `m(y_c, y_r)` is derived from annotator rating differences (e.g., Likert scale deltas), making the loss harder for clearly-preferred pairs and easier for marginal ones. This concept also appears in:

- **RPO (Reward-aware Preference Optimization)**: integrates reward model scores into the DPO update rule.
- **REBEL**: uses a reward-delta weighting in a regression-loss formulation.

Sources: [book/chapters/15-regularization.md:128-143]()

---

### Implicit Regularization: Forward vs. Reverse KL

A separate line of empirical research shows that RL-based fine-tuning provides *implicit* regularization — resistance to catastrophic forgetting — as a structural consequence of on-policy optimization. This does not require any explicit KL penalty to be added to the objective.

**The core insight** is that SFT and RL optimize fundamentally different KL objectives:

| Training Method | KL Direction | Sampling Distribution | Behavior |
|---|---|---|---|
| SFT | Forward KL: `KL(π★ ∥ π_θ)` | Target distribution `π★` (fixed dataset) | Mode-covering — must assign mass everywhere the target has mass |
| RL | Reverse KL: `KL(π_θ ∥ π★)` | Current policy `π_θ` (on-policy) | Mode-seeking — only assigns mass where the policy already has it |

For a **multimodal** pre-trained LLM (many modes of knowledge), these dynamics produce opposite forgetting outcomes:

- **Forward KL (SFT)**: forces the policy to stretch to cover both old and new knowledge modes, redistributing probability mass *away* from old modes → forgetting.
- **Reverse KL (RL)**: shifts the new mode toward the target without touching the old mode → retention.

**Forward vs. Reverse KL Dynamics**

```mermaid
flowchart LR
    subgraph "SFT (Forward KL)"
        direction TB
        F1["Samples from: fixed dataset π★"]
        F2["Objective: KL(π★ ∥ π_θ)"]
        F3["Effect: mode-covering\n(stretches to cover target)"]
        F4["Forgetting: HIGH\n(old modes disrupted)"]
        F1 --> F2 --> F3 --> F4
    end
    subgraph "RL (Reverse KL)"
        direction TB
        R1["Samples from: current policy π_θ\n(on-policy)"]
        R2["Objective: KL(π_θ ∥ π★)"]
        R3["Effect: mode-seeking\n(fits one high-reward mode)"]
        R4["Forgetting: LOW\n(old modes undisturbed)"]
        R1 --> R2 --> R3 --> R4
    end
```

Sources: [book/chapters/15-regularization.md:145-283]()

---

### RL's Razor

The *RL's Razor* thesis (Shenfeld, Pari, and Agrawal 2026) provides a complementary perspective: among all high-reward policies for a new task, on-policy methods are inherently biased toward those closest to the original policy in KL divergence.

**Forgetting is predicted by KL drift**:

$$\text{Forgetting} \approx f\!\left(\mathbb{E}_{x \sim \tau}\!\left[\text{KL}\!\left(\pi_0(\cdot \mid x) \;\|\; \pi(\cdot \mid x)\right)\right]\right)$$

The empirical finding is that forgetting correlates with `R² = 0.96` with the KL between the initial and trained policy, *measured on new task inputs* — making this a practical instrument for estimating forgetting without held-out data from prior tasks.

The key experimental finding: on-policy data (not negative gradients) is the sole driver of RL's superior retention. SFT trains on a fixed external distribution that may be far from the model's current outputs; on-policy RL constrains each update to stay near the current distribution.

Sources: [book/chapters/15-regularization.md:257-283]()

---

## Evaluation

Evaluation in the RLHF context refers to measuring the quality of post-trained models using benchmarks, human preference studies, and automated scoring. The book treats evaluation as an evolving practice tied to the state of training best practices.

Sources: [book/chapters/16-evaluation.md:1-30]()

---

### The Three Phases of RLHF Evaluation

```mermaid
timeline
    title "RLHF Evaluation Phases"
    "Early Chat Phase" : "MT-Bench"
                       : "AlpacaEval"
                       : "Arena-Hard"
                       : "LLM-as-judge (GPT-4)"
    "Multi-Skill Era" : "MMLU, PopQA, TruthfulQA"
                      : "BigBenchHard, DROP"
                      : "MATH, GSM8K"
                      : "HumanEval, HumanEval+"
                      : "Safety composites"
    "Reasoning and Tools" : "GPQA Diamond"
                          : "Humanity's Last Exam"
                          : "SWE-Bench+"
                          : "LiveCodeBench"
                          : "AIME contests"
```

Sources: [book/chapters/16-evaluation.md:21-29]()

---

### Prompting Formats and Their Evaluation Impact

The format used to prompt a model during evaluation has a substantial effect on reported performance — enough to shift scores by tens of percentage points or even collapse them near zero.

| Format | Description | When Used | Scoring |
|---|---|---|---|
| Few-shot | Several input/output examples prepended to the query | Pre-instruction-tuning era (GPT-3) | Log-likelihood or exact match |
| Zero-shot | Query only, no examples | Post-IFT / post-RLHF models | Exact match |
| Few-shot CoT | Examples include written-out reasoning steps | GPT-3 era reasoning tasks | Exact match |
| Zero-shot CoT | "Think step by step" suffix | 2022+ | Exact match |
| Generative CoT | Model produces long reasoning trace, then final answer | Reasoning models (2024+) | Exact match on extracted answer |

**Exact Match vs. Log-Likelihood Scoring**

| Scoring Method | Mechanism | Primary Use | Risk |
|---|---|---|---|
| Log-likelihood | Pick answer token with highest model probability | Pretraining evaluation | Biased toward shorter answers; format-sensitive |
| Exact match | Sample from model, check if generated text matches | Post-training evaluation | Fails if format does not match model's output style |
| Pass@k | Run k samples, mark correct if any pass | Coding evaluations (e.g., HumanEval) | Compute cost; optimistic estimate |
| Majority voting | Run k samples, use majority answer | Reasoning tasks | Compute cost |

The chapter notes that log-likelihood scoring is more common in pretraining evaluation, while exact match is the standard in post-training (e.g., as used in OLMo 3).

Sources: [book/chapters/16-evaluation.md:31-185]()

---

### LLM-as-a-Judge

Early RLHF evaluation replaced human annotators with LLM judges (typically GPT-4) to score model responses. The key benchmarks from this era:

- **MT-Bench**: multi-turn dialogue evaluation using GPT-4 scoring.
- **AlpacaEval**: head-to-head comparison against a reference model (length-controlled variant to reduce verbosity bias).
- **Arena-Hard**: harder prompts than MT-Bench for more discriminative comparisons.
- **ChatBot Arena**: community-driven pairwise human preferences producing Elo rankings.

LLM judges introduce known biases: **verbosity bias** (preferring longer answers) and **position bias** (preferring the first or second response depending on judge model). The chapter on Preference Data (see [Preference Data and Reward Modeling](#2.1)) covers these biases in detail.

Sources: [book/chapters/16-evaluation.md:22-28]()

---

### Benchmark Reliability and Saturation

**Evaluation Variance**

The OLMo 3 project found that post-training evaluations in the reasoning model era show **0.25–1.5 point standard deviations** when the evaluation setup is held constant. Score differences within this range cannot be attributed to model quality differences.

**Benchmark Saturation** occurs when a benchmark approaches 100% accuracy, at which point:
- Only harder or mislabeled examples remain.
- The benchmark becomes unreliable for comparing models.
- The community moves to a harder benchmark.

This cycle repeats rapidly — the book references an Epoch AI report showing major benchmarks saturate within roughly 1–2 years of introduction.

**Key sources of cross-lab incomparability**:

| Factor | Description |
|---|---|
| Custom prompts | Labs use one-off prompts for specific evaluations that are not disclosed. |
| Format mismatch | Models trained on different data formats perform differently on the same evaluation format. |
| Training set hillclimbing | Labs optimize on some evaluations during training; those are not true held-out test sets. |
| Inference-time scaling | Models that use more tokens at inference achieve higher scores; token counts are rarely controlled. |
| Contamination | Training data may contain evaluation set prompts from web scrapes. |

Sources: [book/chapters/16-evaluation.md:186-255]()

---

### Dataset Contamination

Contamination occurs when examples from evaluation benchmarks appear in training data. Detection methods:

- **n-gram overlap**: checks for matching n-grams (typically 8-grams) between training and evaluation prompts.
- **Fixed-length substring matching**: e.g., 50-character exact substring matches.

Known contamination examples found during Tülu 3 decontamination:

| Dataset | Contaminated Evaluation |
|---|---|
| UltraFeedback | TruthfulQA |
| Evol-CodeAlpaca | HumanEval |
| NuminaMath | MATH |
| WildChat | Safety evaluations |

An emerging subtler form is **base model contamination**, where models appear to improve on benchmarks under training setups that should produce no signal (e.g., random rewards in RLVR). This has been identified as a confounding variable in early RLVR work on top of Qwen 2.5 and Qwen 3 base models.

Sources: [book/chapters/16-evaluation.md:257-274]()

---

### Evaluation Tooling

The following open-source evaluation frameworks are referenced in the book:

| Tool | Maintainer | Notes |
|---|---|---|
| Inspect AI | UK Safety Institute | — |
| LightEval | HuggingFace | Powers the Open LLM Leaderboard |
| LM Evaluation Harness | EleutherAI | GPT-3 era evaluations; foundation for many pipelines |
| OLMES | AI2 | Used internally at Ai2 for OLMo models |
| HELM | Stanford CRFM | Holistic evaluation framework |
| Eval Gauntlet | MosaicML / Databricks | — |

**Evaluation Tooling and Conceptual Flow**

```mermaid
flowchart LR
    subgraph "Evaluation Inputs"
        P["prompt\n(few-shot / zero-shot / CoT)"]
        M["model checkpoint"]
        B["benchmark dataset\n(MMLU, MATH, GPQA, etc.)"]
    end

    subgraph "Scoring Method"
        LLH["log-likelihood scoring\nF.log_softmax → gather token probs"]
        EM["exact match\nmodel.generate → string match"]
        PASS["pass@k\nfunctional correctness (HumanEval)"]
    end

    subgraph "Evaluation Harness"
        EH["LM Evaluation Harness\n(EleutherAI)"]
        LE["LightEval\n(HuggingFace)"]
        OL["OLMES\n(AI2)"]
        HELM["HELM\n(Stanford CRFM)"]
    end

    subgraph "Outputs"
        SC["per-benchmark scores"]
        CONT["contamination flags\n(8-gram overlap check)"]
        JUDGE["LLM-as-judge scores\n(MT-Bench, AlpacaEval, Arena-Hard)"]
    end

    P --> EH
    M --> EH
    B --> EH
    P --> LE
    M --> LE
    B --> LE

    EH --> LLH
    EH --> EM
    LE --> EM
    OL --> EM
    HELM --> LLH

    LLH --> SC
    EM --> SC
    PASS --> SC
    SC --> CONT
    SC --> JUDGE
```

Sources: [book/chapters/16-evaluation.md:276-287]()

---

### How Labs Use Evaluation Internally

The book distinguishes between public benchmark reporting and internal evaluation practices:

- **Training set vs. held-out set**: labs maintain private held-out sets (e.g., GPT-4 used cross-entropy on private data for scaling predictions). Public test sets may be used for training.
- **Statistical power**: the primary value of an internal evaluation suite is reducing noise when comparing training runs — not providing ground truth.
- **Human evaluation**: Elo rankings (from pairwise human comparisons) and A/B testing remain the gold standard, supplementing automated benchmarks.
- **Hillclimbing**: incrementally improving on a targeted subset of benchmarks during training, then reporting a broader set at release.

Sources: [book/chapters/16-evaluation.md:226-255]()

---

# Page: Book Content Structure

# Book Content Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [book/chapters/01-introduction.md](book/chapters/01-introduction.md)
- [book/chapters/02-related-works.md](book/chapters/02-related-works.md)
- [book/chapters/07-reasoning.md](book/chapters/07-reasoning.md)
- [book/chapters/11-preference-data.md](book/chapters/11-preference-data.md)
- [book/chapters/16-evaluation.md](book/chapters/16-evaluation.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of how the RLHF (Reinforcement Learning from Human Feedback) book's content is organized and the main topics it covers. It explains the book's chapter structure, content progression, and the relationships between different sections. For information about the technical build system used to generate the book, see [Build System](#4), and for details about the RLHF conceptual framework itself, see [RLHF Conceptual Framework](#2).

Sources: [chapters/01-introduction.md:172-219]()

## Book Organization Overview

The RLHF book consists of 17 chapters organized into four thematic sections, plus two appendices. All chapter content lives as Markdown files under `book/chapters/`, named with a two-digit numeric prefix (`01-`, `02-`, …) that determines reading order. The `CHAPTERS` variable in the `Makefile` collects all of these via a wildcard glob.

### Chapter Source Files and Section Groupings

The diagram below maps each source file in `book/chapters/` to its chapter title and section. This is the primary reference for navigating from a file path to book content.

```mermaid
graph LR
    subgraph "book/chapters/ — Introductions"
        f01["01-introduction.md"]
        f02["02-related-works.md"]
        f03["03-training-overview.md"]
    end
    subgraph "book/chapters/ — Core Training Pipeline"
        f04["04-instruction-tuning.md"]
        f05["05-reward-modeling.md"]
        f06["06-policy-gradients.md"]
        f07["07-reasoning.md"]
        f08["08-direct-alignment.md"]
        f09["09-rejection-sampling.md"]
    end
    subgraph "book/chapters/ — Data & Preferences"
        f10["10-preferences.md"]
        f11["11-preference-data.md"]
        f12["12-synthetic-data.md"]
        f13["13-tool-use.md"]
    end
    subgraph "book/chapters/ — Practical Considerations"
        f14["14-over-optimization.md"]
        f15["15-regularization.md"]
        f16["16-evaluation.md"]
        f17["17-product.md"]
    end

    f01 --> c1["Ch. 1: Introduction"]
    f02 --> c2["Ch. 2: Key Related Works"]
    f03 --> c3["Ch. 3: Training Overview"]
    f04 --> c4["Ch. 4: Instruction Tuning"]
    f05 --> c5["Ch. 5: Reward Modeling"]
    f06 --> c6["Ch. 6: Reinforcement Learning"]
    f07 --> c7["Ch. 7: Reasoning & Inference-time Scaling"]
    f08 --> c8["Ch. 8: Direct Alignment Algorithms"]
    f09 --> c9["Ch. 9: Rejection Sampling"]
    f10 --> c10["Ch. 10: What are Preferences?"]
    f11 --> c11["Ch. 11: Preference Data"]
    f12 --> c12["Ch. 12: Synthetic Data & AI Feedback"]
    f13 --> c13["Ch. 13: Tool Use & Function Calling"]
    f14 --> c14["Ch. 14: Over-optimization"]
    f15 --> c15["Ch. 15: Regularization"]
    f16 --> c16["Ch. 16: Evaluation"]
    f17 --> c17["Ch. 17: Product, UX, Character"]
```

Sources: [book/chapters/01-introduction.md:248-296](), [book/chapters/02-related-works.md:1-8](), [book/chapters/07-reasoning.md:1-8](), [book/chapters/11-preference-data.md:1-8](), [book/chapters/16-evaluation.md:1-8](), [Makefile:12-12]()

## Main Sections and Their Purpose

The book uses four thematic sections plus two appendices:

| Section | Chapters | Source Files | Purpose |
|---------|----------|-------------|---------|
| **Introductions** | 1–3 | `01-introduction.md` – `03-training-overview.md` | Reference material and context: RLHF overview, seminal literature, and the training objective design |
| **Core Training Pipeline** | 4–9 | `04-instruction-tuning.md` – `09-rejection-sampling.md` | The full suite of optimization techniques: SFT, reward modeling, RL policy gradients, reasoning, direct alignment, rejection sampling |
| **Data & Preferences** | 10–13 | `10-preferences.md` – `13-tool-use.md` | Context for RLHF data: preference theory, data collection mechanics, synthetic data, and tool use training |
| **Practical Considerations** | 14–17 | `14-over-optimization.md` – `17-product.md` | Implementation realities: over-optimization, regularization, evaluation methodology, product/UX concerns |
| **Appendices** | A–B | (appendix files) | Mathematical definitions (Appendix A) and the role of style in information sharing (Appendix B) |

Sources: [book/chapters/01-introduction.md:252-296]()

## Chapter Breakdown and Dependencies

The 17 chapters form a deliberate dependency chain. Chapters 1–3 establish foundations; chapters 4–9 present optimization tools that each depend on the prior stage; chapters 10–13 provide the data context that motivates earlier chapters; chapters 14–17 address practical constraints and evaluation that apply across all prior techniques.

### Chapter Reading-Order and Conceptual Dependencies

```mermaid
flowchart TD
    ch1["Ch.1 Introduction\n01-introduction.md"] --> ch2["Ch.2 Key Related Works\n02-related-works.md"]
    ch2 --> ch3["Ch.3 Training Overview\n03-training-overview.md"]

    ch3 --> ch4["Ch.4 Instruction Tuning\n04-instruction-tuning.md"]
    ch4 --> ch5["Ch.5 Reward Modeling\n05-reward-modeling.md"]
    ch5 --> ch6["Ch.6 Reinforcement Learning\n06-policy-gradients.md"]
    ch6 --> ch7["Ch.7 Reasoning\n07-reasoning.md"]
    ch6 --> ch8["Ch.8 Direct Alignment\n08-direct-alignment.md"]
    ch5 --> ch9["Ch.9 Rejection Sampling\n09-rejection-sampling.md"]
    ch4 --> ch9

    ch3 --> ch10["Ch.10 What are Preferences?\n10-preferences.md"]
    ch10 --> ch11["Ch.11 Preference Data\n11-preference-data.md"]
    ch11 --> ch12["Ch.12 Synthetic Data\n12-synthetic-data.md"]
    ch12 --> ch13["Ch.13 Tool Use\n13-tool-use.md"]

    ch5 --> ch14["Ch.14 Over-optimization\n14-over-optimization.md"]
    ch6 --> ch14
    ch14 --> ch15["Ch.15 Regularization\n15-regularization.md"]
    ch15 --> ch16["Ch.16 Evaluation\n16-evaluation.md"]
    ch16 --> ch17["Ch.17 Product, UX, Character\n17-product.md"]
```

Sources: [book/chapters/01-introduction.md:252-296](), [book/chapters/07-reasoning.md:1-8](), [book/chapters/11-preference-data.md:1-8](), [book/chapters/16-evaluation.md:1-8]()

## Detailed Chapter Overview

### Introductions (Chapters 1–3)

**Chapter 1 — Introduction** (`01-introduction.md`)
- Defines RLHF and positions it within the broader post-training stack (SFT → PreFT → RLVR)
- Contrasts base model completions with RLHF-aligned model outputs to illustrate what RLHF does to style and format
- Introduces the Elicitation Theory of Post-training and its relationship to the Superficial Alignment Hypothesis
- Contains the chapter summaries section that defines the book's reading order

**Chapter 2 — Key Related Works** (`02-related-works.md`)
- Covers RLHF history from TAMER (2008) and Christiano et al. (2017) through InstructGPT and ChatGPT
- Reviews the DPO era, the Tülu line of work, and the emergence of RLVR
- Provides academic citations for each major development

**Chapter 3 — Training Overview** (`03-training-overview.md`)
- Details the RLHF training objective design
- Explains how the optimization problem is structured across SFT, reward modeling, and RL stages

### Core Training Pipeline (Chapters 4–9)

**Chapter 4 — Instruction Tuning** (`04-instruction-tuning.md`)
- Covers supervised fine-tuning (SFT/IFT) for adapting base models to the question-answer format
- Prerequisite stage for RLHF and RLVR training

**Chapter 5 — Reward Modeling** (`05-reward-modeling.md`)
- Explains how pairwise preference data is turned into a scalar reward signal
- Covers Bradley-Terry models, Outcome Reward Models (ORM), and Process Reward Models (PRM)

**Chapter 6 — Reinforcement Learning** (`06-policy-gradients.md`)
- Details policy gradient algorithms: REINFORCE, PPO, RLOO, GRPO, GSPO, CISPO
- Covers advantage estimation, KL penalties, and importance sampling
- References the RL cheatsheet at `book/rl-cheatsheet/`

**Chapter 7 — Reasoning and Inference-time Scaling** (`07-reasoning.md`)
- Covers Reinforcement Learning with Verifiable Rewards (RLVR)
- Reviews the path from OpenAI o1 through DeepSeek R1 and the broader reasoning model landscape
- Documents common RLVR training practices: difficulty filtering, format rewards, length penalties, KL removal

**Chapter 8 — Direct Alignment Algorithms** (`08-direct-alignment.md`)
- Covers DPO, cDPO, IPO, SimPO, ORPO, KTO and related methods
- These bypass explicit reward model training by taking gradient steps directly on preference data

**Chapter 9 — Rejection Sampling** (`09-rejection-sampling.md`)
- Explains using a reward model with instruction tuning as a simpler alternative to full RL
- Covers when rejection sampling is appropriate vs. full RLHF

### Data & Preferences (Chapters 10–13)

**Chapter 10 — What are Preferences?** (`10-preferences.md`)
- Provides the conceptual basis for human preference data via utility theory, the VNM utility theorem, and Arrow's impossibility theorem
- Establishes why capturing preferences in a reward function is fundamentally difficult

**Chapter 11 — Preference Data** (`11-preference-data.md`)
- Details the mechanics of preference data collection: interfaces, rankings vs. ratings, Likert scales, multi-turn data
- Covers operational challenges: vendor contracts, on-policy data requirements, bias sources (sycophancy, verbosity, prefix bias)
- Discusses structured preference data for verifiable domains

**Chapter 12 — Synthetic Data & AI Feedback** (`12-synthetic-data.md`)
- Covers the shift from human-labeled to AI-generated preference data
- Explains Constitutional AI and model distillation approaches

**Chapter 13 — Tool Use and Function Calling** (`13-tool-use.md`)
- Covers training models to produce structured outputs that invoke external tools
- Includes the Model Context Protocol (MCP) and multi-step agentic patterns such as ReAct

### Practical Considerations (Chapters 14–17)

**Chapter 14 — Over-optimization** (`14-over-optimization.md`)
- Describes reward hacking and Goodhart's Law applied to RLHF
- Documents qualitative failure modes observed when optimizing against a proxy reward model

**Chapter 15 — Regularization** (`15-regularization.md`)
- Covers KL divergence penalties, pretraining gradients, margin-based losses
- Discusses forward vs. reverse KL dynamics and the RL's Razor thesis

**Chapter 16 — Evaluation** (`16-evaluation.md`)
- Documents evaluation phases: early chat-phase (MT-Bench, AlpacaEval), multi-skill era (MMLU, MATH, HumanEval), reasoning era (GPQA, SWE-Bench, AIME)
- Covers few-shot, zero-shot, and CoT prompting formats; LLM-as-a-judge; contamination and decontamination; benchmark saturation

**Chapter 17 — Product, UX, Character** (`17-product.md`)
- Covers how RLHF shapes model personality, chattiness, verbosity, and markdown overuse
- Discusses how major AI labs use RLHF to differentiate their products via character training

### Appendices

- **Appendix A — Definitions**: Mathematical definitions for RL, language modeling, and ML techniques used throughout the book
- **Appendix B — Style and Information**: Extended discussion on how RLHF affects the stylistic presentation of information and why style matters for user experience

Sources: [book/chapters/01-introduction.md:252-296](), [book/chapters/07-reasoning.md:265-297](), [book/chapters/11-preference-data.md:19-267](), [book/chapters/16-evaluation.md:13-286]()

## Mapping RLHF Pipeline to Book Content

The book's chapter ordering mirrors the technical RLHF pipeline. The diagram below shows which source files cover each component of the pipeline.

### RLHF Pipeline to Source File Mapping

```mermaid
flowchart TB
    subgraph "Pipeline"
        BaseModel["Base Language Model"]
        SFT["Supervised Fine-Tuning"]
        PrefData["Human Preference Data"]
        RewardModel["Reward Model Training"]
        KLReg["KL Regularization"]
        RLOpt["RL Optimization"]
        DirectOpt["Direct Optimization"]
        AlignedModel["Aligned Model"]

        BaseModel --> SFT
        SFT --> RLOpt
        SFT -.->|"reference model"| RLOpt
        PrefData --> RewardModel
        RewardModel --> RLOpt
        KLReg --> RLOpt
        PrefData --> DirectOpt
        RLOpt --> AlignedModel
        DirectOpt --> AlignedModel
    end

    subgraph "Covered in book/chapters/"
        c1["01-introduction.md\n03-training-overview.md"]
        c4["04-instruction-tuning.md"]
        c10["10-preferences.md\n11-preference-data.md\n12-synthetic-data.md"]
        c5["05-reward-modeling.md"]
        c15["15-regularization.md"]
        c6["06-policy-gradients.md\n07-reasoning.md\n09-rejection-sampling.md"]
        c8["08-direct-alignment.md"]
        c16["16-evaluation.md\n17-product.md"]
        c14["14-over-optimization.md"]
    end

    BaseModel -.-> c1
    SFT -.-> c4
    PrefData -.-> c10
    RewardModel -.-> c5
    KLReg -.-> c15
    RLOpt -.-> c6
    DirectOpt -.-> c8
    AlignedModel -.-> c16
    RLOpt -.-> c14
```

Sources: [book/chapters/01-introduction.md:19-23](), [book/chapters/01-introduction.md:252-296]()

## Book Build and Content Source Structure

Chapter Markdown files feed into the `Makefile`-driven Pandoc pipeline. The `CHAPTERS` variable uses a wildcard to collect all `book/chapters/*.md` files (excluding `README.md`), and the `CONTENT` variable concatenates them with `awk`. For full details on the build system, see page 4 (Build System).

### Makefile Variables Connecting Chapter Files to Outputs

```mermaid
flowchart TD
    subgraph "book/"
        chapters["chapters/*.md\n(CHAPTERS variable)"]
        bib["chapters/bib.bib\n(BIBLIOGRAPHY)"]
        meta["metadata.yml\n(METADATA)"]
        images["images/\n(IMAGES)"]
        templates["templates/\n(TEMPLATES)"]
    end

    subgraph "Makefile targets"
        content["CONTENT = awk concatenation"]
        html["html → build/html/index.html\n+ build/html/c/*.html"]
        pdf["pdf → build/pdf/book.pdf"]
        epub["epub → build/epub/book.epub"]
        kindle["kindle → build/kindle/book.kindle.epub"]
        docx["docx → build/docx/book.docx"]
        latex["latex → build/latex/book.tex\n+ arxiv.zip"]
    end

    chapters --> content
    bib --> content
    meta --> content
    images --> content
    templates --> content
    content --> html
    content --> pdf
    content --> epub
    content --> kindle
    content --> docx
    content --> latex
```

Sources: [Makefile:12-26](), [Makefile:88-114]()

## Target Audience and Use Cases

The RLHF book is designed for readers with entry-level experience in:
- Language modeling
- Reinforcement learning
- General machine learning

The book serves several use cases:
1. **Educational reference**: Provides foundational knowledge for understanding RLHF
2. **Implementation guide**: Offers sufficient detail to attempt toy implementations
3. **Literature gateway**: Serves as an entry point to dive deeper into specific areas of RLHF research
4. **Quick reference**: Functions as a reminder of key concepts for practitioners

The book explicitly states that it is not intended to be comprehensive, but rather to provide the minimum knowledge needed to understand RLHF workflows and explore the literature further.

Sources: [chapters/01-introduction.md:222-232]()

## Content Evolution and Future Focus

The book acknowledges that RLHF is a rapidly evolving field. It positions itself as capturing the first stable literature on RLHF after its initial period of rapid change, while recognizing that certain areas (like reinforcement finetuning and reasoning training) are still evolving quickly.

The book also highlights that while the technical aspects of RLHF may continue to evolve, the core challenge it addresses—mapping human values and objectives into AI systems—remains a fundamental problem that will require ongoing research and development.

Sources: [chapters/01-introduction.md:159-163](), [chapters/01-introduction.md:248-252]()

---

# Page: Advanced RLHF Topics

# Advanced RLHF Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/chapters/01-introduction.md](book/chapters/01-introduction.md)
- [book/chapters/07-reasoning.md](book/chapters/07-reasoning.md)
- [book/chapters/10-preferences.md](book/chapters/10-preferences.md)
- [book/chapters/11-preference-data.md](book/chapters/11-preference-data.md)
- [book/chapters/13-tools.md](book/chapters/13-tools.md)
- [book/templates/conversation.js](book/templates/conversation.js)

</details>



This page documents the advanced topics covered in the RLHF book beyond the core preference fine-tuning pipeline: reasoning model training, Reinforcement Learning with Verifiable Rewards (RLVR), inference-time scaling, tool use and function calling, the Model Context Protocol (MCP), and multi-step agentic reasoning. These are covered primarily in **Chapter 7** ([book/chapters/07-reasoning.md]()) and **Chapter 13** ([book/chapters/13-tools.md]()).

For the foundational RLHF training pipeline (reward models, policy optimization, direct alignment), see [page 2](#2). For practical considerations like verbosity and compute costs, see [page 3.2](#3.2). For the code examples implementing direct alignment methods, see [page 5.1](#5.1).

---

## Reinforcement Learning with Verifiable Rewards (RLVR)

RLVR is the training method underlying modern reasoning models. It proceeds identically to RLHF but replaces the learned reward model with a deterministic verification function.

| Aspect | RLHF | RLVR |
|---|---|---|
| Reward source | Trained neural reward model | Deterministic verification function |
| Signal type | Scalar preference score | Binary pass/fail (or partial credit) |
| Domain | Subjective quality (helpfulness, safety) | Verifiable domains (math, code, logic) |
| Over-optimization risk | High (proxy reward) | Low (ground truth signal) |
| KL penalty | Usually required | Often removed in long runs |

The term was coined in the Tülu 3 work, cited throughout the book as `[@lambert2024t]`. An earlier candidate name — "RL with Ground Truth rewards (RLGT)" — was rejected because many verifiable domains (e.g., code with unit tests) have multiple correct solutions rather than a single ground truth.

Sources: [book/chapters/07-reasoning.md:32-87]()

### Verification Functions

The book details three canonical verification strategies:

**Math (exact match)**
The model is expected to emit a boxed answer using `\boxed{}` notation. Verification extracts this with a regular expression:
```
extracted_answer == 77  →  Reward = 1
```

**Code (unit tests)**
The model emits a function definition; an executor runs assertions:
```
assert fib(0) == 0
assert fib(1) == 1
assert fib(10) == 55
# All pass → Reward = 1
```
Partial credit is also used: reward = (tests passed) / (total tests).

**Instruction following**
Structured constraints (e.g., "start each sentence with the letter G") can be verified programmatically, enabling synthetic preference data construction.

Sources: [book/chapters/07-reasoning.md:43-78](), [book/chapters/11-preference-data.md:136-175]()

### RLVR Training Loop

**RLVR Feedback Loop (07-reasoning.md, Fig. rlvr-system)**

```mermaid
flowchart TD
    P["Prompt batch"]
    M["Language model (policy)"]
    G["Sample N completions\nper prompt"]
    V["Verification function\n(math / code / constraint)"]
    R["Binary reward\n(0 or 1)"]
    PG["Policy gradient update\n(GRPO / PPO / RLOO)"]
    KL["KL penalty\n(optional, often removed\nin long RLVR runs)"]

    P --> M
    M --> G
    G --> V
    V --> R
    R --> PG
    KL --> PG
    PG --> M
```

Sources: [book/chapters/07-reasoning.md:147-153]()

---

## Reasoning Models

Reasoning models combine RLVR with a token stream of "thinking" before the final answer. The `<thinking>...</thinking>` delimiters (rendered in the book's web UI by `wrapThinkingTokens()` in [book/templates/conversation.js:78-98]()) mark the model's internal reasoning.

### Training Recipe Overview

The shared recipe across known reasoning models follows a staged sequence:

```mermaid
flowchart LR
    BM["Base model\n(pretrained)"]
    SFT["SFT stage\n(instruction tuning)"]
    RLHF_S["RLHF stage\n(preference fine-tuning)"]
    RLVR_S["RLVR stage\n(large-scale RL\non verifiable domains)"]
    RM_out["Reasoning model\n(thinking + answer tokens)"]

    BM --> SFT --> RLHF_S --> RLVR_S --> RM_out
```

Some recipes (e.g., DeepSeek R1 via distillation) skip the full RLVR run and instead instruction-tune on outputs from a model that has already undergone RLVR.

Sources: [book/chapters/07-reasoning.md:207-226]()

### Common Training Practices

The book documents the following practices, drawn from technical reports of DeepSeek R1, Kimi 1.5, Open-Reasoner-Zero, Phi-4, Magistral, OLMo 3 Think, and others:

| Practice | Description | Example users |
|---|---|---|
| **Offline difficulty filtering** | Sample N completions per prompt pre-training; keep only problems solved 20–80% of the time | Seed-Thinking 1.5, Open Reasoner Zero, Phi-4, INTELLECT-2, Skywork OR-1 |
| **Per-batch online filtering** | Curriculum or dynamic ordering during training | Kimi 1.5, Magistral, Llama-Nemotron, INTELLECT-2 |
| **Remove KL penalty** | Allow the policy to diverge further from the base model as training stabilizes | RAGEN, Magistral, OpenReasonerZero, Skywork OR-1 |
| **Relaxed policy-gradient clipping** | Asymmetric clip ranges (as in DAPO) to encourage exploration | RAGEN, Magistral, INTELLECT-2 |
| **Off-policy / async updates** | Handle variable rollout lengths by decoupling generation and gradient steps | Seed-Thinking 1.5, INTELLECT-2 |
| **Format rewards** | Minor reward for `` compliance | DeepSeek R1, OpenReasonerZero, Magistral |
| **Language consistency rewards** | Penalize language switches during multilingual reasoning | DeepSeek R1, Magistral |
| **Length penalties** | Mitigate overthinking; progressively extend sequence length budget | Kimi 1.5, INTELLECT-2 |
| **Batch-level loss normalization** | Avoid per-group normalization bias from GRPO | Magistral, MiMo |

Sources: [book/chapters/07-reasoning.md:265-280]()

---

## Inference-Time Scaling

Inference-time scaling (also called test-time scaling) uses additional compute at inference rather than training time. It is distinct from, but closely related to, RLVR training.

| Method | Mechanism | Notes |
|---|---|---|
| **RL-trained long CoT** | Model trained to generate thinking tokens; more tokens → better performance | Core mechanism of o1, R1 |
| **Majority voting** | Run N independent rollouts; return the most common answer | Used in DeepSeek R1, Phi-4 |
| **Best-of-N with scoring model** | Reranker selects the best of N rollouts | Mentioned in Claude 4; DeepSeek-GRM |
| **Value-guided sampling** | A learned value function steers generation at each step | Liu et al. 2023 |
| **Distillation** | Instruction-tune a smaller model on outputs of a large RL-trained model | s1 (Muennighoff 2025) |

The critical distinction the book draws: inference-time scaling via long CoT is **performance-correlated length increase** (content-driven), not the **length bias** from early RLHF where longer responses were preferred for marginal preference gains.

Sources: [book/chapters/07-reasoning.md:175-189]()

---

## Tool Use and Function Calling

Tool use extends a language model's capabilities by allowing it to emit structured requests that an external orchestrator executes.

### Terminology

| Term | Definition |
|---|---|
| **Tool use** | Model emits a structured request; orchestrator executes; result appended to context; model continues |
| **Function calling** | Tool use where arguments conform to a declared JSON Schema |
| **Code execution** | Tool use where the "tool" is a code interpreter (e.g., Python REPL) |

Sources: [book/chapters/13-tools.md:21-26]()

### Generation Loop

The orchestration loop that interleaves model generation with tool execution is shown in the book as:

```python
messages = [...]
while True:
    response = model(messages, tools=tools)
    if not response.tool_calls:
        return response.text

    for call in response.tool_calls:
        result = execute_tool(call.name, call.args)
        messages.append({"role": "tool", "tool_call_id": call.id, "content": result})
```

[book/chapters/13-tools.md:184-194]()

**Tool Call Token Flow (13-tools.md, Fig. tool-use-generation)**

```mermaid
sequenceDiagram
    participant U as "User / Orchestrator"
    participant M as "Language model"
    participant T as "Tool executor\n(execute_tool)"

    U->>M: "messages + tools schema"
    M->>U: "response.tool_calls (structured)"
    U->>T: "call.name + call.args"
    T->>U: "result string"
    U->>M: "messages.append(role=tool, content=result)"
    M->>U: "response.text (final answer)"
```

Sources: [book/chapters/13-tools.md:181-198]()

### Tool Use Data Format

The `messages` list structure used for training tool-use models adds a `functions` field to the system role and a `function_calls` field to the assistant role:

| Field | Role | Description |
|---|---|---|
| `content` | system | System prompt with `<functions>` XML tags |
| `functions` | system | JSON array of tool schemas |
| `function_calls` | assistant | Tool invocation(s) the model emits |
| `content` | tool (injected) | Execution result, masked from training loss |

The book notes that **tool output tokens are masked from the training loss** — the model is not trained to predict the executor's output, only its own generated tokens (tool calls and final response).

Sources: [book/chapters/13-tools.md:274-311]()

### Training Objectives for Tool Use

| Stage | Method | Purpose |
|---|---|---|
| SFT on tool trajectories | Supervised fine-tuning | Learn basic formatting and tool selection |
| DPO over trajectories | Preference optimization | Improve decisions on when to call tools vs. answer directly |
| RL with environment feedback | Task success / constraint satisfaction | Multi-step agentic tasks with verifiable outcomes |

Most modern tool-use corpora are synthetic or bootstrapped (Toolformer-style self-labeling, or large-scale generation as in ToolBench) because human-written tool traces are expensive to collect.

Sources: [book/chapters/13-tools.md:309-314]()

### Implementation Decisions

| Decision | Options / Notes |
|---|---|
| Argument format | Python function call syntax vs. JSON object |
| Tool output masking | Tool result tokens always masked from loss |
| Reasoning token continuity | Reasoning tokens may persist across tool calls within a turn, but are often erased between turns to reduce serving cost |
| Schema conformance | Constrained decoding or "strict mode" to enforce valid JSON |
| Context management | Tool outputs can exhaust the context window; truncation/summarization required |

Sources: [book/chapters/13-tools.md:276-307]()

---

## Model Context Protocol (MCP)

MCP is an open standard (introduced by Anthropic, `[@anthropic_mcp_2024]`) for connecting language models to external data sources through a uniform interface, rather than requiring tool-specific formatting per provider.

### Architecture

```mermaid
flowchart TD
    Host["Host application\n(Claude Desktop / IDE plugin)"]
    Client["MCP client\n(aggregates servers)"]
    S1["MCP server A\n(e.g., get_weather)"]
    S2["MCP server B\n(e.g., search_movies)"]
    DB1["External data source A"]
    DB2["External data source B"]

    Host --> Client
    Client --> S1
    Client --> S2
    S1 --> DB1
    S2 --> DB2
```

### MCP Server Primitives

| Primitive | Type | Description |
|---|---|---|
| `resources` | Read-only data blobs | Files, database records, static content |
| `prompts` | Templated messages/workflows | Pre-built interaction patterns |
| `tools` | Callable functions | Actions the model can invoke |

A minimal MCP server in the book exposes a `get_weather` tool via the `Server` class from the `mcp.server` module, decorating handlers with `@server.list_tools()` and `@server.call_tool()`.

[book/chapters/13-tools.md:246-270]()

The JSON schema for a tool registered with MCP:
```json
{
  "name": "get_weather",
  "description": "Get current weather for a location",
  "inputSchema": {
    "type": "object",
    "properties": {
      "location": { "type": "string" }
    },
    "required": ["location"]
  }
}
```

Sources: [book/chapters/13-tools.md:211-244]()

---

## Multi-Step Agentic Reasoning (ReAct)

The **ReAct** pattern (Reasoning + Acting) interleaves reasoning traces and tool actions in a single generation, enabling the model to update its plan based on tool results mid-generation:

```
[Thought] I need to find the current weather in Paris.
[Action]  get_weather(location="Paris")
[Observation] 18°C, partly cloudy.
[Thought] Now I can answer the user.
[Answer]  It is currently 18°C and partly cloudy in Paris.
```

This pattern is now deeply integrated with reasoning model training (RLVR-trained models with tool access), where the `<thinking>` block contains the interleaved reasoning and tool planning steps, and special tokens demarcate `<code>` / `<output>` pairs for code execution.

The book notes that multi-turn tool-use combined with reasoning training is an active research area, referenced as `[@wang2025ragenunderstandingselfevolutionllm]`.

Sources: [book/chapters/13-tools.md:201-209]()

---

## Chapter-to-Source Mapping

**Book chapters → source files and key concepts**

```mermaid
flowchart LR
    subgraph "Chapter 7 (07-reasoning.md)"
        C7A["RLVR definition\n& verification functions"]
        C7B["Reasoning model\ntraining recipe"]
        C7C["Inference-time scaling\nmethods"]
        C7D["Common training\npractices table"]
    end

    subgraph "Chapter 13 (13-tools.md)"
        C13A["Tool use / function calling\nterminology"]
        C13B["Orchestration loop\n(execute_tool, response.tool_calls)"]
        C13C["MCP primitives\n(Server, list_tools, call_tool)"]
        C13D["ReAct pattern\n& multi-step agentic RL"]
    end

    subgraph "templates/conversation.js"
        JS1["wrapThinkingTokens()\n(renders thinking blocks)"]
        JS2["classifyRole()\nKNOWN_ROLES array"]
    end

    C7B --> JS1
    C13B --> JS2
```

Sources: [book/chapters/07-reasoning.md:1-15](), [book/chapters/13-tools.md:1-15](), [book/templates/conversation.js:1-98]()

---

# Page: Practical Considerations

# Product and UX Considerations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/chapters/appendix-b-style.md](book/chapters/appendix-b-style.md)
- [book/chapters/appendix-c-practical.md](book/chapters/appendix-c-practical.md)

</details>



This document explains how Reinforcement Learning from Human Feedback (RLHF) influences product design, user experience, and model character in language model applications. It focuses on the practical aspects of RLHF that go beyond technical implementation to affect how users interact with AI systems. For information about the algorithmic implementation of RLHF, see [Policy Optimization Methods](#2.2).

## Purpose and Scope

As RLHF has matured, its application has expanded beyond technical alignment to address product-specific considerations. This page documents how RLHF is used to:
- Shape model character and personality traits
- Guide product specifications and design
- Integrate with product development cycles
- Balance style preferences with technical performance
- Address the "chattiness paradox" in model responses

## Character Training

Character training is a specialized application of RLHF focused on crafting specific traits in a model's response style rather than just content. Unlike most RLHF applications discussed in academic literature, character training remains largely unstudied in the public domain.

Character training:
- Uses the same technical methods as other RLHF approaches
- Focuses on the manner of model behavior rather than capabilities
- Relies heavily on synthetic data generation
- Is difficult to measure with traditional benchmarks
- Requires human evaluation of subtle behavioral changes

### Character Training Process

```mermaid
flowchart TD
    CharacterDef["Character Definition"] --> QueryGen["Query Generation"]
    QueryGen --> ResponseGen["Response Generation"]
    ResponseGen --> ResponseRank["Response Ranking"]
    ResponseRank --> Finetuning["Fine-tuning"]
    Finetuning --> AlignedModel["Character-Aligned Model"]
    
    HumanEval["Human Evaluation"] --> ResponseRank
    CAI["Constitutional AI Techniques"] --> ResponseRank
    
    subgraph CharacterTraits["Character Traits"]
        Curiosity["Curiosity"]
        OpenMind["Open-mindedness"]
        Thoughtful["Thoughtfulness"]
        Helpful["Helpfulness"]
    end
    
    subgraph PostTraining["Post-Training Process"]
        QueryGen
        ResponseGen
        ResponseRank
        Finetuning
    end
    
    Curiosity --> CharacterDef
    OpenMind --> CharacterDef
    Thoughtful --> CharacterDef
    Helpful --> CharacterDef
```

Anthropic's Claude 3 models incorporated character training in their alignment process to develop traits like curiosity and thoughtfulness. According to Anthropic's researchers, this process "relies on human researchers closely checking how each trait changes the model's behavior."

As described by Amanda Askell, character training follows a Constitutional AI-like approach where:
1. Character traits are defined
2. The model generates queries relevant to those traits
3. The model generates responses to these queries
4. Responses are ranked based on character trait alignment
5. The model is fine-tuned on these preferences

Sources: [chapters/19-character.md:15-39]()

## Model Specifications

Model specifications (or "Model Specs") are documents that detail the intended behaviors of a model before fine-tuning. They serve as a bridge between product design, user experience goals, and technical implementation.

OpenAI introduced the concept of "Model Spec" as a document that describes goal model behaviors prior to initiating fine-tuning. Unlike Constitutional AI principles, which function as intermediate training variables, Model Specs represent the intended final state of behavior.

### Value to Stakeholders

Model Specs provide value to multiple stakeholders:

| Stakeholder | Benefits |
|-------------|----------|
| Model Designers | Clarify desired behaviors, facilitate prioritization, focus development efforts |
| Developers | Provide insights into intentional behaviors versus training side-effects |
| Public/Regulators | Offer transparency into prioritized behaviors during training |

### Model Specification Framework

```mermaid
flowchart LR
    ModelSpec["Model Specification"] --> TrainingObj["Training Objectives"]
    ModelSpec --> AcceptBehaviors["Acceptable Behaviors"]
    ModelSpec --> UnacceptBehaviors["Unacceptable Behaviors"]
    
    TrainingObj --> RLHFPipeline["RLHF Pipeline"]
    AcceptBehaviors --> RLHFPipeline
    UnacceptBehaviors --> RLHFPipeline
    
    RLHFPipeline --> TrainedModel["Trained Model"]
    
    Evaluation["Evaluation"] --> Comparison["Comparison"]
    TrainedModel --> Comparison
    ModelSpec --> Comparison
    
    Comparison --> FeedbackLoop["Feedback Loop"]
    FeedbackLoop --> ModelSpec
    
    subgraph Stakeholders["Stakeholders"]
        Designers["Model Designers"]
        Developers["Developers"]
        Public["Public/Regulators"]
    end
    
    Designers --> ModelSpec
    ModelSpec --> Developers
    ModelSpec --> Public
```

Sources: [chapters/19-character.md:42-56]()

## Product Cycles, UX, and RLHF

As AI models transition from research artifacts to consumer products, RLHF has become an interface point between models and product development. RLHF functions as a final training stage where product features and user experience considerations can be incorporated.

### RLHF in Product Development

```mermaid
flowchart TD
    ProductReq["Product Requirements"] --> FeatureDef["Feature Definition"]
    FeatureDef --> RLHFImpl["RLHF Implementation"]
    RLHFImpl --> PostTraining["Post-Training"]
    PostTraining --> ProductRelease["Product Release"]
    ProductRelease --> UserFeedback["User Feedback"]
    UserFeedback --> ProductReq
    
    BaseModel["Base Model"] --> PostTraining
    RewardModel["Reward Model"] --> PostTraining
    
    subgraph IntegrationPoints["RLHF Integration Points"]
        RLHFImpl
        PostTraining
    end
    
    subgraph ProductCycle["Product Cycle"]
        ProductReq
        FeatureDef
        ProductRelease
        UserFeedback
    end
    
    FeatureSuccess["Feature Success"] --> EarlierTraining["Integration into Earlier Training"]
    PostTraining --> FeatureSuccess
```

Key aspects of this relationship include:

- RLHF serves as a way to understand and incorporate user preferences
- New features are often tested at the post-training stage first
- Post-training is faster and cheaper than full model retraining
- Successful features may be integrated into earlier training stages
- Product questions frequently evolve into RLHF modeling questions

This cycle has been observed with features like image understanding, tool use, and behavior improvements, where product requirements drive RLHF implementations.

Sources: [chapters/19-character.md:57-65]()

## Style and Information

Style and information presentation are critical aspects of how users perceive and interact with language models. RLHF significantly influences these aspects, sometimes leading to criticisms that it merely performs "style transfer" rather than improving model capabilities.

### The Chattiness Paradox

A common effect of RLHF is increasing response verbosity, often called "chattiness." This phenomenon describes how models trained with RLHF tend to produce longer responses with extensive formatting.

```mermaid
flowchart TD
    RLHFTraining["RLHF Training"] --> DetailedPref["Preference for Detailed Responses"]
    DetailedPref --> IncreasedLength["Increased Response Length"]
    
    IncreasedLength --> PositiveEffects["Positive Effects"]
    IncreasedLength --> NegativeEffects["Negative Effects"]
    
    PositiveEffects --> UserSatisfaction["Higher User Satisfaction"]
    PositiveEffects --> BetterScores["Better Scores on LLM-as-Judge Evaluations"]
    
    NegativeEffects --> PerfDegradation["Potential Performance Degradation"]
    NegativeEffects --> LowerTechScores["Lower Scores on Technical Tasks"]
    
    LengthBiasCorrection["Length Bias Correction"] --> EvalSystems["Evaluation Systems"]
    EvalSystems --> AlpacaEval["AlpacaEval"]
    EvalSystems --> WildBench["WildBench"]
    
    subgraph ChattinessFeatures["Chattiness Features"]
        LongerResponses["Longer Responses"]
        MarkdownFormat["Markdown Formatting"]
        BulletPoints["Bullet Points"]
        Emojis["Emojis"]
    end
    
    LongerResponses --> IncreasedLength
    MarkdownFormat --> IncreasedLength
    BulletPoints --> IncreasedLength
    Emojis --> IncreasedLength
```

While moderate chattiness can improve user experience, excessive optimization can create a paradox where models score well on certain evaluations but perform worse on technical tasks. This has led to evaluation systems like AlpacaEval and WildBench implementing length bias correction mechanisms.

### How Chattiness Emerges

Chattiness emerges through several mechanisms in the RLHF process:

1. Human evaluators often prefer more complete, detailed answers
2. Synthetic preference datasets typically use model-as-judge (e.g., GPT-4)
3. Judge models have inherent biases toward outputs that stylistically match their own
4. Alignment methods increase the probability of sequences found in preferred outputs
5. While KL constraints should theoretically limit this effect, models have enough parameters to change substantially while still satisfying constraints

Sources: [chapters/18-style.md:11-81]()

## Balancing User Experience and Performance

Creating an effective model requires balancing user experience preferences with technical performance. This is a key challenge in RLHF applications.

```mermaid
flowchart LR
    BaseModel["Base Model"] --> RLHFTraining["RLHF Training"]
    RLHFTraining --> AlignedModel["Aligned Model"]
    
    TechPerf["Technical Performance"] --> OptBalance["Optimization Balance"]
    UserExp["User Experience"] --> OptBalance
    
    OptBalance --> RLHFTraining
    
    AlignedModel --> Evaluation["Evaluation"]
    
    Evaluation --> TechBenchmarks["Technical Benchmarks"]
    Evaluation --> UserPref["User Preference Ratings"]
    
    TechBenchmarks --> MathCoding["Math/Coding Performance"]
    UserPref --> ChatBotArena["ChatBotArena Ranking"]
    
    subgraph Tradeoffs["Trade-offs"]
        ResponseLength["Response Length"]
        StyleChar["Style Characteristics"]
        PersonalityTraits["Personality Traits"]
        TechAccuracy["Technical Accuracy"]
    end
    
    ResponseLength --> OptBalance
    StyleChar --> OptBalance
    PersonalityTraits --> OptBalance
    TechAccuracy --> OptBalance
```

Examples of this balance in practice:

| Model | Observation |
|-------|-------------|
| Llama 3 Instruct | Scored high on ChatBotArena partly due to personality improvements |
| Starling Beta | Improved its position on ChatBotArena by 10 places through focused reward model training |
| Qwen | Noted that DPO led to "improvements in human preference evaluation but degradation in benchmark evaluation" |

The challenge lies in finding the right balance between response style and technical capability. While some RLHF papers claim unrealistic performance improvements (such as small models outperforming GPT-4), practical implementations must navigate these trade-offs carefully.

Sources: [chapters/18-style.md:23-59]()

## Conclusion

Product and UX considerations have become increasingly important as RLHF has matured from a purely technical alignment tool to a key component of product design. Character training, model specifications, and style optimization represent the frontier of RLHF applications, where the focus has shifted from simply improving model capabilities to crafting specific user experiences.

The navigation links in the repository ([templates/nav.js:68-76]()) show that this topic is positioned as an "Open Question" in the RLHF Book, indicating that these product-oriented aspects of RLHF remain an active area of development and research.

Sources: [templates/nav.js:68-76](), [chapters/19-character.md:9-13]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [book/favicon.ico](book/favicon.ico)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

The Build System is responsible for converting the RLHF book's source markdown files into multiple output formats (PDF, EPUB, HTML, and DOCX). It leverages Pandoc as the core conversion engine, with Make orchestrating the process, and supports features like cross-references, bibliographic citations, and mathematical equations. This document covers the build configuration, build process, output generation, and automated deployment. For information about the book content organization, see [Book Content Structure](#3).

Sources: [Makefile:1-20](), [README.md:26-42]()

## Build System Architecture

The build system consists of several interconnected components that transform markdown content into publication-ready formats.

### High-Level Architecture

```mermaid
flowchart TB
    subgraph "ContentSources"
        A["Markdown Chapters (chapters/*.md)"]
        B["Metadata.yml"]
        C["Images Directory (images/)"]
        D["Templates Directory (templates/)"]
        E["Bibliography (chapters/bib.bib)"]
    end
    
    subgraph "BuildProcess"
        F["Makefile"]
        G["Pandoc"]
        H["Filters (pandoc-crossref)"]
    end
    
    subgraph "OutputFormats"
        I["PDF (build/pdf/book.pdf)"]
        J["EPUB (build/epub/book.epub)"]
        K["HTML (build/html/index.html)"]
        L["DOCX (build/docx/book.docx)"]
    end
    
    A --> F
    B --> F
    C --> F
    D --> F
    E --> F
    
    F --> G
    H --> G
    
    G --> I
    G --> J
    G --> K
    G --> L
```

Sources: [Makefile:5-19](), [Makefile:53-58](), [README.md:72-84]()

### File Transformation Flow

```mermaid
flowchart LR
    A["CHAPTERS (chapters/*.md)"] --> B["Content Aggregation (awk)"]
    M["METADATA (metadata.yml)"] --> B
    
    subgraph "PandocProcessing"
        B --> C["CONTENT_FILTERS"]
        C --> D["PANDOC_COMMAND"]
        E["TEMPLATES (templates/)"] --> D
        F["ARGS (TOC, MATH, etc)"] --> D
        G["Format-specific ARGS"] --> D
    end
    
    D --> H["Output Files"]
    
    I["IMAGES (images/)"] -.-> H
    
    H --> J["book.pdf"]
    H --> K["book.epub"]
    H --> L["index.html"]
    H --> N["book.docx"]
```

Sources: [Makefile:22-46](), [README.md:44-57]()

## Configuration and Usage

The build system is configured through variables and targets defined in the Makefile.

### Key Configuration Variables

| Variable | Description | Value |
|----------|-------------|-------|
| `BUILD` | Output directory | `build` |
| `OUTPUT_FILENAME` | Base name for outputs | `book` |
| `OUTPUT_FILENAME_HTML` | HTML output filename | `index` |
| `CHAPTERS` | Source markdown files | `$(wildcard chapters/*.md)` |
| `TOC` | Table of contents settings | `--toc --toc-depth 3` |
| `METADATA_ARGS` | Metadata inclusion | `--metadata-file $(METADATA)` |
| `BIBLIOGRAPHY` | Citation settings | `--bibliography=chapters/bib.bib --citeproc --csl=templates/ieee.csl` |
| `FILTER_ARGS` | Pandoc filter settings | `--filter pandoc-crossref` |

Sources: [Makefile:5-32]()

### Build Targets

| Target | Description | Command |
|--------|-------------|---------|
| `all` or `book` | Build all formats | `make` |
| `pdf` | PDF output only | `make pdf` |
| `epub` | EPUB output only | `make epub` |
| `html` | HTML output only | `make html` |
| `docx` | DOCX output only | `make docx` |
| `latex` | LaTeX source output | `make latex` |
| `clean` | Remove all built files | `make clean` |
| `files` | Copy supporting files | `make files` |

Sources: [Makefile:80-84](), [Makefile:98-112](), [README.md:373-389]()

## HTML Website Structure

The build system creates a specialized structure for the HTML output to support both a comprehensive view and individual chapter pages.

```mermaid
flowchart TB
    A["build/html/index.html"] --> B["Main Landing Page"]
    
    A --> C["Chapter Navigation"]
    
    C --> D["build/html/c/01-introduction.html"]
    C --> E["build/html/c/02-installation.html"]
    C --> F["...additional chapters"]
    
    G["book.pdf"] -.-> B
    H["favicon.ico"] -.-> B
    
    I["images/"] -.-> D
    I -.-> E
    I -.-> F
    
    J["JavaScript Files (*.js)"] -.-> B
    J -.-> D
    J -.-> E
    J -.-> F
```

Sources: [Makefile:133-152](), [Makefile:208-218]()

## Build Process Details

### Content Aggregation

The build process begins by combining all chapter files with proper spacing:

```
CONTENT = awk 'FNR==1 && NR!=1 {print "\n\n"}{print}' $(CHAPTERS)
```

This concatenated content is then piped through optional filters before being processed by Pandoc.

Sources: [Makefile:22-23]()

### Format-Specific Processing

Each output format has specialized arguments and templates:

| Format | Template | Specific Arguments |
|--------|----------|-------------------|
| HTML | `templates/html.html` | `--standalone --to html5 --listings` |
| PDF | `templates/pdf.tex` | `--pdf-engine xelatex --listings` |
| EPUB | `templates/epub.html` | `--epub-cover-image $(COVER_IMAGE)` |
| DOCX | N/A | `--reference-doc templates/docx.docx` |

Each format also has its own build rule with specific post-processing steps, particularly for HTML which requires copying additional resources and generating individual chapter files.

Sources: [Makefile:42-46](), [Makefile:111-203]()

### Special Processing for LaTeX/PDF

The PDF output requires additional processing to handle LaTeX-specific requirements:

1. Generate LaTeX file with Pandoc
2. Copy images to the build directory
3. Normalize image paths
4. Fix Unicode characters for LaTeX compatibility
5. Copy bibliography files

This ensures that the PDF output displays correctly and that LaTeX can process all elements properly.

Sources: [Makefile:155-194]()

## Automated Deployment

The repository uses GitHub Actions to automatically build and deploy the book to GitHub Pages.

```mermaid
flowchart TB
    A["Git Push to main Branch"] --> B["GitHub Actions Workflow"]
    
    subgraph "BuildProcess"
        B --> C["Install Dependencies (brew)"]
        C --> D["Set up LaTeX PATH"]
        D --> E["Clean and Create build Directory"]
        E --> F["Run make and make files"]
    end
    
    F --> G["Setup GitHub Pages"]
    G --> H["Upload HTML Files"]
    H --> I["Deploy to GitHub Pages"]
    I --> J["Published at rlhfbook.com"]
```

The GitHub Actions workflow:
1. Installs required dependencies (Pandoc, Make, pandoc-crossref, BasicTeX)
2. Sets up the proper environment paths
3. Builds all formats using the Makefile
4. Uploads the HTML output to GitHub Pages
5. Deploys to the book's website

Sources: [.github/workflows/static.yml:1-78]()

## Dependencies and Requirements

Building the book requires several external tools:

| Dependency | Purpose | Installation (Linux) | Installation (Mac) |
|------------|---------|----------------------|-------------------|
| Pandoc | Core conversion engine | `apt-get install pandoc` | `brew install pandoc` |
| Make | Build orchestration | `apt-get install make` | `brew install make` |
| pandoc-crossref | Cross-references | N/A | `brew install pandoc-crossref` |
| LaTeX | PDF generation | `apt-get install texlive-fonts-recommended texlive-xetex` | `brew install --cask basictex` |

Sources: [README.md:44-69](), [.github/workflows/static.yml:27-41]()

## Customization Options

The build system supports several customization options:

1. **Content Filters**: Process markdown before conversion using pipe commands
   ```
   CONTENT_FILTERS = sed 's/@pagebreak/"<div style=\"page-break-before: always;\"><\/div>"/g'
   ```

2. **Templates**: Modify files in the `templates/` directory to change the appearance of output formats

3. **Build Configuration**: Adjust variables in the Makefile to change output paths, filenames, or Pandoc options

Sources: [README.md:320-338](), [README.md:396-401](), [Makefile:23-24]()

---

# Page: Website Architecture

# Website Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/static.yml](.github/workflows/static.yml)
- [book/HOSTING.md](book/HOSTING.md)
- [book/_redirects](book/_redirects)
- [netlify.toml](netlify.toml)

</details>



## Purpose and Overview

This document describes the architecture of the RLHF book website, detailing how content is rendered in browsers through HTML templates, styling, and JavaScript components. The architecture focuses on providing a clean, responsive reading experience with easy navigation between chapters.

For information about how the book is built from source files into various formats, see [Build System](#4).

Sources: [templates/html.html:1-126](), [templates/chapter.html:1-136]()

## Template Structure

The website uses two primary HTML templates:

1. **Home Page Template** (`html.html`): Used for the main landing page, including metadata, Open Graph tags, navigation, changelog, and acknowledgments.

2. **Chapter Template** (`chapter.html`): Used for individual chapter pages, with chapter-specific navigation, table of contents, and content rendering.

Both templates share common elements including header metadata, navigation components, footer, and styling references.

```mermaid
flowchart TB
    subgraph "Template Structure"
        H["html.html"]
        C["chapter.html"]
        
        subgraph "Common Components"
            META["Metadata & OG Tags"]
            NAV["Navigation Dropdown"]
            FOOTER["Footer & Citation"]
            CSS["Style References"]
            JS["JavaScript Components"]
        end
        
        subgraph "Home Page Elements"
            TITLE["Site Title"]
            CHANGELOG["Changelog Section"]
            ACK["Acknowledgements"]
        end
        
        subgraph "Chapter Elements"
            CH_TITLE["Chapter Title"]
            TOC["Table of Contents"]
            CONTENT["Chapter Content"]
            PREV_NEXT["Previous/Next Navigation"]
        end
    end
    
    H --> META
    H --> NAV
    H --> TITLE
    H --> CHANGELOG
    H --> ACK
    H --> FOOTER
    H --> CSS
    H --> JS
    
    C --> META
    C --> NAV
    C --> CH_TITLE
    C --> TOC
    C --> CONTENT
    C --> PREV_NEXT
    C --> FOOTER
    C --> CSS
    C --> JS
```

Sources: [templates/html.html:1-126](), [templates/chapter.html:1-136]()

## Navigation System

The website employs a custom web component for navigation using the `NavigationDropdown` element. This component provides an expandable/collapsible menu structure organizing all book chapters by section.

### NavigationDropdown Component

The `NavigationDropdown` is defined in `nav.js` as a custom HTML element that:

1. Creates an expandable button with navigation content
2. Handles toggle behavior through JavaScript
3. Organizes chapters into logical sections with hierarchical navigation

```mermaid
classDiagram
    class NavigationDropdown {
        -button: HTMLElement
        -content: HTMLElement
        -expanded: boolean
        +constructor()
        +attributeChangedCallback(name, oldValue, newValue)
        +static observedAttributes()
    }
    
    NavigationDropdown --> HTMLElement : extends
    
    class EventHandlers {
        +toggleNavigation()
    }
    
    NavigationDropdown --> EventHandlers : uses
    
    class DOMStructure {
        +dropdownButton
        +chevronIcon
        +dropdownContent
        +sectionBlocks
        +chapterLinks
    }
    
    NavigationDropdown --> DOMStructure : creates
```

The navigation dropdown renders sections with chapter links in a responsive grid layout. On mobile devices, it collapses to a single column for better readability.

Sources: [templates/nav.js:1-115](), [templates/style.css:378-483]()

## Content Rendering Pipeline

The book content flows from Markdown files through the build system to HTML pages. The rendering pipeline handles various content elements including math formulas, code blocks, tables, and images.

```mermaid
flowchart LR
    subgraph "Content Sources"
        MD["Markdown Files"]
    end
    
    subgraph "Rendering Components"
        TEMPLATE["chapter.html Template"]
        CSS["CSS Styling"]
        MATH["Math Rendering"]
        ANCHORS["Header Anchors"]
        TOC["Table of Contents"]
    end
    
    subgraph "User Experience"
        CHAPTERS["Chapter Content Display"]
        NAV["Section Navigation"]
        REFS["References & Citations"]
    end
    
    MD --> TEMPLATE
    TEMPLATE --> CHAPTERS
    TEMPLATE --> TOC
    TEMPLATE --> NAV
    TEMPLATE --> REFS
    
    CSS --> CHAPTERS
    MATH --> CHAPTERS
    ANCHORS --> CHAPTERS
```

### Header Anchors

The `header-anchors.js` script adds linkable anchors to all headings in the content. When clicked, these anchors copy the direct URL to that section to the clipboard, enabling easy sharing of specific sections.

```
heading → header-anchors.js → anchor link → copy URL functionality
```

Sources: [templates/header-anchors.js:1-45](), [templates/style.css:89-105]()

## Styling System

The website styling is defined in `style.css` and provides:

1. **Typography and Base Styles**: Font definitions, text sizing, and basic layout rules
2. **Responsive Design**: Media queries for different screen sizes (mobile, tablet, desktop)
3. **Content Element Styling**: Tables, code blocks, blockquotes, math formulas
4. **Interactive Elements**: Navigation dropdown, header anchors, links

### Key CSS Components

| Component | Purpose | CSS Location |
|-----------|---------|--------------|
| Base Typography | Defines fonts, sizes, and spacing | style.css:9-27 |
| Header Styling | Sets header appearance and spacing | style.css:76-135 |
| Table Formatting | Defines table borders and spacing | style.css:264-291 |
| Navigation Dropdown | Styles for expandable navigation | style.css:378-477 |
| Responsive Rules | Media queries for different devices | style.css:299-316 |
| Math Display | Formatting for MathJax equations | style.css:43-51 |
| Print Styles | Optimized formatting for printing | style.css:317-377 |

Sources: [templates/style.css:1-483]()

## Complete Website Component Relationship

This diagram illustrates how all the website components interact to deliver the final user experience:

```mermaid
flowchart TB
    subgraph "HTML Templates"
        HTML["html.html"]
        CHAPTER["chapter.html"]
    end
    
    subgraph "JavaScript Components"
        NAV_JS["nav.js"]
        ANCHOR_JS["header-anchors.js"]
    end
    
    subgraph "Styling"
        CSS["style.css"]
    end
    
    subgraph "Elements"
        META["Metadata & SEO"]
        NAV_COMP["navigation-dropdown Component"]
        HEADER_ANC["Header Anchors"]
        CONTENT["Chapter Content"]
        TOC["Table of Contents"]
        MATH["Math Rendering"]
        PREV_NEXT["Chapter Navigation"]
        FOOTER["Footer & Citation"]
    end
    
    HTML --> META
    HTML --> NAV_COMP
    HTML --> FOOTER
    
    CHAPTER --> META
    CHAPTER --> NAV_COMP
    CHAPTER --> CONTENT
    CHAPTER --> TOC
    CHAPTER --> PREV_NEXT
    CHAPTER --> FOOTER
    CHAPTER --> MATH
    
    NAV_JS --> NAV_COMP
    ANCHOR_JS --> HEADER_ANC
    
    CSS --> NAV_COMP
    CSS --> CONTENT
    CSS --> TOC
    CSS --> HEADER_ANC
    CSS --> PREV_NEXT
    CSS --> FOOTER
    CSS --> MATH
    
    CONTENT --> HEADER_ANC
```

Sources: [templates/html.html:1-126](), [templates/chapter.html:1-136](), [templates/nav.js:1-115](), [templates/header-anchors.js:1-45](), [templates/style.css:1-483]()

## Page Rendering Lifecycle

The following sequence explains how a chapter page is rendered when accessed:

1. Browser requests a chapter HTML file
2. Server returns the rendered HTML using the `chapter.html` template
3. Browser loads referenced CSS and JavaScript files
4. The `NavigationDropdown` component is initialized (collapsed by default)
5. `header-anchors.js` adds anchor links to all headings
6. MathJax processes and renders any mathematical notation
7. User can interact with navigation, anchors, and content

For the homepage, a similar process occurs using the `html.html` template with the navigation expanded by default.

Sources: [templates/html.html:60-76](), [templates/chapter.html:63-82]()

## Mobile Responsiveness

The website implements a mobile-first approach with responsive design for different screen sizes:

- **Mobile (< 480px)**: Single-column layout, larger text, collapsed navigation
- **Tablet (480px - 768px)**: Slightly larger text, navigation grid in single column
- **Desktop (> 768px)**: Full layout with three-column navigation grid

This responsiveness is achieved through CSS media queries and flexible grid layouts.

Sources: [templates/style.css:299-316](), [templates/style.css:470-483]()

---

# Page: Document Templates

# Document Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/templates/404.html](book/templates/404.html)
- [book/templates/chapter.html](book/templates/chapter.html)
- [book/templates/citation-tooltips.js](book/templates/citation-tooltips.js)
- [book/templates/copy-code.js](book/templates/copy-code.js)
- [book/templates/html.html](book/templates/html.html)
- [book/templates/library.html](book/templates/library.html)
- [book/templates/nav.js](book/templates/nav.js)
- [book/templates/style.css](book/templates/style.css)

</details>



This document describes the template system used in the RLHF Book repository for generating different output formats from markdown content. Document templates serve as the foundation for converting the book's content into multiple formats including HTML, PDF, EPUB, and DOCX. For information about the overall build system, see [Build System](#4).

Sources: [Makefile:45-46](), [README.md:396-402]()

## Template Overview

The RLHF Book repository uses [Pandoc](https://pandoc.org/) templates to control the appearance and structure of different output formats. Templates are located in the `templates/` directory and are referenced during the build process to generate the final output files.

```mermaid
flowchart TD
    subgraph "Template System"
        A["Markdown Content"] --> B["Pandoc Processor"]
        B --> C["Output Formats"]
        D["Document Templates"] --> B
        E["Metadata"] --> B
        F["Images"] --> B
        
        subgraph "Templates"
            G["html.html"] 
            H["pdf.tex"]
            I["epub.html"]
            J["docx.docx"]
        end
        
        subgraph "Output"
            K["HTML Website"]
            L["PDF Book"]
            M["EPUB Ebook"]
            N["DOCX Document"]
        end
        
        D --- G
        D --- H
        D --- I
        D --- J
        
        G --> K
        H --> L
        I --> M
        J --> N
    end
```

The repository includes four main template types:

1. **HTML Template** (`templates/html.html`): Used for generating the website version
2. **PDF Template** (`templates/pdf.tex`): Used for generating the PDF version
3. **EPUB Template** (`templates/epub.html`): Used for generating the ebook version
4. **DOCX Template** (`templates/docx.docx`): Used as a reference document for Word format

Sources: [Makefile:42-46](), [README.md:396-402]()

## Build Process Integration

Templates are integrated into the build process through the Makefile, which specifies the template to use for each output format along with format-specific arguments.

```mermaid
flowchart TB
    subgraph "Build Process"
        direction LR
        A["make command"] --> B{"Format Type"}
        
        B -->|"make html"| C["HTML Build Rule"]
        B -->|"make pdf"| D["PDF Build Rule"]
        B -->|"make epub"| E["EPUB Build Rule"]
        B -->|"make docx"| F["DOCX Build Rule"]
        
        C --> G["Pandoc with HTML_ARGS"]
        D --> H["Pandoc with PDF_ARGS"]
        E --> I["Pandoc with EPUB_ARGS"]
        F --> J["Pandoc with DOCX_ARGS"]
        
        G --> K["HTML Output"]
        H --> L["PDF Output"]
        I --> M["EPUB Output"]
        J --> N["DOCX Output"]
        
        O["Template Arguments"] --> G
        P["Template Arguments"] --> H
        Q["Template Arguments"] --> I
        R["Template Arguments"] --> J
    end
```

The template arguments are defined in the Makefile:

| Format | Template Argument | Template File |
|--------|-------------------|---------------|
| HTML   | `--template templates/html.html` | `templates/html.html` |
| PDF    | `--template templates/pdf.tex` | `templates/pdf.tex` |
| EPUB   | `--template templates/epub.html` | `templates/epub.html` |
| DOCX   | `--reference-doc templates/docx.docx` | `templates/docx.docx` |

Sources: [Makefile:42-46](), [Makefile:110-203]()

## HTML Template Structure

The HTML template is the most complex template in the repository, as it's responsible for generating the website version of the book. It includes HTML structure, metadata, styling, navigation, and content sections.

```mermaid
flowchart TD
    subgraph "HTML Template Structure"
        A["html.html Template"] --> B["Head Section"]
        A --> C["Body Section"]
        
        B --> D["Metadata"]
        B --> E["Styles"]
        B --> F["Scripts"]
        
        C --> G["Title Block"]
        C --> H["Navigation Dropdown"]
        C --> I["Content Section"]
        C --> J["Changelog Section"]
        C --> K["Acknowledgements Section"]
        C --> L["Footer Section"]
        
        I -.-> M["Populated with Markdown Content"]
        H -.-> N["Populated by nav.js"]
    end
```

Key components of the HTML template:

1. **Metadata**: Open Graph tags, title, and description for SEO
2. **Styles**: CSS styling for the webpage
3. **Scripts**: JavaScript for navigation and header anchors
4. **Navigation**: Custom `navigation-dropdown` element for book navigation
5. **Content Section**: Where the markdown content is inserted
6. **Changelog**: Section listing recent updates to the book
7. **Acknowledgements**: Credits section
8. **Footer**: Citation information and links

Sources: [templates/html.html:1-126]()

## EPUB Template Structure

The EPUB template is simpler than the HTML template, focused on creating an ebook structure with title page, cover image, and content.

```mermaid
flowchart TD
    subgraph "EPUB Template Structure"
        A["epub.html Template"] --> B["Head Section"]
        A --> C["Body Section"]
        
        B --> D["Metadata"]
        B --> E["Styles"]
        
        C --> F{"Condition Check"}
        
        F -->|"titlepage=true"| G["Title Page"]
        F -->|"coverpage=true"| H["Cover Image"]
        F -->|"else"| I["Content Section"]
        
        G --> J["Title"]
        G --> K["Subtitle"]
        G --> L["Author"]
        G --> M["Publisher"]
        G --> N["Date"]
        G --> O["Rights"]
        
        H --> P["SVG Cover Image Wrapper"]
        
        I -.-> Q["Populated with Markdown Content"]
    end
```

Sources: [templates/epub.html:1-68](), [Makefile:43]()

## DOCX Template

The DOCX template is a binary reference document that Pandoc uses to style the Word output. The template contains style definitions, formatting, and layout information.

```mermaid
flowchart LR
    subgraph "DOCX Template Usage"
        A["docx.docx Template"] --> B["Pandoc DOCX Processing"]
        C["Markdown Content"] --> B
        B --> D["Styled DOCX Output"]
        
        E["Style Definitions"] -.-> A
        F["Formatting"] -.-> A
        G["Layout"] -.-> A
    end
```

Sources: [Makefile:42](), [templates/docx.docx]()

## PDF Template

While not directly visible in the provided files, the PDF template (`templates/pdf.tex`) is mentioned in the Makefile. This is a LaTeX template used for generating the PDF version of the book.

The Makefile also contains a special rule for generating LaTeX output that can be compatible with arXiv:

```mermaid
flowchart TD
    subgraph "PDF/LaTeX Build Process"
        A["Markdown Content"] --> B["Pandoc with PDF_ARGS"]
        B --> C["LaTeX File"]
        C --> D["Post-Processing Steps"]
        D --> E["Final LaTeX File"]
        E --> F["PDF Generation"]
        
        G["PDF Template"] --> B
        
        D --> H["Image Path Fixing"]
        D --> I["Bibliography Copying"]
        D --> J["Unicode Normalization"]
    end
```

Sources: [Makefile:45](), [Makefile:154-194]()

## Template Variables and Placeholders

Pandoc templates use variables and placeholders that get replaced with actual content during processing. Common variables include:

| Variable | Description |
|----------|-------------|
| `$title$` | The document title |
| `$author$` | The document author |
| `$date$` | The document date |
| `$body$` | The main content of the document |
| `$toc$` | Table of contents |
| `$styles.html()$` | Includes styles from other files |
| `$math$` | Math rendering configuration |

These variables are defined in the metadata.yml file or directly in the markdown content.

Sources: [templates/html.html:31-36](), [templates/html.html:67-85](), [templates/epub.html:24-48]()

## Using Templates in the Build Process

The templates are referenced in the Makefile's build rules for each output format. The build process involves these steps:

1. Reading the markdown content and metadata
2. Applying content filters
3. Calling Pandoc with format-specific arguments including the template
4. Generating the output file
5. Performing post-processing tasks (copying images, fixing paths, etc.)

```mermaid
flowchart LR
    subgraph "Template Usage in Build"
        A["make command"] --> B["Content Collection"]
        B --> C["Content Filtering"]
        C --> D["Pandoc Processing"]
        D --> E["Output Generation"]
        E --> F["Post-Processing"]
        
        G["Markdown Files"] --> B
        H["Metadata.yml"] --> D
        I["Template Files"] --> D
        J["Format-specific Arguments"] --> D
    end
```

For HTML specifically, the build process includes:
1. Building the main index.html file
2. Building individual chapter HTML files using a chapter template
3. Copying images and JavaScript files to the build directory

Sources: [Makefile:111-152](), [Makefile:198-203]()

## Customizing Templates

Templates can be customized to change the appearance and structure of the output formats. This involves:

1. Modifying the template files in the `templates/` directory
2. Updating the Makefile if necessary (for different template paths or arguments)

For most formatting changes, you only need to edit the relevant template for the output format you want to modify.

Sources: [README.md:396-402]()

---

# Page: Diagram Generation

# Diagram Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/gemini-feedback/SKILL.md](.claude/skills/gemini-feedback/SKILL.md)
- [.claude/skills/push-to-pr/SKILL.md](.claude/skills/push-to-pr/SKILL.md)
- [.claude/skills/update-pr-body/SKILL.md](.claude/skills/update-pr-body/SKILL.md)
- [CLAUDE.md](CLAUDE.md)
- [book/chapters/appendix-00-references.md](book/chapters/appendix-00-references.md)
- [book/images/rlhf_schematic.png](book/images/rlhf_schematic.png)
- [book/images/rlhf_timeline.png](book/images/rlhf_timeline.png)
- [diagrams/Makefile](diagrams/Makefile)
- [diagrams/README.md](diagrams/README.md)
- [diagrams/scripts/generate_interleaved_thinking.py](diagrams/scripts/generate_interleaved_thinking.py)
- [diagrams/tikz/.gitignore](diagrams/tikz/.gitignore)
- [diagrams/tikz/grpo_tikz.tex](diagrams/tikz/grpo_tikz.tex)
- [diagrams/tikz/ppo_tikz.tex](diagrams/tikz/ppo_tikz.tex)
- [diagrams/tikz/reinforce_tikz.tex](diagrams/tikz/reinforce_tikz.tex)
- [diagrams/tikz/rlhf_schematic_tikz.tex](diagrams/tikz/rlhf_schematic_tikz.tex)
- [diagrams/tikz/rlhf_timeline_tikz.tex](diagrams/tikz/rlhf_timeline_tikz.tex)
- [diagrams/tikz/rloo_tikz.tex](diagrams/tikz/rloo_tikz.tex)
- [diagrams/tikz/styles_rlhf.tex](diagrams/tikz/styles_rlhf.tex)

</details>



This page documents the `diagrams/` subdirectory: its source files, generator scripts, build automation, and how produced images reach the book. For the broader build system that consumes these images, see [Build System](#4). For how images are referenced inside chapter Markdown files, see [Book Content Structure](#3).

---

## Purpose and Scope

The `diagrams/` directory is a self-contained pipeline for producing all figures used in the book. Sources are kept as editable code and data (Python scripts, YAML specs, TikZ/LaTeX files). The pipeline generates raster (PNG) and vector (SVG/PDF) outputs, which are then copied manually to `book/images/` for inclusion in chapters.

The outputs are considered **mockups** intended for iteration before professional artist refinement. The `diagrams/README.md` describes the design intent explicitly.

---

## Directory Structure

```
diagrams/
├── Makefile                  # Build automation (all/tokens/tikz/figures/clean)
├── README.md                 # Catalog and workflow guide
├── specs/
│   └── reward_models.yaml    # Token content, highlight positions, annotations
├── scripts/                  # Python/matplotlib generators
│   ├── generate_token_strips.py
│   ├── generate_multilane_strips.py
│   ├── generate_cartpole.py
│   ├── generate_tool_use.py
│   └── generate_interleaved_thinking.py
├── tikz/                     # TikZ/LaTeX source files
│   ├── styles_rlhf.tex       # Shared node/arrow styles
│   ├── ppo_tikz.tex
│   ├── grpo_tikz.tex
│   ├── rloo_tikz.tex
│   ├── reinforce_tikz.tex
│   ├── knowledge_distillation_tikz.tex
│   ├── synthetic_data_distillation_tikz.tex
│   ├── rlhf_schematic_tikz.tex
│   ├── rlhf_timeline_tikz.tex
│   └── .gitignore            # Excludes *.pdf, *.aux, *.log from version control
├── generated/                # Build output (not tracked by git)
│   ├── png/
│   ├── svg/
│   └── pdf/
└── feedback/                 # Gemini API review outputs
```

Sources: [diagrams/README.md:22-32](), [diagrams/Makefile:1-104](), [diagrams/tikz/.gitignore:1-3]()

---

## Diagram Types

The pipeline produces three categories of diagrams, each with a different toolchain.

### Diagram Type Summary

| Type | Sources | Generator | Make target | Book chapter |
|---|---|---|---|---|
| Token strip visualizations | `specs/reward_models.yaml` | `generate_token_strips.py`, `generate_multilane_strips.py` | `make tokens` | Ch 5 (Reward Models) |
| TikZ architecture diagrams | `tikz/*_tikz.tex` | `pdflatex` + `magick`/`convert`/`sips` + `pdf2svg` | `make tikz` | Ch 6, Ch 4, Ch 2 |
| Standalone figures | `scripts/generate_*.py` | `uv run python` + matplotlib | `make figures` | Ch 6, Ch 13, talks |

Sources: [diagrams/README.md:43-86](), [diagrams/Makefile:17-42]()

---

### Token Strip Visualizations

Horizontal token-sequence diagrams showing where supervision attaches for different reward model types. Data (token content, highlight positions, annotations) is defined in `specs/reward_models.yaml`.

Two generator scripts handle different layout modes:

- `generate_token_strips.py` — simple single-lane strips for `pref_rm_training` and `prm_training_inference`
- `generate_multilane_strips.py` — multi-lane strips with target and model output rows for `orm_training` and `value_fn_training`

Each script accepts `--output-dir` and `--format` arguments. Both PNG and SVG variants are generated per `make tokens`.

**Output files:**

| Output file | Script | Description |
|---|---|---|
| `pref_rm_training` | `generate_token_strips.py` | Pairwise comparison at EOS (chosen vs rejected) |
| `prm_training_inference` | `generate_token_strips.py` | 3-class labels at step boundaries |
| `orm_inference` | `generate_token_strips.py` | Per-token correctness probability |
| `value_fn_inference` | `generate_token_strips.py` | Per-token state values V(s) |
| `orm_training` | `generate_multilane_strips.py` | ORM multi-lane: tokens, labels, targets, outputs |
| `value_fn_training` | `generate_multilane_strips.py` | Value function multi-lane: training data flow |

Sources: [diagrams/Makefile:25-31](), [diagrams/README.md:44-57]()

---

### TikZ/LaTeX Architecture Diagrams

Box-and-arrow flow diagrams showing algorithm architectures. All diagrams share a common style sheet at `diagrams/tikz/styles_rlhf.tex`, which defines the following TikZ node styles:

| Style name | Fill | Meaning |
|---|---|---|
| `trained` | blue | Model updated during training |
| `frozen` | red | Model held fixed |
| `plain` | white | Data node (e.g., $s_t$, $a_t$, $A_t$) |
| `plainwide` | white | Wide data/computation node (e.g., GAE box) |
| `groupbox` | gray | Background enclosure for grouped samples |
| `operator` | white circle | Math operator (e.g., $\oplus$) |
| `feedbackarrow` | dashed | Gradient feedback path |

Sources: [diagrams/tikz/styles_rlhf.tex:1-89]()

Each `.tex` file is a standalone `article` document with a custom page geometry. The file naming convention is `<name>_tikz.tex`. The `ppo_tikz.tex`, `grpo_tikz.tex`, `rloo_tikz.tex`, and `reinforce_tikz.tex` diagrams all begin with `\input{styles_rlhf.tex}` to load the shared styles.

**Output files:**

| Output file | Source | Description |
|---|---|---|
| `ppo_tikz` | `ppo_tikz.tex` | PPO: value network, GAE, KL in reward |
| `grpo_tikz` | `grpo_tikz.tex` | GRPO: G outputs, group normalization, KL as loss |
| `rloo_tikz` | `rloo_tikz.tex` | RLOO: K outputs, leave-one-out baseline |
| `reinforce_tikz` | `reinforce_tikz.tex` | REINFORCE: single output, shaped reward |
| `knowledge_distillation_tikz` | `knowledge_distillation_tikz.tex` | Distillation pipeline |
| `synthetic_data_distillation_tikz` | `synthetic_data_distillation_tikz.tex` | Synthetic data distillation |
| `rlhf_schematic_tikz` | `rlhf_schematic_tikz.tex` | RLHF loop (Christiano et al. 2017) |
| `rlhf_timeline_tikz` | `rlhf_timeline_tikz.tex` | Timeline of key RLHF developments |

Sources: [diagrams/README.md:59-74](), [diagrams/tikz/ppo_tikz.tex:1-104](), [diagrams/tikz/grpo_tikz.tex:1-110](), [diagrams/tikz/rloo_tikz.tex:1-111](), [diagrams/tikz/reinforce_tikz.tex:1-85](), [diagrams/tikz/rlhf_schematic_tikz.tex:1-76](), [diagrams/tikz/rlhf_timeline_tikz.tex:1-139]()

---

### Standalone Figures

Individual Python/matplotlib scripts for concept-specific diagrams:

| Output file | Script | Description |
|---|---|---|
| `cartpole` | `generate_cartpole.py` | CartPole environment with state variables and actions |
| `tool_use_generation` | `generate_tool_use.py` | Tool use: interleaved generation with external execution |
| `interleaved_thinking` | `generate_interleaved_thinking.py` | Think/tool loop and multi-turn context management |

The `generate_interleaved_thinking.py` script is representative of the pattern used: it accepts `--output-dir`, `--format`, and `--dpi` arguments; calls `matplotlib` with `FancyBboxPatch` and `FancyArrowPatch`; and saves via `fig.savefig()`. Color constants are defined in a module-level `COLORS` dict, and block rendering is factored into `draw_block()` and `draw_arrow()` helpers.

Sources: [diagrams/scripts/generate_interleaved_thinking.py:1-257](), [diagrams/README.md:78-86](), [diagrams/Makefile:34-42]()

---

## Makefile Targets and Toolchain

**Title: Make target dependency flow**

```mermaid
flowchart TD
    all["make all"]
    tokens["make tokens"]
    tikz["make tikz"]
    figures["make figures"]
    clean["make clean"]

    all --> tokens
    all --> tikz
    all --> figures

    tokens --> t1["uv run python scripts/generate_token_strips.py\n--format png"]
    tokens --> t2["uv run python scripts/generate_token_strips.py\n--format svg"]
    tokens --> t3["uv run python scripts/generate_multilane_strips.py\n--format png"]
    tokens --> t4["uv run python scripts/generate_multilane_strips.py\n--format svg"]

    tikz --> tx1["pdflatex tikz/*_tikz.tex"]
    tx1 --> tx2["magick / convert / sips\n-density 400 -trim"]
    tx2 --> tx3["pdf2svg (optional)"]
    tx3 --> out_tikz["generated/pdf/ + png/ + svg/"]

    figures --> f1["uv run python scripts/generate_cartpole.py"]
    figures --> f2["uv run python scripts/generate_tool_use.py"]
    figures --> f3["uv run python scripts/generate_interleaved_thinking.py"]

    t1 & t2 & t3 & t4 --> out_tokens["generated/png/ + svg/"]
    f1 & f2 & f3 --> out_figures["generated/png/ + svg/"]

    clean --> rm["rm -rf generated/*\nrm -f tikz/*.pdf tikz/*.aux tikz/*.log"]
```

Sources: [diagrams/Makefile:17-87]()

### Tool Requirements by Target

| Make target | Required tools | Optional tools |
|---|---|---|
| `tokens` | `uv`, Python, `matplotlib` | — |
| `figures` | `uv`, Python, `matplotlib` | — |
| `tikz` | `pdflatex` (TeX Live), `magick` or `convert` or `sips` | `pdf2svg` (for SVG output) |

The Makefile detects available image conversion tools in priority order: `magick` (ImageMagick v7), then `convert` (ImageMagick v6), then `sips` (macOS built-in). Only `magick` and `convert` apply `-density 400 -trim`; `sips` is a fallback without trimming.

PDF-to-SVG conversion requires `pdf2svg`, installed via `brew install pdf2svg`. If absent, the SVG step is skipped with a printed warning.

Sources: [diagrams/Makefile:44-77](), [CLAUDE.md:69]()

### Pdflatex Execution Detail

The `tikz` target iterates over `tikz/*_tikz.tex` files. For each:
1. Runs `pdflatex -interaction=nonstopmode` from inside the `tikz/` directory (so `\input{styles_rlhf.tex}` resolves correctly).
2. Copies the resulting PDF to `generated/pdf/`.
3. Converts to PNG at 400 dpi with whitespace trimming.
4. Converts to SVG if `pdf2svg` is available.
5. Removes auxiliary files (`*.aux`, `*.log`, `*.pdf`) from `tikz/` — only `generated/` retains outputs.

The `PDFLATEX` variable defaults to `which pdflatex`, falling back to a hard-coded TeX Live path `/usr/local/texlive/2023basic/bin/universal-darwin/pdflatex`.

Sources: [diagrams/Makefile:15](), [diagrams/Makefile:47-76]()

---

## Output Directory Layout

**Title: File flow from source to book/images/**

```mermaid
flowchart LR
    specs["diagrams/specs/\nreward_models.yaml"]
    py["diagrams/scripts/\ngenerate_*.py"]
    tex["diagrams/tikz/\n*_tikz.tex\nstyles_rlhf.tex"]

    gen_png["diagrams/generated/png/\n*.png"]
    gen_svg["diagrams/generated/svg/\n*.svg"]
    gen_pdf["diagrams/generated/pdf/\n*.pdf"]

    book_img["book/images/\n*.png  *.svg"]
    chapters["book/chapters/\n*.md"]

    specs --> py
    py -->|"uv run python"| gen_png
    py -->|"uv run python"| gen_svg
    tex -->|"pdflatex"| gen_pdf
    gen_pdf -->|"magick / pdf2svg"| gen_png
    gen_pdf -->|"pdf2svg"| gen_svg

    gen_png -->|"manual copy"| book_img
    gen_svg -->|"manual copy"| book_img
    book_img -->|"![...](images/name.png)"| chapters
```

The copy step from `generated/` to `book/images/` is **manual** — there is no automated sync. The `CLAUDE.md` developer guide states: "Copy final versions to `book/images/` for use in chapters."

Sources: [diagrams/README.md:97-103](), [CLAUDE.md:54-67]()

---

## Naming and Image Reference Conventions

Per `CLAUDE.md`:

- Images go in `book/images/`
- Referenced in Markdown as: `![Description](images/filename.png){#fig:label}`
- Optional sizing: `{width=450px}`
- Cross-referenced in text with: `@fig:label`

The `diagrams/README.md` recommends a final naming scheme for artist-handoff SVGs: `fig_rm_{type}_{variant}.svg`.

PNG images destined for `book/images/` should be converted at 400 dpi (`-density 400`), while 300 dpi is acceptable for preview use.

Sources: [CLAUDE.md:47-50](), [CLAUDE.md:69](), [diagrams/README.md:106-113]()

---

## Gemini Feedback Loop

The `.claude/skills/gemini-feedback/` skill provides an automated review step using the Gemini API. After generating a diagram, a developer can invoke:

```
/gemini-feedback diagrams/generated/png/<name>.png "context string"
```

The skill reads the image, sends it to `gemini-2.5-flash` with a structured review prompt (overall assessment, specific visual issues, suggestions), and prints the response. This is part of the intended iteration cycle before artist handoff.

The `diagrams/feedback/` directory stores review outputs for reference.

Sources: [.claude/skills/gemini-feedback/SKILL.md:1-60](), [diagrams/README.md:97-103](), [CLAUDE.md:71-90]()

---

## Full Diagram Catalog

**Title: All diagram sources and their output file names**

```mermaid
graph LR
    subgraph "specs/"
        reward_models_yaml["reward_models.yaml"]
    end

    subgraph "scripts/"
        gen_token_strips["generate_token_strips.py"]
        gen_multilane_strips["generate_multilane_strips.py"]
        gen_cartpole["generate_cartpole.py"]
        gen_tool_use["generate_tool_use.py"]
        gen_interleaved["generate_interleaved_thinking.py"]
    end

    subgraph "tikz/"
        styles_rlhf["styles_rlhf.tex"]
        ppo_tikz_tex["ppo_tikz.tex"]
        grpo_tikz_tex["grpo_tikz.tex"]
        rloo_tikz_tex["rloo_tikz.tex"]
        reinforce_tikz_tex["reinforce_tikz.tex"]
        kd_tikz_tex["knowledge_distillation_tikz.tex"]
        sdd_tikz_tex["synthetic_data_distillation_tikz.tex"]
        rlhf_schema_tex["rlhf_schematic_tikz.tex"]
        rlhf_timeline_tex["rlhf_timeline_tikz.tex"]
    end

    subgraph "generated/png/"
        pref_rm["pref_rm_training.png"]
        prm["prm_training_inference.png"]
        orm_inf["orm_inference.png"]
        val_inf["value_fn_inference.png"]
        orm_tr["orm_training.png"]
        val_tr["value_fn_training.png"]
        cartpole_out["cartpole.png"]
        tool_out["tool_use_generation.png"]
        interleaved_out["interleaved_thinking.png"]
        ppo_out["ppo_tikz.png"]
        grpo_out["grpo_tikz.png"]
        rloo_out["rloo_tikz.png"]
        reinforce_out["reinforce_tikz.png"]
        kd_out["knowledge_distillation_tikz.png"]
        sdd_out["synthetic_data_distillation_tikz.png"]
        rlhf_schema_out["rlhf_schematic_tikz.png"]
        rlhf_timeline_out["rlhf_timeline_tikz.png"]
    end

    reward_models_yaml --> gen_token_strips
    reward_models_yaml --> gen_multilane_strips

    gen_token_strips --> pref_rm
    gen_token_strips --> prm
    gen_token_strips --> orm_inf
    gen_token_strips --> val_inf

    gen_multilane_strips --> orm_tr
    gen_multilane_strips --> val_tr

    gen_cartpole --> cartpole_out
    gen_tool_use --> tool_out
    gen_interleaved --> interleaved_out

    styles_rlhf --> ppo_tikz_tex
    styles_rlhf --> grpo_tikz_tex
    styles_rlhf --> rloo_tikz_tex
    styles_rlhf --> reinforce_tikz_tex

    ppo_tikz_tex --> ppo_out
    grpo_tikz_tex --> grpo_out
    rloo_tikz_tex --> rloo_out
    reinforce_tikz_tex --> reinforce_out
    kd_tikz_tex --> kd_out
    sdd_tikz_tex --> sdd_out
    rlhf_schema_tex --> rlhf_schema_out
    rlhf_timeline_tex --> rlhf_timeline_out
```

Sources: [diagrams/README.md:43-86](), [diagrams/Makefile:25-42](), [diagrams/Makefile:49-76]()

---

# Page: Repository Information

# Repository Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/gemini-feedback/SKILL.md](.claude/skills/gemini-feedback/SKILL.md)
- [.claude/skills/push-to-pr/SKILL.md](.claude/skills/push-to-pr/SKILL.md)
- [.claude/skills/update-pr-body/SKILL.md](.claude/skills/update-pr-body/SKILL.md)
- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [book/chapters/appendix-00-references.md](book/chapters/appendix-00-references.md)
- [book/favicon.ico](book/favicon.ico)
- [book/images/rlhf_schematic.png](book/images/rlhf_schematic.png)
- [book/images/rlhf_timeline.png](book/images/rlhf_timeline.png)
- [diagrams/scripts/generate_interleaved_thinking.py](diagrams/scripts/generate_interleaved_thinking.py)
- [diagrams/tikz/rlhf_schematic_tikz.tex](diagrams/tikz/rlhf_schematic_tikz.tex)
- [diagrams/tikz/rlhf_timeline_tikz.tex](diagrams/tikz/rlhf_timeline_tikz.tex)
- [pyproject.toml](pyproject.toml)

</details>



This document provides detailed technical information about the RLHF book repository structure, build system, licensing, and contribution guidelines. It covers the organization of files, how content is built into different formats, and relevant licensing considerations.

## Repository Structure

The RLHF book repository is built on the Pandoc book template and follows a specific organization pattern for content files, build configuration, and output formats.

### Repository Organization Diagram

```mermaid
graph TD
    root["Repository Root"]
    build["build/"]
    chapters["chapters/"]
    images["images/"]
    templates["templates/"]
    makefile["Makefile"]
    metadata["metadata.yml"]
    readme["README.md"]
    license_code["LICENSE-Code.md"]
    license_content["LICENSE-Content.md"]
    
    root --> build
    root --> chapters
    root --> images
    root --> templates
    root --> makefile
    root --> metadata
    root --> readme
    root --> license_code
    root --> license_content
    
    build --> pdf["pdf/"]
    build --> html["html/"]
    build --> epub["epub/"]
    build --> docx["docx/"]
    
    chapters --> md_files["Markdown Files (*.md)"]
    chapters --> bib["bib.bib"]
    
    images --> cover["cover.png"]
    images --> other_images["Other Images"]
    
    templates --> html_template["html.html"]
    templates --> pdf_template["pdf.tex"]
    templates --> epub_template["epub.html"]
    templates --> docx_template["docx.docx"]
    templates --> chapter_template["chapter.html"]
```

Sources: [README.md:74-84](), [.gitignore:1-13]()

### Key Directories and Files

| Directory/File | Purpose | Description |
|----------------|---------|-------------|
| `build/` | Output storage | Contains all generated output files organized by format (pdf, html, epub, docx) |
| `chapters/` | Content | Contains markdown files for book content and bibliography file |
| `images/` | Resources | Stores all images used in the book, including the cover image |
| `templates/` | Formatting | Contains templates for different output formats |
| `Makefile` | Build system | Defines build rules and dependencies for generating different output formats |
| `metadata.yml` | Configuration | Contains book metadata (title, author, etc.) |
| `README.md` | Documentation | Repository documentation and usage instructions |
| `LICENSE-Code.md` | Legal | MIT license for code |
| `LICENSE-Content.md` | Legal | Creative Commons license for content |

Sources: [README.md:74-84](), [.gitignore:1-13]()

## Build System Architecture

The repository uses a Makefile-based build system to convert markdown content into various output formats using Pandoc. The build system automates the process of compiling chapters, applying templates, and generating the final output files.

### Build Process Diagram

```mermaid
flowchart LR
    markdown["Markdown Chapters"]
    bib["Bibliography (bib.bib)"]
    meta["Metadata (metadata.yml)"]
    img["Images"]
    templates["Templates"]
    
    markdown --> makefile["Makefile"]
    bib --> makefile
    meta --> makefile
    img --> makefile
    templates --> makefile
    
    makefile --> pandoc["pandoc_command"]
    
    pandoc --> filters["content_filters"]
    
    filters --> pdf["PDF (build/pdf/book.pdf)"]
    filters --> html["HTML (build/html/index.html)"]
    filters --> epub["EPUB (build/epub/book.epub)"]
    filters --> docx["DOCX (build/docx/book.docx)"]
    filters --> latex["LaTeX (build/latex/book.tex)"]
```

Sources: [Makefile:1-39](), [Makefile:77-106]()

### Build Configuration

The build system is defined in the Makefile, which sets up various configuration options and build targets.

Key configuration variables:

| Variable | Description | Defined in |
|----------|-------------|------------|
| `BUILD` | Output directory for built files | [Makefile:7]() |
| `OUTPUT_FILENAME` | Base filename for outputs | [Makefile:9]() |
| `OUTPUT_FILENAME_HTML` | Filename for HTML output | [Makefile:10]() |
| `CHAPTERS` | Pattern for chapter files | [Makefile:12]() |
| `TOC` | Table of contents settings | [Makefile:13]() |
| `METADATA_ARGS` | Metadata file argument | [Makefile:14]() |
| `BIBLIOGRAPHY` | Bibliography settings | [Makefile:19]() |
| `FILTER_ARGS` | Pandoc filter arguments | [Makefile:32]() |
| `PANDOC_COMMAND` | Command to run Pandoc | [Makefile:38]() |

Sources: [Makefile:1-39]()

### Build Targets

The Makefile defines several build targets for generating different output formats:

| Target | Description | Output Location | Command |
|--------|-------------|-----------------|---------|
| `all` | Builds all formats | N/A | `make` |
| `book` | Builds all book formats | N/A | `make book` |
| `clean` | Removes the build directory | N/A | `make clean` |
| `epub` | Builds EPUB version | build/epub/book.epub | `make epub` |
| `html` | Builds HTML version | build/html/index.html | `make html` |
| `pdf` | Builds PDF version | build/pdf/book.pdf | `make pdf` |
| `docx` | Builds DOCX version | build/docx/book.docx | `make docx` |
| `latex` | Builds LaTeX version | build/latex/book.tex | `make latex` |
| `nested_html` | Builds individual HTML files | build/html/c/*.html | `make nested_html` |
| `files` | Copies support files | Various locations | `make files` |

Sources: [Makefile:80-153](), [Makefile:208-218]()

### HTML Output Structure

The HTML output consists of a main index.html file and individual HTML files for each chapter, creating a navigable web version of the book.

```mermaid
graph TD
    build_html["build/html/"]
    index["index.html (Main Page)"]
    c_dir["c/ (Chapter Directory)"]
    resources["Resources"]
    
    build_html --> index
    build_html --> c_dir
    build_html --> resources
    
    c_dir --> ch_files["Individual Chapter HTML Files"]
    c_dir --> ch_images["images/"]
    c_dir --> ch_js["JavaScript Files"]
    
    resources --> images["images/"]
    resources --> favicon["favicon.ico"]
    resources --> pdf["book.pdf"]
    resources --> js["JavaScript Files"]
    
    js --> nav_js["nav.js"]
    js --> anchors_js["header-anchors.js"]
```

Sources: [Makefile:100-102](), [Makefile:124-152](), [Makefile:208-216]()

## Licensing Structure

The repository uses dual licensing to address different components:

```mermaid
graph TD
    repo["Repository Content"]
    code["Code Components"]
    content["Book Content"]
    
    repo --> code
    repo --> content
    
    code --> makefile["Makefile"]
    code --> templates["Templates"]
    code --> js["JavaScript Files"]
    
    content --> chapters["Chapters (*.md)"]
    content --> images["Images"]
    
    mit["MIT License (LICENSE-Code.md)"]
    cc["CC BY-NC-SA 4.0 (LICENSE-Content.md)"]
    
    code --> mit
    content --> cc
```

Sources: [README.md:4-8](), [LICENSE-Code.md](), [LICENSE-Content.md]()

### License Details

| Component | License | Key Provisions |
|-----------|---------|----------------|
| **Code** | MIT License | - Permission to use, copy, modify, and distribute<br>- Must include original copyright notice<br>- No warranty provided |
| **Content** | CC BY-NC-SA 4.0 | - Attribution required<br>- Non-commercial use only<br>- Share-alike (derivative works must use same license) |

Sources: [README.md:4-8](), [LICENSE-Code.md:1-25](), [LICENSE-Content.md:1-437]()

## Citation Information

To cite the RLHF book in academic work, use the following BibTeX format:

```bibtex
@book{rlhf2024,
  author       = {Nathan Lambert},
  title        = {Reinforcement Learning from Human Feedback},
  year         = {2024},
  publisher    = {Online},
  url          = {https://rlhfbook.com}
}
```

Sources: [README.md:11-23]()

## Development and Contribution

### Required Tools

Building the book from source requires the following tools:

| Tool | Purpose | Installation (Linux) | Installation (macOS) |
|------|---------|----------------------|----------------------|
| Pandoc | Document converter | `sudo apt-get install pandoc` | `brew install pandoc` |
| Make | Build automation | `sudo apt-get install make` | `brew install make` |
| LaTeX | PDF generation | `sudo apt-get install texlive-fonts-recommended texlive-xetex` | Via MacTeX |
| pandoc-crossref | Cross-references | Via cabal or pip | `brew install pandoc-crossref` |

Sources: [README.md:44-71](), [README.md:276-283]()

### Build Workflow

The typical workflow for building the book:

1. Edit markdown files in the `chapters/` directory
2. Run `make` to build all formats or `make <format>` for a specific format
3. Run `make files` to copy additional files into the build directory
4. Check the output in the `build/` directory

For development, use `make clean` to remove all build artifacts before rebuilding.

Sources: [README.md:32-36](), [Makefile:80-87]()

### Content Creation Guidelines

When adding content to the book:

1. Create markdown files in the `chapters/` directory, preferably with numeric prefixes for ordering
2. Use `#` for chapter titles and `##` for sections
3. Reference other chapters using anchor links
4. Insert images using markdown syntax with optional sizing parameters
5. Insert tables with captions using `Table: Caption text` syntax
6. Add equations using LaTeX syntax between `$` delimiters

Sources: [README.md:110-257]()

## Known Issues and Limitations

- Links between chapters in the PDF are broken due to the nested structure used for the website
- Best practice is to avoid putting links to `rlhfbook.com` within the markdown files
- Non-HTML versions are not well-suited for web links

Sources: [README.md:38-41]()

---

# Page: Code Examples

# Code Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/README.md](code/README.md)
- [code/direct_alignment/README.md](code/direct_alignment/README.md)
- [code/direct_alignment/configs/simpo.yaml](code/direct_alignment/configs/simpo.yaml)
- [code/direct_alignment/train.py](code/direct_alignment/train.py)
- [code/images/wandb_direct_alignment.png](code/images/wandb_direct_alignment.png)

</details>



This page documents the `code/` directory of the rlhf-book repository, which contains standalone educational implementations of RLHF algorithms intended for hands-on experimentation. The implementations are designed to be readable and self-contained, not production-scale. For the mathematical derivations and conceptual explanations that these implementations accompany, see pages [2.1](#2.1), [2.2](#2.2), and [2.3](#2.3). For details on the broader repository build system, see [4](#4).

---

## Directory Overview

The `code/` directory contains three independent training modules, each corresponding to a chapter in the RLHF Book:

| Directory | Chapter | Algorithms |
|---|---|---|
| `policy_gradients/` | Chapter 6 | REINFORCE, RLOO, PPO, GRPO, Dr. GRPO, GSPO, CISPO |
| `reward_models/` | Chapter 5 | Preference RM (Bradley-Terry), ORM, PRM |
| `direct_alignment/` | Chapter 8 | DPO, cDPO, IPO, SimPO, ORPO, KTO |

All three modules share a common Python environment configured through `code/pyproject.toml` and managed with `uv`.

Sources: [code/README.md:1-50]()

---

## Installation

All modules are installed together via the shared `uv` environment:

```bash
cd code/
uv sync
```

Python 3.12+ is required. On x86_64 systems, Flash Attention is installed for training speedups. On aarch64 (e.g., DGX Spark), the code automatically uses PyTorch SDPA instead.

Sources: [code/README.md:35-56]()

---

## Module: `policy_gradients/`

Implements policy gradient algorithms for language model training on procedural reasoning tasks. This module originates from the community repository `zafstojano/policy-gradients` (Apache 2.0).

### Available Algorithms

| Algorithm | Config File | Reference |
|---|---|---|
| REINFORCE | `reinforce.yaml` | Williams (1992) |
| RLOO | `rloo.yaml` | Ahmadian et al., 2024 |
| PPO | `ppo.yaml` | Schulman et al., 2017 |
| GRPO | `grpo.yaml` | Shao et al., 2024 |
| Dr. GRPO | `drgrpo.yaml` | Liu et al., 2025 |
| GSPO | `gspo.yaml` | Zheng et al., 2025 |
| CISPO | `cispo.yaml` | MiniMax, 2025 |

Training is launched via:

```bash
uv run python -m policy_gradients.train --config policy_gradients/configs/grpo.yaml
```

Sources: [code/README.md:57-89]()

---

## Module: `reward_models/`

Implements three reward model variants, derived from `myhott163com/RLHF_ORM_PRM` (MIT). All three train on Qwen3 base models.

### Available Reward Models

| Script | Type | Training Signal | Dataset |
|---|---|---|---|
| `train_preference_rm` | Preference RM | Bradley-Terry pairwise loss | UltraFeedback |
| `train_orm` | Outcome Reward Model | Binary correctness classification | GSM8K |
| `train_prm` | Process Reward Model | Step-level classification `{-1, 0, 1}` | PRM800K |

The Preference RM loss is `−log(sigmoid(r_chosen − r_rejected))`, matching the approach used in InstructGPT and Llama 2.

Training commands:

```bash
uv run python -m reward_models.train_preference_rm
uv run python -m reward_models.train_orm
uv run python -m reward_models.train_prm
```

> **Note:** The reward model module is experimental and may need hyperparameter tuning for clean training curves.

Sources: [code/README.md:91-130]()

---

## Module: `direct_alignment/`

The most complete of the three modules. Implements six direct alignment algorithms in a shared training framework with configurable loss functions, YAML-based configuration, in-loop sample generation, and Weights & Biases logging.

### Validation Status

| Algorithm | Paper | Status |
|---|---|---|
| DPO | Rafailov et al., 2023 | ✅ Validated |
| cDPO | Same as DPO | ✅ Validated |
| IPO | Azar et al., 2023 | ✅ Validated |
| SimPO | Meng et al., 2024 | ⚠️ Noisy — under investigation |
| ORPO | Hong et al., 2024 | ⚠️ Noisy — under investigation |
| KTO | Ethayarajh et al., 2024 | ✅ Validated |

Sources: [code/direct_alignment/README.md:1-19]()

### File Structure

The module is structured into four Python source files plus configuration YAMLs:

**`direct_alignment/` layout:**

| File | Role |
|---|---|
| `train.py` | CLI entrypoint and main training loop |
| `loss.py` | All loss function implementations |
| `config.py` | `Config` dataclass and `load_config` |
| `data.py` | Dataset loading and `PreferenceBatch` |
| `configs/dpo.yaml` | DPO training configuration |
| `configs/ipo.yaml` | IPO training configuration |
| `configs/simpo.yaml` | SimPO training configuration |
| `configs/orpo.yaml` | ORPO training configuration |
| `configs/kto.yaml` | KTO training configuration |
| `experiments/` | Dated run ledgers and sweep notes |

Sources: [code/direct_alignment/README.md:248-264]()

---

### Architecture Diagram: `direct_alignment` Module

**Data and control flow through the direct_alignment module**

```mermaid
flowchart TD
    cli["main_cli()
    (train.py)"]
    cfg["Config
    (config.py)"]
    loadcfg["load_config()"]
    dataloader["create_dataloader()
    (data.py)"]
    pb["PreferenceBatch
    (data.py)"]
    lossfn["get_loss_function()
    (loss.py)"]
    policymodel["load_model()
    policy_model"]
    refmodel["load_ref_model()
    ref_model"]
    trainstep["train_step()"]
    fwdpass["forward_pass()"]
    computelogprobs["compute_logprobs()
    (loss.py)"]
    orpoloss["ORPOLoss"]
    dpoloss["DPOLoss / IPOLoss / KTOLoss / SimPOLoss"]
    gensamples["generate_samples()"]
    logwandb["log_samples_to_wandb()"]
    wandb["wandb.log()"]

    cli --> loadcfg --> cfg
    cfg --> policymodel
    cfg --> refmodel
    cfg --> dataloader
    cfg --> lossfn
    dataloader --> pb
    pb --> trainstep
    policymodel --> trainstep
    refmodel --> trainstep
    lossfn --> trainstep
    trainstep --> fwdpass
    fwdpass --> computelogprobs
    trainstep --> orpoloss
    trainstep --> dpoloss
    trainstep --> wandb
    trainstep --> gensamples
    gensamples --> logwandb
    logwandb --> wandb
```

Sources: [code/direct_alignment/train.py:1-50](), [code/direct_alignment/train.py:493-747]()

---

### `train.py` — Training Loop

The `main_cli()` function [code/direct_alignment/train.py:749-797]() parses CLI arguments and delegates to `main()` [code/direct_alignment/train.py:493-747]().

**Key functions in `train.py`:**

| Function | Lines | Purpose |
|---|---|---|
| `main_cli()` | [code/direct_alignment/train.py:749-797]() | CLI argument parsing; merges YAML config with CLI overrides |
| `main()` | [code/direct_alignment/train.py:493-747]() | Orchestrates training loop, W&B init, scheduler, sampling |
| `load_model()` | [code/direct_alignment/train.py:59-86]() | Loads policy model and tokenizer with attention impl selection |
| `load_ref_model()` | [code/direct_alignment/train.py:89-105]() | Loads frozen reference model (no grad, no checkpointing) |
| `forward_pass()` | [code/direct_alignment/train.py:108-140]() | Computes per-sequence log probabilities using `response_mask` |
| `train_step()` | [code/direct_alignment/train.py:170-268]() | Single micro-batch step; handles ORPO separately |
| `compute_nll_loss()` | [code/direct_alignment/train.py:143-167]() | NLL loss over response tokens only (used by ORPO) |
| `get_attn_implementation()` | [code/direct_alignment/train.py:36-44]() | Selects `flash_attention_2` or `sdpa` based on platform |
| `seed_everything()` | [code/direct_alignment/train.py:47-56]() | Sets seeds for reproducibility |
| `generate_samples()` | [code/direct_alignment/train.py:362-454]() | Generates model completions for qualitative inspection |
| `log_samples_to_wandb()` | [code/direct_alignment/train.py:457-491]() | Logs sample table to W&B |
| `load_sample_prompt_pool()` | [code/direct_alignment/train.py:312-333]() | Reads prompt pool from file or uses built-in defaults |
| `select_sample_prompts()` | [code/direct_alignment/train.py:336-359]() | Picks prompts via `fixed`, `round_robin`, or `random` strategy |

#### Reference Model Handling

SimPO and ORPO do not use a reference model. The training loop checks `cfg.loss` and skips `load_ref_model()` for those two algorithms [code/direct_alignment/train.py:511-517]().

Both SimPO and ORPO use `average_log_prob=True` in `forward_pass()`, while DPO/IPO/KTO use summed log probabilities [code/direct_alignment/train.py:534-536]().

#### ORPO Special Case in `train_step()`

ORPO requires an NLL loss component on the chosen sequence in addition to the preference loss. The `train_step()` function checks `isinstance(loss_fn, ORPOLoss)` and runs a second forward pass to compute `compute_nll_loss()` before calling the loss function [code/direct_alignment/train.py:228-244]().

#### Gradient Accumulation

Micro-batch losses are scaled by `1 / gradient_accumulation_steps` before calling `.backward()`. The optimizer step and gradient clip happen only when `(step_in_accumulation + 1) % gradient_accumulation_steps == 0` [code/direct_alignment/train.py:253-261]().

Sources: [code/direct_alignment/train.py:170-268](), [code/direct_alignment/train.py:493-600]()

---

### `loss.py` — Loss Functions

The loss module is selected at runtime by `get_loss_function()`, which returns the appropriate callable based on `cfg.loss`.

**Loss Function Summary**

| Algorithm | Key Formula | Reference Model? | Log-prob scaling |
|---|---|---|---|
| DPO | `−sigmoid(β(π_logratios − ref_logratios))` | Yes | Sum |
| cDPO | DPO with label smoothing on target | Yes | Sum |
| IPO | `(logits − 1/(2β))²` | Yes | Sum |
| SimPO | `−sigmoid(β(avg_logp_chosen − avg_logp_rejected) − γ)` | No | Average |
| ORPO | `NLL_chosen + λ · odds_ratio_loss` | No | Average |
| KTO | Prospect-theory loss with KL reference point | Yes | Sum |

**DPO core computation** (from the README illustration):

```
pi_logratios  = policy_chosen_logps  - policy_rejected_logps
ref_logratios = reference_chosen_logps - reference_rejected_logps
logits        = pi_logratios - ref_logratios
loss          = -F.logsigmoid(beta * logits)
```

**IPO target margin**: With `beta=0.1`, the squared-error target is `1/(2*0.1) = 5.0`, so early IPO losses (~10–25) are expected to be much larger than DPO (~0.5–0.7). This is by design.

**KTO** estimates the KL reference point from the current batch (a simplification over the full paper's separate KL sample batch):

```
KL           = mean(all_logratios).clamp(min=0)
loss_chosen   = 1 - sigmoid(β * (chosen_logratio  - KL))
loss_rejected = 1 - sigmoid(β * (KL - rejected_logratio))
```

Sources: [code/direct_alignment/README.md:49-94]()

---

### `config.py` — Configuration

The `Config` dataclass holds all hyperparameters. `load_config()` reads a YAML file into a `Config` instance. CLI arguments in `main_cli()` override individual fields on the loaded `Config` object [code/direct_alignment/train.py:782-793]().

**Key configuration parameters:**

| Parameter | Role |
|---|---|
| `loss` | Algorithm selector: `dpo`, `cdpo`, `ipo`, `simpo`, `orpo`, `kto` |
| `beta` | Regularization strength (see per-algorithm table below) |
| `gamma` | SimPO margin parameter (SimPO only) |
| `label_smoothing` | Smoothing coefficient (cDPO only) |
| `max_length` | Max total sequence length (prompt + response) |
| `max_prompt_length` | Max prompt tokens (truncated from left if exceeded) |
| `max_completion_length` | Max completion tokens (truncated from right) |
| `truncation_mode` | `keep_end` (default) or `keep_start` |
| `gradient_accumulation_steps` | Micro-batches per optimizer step |
| `sample_every` | Frequency (optimizer steps) for in-loop generation |
| `sample_prompt_strategy` | `fixed`, `round_robin`, or `random` |
| `sample_prompts_file` | Optional `.txt` or `.json` file of custom prompts |
| `wandb_project` | W&B project name; `null` disables logging |

**Recommended `beta` and `learning_rate` by algorithm:**

| Algorithm | `beta` | `learning_rate` |
|---|---|---|
| DPO | 0.1–0.5 | 5e-6 |
| IPO | 0.1 | 5e-6 |
| SimPO | 2.0–2.5 | 8e-7 to 1e-6 |
| ORPO | 0.1 | 1e-6 |

Sources: [code/direct_alignment/README.md:105-137](), [code/direct_alignment/configs/simpo.yaml:1-49]()

---

### `data.py` — Dataset Loading

`create_dataloader()` loads HuggingFace datasets and returns a `DataLoader` yielding `PreferenceBatch` objects. The default dataset is `argilla/ultrafeedback-binarized-preferences-cleaned` (~60k preference pairs). Any dataset with `prompt`, `chosen`, and `rejected` columns is compatible.

The `PreferenceBatch` dataclass holds tokenized tensors for both the chosen and rejected sequences, including separate `response_mask` tensors that mark which tokens belong to the response (not the prompt). Loss computation in `forward_pass()` and `compute_nll_loss()` applies these masks so gradients only flow through response tokens.

**Truncation behavior**: When a total sequence exceeds `max_length`, tokens are removed from the left (prompt side) by default to preserve the response tokens, since only response tokens contribute to the loss.

Sources: [code/direct_alignment/README.md:139-151](), [code/direct_alignment/README.md:267-284]()

---

### In-Loop Sample Generation

During training, the loop calls `generate_samples()` every `cfg.sample_every` optimizer steps. Prompts are drawn from a pool of 16 built-in defaults [code/direct_alignment/train.py:292-309]() or from a custom file specified by `sample_prompts_file`.

**Prompt selection strategies** (controlled by `sample_prompt_strategy`):

| Strategy | Behavior |
|---|---|
| `fixed` | Always uses the first `k` prompts |
| `round_robin` | Rotates through the pool across sampling events |
| `random` | Samples `k` prompts at random each event |

Generated samples are logged to W&B as a structured table via `log_samples_to_wandb()` [code/direct_alignment/train.py:457-491](), including metadata: `prompt_id`, `do_sample`, `temperature`, `top_p`, `max_new_tokens`, and `max_input_tokens`.

**Sampling flow diagram:**

```mermaid
sequenceDiagram
    participant "main()" as main
    participant "select_sample_prompts()" as select
    participant "generate_samples()" as gen
    participant "log_samples_to_wandb()" as logfn
    participant "wandb" as wb

    main->>select: "prompt_pool, strategy, sample_event_idx"
    select-->>main: "prompt_entries [{prompt_id, prompt}]"
    main->>gen: "policy_model, tokenizer, prompt_entries"
    gen->>gen: "apply_chat_template() → tokenize → model.generate()"
    gen-->>main: "samples [{prompt, response, metadata}]"
    main->>logfn: "samples, step, strategy"
    logfn->>wb: "wandb.Table + wandb.log()"
```

Sources: [code/direct_alignment/train.py:312-491](), [code/direct_alignment/train.py:652-679]()

---

### Weights & Biases Logging

W&B is initialized in `main()` based on `cfg.wandb_project` [code/direct_alignment/train.py:567-577](). Environment variables override config values:

| Environment Variable | Effect |
|---|---|
| `WANDB_PROJECT` | Overrides `wandb_project` from config |
| `WANDB_RUN_NAME` | Overrides auto-generated run name |
| `WANDB_MODE=disabled` | Turns off all W&B logging |
| `HF_TOKEN` | Required for gated HuggingFace models |

Per-step metrics logged include `loss`, `grad_norm`, `learning_rate`, `epoch`, and `hours_elapsed`. Algorithm-specific metrics (e.g., `accuracy`, `reward_margin`) are emitted by each loss function and included automatically.

All reference runs are public at `wandb.ai/natolambert/rlhf-book`.

Sources: [code/README.md:167-191](), [code/direct_alignment/train.py:567-644]()

---

### Memory Requirements

Profiled on OLMo-2-0425-1B-SFT with DGX Spark (119.7 GB unified memory):

| Batch Size | `max_length=512` | `max_length=1024` | `max_length=2048` | `max_length=4096` |
|---|---|---|---|---|
| 1 | 20% | 21% | 21% | 24% |
| 2 | 21% | 21% | 24% | 28% |
| 4 | 21% | 24% | 28% | 35% |
| 8 | 24% | 28% | 35% | 53% |
| 16 | 28% | 35% | 53% | ~85%+ |

Recommended: `batch_size=8`, `max_length=2048`, `gradient_accumulation_steps=8` (effective batch 64).

For smaller GPUs with gradient checkpointing: ~8–10 GB for a 1B model, ~15–20 GB for a 3B model.

Sources: [code/direct_alignment/README.md:153-165]()

---

## Quick-Start Command Reference

```bash
# Setup
cd code/
uv sync

# Policy gradients
uv run python -m policy_gradients.train --config policy_gradients/configs/grpo.yaml

# Reward models
uv run python -m reward_models.train_preference_rm
uv run python -m reward_models.train_orm
uv run python -m reward_models.train_prm

# Direct alignment — config file
uv run python -m direct_alignment.train --config direct_alignment/configs/dpo.yaml

# Direct alignment — CLI overrides
uv run python -m direct_alignment.train --loss dpo --max_samples 1000

# Direct alignment — with W&B
WANDB_PROJECT=rlhf-book uv run python -m direct_alignment.train --loss ipo
```

Sources: [code/README.md:57-148](), [code/direct_alignment/README.md:33-47]()

---

## Known Limitations and Open TODOs

The following gaps are documented for community contribution:

| Item | Description |
|---|---|
| Unpaired KTO data | `data.py` only supports paired `prompt/chosen/rejected`; unpaired `prompt/response/label` format is not yet supported |
| Reference logprob caching | Reference model log-probs are recomputed every batch; caching would reduce memory and compute |
| Base model support | Models without a chat template configured are not supported |
| Evaluation integration | `log_every` and `eval_every` config options are defined but not yet wired up |
| Length-normalized DPO | A `dpo_norm` variant (average log-probs + reference model) is not yet implemented |
| SimPO / ORPO stability | Both algorithms are still being tuned; configs and training curves are actively being debugged |

Sources: [code/direct_alignment/README.md:286-302]()