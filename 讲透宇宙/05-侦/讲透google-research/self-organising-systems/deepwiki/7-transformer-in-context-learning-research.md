<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/self-organising-systems · page 7 Transformer In-Context Learning Research · fetched 2026-11-24 -->

# Transformer In-Context Learning Research

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [transformers_learn_icl_by_gd/README.md](transformers_learn_icl_by_gd/README.md)
- [transformers_learn_icl_by_gd/constructed_token_setup.ipynb](transformers_learn_icl_by_gd/constructed_token_setup.ipynb)
- [transformers_learn_icl_by_gd/non_linear_regression.ipynb](transformers_learn_icl_by_gd/non_linear_regression.ipynb)
- [transformers_learn_icl_by_gd/normal_token_construct.ipynb](transformers_learn_icl_by_gd/normal_token_construct.ipynb)

</details>



## Purpose and Scope

This system implements experiments to investigate whether transformers perform in-context learning (ICL) by implicitly implementing gradient descent. The research demonstrates that trained transformers can learn to mimic gradient descent updates through their self-attention mechanisms, enabling them to solve regression tasks in-context without explicit weight updates.

This is an independent research system within the repository. For information about other neural network systems, see [Neural Cellular Automata Systems](#6). For the main self-organizing biological agents system, see [Biomaker CA System](#2).

**Sources:** [transformers_learn_icl_by_gd/README.md:1-14]()

## Research Hypothesis

The central hypothesis is that transformers performing in-context learning internally implement gradient descent-like algorithms. When given example input-output pairs as context tokens, the transformer's self-attention layers compute updates that are mathematically equivalent to gradient descent steps on a linear regression objective.

### Key Research Questions

| Question | Approach | Notebook |
|----------|----------|----------|
| Can transformers implement gradient descent with concatenated tokens? | Train transformers where tokens combine (x_i, y_i) | `constructed_token_setup.ipynb` |
| Do standard token sequences require copying before gradient descent? | Train with interleaved tokens e_{2i}=x_i, e_{2i+1}=y_i | `normal_token_construct.ipynb` |
| Can transformers learn non-linear in-context mappings? | Test on sine wave regression tasks | `non_linear_regression.ipynb` |

**Sources:** [transformers_learn_icl_by_gd/README.md:1-14](), [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:8-11]()

## System Architecture

```mermaid
graph TB
    subgraph "Data Generation"
        DATA_CREATOR["create_reg_data_classic_token<br/>create_reg_data_sin"]
        WEIGHTS_GD["create_weights<br/>Construct GD baseline"]
    end
    
    subgraph "Model Components"
        TRANSFORMER["Transformer<br/>src.transformer.Transformer"]
        CONFIG["Configuration<br/>config dict"]
        HAIKU["Haiku Neural Network<br/>dm-haiku"]
    end
    
    subgraph "Training Pipeline"
        INIT["init()<br/>Initialize optimizer and state"]
        UPDATE["update()<br/>Training step"]
        PREDICT_TEST["predict_test.apply<br/>Evaluation"]
    end
    
    subgraph "Analysis Functions"
        ANALYSE["analyse()<br/>Gradient alignment"]
        ANALYSE_COPY["analyse_copy()<br/>Token copying behavior"]
        OOD["ood() / ood_other_d()<br/>Out-of-distribution tests"]
        NOISY["noisy_data_ana()<br/>Robustness tests"]
        PREDICT_ATTN["predict_attn.apply<br/>Attention visualization"]
    end
    
    DATA_CREATOR --> INIT
    CONFIG --> TRANSFORMER
    TRANSFORMER --> INIT
    HAIKU --> TRANSFORMER
    
    INIT --> UPDATE
    UPDATE --> PREDICT_TEST
    
    PREDICT_TEST --> ANALYSE
    PREDICT_TEST --> ANALYSE_COPY
    PREDICT_TEST --> OOD
    PREDICT_TEST --> NOISY
    PREDICT_TEST --> PREDICT_ATTN
    
    WEIGHTS_GD --> ANALYSE
```

**System Architecture Diagram**

The system consists of three main layers: data generation creates linear/non-linear regression tasks, model components define the transformer architecture, and analysis functions compare transformer behavior against explicit gradient descent.

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:69-76](), [transformers_learn_icl_by_gd/non_linear_regression.ipynb:69-76]()

## Token Construction Strategies

The system supports two fundamentally different token construction approaches, each requiring different transformer architectures to succeed.

### Concatenated Token Construction

In this approach, each token embeds both input and output: `e_i = (x_i, y_i)`.

**Configuration:**
- Set `config.classic_token_const = False` (default)
- Use `create_reg_data()` for data generation
- Enables single-layer transformers to perform gradient descent directly

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:8-11](), [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:160-164]()

### Interleaved Token Construction

Standard approach where inputs and outputs alternate: `e_{2i} = x_i, e_{2i+1} = y_i`.

**Configuration:**
- Set `config.classic_token_const = True`
- Use `create_reg_data_classic_token()` for data generation
- Requires first layer to copy neighboring tokens before gradient descent can occur
- Often uses `config.first_layer_sm = True` to enable softmax attention in first layer for copying

**Sources:** [transformers_learn_icl_by_gd/normal_token_construct.ipynb:8-11](), [transformers_learn_icl_by_gd/normal_token_construct.ipynb:130]()

## Core Configuration System

```mermaid
graph LR
    subgraph "Architecture Settings"
        NUM_LAYERS["config.num_layers<br/>Transformer depth"]
        NUM_HEADS["config.num_heads<br/>Attention heads"]
        KEY_SIZE["config.key_size<br/>Token dimension"]
        DEQ["config.deq<br/>Recurrent layer sharing"]
    end
    
    subgraph "Attention Settings"
        SOFTMAX["config.use_softmax<br/>Softmax attention"]
        FIRST_SM["config.first_layer_sm<br/>Softmax in layer 1 only"]
        LAYER_NORM["config.layer_norm<br/>Layer normalization"]
    end
    
    subgraph "Training Settings"
        LR["config.lr<br/>Learning rate"]
        BS["config.bs<br/>Batch size"]
        STEPS["config.training_steps<br/>Training iterations"]
        ADAM["config.adam<br/>Use Adam optimizer"]
    end
    
    subgraph "Task Settings"
        INPUT_SIZE["config.input_size<br/>Input dimensionality"]
        DATASET_SIZE["config.dataset_size<br/>Context examples"]
        INPUT_RANGE["config.input_range<br/>Data distribution scale"]
    end
    
    subgraph "Analysis Settings"
        ANALYSE_FLAG["config.analyse<br/>Enable gradient analysis"]
        PRE_TRAIN_GD["config.pre_train_gd<br/>Optimize GD baseline"]
        GD_DEQ["config.gd_deq<br/>Recurrent GD"]
    end
```

**Configuration System Diagram**

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:104-183](), [transformers_learn_icl_by_gd/non_linear_regression.ipynb:86-149]()

## Training and Evaluation Pipeline

The training pipeline alternates between supervised training on regression tasks and analysis of gradient alignment.

```mermaid
graph TD
    INIT["init()<br/>Initialize optimizer, train_state, rng"]
    
    CREATE_GD["create_weights()<br/>Construct GD baseline"]
    SCAN_LRS["scan_lrs()<br/>Find optimal GD learning rate"]
    PRE_TRAIN["pre_train_gd_hps()<br/>Optimize GD whitening/lr"]
    
    TRAINING_LOOP["Training Loop<br/>(config.training_steps iterations)"]
    
    GEN_DATA["data_creator()<br/>Generate batch"]
    UPDATE_STEP["update(train_state, data)<br/>Gradient descent step"]
    
    EVAL_EVERY["Every 100-1000 steps"]
    PREDICT["predict_test.apply()<br/>Compute loss on eval set"]
    
    ALIGNMENT["analyse()<br/>cos_sim, w_norm, p_norm"]
    OOD_TESTS["ood() / ood_other_d()<br/>Test on larger inputs/targets"]
    NOISY_TESTS["noisy_data_ana()<br/>Test with noisy data"]
    INTERPOLATE["interpolate_weights()<br/>Blend TF and GD weights"]
    
    INIT --> CREATE_GD
    CREATE_GD --> SCAN_LRS
    SCAN_LRS --> PRE_TRAIN
    PRE_TRAIN --> TRAINING_LOOP
    
    TRAINING_LOOP --> GEN_DATA
    GEN_DATA --> UPDATE_STEP
    UPDATE_STEP --> EVAL_EVERY
    
    EVAL_EVERY --> PREDICT
    PREDICT --> ALIGNMENT
    PREDICT --> OOD_TESTS
    PREDICT --> NOISY_TESTS
    PREDICT --> INTERPOLATE
    
    ALIGNMENT --> TRAINING_LOOP
    OOD_TESTS --> TRAINING_LOOP
    NOISY_TESTS --> TRAINING_LOOP
    INTERPOLATE --> TRAINING_LOOP
```

**Training Pipeline Diagram**

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:545-703](), [transformers_learn_icl_by_gd/non_linear_regression.ipynb:476-543]()

### Key Training Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `init()` | Initialize optimizer, training state, and RNG | src/train.py |
| `update(train_state, data, optimiser)` | Perform single training step | src/train.py |
| `predict_test.apply(params, rng, data, is_gd)` | Evaluate loss on test data | src/train.py |
| `scan_lrs(eval_rng, lin_diag, bs)` | Find optimal learning rate for GD baseline | src/train.py |
| `pre_train_gd_hps(rng, params)` | Optimize GD hyperparameters (whitening, lr) | src/train.py |

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:545-703]()

## Gradient Descent Baseline Construction

A critical component is constructing an explicit gradient descent baseline to compare against transformer behavior.

### Baseline Creation

The `create_weights()` function constructs transformer parameters that explicitly implement gradient descent:

```python
params_gd = create_weights(
    config.input_size,      # Input dimensionality
    1,                       # Output dimensionality  
    config.dataset_size,    # Number of context examples
    lr_min,                 # Learning rate for GD
    initial_weights,        # Initial predictor weights
    lin_diag=False,         # Use full matrices vs diagonal
    gd_deq=config.gd_deq,  # Recurrent (weight-tied) GD
    num_layers=config.num_layers,
    input_mlp_rnd=rng,      # For input projection
    in_proj=config.in_proj  # Use input projection
)
```

### Two-Stage Optimization (GD++)

For multi-layer transformers, a two-stage process creates an improved baseline:

1. **Stage 1:** Find optimal learning rate via `scan_lrs()`
2. **Stage 2:** Pre-train GD to optimize whitening and learning rate via `pre_train_gd_hps()`

This "GD++" baseline provides tighter alignment with learned transformers.

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:556-577](), [transformers_learn_icl_by_gd/non_linear_regression.ipynb:486-494]()

## Alignment Analysis Metrics

The system measures how closely transformer updates match gradient descent using three complementary metrics:

### Cosine Similarity

Measures angular alignment between transformer gradients and GD gradients:

```
cos_sim = <∇TF, ∇GD> / (||∇TF|| × ||∇GD||)
```

Values near 1 indicate the transformer computes gradients parallel to true gradient descent.

### Gradient Norm Difference

L2 distance between transformer-computed gradients and GD gradients:

```
w_norm = ||∇TF - ∇GD||₂
```

Low values indicate gradient magnitudes match.

### Prediction Difference

L2 distance between transformer predictions and GD predictions:

```
p_norm = ||y_TF - y_GD||₂
```

Measures end-to-end functional equivalence.

**Analysis Function:**
```python
cos_sim, w_norm, p_norm = analyse(eval_data, train_state, eval_rng, params_gd)
```

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:619-639](), [transformers_learn_icl_by_gd/non_linear_regression.ipynb:527-539]()

## Out-of-Distribution Testing

The system rigorously tests whether learned ICL behavior generalizes beyond training distribution.

```mermaid
graph LR
    subgraph "Input Scale Tests"
        IR_IN["Input range test<br/>x ~ U(-α, α)"]
        IR_OUT["Input multiplier test<br/>αx"]
    end
    
    subgraph "Target Scale Tests"
        WS_IN["Weight scale test<br/>W ~ N(0, αI)"]
        WS_OUT["Weight multiplier test<br/>αW"]
    end
    
    subgraph "Functions"
        OOD_FUNC["ood(train_state, rng, params, steps)<br/>Test on same distribution"]
        OOD_OTHER["ood_other_d(train_state, rng, params)<br/>Test on scaled data"]
    end
    
    IR_IN --> OOD_FUNC
    IR_OUT --> OOD_OTHER
    WS_IN --> OOD_FUNC
    WS_OUT --> OOD_OTHER
```

**Out-of-Distribution Test Types**

### Test Functions

**`ood(train_state, eval_rng, params, steps)`**
- Tests on input ranges α ∈ [0.5, 2.0] where x ~ U(-α, α)
- Tests on weight scales α ∈ [0.5, 5.0] where W ~ N(0, αI)
- Returns: `(ir_t, ws_t, ir_gd, ws_gd, losses)`

**`ood_other_d(train_state, eval_rng, params)`**
- Tests on input multipliers α ∈ [0.5, 5.0] where inputs are αx
- Tests on weight multipliers α ∈ [0.5, 5.0] where weights are αW  
- Returns: `(ir_t_ood, ws_t_ood, ir_gd_ood, ws_gd_ood, losses)`

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:647-689](), [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:833-975]()

## Noisy Data Robustness

Tests transformer and GD baseline robustness to noisy training examples:

```python
losses_noisy, losses_gd_noisy = noisy_data_ana(train_state, eval_rng, params_gd)
```

Progressively adds noisy samples (from 0 to `config.dataset_size`) and measures loss degradation.

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:691-703]()

## Weight Interpolation

For single-head, recurrent transformers without softmax, the system can interpolate between learned transformer weights and constructed GD weights:

```python
losses_int, inter_params = interpolate_weights(train_state, params_gd_trained)
```

This interpolation is possible because both models exist in equivalent function spaces when properly parameterized. The interpolated model often achieves intermediate performance between pure transformer and pure GD.

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:481-534](), [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:613]()

## Non-Linear Regression Experiments

The `non_linear_regression.ipynb` notebook extends the framework to test whether transformers can learn non-linear in-context mappings.

### Sine Wave Task

**Data Generation:**
```python
data_creator = vmap(create_reg_data_sin,
                    in_axes=(0, None, None, None, None, None),
                    out_axes=0)
```

Generates sine wave regression tasks: `y = sin(x + phase) × amplitude`

### Architecture Modifications

- Uses MLP input projection: `config.input_mlp = True`
- Higher dimensional embeddings: `config.input_mlp_out_dim = 40`
- Embedding projection: `config.in_proj = True`, `config.emb_size = 40`

### Visualization

```python
preds, eval_data = test_sin(params_c, rng, True)
preds_tr, eval_data = test_sin(save_train_params, rng, False)
sin_plot(preds, eval_data, other_preds=preds_tr)
```

Plots learned functions at each iteration step, showing progressive refinement from initialization through multiple gradient descent / attention layers.

**Sources:** [transformers_learn_icl_by_gd/non_linear_regression.ipynb:8-11](), [transformers_learn_icl_by_gd/non_linear_regression.ipynb:128-149](), [transformers_learn_icl_by_gd/non_linear_regression.ipynb:579-586]()

## Token Copying Analysis

For standard (interleaved) token construction, the first transformer layer must copy neighboring tokens before subsequent layers can perform gradient descent.

### Copying Metrics

```python
own, own_one, other = analyse_copy(eval_data, train_state, eval_rng)
```

Computes three partial derivative norms:

| Metric | Meaning | Desired Value |
|--------|---------|---------------|
| `own` | ∂t(e_j) / ∂e_j | Low (minimal self-dependence) |
| `own_one` | ∂t(e_j) / ∂e_{j+1} | High (copy from neighbor) |
| `other` | ∂t(e_j) / ∂e_{k≠j,j+1} | Low (ignore other tokens) |

For successful copying, `own_one >> own` and `own_one >> other`.

**Sources:** [transformers_learn_icl_by_gd/normal_token_construct.ipynb:8-11](), [transformers_learn_icl_by_gd/normal_token_construct.ipynb:476]()

## Attention Visualization

The system provides extensive attention visualization capabilities to understand learned mechanisms.

### Attention Matrices

```python
attn = predict_attn.apply(train_state.params, eval_rng, eval_data[0], False)
```

Returns attention activations `K^T Q` for each layer and head before softmax (if used).

### Single Task Attention

Visualizes attention pattern for individual regression tasks:
- X-axis: Key tokens (1 to dataset_size+1)
- Y-axis: Query tokens (1 to dataset_size+1)  
- Color: Attention activation strength

### Task-Averaged Attention

Averages attention patterns across multiple tasks to reveal general learned structures:
```python
mean = jnp.mean(attn[layer_idx][:, head_idx, :, :], axis=0)
```

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:987-1030](), [transformers_learn_icl_by_gd/normal_token_construct.ipynb:536-579]()

## Weight Matrix Visualization

Visualizes effective weight transformations in each attention head:

```python
# For each layer and head, compute:
KQ = W_K^T @ W_Q  # Key-Query product
LV = W_V @ W_P    # Value-Projection product
```

These products reveal:
- **KQ matrix:** Which tokens attend to which (before softmax)
- **LV matrix:** How values are transformed and combined

For gradient descent-like behavior:
- KQ should show causal (lower-triangular) structure
- LV should approximate gradient update operators

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:1067-1114](), [transformers_learn_icl_by_gd/normal_token_construct.ipynb:632-675]()

## Recurrent Transformers

The system supports recurrent transformers that share weights across layers via `config.deq = True`.

### Deep Equilibrium (DEQ) Mode

When `config.deq = True`:
- Same attention layer applied multiple times
- `config.num_layers` controls iteration count
- `config.dampening` controls step size scaling

### Iterative Refinement

For recurrent single-layer transformers, you can visualize iterative refinement:

```python
config.num_layers = 50  # Many iterations
config.dampening = 0.75  # Step size dampening
losses_tr = predict_test.apply(train_state.params, eval_rng, eval_data, False)
```

Each iteration should progressively reduce loss, mimicking gradient descent iterations.

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:770-822](), [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:109-119]()

## Linear Regression Ground Truth

The notebooks include standalone linear regression code to validate the gradient descent baseline:

```python
def forward(W, X, Y, X_test, Y_test, lr=1., wd=0.0):
    def update_step(carry, i):
        (W, X, Y, lr, wd) = carry
        P = jnp.einsum("...oj,...ij->...io", W, X)
        delta_W = -lr * 1/X.shape[1] * (jnp.einsum("...ij,...ik->...jk", P-Y, X) - wd*W)
        return (W + delta_W, X, Y, lr, wd), (0.5*jnp.mean((Y-P)**2), ...)
    return jax.lax.scan(update_step, (W, X, Y, lr, wd), xs=None, length=num_iterations)
```

This explicit implementation serves as ground truth for validating that `create_weights()` correctly implements gradient descent.

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:1152-1223]()

## Running Constructed Transformer Forward

The notebook can run the explicitly constructed GD-equivalent transformer forward to verify exact equivalence:

```python
# Construct GD weights
params_new = create_weights(input_size, output_size, 
                            number_of_datapoints, learning_rate, W_init, 
                            gd_deq=True)

# Create token context
query = jnp.concatenate([data[2], jnp.zeros_like(data[3])], axis=2)
context = jnp.concatenate([data[0], data[1]], axis=2)
all_data = jnp.concatenate([context, query], axis=1)

# Initialize query with initial prediction
inits = jnp.einsum("nkj,nij->nki", all_data[:, -1:, :-output_size], W_init)
all_data = all_data.at[:, -1:, -output_size:].set((-1)*inits)

# Run forward pass
preds = predict.apply(params_new, rng, all_data, True)
preds_stack = predict_stack.apply(params_new, rng, all_data, True)
```

The difference between `preds` and ground truth GD predictions should be numerically negligible.

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:1234-1264]()

## Key Configuration Parameters

### Architecture Parameters

| Parameter | Type | Purpose | Default Values |
|-----------|------|---------|----------------|
| `num_layers` | int | Number of transformer layers | 1-3 |
| `num_heads` | int | Attention heads per layer | 1-2 |
| `key_size` | int | Token embedding dimension | 11-40 |
| `widening_factor` | int | MLP hidden layer expansion | 4 |
| `deq` | bool | Recurrent weight sharing | True/False |
| `gd_deq` | bool | Recurrent GD baseline | True/False |

### Attention Parameters

| Parameter | Type | Purpose | Default Values |
|-----------|------|---------|----------------|
| `use_softmax` | bool | Apply softmax to attention | True/False |
| `first_layer_sm` | bool | Softmax only in first layer | True/False |
| `layer_norm` | bool | Use layer normalization | False |
| `att_only_trans` | bool | Attention-only (no MLP) | True |
| `dampening` | float | Gradient step size scaling | 1.0 |

### Training Parameters

| Parameter | Type | Purpose | Default Values |
|-----------|------|---------|----------------|
| `training_steps` | int | Training iterations | 5000-50000 |
| `lr` | float | Learning rate | 0.0005-0.001 |
| `bs` | int | Batch size | 512-2048 |
| `adam` | bool | Use Adam optimizer | True |
| `grad_clip_value` | float | Gradient clipping threshold | 0.001-100 |
| `init_scale` | float | Weight initialization scale | 0.002/num_layers |

### Task Parameters

| Parameter | Type | Purpose | Default Values |
|-----------|------|---------|----------------|
| `dataset_size` | int | Context examples per task | 10 |
| `input_size` | int | Input dimensionality | 10-39 |
| `input_range` | float | Data distribution scale | 1-10 |
| `distract_size` | int | Number of distractor tokens | 0 |
| `non_linear_reg_task` | bool | Use non-linear regression | False |

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:104-183](), [transformers_learn_icl_by_gd/non_linear_regression.ipynb:86-149]()

## Typical Experimental Workflow

### 1. Concatenated Token Setup (Single Layer)

```python
# Configure for concatenated tokens
config.deq = True
config.gd_deq = True  
config.num_layers = 1
config.num_heads = 1
config.use_softmax = False

# Train transformer
optimiser, train_state, _, rng = init()
for step in range(config.training_steps):
    train_data = data_creator(...)
    train_state, metrics = update(train_state, train_data, optimiser)
    
    if step % 100 == 0:
        # Evaluate alignment with GD
        cos_sim, w_norm, p_norm = analyse(eval_data, train_state, eval_rng, params_gd)
```

### 2. Interleaved Token Setup (Multi-Layer)

```python
# Configure for standard tokens
config.classic_token_const = True
config.deq = False
config.num_layers = 2
config.first_layer_sm = True  # Softmax in first layer for copying
config.pos_enc = True
config.concat_pos_enc = True

# Train and analyze copying behavior
for step in range(config.training_steps):
    train_state, metrics = update(train_state, train_data, optimiser)
    
    if step % 500 == 0:
        own, own_one, other = analyse_copy(eval_data, train_state, eval_rng)
```

### 3. Non-Linear Regression

```python
# Configure for sine waves
config.non_linear_reg_task = True
config.input_mlp = True
config.input_mlp_out_dim = 40
config.in_proj = True
config.emb_size = 40

# Use sine wave data creator
data_creator = vmap(create_reg_data_sin, ...)

# Visualize learned functions
preds, eval_data = test_sin(params_trained, rng, False)
sin_plot(preds, eval_data)
```

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:545-703](), [transformers_learn_icl_by_gd/normal_token_construct.ipynb:450-488](), [transformers_learn_icl_by_gd/non_linear_regression.ipynb:476-586]()

## JAX Implementation Details

The system leverages JAX's functional programming model for efficient training and analysis.

### Vectorization with vmap

Data creators are vectorized to generate batches:

```python
data_creator = vmap(create_reg_data_classic_token,
                    in_axes=(0, None, None, None, None, None),
                    out_axes=0)
```

This maps the single-task data generator across batches with different random seeds.

### JIT Compilation

Key functions are JIT-compiled for performance:

```python
@partial(jax.jit, static_argnums=(1,2,3,4))
def create_lin_reg_data(rng: jnp.ndarray, i_size, o_size, c_size, input_scale):
    ...
```

### Haiku Transform

The transformer model is wrapped with Haiku's transform:

```python
import haiku as hk

def forward(data, is_training):
    transformer = Transformer(...)
    return transformer(data, is_training)

forward_fn = hk.transform(forward)
```

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:43-57](), [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:160-164](), [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:1162-1174]()

## Dependencies and Requirements

The system requires the following packages:

| Package | Purpose |
|---------|---------|
| `jax` | Array computing and automatic differentiation |
| `jaxlib` | JAX backend (CPU/GPU/TPU) |
| `dm-haiku` | Neural network library for JAX |
| `optax` | Gradient processing and optimization |
| `ml_collections` | Configuration management |
| `matplotlib` | Visualization |
| `numpy` | Numerical computing |
| `PIL` | Image processing for plots |

Installation commands are included in notebook cells:
```python
!pip install --quiet --upgrade jax jaxlib
!pip install --quiet -U dm-haiku optax ml_collections
```

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:22-57]()

## Visualization Utilities

### Loss Plotting

The `display_learning()` function provides comprehensive loss visualization:

```python
display_learning(
    train=loss_trans_list,      # Transformer training loss
    test=losses_gd_list,         # GD baseline loss
    gt=losses_gd_trained_list,   # Optimized GD baseline (GD++)
    inter=losses_int_list,       # Interpolated model loss
    second_axis=True,            # Use dual y-axes for alignment metrics
    title1="Trained TF",
    title2="GD", 
    title3="GD++",
    title4="Interpolated"
)
```

Supports:
- Multiple seeds with confidence bands
- Dual y-axis plots (loss + alignment)
- Log scale
- Custom markers and colors

### Sine Wave Plotting

```python
sin_plot(
    preds=gd_predictions,        # GD predictions at each step
    eval_data=test_data,         # Test data points
    other_preds=tf_predictions,  # Transformer predictions
    title="GD",
    title_other="Tr. TF"
)
```

Visualizes progressive function learning with increasing opacity per iteration.

**Sources:** [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:193-418](), [transformers_learn_icl_by_gd/non_linear_regression.ipynb:385-447]()

## Expected Results Summary

Based on the research paper and notebook configurations:

### Single-Layer Recurrent Transformer (Concatenated Tokens)

- **Cosine similarity:** Approaches 1.0 (near-perfect gradient alignment)
- **Loss:** Matches GD baseline closely (< 0.05 difference)
- **OOD behavior:** Maintains alignment on input scales α ∈ [0.5, 2.0]
- **Interpolation:** Smooth interpolation possible between TF and GD weights

### Multi-Layer Transformer (Interleaved Tokens)

- **First layer:** Learns to copy neighboring tokens (`own_one >> own, other`)
- **Subsequent layers:** Perform gradient descent on copied representations
- **Cosine similarity:** Requires GD++ baseline for good alignment (> 0.9)
- **Requires softmax:** First layer typically needs `first_layer_sm = True`

### Non-Linear Regression (Sine Waves)

- **MLP+Attention:** Can fit sine waves with phase/amplitude variation
- **Alignment:** Partial alignment with iterated gradient descent on MLP
- **Visualization:** Shows progressive function refinement across layers/iterations

**Sources:** [transformers_learn_icl_by_gd/README.md:1-14](), [transformers_learn_icl_by_gd/constructed_token_setup.ipynb:715-758]()

---

