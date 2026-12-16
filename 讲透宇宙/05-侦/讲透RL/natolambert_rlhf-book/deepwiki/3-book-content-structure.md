<!-- source: DeepWiki mcp.deepwiki.com · repo natolambert/rlhf-book · page 3 Book Content Structure · fetched 2026-12-07 -->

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

