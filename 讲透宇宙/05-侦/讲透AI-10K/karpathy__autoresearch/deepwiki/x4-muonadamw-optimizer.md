<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/autoresearch · extra page MuonAdamW Optimizer · fetched 2026-11-19 -->

# MuonAdamW Optimizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)

</details>



## Purpose and Scope

This page documents the `MuonAdamW` optimizer class and its setup, which implements a hybrid optimization strategy combining **AdamW** for scalar and embedding parameters with **Muon** for 2D matrix parameters. The optimizer is instantiated via `model.setup_optimizer()` and used throughout the training loop to update model weights.

For details on how the optimizer is invoked during training, see [3.1.3 Training Loop and Scheduling]().

**Sources:** [train.py:295-428]()

---

## Overview

The `MuonAdamW` class implements a **hybrid optimization strategy** that applies different algorithms based on parameter dimensionality:

- **AdamW**: Applied to embeddings (`wte`, `value_embeds`), unembedding (`lm_head`), and per-layer scalars (`resid_lambdas`, `x0_lambdas`).
- **Muon**: Applied to all 2D matrix parameters (attention projections and MLP layers in `transformer.h`).

This hybrid approach exploits the complementary strengths of both algorithms:
- **AdamW** provides adaptive learning rates with bias correction for 1D/0D parameters.
- **Muon** uses orthogonalization and variance normalization for stable updates to high-dimensional weight matrices.

**Sources:** [train.py:357-361](), [train.py:237-267]()

---

## Architecture: Parameter Groups and Algorithm Assignment

The following diagram maps the relationship between model components and the optimizer's dispatch logic.

### Optimizer Dispatch Logic
```mermaid
graph TB
    subgraph "GPT Model Parameters"
        LMHead["lm_head<br/>(vocab_size × n_embd)"]
        WTE["wte<br/>(vocab_size × n_embd)"]
        ValueEmbeds["value_embeds<br/>(vocab_size × kv_dim)"]
        ResidLambdas["resid_lambdas<br/>(n_layer,)"]
        X0Lambdas["x0_lambdas<br/>(n_layer,)"]
        
        subgraph "transformer.h Matrix Params"
            CQ["c_q weights"]
            CK["c_k weights"]
            CV["c_v weights"]
            CProj["c_proj weights"]
            CFC["c_fc weights"]
            MLPProj["mlp.c_proj weights"]
        end
    end
    
    subgraph "MuonAdamW.step() Dispatch"
        AdamWGroups["'kind': 'adamw' Groups"]
        MuonGroups["'kind': 'muon' Groups<br/>(Grouped by shape)"]
    end
    
    LMHead --> AdamWGroups
    WTE --> AdamWGroups
    ValueEmbeds --> AdamWGroups
    ResidLambdas --> AdamWGroups
    X0Lambdas --> AdamWGroups
    
    CQ --> MuonGroups
    CK --> MuonGroups
    CV --> MuonGroups
    CProj --> MuonGroups
    CFC --> MuonGroups
    MLPProj --> MuonGroups
    
    AdamWGroups --> StepAdamW["_step_adamw()"]
    MuonGroups --> StepMuon["_step_muon()"]
    
    StepAdamW --> AdamWFused["adamw_step_fused()"]
    StepMuon --> MuonFused["muon_step_fused()"]
```

The optimizer's `step()` method iterates through parameter groups and dispatches to the appropriate algorithm based on the `kind` field.

**Sources:** [train.py:422-427](), [train.py:251-263]()

---

## Parameter Group Configuration

The `setup_optimizer()` method creates parameter groups with algorithm-specific hyperparameters:

| Parameter Type | Algorithm | Learning Rate | Betas | Weight Decay | Special Config |
|----------------|-----------|---------------|-------|--------------|----------------|
| `lm_head` | AdamW | `0.004 * dmodel_scale` | `(0.8, 0.95)` | `0.0` | `eps=1e-10` |
| `wte` | AdamW | `0.2 * dmodel_scale` | `(0.8, 0.95)` | `0.0` | `eps=1e-10` |
| `value_embeds` | AdamW | `0.2 * dmodel_scale` | `(0.8, 0.95)` | `0.0` | `eps=1e-10` |
| `resid_lambdas` | AdamW | `0.5 * 0.01` | `(0.8, 0.95)` | `0.0` | `eps=1e-10` |
| `x0_lambdas` | AdamW | `0.5` | `(0.96, 0.95)` | `0.0` | `eps=1e-10`, different β₁ |
| Matrix params | Muon | `0.02` | N/A | `0.2` | `momentum=0.95, ns_steps=5, beta2=0.95` |

**Key observations:**
- **LR scaling by model dimension**: All AdamW learning rates are scaled by `(model_dim / 768)^(-0.5)` [train.py:249-250](), allowing the same hyperparameters to work across different model sizes.
- **Shape-based grouping for Muon**: Matrix parameters are grouped by shape, enabling efficient batched processing via stacking [train.py:258-263]().
- **Different β₁ for x0_lambdas**: The skip connection scalars use `β₁=0.96` instead of `0.8` [train.py:246]().
- **Muon LR boost**: Muon learning rate is multiplied by `max(1.0, rows/cols)^0.5` for non-square matrices [train.py:413]().

**Sources:** [train.py:237-267](), [train.py:249-250](), [train.py:413]()

---

## AdamW Component

### Algorithm Flow

```mermaid
graph TD
    Start["AdamW Step"] --> GetGrad["grad = p.grad"]
    GetGrad --> CheckState{"State<br/>initialized?"}
    CheckState -->|No| InitState["state['step'] = 0<br/>state['exp_avg'] = zeros<br/>state['exp_avg_sq'] = zeros"]
    CheckState -->|Yes| IncrStep
    InitState --> IncrStep["state['step'] += 1"]
    IncrStep --> SetTensors["Set CPU tensors:<br/>_adamw_step_t<br/>_adamw_lr_t<br/>..."]
    SetTensors --> CallFused["adamw_step_fused()"]
    CallFused --> WD["p *= (1 - lr * wd)"]
    WD --> UpdateM1["exp_avg.lerp_(grad, 1-β₁)"]
    UpdateM1 --> UpdateM2["exp_avg_sq.lerp_(grad², 1-β₂)"]
    UpdateM2 --> BiasCorr["bias1 = 1 - β₁^step<br/>bias2 = 1 - β₂^step"]
    BiasCorr --> CalcDenom["denom = sqrt(exp_avg_sq / bias2) + ε"]
    CalcDenom --> Update["p -= (lr / bias1) * (exp_avg / denom)"]
```

### Implementation Details

The AdamW implementation follows the decoupled weight decay formulation:

1. **Weight decay** is applied directly to parameters: `p *= (1 - lr * wd)` [train.py:308]().
2. **First moment** (momentum): `exp_avg.lerp_(grad, 1 - beta1)` [train.py:309]().
3. **Second moment** (variance): `exp_avg_sq.lerp_(grad.square(), 1 - beta2)` [train.py:310]().
4. **Bias correction**: Both moments are divided by their bias correction factors [train.py:311-312]().
5. **Parameter update**: `p -= step_size * (exp_avg / denom)` where `denom = sqrt(exp_avg_sq / bias2) + eps` [train.py:313-315]().

The function `adamw_step_fused()` is **torch.compiled** with `dynamic=False` and `fullgraph=True`, generating optimized CUDA kernels that fuse all operations into a single GPU kernel launch.

**Sources:** [train.py:306-315](), [train.py:374-393]()

---

## Muon Component

The Muon algorithm implements **orthogonalized gradient descent with variance normalization** for 2D matrix parameters.

### Algorithm Stages

```mermaid
graph TD
    Start["Muon Step"] --> Stack["Stack params by shape<br/>stacked_grads = stack([p.grad])<br/>stacked_params = stack(params)"]
    Stack --> Nesterov["Nesterov Momentum<br/>momentum_buffer.lerp_(grads, 1-μ)<br/>g = grads.lerp_(momentum_buffer, μ)"]
    Nesterov --> Polar["Polar Express Orthogonalization<br/>Newton-Schulz iterations (ns_steps=5)"]
    Polar --> NorMuon["NorMuon Variance Reduction<br/>Per-row or per-col normalization<br/>using second_momentum_buffer"]
    NorMuon --> CWD["Cautious Weight Decay<br/>mask = (g * params) >= 0"]
    CWD --> UpdateParams["params -= lr * g + lr * wd * params * mask"]
    UpdateParams --> Unstack["Copy back:<br/>_foreach_copy_(params, unbind())"]
```

### 1. Nesterov Momentum
```python
# [train.py:320-323]()
momentum_buffer.lerp_(stacked_grads, 1 - momentum)
g = stacked_grads.lerp_(momentum_buffer, momentum)
```
Nesterov momentum with coefficient `μ` (scheduled from 0.85 → 0.95 over first 300 steps).

### 2. Polar Express Orthogonalization
The "Polar Express" is a Newton-Schulz algorithm for computing the orthogonal polar factor of a matrix.
```python
# [train.py:324-336]()
X = g.bfloat16()
X = X / (X.norm(dim=(-2, -1), keepdim=True) * 1.02 + 1e-6)

if g.size(-2) > g.size(-1):  # Tall matrices
    for a, b, c in polar_express_coeffs[:ns_steps]:
        A = X.mT @ X
        B = b * A + c * (A @ A)
        X = a * X + X @ B
else:  # Wide matrices
    # ... symmetric logic for wide matrices ...
```
The algorithm uses **5 Newton-Schulz iterations** (`ns_steps=5`) with precomputed coefficients stored in `polar_express_coeffs` [train.py:298-304]().

### 3. NorMuon Variance Reduction
Gradient norms are normalized using an adaptive second moment per-row or per-column:
```python
# [train.py:338-348]()
v_mean = g.float().square().mean(dim=red_dim, keepdim=True)
second_momentum_buffer.lerp_(v_mean, 1 - beta2)
step_size = second_momentum_buffer.clamp_min(1e-10).rsqrt()
# ... normalization and rescaling ...
g = g * final_scale
```

### 4. Cautious Weight Decay
Weight decay is applied only when the gradient and parameter have the same sign:
```python
# [train.py:350-354]()
mask = (g * stacked_params) >= 0
stacked_params.sub_(lr * g + lr * wd * stacked_params * mask)
```

**Sources:** [train.py:298-354](), [train.py:409-419]()

---

## Implementation: Compiled Kernels and CPU Tensors

### Torch.compile Usage
Both step functions are decorated with `@torch.compile(dynamic=False, fullgraph=True)` to generate specialized CUDA kernels:
- `adamw_step_fused` [train.py:306]()
- `muon_step_fused` [train.py:317]()

### CPU Tensors to Avoid Recompilation
The optimizer stores hyperparameters as 0-D CPU tensors to prevent `torch.compile` from recompiling when scalar values change [train.py:363-372](). These are updated each step and passed to the compiled functions.

```python
# [train.py:363-365]()
self._adamw_step_t = torch.tensor(0.0, dtype=torch.float32, device="cpu")
self._adamw_lr_t = torch.tensor(0.0, dtype=torch.float32, device="cpu")
```

**Sources:** [train.py:306-317](), [train.py:363-372](), [train.py:385-390](), [train.py:411-414]()

---

## Runtime Parameter Updates

During training, hyperparameters are adjusted each step in the main loop:

### Learning Rate and Momentum Schedules
- **LR Schedule**: `group["lr"] = group["initial_lr"] * lrm` [train.py:560-561]().
- **Muon Momentum**: `muon_momentum` increases from 0.85 → 0.95 over 300 steps [train.py:528-530]().
- **Muon Weight Decay**: `muon_weight_decay` decays linearly to 0 over the training duration [train.py:532-533]().

**Sources:** [train.py:519-534](), [train.py:556-564]()

---

