<!-- source: DeepWiki mcp.deepwiki.com · repo WangJingyao07/Awesome-GRPO · page 8 Troubleshooting and FAQ · fetched 2026-12-07 -->

# Troubleshooting and FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE/.gitignore](CODE/.gitignore)
- [CODE/README.md](CODE/README.md)
- [CODE/infer.py](CODE/infer.py)
- [Papers and Summary/DAPO Improving Multi-Step Reasoning Abilities of Large Language Models with Direct Advantage-Based Policy Optimization.pdf](Papers and Summary/DAPO Improving Multi-Step Reasoning Abilities of Large Language Models with Direct Advantage-Based Policy Optimization.pdf)
- [Papers and Summary/Diversity-Aware Policy Optimization for LLM.pdf](Papers and Summary/Diversity-Aware Policy Optimization for LLM.pdf)
- [Papers and Summary/Flow-GRPO.pdf](Papers and Summary/Flow-GRPO.pdf)

</details>



**Purpose**: This page provides solutions to common issues encountered when running Awesome-GRPO training experiments, debugging process communication failures, resolving CUDA/GPU conflicts, and handling configuration errors. For general setup instructions, see [Getting Started](#2). For configuration details, see [Configuration Reference](#6.3).

---

## 1. Overview of Common Failure Points

The distributed architecture introduces several potential failure points across process boundaries and GPU allocations.

**Diagram: System Failure Points and Error Propagation**

```mermaid
graph TB
    subgraph "Process Launch"
        A["deepspeed train.py --algo X"]
        B["CUDA_VISIBLE_DEVICES checks"]
        C["Algorithm import:<br/>importlib.import_module"]
        D["DeepSpeed initialization"]
    end
    
    subgraph "Generation Worker Failures"
        E["gen_worker Process spawn"]
        F["vLLM LLM() init"]
        G["Model loading:<br/>model_path validation"]
        H["Dataset loading:<br/>MsDataset('gsm8k')"]
    end
    
    subgraph "Reference Server Failures"
        I["ref_client.py startup"]
        J["Port 59875 binding"]
        K["Model loading on GPU 7"]
        L["HTTP endpoint registration"]
    end
    
    subgraph "Runtime Failures"
        M["Queue timeouts:<br/>Q.get(timeout=5)"]
        N["HTTP POST/GET failures"]
        O["CUDA OOM errors"]
        P["Batch size mismatches"]
    end
    
    A --> B
    B -->|GPU conflict| X1["ERROR: Device busy"]
    A --> C
    C -->|Module not found| X2["ERROR: No module algorithms.X"]
    C --> D
    D -->|Config error| X3["ERROR: DeepSpeed init failed"]
    
    A --> E
    E --> F
    F -->|Path error| X4["ERROR: Model not found"]
    F --> G
    G -->|VRAM OOM| X5["ERROR: CUDA out of memory"]
    F --> H
    H -->|Network error| X6["ERROR: Dataset download failed"]
    
    A --> I
    I --> J
    J -->|Port in use| X7["ERROR: Address already in use"]
    I --> K
    K -->|GPU busy| X8["ERROR: GPU 7 unavailable"]
    
    E --> M
    M -->|Timeout| X9["ERROR: Queue empty after 5s"]
    I --> N
    N -->|Connection refused| X10["ERROR: Connection to localhost:59875"]
    
    D --> O
    O -->|Gradient accumulation| X11["ERROR: Forward pass OOM"]
    
    style X1 fill:#fdd,stroke:#f00
    style X2 fill:#fdd,stroke:#f00
    style X3 fill:#fdd,stroke:#f00
    style X4 fill:#fdd,stroke:#f00
    style X5 fill:#fdd,stroke:#f00
    style X6 fill:#fdd,stroke:#f00
    style X7 fill:#fdd,stroke:#f00
    style X8 fill:#fdd,stroke:#f00
    style X9 fill:#fdd,stroke:#f00
    style X10 fill:#fdd,stroke:#f00
    style X11 fill:#fdd,stroke:#f00
```

**Sources**: 
- [CODE/README.md:136-160]()
- [CODE/train.py:40-140]() (inferred from architecture diagrams)
- [CODE/algorithms/2grpo.py:17-129]() (inferred from architecture diagrams)

---

## 2. CUDA and GPU Issues

### 2.1 CUDA_VISIBLE_DEVICES Conflicts

**Problem**: Multiple processes competing for the same GPU, or GPUs not properly isolated.

**Symptoms**:
- `RuntimeError: CUDA error: out of memory` immediately on startup
- `RuntimeError: CUDA error: device-side assert triggered`
- Processes hanging without error messages

**Solution**:

| Component | Required GPUs | Command Pattern |
|-----------|--------------|-----------------|
| Reference Server | GPU 7 (single) | `CUDA_VISIBLE_DEVICES=7 python ref_client.py` |
| Training (DeepSpeed) | GPUs 2-6 (5 GPUs) | `CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py` |
| Generation Worker | Inherits from parent | (spawned by train.py) |

**Verification Steps**:

1. Check GPU availability:
```bash
nvidia-smi
# Ensure GPUs 2,3,4,5,6,7 are free
```

2. Kill existing processes:
```bash
# Find processes using GPUs
fuser -v /dev/nvidia*
# Kill if necessary
pkill -f ref_client.py
pkill -f train.py
```

3. Launch in correct order:
```bash
# Terminal 1: Start reference server
CUDA_VISIBLE_DEVICES=7 python ref_client.py

# Terminal 2: Wait ~10 seconds, then start training
CUDA_VISIBLE_DEVICES=2,3,4,5,6 deepspeed train.py --algo grpo
```

**Sources**:
- [CODE/README.md:136-160]()

---

### 2.2 Out of Memory (OOM) Errors

**Problem**: Model or batch size exceeds available VRAM.

**Error Messages**:
```
RuntimeError: CUDA out of memory. Tried to allocate X.XX GiB
torch.cuda.OutOfMemoryError: CUDA out of memory
```

**Diagram: Memory Allocation Across Components**

```mermaid
graph TB
    subgraph "GPU Memory Distribution"
        G7["GPU 7:<br/>Reference Model<br/>(read-only)"]
        G2["GPU 2-6:<br/>Training Model + Optimizer<br/>(DeepSpeed ZeRO)"]
        GW["Generation Worker:<br/>vLLM Model<br/>(shares GPUs 2-6)"]
    end
    
    subgraph "Memory Consumers"
        M1["Model Parameters:<br/>~3-14GB depending on size"]
        M2["Optimizer States:<br/>~2x param size if ZeRO-2<br/>~0 if ZeRO-3"]
        M3["Activations:<br/>batch_size × sequence_length"]
        M4["KV Cache (vLLM):<br/>num_pre_Q × max_tokens"]
    end
    
    subgraph "Configuration Levers"
        C1["Config: Q_batch_size<br/>(questions per iteration)"]
        C2["Config: num_pre_Q<br/>(answers per question)"]
        C3["Config: max_new_tokens"]
        C4["Config: gradient_accumulation_steps"]
        C5["DeepSpeed: ZeRO stage<br/>(2 or 3)"]
    end
    
    G7 --> M1
    G2 --> M1
    G2 --> M2
    G2 --> M3
    GW --> M1
    GW --> M4
    
    C1 --> M3
    C2 --> M4
    C3 --> M4
    C4 --> M3
    C5 --> M2
```

**Solutions**:

1. **Reduce batch sizes** in configuration files:

| Model Size | Recommended Q_batch_size | Recommended num_pre_Q |
|------------|--------------------------|----------------------|
| 1.5B | 4-8 | 8 |
| 7B | 2-4 | 4-8 |
| 14B | 1-2 | 4 |

Example configuration adjustment in [configs/config_grpo.py:1-50]() (typical structure):
```python
Q_batch_size: int = 2  # Reduce from 4
num_pre_Q: int = 4     # Reduce from 8
```

2. **Enable ZeRO-3** in DeepSpeed config:

Modify the `make_ds_config` function to return:
```python
{
    "zero_optimization": {
        "stage": 3,  # Change from 2 to 3
        "offload_optimizer": {
            "device": "cpu"  # Optional: further reduce GPU memory
        }
    }
}
```

3. **Increase gradient accumulation**:

```python
gradient_accumulation_steps: int = 4  # Increase from 1
```
This reduces effective batch size per GPU while maintaining total batch size.

4. **Reduce vLLM memory allocation**:

In [CODE/algorithms/grpo.py:40-60]() (typical pattern), adjust:
```python
llm = LLM(
    model=model_path,
    gpu_memory_utilization=0.7,  # Reduce from 0.9
    max_model_len=2048,           # Reduce if using longer sequences
)
```

**Sources**:
- [CODE/README.md:86-90]()
- [CODE/infer.py:212-228]() (OOM handling pattern)
- [CODE/algorithms/grpo.py:40-75]() (inferred vLLM initialization)

---

## 3. Process Communication Issues

### 3.1 Reference Server Connection Failures

**Problem**: Training process cannot connect to reference server on `localhost:59875`.

**Error Messages**:
```
requests.exceptions.ConnectionError: ('Connection aborted.', ConnectionRefusedError(111, 'Connection refused'))
ConnectionRefusedError: [Errno 111] Connection refused
```

**Debugging Workflow**:

```mermaid
flowchart TD
    Start["Connection Error Occurs"]
    
    Start --> Check1{"Is ref_client.py<br/>running?"}
    Check1 -->|No| Fix1["Start ref_client.py:<br/>CUDA_VISIBLE_DEVICES=7<br/>python ref_client.py"]
    Check1 -->|Yes| Check2
    
    Check2{"Is port 59875<br/>listening?"}
    Check2 -->|No| Check3{"Check ref_client.py<br/>logs for errors"}
    Check2 -->|Yes| Check4
    
    Check3 --> Fix2["Common causes:<br/>- Model path incorrect<br/>- GPU 7 unavailable<br/>- Port binding failed"]
    
    Check4{"Can curl reach<br/>localhost:59875?"}
    Check4 -->|No| Fix3["Check firewall:<br/>sudo ufw status<br/>Or network config"]
    Check4 -->|Yes| Check5
    
    Check5{"Timing issue?<br/>Started too fast?"}
    Check5 -->|Yes| Fix4["Wait 10-30 seconds<br/>after ref_client startup<br/>before launching train.py"]
    Check5 -->|No| Fix5["Check logs for<br/>specific HTTP errors"]
    
    Fix1 --> Verify
    Fix2 --> Verify
    Fix3 --> Verify
    Fix4 --> Verify
    Fix5 --> Verify
    
    Verify["Verify connection:<br/>curl http://localhost:59875/get"]
```

**Manual Verification**:

```bash
# 1. Check if process is running
ps aux | grep ref_client.py

# 2. Check if port is listening
netstat -tuln | grep 59875
# OR
lsof -i :59875

# 3. Test endpoint manually
curl -X GET http://localhost:59875/get
# Should return: "Queue is empty!"

# 4. Check logs in ref_client.py terminal for startup messages
```

**Common Fixes**:

| Issue | Fix |
|-------|-----|
| Port already in use | `lsof -ti:59875 \| xargs kill -9` then restart |
| Model path incorrect in ref_client.py | Edit `model_path = "..."` at [ref_client.py:120-130]() |
| GPU 7 unavailable | Free GPU 7 or change to different GPU in ref_client.py |
| Bottle server crash | Check Python version (requires 3.10+), reinstall `pip install bottle` |

**Sources**:
- [CODE/README.md:6-8]()
- [CODE/README.md:140-141]()

---

### 3.2 Queue Timeout Errors

**Problem**: Generation worker and training process lose synchronization.

**Error Messages**:
```
queue.Empty: Queue is empty after timeout
TimeoutError: Timed out waiting for batch
```

**Root Causes**:

1. **Generation worker slower than training consumption**: `gen_worker` cannot produce batches fast enough
2. **Training process stalled**: Not consuming from queue
3. **Process crash**: One process died silently

**Diagnostic Table**:

| Symptom | Likely Cause | Solution |
|---------|--------------|----------|
| Timeout at startup | gen_worker not initialized | Increase startup timeout, check vLLM logs |
| Intermittent timeouts | Generation too slow | Reduce `num_pre_Q`, check GPU utilization |
| Consistent timeouts after N steps | Memory leak or accumulation | Restart processes, monitor memory growth |
| Timeout immediately after epoch | Dataset exhausted | Check dataset size vs. `all_steps` |

**Monitoring Script**:

```bash
# Monitor queue sizes (add to train.py for debugging)
# Typical location: [train.py:100-120]()

import os
print(f"Queue size: {Q.qsize()}")  # Should be > 0
print(f"GPU memory: {torch.cuda.memory_allocated()} / {torch.cuda.max_memory_allocated()}")
```

**Timeout Adjustment**:

In the generation worker code (e.g., [algorithms/grpo.py:80-120]()):
```python
# Increase timeout from default 5s to 30s for large models
batch = Q.get(timeout=30)
```

**Sources**:
- [CODE/algorithms/2grpo.py:17-129]() (inferred gen_worker structure)

---

## 4. Configuration and Import Errors

### 4.1 Algorithm Not Found

**Problem**: Dynamic import fails for specified algorithm variant.

**Error Messages**:
```
ModuleNotFoundError: No module named 'algorithms.xyz'
ImportError: cannot import name 'Algorithm' from 'algorithms.xyz'
AttributeError: module 'algorithms.xyz' has no attribute 'Algorithm'
```

**Diagram: Algorithm Import Resolution**

```mermaid
flowchart LR
    A["deepspeed train.py<br/>--algo VARIANT"]
    B["args.algo = 'VARIANT'"]
    C["importlib.import_module<br/>f'algorithms.{args.algo}'"]
    D["Check algorithms/<br/>directory"]
    
    E["algorithms/grpo.py"]
    F["algorithms/dapo.py"]
    G["algorithms/drgrpo.py"]
    H["algorithms/2grpo.py"]
    I["algorithms/gtpo.py"]
    J["algorithms/gspo.py"]
    K["algorithms/gmpo.py"]
    L["algorithms/gepo.py"]
    
    M{"File exists?"}
    N["Import Algorithm class"]
    O["ERROR: ModuleNotFoundError"]
    
    P{"Has Algorithm<br/>class?"}
    Q["SUCCESS"]
    R["ERROR: AttributeError"]
    
    A --> B --> C --> D
    D --> M
    M -->|Yes| N
    M -->|No| O
    N --> P
    P -->|Yes| Q
    P -->|No| R
    
    D -.-> E
    D -.-> F
    D -.-> G
    D -.-> H
    D -.-> I
    D -.-> J
    D -.-> K
    D -.-> L
```

**Valid Algorithm Names**:

| --algo Flag | File Path | Status |
|-------------|-----------|--------|
| `grpo` | `CODE/algorithms/grpo.py` | ✅ Implemented |
| `dapo` | `CODE/algorithms/dapo.py` | ✅ Implemented |
| `drgrpo` | `CODE/algorithms/drgrpo.py` | ✅ Implemented |
| `2grpo` | `CODE/algorithms/2grpo.py` | ✅ Implemented |
| `gtpo` | `CODE/algorithms/gtpo.py` | ✅ Implemented |
| `gspo` | `CODE/algorithms/gspo.py` | ✅ Implemented |
| `gmpo` | `CODE/algorithms/gmpo.py` | ✅ Implemented |
| `gepo` | `CODE/algorithms/gepo.py` | ✅ Implemented |

**Solution**:

1. **Check spelling**: Algorithm names are case-sensitive and must match exactly
2. **Verify file exists**: `ls CODE/algorithms/*.py`
3. **Check current directory**: Must run from repository root:
   ```bash
   cd Awesome-GRPO/CODE
   deepspeed train.py --algo grpo
   ```

**Sources**:
- [CODE/README.md:42-62]()
- [CODE/README.md:143-157]()

---

### 4.2 Model Path Errors

**Problem**: Model files not found at specified paths.

**Error Messages**:
```
OSError: /path/to/model does not exist
FileNotFoundError: [Errno 2] No such file or directory: '/data/models/...'
ValueError: Could not find model files at ...
```

**Required Path Updates**:

```mermaid
graph TB
    subgraph "Configuration Files"
        C1["configs/config_grpo.py"]
        C2["configs/config_dapo.py"]
        C3["configs/config_drgrpo.py"]
        C4["configs/config_2grpo.py"]
        C5["configs/config_gtpo.py"]
        C6["configs/config_gspo.py"]
        C7["configs/config_gmpo.py"]
        C8["configs/config_gepo.py"]
    end
    
    subgraph "Python Files"
        P1["ref_client.py"]
    end
    
    subgraph "Model Path Variables"
        M1["model_path = '...'"]
    end
    
    subgraph "Actual Model Location"
        L1["Local filesystem:<br/>/data/models/Qwen2.5-XXB-Instruct"]
        L2["Or HuggingFace cache:<br/>~/.cache/huggingface/hub/..."]
    end
    
    C1 --> M1
    C2 --> M1
    C3 --> M1
    C4 --> M1
    C5 --> M1
    C6 --> M1
    C7 --> M1
    C8 --> M1
    P1 --> M1
    
    M1 -.->|"Must point to"| L1
    M1 -.->|"Or"| L2
    
    style M1 fill:#ffffcc
```

**Verification Checklist**:

```bash
# 1. Download model if needed
huggingface-cli download Qwen/Qwen2.5-1.5B-Instruct \
    --local-dir /data/models/Qwen2.5-1.5B-Instruct

# 2. Verify model files exist
ls /data/models/Qwen2.5-1.5B-Instruct/
# Expected: config.json, model.safetensors (or .bin), tokenizer files

# 3. Update ALL configuration files
grep -r "model_path" CODE/configs/
# Manually edit each match to correct path

# 4. Update ref_client.py
grep "model_path" CODE/ref_client.py
# Edit line ~125: model_path = "/your/correct/path"
```

**Sources**:
- [CODE/README.md:94-128]()

---

## 5. DeepSpeed Issues

### 5.1 DeepSpeed Initialization Failures

**Problem**: DeepSpeed cannot initialize distributed environment.

**Error Messages**:
```
RuntimeError: NCCL error in: ...
AssertionError: torch.distributed is not initialized
ValueError: Invalid DeepSpeed configuration
```

**Common Causes and Fixes**:

| Error Pattern | Cause | Fix |
|---------------|-------|-----|
| `NCCL error` | NCCL version mismatch | `pip install --upgrade deepspeed` |
| `torch.distributed not initialized` | Missing `deepspeed` launcher | Use `deepspeed train.py` not `python train.py` |
| `Invalid configuration` | Wrong config structure | Check `make_ds_config()` return value |
| `Rank mismatch` | CUDA_VISIBLE_DEVICES count ≠ num GPUs | Ensure 5 GPUs visible: `2,3,4,5,6` |

**Diagnostic Commands**:

```bash
# 1. Test DeepSpeed installation
ds_report

# 2. Verify NCCL
python -c "import torch; print(torch.cuda.nccl.version())"

# 3. Check distributed init (add to train.py temporarily)
import torch.distributed as dist
print(f"Rank: {dist.get_rank()}, World size: {dist.get_world_size()}")

# 4. Validate config generation
python -c "from configs.config_grpo import make_ds_config; print(make_ds_config())"
```

**ZeRO Configuration Matrix**:

| ZeRO Stage | Optimizer Partitioning | Gradient Partitioning | Parameter Partitioning | Memory Savings | Speed |
|------------|------------------------|------------------------|------------------------|----------------|-------|
| 0 | ❌ | ❌ | ❌ | None | Fastest |
| 1 | ✅ | ❌ | ❌ | ~4x | Fast |
| 2 | ✅ | ✅ | ❌ | ~8x | Medium |
| 3 | ✅ | ✅ | ✅ | ~15x | Slower |

**Sources**:
- [CODE/README.md:86-90]()
- [CODE/README.md:168-176]()

---

### 5.2 Mixed Precision Issues

**Problem**: NaN losses or gradient overflow with bf16/fp16.

**Error Messages**:
```
RuntimeError: Loss is NaN
Warning: Gradient overflow detected
ValueError: Found NaN in gradients
```

**Solutions**:

1. **Check bf16 support**:
```bash
# Requires Ampere or newer (A100, A6000, RTX 30xx+)
python -c "import torch; print(torch.cuda.is_bf16_supported())"
```

2. **Switch to fp16 if bf16 unsupported** in [configs/config_*.py:1-50]():
```python
def make_ds_config():
    return {
        "fp16": {
            "enabled": True,
            "loss_scale": 0,
            "loss_scale_window": 1000,
            "hysteresis": 2,
        },
        "bf16": {
            "enabled": False  # Disable bf16
        }
    }
```

3. **Enable gradient clipping**:
```python
"gradient_clipping": 1.0
```

**Sources**:
- [CODE/README.md:172-174]()

---

## 6. Data and Reward Issues

### 6.1 Dataset Loading Failures

**Problem**: GSM8K dataset cannot be downloaded or loaded.

**Error Messages**:
```
ConnectionError: Failed to connect to HuggingFace
FileNotFoundError: Dataset 'gsm8k' not found
RuntimeError: Dataset loading timed out
```

**Solutions**:

1. **Check internet connection**:
```bash
curl https://huggingface.co/datasets/gsm8k
```

2. **Pre-download dataset**:
```bash
python -c "from modelscope.msdatasets import MsDataset; MsDataset.load('gsm8k', split='train')"
```

3. **Use local cache**: Set environment variable:
```bash
export HF_DATASETS_CACHE="/path/to/cache"
deepspeed train.py --algo grpo
```

4. **Proxy configuration** if behind firewall:
```bash
export http_proxy="http://proxy.example.com:8080"
export https_proxy="http://proxy.example.com:8080"
```

**Sources**:
- [CODE/algorithms/2grpo.py:40-60]() (inferred dataset loading)

---

### 6.2 Reward Calculation Issues

**Problem**: All rewards are -1.0 or incorrect.

**Symptom**: Training metrics show no positive rewards, model doesn't improve.

**Debugging Steps**:

```mermaid
flowchart TD
    Start["All rewards = -1.0"]
    
    Check1{"Check format_reward"}
    Check1 -->|"All -1.0"| Problem1["Missing tags:<br/><think> or <answer>"]
    Check1 -->|"Some +1.0"| Check2
    
    Check2{"Check correct_reward"}
    Check2 -->|"All -1.0"| Problem2["Answer extraction failing:<br/>- Regex pattern mismatch<br/>- Ground truth comparison"]
    Check2 -->|"Some +1.0"| Check3
    
    Check3{"Rewards properly<br/>normalized?"}
    Check3 -->|No| Problem3["Standardization error:<br/>mean=0, std=1 not applied"]
    Check3 -->|Yes| Problem4["Check advantage<br/>calculation in algo"]
    
    Problem1 --> Fix1["Verify system prompt:<br/>Must include tag instructions"]
    Problem2 --> Fix2["Check math_verify library:<br/>pip install math_verify"]
    Problem3 --> Fix3["Check normalization<br/>in gen_worker"]
    Problem4 --> Fix4["Review algorithm-specific<br/>advantage processing"]
```

**Verification Code** (add to gen_worker temporarily):

```python
# After reward calculation in algorithms/grpo.py:65-75
print(f"Format rewards: min={format_rewards.min()}, max={format_rewards.max()}, mean={format_rewards.mean()}")
print(f"Correct rewards: min={correct_rewards.min()}, max={correct_rewards.max()}, mean={correct_rewards.mean()}")
print(f"Sample answer: {answers[0]}")
print(f"Extracted number: {extracted_number}")
print(f"Ground truth: {ground_truth}")
```

**Sources**:
- [CODE/algorithms/2grpo.py:58-76]() (inferred reward functions)

---

## 7. Checkpoint and Logging Issues

### 7.1 Checkpoint Saving Failures

**Problem**: Checkpoints not saved or corrupted.

**Error Messages**:
```
OSError: [Errno 28] No space left on device
PermissionError: [Errno 13] Permission denied: 'save/...'
RuntimeError: Failed to save checkpoint
```

**Solutions**:

| Issue | Check | Fix |
|-------|-------|-----|
| Disk space | `df -h` | Free up space or change `save_dir` |
| Permissions | `ls -la save/` | `chmod 755 save/` |
| Path exists | `mkdir -p save/` | Create directory manually |
| Git ignore | Check [.gitignore:1-7]() | Ensure `save/` is ignored |

**Save Directory Structure**:
```
save/
├── checkpoint-100/
│   ├── mp_rank_00_model_states.pt
│   ├── zero_pp_rank_0_mp_rank_00_optim_states.pt
│   └── ...
├── checkpoint-200/
└── latest -> checkpoint-200/
```

**Sources**:
- [CODE/.gitignore:1-7]()
- [CODE/README.md:165-169]()

---

### 7.2 WandB Logging Issues

**Problem**: Metrics not appearing in WandB dashboard.

**Solutions**:

1. **Verify WandB login**:
```bash
wandb login
# Enter API key from https://wandb.ai/authorize
```

2. **Check WandB initialization** (should be in train.py):
```python
import wandb
wandb.init(project="awesome-grpo", name=f"{args.algo}_run")
```

3. **Verify logging calls**:
```python
wandb.log({
    "loss": loss.item(),
    "reward_mean": rewards.mean().item(),
    "kl_divergence": kl.mean().item()
}, step=global_step)
```

4. **Offline mode** if no internet:
```bash
export WANDB_MODE=offline
deepspeed train.py --algo grpo
# Later sync: wandb sync wandb/offline-run-xxx
```

**Sources**:
- [CODE/README.md:175-176]()

---

## 8. Inference Script Issues

### 8.1 Inference OOM Errors

**Problem**: [infer.py:1-245]() runs out of memory during generation.

**Built-in Fallback Logic**:

The inference script includes automatic OOM recovery at [infer.py:212-228]():

```python
except RuntimeError as e:
    if "out of memory" in str(e).lower() and device != "cpu":
        print("[info] Out of memory. Retry on CPU with smaller max_new_tokens.")
        model.to("cpu")
        args.max_new_tokens = max(8, args.max_new_tokens // 2)
        # Retry on CPU
```

**Manual Solutions**:

1. **Reduce batch size**:
```bash
python infer.py --model_dir /path/to/model \
    --prompts_file prompts.txt \
    --batch_size 1  # Reduce from default
```

2. **Enable fp16**:
```bash
python infer.py --model_dir /path/to/model \
    --prompt "Test" \
    --use_fp16 \
    --device cuda
```

3. **Reduce sequence length**:
```bash
python infer.py --model_dir /path/to/model \
    --prompt "Test" \
    --max_new_tokens 64  # Reduce from 256
    --max_prompt_len 512  # Reduce from 1024
```

**Sources**:
- [CODE/infer.py:1-245]()

---

## 9. FAQ: Quick Reference

### Q: Training starts but no progress shown

**A**: Check WandB initialization and logging frequency. Add debug prints:
```python
print(f"Step {step}, Loss: {loss.item()}")
```

---

### Q: How to resume from checkpoint?

**A**: DeepSpeed handles this automatically. Specify checkpoint path:
```bash
deepspeed train.py --algo grpo --load_checkpoint save/checkpoint-1000/
```

---

### Q: Can I use fewer than 5 GPUs for training?

**A**: Yes, adjust `CUDA_VISIBLE_DEVICES` and modify DeepSpeed config to match:
```bash
# For 2 GPUs:
CUDA_VISIBLE_DEVICES=0,1 deepspeed train.py --algo grpo
```
Update `make_ds_config()` to set `train_batch_size` accordingly.

---

### Q: How to test a single algorithm without full training?

**A**: Set `all_steps=10` in config, or use `--max_steps` override:
```bash
deepspeed train.py --algo grpo --max_steps 10
```

---

### Q: Reference server keeps crashing

**A**: Check these common causes:
1. **GPU 7 memory exhausted**: Monitor with `nvidia-smi -l 1`
2. **Model path incorrect**: Verify at [ref_client.py:120-130]()
3. **Bottle version incompatible**: `pip install --upgrade bottle`
4. **Port conflicts**: Change port in ref_client.py and train.py to match

---

### Q: Generation worker hangs indefinitely

**A**: Common causes:
1. **vLLM initialization failure**: Check vLLM logs for errors
2. **Dataset loading stuck**: Pre-download GSM8K manually
3. **CUDA graph compilation**: First iteration is slower, wait 2-3 minutes
4. **Deadlock**: Ensure queue size > 0, check both processes are alive

**Debugging**:
```bash
# Check if processes are responsive
ps aux | grep python
# Send debug signal (if implemented)
kill -USR1 <gen_worker_pid>
```

---

### Q: Different algorithms give same results

**A**: Verify algorithm is actually loaded:
```python
# Add to train.py after import
print(f"Loaded algorithm: {algo_module.__name__}")
print(f"Algorithm class: {algorithm_class}")
```
Check config files are algorithm-specific, not shared.

---

## 10. Debug Mode Recommendations

To enable comprehensive debugging, add these modifications:

**In train.py** (around line 100):
```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Log every step
if step % 1 == 0:
    print(f"[DEBUG] Step {step}: Queue size={Q.qsize()}, GPU mem={torch.cuda.memory_allocated()//1e9}GB")
```

**In gen_worker** (in algorithm files):
```python
# Log generation stats
print(f"[GEN_WORKER] Generated {len(answers)} answers, rewards: {rewards.mean():.3f}±{rewards.std():.3f}")
```

**In ref_client.py**:
```python
# Enable Bottle debug mode
run(host='localhost', port=59875, debug=True)
```

**Sources**:
- General debugging practices inferred from architecture

---

## Summary of Critical Paths

**Files requiring path updates**:
- `CODE/configs/config_grpo.py` (and all other config_*.py): `model_path`
- `CODE/ref_client.py`: `model_path` at line ~125

**Ports requiring availability**:
- `59875`: Reference server HTTP endpoint

**GPU allocation**:
- GPU 7: Reference server (1 GPU)
- GPUs 2-6: DeepSpeed training (5 GPUs)
- Generation worker inherits from training GPUs

**Critical directories**:
- `CODE/algorithms/`: Must contain {algo}.py files
- `CODE/configs/`: Must contain config_{algo}.py files
- `save/`: Checkpoint output directory (auto-created)
- `wandb/`: WandB logging directory (auto-created)

---

