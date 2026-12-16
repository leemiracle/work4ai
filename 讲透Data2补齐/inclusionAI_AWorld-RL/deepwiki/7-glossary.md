<!-- source: DeepWiki mcp.deepwiki.com · repo inclusionAI/AWorld-RL · page 7 Glossary · fetched 2026-11-22 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [EnvTuning/README.md](EnvTuning/README.md)
- [EnvTuning/data/bfcl_test.parquet](EnvTuning/data/bfcl_test.parquet)
- [EnvTuning/data/bfcl_train_base.parquet](EnvTuning/data/bfcl_train_base.parquet)
- [EnvTuning/data/bfcl_val.parquet](EnvTuning/data/bfcl_val.parquet)
- [EnvTuning/scripts/run_multi_turn_fc_grpo_stage1.sh](EnvTuning/scripts/run_multi_turn_fc_grpo_stage1.sh)
- [FunReason-MT/pipeline.png](FunReason-MT/pipeline.png)
- [RAG-R1/README.md](RAG-R1/README.md)
- [RAG-R1/data/SFT/SFT_train_data.json](RAG-R1/data/SFT/SFT_train_data.json)
- [RAG-R1/data/SFT/SFT_train_data_mq.json](RAG-R1/data/SFT/SFT_train_data_mq.json)
- [RAG-R1/requirements.txt](RAG-R1/requirements.txt)
- [README.md](README.md)
- [StressWeb/website_simulatior/inject_failure_perturbation.py](StressWeb/website_simulatior/inject_failure_perturbation.py)
- [StressWeb/website_simulatior/inject_html_popup_perturbation.py](StressWeb/website_simulatior/inject_html_popup_perturbation.py)
- [StressWeb/website_simulatior/inject_layout_chaos_perturbation.py](StressWeb/website_simulatior/inject_layout_chaos_perturbation.py)
- [StressWeb/website_simulatior/inject_semantic_conflict_perturbation.py](StressWeb/website_simulatior/inject_semantic_conflict_perturbation.py)
- [V2P/README.md](V2P/README.md)
- [V2P/assets/ .png](V2P/assets/ .png)
- [V2P/assets/screen_spot_pro_accuracy.png](V2P/assets/screen_spot_pro_accuracy.png)
- [V2P/assets/screen_spot_v2_accuracy.png](V2P/assets/screen_spot_v2_accuracy.png)
- [V2P/src/V2P/inference.py](V2P/src/V2P/inference.py)

</details>



This page provides technical definitions and code pointers for core concepts, architectural components, and domain-specific terminology used throughout the AWorld-RL repository.

## 1. System-Wide Concepts

Concepts shared across multiple subsystems (FunReason-MT, EnvTuning, RAG-R1, V2P, StressWeb).

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Agentic Learning** | A paradigm where models learn through iterative environmental interaction and feedback rather than static trajectory imitation. | [README.md:41-47]() |
| **Multi-Turn Interaction** | Conversations involving multiple exchanges where the agent's state persists and influences subsequent tool calls. | [EnvTuning/README.md:38-40]() |
| **veRL** | The underlying reinforcement learning framework used for PPO and GRPO training across subsystems. | [EnvTuning/README.md:97-103]() |
| **GRPO** | Group Relative Policy Optimization; an RL algorithm that estimates advantages within a group of samples, used extensively in tool-use training. | [EnvTuning/scripts/run_multi_turn_fc_grpo_stage1.sh:49-49]() |

**Sources:** [README.md:41-47](), [EnvTuning/README.md:38-40](), [EnvTuning/README.md:97-103](), [EnvTuning/scripts/run_multi_turn_fc_grpo_stage1.sh:49-49]()

---

## 2. EnvTuning & Tool-Use Terminology

Terms specific to the environment-based reinforcement learning pipeline for function calling.

### Core Entities
*   **Actionable Augmentation**: The process of converting environment execution failures into descriptive hints (e.g., missing parameters) to provide a denser learning signal. [EnvTuning/README.md:49-51]()
*   **Progress Reward**: A dense reward signal calculated based on execution outcomes and turn-by-turn state changes, preventing the "sparse reward" problem. [EnvTuning/README.md:51-52]()
*   **Four-Stage Curriculum**: A training sequence moving from basic syntax to complex multi-turn scenarios and final real-world alignment. [EnvTuning/README.md:49-50]()

### Environment Simulation
*   **BFCL**: Berkeley Function Call Leaderboard; the primary benchmark and environment suite used for training tool-use agents. [EnvTuning/README.md:61-61]()
*   **Interaction Mode**: A training configuration where the reward model is derived from a live virtual machine or simulator rather than static labels. [EnvTuning/README.md:146-150]()

**Sources:** [EnvTuning/README.md:49-52](), [EnvTuning/README.md:61-61](), [EnvTuning/README.md:146-150]()

---

## 3. RAG-R1: Deep Search Terminology

Concepts related to reasoning-incentivized search and retrieval.

*   **Multi-Query Parallelism**: An architectural innovation allowing the LLM to generate and execute multiple search queries simultaneously to reduce latency and improve robustness. [RAG-R1/README.md:19-21]()
*   **KILT Corpus**: The knowledge source (Wikipedia 2019) used for indexing and retrieval. [RAG-R1/README.md:45-45]()
*   **BGE-large-en-v1.5**: The default embedding model used for generating vector representations of the corpus. [RAG-R1/README.md:45-45]()
*   **Tag-based Protocol**: The specific XML-style tokens used to structure reasoning: `<think>`, `<search>`, `<information>`, and `<answer>`. [RAG-R1/README.md:106-110]()

**Sources:** [RAG-R1/README.md:19-21](), [RAG-R1/README.md:45-45](), [RAG-R1/README.md:106-110]()

---

## 4. V2P: GUI Grounding Terminology

Technical terms for coordinate-free visual grounding.

*   **Valley-to-Peak (V2P)**: A method that transforms visual attention from "valleys" (background distractions) to "peaks" (element centers). [V2P/README.md:19-19]()
*   **Suppression Attention**: A mechanism in the model architecture designed to minimize background noise during GUI element localization. [V2P/README.md:19-19]()
*   **Gaussian Heatmap Labels**: Training labels inspired by Fitts' Law that distinguish between element centers and edges. [V2P/README.md:19-19]()
*   **Pointer Tokens**: Special tokens (`pointer_start`, `pointer_pad`, `pointer_end`) used to trigger and delineate coordinate-free grounding outputs. [V2P/src/V2P/inference.py:13-17]()

**Sources:** [V2P/README.md:19-19](), [V2P/src/V2P/inference.py:13-17]()

---

## 5. Architectural Mapping Diagrams

### Diagram 1: V2P Inference Data Flow
This diagram maps the natural language concept of "Coordinate-free Grounding" to specific code entities in the `V2P` subsystem.

```mermaid
graph TD
    subgraph "Natural Language Concept: Coordinate-free Grounding"
        A["User Query + Screenshot"] --> B["Vision Backbone"]
        B --> C["Attention Peak Detection"]
        C --> D["Centroid Refinement"]
        D --> E["Predicted Coordinates"]
    end

    subgraph "Code Entity Space (V2P/src/V2P/inference.py)"
        B1["Qwen2VLForConditionalGeneration"] --> C1["ForceFollowTokensLogitsProcessor"]
        C1 --> C2["get_prediction_region_point"]
        C2 --> D1["_fit_single_region"]
        D1 --> E1["scipy.optimize.curve_fit"]
    end

    B -- "processes" --> B1
    C -- "implements" --> C1
    C -- "extracts patches" --> C2
    D -- "mathematical fitting" --> D1
```
**Sources:** [V2P/src/V2P/inference.py:6-20](), [V2P/src/V2P/inference.py:64-70](), [V2P/src/V2P/inference.py:108-115]()

### Diagram 2: EnvTuning RL Training Loop
This diagram bridges the "Environment Tuning" concept with the `verl` infrastructure and data models.

```mermaid
graph LR
    subgraph "Natural Language Concept: EnvTuning"
        Train["RL Training Loop"]
        Env["Simulated Environment"]
        Rew["Progress Reward"]
    end

    subgraph "Code Entity Space"
        Main["verl.trainer.main_ppo"]
        Config["multi_turn_fc_grpo_stage1.yaml"]
        Data["bfcl_train_base.parquet"]
        Model["Qwen2.5-7B-Instruct"]
    end

    Train --> Main
    Main -- "loads" --> Config
    Main -- "consumes" --> Data
    Main -- "updates" --> Model
    Env -- "defined in" --> Data
    Rew -- "configured in" --> Config
```
**Sources:** [EnvTuning/scripts/run_multi_turn_fc_grpo_stage1.sh:46-48](), [EnvTuning/scripts/run_multi_turn_fc_grpo_stage1.sh:54-54](), [EnvTuning/data/bfcl_train_base.parquet:1-1]()

---

## 6. Abbreviations Table

| Abbreviation | Full Term | Subsystem Context |
| :--- | :--- | :--- |
| **BFCL** | Berkeley Function Call Leaderboard | EnvTuning |
| **SFT** | Supervised Fine-Tuning | RAG-R1, FunReason |
| **PPO** | Proximal Policy Optimization | RAG-R1, EnvTuning |
| **GUI** | Graphical User Interface | V2P, StressWeb |
| **OOD** | Out-of-Distribution | EnvTuning (Generalization tests) |
| **EM** | Exact Match | RAG-R1 (Evaluation metric) |

**Sources:** [EnvTuning/README.md:61-68](), [RAG-R1/README.md:34-35](), [RAG-R1/README.md:81-82]()