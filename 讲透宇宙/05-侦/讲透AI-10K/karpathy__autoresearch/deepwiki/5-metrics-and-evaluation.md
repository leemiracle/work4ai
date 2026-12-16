<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/autoresearch · page 5 Metrics and Evaluation · fetched 2026-11-19 -->

# Metrics and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prepare.py](prepare.py)
- [program.md](program.md)

</details>



This page documents the evaluation strategy used in autoresearch, focusing on the `val_bpb` (validation bits per byte) metric and how the system's constraints enable fair comparison across diverse experiments. The evaluation harness is implemented in `prepare.py` and is immutable—the agent cannot modify it—ensuring that all performance improvements reflect genuine model advances rather than evaluation inconsistencies.

For detailed information about:
- The mathematical definition and calculation of `val_bpb`, see [Validation Bits Per Byte (val_bpb)](#5.1)
- Hard and soft constraints enforced during evaluation, see [System Constraints](#5.2)
- The design philosophy behind evaluation consistency, see [Fair Comparison Philosophy](#5.3)

---

## Evaluation Strategy

The autoresearch system uses a **fixed evaluation protocol** to ensure meaningful comparisons between experiments. All evaluations are performed by the `evaluate_bpb` function in [prepare.py:327-349](), which is immutable and imported by `train.py`. This separation guarantees that architectural changes, hyperparameter adjustments, and optimizer modifications are measured on identical ground truth.

**Core evaluation principles:**

1. **Single metric**: `val_bpb` (bits per byte) is the sole optimization target [program.md:33-33]().
2. **Fixed budget**: Every experiment trains for exactly 5 minutes (300 seconds) [prepare.py:31-31]().
3. **Consistent data**: Validation always uses the pinned last shard `shard_06542.parquet` [prepare.py:43-44]().
4. **Fixed tokens**: Evaluation processes exactly `EVAL_TOKENS` (approx 20.9M) tokens [prepare.py:32-32]().
5. **Immutable harness**: The `evaluate_bpb` function must not be modified by the agent [program.md:31-31]().

Sources: [prepare.py:31-44](), [prepare.py:327-349](), [program.md:31-33]()

---

## The val_bpb Metric

**Definition**: Validation bits per byte (val_bpb) measures how many bits are needed to encode each byte of text under the model's predicted distribution. Lower values indicate better compression and thus better language modeling.

**Key properties:**

| Property | Value | Significance |
|----------|-------|--------------|
| **Vocabulary independence** | Yes | Model can change `VOCAB_SIZE` freely |
| **Unit** | bits/byte | Directly interpretable information theory metric |
| **Direction** | Lower is better | Target is to minimize `val_bpb` |
| **Special tokens** | Excluded | Tokens with 0 byte length (like `<|reserved_0|>`) don't count |

The metric is calculated by:
1. Computing per-token cross-entropy loss (in nats).
2. Mapping each token to its UTF-8 byte length via a `token_bytes` lookup tensor [prepare.py:185-200]().
3. Summing total nats and total bytes (excluding special tokens where `nbytes == 0`).
4. Converting to bits per byte: `total_nats / (math.log(2) * total_bytes)` [prepare.py:348-348]().

Sources: [prepare.py:185-200](), [prepare.py:327-349](), [program.md:33-33]()

---

## Evaluation Process Flow

```mermaid
graph TB
    subgraph "Training Phase (5 minutes)"
        Train["train.py Training Loop"]
        TIME_BUDGET["TIME_BUDGET=300s (prepare.py)"]
        Train -->|"Constrained by"| TIME_BUDGET
    end
    
    subgraph "Evaluation Phase"
        EvalCall["evaluate_bpb(model, tokenizer, batch_size)"]
        LoadTokenBytes["get_token_bytes() Maps token_id → UTF-8 byte count"]
        CreateValLoader["make_dataloader(split='val') Uses shard_06542.parquet"]
        FixedSeqLen["MAX_SEQ_LEN=2048 Fixed context length"]
        FixedEvalTokens["EVAL_TOKENS=20.9M Fixed evaluation budget"]
        
        EvalCall --> LoadTokenBytes
        EvalCall --> CreateValLoader
        CreateValLoader --> FixedSeqLen
        CreateValLoader --> FixedEvalTokens
    end
    
    subgraph "Calculation Loop"
        CalcSteps["steps = EVAL_TOKENS ÷ (batch_size × MAX_SEQ_LEN)"]
        ForwardPass["model(x, y) Get per-token losses (nats)"]
        MapBytes["nbytes = token_bytes[y] Get byte count per token"]
        MaskSpecial["mask = nbytes > 0 Exclude special tokens"]
        Accumulate["total_nats += (loss × mask).sum() total_bytes += nbytes.sum()"]
        
        CalcSteps --> ForwardPass
        ForwardPass --> MapBytes
        MapBytes --> MaskSpecial
        MaskSpecial --> Accumulate
        Accumulate -->|"Repeat steps times"| ForwardPass
    end
    
    subgraph "Final Result"
        Convert["val_bpb = total_nats ÷ (log(2) × total_bytes)"]
        LogResult["Print to stdout val_bpb: 0.9950"]
        AgentParse["Agent parses run.log via grep"]
    end
    
    Train --> EvalCall
    CreateValLoader --> CalcSteps
    LoadTokenBytes --> MapBytes
    Accumulate --> Convert
    Convert --> LogResult
    LogResult --> AgentParse
```

**Process description:**

1. After the 5-minute training budget expires, `train.py` calls `evaluate_bpb(model, tokenizer, batch_size)` [prepare.py:327-327]().
2. The function uses `get_token_bytes()` to retrieve a tensor mapping each token ID to its UTF-8 byte length [prepare.py:237-240]().
3. A validation dataloader is created using `split="val"`, which exclusively reads the pinned `VAL_SHARD` [prepare.py:246-247]().
4. The number of evaluation steps is calculated based on `EVAL_TOKENS` [prepare.py:338-338]().
5. For each step, the model computes per-token losses.
6. Each token is mapped to its byte count, and special tokens (0 bytes) are masked out [prepare.py:344-345]().
7. Losses and byte counts are accumulated across all steps.
8. The final metric is computed as bits per byte [prepare.py:348-348]().

Sources: [prepare.py:237-247](), [prepare.py:327-349](), [program.md:58-62]()

---

## Vocabulary-Size Independence

The `val_bpb` metric's most critical property is **vocabulary-size independence**, which allows the agent to experiment with different tokenizer configurations (e.g., changing `VOCAB_SIZE` in `prepare.py` or architecture in `train.py`) while maintaining comparable results.

```mermaid
graph LR
    subgraph "Traditional Loss"
        TradLoss["Cross-entropy per token loss = -log P(token)"]
        VocabSize1["Vocab=8192 Higher probability per token"]
        VocabSize2["Vocab=16384 Lower probability per token"]
        
        TradLoss --> VocabSize1
        TradLoss --> VocabSize2
        VocabSize1 -.->|"Not comparable"| VocabSize2
    end
    
    subgraph "BPB Metric"
        BPB["Bits per byte loss × token_bytes[token_id]"]
        Bytes1["Vocab=8192 More tokens needed Fewer bytes per token"]
        Bytes2["Vocab=16384 Fewer tokens needed More bytes per token"]
        Normalized["Normalizes to bytes Directly comparable"]
        
        BPB --> Bytes1
        BPB --> Bytes2
        Bytes1 --> Normalized
        Bytes2 --> Normalized
    end
    
    TradLoss -.->|"Problem"| BPB
```

**Example comparison:**
Even if the per-token loss is higher with a larger vocabulary (because the probability mass is spread thinner), the `val_bpb` remains stable because the denominator (total bytes) is fixed by the text itself, not the number of tokens the model chose to use to represent it [prepare.py:348-348]().

Sources: [prepare.py:327-349](), [prepare.py:185-200]()

---

## Evaluation Consistency Guarantees

The system enforces multiple constraints to ensure every experiment is evaluated identically:

```mermaid
graph TB
    subgraph "Immutable Components (prepare.py)"
        EvalFunc["evaluate_bpb()"]
        TokenBytes["token_bytes.pt Lookup table"]
        ValShard["shard_06542.parquet Reserved data"]
        Constants["MAX_SEQ_LEN=2048 EVAL_TOKENS=20.9M"]
    end
    
    subgraph "Variable Components (train.py)"
        Model["Model Architecture"]
        BatchSize["Batch Size"]
        Optimizer["Optimizer Logic"]
    end
    
    subgraph "Fixed Evaluation"
        SameData["Same validation data"]
        SameTokens["Same number of tokens evaluated"]
        SameSeqLen["Same sequence length"]
        SameByteLookup["Same token-to-byte mapping"]
        SameMetric["Same metric calculation"]
    end
    
    EvalFunc --> SameMetric
    TokenBytes --> SameByteLookup
    ValShard --> SameData
    Constants --> SameTokens
    Constants --> SameSeqLen
    
    Model -.->|"Cannot modify"| EvalFunc
    BatchSize -.->|"Cannot modify"| TokenBytes
    
    SameData --> Result["Comparable val_bpb"]
    SameTokens --> Result
    SameSeqLen --> Result
    SameByteLookup --> Result
    SameMetric --> Result
```

**Constraint enforcement:**

1. **Data split**: Validation always uses `shard_06542.parquet`, reserved during preparation [prepare.py:43-44]().
2. **Sequence length**: Evaluation uses `MAX_SEQ_LEN=2048` regardless of training configuration [prepare.py:30-30]().
3. **Token budget**: Evaluation processes exactly `EVAL_TOKENS` tokens, independent of batch size [prepare.py:32-32]().
4. **Byte mapping**: The `token_bytes` tensor is computed once during tokenizer training [prepare.py:185-185]().
5. **Function immutability**: The agent cannot modify `prepare.py`, so evaluation logic is fixed [program.md:29-29]().

Sources: [prepare.py:30-44](), [prepare.py:185-200](), [prepare.py:327-349](), [program.md:29-31]()

---

## Code Entity Reference

The following code entities implement the evaluation system:

| Entity | Location | Role |
|--------|----------|------|
| `evaluate_bpb()` | [prepare.py:327-349]() | Main evaluation function (immutable) |
| `get_token_bytes()` | [prepare.py:237-240]() | Loads token→byte lookup tensor |
| `token_bytes.pt` | `TOKENIZER_DIR` | Pre-computed UTF-8 byte counts per token [prepare.py:144-144]() |
| `make_dataloader()` | [prepare.py:260-321]() | Creates validation data iterator |
| `EVAL_TOKENS` | [prepare.py:32-32]() | Fixed token budget (approx 20.9M tokens) |
| `MAX_SEQ_LEN` | [prepare.py:30-30]() | Fixed sequence length (2048 tokens) |
| `TIME_BUDGET` | [prepare.py:31-31]() | Fixed training duration (300 seconds) |
| `VAL_SHARD` | [prepare.py:43-43]() | Reserved validation shard index (6542) |

**Evaluation workflow in `train.py`:**
The training script is expected to call `evaluate_bpb` at the end of its loop and print the result. The agent then uses `grep "^val_bpb:" run.log` to extract this value [program.md:61-61]().

Sources: [prepare.py:30-44](), [prepare.py:144-144](), [prepare.py:327-349](), [program.md:61-61]()

---

## Metrics vs. Constraints

The system distinguishes between the **metric** (what we measure) and **constraints** (what we fix):

- **Objective**: Minimize `val_bpb` [program.md:33-33]().
- **Hard Constraints**: `TIME_BUDGET` (5 mins), `MAX_SEQ_LEN`, `EVAL_TOKENS`, and the immutable `evaluate_bpb` function [program.md:23-31]().
- **Soft Constraints**: `peak_vram_mb` (VRAM should not blow up dramatically) [program.md:35-35]() and the **Simplicity Criterion** (simpler code is preferred all else being equal) [program.md:37-37]().

**Key insight**: The agent can modify anything in `train.py` (architecture, optimizer, LR), but all experiments are evaluated identically. This design ensures that improvements in `val_bpb` reflect genuine advances rather than evaluation artifacts.

Sources: [prepare.py:30-32](), [program.md:23-37]()

---

## Integration with Results Tracking

After evaluation completes, the agent extracts `val_bpb` and `peak_vram_mb` from `run.log` and logs it to `results.tsv` [program.md:100-102]().

The **decision logic** is as follows:
- If `val_bpb` **improved** (lower): `status=keep`, the git commit is preserved and the branch advances [program.md:103-103]().
- If `val_bpb` is **equal or worse**: `status=discard`, the agent performs `git reset` to the previous state [program.md:104-104]().
- If training **crashed**: `status=crash`, the agent attempts a fix or moves on [program.md:110-110]().

For details on results tracking and visualization, see [Results and Analysis](#6).

Sources: [program.md:100-110]()

---

