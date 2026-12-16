<!-- source: DeepWiki mcp.deepwiki.com · repo FareedKhan-dev/train-llm-from-scratch · page 8 Testing and Evaluation · fetched 2026-11-19 -->

# Testing and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [tests/test_checkpoint_resume.py](tests/test_checkpoint_resume.py)

</details>



The `train-llm-from-scratch` repository includes a comprehensive testing and evaluation infrastructure designed to ensure the integrity of the model architecture, the reliability of the training loops, and the effectiveness of the post-training alignment stages. This infrastructure spans from low-level smoke tests to high-level accuracy evaluations on mathematical reasoning benchmarks.

### Overview of Verification Infrastructure

The verification system is divided into two primary categories: functional testing and performance evaluation. Functional tests ensure that code changes do not break core mechanics like checkpointing or the gradient flow in Reinforcement Learning (RL) optimizers. Performance evaluation focuses on the model's capabilities, specifically measuring accuracy on the GSM8K dataset as it progresses through the alignment pipeline.

The following diagram illustrates how the testing suite interacts with the core training entities:

**Test Suite to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Testing Suite"
        TST["test_checkpoint_resume.py"]
        SMK["test_post_training_smoke.py"]
        RLV["verify_rl_optimizes.py"]
        EVAL["eval_post_training.py"]
    end

    subgraph "Code Entity Space"
        TRANS["Transformer Class<br/>src/models/transformer.py"]
        SAVE["save_training_checkpoint<br/>scripts/train_transformer.py"]
        GRPO["GRPO Trainer<br/>scripts/train_grpo.py"]
        REWARD["Reward Verifiers<br/>src/post_training/rewards.py"]
    end

    TST -- "verifies" --> SAVE
    SMK -- "instantiates" --> TRANS
    RLV -- "monitors reward in" --> GRPO
    EVAL -- "uses" --> REWARD
```
Sources: [tests/test_checkpoint_resume.py:16-24](), [src/models/transformer.py:1-10]()

---

### [Test Suite](#8.1)

The test suite provides a safety net for developers by verifying critical system components. These tests are designed to be run locally or within a CI environment to catch regressions early.

*   **Checkpoint and Resume**: The `test_checkpoint_resume.py` script performs round-trip verification of the model and optimizer state. It ensures that `save_training_checkpoint` and `restore_training_checkpoint` correctly preserve weights and optimizer momentum across training restarts [tests/test_checkpoint_resume.py:41-79](). It also verifies atomic save operations to prevent partial file corruption [tests/test_checkpoint_resume.py:81-97]().
*   **Post-Training Smoke Tests**: Fast CPU-based tests (e.g., `test_post_training_smoke.py`) verify that the complex math involved in alignment (SFT, DPO, PPO) is numerically stable before launching expensive GPU runs.
*   **RL Optimization Verification**: Specialized scripts like `verify_rl_optimizes.py` and `test_rl_math.py` check if the RL agents (PPO/GRPO) are correctly maximizing the reward signal in simplified environments, ensuring the advantage estimation and policy gradient updates are implemented correctly.

For details, see [Test Suite](#8.1).

---

### [GSM8K Evaluation and CI](#8.2)

The evaluation infrastructure is centered around measuring the "reasoning" capabilities of the model using the GSM8K (Grade School Math 8K) benchmark. This is the primary metric for determining the success of the post-training pipeline.

*   **Pipeline Evaluation**: The `eval_post_training.py` script is used to benchmark the model at various stages: Base Model → SFT → DPO → PPO → GRPO. This allows developers to see the incremental improvement (or regression) in mathematical accuracy.
*   **Reward Verifiers**: The evaluation system shares logic with the RL training stage via the rewards/verifiers module. This module contains regex-based parsers that extract numerical answers from model responses to determine correctness.
*   **Continuous Integration**: The repository uses GitHub Actions to automate documentation builds and deployment. The `docs.yml` workflow triggers on changes to the `docs/` directory or `mkdocs.yml`, ensuring the technical documentation remains up-to-date with the codebase [.github/workflows/docs.yml:7-15]().

The relationship between the evaluation script and the model stages is shown below:

**Evaluation Pipeline Flow**
```mermaid
graph LR
    subgraph "Evaluation Infrastructure"
        EP["eval_post_training.py"]
        RV["src/post_training/rewards.py"]
    end

    subgraph "Model Stages"
        BASE["Base Model"]
        SFT["SFT Model"]
        RL["RL Aligned (GRPO/PPO)"]
    end

    BASE --> EP
    SFT --> EP
    RL --> EP
    EP -- "extracts answer via" --> RV
    RV -- "returns accuracy %" --> EP
```
Sources: [.github/workflows/docs.yml:1-5](), [tests/test_checkpoint_resume.py:16-24]()

For details, see [GSM8K Evaluation and CI](#8.2).

---

