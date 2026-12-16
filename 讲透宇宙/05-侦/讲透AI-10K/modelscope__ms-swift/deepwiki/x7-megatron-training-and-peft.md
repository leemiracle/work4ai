<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/ms-swift · extra page Megatron Training and PEFT · fetched 2026-11-19 -->

# Megatron Training and PEFT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/Megatron-SWIFT/Command-line-parameters.md](docs/source/Megatron-SWIFT/Command-line-parameters.md)
- [docs/source/Megatron-SWIFT/LoRA-Training.md](docs/source/Megatron-SWIFT/LoRA-Training.md)
- [docs/source/Megatron-SWIFT/Mcore-Bridge.md](docs/source/Megatron-SWIFT/Mcore-Bridge.md)
- [docs/source_en/Megatron-SWIFT/Command-line-parameters.md](docs/source_en/Megatron-SWIFT/Command-line-parameters.md)
- [docs/source_en/Megatron-SWIFT/LoRA-Training.md](docs/source_en/Megatron-SWIFT/LoRA-Training.md)
- [docs/source_en/Megatron-SWIFT/Mcore-Bridge.md](docs/source_en/Megatron-SWIFT/Mcore-Bridge.md)
- [requirements/megatron.txt](requirements/megatron.txt)
- [swift/megatron/arguments/megatron_args.py](swift/megatron/arguments/megatron_args.py)
- [swift/megatron/convert.py](swift/megatron/convert.py)
- [swift/megatron/init.py](swift/megatron/init.py)
- [swift/megatron/pipelines/export/export.py](swift/megatron/pipelines/export/export.py)
- [swift/megatron/trainers/base.py](swift/megatron/trainers/base.py)
- [swift/megatron/trainers/dpo_trainer.py](swift/megatron/trainers/dpo_trainer.py)
- [swift/megatron/trainers/kto_trainer.py](swift/megatron/trainers/kto_trainer.py)
- [swift/megatron/trainers/reward_trainer.py](swift/megatron/trainers/reward_trainer.py)
- [swift/megatron/trainers/rlhf_mixin.py](swift/megatron/trainers/rlhf_mixin.py)
- [swift/megatron/trainers/trainer.py](swift/megatron/trainers/trainer.py)
- [swift/megatron/trainers/utils.py](swift/megatron/trainers/utils.py)
- [swift/megatron/utils/__init__.py](swift/megatron/utils/__init__.py)
- [swift/megatron/utils/convert_utils.py](swift/megatron/utils/convert_utils.py)
- [swift/megatron/utils/megatron_lm_utils.py](swift/megatron/utils/megatron_lm_utils.py)
- [swift/megatron/utils/utils.py](swift/megatron/utils/utils.py)
- [swift/rlhf_trainers/reward_trainer.py](swift/rlhf_trainers/reward_trainer.py)
- [swift/tuners/peft.py](swift/tuners/peft.py)
- [tests/megatron/test_checkpoint_symlink.py](tests/megatron/test_checkpoint_symlink.py)

</details>



This page documents the training execution layer and Parameter-Efficient Fine-Tuning (PEFT) integration within the Megatron-SWIFT framework. It covers `BaseMegatronTrainer` (covering the training loop, evaluation, checkpointing, and callbacks), LoRA integration via `LoraParallelLinear`, configuration argument dataclasses (`MegatronArguments`, `MegatronSftArguments`, `MegatronPretrainArguments`), and the suite of Megatron RLHF and alignment trainers including DPO, KTO, RM, and GRPO.

---

## BaseMegatronTrainer

`BaseMegatronTrainer` serves as the abstract base class for all Megatron-backed training pipelines in ms-swift. It interacts directly with megatron-core primitives (`forward_backward_func`, `get_megatron_optimizer`, `mpu`) rather than subclassing HuggingFace `Trainer`.

### Class Hierarchy

The diagram below maps the training architecture classes in code to their conceptual hierarchy.

Title: Megatron Trainer Class Hierarchy

```mermaid
classDiagram
    class BaseMegatronTrainer {
        <<ABC>>
        +__init__(args, template)
        +prepare_model()
        +train()
        +train_step(train_data_iterator)
        +evaluate(val_data_iterator)
        +save_checkpoint()
        +call_event(event, kwargs)
        #forward_step()*
    }
    class MegatronRLHFTrainer {
        +ref_models: List
        +_load_checkpoint()
        +null_ref_context()
        +get_logps()
        +compute_per_token_logps()
    }
    class MegatronGRPOTrainer {
        +vllm_client: VllmClient
        +_replace_data_iterator()
        +_generate_and_score_completions()
    }
    class MegatronGKDTrainer {
        +lmbda: float
        +temperature: float
        +_load_teacher_model()
    }
    BaseMegatronTrainer <|-- MegatronRLHFTrainer
    MegatronRLHFTrainer <|-- MegatronGRPOTrainer
    MegatronRLHFTrainer <|-- MegatronGKDTrainer
```

Sources: [swift/megatron/trainers/base.py:50-116](), [swift/megatron/trainers/rlhf_mixin.py:17-104]()

### Initialization Sequence

The `__init__` method of `BaseMegatronTrainer` initializes the training runtime [swift/megatron/trainers/base.py:52-98]():
1. **Model Preparation**: Calls `prepare_model()` to load the model via `get_mcore_model`, attach adapters, and wrap with distributed modules.
2. **Template Sync**: Validates and synchronizes `template.padding_free` with `args.padding_free` [swift/megatron/trainers/base.py:61-66]().
3. **Optimizer & Scheduler**: Instantiates optimizer and parameter scheduler via `get_optimizer_and_scheduler()` [swift/megatron/trainers/base.py:67]().
4. **State & Embeddings**: Initializes `TrainerState` and populates special token embeddings if `new_special_tokens` or `task_type == 'seq_cls'` [swift/megatron/trainers/base.py:70-74]().
5. **Checkpoints & Callbacks**: Loads checkpoints via `_load_checkpoint()` and registers callback instances from `megatron_callbacks_map` [swift/megatron/trainers/base.py:78-94]().

### Training Loop and Execution Flow

The training loop iterates over steps, managing forward-backward passes, optimizer steps, logging, and evaluation.

Title: Megatron Training Loop Control Flow

```mermaid
flowchart TD
    Start["BaseMegatronTrainer.train()"] --> SetTrain["Set models to train mode"]
    SetTrain --> BeginEvent["call_event('on_train_begin')"]
    BeginEvent --> IterCheck{"state.iteration < train_iters?"}
    IterCheck -->|"Yes"| StepBegin["call_event('on_step_begin')"]
    StepBegin --> AsyncSave["maybe_finalize_async_save(blocking=False)"]
    AsyncSave --> TrainStep["train_step(train_data_iterator)"]
    TrainStep --> StepEnd["state.iteration += 1, call_event('on_step_end')"]
    StepEnd --> LogCheck{"state.should_log?"}
    LogCheck -->|"Yes"| DoLog["on_log(logs)"]
    LogCheck -->|"No"| EvalCheck{"state.should_eval?"}
    DoLog --> EvalCheck
    EvalCheck -->|"Yes"| DoEval["evaluate(val_data_iterator)"]
    EvalCheck -->|"No"| SaveCheck{"state.should_save?"}
    DoEval --> SaveCheck
    SaveCheck -->|"Yes"| DoSave["save_checkpoint()"]
    SaveCheck -->|"No"| IterCheck
    DoSave --> IterCheck
    IterCheck -->|"No"| EndEvent["call_event('on_train_end')"]
    EndEvent --> Terminate["maybe_finalize_async_save(blocking=True, terminate=True)"]
```

Sources: [swift/megatron/trainers/base.py:503-611]()

#### train_step() Implementation

During `train_step`, gradient buffers are zeroed, `forward_backward_func` executes micro-batches across pipeline parallel stages, and the Megatron optimizer steps [swift/megatron/trainers/base.py:763-787]():
- `m.zero_grad_buffer()` for each model chunk [swift/megatron/trainers/base.py:765]().
- `optimizer.zero_grad()` [swift/megatron/trainers/base.py:766]().
- Execution of `get_forward_backward_func()` [swift/megatron/trainers/base.py:768-774]().
- `optimizer.step()` returning `update_successful` and `grad_norm` [swift/megatron/trainers/base.py:777]().

---

## LoRA in Megatron

Parameter-efficient fine-tuning via LoRA in Megatron replaces standard linear layers with `LoraParallelLinear` [swift/megatron/utils/utils.py:154-175]().

### Preparation and Target Modules

`prepare_adapter` resolves target linear modules (including multi-modal visual towers, language model layers, and embeddings) and applies `LoraConfig` via the `Swift` runtime wrapper [swift/megatron/utils/utils.py:107-175]().

| Argument | Type | Description |
| :--- | :--- | :--- |
| `lora_rank` | `int` | Rank ($r$) of LoRA update matrices [swift/megatron/utils/utils.py:158]() |
| `lora_alpha` | `float` | Scaling factor for LoRA activations [swift/megatron/utils/utils.py:160]() |
| `target_modules` | `Union[str, List[str]]` | Regex or list identifying target linear layers [swift/megatron/utils/utils.py:107]() |
| `modules_to_save` | `List[str]` | Non-adapter modules to keep trainable (e.g. embeddings) [swift/megatron/utils/utils.py:144]() |

Sources: [swift/megatron/utils/utils.py:154-175]()

---

## Megatron Arguments

Megatron training and PEFT configurations are managed through dedicated argument classes that inherit from base Transformers and Swift arguments.

### Key Parameter Reference

| Argument Class | Parameter Name | Default | Description |
| :--- | :--- | :--- | :--- |
| `MegatronArguments` | `tensor_model_parallel_size` (TP) | `1` | Tensor parallel size across GPUs [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:9]() |
| `MegatronArguments` | `pipeline_model_parallel_size` (PP) | `1` | Pipeline parallel size [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:9]() |
| `MegatronSftArguments` | `micro_batch_size` | `1` | Batch size per data-parallel rank [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:19]() |
| `MegatronSftArguments` | `global_batch_size` | `16` | Total batch size across DP ranks [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:20]() |
| `MegatronSftArguments` | `recompute_granularity` | `'selective'` | Activation recomputation granularity (`'full'`, `'selective'`, `'none'`) [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:22]() |
| `MegatronSftArguments` | `padding_free` | `True` | Flatten sequences to eliminate padding tokens (THD format) [docs/source/Megatron-SWIFT/Command-line-parameters.md:78]() |

Sources: [docs/source_en/Megatron-SWIFT/Command-line-parameters.md:1-52](), [docs/source/Megatron-SWIFT/Command-line-parameters.md:1-82]()

---

## Megatron RLHF and Alignment Trainers

Megatron-SWIFT supports offline and online alignment algorithms through specialized trainers inheriting from `MegatronRLHFTrainer` [swift/megatron/trainers/rlhf_mixin.py:17-19]().

### MegatronRLHFTrainer and Reference Models

`MegatronRLHFTrainer` extends `BaseMegatronTrainer` by initializing and managing reference models or reference adapters (`mcore_ref_model`, `mcore_ref_adapter`) used in divergence penalties (e.g., KL divergence in DPO and GRPO) [swift/megatron/trainers/rlhf_mixin.py:17-46](). It provides `null_ref_context()` to temporarily disable adapters or evaluate against reference weights [swift/megatron/trainers/rlhf_mixin.py:53-72]().

### MegatronGRPOTrainer

`MegatronGRPOTrainer` implements Group Relative Policy Optimization (GRPO) at scale using Megatron models and vLLM rollouts [swift/megatron/trainers/grpo_trainer.py:44-50]().

- **Rollout Generation**: Intercepts the training iterator (`_replace_data_iterator`) at specified intervals to generate completions via vLLM (in colocate or server mode) [swift/megatron/trainers/grpo_trainer.py:238-441]().
- **Reward Scoring**: Evaluates generated completions using configured reward plugins (`reward_funcs`) [swift/megatron/trainers/grpo_trainer.py:100-150]().
- **Advantage Normalization**: Computes group-relative advantages across generated rollouts per prompt.

Sources: [swift/megatron/trainers/rlhf_mixin.py:17-104](), [swift/megatron/trainers/grpo_trainer.py:44-450]()

---

Sources:
- `swift/megatron/trainers/base.py`
- `swift/megatron/trainers/rlhf_mixin.py`
- `swift/megatron/utils/utils.py`
- `swift/megatron/arguments/megatron_args.py`
- `docs/source_en/Megatron-SWIFT/Command-line-parameters.md`
- `docs/source/Megatron-SWIFT/Command-line-parameters.md`

---

