<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/autoresearch · extra page Evaluation Harness · fetched 2026-11-19 -->

# Evaluation Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prepare.py](prepare.py)

</details>



## Purpose and Scope

The evaluation harness is the fixed, immutable evaluation system that measures model performance using the `evaluate_bpb` function in [prepare.py:327-349](). This function calculates the **bits per byte (BPB)** metric, which is vocabulary-size-independent and enables fair comparison across experiments that modify model architecture, tokenizer vocabulary size, or any other aspect of `train.py`.

This page documents the evaluation harness implementation and metric calculation. For information about the BPB metric's mathematical properties and why lower is better, see [Validation Bits Per Byte (val_bpb)](#5.1). For the broader data pipeline that includes tokenizer training and dataloaders, see [prepare.py - Data and Evaluation](#3.2).

**Sources:** [prepare.py:1-374]()

---

## The evaluate_bpb Function

The evaluation harness is implemented as a single function that serves as the immutable performance metric for all experiments:

```python
@torch.no_grad()
def evaluate_bpb(model, tokenizer, batch_size):
```

**Location:** [prepare.py:327-349]()

**Parameters:**
- `model`: The GPT model instance to evaluate (defined in `train.py`).
- `tokenizer`: Tokenizer instance (used to create the validation dataloader).
- `batch_size`: Number of sequences to process in parallel.

**Returns:** `float` — bits per byte on the validation set (lower is better).

**Sources:** [prepare.py:327-349]()

---

## Evaluation Flow

The evaluation process follows a deterministic sequence to ensure results are comparable across all agent-generated iterations.

**Diagram: Evaluation Logic Flow**
```mermaid
graph TD
    Start["evaluate_bpb called"] --> LoadBytes["Load token_bytes tensor"]
    LoadBytes --> CreateLoader["Create validation dataloader<br/>make_dataloader(tokenizer, batch_size, MAX_SEQ_LEN, 'val')"]
    CreateLoader --> CalcSteps["Calculate steps = EVAL_TOKENS / (batch_size * MAX_SEQ_LEN)"]
    CalcSteps --> InitAccum["Initialize accumulators:<br/>total_nats = 0.0<br/>total_bytes = 0"]
    InitAccum --> LoopStart{"Loop for 'steps' iterations"}
    
    LoopStart -->|For each step| GetBatch["x, y, _ = next(val_loader)"]
    GetBatch --> Forward["loss_flat = model(x, y, reduction='none').view(-1)"]
    Forward --> Flatten["y_flat = y.view(-1)"]
    Flatten --> GetBytes["nbytes = token_bytes[y_flat]"]
    GetBytes --> Mask["mask = nbytes > 0<br/>(exclude special tokens)"]
    Mask --> Accumulate["total_nats += (loss_flat * mask).sum().item()<br/>total_bytes += nbytes.sum().item()"]
    Accumulate --> LoopStart
    
    LoopStart -->|After all steps| Convert["Convert nats/byte to bits/byte:<br/>total_nats / (math.log(2) * total_bytes)"]
    Convert --> Return["Return val_bpb"]
```

**Sources:** [prepare.py:327-349]()

---

## BPB Metric Calculation

### Why Bits Per Byte

The BPB metric measures model performance in a way that is **independent of vocabulary size**. This is critical because:

1. The agent can modify tokenizer vocabulary size in `train.py`.
2. Different architectures may benefit from different vocab sizes.
3. Standard metrics like perplexity or cross-entropy loss scale with vocabulary size.
4. BPB normalizes by the actual byte content being predicted, providing a "universal" compression metric.

### Calculation Formula

The BPB calculation follows these steps:

| Step | Operation | Units |
|------|-----------|-------|
| 1. Forward pass | `model(x, y, reduction='none')` | nats per token |
| 2. Lookup bytes | `token_bytes[y_flat]` | bytes per token |
| 3. Mask special tokens | `nbytes > 0` | boolean mask |
| 4. Sum nats | `(loss_flat * mask).sum()` | total nats |
| 5. Sum bytes | `nbytes.sum()` | total bytes |
| 6. Convert to bits/byte | `nats / (log(2) * bytes)` | bits per byte |

The conversion from nats (natural log units) to bits uses the factor `1 / math.log(2)` ≈ 1.4427.

**Sources:** [prepare.py:336-349]()

### Special Token Handling

Special tokens (defined in [prepare.py:50]() as `<|reserved_0|>` through `<|reserved_3|>`) are assigned zero bytes during the token byte mapping process [prepare.py:186-214](). The evaluation harness explicitly excludes these tokens from the denominator to avoid metric distortion:

```python
mask = nbytes > 0  # Exclude special tokens (byte length 0)
total_nats += (loss_flat * mask).sum().item()
total_bytes += nbytes.sum().item()
```

This ensures that BOS tokens and other non-content tokens do not artificially inflate or deflate the model's performance score.

**Sources:** [prepare.py:346-348](), [prepare.py:186-214]()

---

## Token Bytes Lookup

### The token_bytes.pt Tensor

The `token_bytes` tensor is a crucial component created during tokenizer training. It maps every `token_id` in the vocabulary to its length in bytes.

**Diagram: Token Bytes Generation and Consumption**
```mermaid
graph LR
    subgraph "Tokenizer Training (one-time)"
        Train["train_tokenizer()"] --> Build["Build token_bytes lookup<br/>[prepare.py:185-214]"]
        Build --> Iterate["For token_id in range(VOCAB_SIZE)"]
        Iterate --> Decode["Decode token to bytes"]
        Decode --> Check{"Is special token?"}
        Check -->|Yes| Zero["Append 0"]
        Check -->|No| Count["Append len(bytes)"]
        Zero --> Tensor["torch.tensor(token_bytes_list, dtype=torch.int32)"]
        Count --> Tensor
        Tensor --> Save["torch.save(tensor, 'token_bytes.pt')"]
    end
    
    subgraph "Evaluation (every experiment)"
        Load["get_token_bytes(device='cuda')"] --> ReadFile["torch.load('token_bytes.pt')"]
        ReadFile --> UseEval["evaluate_bpb uses for<br/>byte count lookup"]
    end
    
    Save -.->|Cached for reuse| Load
```

**Creation:** [prepare.py:185-214]()  
**Loading:** [prepare.py:237-240]()  
**Usage:** [prepare.py:336]()

### Lookup Mechanism

The lookup process is optimized for GPU execution:

```python
token_bytes = get_token_bytes(device="cuda")  # Load once
# ... in evaluation loop:
y_flat = y.view(-1)           # Shape: [batch_size * seq_len]
nbytes = token_bytes[y_flat]  # Vectorized lookup, same shape
```

This single indexing operation converts all target token IDs to their corresponding byte counts simultaneously without CPU intervention.

**Sources:** [prepare.py:237-240](), [prepare.py:344-346]()

---

## Fixed Evaluation Parameters

The evaluation harness uses constants from [prepare.py:30-32]() to ensure consistency across the entire project lifecycle:

| Parameter | Value | Source | Purpose |
|-----------|-------|--------|---------|
| `MAX_SEQ_LEN` | 2048 | [prepare.py:30]() | Sequence length for validation batches |
| `EVAL_TOKENS` | 20,971,520 | [prepare.py:32]() | Total tokens to evaluate (40 * 524288) |
| `VAL_SHARD` | 6542 | [prepare.py:43]() | Pinned validation shard index |

### Number of Evaluation Steps

The number of batches processed is deterministic and calculated as follows:

```python
steps = EVAL_TOKENS // (batch_size * MAX_SEQ_LEN)
```

This ensures every experiment evaluates on **exactly the same amount of data**, regardless of the `batch_size` chosen in `train.py`.

**Sources:** [prepare.py:338](), [prepare.py:32]()

---

## Immutability and Fair Comparison

### Why the Harness Must Not Be Modified

The evaluation harness is explicitly **immutable**. Agents and researchers are forbidden from modifying `prepare.py`. This design choice is fundamental to the autoresearch system's integrity.

**Diagram: System Boundary and Metric Flow**
```mermaid
graph TB
    subgraph "Immutable Zone (prepare.py)"
        Harness["evaluate_bpb function<br/>[prepare.py:327-349]"]
        TokenBytes["token_bytes.pt<br/>Fixed lookup table"]
        Constants["MAX_SEQ_LEN, EVAL_TOKENS<br/>[prepare.py:30-32]"]
        ValData["Validation shard 6542<br/>Fixed data split"]
    end
    
    subgraph "Mutable Zone (train.py)"
        Model["GPT model architecture"]
        Optimizer["MuonAdamW optimizer"]
        Hyperparams["Batch size, learning rate, etc."]
    end
    
    subgraph "Agent Decision"
        Compare["Compare val_bpb to baseline"]
        Decision{"val_bpb improved?"}
        Keep["status=keep"]
        Discard["status=discard"]
    end
    
    Model -.->|"Passed as argument"| Harness
    Hyperparams -.->|"Batch size param"| Harness
    Harness -->|"Returns float"| Compare
    TokenBytes -->|"Used by"| Harness
    Constants -->|"Constrains"| Harness
    ValData -->|"Data source"| Harness
    
    Compare --> Decision
    Decision -->|Yes| Keep
    Decision -->|No| Discard
```

**Sources:** [prepare.py:324-325]()

### Fair Comparison Guarantees

By keeping the evaluation harness immutable, the system guarantees:

1. **Same metric definition** — All experiments use identical BPB calculation.
2. **Same data split** — All experiments evaluate on shard 6542.
3. **Same token count** — All experiments process exactly `EVAL_TOKENS`.
4. **Same sequence length** — All experiments use `MAX_SEQ_LEN` for validation.
5. **Vocab-size independence** — Architectural changes to vocabulary are fairly compared against the baseline.

**Sources:** [prepare.py:324-325]()

---

## Implementation Deep Dive

### Complete Code Walkthrough

The evaluation logic is structured to minimize GPU-CPU synchronization overhead:

1. **Setup Phase**: The `@torch.no_grad()` decorator disables gradient tracking [prepare.py:327](). The `token_bytes` tensor is loaded to the target device [prepare.py:336]().
2. **Accumulation Loop**: For each step, it fetches a batch from `make_dataloader` [prepare.py:341]().
3. **Forward Pass**: The model must support `reduction='none'` to return per-token losses [prepare.py:343]().
4. **Byte Lookup**: Target tokens `y` are flattened and used to index into the `token_bytes` tensor [prepare.py:344-345]().
5. **Masking**: A boolean mask `nbytes > 0` is created to exclude special tokens [prepare.py:346]().
6. **Reduction**: Losses and bytes are summed and moved to the CPU via `.item()` only at the end of each batch [prepare.py:347-348]().
7. **Final Calculation**: The ratio is converted from nats to bits using `math.log(2)` [prepare.py:349]().

**Sources:** [prepare.py:327-349]()

---

