<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-recipe · page 7 Recipe Examples · fetched 2026-11-22 -->

# Recipe Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [char_count/README.md](char_count/README.md)
- [char_count/create_dataset.py](char_count/create_dataset.py)
- [char_count/reward_function.py](char_count/reward_function.py)
- [char_count/train_grpo.sh](char_count/train_grpo.sh)
- [char_count/train_sft.sh](char_count/train_sft.sh)
- [pyproject.toml](pyproject.toml)
- [retool/README.md](retool/README.md)
- [retool/retool.py](retool/retool.py)
- [retool/retool_dataset_utils.py](retool/retool_dataset_utils.py)
- [retool/retool_sft_preprocess.py](retool/retool_sft_preprocess.py)
- [retool/run_gpt_oss_ppo.sh](retool/run_gpt_oss_ppo.sh)
- [retool/run_qwen2-32b_dapo.sh](retool/run_qwen2-32b_dapo.sh)
- [retool/run_qwen2-32b_ppo.sh](retool/run_qwen2-32b_ppo.sh)

</details>



This document provides detailed walkthroughs of complete recipe implementations in the `verl-recipe` repository. Each recipe demonstrates different training approaches and features, with end-to-end examples including data preparation, training scripts, and expected results.

For information about the underlying training algorithms (PPO, PRIME, DAPO), see [Training Algorithms](#5). For the general structure of recipes, see [Recipe Anatomy](#2.3). For configuration details, see [Configuration System](#8).

---

## Overview of Available Recipes

The repository contains diverse recipe categories ranging from educational tutorials to advanced research methods for strategic tool use and multi-turn interaction.

```mermaid
graph TB
    subgraph "Educational & Performance"
        CharCount["char_count<br/>Tutorial for beginners<br/>Simple verification task"]
        HistoSpec["histoSpec<br/>Speculative decoding<br/>Historical response cache"]
    end
    
    subgraph "Agentic & Tool-Use"
        ReTool["ReTool<br/>Strategic tool use<br/>Sandbox interaction"]
        LangGraph["LangGraph Agent<br/>Multi-turn ReactAgent<br/>MathExpression tools"]
    end
    
    subgraph "Advanced Research"
        SPO["spo<br/>Single-stream Policy Optimization<br/>Thompson Sampling"]
        DanceGRPO["DanceGRPO<br/>Diffusion RL<br/>Image/Video Generation"]
    end
    
    CharCount -->|"Learn basics"| ReTool
    CharCount -->|"Learn basics"| LangGraph
    ReTool -->|"Advanced RL"| SPO
```

Sources: [char_count/README.md:1-8](), [retool/README.md:9-25](), [spo/README.md:1-16]()

---

## 7.1 char_count Recipe (Tutorial)

The `char_count` recipe is a beginner-friendly tutorial demonstrating the complete RLVR pipeline using a simple character counting task. It can be trained on consumer hardware with only 8GB GPU memory using a tiny model like `SmolLM2-135M` [char_count/README.md:7-9]().

### 7.1.1 Task Overview and Dataset
The task requires counting occurrences of a specific character in a hyphenated word. The recipe uses Chain-of-Thought (CoT) format to teach the model step-by-step reasoning [char_count/README.md:10-21]().

### 7.1.2 Dataset Generation
The `create_dataset.py` script generates synthetic training data. It builds a hyphenated word by sampling characters uniformly and constructing a CoT response that lists each character with a comparison to the target [char_count/create_dataset.py:34-83]().

**Key Functions**:
- `generate_random_char()`: Samples `chr(97 + random.randint(0, 25))` [char_count/create_dataset.py:30-31]().
- `create_prompt_response()`: Constructs the prompt and CoT response with a `\boxed{}` answer [char_count/create_dataset.py:34-83]().

### 7.1.3 Supervised Fine-Tuning
The `train_sft.sh` script trains the base model. It supports both `fsdp` and `megatron` backends [char_count/train_sft.sh:9-10]().
- **Entrypoint**: `-m verl.trainer.sft_trainer` [char_count/train_sft.sh:4]().
- **Optimizations**: Uses `no_padding` mode and `use_remove_padding=True` for efficiency [char_count/train_sft.sh:25-27]().

### 7.1.4 GRPO Training
The `train_grpo.sh` script performs RL using `algorithm.adv_estimator=grpo` [char_count/train_grpo.sh:5]().
- **Group Sampling**: Uses `actor_rollout_ref.rollout.n=8` to generate 8 responses per prompt for relative advantage estimation [char_count/train_grpo.sh:29]().
- **Memory**: Enables `param_offload` and `optimizer_offload` to fit in small GPUs [char_count/train_grpo.sh:24-25]().

### 7.1.5 Reward Function
The `char_count_reward_function` in `reward_function.py` extracts the `\boxed{}` content using `math_reward.last_boxed_only_string` and returns a binary score (1 for correct, 0 for incorrect) [char_count/reward_function.py:22-31]().

Sources: [char_count/README.md:1-64](), [char_count/create_dataset.py:1-198](), [char_count/train_sft.sh:1-97](), [char_count/train_grpo.sh:1-45](), [char_count/reward_function.py:1-34]()

---

## 7.2 SPO Recipe
For details, see [SPO Recipe](#7.2). This recipe implements Single-stream Policy Optimization, which uses offline value estimates to improve sample efficiency by generating only one response per prompt during training.

---

## 7.3 HistoSpec Recipe
For details, see [HistoSpec Recipe](#7.3). This recipe implements model-free speculative decoding by caching historical responses in a suffix tree to accelerate the rollout phase.

---

## 7.4 Agentic and Multi-Turn Recipes
For details, see [Agentic and Multi-Turn Recipes](#7.4). This section covers recipes that implement complex agent loops:
- **LangGraph Agent**: Integration of ReactAgent loops with math tools.
- **NeMo Gym**: Retokenization drift handling for multi-environment training.
- **Atropos**: Environment-agnostic RL integration.
- **Partial Rollout**: Bubble reclamation for long-tail response generation.

---

## 7.5 Tool-Use and Code Execution Recipes
This category focuses on models interacting with external environments.

### 7.5.1 ReTool Recipe
`ReTool` focuses on strategic tool use via a "think-execute-feedback" cycle [retool/README.md:25]().
- **Custom Sandbox**: Implements `CustomSandboxFusionTool` which extracts Python code from markdown blocks and executes it asynchronously [retool/retool.py:30-59]().
- **Strategic Reward**: The `compute_score` function rewards correct answers but also provides a `tool_call_reward` to encourage the model to utilize the sandbox [retool/retool.py:83-96]().
- **Training**: Supports both GRPO (`run_qwen2-32b_dapo.sh`) and PPO (`run_qwen2-32b_ppo.sh`) [retool/README.md:50-62]().

For details, see [Tool-Use and Code Execution Recipes](#7.5).

Sources: [retool/retool.py:30-96](), [retool/README.md:1-67]()

---

## 7.6 Knowledge Distillation Recipes
For details, see [Knowledge Distillation Recipes](#7.6). Covers:
- **GKD Megatron**: Asynchronous on-policy distillation to eliminate pipeline bubbles.
- **DeepSeek R1 Reproduction**: Distillation and evaluation of reasoning models.

---

## 7.7 Diffusion Model Recipes (DanceGRPO)
For details, see [Diffusion Model Recipes (DanceGRPO)](#7.7). Explains RL for generative models:
- **DanceGRPO-FSDP**: Image generation scoring with HPSv3.
- **DanceGRPO-MindSpeed-MM**: Video generation RL on NPU backends.

---

## 7.8 Representation and Exploration Recipes
For details, see [Representation and Exploration Recipes](#7.8). Covers research-oriented topics:
- **rep_exp**: Representation-based exploration using elliptical projections.
- **CollabLLM**: Multi-turn collaboration training.

---

## Recipe Mapping: Natural Language to Code Space

The following diagrams map conceptual components to specific code entities within the recipes.

### Multi-Turn Tool Interaction Mapping
```mermaid
graph LR
    subgraph "Natural Language Concept"
        Thought["Thinking Step"]
        Action["Tool Call"]
        Observation["Sandbox Result"]
        Score["Reward Logic"]
    end

    subgraph "Code Entity Space"
        CustomTool["CustomSandboxFusionTool.execute<br/>(retool/retool.py:36)"]
        ToolConfig["sandbox_fusion_tool_config.yaml<br/>(retool/run_qwen2-32b_ppo.sh:17)"]
        ScoreFn["compute_score<br/>(retool/retool.py:83)"]
        MultiTurn["rollout.multi_turn.enable=True<br/>(retool/run_qwen2-32b_ppo.sh:95)"]
    end

    Thought --> MultiTurn
    Action --> CustomTool
    Action --> ToolConfig
    Observation --> CustomTool
    Score --> ScoreFn
```
Sources: [retool/retool.py:30-96](), [retool/run_qwen2-32b_ppo.sh:1-123]()

### Dataset Processing Mapping
```mermaid
graph LR
    subgraph "Natural Language Concept"
        RawData["Raw Parquet Files"]
        PromptFormat["Prompt Template"]
        AnswerExtraction["Answer Extraction"]
    end

    subgraph "Code Entity Space"
        DatasetClass["CustomRLHFDataset<br/>(retool/retool.py:62)"]
        MapFn["map_fn / map_fn2<br/>(retool/retool_dataset_utils.py:18-34)"]
        AnswerFmt["answer_format<br/>(retool/retool_dataset_utils.py:15)"]
        ExtractBox["math_reward.last_boxed_only_string<br/>(char_count/reward_function.py:24)"]
    end

    RawData --> DatasetClass
    PromptFormat --> MapFn
    PromptFormat --> AnswerFmt
    AnswerExtraction --> ExtractBox
```
Sources: [retool/retool.py:62-78](), [retool/retool_dataset_utils.py:15-38](), [char_count/reward_function.py:24]()

---

