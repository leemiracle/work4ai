<!-- source: DeepWiki mcp.deepwiki.com · repo imbue-bit/AlphaGPT · page 4 Model Core: AlphaGPT Training System · fetched 2026-11-12 -->

# Model Core: AlphaGPT Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CATREADME.md](CATREADME.md)
- [model_core/alphagpt.py](model_core/alphagpt.py)
- [model_core/engine.py](model_core/engine.py)
- [times.py](times.py)

</details>



## Purpose and Scope

The `model_core/` package implements an automated strategy discovery system that uses reinforcement learning to generate profitable trading formulas for cryptocurrency markets. This page provides an overview of the training pipeline architecture, formula representation, and optimization approach.

The system does not directly predict prices or generate trading signals. Instead, it **generates symbolic formulas** (represented as token sequences), executes them through a stack-based virtual machine (`StackVM`), and optimizes the formula generator using backtest rewards as the training signal. The output is a serialized formula stored in `best_meme_strategy.json`, which is consumed by the production execution layer (see [Production Execution System](#6)).

For detailed documentation of individual components, see:
- [AlphaGPT Model Architecture](#4.1) - Transformer model, attention mechanisms, LoRD regularization
- [Feature Engineering and Market Indicators](#4.2) - Raw data transformation to normalized features
- [Training Engine and Reinforcement Learning](#4.3) - Training loop orchestration, policy gradients
- [Formula Generation and StackVM Execution](#4.4) - Polish notation grammar, virtual machine interpreter
- [Backtesting and Performance Evaluation](#4.5) - Sortino ratio computation, turnover penalties

**Sources**: [model_core/alphagpt.py:1-271](), [model_core/engine.py:1-157](), [CATREADME.md:1-67]()

---

## System Overview

The AlphaGPT training system solves a **program synthesis** problem: discover executable mathematical formulas that combine technical indicators to produce profitable trading signals. The approach is inspired by genetic programming but uses neural networks and reinforcement learning instead of evolutionary algorithms.

### Key Design Decisions

| Aspect | Choice | Rationale |
|--------|--------|-----------|
| **Formula Representation** | Token sequences in Polish notation | Enables auto-regressive generation, guarantees syntactic validity with action masking |
| **Execution Engine** | Stack-based virtual machine (`StackVM`) | Efficient interpretation, safe evaluation with error handling |
| **Optimization Method** | Policy gradient reinforcement learning | Directly optimizes for non-differentiable metrics (Sortino ratio, turnover) |
| **Model Architecture** | Transformer with `LoopedTransformer` layers | Captures dependencies between formula tokens, recurrent refinement |
| **Regularization** | Newton-Schulz Low-Rank Decay (LoRD) | Prevents rank collapse in attention matrices, improves generalization |
| **Evaluation Metric** | Sortino ratio with turnover penalty | Penalizes downside volatility and excessive trading |

**Sources**: [CATREADME.md:20-24](), [model_core/engine.py:12-48]()

---

## Core Architecture

The following diagram shows the main components and their relationships:

```mermaid
graph TB
    subgraph Input["Data Input Layer"]
        CD["CryptoDataLoader<br/>(data_loader.py)"]
        RAW["Raw OHLCV Data<br/>from PostgreSQL"]
        FE["FeatureEngineer<br/>(factors.py)"]
    end
    
    subgraph Model["Model Core"]
        AG["AlphaGPT<br/>(alphagpt.py)<br/>Transformer Model"]
        EMBED["Token + Position<br/>Embeddings"]
        LT["LoopedTransformer<br/>2 layers × 3 loops"]
        MTP["MTPHead<br/>Multi-task routing"]
        CRITIC["Critic Head<br/>Value estimation"]
    end
    
    subgraph Execution["Formula Execution"]
        VM["StackVM<br/>(vm.py)<br/>Polish notation interpreter"]
        OPS["OPS_CONFIG<br/>(ops.py)<br/>Operators: ADD, MUL, DIV, etc."]
    end
    
    subgraph Eval["Evaluation"]
        BT["MemeBacktest<br/>(backtest.py)<br/>Sortino ratio calculator"]
        REWARD["Reward Signal"]
    end
    
    subgraph Opt["Optimization"]
        ADAMW["AdamW Optimizer<br/>Standard gradients"]
        LORD["NewtonSchulzLowRankDecay<br/>Low-rank regularization"]
        MONITOR["StableRankMonitor<br/>Rank tracking"]
    end
    
    subgraph Output["Output Artifacts"]
        JSON["best_meme_strategy.json<br/>Optimized formula tokens"]
        HIST["training_history.json<br/>Metrics log"]
    end
    
    RAW --> CD
    CD --> FE
    FE --> VM
    
    AG --> EMBED
    EMBED --> LT
    LT --> MTP
    LT --> CRITIC
    
    MTP -->|"Formula tokens"| VM
    VM --> OPS
    OPS -->|"Factor values"| BT
    BT --> REWARD
    
    REWARD --> ADAMW
    ADAMW --> AG
    LORD --> LT
    LT --> MONITOR
    
    MTP -.->|"Best formula"| JSON
    MONITOR -.->|"Metrics"| HIST
```

**Diagram: AlphaGPT Training System Architecture**

The system operates in a generate-evaluate-optimize loop:
1. `AlphaGPT` generates formula token sequences auto-regressively
2. `StackVM` executes formulas on historical market data to produce factor values
3. `MemeBacktest` evaluates factor profitability using Sortino ratio
4. Policy gradient optimization updates `AlphaGPT` weights based on backtest rewards
5. `NewtonSchulzLowRankDecay` regularizes attention matrices to prevent overfitting

**Sources**: [model_core/engine.py:12-57](), [model_core/alphagpt.py:221-271]()

---

## Training Pipeline Flow

```mermaid
sequenceDiagram
    participant ENG as AlphaEngine
    participant MODEL as AlphaGPT
    participant VM as StackVM
    participant BT as MemeBacktest
    participant OPT as Optimizers
    
    Note over ENG: Training Step
    
    ENG->>MODEL: Generate batch of formulas<br/>(BATCH_SIZE sequences)
    
    loop For each token position (MAX_FORMULA_LEN)
        MODEL->>MODEL: Forward pass: token_emb + pos_emb
        MODEL->>MODEL: LoopedTransformer(3 loops)
        MODEL->>MODEL: MTPHead outputs logits
        MODEL->>ENG: Return logits, value, task_probs
        ENG->>ENG: Sample action from Categorical(logits)
        ENG->>ENG: Store log_prob(action)
        ENG->>ENG: Append action to sequence
    end
    
    Note over ENG: Evaluation Phase
    
    loop For each formula in batch
        ENG->>VM: execute(formula, feat_tensor)
        VM->>VM: Parse Polish notation
        VM->>VM: Execute operators via OPS_CONFIG
        VM->>ENG: Return factor values or None
        
        alt Valid formula
            ENG->>BT: evaluate(factor, raw_data, target_ret)
            BT->>BT: Compute signal = tanh(factor)
            BT->>BT: Compute positions = sign(signal)
            BT->>BT: Compute turnover penalties
            BT->>BT: Calculate Sortino ratio
            BT->>ENG: Return (score, return_value)
        else Invalid formula
            ENG->>ENG: Assign penalty reward = -5.0
        end
    end
    
    Note over ENG: Optimization Phase
    
    ENG->>ENG: Normalize rewards: adv = (R - mean) / std
    ENG->>ENG: Compute policy gradient loss
    ENG->>OPT: Backpropagate loss
    OPT->>MODEL: AdamW optimizer step
    OPT->>MODEL: NewtonSchulzLowRankDecay step
    
    alt New best score
        ENG->>ENG: Update best_score, best_formula
        ENG->>ENG: Save to best_meme_strategy.json
    end
```

**Diagram: Training Pipeline Sequence**

**Sources**: [model_core/engine.py:59-153](), [model_core/alphagpt.py:252-271]()

---

## Key Components Summary

The table below summarizes the main components and their detailed documentation pages:

| Component | File | Primary Responsibility | Details |
|-----------|------|------------------------|---------|
| **AlphaGPT** | `alphagpt.py` | Transformer model that generates formula token sequences | [Model Architecture](#4.1) |
| **FeatureEngineer** | `factors.py` | Transforms raw OHLCV data into normalized technical indicators | [Feature Engineering](#4.2) |
| **AlphaEngine** | `engine.py` | Orchestrates training loop, manages data/model/optimization | [Training Engine](#4.3) |
| **StackVM** | `vm.py` | Executes formula token sequences to compute factor values | [Formula Generation](#4.4) |
| **MemeBacktest** | `backtest.py` | Evaluates factor profitability using Sortino ratio | [Backtesting](#4.5) |
| **NewtonSchulzLowRankDecay** | `alphagpt.py:8-68` | Applies low-rank regularization to attention parameters | [Model Architecture](#4.1) |
| **LoopedTransformer** | `alphagpt.py:167-218` | Recurrent transformer layer with 3 internal loops | [Model Architecture](#4.1) |
| **MTPHead** | `alphagpt.py:138-164` | Multi-task pooling head for formula token prediction | [Model Architecture](#4.1) |

**Sources**: [model_core/alphagpt.py:1-271](), [model_core/engine.py:1-157]()

---

## Formula Grammar and Vocabulary

Formulas are represented as **token sequences in Polish notation** (prefix notation). Each token is either a **feature** (leaf node) or an **operator** (internal node).

### Vocabulary Structure

```mermaid
graph LR
    VOCAB["Vocabulary<br/>(vocab_size tokens)"]
    
    VOCAB --> FEAT["Features<br/>Indices: 0 to N_FEAT-1"]
    VOCAB --> OPS["Operators<br/>Indices: N_FEAT to vocab_size-1"]
    
    FEAT --> F1["RET<br/>Log return"]
    FEAT --> F2["VOL<br/>Volatility"]
    FEAT --> F3["V_CHG<br/>Volume change"]
    FEAT --> F4["PV<br/>Price-volume"]
    FEAT --> F5["TREND<br/>Trend strength"]
    
    OPS --> OP1["ADD<br/>Arity: 2"]
    OPS --> OP2["MUL<br/>Arity: 2"]
    OPS --> OP3["DIV<br/>Arity: 2"]
    OPS --> OP4["NEG<br/>Arity: 1"]
    OPS --> OP5["ABS<br/>Arity: 1"]
```

**Diagram: Formula Vocabulary Structure**

### Example Formula Execution

A formula like `[MUL, RET, ADD, VOL, TREND]` is executed by `StackVM` as:

```
Stack-based execution (reading left-to-right):
1. MUL (arity=2) - expects 2 operands
2. RET - push feature tensor
3. ADD (arity=2) - expects 2 operands
4. VOL - push feature tensor
5. TREND - push feature tensor
   
Evaluation (right-to-left consumption):
1. Stack: [MUL, RET, ADD, VOL, TREND]
2. Process TREND: push feat[TREND] -> Stack: [MUL, RET, ADD, VOL, feat[TREND]]
3. Process VOL: push feat[VOL] -> Stack: [MUL, RET, ADD, feat[VOL], feat[TREND]]
4. Process ADD: pop 2, compute feat[VOL] + feat[TREND] -> Stack: [MUL, RET, result1]
5. Process RET: push feat[RET] -> Stack: [MUL, feat[RET], result1]
6. Process MUL: pop 2, compute feat[RET] * result1 -> Stack: [final_result]

Result: RET * (VOL + TREND)
```

**Sources**: [model_core/alphagpt.py:225-230](), [CATREADME.md:46-59](), [times.py:60-79]()

---

## Configuration and Hyperparameters

The training system is configured through `ModelConfig` class:

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `DEVICE` | `cuda` or `cpu` | Hardware acceleration |
| `BATCH_SIZE` | Configurable | Number of formulas per training step |
| `TRAIN_STEPS` | Configurable | Total training iterations |
| `MAX_FORMULA_LEN` | Configurable | Maximum tokens per formula |
| `d_model` | 64 | Transformer embedding dimension |
| `nhead` | 4 | Number of attention heads |
| `num_layers` | 2 | Number of transformer layers |
| `num_loops` | 3 | Internal recurrent iterations per layer |

### LoRD Regularization Parameters

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `use_lord_regularization` | `True` | Enable low-rank decay |
| `lord_decay_rate` | `1e-3` | Regularization strength |
| `lord_num_iterations` | 5 | Newton-Schulz iterations |
| `target_keywords` | `["q_proj", "k_proj", "attention", "qk_norm"]` | Parameters to regularize |

**Sources**: [model_core/engine.py:13-46](), [model_core/alphagpt.py:22-37]()

---

## Data Flow Example

The following diagram illustrates concrete data transformations through the pipeline:

```mermaid
graph TB
    subgraph Input["Input: Historical Market Data"]
        OHLCV["OHLCV Tensors<br/>Shape: [N_tokens, T_timesteps]<br/>close, volume, liquidity, fdv"]
    end
    
    subgraph Features["Feature Engineering"]
        FE["FeatureEngineer.engineer()<br/>Returns: [N_features, N_tokens, T_timesteps]"]
        NORM["Robust Normalization<br/>(x - median) / MAD<br/>Clipped to [-5, 5]"]
    end
    
    subgraph Generation["Formula Generation"]
        EMB["token_emb + pos_emb<br/>Shape: [Batch, SeqLen, d_model=64]"]
        TRANS["LoopedTransformer<br/>Shape: [Batch, SeqLen, 64]"]
        HEAD["MTPHead<br/>Shape: [Batch, vocab_size]"]
        SAMPLE["Categorical.sample()<br/>Shape: [Batch]"]
    end
    
    subgraph Execution["Formula Execution"]
        TOKENS["Token sequence<br/>[3, 0, 5, 1, 2]<br/>(MUL, RET, DIV, VOL, V_CHG)"]
        STACK["StackVM interpreter<br/>Polish notation parser"]
        RESULT["Factor values<br/>Shape: [N_tokens, T_timesteps]"]
    end
    
    subgraph Backtest["Backtesting"]
        SIG["signal = tanh(factor)"]
        POS["positions = sign(signal)"]
        PNL["PnL = pos * returns - turnover * cost"]
        SORTINO["Sortino = mean(PnL) / std(downside_PnL)"]
    end
    
    OHLCV --> FE
    FE --> NORM
    NORM -->|"feat_tensor"| STACK
    
    EMB --> TRANS
    TRANS --> HEAD
    HEAD --> SAMPLE
    SAMPLE --> TOKENS
    
    TOKENS --> STACK
    STACK --> RESULT
    RESULT --> SIG
    SIG --> POS
    POS --> PNL
    PNL --> SORTINO
    SORTINO -.->|"Reward signal"| TRANS
```

**Diagram: End-to-End Data Flow with Tensor Shapes**

**Sources**: [model_core/engine.py:66-106](), [model_core/alphagpt.py:252-271](), [times.py:156-185]()

---

## Output Artifacts

The training process produces two JSON artifacts:

### best_meme_strategy.json

Stores the best-performing formula discovered during training:

```json
[3, 0, 5, 1, 2]
```

This array represents token indices that map to the vocabulary. For example:
- `3` → `MUL` operator
- `0` → `RET` feature
- `5` → `DIV` operator
- `1` → `VOL` feature
- `2` → `V_CHG` feature

**File Generation**: [model_core/engine.py:142-143]()

### training_history.json

Logs training metrics for analysis and debugging:

```json
{
  "step": [0, 1, 2, ...],
  "avg_reward": [0.12, 0.45, 0.67, ...],
  "best_score": [0.12, 0.45, 0.67, ...],
  "stable_rank": [32.4, 28.1, 25.6, ...]
}
```

- `step`: Training iteration index
- `avg_reward`: Average backtest score across batch
- `best_score`: Best score seen so far (cumulative maximum)
- `stable_rank`: Effective rank of attention matrices (monitored every 100 steps)

**File Generation**: [model_core/engine.py:145-148]()

**Sources**: [model_core/engine.py:142-148](), [model_core/engine.py:52-57]()

---

## Training Loop Pseudocode

The core training loop in `AlphaEngine.train()` can be summarized as:

```
FOR step in range(TRAIN_STEPS):
    # 1. Generate formulas
    batch_sequences = []
    batch_log_probs = []
    
    FOR position in range(MAX_FORMULA_LEN):
        logits, value, task_probs = model.forward(current_input)
        action = Categorical(logits).sample()
        batch_sequences.append(action)
        batch_log_probs.append(log_prob(action))
        current_input = concatenate(current_input, action)
    
    # 2. Evaluate formulas
    batch_rewards = []
    FOR formula in batch_sequences:
        factor_values = StackVM.execute(formula, feature_tensor)
        IF factor_values is None OR std(factor_values) < 1e-4:
            reward = -5.0  # Penalty for invalid/constant formulas
        ELSE:
            score, return = MemeBacktest.evaluate(factor_values, ...)
            reward = score
            IF score > best_score:
                best_score = score
                best_formula = formula
                save(best_formula, "best_meme_strategy.json")
        batch_rewards.append(reward)
    
    # 3. Optimize model
    advantages = normalize(batch_rewards)
    loss = -mean(sum(log_probs) * advantages)
    AdamW.step(loss)
    NewtonSchulzLowRankDecay.step()
    
    # 4. Monitor
    IF step % 100 == 0:
        stable_rank = StableRankMonitor.compute()
        log_metrics(step, avg_reward, best_score, stable_rank)
```

**Sources**: [model_core/engine.py:59-153]()

---

## Relationship to Experimental Components

The `model_core/` training system is validated by two experimental modules:

1. **times.py** - Chinese Stock Market Proof of Concept
   - Implements a simplified version of the AlphaGPT training loop
   - Uses Tushare API for CSI 300 index data
   - Validates that the formula generation + StackVM + backtest approach works on traditional markets
   - See [Chinese Stock Market Proof of Concept](#5.1) for details

2. **lord/experiment.py** - LoRD Regularization Research
   - Studies grokking phenomena using modular addition tasks
   - Compares `NewtonSchulzLowRankDecay` vs L2 regularization
   - Provides theoretical justification for low-rank regularization in attention mechanisms
   - See [LoRD Regularization Research](#5.2) for details

**Sources**: [times.py:1-469](), [CATREADME.md:10-11]()

---

## Next Steps

For detailed documentation of individual components:

- **[AlphaGPT Model Architecture](#4.1)** - Transformer layers, attention mechanisms, MTPHead, QKNorm, SwiGLU, LoRD regularizer
- **[Feature Engineering and Market Indicators](#4.2)** - `FeatureEngineer`, `AdvancedFactorEngineer`, `MemeIndicators`, robust normalization
- **[Training Engine and Reinforcement Learning](#4.3)** - `AlphaEngine` class, policy gradient implementation, dual-optimizer architecture
- **[Formula Generation and StackVM Execution](#4.4)** - Polish notation grammar, action masking, `StackVM` interpreter, `OPS_CONFIG`
- **[Backtesting and Performance Evaluation](#4.5)** - `MemeBacktest` class, Sortino ratio, turnover penalties, position sizing

For production usage of trained formulas:

- **[Production Execution System](#6)** - How `best_meme_strategy.json` is consumed for live trading

**Sources**: [CATREADME.md:1-67](), [model_core/alphagpt.py:1-271](), [model_core/engine.py:1-157]()

---

