<!-- source: DeepWiki mcp.deepwiki.com · repo WeChatCV/Wan-Alpha · page 12 Troubleshooting · fetched 2026-11-12 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- generate_dora_lightx2v.py
- readme.md

</details>



This page provides solutions to common issues encountered when using Wan-Alpha for RGBA video generation. It covers error messages, performance problems, memory issues, and quality concerns. For basic setup instructions, see [Installation](#2). For usage examples, see [Quick Start](#3).

---

## Common Error Categories

The following diagram maps error categories to their typical causes and the code paths where they occur:

```mermaid
flowchart TB
    ERRORS["Common Errors"]
    
    ERRORS --> SETUP["Setup Errors"]
    ERRORS --> RUNTIME["Runtime Errors"]
    ERRORS --> OUTPUT["Output Issues"]
    ERRORS --> DIST["Distributed Errors"]
    
    SETUP --> MISSING_DEPS["Missing Dependencies<br/>ImportError, ModuleNotFoundError"]
    SETUP --> WRONG_CKPT["Checkpoint Path Issues<br/>FileNotFoundError"]
    SETUP --> VERSION["Version Conflicts<br/>AttributeError"]
    
    RUNTIME --> OOM["Out of Memory<br/>CUDA OOM"]
    RUNTIME --> INVALID_ARGS["Invalid Arguments<br/>AssertionError"]
    RUNTIME --> SHAPE_MISMATCH["Shape Mismatches<br/>RuntimeError"]
    
    OUTPUT --> BLACK_FRAMES["Black/Corrupted Frames<br/>VAE decode issues"]
    OUTPUT --> NO_ALPHA["Missing Alpha Channel<br/>LoRA not loaded"]
    OUTPUT --> POOR_QUALITY["Poor Quality<br/>Wrong parameters"]
    
    DIST --> NCCL_FAIL["NCCL Failures<br/>Timeout, Connection"]
    DIST --> RANK_MISMATCH["Rank Mismatches<br/>Barrier deadlock"]
    DIST --> FSDP_ERROR["FSDP Errors<br/>Sharding issues"]
    
    MISSING_DEPS --> FIX_DEPS["pip install -r requirements.txt"]
    WRONG_CKPT --> FIX_PATHS["Verify --ckpt_dir paths"]
    VERSION --> FIX_VERSION["Check torch/cuda versions"]
    
    OOM --> FIX_OOM["Reduce batch/frames<br/>Enable offload"]
    INVALID_ARGS --> FIX_ARGS["Validate args in _validate_args"]
    SHAPE_MISMATCH --> FIX_SHAPE["Check resolution/frame_num"]
    
    BLACK_FRAMES --> FIX_VAE["Check VAE checkpoint"]
    NO_ALPHA --> FIX_LORA["Verify --lora_path"]
    POOR_QUALITY --> FIX_PARAMS["Adjust steps/cfg"]
    
    NCCL_FAIL --> FIX_NCCL["Check network/GPU visibility"]
    RANK_MISMATCH --> FIX_RANK["Ensure world_size matches"]
    FSDP_ERROR --> FIX_FSDP["Verify FSDP config"]
```

**Sources**: [generate_dora_lightx2v.py:29-46](), [generate_dora_lightx2v.py:264-393]()

---

## Setup and Installation Errors

### Missing Dependencies

**Error**: `ModuleNotFoundError: No module named 'wan'` or similar import errors

**Cause**: Dependencies not installed or wrong Python environment activated

**Solution**:
1. Verify you're in the correct conda environment:
   ```bash
   conda activate Wan-Alpha
   ```
2. Reinstall dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. For ComfyUI, ensure custom nodes are in the correct directory

**Sources**: [readme.md:53-64]()

---

### Checkpoint Not Found

**Error**: `FileNotFoundError: [Errno 2] No such file or directory: 'path/to/checkpoint'`

**Cause**: Incorrect checkpoint paths specified in command-line arguments

**Solution**:
Verify all checkpoint paths exist and are correctly specified:

| Argument | Expected File/Directory | Purpose |
|----------|-------------------------|---------|
| `--ckpt_dir` | Directory containing `model.safetensors` | Wan2.1-T2V-14B base model |
| `--vae_lora_checkpoint` | `decoder.bin` file | VAE decoder with LoRA |
| `--lora_path` | `epoch-13-1500.safetensors` | RGBA Dora LoRA weights |
| `--lightx2v_path` | `lightx2v_T2V_14B_*.safetensors` | LightX2V acceleration LoRA |

Check paths with:
```bash
ls -la path/to/checkpoint
```

For ComfyUI, verify directory structure matches:
```
ComfyUI/models/
├── diffusion_models/
├── text_encoders/
├── loras/
└── vae/
```

**Sources**: [readme.md:66-89](), [readme.md:104-125](), [generate_dora_lightx2v.py:66-74]()

---

### Assertion Errors During Argument Validation

**Error**: `AssertionError: Please specify the checkpoint directory.`

**Cause**: Missing required command-line arguments

**Solution**:
The `_validate_args` function enforces required parameters. Ensure minimum required arguments are provided:

```bash
# Minimum required arguments
--ckpt_dir "path/to/Wan2.1-T2V-14B"
```

Default values are set for:
- `--sample_steps`: 50 (or 4 with LightX2V)
- `--sample_shift`: 5.0
- `--frame_num`: 81
- `--base_seed`: Random if not specified

**Sources**: [generate_dora_lightx2v.py:29-46]()

---

## Memory Issues

### CUDA Out of Memory

**Error**: `torch.cuda.OutOfMemoryError: CUDA out of memory. Tried to allocate X.XX GiB`

**Cause**: Model and video tensors exceed available GPU memory

The following diagram shows memory consumption points in the generation pipeline:

```mermaid
flowchart LR
    T5["T5 Encoder<br/>~20GB"]
    DIT["DiT Model<br/>~28GB"]
    LATENT["Latent Tensors<br/>~2-4GB"]
    VAE["VAE Decode<br/>~4GB"]
    VIDEO["Video Output<br/>~1-2GB"]
    
    T5 --> DIT
    DIT --> LATENT
    LATENT --> VAE
    VAE --> VIDEO
    
    T5 -.->|"t5_fsdp"| T5_SHARD["Sharded T5<br/>~2.5GB/GPU"]
    DIT -.->|"dit_fsdp"| DIT_SHARD["Sharded DiT<br/>~3.5GB/GPU"]
    T5 -.->|"t5_cpu"| T5_CPU["T5 on CPU<br/>0GB GPU"]
    DIT -.->|"offload_model"| DIT_OFF["Offloaded DiT<br/>Reduced GPU"]
```

**Solutions**:

1. **Enable Model Offloading** (Single GPU):
   ```bash
   --offload_model True
   ```
   This offloads models to CPU between forward passes. Enabled by default when `world_size == 1`.

2. **Use FSDP** (Multi-GPU):
   ```bash
   torchrun --nproc_per_node=8 generate_dora_lightx2v.py \
       --t5_fsdp --dit_fsdp --ulysses_size 8 \
       --ckpt_dir ...
   ```
   Shards model parameters across GPUs.

3. **Place T5 on CPU**:
   ```bash
   --t5_cpu
   ```
   Moves T5 encoder to CPU, freeing ~20GB GPU memory at the cost of slower encoding.

4. **Reduce Frame Count**:
   ```bash
   --frame_num 33  # Instead of default 81
   ```
   Reduces latent tensor size proportionally.

5. **Use Smaller Resolution**:
   ```bash
   --size 512*288  # Instead of 832*480
   ```

**Sources**: [generate_dora_lightx2v.py:76-80](), [generate_dora_lightx2v.py:92-105](), [generate_dora_lightx2v.py:271-288]()

---

### Memory Fragmentation

**Symptom**: OOM errors that occur inconsistently or after multiple generations

**Cause**: GPU memory fragmentation from repeated allocations/deallocations

**Solution**:
1. Clear CUDA cache between generations:
   ```python
   import torch
   torch.cuda.empty_cache()
   ```

2. Restart the process for long batch jobs

3. Use distributed execution to isolate each generation to a subprocess

**Sources**: General PyTorch memory management

---

## Distributed Execution Errors

### NCCL Initialization Failures

**Error**: `RuntimeError: NCCL error in: /path/to/nccl.cc:XXX, unhandled system error`

**Cause**: Network issues, GPU visibility problems, or version mismatches

**Solution**:

1. **Verify GPU Visibility**:
   ```bash
   # Check GPUs are visible
   nvidia-smi
   echo $CUDA_VISIBLE_DEVICES
   ```

2. **Check NCCL Environment**:
   ```bash
   export NCCL_DEBUG=INFO  # Enable debug logging
   export NCCL_IB_DISABLE=1  # Disable InfiniBand if causing issues
   export NCCL_P2P_DISABLE=1  # Disable P2P if needed
   ```

3. **Verify Process Group Initialization**:
   The initialization at [generate_dora_lightx2v.py:277-281]() requires:
   - `RANK` and `WORLD_SIZE` environment variables set by `torchrun`
   - All processes can reach `master_addr:master_port`
   - Consistent NCCL versions across nodes

**Sources**: [generate_dora_lightx2v.py:275-288]()

---

### Distributed Barrier Deadlocks

**Error**: Process hangs indefinitely, or `RuntimeError: NCCL timeout`

**Cause**: Rank mismatch where some ranks reach a barrier but others don't

**Common Scenarios**:

| Scenario | Problem | Solution |
|----------|---------|----------|
| File I/O | Only rank 0 does I/O, causing timing mismatch | Ensure barriers before/after rank-specific operations |
| Early Exit | One rank exits early due to error | Add error broadcasting to all ranks |
| Conditional Logic | Different code paths per rank | Synchronize before diverging paths |

**Solution**:
Check that all ranks execute the same distributed operations:

```python
# Example: Broadcasting seed to all ranks
if dist.is_initialized():
    base_seed = [args.base_seed] if rank == 0 else [None]
    dist.broadcast_object_list(base_seed, src=0)
    args.base_seed = base_seed[0]
```

**Sources**: [generate_dora_lightx2v.py:312-316]()

---

### FSDP Configuration Errors

**Error**: `AssertionError: t5_fsdp and dit_fsdp are not supported in non-distributed environments.`

**Cause**: Attempting to use FSDP flags without distributed execution

**Solution**:
FSDP requires multi-GPU execution via `torchrun`:

```bash
# Wrong (single process)
python generate_dora_lightx2v.py --t5_fsdp --dit_fsdp

# Correct (distributed)
torchrun --nproc_per_node=8 generate_dora_lightx2v.py --t5_fsdp --dit_fsdp
```

**Sources**: [generate_dora_lightx2v.py:283-285]()

---

### Ulysses Parallelism Mismatches

**Error**: `AssertionError: num_heads=32 cannot be divided evenly by ulysses_size=7`

**Cause**: Ulysses degree must evenly divide the number of attention heads

**Solution**:
For the `t2v-14B` config, valid `--ulysses_size` values must divide the model's `num_heads`. Check the configuration to determine valid values (typically powers of 2: 1, 2, 4, 8).

Additionally:
```bash
# Ensure ulysses_size * ring_size == world_size
--ulysses_size 8 --ring_size 1  # For 8 GPUs
```

**Sources**: [generate_dora_lightx2v.py:306-308](), [generate_dora_lightx2v.py:290-291]()

---

## Model Loading and Generation Errors

### LoRA Not Applied

**Symptom**: Generated videos lack alpha channel or have RGB-only output

**Cause**: RGBA Dora LoRA not loaded or path incorrect

**Solution**:
1. Verify LoRA path is specified:
   ```bash
   --lora_path "path/to/epoch-13-1500.safetensors"
   ```

2. Check LoRA ratio is non-zero:
   ```bash
   --lora_ratio 1.0  # Default 0.8
   ```

3. For ComfyUI, ensure LoRA is applied in the workflow after loading the base model

**Sources**: [readme.md:77-88](), [generate_dora_lightx2v.py:128-136]()

---

### VAE Decode Failures

**Error**: `RuntimeError: Error in VAE decode` or black/corrupted video frames

**Cause**: VAE checkpoint mismatch or incorrect VAE LoRA

**Solution**:

1. **Verify VAE Checkpoint**:
   - CLI: `--vae_lora_checkpoint` must point to `decoder.bin`
   - ComfyUI: Separate RGB and Alpha VAE decoders must be loaded

2. **Check VAE Format**:
   | Format | Usage | Location |
   |--------|-------|----------|
   | `decoder.bin` | CLI unified decoder | For CLI execution |
   | `wan_alpha_2.1_vae_rgb_channel.safetensors` | ComfyUI RGB decoder | `ComfyUI/models/vae/` |
   | `wan_alpha_2.1_vae_alpha_channel.safetensors` | ComfyUI Alpha decoder | `ComfyUI/models/vae/` |

3. **Validate Output**:
   Rendered videos should show checkerboard pattern visible through transparent areas.

**Sources**: [readme.md:71-72](), [readme.md:108-109](), [generate_dora_lightx2v.py:208-262]()

---

### Shape Mismatch Errors

**Error**: `RuntimeError: shape '[X, Y, Z]' is invalid for input of size N`

**Cause**: Resolution or frame count incompatible with model configuration

**Solution**:

1. **Verify Supported Resolutions**:
   Check `SIZE_CONFIGS` for valid `--size` values. Common resolutions:
   - `832*480` (default)
   - `1280*720`
   - `512*288`

2. **Validate Frame Count**:
   ```bash
   --frame_num 81  # Must be 4n+1 (e.g., 33, 49, 81, 129)
   ```
   The constraint comes from the model's temporal architecture.

3. **Check Resolution Compatibility**:
   Some model variants only support specific aspect ratios.

**Sources**: [generate_dora_lightx2v.py:54-64](), [readme.md:76-84]()

---

## Output Quality Issues

### Poor Video Quality

**Symptom**: Blurry, noisy, or low-quality generation

**Diagnostic Decision Tree**:

```mermaid
flowchart TB
    START["Poor Quality Output"]
    
    START --> CHECK_STEPS{"sample_steps<br/>configured?"}
    CHECK_STEPS -->|"4 steps"| CHECK_LIGHTX2V{"LightX2V<br/>loaded?"}
    CHECK_STEPS -->|"50+ steps"| INCREASE_STEPS["Use 50+ steps<br/>without LightX2V"]
    
    CHECK_LIGHTX2V -->|"Yes"| CHECK_CFG{"guide_scale<br/>value?"}
    CHECK_LIGHTX2V -->|"No"| LOAD_LIGHTX2V["Load LightX2V<br/>--lightx2v_path"]
    
    CHECK_CFG -->|"1.0"| GOOD_CFG["Correct for<br/>LightX2V"]
    CHECK_CFG -->|">1.0"| FIX_CFG["Set --sample_guide_scale 1.0"]
    
    GOOD_CFG --> CHECK_PROMPT{"Prompt<br/>well-formatted?"}
    CHECK_PROMPT -->|"No"| FIX_PROMPT["Add: style, shot type,<br/>transparent background"]
    CHECK_PROMPT -->|"Yes"| CHECK_SOLVER{"Solver<br/>type?"}
    
    CHECK_SOLVER -->|"unipc"| TRY_DPM["Try --sample_solver dpm++"]
    CHECK_SOLVER -->|"dpm++"| TRY_UNIPC["Try --sample_solver unipc"]
```

**Solutions**:

1. **For 4-Step Generation** (with LightX2V):
   ```bash
   --sample_steps 4
   --sample_guide_scale 1.0  # Critical: use 1.0, not 5.0
   --lightx2v_path "path/to/lightx2v_lora.safetensors"
   ```

2. **For Standard Generation** (without LightX2V):
   ```bash
   --sample_steps 50
   --sample_guide_scale 5.0
   # Don't specify --lightx2v_path
   ```

3. **Improve Prompt Quality**:
   See [Prompt Engineering](#6) for detailed guidance. Essential components:
   - Mention "transparent background"
   - Specify style (realistic, cartoon, etc.)
   - Include shot type (close-up, medium shot, wide shot)
   - Describe subject clearly

**Sources**: [readme.md:76-97](), [generate_dora_lightx2v.py:157-173]()

---

### Missing or Incorrect Alpha Channel

**Symptom**: Generated video has solid background instead of transparency

**Diagnostic Steps**:

1. **Verify RGBA Dora LoRA is loaded**:
   ```bash
   --lora_path "path/to/epoch-13-1500.safetensors"
   --lora_ratio 1.0
   ```

2. **Check prompt includes transparency instruction**:
   ```
   "This video has a transparent background. [rest of prompt]"
   ```
   Or:
   ```
   "The background of this video is transparent. [rest of prompt]"
   ```

3. **Verify dual VAE decoders are used** (ComfyUI):
   - RGB VAE for color channels
   - Alpha VAE for transparency channel

4. **Inspect output files**:
   - PNG frames should have 4 channels (RGBA)
   - MP4 should show checkerboard through transparent areas

**Sources**: [readme.md:92-97](), [generate_dora_lightx2v.py:374-388]()

---

### Checkerboard Not Visible in Output

**Symptom**: Output video saved but checkerboard background not showing transparency

**Cause**: Alpha channel exists but MP4 codec doesn't support transparency

**Explanation**: 
The MP4 format (H.264 codec) used at [generate_dora_lightx2v.py:333-338]() doesn't preserve alpha channel. The checkerboard is composited for preview purposes only:

```python
# Checkerboard composited with RGBA frames for visualization
video_checkerboard = [blender_background(f, checkerboard) for f in frames]
```

**Solution**:
1. For preview with transparency visualization: Use the `checkerboard.mp4` file
2. For production use with alpha channel: Use the PNG frames in `pngs.zip`
3. The PNG frames preserve full RGBA data for compositing in video editors

**Sources**: [generate_dora_lightx2v.py:242-262](), [generate_dora_lightx2v.py:377-388]()

---

## Debugging Techniques

### Enable Verbose Logging

Add debug output to track execution:

```bash
# Set PyTorch distributed debug
export TORCH_DISTRIBUTED_DEBUG=DETAIL

# Set NCCL debug for communication issues
export NCCL_DEBUG=INFO

# Python logging level (already set to INFO for rank 0)
```

The logging system is configured at [generate_dora_lightx2v.py:196-205]() with INFO level for rank 0 and ERROR level for other ranks.

**Sources**: [generate_dora_lightx2v.py:196-205]()

---

### Isolate Components

Test individual components to identify failure points:

1. **Test T5 Encoding Only**: Comment out DiT sampling and VAE decode
2. **Test Without LoRAs**: Remove `--lora_path` and `--lightx2v_path` to test base model
3. **Test Single Frame**: Set `--frame_num 1` to verify image generation works
4. **Test Without FSDP**: Run single-GPU without `--t5_fsdp` or `--dit_fsdp`

---

### Inspect Intermediate Outputs

Add debugging code to save intermediate tensors:

```python
# After T5 encoding
torch.save(text_embeddings, "text_embeddings.pt")

# After DiT sampling
torch.save(latent, "sampled_latent.pt")

# After VAE decode
torch.save(video_rgb, "decoded_rgb.pt")
torch.save(video_alpha, "decoded_alpha.pt")
```

This helps identify which stage is producing incorrect outputs.

**Sources**: [generate_dora_lightx2v.py:352-362]()

---

## Performance Optimization

### Slow Generation Speed

**Symptom**: Generation takes longer than expected

**Optimization Strategies**:

| Issue | Solution | Expected Speedup |
|-------|----------|------------------|
| Using 50 steps | Add LightX2V LoRA, use 4 steps | 10-12x faster |
| Single GPU | Use multi-GPU with FSDP | Near-linear scaling |
| CPU T5 | Move T5 to GPU if memory allows | 2-3x faster encoding |
| Large resolution | Reduce to 832×480 or lower | Proportional to pixel count |
| Many frames | Reduce frame_num to 33 or 49 | Proportional to frame count |

**Fastest Configuration** (8 GPUs):
```bash
torchrun --nproc_per_node=8 --master_port=29501 generate_dora_lightx2v.py \
    --dit_fsdp --t5_fsdp --ulysses_size 8 \
    --sample_steps 4 --sample_guide_scale 1.0 \
    --lightx2v_path "path/to/lightx2v_lora.safetensors" \
    --size 832*480 --frame_num 81 \
    [other args...]
```

**Sources**: [readme.md:76-89]()

---

### ComfyUI Performance Issues

**Symptom**: ComfyUI workflow runs slower than CLI

**Solutions**:

1. **Reduce Preview Frame Rate**: The custom `SavePNGZIP_and_Preview_RGBA_AnimatedWEBP` node generates animated WebP for preview, which can be slow

2. **Disable Real-time Preview**: Set ComfyUI to execute workflow without UI updates

3. **Use CLI for Batch Jobs**: ComfyUI is optimized for interactive use; use CLI for bulk generation

**Sources**: [readme.md:127-133]()

---

## Quick Reference: Error Messages

| Error Message | Likely Cause | Quick Fix | Details |
|---------------|--------------|-----------|---------|
| `AssertionError: Please specify the checkpoint directory` | Missing `--ckpt_dir` | Add `--ckpt_dir` argument | [Setup Errors](#setup-and-installation-errors) |
| `CUDA out of memory` | Model too large for GPU | Use `--offload_model` or FSDP | [Memory Issues](#memory-issues) |
| `NCCL error` | Distributed communication failure | Check GPU visibility, network | [Distributed Errors](#distributed-execution-errors) |
| `num_heads=X cannot be divided evenly` | Invalid `--ulysses_size` | Use power-of-2 divisor | [Ulysses Errors](#ulysses-parallelism-mismatches) |
| `shape '[X,Y,Z]' is invalid` | Wrong resolution or frame_num | Use supported size, frame_num=4n+1 | [Shape Errors](#shape-mismatch-errors) |
| `FileNotFoundError` | Wrong checkpoint path | Verify all `--*_path` arguments | [Checkpoint Errors](#checkpoint-not-found) |
| Video has no alpha | LoRA not loaded | Check `--lora_path` and prompt | [Alpha Channel Issues](#missing-or-incorrect-alpha-channel) |
| Blurry output | Wrong guide_scale for LightX2V | Use `--sample_guide_scale 1.0` | [Quality Issues](#poor-video-quality) |

**Sources**: [generate_dora_lightx2v.py:29-393](), [readme.md:1-166]()

---

