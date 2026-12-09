<!-- source: DeepWiki mcp.deepwiki.com · repo google/tunix · extra page DistillationTrainer and Workflow · fetched 2026-11-28 -->

# DistillationTrainer and Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/distillation/distillation_trainer_test.py](tests/distillation/distillation_trainer_test.py)
- [tests/distillation/strategies/logit_test.py](tests/distillation/strategies/logit_test.py)
- [tunix/distillation/distillation_trainer.py](tunix/distillation/distillation_trainer.py)
- [tunix/distillation/strategies/base_strategy.py](tunix/distillation/strategies/base_strategy.py)
- [tunix/distillation/strategies/logit.py](tunix/distillation/strategies/logit.py)

</details>



## Purpose and Scope

This document covers the knowledge distillation training system in Tunix, focusing on the `DistillationTrainer` class, the underlying distillation strategy abstractions, and the end-to-end training loop workflow. Knowledge distillation enables model compression by training a smaller student model to mimic a larger teacher model's outputs and internal representations.

For details on specific distillation algorithms and loss functions (such as `LogitStrategy`), see [Agentic GRPO Implementation](#4.3.2). For the base training infrastructure shared across Tunix, see [PeftTrainer Base Class](#4.1.1).

Sources: `tunix/distillation/distillation_trainer.py:15-42` [tunix/distillation/distillation_trainer.py:15-42](), `tunix/distillation/strategies/base_strategy.py:1-40` [tunix/distillation/strategies/base_strategy.py:1-40]()

---

## Overview

The distillation training system consists of three primary components:
1. **`DistillationTrainer`**: Extends `peft_trainer.PeftTrainer` to orchestrate dual-model training, maintaining a trainable student model and a frozen teacher model [tunix/distillation/distillation_trainer.py:41-42]().
2. **`BaseStrategy` and Subclasses**: Implement specific distillation logic (e.g., logit distillation, attention transfer) managing forward functions and loss calculations [tunix/distillation/strategies/base_strategy.py:34-40](), [tunix/distillation/strategies/logit.py:27-33]().
3. **Data Pipeline and Inputs**: Formats batches via `TrainingInput` to carry tokenized inputs alongside teacher outputs [tunix/distillation/distillation_trainer.py:34-40]().

Sources: `tunix/distillation/distillation_trainer.py:41-80` [tunix/distillation/distillation_trainer.py:41-80](), `tunix/distillation/strategies/base_strategy.py:34-60` [tunix/distillation/strategies/base_strategy.py:34-60]()

---

## Distillation Training Architecture

The following diagram bridges natural language descriptions to the concrete code entities involved in setting up and executing distillation training.

```mermaid
graph TB
    subgraph "Code Entity Space"
        DT["DistillationTrainer<br/>tunix/distillation/distillation_trainer.py"]
        PT["PeftTrainer<br/>tunix/sft/peft_trainer.py"]
        BS["BaseStrategy<br/>tunix/distillation/strategies/base_strategy.py"]
        LS["LogitStrategy<br/>tunix/distillation/strategies/logit.py"]
        TI["TrainingInput<br/>tunix/distillation/distillation_trainer.py"]
        TC["TrainingConfig<br/>tunix/distillation/distillation_trainer.py"]
    end
    
    subgraph "Execution Flow"
        PreProc["strategy.pre_process_models()"]
        PrepInputs["_prepare_inputs()"]
        GetTeacher["strategy.get_teacher_outputs()"]
        TrainLoss["get_train_loss()"]
        EvalLoss["get_eval_loss()"]
    end

    DT -->|inherits| PT
    DT -->|uses| BS
    BS -->|implemented by| LS
    DT -->|processes| TI
    DT -->|configured by| TC
    DT -->|calls during init| PreProc
    DT -->|invokes per step| PrepInputs
    PrepInputs -->|computes grad-free| GetTeacher
    DT -->|delegates to| TrainLoss
    DT -->|delegates to| EvalLoss
```

Sources: `tunix/distillation/distillation_trainer.py:29-68` [tunix/distillation/distillation_trainer.py:29-68](), `tunix/distillation/strategies/base_strategy.py:34-60` [tunix/distillation/strategies/base_strategy.py:34-60]()

---

## DistillationTrainer Class and Implementation

The `DistillationTrainer` class inherits from `peft_trainer.PeftTrainer` [tunix/distillation/distillation_trainer.py:41](). During initialization, it preprocesses the student and teacher models using the provided distillation strategy [tunix/distillation/distillation_trainer.py:61-63]():

```python
student_model, teacher_model = strategy.pre_process_models(
    student_model, teacher_model
)
super().__init__(student_model, optimizer, training_config)
self.strategy = strategy
self.teacher_model = teacher_model
self.loss_fn = self.get_train_loss
self.eval_loss_fn = self.get_eval_loss
self._has_aux = True
```

### Input Preparation and Handling

The trainer defines a specialized `TrainingInput` dataclass that accepts `teacher_output` alongside token inputs [tunix/distillation/distillation_trainer.py:34-40](). In `_prepare_inputs()`, the trainer computes teacher outputs without gradient tracking if operating in training mode (`metrics_logger.Mode.EVAL` bypasses teacher inference) [tunix/distillation/distillation_trainer.py:108-121]():

```python
  @override
  def _prepare_inputs(self, input_data: TrainingInput) -> TrainingInput:
    inputs = self.gen_model_input_fn(input_data)["inputs"]
    if self._mode == metrics_logger.Mode.EVAL:
      teacher_output = None
    else:
      teacher_output = self.strategy.get_teacher_outputs(
          self.teacher_model, inputs
      )

    return TrainingInput(
        input_tokens=input_data.input_tokens,
        input_mask=input_data.input_mask,
        teacher_output=teacher_output,
    )
```

Sources: `tunix/distillation/distillation_trainer.py:41-122` [tunix/distillation/distillation_trainer.py:41-122]()

---

## Strategy Abstraction and LogitStrategy

The distillation strategy governs how losses are computed between student and teacher models.

```mermaid
graph TB
    subgraph "Strategy Hierarchy"
        ABS["BaseStrategy<br/>tunix/distillation/strategies/base_strategy.py"]
        LOG["LogitStrategy<br/>tunix/distillation/strategies/logit.py"]
    end
    
    subgraph "Core Methods"
        CP["compute_loss()"]
        CE["compute_eval_loss()"]
        GT["get_teacher_outputs()"]
        GS["get_student_outputs()"]
    end

    LOG -->|inherits| ABS
    ABS -->|defines abstract| CP
    ABS -->|defines abstract| CE
    ABS -->|implements| GT
    ABS -->|implements| GS
```

### `BaseStrategy` Interface

`BaseStrategy` wraps student and teacher forward functions with `nnx.jit` and provides default loss wrappers [tunix/distillation/strategies/base_strategy.py:34-57]():
- `get_teacher_outputs()`: Executes the teacher forward function and applies `jax.lax.stop_gradient(output)` [tunix/distillation/strategies/base_strategy.py:109-117]().
- `get_student_outputs()`: Executes the student forward pass [tunix/distillation/strategies/base_strategy.py:119-126]().

### `LogitStrategy` Implementation

`LogitStrategy` minimizes the KL divergence between student and teacher logits scaled by temperature, combined with standard task cross-entropy loss [tunix/distillation/strategies/logit.py:27-33]():
- **Temperature Scaling**: Softens probability distributions using `temperature` (`temperature > 0`), scaling KL loss by `temperature**2` [tunix/distillation/strategies/logit.py:56-65, 141-146]().
- **Top-K Distillation**: If `distill_top_k > 0`, it isolates the top-$k$ logits from the teacher to filter out noisy tail distributions before computing KL divergence [tunix/distillation/strategies/logit.py:116-140]().
- **Alpha Blending**: Balances distillation loss against task loss using `alpha` ($\alpha \in [0, 1]$) [tunix/distillation/strategies/logit.py:60-66, 157-160]().

Sources: `tunix/distillation/strategies/base_strategy.py:34-155` [tunix/distillation/strategies/base_strategy.py:34-154](), `tunix/distillation/strategies/logit.py:27-170` [tunix/distillation/strategies/logit.py:27-169]()

---

## Training Loop and Data Flow

During each step of `DistillationTrainer.train()`, inputs flow through model generation, teacher evaluation, student updates, and metric standardization.

```mermaid
sequenceDiagram
    participant Trainer as "DistillationTrainer"
    participant Strategy as "BaseStrategy / LogitStrategy"
    participant Teacher as "teacher_model"
    participant Student as "student_model"
    participant Opt as "Optimizer (optax)"

    Trainer->>Trainer: _prepare_inputs(input_data)
    Trainer->>Strategy: get_teacher_outputs(teacher_model, inputs)
    Note over Teacher: Wrapped in jax.lax.stop_gradient
    Strategy-->>Trainer: teacher_output
    
    Trainer->>Trainer: get_train_loss(model, teacher_output, inputs)
    Trainer->>Strategy: get_train_loss(student_model, teacher_output, inputs)
    Strategy->>Student: get_student_outputs(student_model, inputs)
    Student-->>Strategy: student_output
    Strategy->>Strategy: compute_loss(student_output, teacher_output, labels)
    Strategy-->>Trainer: (loss, metrics)
    
    Trainer->>Trainer: _standardize_loss_output()
    Trainer->>Opt: Compute gradients & apply updates to student_model
```

Sources: `tunix/distillation/distillation_trainer.py:108-170` [tunix/distillation/distillation_trainer.py:108-170](), `tunix/distillation/strategies/base_strategy.py:127-141` [tunix/distillation/strategies/base_strategy.py:127-141]()

---

