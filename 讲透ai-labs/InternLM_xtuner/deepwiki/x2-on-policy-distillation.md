<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/xtuner · extra page On-Policy Distillation · fetched 2026-11-19 -->

# On-Policy Distillation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/rl/advanced_tutorial/index.rst](docs/en/rl/advanced_tutorial/index.rst)
- [docs/en/rl/advanced_tutorial/on_policy_distillation.md](docs/en/rl/advanced_tutorial/on_policy_distillation.md)
- [docs/en/rl/advanced_tutorial/rl_trainer.md](docs/en/rl/advanced_tutorial/rl_trainer.md)
- [docs/zh_cn/rl/advanced_tutorial/index.rst](docs/zh_cn/rl/advanced_tutorial/index.rst)
- [docs/zh_cn/rl/advanced_tutorial/loss.md](docs/zh_cn/rl/advanced_tutorial/loss.md)
- [docs/zh_cn/rl/advanced_tutorial/on_policy_distillation.md](docs/zh_cn/rl/advanced_tutorial/on_policy_distillation.md)
- [docs/zh_cn/rl/advanced_tutorial/rl_trainer.md](docs/zh_cn/rl/advanced_tutorial/rl_trainer.md)
- [recipe/on_policy_distillation/build_teacher_server_commands.py](recipe/on_policy_distillation/build_teacher_server_commands.py)
- [recipe/on_policy_distillation/config/rl_dapo_math_mopd.py](recipe/on_policy_distillation/config/rl_dapo_math_mopd.py)
- [recipe/on_policy_distillation/config/rl_dapo_math_mopd_async.py](recipe/on_policy_distillation/config/rl_dapo_math_mopd_async.py)
- [recipe/on_policy_distillation/config/rl_dapo_math_opd.py](recipe/on_policy_distillation/config/rl_dapo_math_opd.py)
- [recipe/on_policy_distillation/config/rl_qwen3_vl_2b_sampled_token_mopd_rollout_teacher.py](recipe/on_policy_distillation/config/rl_qwen3_vl_2b_sampled_token_mopd_rollout_teacher.py)
- [recipe/on_policy_distillation/config/rl_qwen3_vl_2b_topk_mopd_train_teacher.py](recipe/on_policy_distillation/config/rl_qwen3_vl_2b_topk_mopd_train_teacher.py)
- [tests/rl/test_opd_two_step_accuracy.py](tests/rl/test_opd_two_step_accuracy.py)
- [xtuner/v1/model/compose/qwen3_vl/__init__.py](xtuner/v1/model/compose/qwen3_vl/__init__.py)
- [xtuner/v1/model/dense/qwen3vl_text.py](xtuner/v1/model/dense/qwen3vl_text.py)
- [xtuner/v1/rl/distillation/train_teacher_manager.py](xtuner/v1/rl/distillation/train_teacher_manager.py)

</details>



This page documents the On-Policy Distillation (OPD) and Multi-Policy On-Policy Distillation (MOPD) subsystems within XTuner [docs/zh_cn/rl/advanced_tutorial/on_policy_distillation.md](). It covers teacher server orchestration, train-side and rollout-side teacher configurations, distillation loss formulations (`DistillationLossConfig`), and automated regression accuracy tests [tests/rl/test_opd_two_step_accuracy.py:1-40]().

---

## 1. Overview of On-Policy Distillation Architecture

On-Policy Distillation aligns a student policy with one or more frozen teacher models using rollout trajectories generated on the fly. XTuner supports two distinct teacher integration paradigms:
1. **Train-Side Teachers (Top-K / Forward KL)**: Frozen FSDP teacher instances managed directly inside each `TrainingWorker` process via `TrainTeacherManager` [xtuner/v1/rl/distillation/train_teacher_manager.py:65-71]().
2. **Rollout-Side Teachers (Sampled-Token / MOPD)**: External HTTP teacher servers (e.g., powered by LMDeploy) managed via `RolloutTeacherConfig` and `RolloutTeacherLaunchConfig` [recipe/on_policy_distillation/config/rl_qwen3_vl_2b_sampled_token_mopd_rollout_teacher.py:59-64]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["StudentRollout"] -->|GeneratesTrajectories| B["JudgerAndReplayBuffer"]
        C["TeacherServerManager"] -->|HTTP/LMDeploy| D["RolloutTeachers"]
    end

    subgraph "CodeEntitySpace"
        E["TrainTeacherManager"] -->|BuildsFrozenModel| F["FrozenModel"]
        G["DistillationLossConfig"] -->|ComputesLoss| H["DistillationLossContext"]
        I["RLColocateTrainer"] -->|ExecutesFit| J["WorkerConfig"]
    end

    B -->|ProvidesBatch| G
    E -->|ProvidesLogProbs| G
    D -->|ProvidesSampledTargets| B
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: `xtuner/v1/rl/distillation/train_teacher_manager.py:65-101`, `tests/rl/test_opd_two_step_accuracy.py:30-40`

---

## 2. Teacher Server Management and Rollout Teachers

For sampled-token MOPD workflows, teacher models are deployed as isolated HTTP inference servers (such as LMDeploy backends) outside the main Ray training cluster or on designated helper GPUs [tests/rl/test_opd_two_step_accuracy.py:30-35]().

### Configuration Classes
- `RolloutTeacherConfig`: Defines the model path, tensor parallelism, and endpoint configurations for rollout-phase teachers [recipe/on_policy_distillation/config/rl_qwen3_vl_2b_sampled_token_mopd_rollout_teacher.py:59-64]().
- `RolloutTeacherLaunchConfig`: Controls server lifecycle scripts, port assignments, and replica counts [recipe/on_policy_distillation/config/rl_qwen3_vl_2b_sampled_token_mopd_rollout_teacher.py:59-64]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        RTLC["RolloutTeacherLaunchConfig"] -->|Launches| TTS["build_teacher_server_commands.py"]
        RTC["RolloutTeacherConfig"] -->|ConfiguresEndpoint| LMDeploy["LMDeployServer"]
        LMDeploy -->|OutputsSampledTokens| ReplayBuf["SyncReplayBufferConfig"]
    end
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: `recipe/on_policy_distillation/config/rl_qwen3_vl_2b_sampled_token_mopd_rollout_teacher.py:59-64`, `tests/rl/test_opd_two_step_accuracy.py:30-35`

---

## 3. Train-Side Teachers and `TrainTeacherManager`

When teachers are queried during the training forward pass rather than during rollout, `TrainTeacherManager` handles deterministic scheduling, memory offloading, and log-probability calculation inside the `TrainingWorker` [xtuner/v1/rl/distillation/train_teacher_manager.py:65-88]().

### Implementation Details
- **Initialization**: `TrainTeacherManager` constructs all frozen teachers before the student actor is built, immediately offloading them to CPU memory to prevent out-of-memory errors on the accelerator [xtuner/v1/rl/distillation/train_teacher_manager.py:85-95]().
- **Lifecycle Management**: The `compute_teacher_outputs()` method iterates over loss contexts, invokes `compute_logprobs()` (supporting both sampled tokens and top-$k$ target distributions), and guarantees CPU offloading via a `try...finally` block [xtuner/v1/rl/distillation/train_teacher_manager.py:133-172]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        TTM["TrainTeacherManager"] -->|Builds| FM["FrozenModel"]
        TTM -->|ComputesLogProbs| CLP["compute_logprobs"]
        CLP -->|TopKTargets| TKT["_compute_topk_targets"]
        CLP -->|SampledLogProbs| SLP["_compute_sampled_logprobs"]
        TTM -->|Cleanup| OFC["offload_all_to_cpu"]
    end
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: `xtuner/v1/rl/distillation/train_teacher_manager.py:65-178`

---

## 4. OPD and MOPD Losses (`DistillationLossConfig`)

Distillation losses combine policy gradient objectives with divergence penalties against teacher outputs. They are configured via `DistillationLossConfig` [recipe/on_policy_distillation/config/rl_qwen3_vl_2b_sampled_token_mopd_rollout_teacher.py:59-64]().

### Key Parameters
- `loss_mode`: Specifies the divergence metric (e.g., `"k1"` for forward KL on sampled tokens, or `forward_kl_topk` for top-$k$ distribution matching) [recipe/on_policy_distillation/config/rl_qwen3_vl_2b_sampled_token_mopd_rollout_teacher.py:31-34]().
- `use_policy_gradient`: Boolean flag enabling standard advantage-weighted policy gradients alongside distillation terms [recipe/on_policy_distillation/config/rl_qwen3_vl_2b_sampled_token_mopd_rollout_teacher.py:31-34]().
- `distillation_loss_weight`: Weight scaling factor for the distillation loss component [recipe/on_policy_distillation/config/rl_qwen3_vl_2b_sampled_token_mopd_rollout_teacher.py:31-34]().

Sources: `recipe/on_policy_distillation/config/rl_qwen3_vl_2b_sampled_token_mopd_rollout_teacher.py:59-64`, `recipe/on_policy_distillation/config/rl_qwen3_vl_2b_topk_mopd_train_teacher.py:52-55`

---

## 5. Testing and Accuracy Verification

Accuracy regression for OPD and MOPD is enforced through two-step integration tests that compare training metrics against pre-recorded golden baselines [tests/rl/test_opd_two_step_accuracy.py:1-40]().

### Test Suites
- `TestOpdTopKTrainTeacherTwoStep`: Launches an in-process 2-step `RLColocateTrainer.fit()` run using train-side FSDP teachers and validates against `TOPK_GOLDEN` metrics [tests/rl/test_opd_two_step_accuracy.py:36-39, 115-129]().
- `TestOpdMopdRolloutTeacherTwoStep`: Boots external rollout teacher servers and validates sampled-token MOPD runs against `MOPD_GOLDEN` baselines [tests/rl/test_opd_two_step_accuracy.py:30-40, 131-142]().

Sources: `tests/rl/test_opd_two_step_accuracy.py:1-142`

---

