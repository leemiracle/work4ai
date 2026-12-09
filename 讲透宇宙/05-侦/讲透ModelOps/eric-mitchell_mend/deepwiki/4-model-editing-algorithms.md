<!-- source: DeepWiki mcp.deepwiki.com · repo eric-mitchell/mend · page 4 Model Editing Algorithms · fetched 2026-11-28 -->

# Model Editing Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [algs/efk.py](algs/efk.py)
- [algs/enn.py](algs/enn.py)
- [algs/ft.py](algs/ft.py)
- [algs/mend.py](algs/mend.py)

</details>



This document provides a comprehensive overview of the four model editing algorithms implemented in MEND. Each algorithm represents a different approach to efficiently updating neural network parameters to incorporate new knowledge while preserving existing capabilities.

For configuration details of these algorithms, see [Algorithm Configuration](#6.1). For information about running experiments with these algorithms, see [Experiments](#5).

## Algorithm Overview

MEND supports four distinct model editing algorithms, each with different computational requirements, training needs, and performance characteristics:

| Algorithm | Class | Training Required | Approach | Key Strength |
|-----------|-------|------------------|----------|--------------|
| MEND | `MEND` | Yes | Gradient decomposition via learned transforms | Fast inference, gradient-based |
| EFK | `EFK` | Yes | LSTM-conditioned parameter updates | Context-aware conditioning |
| ENN | `ENN` | Yes | First-order MAML meta-learning | Principled meta-learning |
| FT | `FT` | No | Fine-tuning with locality regularization | No training required, simple |

Sources: [algs/mend.py:119-248](), [algs/efk.py:29-118](), [algs/enn.py:13-64](), [algs/ft.py:12-122]()

## Algorithm Architecture

```mermaid
graph TB
    subgraph "EditableModel Base Class"
        EM["EditableModel"]
    end
    
    subgraph "MEND Algorithm"
        MEND_CLASS["MEND(EditableModel)"]
        GT["GradientTransform"]
        HOOKS["hook_model()"]
        
        MEND_CLASS --> GT
        MEND_CLASS --> HOOKS
    end
    
    subgraph "EFK Algorithm" 
        EFK_CLASS["EFK(EditableModel)"]
        OSL["OneShotLearner"]
        LSTM["LSTMConditioner"]
        CP["ConditionedParameter"]
        
        EFK_CLASS --> OSL
        OSL --> LSTM
        OSL --> CP
    end
    
    subgraph "ENN Algorithm"
        ENN_CLASS["ENN(EditableModel)"]
        FOMAML["fomaml_callback"]
        HIGHER["higher.innerloop_ctx"]
        
        ENN_CLASS --> FOMAML
        ENN_CLASS --> HIGHER
    end
    
    subgraph "FT Algorithm"
        FT_CLASS["FT(EditableModel)"]
        LOCALITY["kl_loc_loss"]
        RANK["Low-rank updates"]
        
        FT_CLASS --> LOCALITY
        FT_CLASS --> RANK
    end
    
    EM --> MEND_CLASS
    EM --> EFK_CLASS
    EM --> ENN_CLASS
    EM --> FT_CLASS
```

Sources: [algs/mend.py:119](), [algs/efk.py:29](), [algs/enn.py:13](), [algs/ft.py:12](), [editable_model.py]()

## Core Edit Interface

All algorithms implement the same core interface through the `EditableModel` base class:

```mermaid
graph LR
    subgraph "Edit Process Flow"
        INPUT["batch, condition, detach_history"] --> EDIT["algorithm.edit()"]
        EDIT --> OUTPUT["edited_model, info_dict"]
    end
    
    subgraph "Algorithm-Specific Processing"
        EDIT --> MEND_PROC["MEND: GradientTransform"]
        EDIT --> EFK_PROC["EFK: OneShotLearner"]
        EDIT --> ENN_PROC["ENN: innerloop_ctx"]
        EDIT --> FT_PROC["FT: Fine-tuning loop"]
    end
    
    subgraph "Parameter Updates"
        MEND_PROC --> MEND_UPD["Transformed gradients"]
        EFK_PROC --> EFK_UPD["Conditioned parameters"]
        ENN_PROC --> ENN_UPD["Meta-learned updates"]
        FT_PROC --> FT_UPD["Residual updates"]
    end
    
    MEND_UPD --> OUTPUT
    EFK_UPD --> OUTPUT
    ENN_UPD --> OUTPUT
    FT_UPD --> OUTPUT
```

Sources: [algs/mend.py:180-247](), [algs/efk.py:75-117](), [algs/enn.py:39-63](), [algs/ft.py:70-121]()

## MEND: Gradient Decomposition

The MEND algorithm uses learned gradient transformation networks to decompose gradients into factors that enable efficient parameter updates.

### Core Components

The `MEND` class [algs/mend.py:119-248]() implements gradient decomposition through:

- **`GradientTransform`** [algs/mend.py:26-117](): Neural networks that transform gradient factors
- **Gradient hooks** [hooks.py](): Capture intermediate activations during forward pass
- **Shared vs. parameter-specific transforms**: Configurable via `config.mend.shared`

### Transform Architecture

```mermaid
graph TB
    subgraph "Gradient Capture"
        FORWARD["model(**batch)"] --> HOOKS_CAPTURE["__x__, __delta__ via hooks"]
        HOOKS_CAPTURE --> LOSS["edit_loss_fn()"]
        LOSS --> BACKWARD["loss.backward()"]
    end
    
    subgraph "Gradient Transformation"
        BACKWARD --> GT_INPUT["GradientTransform(x, delta)"]
        GT_INPUT --> MLP1["mlp1(x_input)"]
        GT_INPUT --> MLP2["mlp2(delta_input)"]
        MLP1 --> TRANSFORMED_X["transformed_x"]
        MLP2 --> TRANSFORMED_DELTA["transformed_delta"]
    end
    
    subgraph "Parameter Updates"
        TRANSFORMED_X --> EINSUM["torch.einsum('bi,bj->ji', x, delta)"]
        TRANSFORMED_DELTA --> EINSUM
        EINSUM --> MEAN_GRADS["mean_grads"]
        MEAN_GRADS --> UPDATES["edit_lrs * mean_grads"]
        UPDATES --> NEW_PARAMS["p + updates[n]"]
    end
```

Sources: [algs/mend.py:180-247](), [algs/mend.py:26-117](), [hooks.py]()

## EFK: LSTM-Conditioned Updates

The EFK algorithm conditions parameter updates on context using LSTM encoders and learned conditioning networks.

### Architecture

```mermaid
graph TB
    subgraph "Context Processing"
        CONTEXT_INPUT["condition['input_ids'], condition['attention_mask']"] --> LSTM_COND["LSTMConditioner"]
        LSTM_COND --> EMBEDDING["Embedding layer"]
        EMBEDDING --> LSTM["PytorchSeq2VecWrapper(LSTM)"]
        LSTM --> LINEAR["FeedForward"]
        LINEAR --> CONDITION_VEC["condition vector"]
    end
    
    subgraph "Gradient Processing"
        EDIT_BATCH["batch"] --> FORWARD["model(**batch)"]
        FORWARD --> EDIT_LOSS["edit_loss_fn()"]
        EDIT_LOSS --> GRADS["torch.autograd.grad()"]
    end
    
    subgraph "Parameter Conditioning"
        CONDITION_VEC --> COND_PARAM["ConditionedParameter"]
        GRADS --> COND_PARAM
        COND_PARAM --> CONDITIONERS["torch.nn.Sequential(Linear, Tanh, Linear)"]
        CONDITIONERS --> PARAM_UPDATES["conditioned parameter updates"]
    end
    
    subgraph "Model Update"
        PARAM_UPDATES --> NEW_PARAM["p + params_dict[n] or p + params_dict[n].T"]
        NEW_PARAM --> FUNCTIONAL["make_functional(model)"]
        FUNCTIONAL --> UPDATED_MODEL["updated model"]
    end
```

Sources: [algs/efk.py:75-117](), [algs/efk.py:186-220](), [algs/efk.py:120-184](), [algs/efk.py:222-272]()

## ENN: Meta-Learning Updates

The ENN algorithm uses first-order MAML to learn how to quickly adapt to new tasks through meta-learning.

### Inner Loop Processing

```mermaid
graph TB
    subgraph "MAML Setup"
        MODEL["model"] --> INNER_LOOP["higher.innerloop_ctx()"]
        EDIT_LRS["self.edit_lrs"] --> SGD_OPT["torch.optim.SGD"]
        SGD_OPT --> INNER_LOOP
    end
    
    subgraph "Inner Loop Steps"
        INNER_LOOP --> FMODEL["fmodel, diffopt"]
        FMODEL --> N_STEPS["for edit_step in range(n_edit_steps)"]
        N_STEPS --> FORWARD["_logits(fmodel(**batch))"]
        FORWARD --> LOSS["edit_loss_fn()"]
        LOSS --> STEP["diffopt.step(loss, grad_callback)"]
        STEP --> FOMAML["fomaml_callback() if first_order"]
        FOMAML --> N_STEPS
    end
    
    subgraph "Model Return"
        STEP --> DETACH_CHECK["detach_history?"]
        DETACH_CHECK -->|"True"| NEW_MODEL["model_constructor()"]
        DETACH_CHECK -->|"False"| FMODEL_RETURN["return fmodel"]
        NEW_MODEL --> LOAD_STATE["load_state_dict(fmodel.state_dict())"]
        LOAD_STATE --> RETURN_MODEL["return ENN(model_edited, ...)"]
        FMODEL_RETURN --> RETURN_MODEL
    end
```

Sources: [algs/enn.py:39-63](), [algs/enn.py:9-10]()

## FT: Fine-Tuning with Locality

The FT algorithm performs traditional fine-tuning with optional low-rank constraints and locality regularization to prevent catastrophic forgetting.

### Update Strategy

```mermaid
graph TB
    subgraph "Parameter Setup"
        INNER_PARAMS["config.model.inner_params"] --> RANK_CHECK["config.ft.rank is not None?"]
        RANK_CHECK -->|"True"| LOW_RANK["u @ v decomposition"]
        RANK_CHECK -->|"False"| FULL_RANK["torch.zeros_like(p)"]
        LOW_RANK --> OPT_PARAMS["optimization parameters"]
        FULL_RANK --> OPT_PARAMS
    end
    
    subgraph "Edit Loop"
        OPT_PARAMS --> OPTIMIZER["torch.optim[config.ft.opt]"]
        OPTIMIZER --> EDIT_STEPS["for edit_step in range(max_edit_steps)"]
        EDIT_STEPS --> RESIDUALS["compute residuals"]
        RESIDUALS --> EDITED_PARAMS["p + residuals[n]"]
        EDITED_PARAMS --> EDIT_LOSS["_edit_loss()"]
    end
    
    subgraph "Loss Computation"
        EDIT_LOSS --> L_EDIT["edit_loss_fn()"]
        EDIT_LOSS --> LOCALITY_CHECK["locality.enabled?"]
        LOCALITY_CHECK -->|"True"| L_LOC["kl_loc_loss()"]
        LOCALITY_CHECK -->|"False"| NO_LOC["l_loc = nan"]
        L_EDIT --> COMBINED["l_loc + cedit * l_edit"]
        L_LOC --> COMBINED
        NO_LOC --> COMBINED
    end
    
    subgraph "Update Step"
        COMBINED --> BACKWARD["loss.backward()"]
        BACKWARD --> CLIP["grad_clip"]
        CLIP --> OPT_STEP["optimizer.step()"]
        OPT_STEP --> ACC_CHECK["acc == 1.0?"]
        ACC_CHECK -->|"False"| EDIT_STEPS
        ACC_CHECK -->|"True"| DONE["break"]
    end
```

Sources: [algs/ft.py:70-121](), [algs/ft.py:28-47](), [losses.py]()

## Algorithm Selection Guide

| Use Case | Recommended Algorithm | Rationale |
|----------|----------------------|-----------|
| Fast inference, trained hypernetwork | MEND | Minimal inference overhead after training |
| Context-dependent edits | EFK | LSTM conditioning provides context awareness |
| Principled meta-learning | ENN | MAML provides theoretical guarantees |
| No training budget | FT | Works out-of-the-box, no hypernetwork training |
| Large-scale deployment | MEND or EFK | Trainable components amortize cost |
| Experimental/prototyping | FT | Simplest to configure and run |

Sources: [algs/mend.py](), [algs/efk.py](), [algs/enn.py](), [algs/ft.py]()

---

