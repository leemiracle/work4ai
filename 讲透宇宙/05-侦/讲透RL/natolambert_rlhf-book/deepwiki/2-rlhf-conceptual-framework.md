<!-- source: DeepWiki mcp.deepwiki.com · repo natolambert/rlhf-book · page 2 RLHF Conceptual Framework · fetched 2026-12-07 -->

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

