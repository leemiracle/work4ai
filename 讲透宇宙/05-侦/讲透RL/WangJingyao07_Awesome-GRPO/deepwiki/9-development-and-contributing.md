<!-- source: DeepWiki mcp.deepwiki.com · repo WangJingyao07/Awesome-GRPO · page 9 Development and Contributing · fetched 2026-12-07 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE/.gitignore](CODE/.gitignore)
- [CODE/configs/__pycache__/config_grpo.cpython-310.pyc](CODE/configs/__pycache__/config_grpo.cpython-310.pyc)
- [CODE/train.py](CODE/train.py)
- [Papers and Summary/README.md](Papers and Summary/README.md)
- [README.md](README.md)

</details>



This document guides developers on how to contribute to the Awesome-GRPO repository, including adding new algorithm variants, understanding code structure conventions, and submitting contributions. The repository uses a modular plugin architecture that allows seamless addition of new GRPO variants without modifying core training infrastructure.

For information on training models and configuring experiments, see [Usage Guide](#6). For details on existing algorithm implementations, see [Algorithm Variants](#4).

---

## Purpose and Architecture Overview

The Awesome-GRPO codebase is designed around a **plugin-style architecture** where algorithm variants and their configurations are self-contained modules. Adding a new variant requires creating only two files without modifying the core training loop or existing algorithms.

### Key Design Principles

| Principle | Implementation | Benefit |
|-----------|----------------|---------|
| **Decoupling** | Algorithm logic separated from training infrastructure | Add variants without touching `train.py` |
| **Standardization** | All algorithms implement the same interface | Consistent API across variants |
| **Dynamic Loading** | `importlib` imports modules at runtime | Switch algorithms via `--algo` flag |
| **Configuration Isolation** | Each variant has its own config file | Independent hyperparameter tuning |

**Sources:** [CODE/train.py:40-58](), [README.md:88-112]()

---

## Repository Structure for Developers

```
CODE/
├── algorithms/           # Algorithm implementations
│   ├── grpo.py          # Base GRPO algorithm
│   ├── dapo.py          # DAPO variant
│   ├── drgrpo.py        # Dr.GRPO variant
│   ├── 2grpo.py         # 2-GRPO variant
│   ├── gtpo.py          # GTPO variant
│   ├── gspo.py          # GSPO variant
│   ├── gmpo.py          # GMPO variant
│   └── gepo.py          # GEPO variant
│
├── configs/             # Configuration files
│   ├── config_grpo.py   # GRPO config
│   ├── config_dapo.py   # DAPO config
│   ├── config_drgrpo.py # Dr.GRPO config
│   └── ...              # Other configs
│
├── utils/               # Shared utilities
│   └── ...
│
├── train.py             # Main training orchestrator
├── ref_client.py        # Reference server
├── infer.py             # Inference script
└── README.md            # Execution instructions
```

**Sources:** [README.md:29-53]()

---

## Adding a New Algorithm Variant

### Step 1: Create Algorithm Module

Create `CODE/algorithms/newalgo.py` with the following structure:

#### Required Class and Methods

```mermaid
classDiagram
    class Algorithm {
        +__init__(engine, tokenizer, **kwargs)
        +gen_worker(Q, model_path, gen_device, ref_server, num_pre_Q, train_batch_size, compute_gen_logps, Q_batch_size)$
        +step(batch) float
        -forward_pass(inputs)
        -compute_loss(logps, refs, rewards)
    }
    
    class DeepSpeedEngine {
        +module
        +backward()
        +step()
    }
    
    class VLLMEngine {
        +generate()
    }
    
    Algorithm --> DeepSpeedEngine : uses
    Algorithm --> VLLMEngine : gen_worker uses
    
    note for Algorithm "Static method gen_worker runs in separate process"
    note for Algorithm "Instance method step called per training iteration"
```

**Diagram: Required Algorithm Interface**

**Sources:** [CODE/train.py:91-98](), [CODE/train.py:142-144]()

#### Minimal Algorithm Template

Your algorithm class must implement these components:

| Component | Type | Purpose | Required |
|-----------|------|---------|----------|
| `__init__` | Instance method | Initialize with DeepSpeed engine and tokenizer | ✅ |
| `gen_worker` | Static method | Generate samples in separate process | ✅ |
| `step` | Instance method | Compute loss for one training batch | ✅ |
| Additional kwargs | Parameters | Algorithm-specific hyperparameters (e.g., `eps_up`, `eps_down`) | Optional |

#### Method Signatures

```python
class Algorithm:
    def __init__(self, engine, tokenizer, beta, clip_param, compute_gen_logps, **kwargs):
        """
        Args:
            engine: DeepSpeed engine with wrapped model
            tokenizer: HuggingFace tokenizer
            beta: KL regularization coefficient
            clip_param: PPO clipping parameter
            compute_gen_logps: Whether to compute generation log probabilities
            **kwargs: Algorithm-specific parameters
        """
        pass
    
    @staticmethod
    def gen_worker(Q, model_path, gen_device, ref_server, 
                   num_pre_Q, train_batch_size, compute_gen_logps, Q_batch_size):
        """
        Runs in separate process. Generates samples and uploads to ref_server.
        
        Args:
            Q: multiprocessing.Queue for receiving model updates
            model_path: Path to base model
            gen_device: GPU device ID for generation
            ref_server: URL of reference server (e.g., "http://localhost:59875")
            num_pre_Q: Number of answers to generate per question
            train_batch_size: Number of samples per training batch
            compute_gen_logps: Whether to compute gen_logps
            Q_batch_size: Number of questions to sample per iteration
        """
        pass
    
    def step(self, batch):
        """
        Compute loss for one training iteration.
        
        Args:
            batch: Dictionary with keys:
                - 'inputs': torch.Tensor of token IDs
                - 'rewards': torch.Tensor of rewards
                - 'refs': torch.Tensor of reference log probabilities
                - 'gen_logps': torch.Tensor of generation log probabilities (optional)
        
        Returns:
            loss: torch.Tensor scalar loss value
        """
        pass
```

**Sources:** [CODE/algorithms/grpo.py:19-164](), [CODE/algorithms/dapo.py:19-138]()

---

### Step 2: Implement Generation Worker

The `gen_worker` static method is the core of sample generation. It runs in a separate process and continuously generates training data.

```mermaid
flowchart TB
    Start["gen_worker starts"]
    Init["Initialize vLLM engine with model_path"]
    LoadData["Load MsDataset('gsm8k')"]
    Loop{"Training loop"}
    Sample["Sample Q_batch_size questions"]
    Generate["Generate num_pre_Q answers per question<br/>(vLLM.generate with SamplingParams)"]
    CalcReward["Calculate rewards:<br/>- reward_correct (math verification)<br/>- reward_format (structure check)"]
    Normalize["Standardize advantages<br/>(mean=0, std=1 per question)"]
    Upload["POST to ref_server/upload:<br/>{plen, merged_ids, rewards, refs}"]
    CheckQueue{"Q.empty()?"}
    UpdateModel["Q.get() and load_state_dict"]
    
    Start --> Init
    Init --> LoadData
    LoadData --> Loop
    Loop -->|continue| Sample
    Sample --> Generate
    Generate --> CalcReward
    CalcReward --> Normalize
    Normalize --> Upload
    Upload --> CheckQueue
    CheckQueue -->|has update| UpdateModel
    CheckQueue -->|no update| Loop
    UpdateModel --> Loop
    Loop -->|exit| End["Process ends"]
    
    style Start fill:#e1f5e1
    style End fill:#ffe1e1
    style Upload fill:#e1e5f5
```

**Diagram: Generation Worker Flow (gen_worker Process)**

#### Key Implementation Points

**vLLM Initialization:**
```python
from vllm import LLM, SamplingParams

# In gen_worker
llm = LLM(
    model=model_path,
    tensor_parallel_size=1,
    gpu_memory_utilization=0.98,
    trust_remote_code=True,
    enforce_eager=True,
)
```

**Sampling Parameters:**
```python
sampling_params = SamplingParams(
    temperature=0.7,
    top_p=0.95,
    max_tokens=4096,
    n=num_pre_Q,  # Generate multiple answers per question
    logprobs=1,   # For computing log probabilities
)
```

**Reward Calculation:**
```python
def calculate_rewards(answer, ground_truth):
    reward_correct = verify_math_answer(answer, ground_truth)  # +1.0 or -1.0
    reward_format = check_answer_tags(answer)  # +1.0 to +1.25 or -1.0
    return reward_correct + reward_format
```

**Advantage Normalization:**
```python
# Per-question group normalization
for i in range(Q_batch_size):
    group_rewards = rewards[i*num_pre_Q : (i+1)*num_pre_Q]
    advantages = (group_rewards - group_rewards.mean()) / (group_rewards.std() + 1e-5)
```

**Model Update Mechanism:**
```python
while True:
    # Generate samples...
    
    # Check for model updates from training process
    if not Q.empty():
        state_dict = Q.get()
        llm.llm_engine.model_executor.driver_worker.model_runner.model.load_state_dict(state_dict)
        print('[GEN WORKER] Updated model weights')
```

**Sources:** [CODE/algorithms/2grpo.py:17-129](), [CODE/algorithms/grpo.py:23-132]()

---

### Step 3: Implement Training Step

The `step` method computes the loss for policy updates. Different algorithms implement different objective functions here.

```mermaid
graph TB
    subgraph "step method (per training iteration)"
        Input["batch dict:<br/>inputs, rewards, refs, gen_logps"]
        Forward["Forward pass through engine.module<br/>→ logits"]
        ComputeLogps["Compute per_token_logps:<br/>log_softmax(logits)"]
        GatherLogps["Gather log probabilities for actual tokens:<br/>torch.gather(per_token_logps, tokens)"]
        CalcRatio["Calculate probability ratio:<br/>ratio = exp(policy_logps - ref_logps)"]
        
        subgraph "Algorithm-Specific Objective"
            GRPO_Obj["GRPO: Sequence-level clipping<br/>min(ratio*adv, clip(ratio)*adv)"]
            DAPO_Obj["DAPO: Token-level with decoupled clip<br/>clip(ratio, 1-eps_down, 1+eps_up)"]
            DrGRPO_Obj["Dr.GRPO: Unbiased averaging<br/>fixed constant normalization"]
            Other_Obj["Other: Custom objective computation"]
        end
        
        KL["KL divergence term:<br/>KL = policy_logps - ref_logps"]
        Loss["Loss = -(objective - beta * KL)"]
        Return["Return scalar loss tensor"]
    end
    
    Input --> Forward
    Forward --> ComputeLogps
    ComputeLogps --> GatherLogps
    GatherLogps --> CalcRatio
    CalcRatio --> GRPO_Obj
    CalcRatio --> DAPO_Obj
    CalcRatio --> DrGRPO_Obj
    CalcRatio --> Other_Obj
    GRPO_Obj --> KL
    DAPO_Obj --> KL
    DrGRPO_Obj --> KL
    Other_Obj --> KL
    KL --> Loss
    Loss --> Return
```

**Diagram: Training Step Implementation (step Method)**

#### Example Implementation Patterns

**Forward Pass and Log Probability Computation:**
```python
def step(self, batch):
    inputs = batch['inputs']
    rewards = batch['rewards']
    refs = batch['refs']
    
    # Forward pass
    logits = self.engine.module(inputs).logits
    per_token_logps = torch.log_softmax(logits, dim=-1)
    
    # Gather log probs for actual tokens
    policy_logps = torch.gather(
        per_token_logps[:, :-1, :],
        dim=2,
        index=inputs[:, 1:].unsqueeze(-1)
    ).squeeze(-1)
```

**Computing Advantages:**
```python
# GRPO-style: sequence-level normalization
advantages = rewards.unsqueeze(1).expand_as(policy_logps)
mask = (inputs[:, 1:] != self.tokenizer.pad_token_id).float()
advantages = advantages / (mask.sum(dim=1, keepdim=True) + 1e-5)

# DAPO-style: token-level without sequence normalization
advantages = rewards.unsqueeze(1).expand_as(policy_logps)
```

**Clipped Objective:**
```python
# Standard symmetric clipping (GRPO)
ratio = torch.exp(policy_logps - refs)
clip_ratio = torch.clamp(ratio, 1 - self.clip_param, 1 + self.clip_param)
obj = torch.min(ratio * advantages, clip_ratio * advantages)

# Decoupled asymmetric clipping (DAPO)
ratio = torch.exp(policy_logps - refs)
clip_ratio = torch.clamp(ratio, 1 - self.eps_down, 1 + self.eps_up)
obj = clip_ratio * advantages
```

**Loss Computation:**
```python
# With KL regularization
kl = policy_logps - refs
loss = -(obj - self.beta * kl)
loss = (loss * mask).sum() / mask.sum()

# Without explicit KL (DAPO)
loss = -(obj * mask).sum() / mask.sum()

return loss
```

**Sources:** [CODE/algorithms/grpo.py:134-164](), [CODE/algorithms/dapo.py:108-138]()

---

### Step 4: Create Configuration Module

Create `CODE/configs/config_newalgo.py` with a `Config` dataclass and `make_ds_config` function.

```mermaid
graph LR
    subgraph "config_newalgo.py"
        ConfigClass["@dataclass Config:<br/>model_path, beta, clip_param,<br/>batch sizes, steps,<br/>algorithm-specific params"]
        MakeDSConfig["make_ds_config(cfg):<br/>Returns DeepSpeed config dict"]
    end
    
    subgraph "train.py imports"
        Import["importlib.import_module<br/>(f'configs.config_{args.algo}')"]
    end
    
    subgraph "Usage in train.py"
        Instantiate["cfg = Config()"]
        DSConfig["ds_config = make_ds_config(cfg)"]
        DSInit["deepspeed.initialize(config=ds_config)"]
    end
    
    ConfigClass --> MakeDSConfig
    Import --> ConfigClass
    Import --> MakeDSConfig
    ConfigClass --> Instantiate
    MakeDSConfig --> DSConfig
    DSConfig --> DSInit
```

**Diagram: Configuration Module Structure**

#### Configuration Template

```python
from dataclasses import dataclass

@dataclass
class Config:
    # Model and paths
    model_path: str = "/path/to/Qwen2.5-1.5B-Instruct"
    
    # Device configuration
    gen_device: int = 1  # GPU for generation worker
    ref_server: str = "http://localhost:59875"
    
    # Training parameters
    all_steps: int = 1000
    Q_batch_size: int = 4  # Questions sampled per iteration
    num_pre_Q: int = 8     # Answers per question
    train_batch_size: int = 32  # Total samples per batch
    
    # Update frequencies
    gen_update_steps: int = 5   # How often to sync weights to gen_worker
    save_steps: int = 200       # How often to save checkpoints
    
    # Algorithm hyperparameters
    beta: float = 0.01           # KL coefficient
    clip_param: float = 0.2      # PPO clip epsilon
    compute_gen_logps: bool = True
    
    # Algorithm-specific parameters (optional)
    # eps_up: float = 0.3        # For DAPO
    # eps_down: float = 0.1      # For DAPO
    # alpha1: float = 0.1        # For GTPO
    # alpha2: float = 0.05       # For GTPO

def make_ds_config(cfg: Config) -> dict:
    """Create DeepSpeed configuration dictionary."""
    return {
        "train_micro_batch_size_per_gpu": cfg.train_batch_size,
        "gradient_accumulation_steps": 1,
        "optimizer": {
            "type": "AdamW",
            "params": {"lr": 1e-6}
        },
        "bf16": {"enabled": True},
        "zero_optimization": {
            "stage": 2,
            "allgather_partitions": True,
            "allgather_bucket_size": 5e8,
            "overlap_comm": True,
            "reduce_scatter": True,
            "reduce_bucket_size": 5e8,
            "contiguous_gradients": True,
            "stage3_gather_16bit_weights_on_model_save": True,
            "offload_optimizer": {
                "device": "cpu"
            }
        }
    }
```

**Important Configuration Parameters:**

| Parameter | Purpose | Typical Values |
|-----------|---------|----------------|
| `num_pre_Q` | Group size for advantage estimation | 8, 16, 32 |
| `train_batch_size` | Total samples per training step | 32, 64, 128 |
| `Q_batch_size` | Questions sampled per generation | 4, 8, 16 |
| `gen_update_steps` | Frequency of online policy updates | 5, 10, 20 |
| `beta` | KL regularization strength | 0.001-0.1 |
| `clip_param` | PPO clipping bound | 0.1-0.3 |

**Sources:** [CODE/configs/config_grpo.py:1-25](), [CODE/configs/config_dapo.py:1-30]()

---

### Step 5: File Naming Conventions

The plugin architecture relies on strict naming conventions:

```mermaid
graph TB
    subgraph "Naming Rules"
        AlgoFile["Algorithm: algorithms/{name}.py"]
        ConfigFile["Config: configs/config_{name}.py"]
        CLIArg["CLI argument: --algo {name}"]
    end
    
    subgraph "Dynamic Import in train.py"
        ParseArg["args.algo = '{name}'"]
        ImportAlgo["importlib.import_module<br/>(f'algorithms.{args.algo}')"]
        ImportConfig["importlib.import_module<br/>(f'configs.config_{args.algo}')"]
    end
    
    AlgoFile -.->|must match| ParseArg
    ConfigFile -.->|must match| ParseArg
    CLIArg -.->|sets| ParseArg
    ParseArg --> ImportAlgo
    ParseArg --> ImportConfig
    
    ImportAlgo -->|expects| AlgoClass["Algorithm class"]
    ImportConfig -->|expects| ConfigClass["Config dataclass"]
    ImportConfig -->|expects| MakeDSFunc["make_ds_config function"]
```

**Diagram: File Naming and Import Convention**

| Component | Naming Pattern | Example |
|-----------|----------------|---------|
| Algorithm file | `algorithms/{name}.py` | `algorithms/myalgo.py` |
| Config file | `configs/config_{name}.py` | `configs/config_myalgo.py` |
| Algorithm class | `class Algorithm` | Same across all variants |
| Config class | `class Config` | Same across all variants |
| Config function | `def make_ds_config(cfg)` | Same across all variants |
| CLI usage | `--algo {name}` | `--algo myalgo` |

**Sources:** [CODE/train.py:40-56]()

---

## Code Structure Best Practices

### Algorithm Implementation Guidelines

#### 1. **Use Tensor Operations Efficiently**

```python
# ✅ Good: Vectorized operations
mask = (inputs[:, 1:] != self.tokenizer.pad_token_id).float()
masked_sum = (values * mask).sum()

# ❌ Bad: Python loops
total = 0
for i in range(batch_size):
    for j in range(seq_len):
        if inputs[i, j] != self.tokenizer.pad_token_id:
            total += values[i, j]
```

#### 2. **Handle Padding Correctly**

```python
# Always mask out padding tokens
mask = (inputs[:, 1:] != self.tokenizer.pad_token_id).float()

# Apply mask to loss/objective
loss = (loss_per_token * mask).sum() / mask.sum()

# Don't use unmasked means
# loss = loss_per_token.mean()  # ❌ Wrong: includes padding
```

#### 3. **Compute Log Probabilities Correctly**

```python
# ✅ Correct: log_softmax for numerical stability
per_token_logps = torch.log_softmax(logits, dim=-1)

# ❌ Wrong: softmax then log (numerically unstable)
probs = torch.softmax(logits, dim=-1)
per_token_logps = torch.log(probs)
```

#### 4. **Memory Management in gen_worker**

```python
# Clear CUDA cache periodically
if step % 100 == 0:
    torch.cuda.empty_cache()

# Use context managers for temporary tensors
with torch.no_grad():
    outputs = llm.generate(...)
```

**Sources:** [CODE/algorithms/grpo.py:134-164](), [CODE/algorithms/dapo.py:108-138]()

---

## Testing Your Implementation

### Local Testing Workflow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant RefServer as ref_client.py
    participant Train as train.py
    participant GenWorker as gen_worker
    
    Dev->>RefServer: 1. Start reference server<br/>CUDA_VISIBLE_DEVICES=7 python ref_client.py
    activate RefServer
    
    Dev->>Train: 2. Launch training<br/>CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo newalgo
    activate Train
    
    Train->>GenWorker: 3. Spawn generation process
    activate GenWorker
    
    loop Testing Loop
        GenWorker->>RefServer: Upload batches
        RefServer-->>Train: Fetch batches
        Train->>Train: Compute loss
        Note over Train: Check loss decreases
        Train->>GenWorker: Update weights (every gen_update_steps)
    end
    
    Dev->>Dev: 4. Monitor WandB logs
    Dev->>Dev: 5. Verify convergence
    
    deactivate GenWorker
    deactivate Train
    deactivate RefServer
```

**Diagram: Testing Workflow**

### Testing Checklist

| Test | Command | Expected Result |
|------|---------|-----------------|
| **Import Test** | `python -c "from algorithms.newalgo import Algorithm"` | No import errors |
| **Config Test** | `python -c "from configs.config_newalgo import Config, make_ds_config; cfg=Config(); make_ds_config(cfg)"` | Returns valid dict |
| **Generation Test** | Run for 10 steps, check ref_server receives batches | Batches appear in logs |
| **Training Test** | Run for 50 steps, monitor loss | Loss decreases over time |
| **Weight Update Test** | Check logs for "[GEN WORKER] Updated model weights" | Updates occur every `gen_update_steps` |
| **Checkpoint Test** | Check `save/` directory after `save_steps` | Checkpoint files saved |

### Debugging Tips

```python
# Add debug prints in gen_worker
print(f"[GEN WORKER] Generated {len(outputs)} samples")
print(f"[GEN WORKER] Rewards: mean={rewards.mean():.3f}, std={rewards.std():.3f}")

# Add debug prints in step
print(f"[TRAIN] Loss: {loss.item():.6f}")
print(f"[TRAIN] Policy logps mean: {policy_logps.mean().item():.3f}")
print(f"[TRAIN] KL divergence: {kl.mean().item():.3f}")

# Check for NaN/Inf
assert not torch.isnan(loss).any(), "Loss contains NaN"
assert not torch.isinf(loss).any(), "Loss contains Inf"
```

**Sources:** [CODE/train.py:135-173](), [README.md:102-112]()

---

## Contributing Workflow

### Step-by-Step Contribution Process

```mermaid
flowchart TD
    Fork["1. Fork Repository<br/>github.com/WangJingyao07/Awesome-GRPO"]
    Clone["2. Clone Fork<br/>git clone your-fork"]
    Branch["3. Create Feature Branch<br/>git checkout -b add-newalgo"]
    
    Implement["4. Implement Algorithm<br/>- algorithms/newalgo.py<br/>- configs/config_newalgo.py"]
    Test["5. Test Locally<br/>- Run training<br/>- Verify convergence"]
    Document["6. Update Documentation<br/>- README.md (add to table)<br/>- Papers and Summary/README.md"]
    
    Commit["7. Commit Changes<br/>git commit -m 'Add NewAlgo implementation'"]
    Push["8. Push to Fork<br/>git push origin add-newalgo"]
    PR["9. Create Pull Request<br/>Describe algorithm and results"]
    
    Review{"10. Code Review"}
    Revise["Address Review Comments"]
    Merge["11. Merge into Main"]
    
    Fork --> Clone
    Clone --> Branch
    Branch --> Implement
    Implement --> Test
    Test --> Document
    Document --> Commit
    Commit --> Push
    Push --> PR
    PR --> Review
    Review -->|Changes Requested| Revise
    Revise --> Review
    Review -->|Approved| Merge
    
    style Fork fill:#e1f5e1
    style Merge fill:#e1f5e1
```

**Diagram: Contribution Workflow**

### Required Files for New Algorithm

When contributing a new algorithm variant, include:

| File Type | Path | Contents |
|-----------|------|----------|
| **Algorithm** | `CODE/algorithms/{name}.py` | `Algorithm` class with `gen_worker`, `step` |
| **Config** | `CODE/configs/config_{name}.py` | `Config` dataclass, `make_ds_config` |
| **Paper** | `Papers and Summary/{name}.pdf` | Original research paper (if available) |
| **Summary** | Add to `Papers and Summary/README.md` | Algorithm description, key innovations |
| **Table Entry** | Update `README.md` | Add row to "Overview of Implemented Methods" |

### Documentation Requirements

#### Update README.md

Add your algorithm to the main table:

```markdown
| **NewAlgo**   |         ✅          | ✅                        |
```

#### Update Papers and Summary/README.md

Add a section describing your algorithm:

```markdown
### N. NewAlgo — *Full Name*

> Paper Title and Authors

#### (1) Core Concept
Brief description of the algorithm's key innovation...

#### (2) Training Procedure
Step-by-step explanation...

#### (3) Objective (Paper Version)
Mathematical formulation or diagram...

#### (4) Run NewAlgo
```bash
CUDA_VISIBLE_DEVICES=7 python ref_client.py
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo newalgo
```
```

**Sources:** [README.md:59-84](), [Papers and Summary/README.md:39-224]()

---

## Pull Request Guidelines

### PR Title Format

```
Add [AlgorithmName] implementation
```

Examples:
- `Add DAPO implementation`
- `Add Dr.GRPO implementation`

### PR Description Template

```markdown
## Algorithm Overview
Brief description of the algorithm and its key innovations.

## Implementation Details
- **Algorithm file**: `algorithms/newalgo.py`
- **Config file**: `configs/config_newalgo.py`
- **Key hyperparameters**: beta=0.01, clip_param=0.2, custom_param=X

## Testing Results
- Model: Qwen2.5-1.5B-Instruct
- Dataset: GSM8K
- Training steps: 1000
- Final loss: 0.XXX
- Accuracy: XX.X%

## References
- Paper: [Link to arXiv or publication]
- Original implementation: [If available]

## Checklist
- [ ] Algorithm implementation follows standard interface
- [ ] Configuration file created
- [ ] Local testing completed
- [ ] README.md updated
- [ ] Papers and Summary/README.md updated
- [ ] Code passes existing tests
```

### Code Review Criteria

Reviewers will check:

| Aspect | Criteria |
|--------|----------|
| **Interface Compliance** | Algorithm class has `__init__`, `gen_worker`, `step` |
| **Naming Conventions** | Files named `algorithms/{name}.py`, `configs/config_{name}.py` |
| **Code Quality** | Proper masking, efficient tensor ops, no memory leaks |
| **Documentation** | Clear docstrings, inline comments for non-obvious code |
| **Testing** | Evidence of local testing, convergence results |
| **Configuration** | Reasonable default hyperparameters |

**Sources:** [README.md:1-144]()

---

## Common Development Issues

### Issue 1: Dynamic Import Fails

**Error:**
```
ModuleNotFoundError: No module named 'algorithms.newalgo'
```

**Solutions:**
- Verify file is named exactly `algorithms/newalgo.py`
- Ensure you're in `CODE/` directory when running
- Check for typos in `--algo` flag
- Make sure `__init__.py` exists in `algorithms/` (if required)

### Issue 2: Algorithm Class Not Found

**Error:**
```
AttributeError: module 'algorithms.newalgo' has no attribute 'Algorithm'
```

**Solutions:**
- Ensure class is named exactly `Algorithm` (capital A)
- Check for syntax errors in the file
- Verify the class is defined at module level (not nested)

### Issue 3: gen_worker Method Missing

**Error:**
```
RuntimeError: Algorithm 'newalgo' must provide a gen_worker(Q, cfg) function.
```

**Solutions:**
- Implement `gen_worker` as a static method: `@staticmethod`
- Use exact signature: `gen_worker(Q, model_path, gen_device, ref_server, num_pre_Q, train_batch_size, compute_gen_logps, Q_batch_size)`

### Issue 4: Loss is NaN

**Possible Causes:**
- Division by zero (missing `+ 1e-5` in denominators)
- Log of zero or negative value
- Numerical overflow in exp operations
- Missing gradient clipping

**Debug Steps:**
```python
# Add assertions
assert not torch.isnan(policy_logps).any(), "policy_logps has NaN"
assert not torch.isnan(advantages).any(), "advantages has NaN"
assert mask.sum() > 0, "mask is all zeros"

# Check intermediate values
print(f"ratio min/max: {ratio.min():.3f} / {ratio.max():.3f}")
print(f"KL min/max: {kl.min():.3f} / {kl.max():.3f}")
```

**Sources:** [CODE/train.py:40-56](), [CODE/algorithms/grpo.py:19-164]()

---

## Advanced Topics

### Adding Algorithm-Specific Parameters

To add custom hyperparameters (e.g., `eps_up`, `eps_down` for DAPO):

**In config file:**
```python
@dataclass
class Config:
    # ... standard parameters ...
    eps_up: float = 0.3      # Custom param 1
    eps_down: float = 0.1    # Custom param 2
```

**In train.py (automatic handling):**
```python
# train.py already handles this via **kwargs
algo_kwargs = {
    "beta": cfg.beta,
    "clip_param": cfg.clip_param,
    "compute_gen_logps": cfg.compute_gen_logps,
}

if hasattr(cfg, "eps_up"):
    algo_kwargs["eps_up"] = cfg.eps_up
if hasattr(cfg, "eps_down"):
    algo_kwargs["eps_down"] = cfg.eps_down

algo = AlgoClass(engine=engine, tokenizer=tokenizer, **algo_kwargs)
```

**In algorithm __init__:**
```python
def __init__(self, engine, tokenizer, beta, clip_param, compute_gen_logps, 
             eps_up=0.3, eps_down=0.1):
    self.eps_up = eps_up
    self.eps_down = eps_down
```

**Sources:** [CODE/train.py:117-128](), [CODE/configs/config_dapo.py:1-30]()

### Token-Level vs Sequence-Level Objectives

Different algorithms use different aggregation strategies:

| Strategy | Implementation | Used By |
|----------|----------------|---------|
| **Sequence-Level** | `loss_per_seq.mean()` | GRPO, GMPO |
| **Token-Level** | `(loss_per_token * mask).sum() / mask.sum()` | DAPO, Dr.GRPO |
| **Hybrid** | Token-level with sequence weights | GTPO, GSPO |

**Example: Converting to token-level:**
```python
# Sequence-level (GRPO)
loss_per_seq = -(obj - self.beta * kl).sum(dim=1) / mask.sum(dim=1)
loss = loss_per_seq.mean()

# Token-level (DAPO)
loss_per_token = -(obj - self.beta * kl)
loss = (loss_per_token * mask).sum() / mask.sum()
```

**Sources:** [CODE/algorithms/grpo.py:152-164](), [CODE/algorithms/dapo.py:126-138]()

---

## Summary: Quick Reference

### Minimal Checklist for New Algorithm

- [ ] Create `CODE/algorithms/{name}.py` with `Algorithm` class
- [ ] Implement `__init__(engine, tokenizer, beta, clip_param, compute_gen_logps, **kwargs)`
- [ ] Implement `gen_worker(Q, model_path, gen_device, ref_server, num_pre_Q, train_batch_size, compute_gen_logps, Q_batch_size)` as static method
- [ ] Implement `step(batch)` returning loss tensor
- [ ] Create `CODE/configs/config_{name}.py` with `Config` dataclass and `make_ds_config`
- [ ] Test locally: start `ref_client.py`, then `deepspeed train.py --algo {name}`
- [ ] Update `README.md` table
- [ ] Add documentation to `Papers and Summary/README.md`
- [ ] Submit PR with description and test results

### Key Files to Reference

| Purpose | File | Key Sections |
|---------|------|--------------|
| **Training Loop** | [CODE/train.py:39-179]() | Dynamic imports, training loop |
| **Example Algorithm** | [CODE/algorithms/grpo.py:19-164]() | Standard GRPO implementation |
| **Example Config** | [CODE/configs/config_grpo.py:1-25]() | Configuration structure |
| **DAPO Variant** | [CODE/algorithms/dapo.py:19-138]() | Decoupled clip, token-level loss |
| **Dr.GRPO Variant** | [CODE/algorithms/drgrpo.py:1-150]() | Unbiased normalization |

**Sources:** [README.md:1-144](), [CODE/train.py:1-179](), [Papers and Summary/README.md:1-224]()