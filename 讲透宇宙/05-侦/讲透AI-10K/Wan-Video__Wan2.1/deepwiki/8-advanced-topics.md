<!-- source: DeepWiki mcp.deepwiki.com · repo Wan-Video/Wan2.1 · page 8 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wan/distributed/fsdp.py](wan/distributed/fsdp.py)
- [wan/distributed/xdit_context_parallel.py](wan/distributed/xdit_context_parallel.py)
- [wan/text2video.py](wan/text2video.py)

</details>



This document covers advanced features and techniques in Wan2.1 for power users and developers who need to optimize performance, distribute workloads across multiple GPUs, or fine-tune generation parameters. For basic usage instructions, see [Overview](#1) and [Quickstart](#1.2). For model architecture details, see [Architecture](#2).

## 6.1 Distributed Processing

Wan2.1 supports sophisticated distributed processing techniques that enable efficient multi-GPU inference, which is particularly valuable for the 14B parameter models.

### FSDP (Fully Sharded Data Parallel)

Fully Sharded Data Parallel is a PyTorch feature that shards model parameters, gradients, and optimizer states across data parallel workers. In Wan2.1, FSDP can be applied to both the T5 encoder and DiT components.

```mermaid
flowchart TD
    subgraph "Single GPU Setup"
        M1["Full Model<br>Parameters"]
    end

    subgraph "FSDP Setup"
        S1["GPU 1<br>Model Shard 1"]
        S2["GPU 2<br>Model Shard 2"]
        S3["GPU 3<br>Model Shard 3"]
        S4["GPU N<br>Model Shard N"]
    end

    M1 --> S1
    M1 --> S2
    M1 --> S3
    M1 --> S4

    S1 <--> S2
    S2 <--> S3
    S3 <--> S4

    style S1 fill:white,stroke:black
    style S2 fill:white,stroke:black
    style S3 fill:white,stroke:black
    style S4 fill:white,stroke:black
    style M1 fill:white,stroke:black
```

To use FSDP in Wan2.1, the following command-line parameters can be used:

- `--t5_fsdp`: Enable FSDP for the T5 encoder model
- `--dit_fsdp`: Enable FSDP for the DiT model

Example usage:

```bash
torchrun --nproc_per_node=8 generate.py --task t2v-14B --size 1280*720 --ckpt_dir ./Wan2.1-T2V-14B --dit_fsdp --t5_fsdp --prompt "Your prompt here"
```

Sources: [generate.py:125-138]()

### Ulysses Strategy Parallelism (USP)

Wan2.1 implements [Ulysses Strategy](https://arxiv.org/abs/2309.14509) for parallel processing in DiT. This technique partitions the attention heads across multiple GPUs, enabling efficient scaling.

```mermaid
flowchart TD
    subgraph "Ulysses Strategy"
        Input["Input Tensor"] --> Split["Split Across<br>Attention Dimension"]
        Split --> GP1["GPU 1<br>Heads 1-10"]
        Split --> GP2["GPU 2<br>Heads 11-20"]
        Split --> GP3["GPU 3<br>Heads 21-30"]
        Split --> GP4["GPU 4<br>Heads 31-40"]
        
        GP1 --> Gather["Gather Results"]
        GP2 --> Gather
        GP3 --> Gather
        GP4 --> Gather
        
        Gather --> Output["Output Tensor"]
    end

    style Input fill:white,stroke:black
    style Split fill:white,stroke:black
    style GP1 fill:white,stroke:black
    style GP2 fill:white,stroke:black
    style GP3 fill:white,stroke:black
    style GP4 fill:white,stroke:black
    style Gather fill:white,stroke:black
    style Output fill:white,stroke:black
```

Key considerations for using Ulysses Strategy:

- The number of attention heads must be divisible by the `ulysses_size`
- For the 14B model with 40 heads, valid ulysses_size values are: 1, 2, 4, 5, 8, 10, 20, 40
- For the 1.3B model with 12 heads, valid ulysses_size values are: 1, 2, 3, 4, 6, 12

Example configuration:
```bash
torchrun --nproc_per_node=8 generate.py --task t2v-14B --size 1280*720 --ckpt_dir ./Wan2.1-T2V-14B --ulysses_size 8 --prompt "Your prompt here"
```

Sources: [generate.py:114-118](), [generate.py:254-266](), [generate.py:282-283]()

### Ring Strategy Parallelism

[Ring Strategy](https://arxiv.org/abs/2310.01889) is an alternative to Ulysses that partitions the sequence length dimension across GPUs. This is particularly useful for long sequences.

```mermaid
flowchart TD
    subgraph "Ring Strategy"
        Input1["Input Sequence"] --> Split1["Split Sequence<br>Across GPUs"]
        Split1 --> RS1["GPU 1<br>Tokens 1-20"]
        Split1 --> RS2["GPU 2<br>Tokens 21-40"]
        Split1 --> RS3["GPU 3<br>Tokens 41-60"]
        Split1 --> RS4["GPU 4<br>Tokens 61-80"]
        
        RS1 --> Gather1["Gather Results"]
        RS2 --> Gather1
        RS3 --> Gather1
        RS4 --> Gather1
        
        Gather1 --> Output1["Output Sequence"]
    end

    style Input1 fill:white,stroke:black
    style Split1 fill:white,stroke:black
    style RS1 fill:white,stroke:black
    style RS2 fill:white,stroke:black
    style RS3 fill:white,stroke:black
    style RS4 fill:white,stroke:black
    style Gather1 fill:white,stroke:black
    style Output1 fill:white,stroke:black
```

Key considerations for Ring Strategy:

- The sequence length must be divisible by the `ring_size`
- For a standard 81-frame video (as used in Wan2.1), valid ring_size values include: 1, 3, 9, 27, 81

Example configuration:
```bash
torchrun --nproc_per_node=9 generate.py --task t2v-14B --size 1280*720 --ckpt_dir ./Wan2.1-T2V-14B --ring_size 9 --prompt "Your prompt here"
```

Sources: [generate.py:119-123](), [generate.py:254-266]()

### Combining Strategies

Wan2.1 allows combining both Ulysses and Ring strategies for maximum parallelism. The total number of GPUs used must equal `ulysses_size` × `ring_size`.

```mermaid
flowchart TD
    subgraph "Combined Parallelism (ulysses_size=4, ring_size=2)"
        Inp["Input"] --> Split["Split by Head & Sequence"]
        Split --> G1["GPU 1<br>Heads 1-10<br>Tokens 1-40"]
        Split --> G2["GPU 2<br>Heads 1-10<br>Tokens 41-80"]
        Split --> G3["GPU 3<br>Heads 11-20<br>Tokens 1-40"]
        Split --> G4["GPU 4<br>Heads 11-20<br>Tokens 41-80"]
        Split --> G5["GPU 5<br>Heads 21-30<br>Tokens 1-40"]
        Split --> G6["GPU 6<br>Heads 21-30<br>Tokens 41-80"]
        Split --> G7["GPU 7<br>Heads 31-40<br>Tokens 1-40"]
        Split --> G8["GPU 8<br>Heads 31-40<br>Tokens 41-80"]
        
        G1 --> Gather1["Gather Results"]
        G2 --> Gather1
        G3 --> Gather1
        G4 --> Gather1
        G5 --> Gather1
        G6 --> Gather1
        G7 --> Gather1
        G8 --> Gather1
        
        Gather1 --> Outp["Output"]
    end

    style Inp fill:white,stroke:black
    style Split fill:white,stroke:black
    style G1 fill:white,stroke:black
    style G2 fill:white,stroke:black
    style G3 fill:white,stroke:black
    style G4 fill:white,stroke:black
    style G5 fill:white,stroke:black
    style G6 fill:white,stroke:black
    style G7 fill:white,stroke:black
    style G8 fill:white,stroke:black
    style Gather1 fill:white,stroke:black
    style Outp fill:white,stroke:black
```

Example combined configuration:
```bash
torchrun --nproc_per_node=8 generate.py --task t2v-14B --size 1280*720 --ckpt_dir ./Wan2.1-T2V-14B --ulysses_size 4 --ring_size 2 --prompt "Your prompt here"
```

Sources: [generate.py:255-266]()

## 6.2 Memory Optimization

Wan2.1 provides several approaches to reduce GPU memory usage, allowing inference on consumer-grade hardware.

### Model Offloading

The model offloading feature moves model parameters to CPU after each forward pass, significantly reducing GPU memory requirements at the cost of increased generation time.

```mermaid
sequenceDiagram
    participant GPU
    participant CPU
    participant RAM

    Note over GPU,RAM: Model Offloading Workflow
    
    CPU->>GPU: Load model parameters
    Note over GPU: Execute forward pass
    GPU->>CPU: Offload model parameters
    Note over CPU: Store parameters in RAM
    Note over GPU: Only keep activations in GPU
    Note over GPU: Process next batch
    
    CPU->>GPU: Reload model parameters 
    Note over GPU: Execute forward pass
    GPU->>CPU: Offload model parameters
```

Enable model offloading with the `--offload_model True` parameter:

```bash
python generate.py --task t2v-1.3B --size 832*480 --ckpt_dir ./Wan2.1-T2V-1.3B --offload_model True --prompt "Your prompt here"
```

Sources: [generate.py:109-113](), [generate.py:236-239]()

### T5 CPU Offloading

For specialized memory optimization, Wan2.1 allows placing the T5 encoder model entirely on CPU, which is useful since text encoding is only performed once at the beginning of generation.

```mermaid
flowchart TD
    subgraph "Memory Usage With T5 Offloading"
        CPU["CPU Memory Space"] --- T5["T5 Encoder<br>(Text Encoding)"]
        GPU["GPU Memory Space"] --- DiT["DiT Model<br>(Diffusion Process)"]
        GPU --- VAE["WanVAE<br>(Decoding)"]
        T5 -- "encoded_text" --> DiT
        DiT -- "latents" --> VAE
    end

    style CPU fill:white,stroke:black
    style GPU fill:white,stroke:black
    style T5 fill:white,stroke:black
    style DiT fill:white,stroke:black
    style VAE fill:white,stroke:black
```

Enable T5 CPU offloading with the `--t5_cpu` parameter:

```bash
python generate.py --task t2v-1.3B --size 832*480 --ckpt_dir ./Wan2.1-T2V-1.3B --t5_cpu --prompt "Your prompt here"
```

Sources: [generate.py:130-133]()

### Memory Optimization Comparison

The following table shows approximate memory usage for different optimization techniques on the T2V-1.3B model (480P resolution):

| Optimization Technique              | Approx. VRAM Usage | Generation Time | Comments |
|-------------------------------------|---------------------|-----------------|----------|
| No optimization                     | 16 GB               | 1x              | Requires high-end GPU |
| With `--t5_cpu`                     | 12 GB               | 1.1x            | Minimal impact on speed |
| With `--offload_model True`         | 8 GB                | 2x              | Significant slowdown |
| With `--t5_cpu --offload_model True`| 8 GB                | 2x              | Most memory-efficient option |
| With 8-GPU FSDP                     | 5-6 GB per GPU      | 0.3x            | Fastest option |

Sources: [README.md:497-512]()

## 6.3 Advanced Sampling Configuration

Wan2.1 provides several parameters to customize the sampling process for different quality and performance trade-offs.

### Sampling Solvers

Wan2.1 supports two different sampling solvers:

1. **UniPC** (default): The Uni Predictor-Corrector method, generally produces higher quality results
2. **DPM++**: An alternative solver that may produce different results for certain prompts

```mermaid
flowchart TD
    subgraph "Sampling Solvers"
        Input["Noise Input"] --> Solver{"--sample_solver"}
        Solver -- "unipc" --> UniPC["UniPC Solver<br>UniPCMultistepScheduler"]
        Solver -- "dpm++" --> DPMpp["DPM++ Solver<br>DPMSolverMultistepScheduler"]
        
        UniPC --> Output["Generated Output"]
        DPMpp --> Output
    end

    style Input fill:white,stroke:black
    style Solver fill:white,stroke:black
    style UniPC fill:white,stroke:black
    style DPMpp fill:white,stroke:black
    style Output fill:white,stroke:black
```

Select a solver using the `--sample_solver` parameter:

```bash
python generate.py --task t2v-14B --size 1280*720 --ckpt_dir ./Wan2.1-T2V-14B --sample_solver dpm++ --prompt "Your prompt here"
```

Sources: [generate.py:192-196]()

### Sampling Steps and Shift

The number of sampling steps and sampling shift parameters significantly affect the generation quality and speed:

- `--sample_steps`: Controls the number of denoising steps (default: 50 for T2V, 40 for I2V)
- `--sample_shift`: A flow matching scheduler parameter that affects temporal coherence (default: 5.0 for 720P, 3.0 for 480P, 16 for FLF2V)

```mermaid
flowchart LR
    subgraph "Sampling Configuration Impact"
        SampSteps["--sample_steps (40-50)"] --> QualityVsSpeed["Quality vs. Speed"]
        SampShift["--sample_shift (3.0-16.0)"] --> TemporalCoherence["Temporal Coherence"]
    end

    style SampSteps fill:white,stroke:black
    style SampShift fill:white,stroke:black
    style QualityVsSpeed fill:white,stroke:black
    style TemporalCoherence fill:white,stroke:black
```

Customizing sampling parameters:

```bash
python generate.py --task t2v-14B --size 1280*720 --ckpt_dir ./Wan2.1-T2V-14B --sample_steps 60 --sample_shift 4.5 --prompt "Your prompt here"
```

Sources: [generate.py:197-204](), [generate.py:54-62]()

### Guidance Scale

The classifier-free guidance scale (`--sample_guide_scale`) controls how closely the generation follows the prompt. Higher values adhere more strictly to the prompt but may produce less natural results.

```mermaid
flowchart LR
    subgraph "Guidance Scale Effect"
        Low["Low Scale (1-3)"] --> Creative["More Creative<br>Less Prompt Adherence"]
        Medium["Medium Scale (4-6)"] --> Balance["Balanced Results"]
        High["High Scale (7-10)"] --> Adherence["Strong Prompt Adherence<br>Potential Artifacts"]
    end

    style Low fill:white,stroke:black
    style Medium fill:white,stroke:black
    style High fill:white,stroke:black
    style Creative fill:white,stroke:black
    style Balance fill:white,stroke:black
    style Adherence fill:white,stroke:black
```

Recommended guidance scale settings:
- For T2V-14B: 5.0
- For T2V-1.3B: 6.0
- For I2V models: 5.0

Example usage:
```bash
python generate.py --task t2v-1.3B --size 832*480 --ckpt_dir ./Wan2.1-T2V-1.3B --sample_guide_scale 6.0 --prompt "Your prompt here"
```

Sources: [generate.py:204-208](), [README.md:158-159]()

## 6.4 Pipeline Selection and Resolution

Wan2.1 provides multiple pipelines for different tasks, each with specific resolution support.

### Task and Resolution Matrix

The following table shows the supported resolutions for each task:

| Task      | Model              | 480P Support | 720P Support | Notes                                |
|-----------|--------------------|--------------|--------------|------------------------------------- |
| t2v-14B   | Wan2.1-T2V-14B     | ✓            | ✓            | Full resolution support              |
| t2v-1.3B  | Wan2.1-T2V-1.3B    | ✓            | Limited      | 720P less stable, 480P recommended   |
| i2v-14B   | Wan2.1-I2V-14B-720P| ✗            | ✓            | 720P only                            |
| i2v-14B   | Wan2.1-I2V-14B-480P| ✓            | ✗            | 480P only                            |
| flf2v-14B | Wan2.1-FLF2V-14B   | ✗            | ✓            | 720P only                            |

Sources: [README.md:110-139](), [README.md:258-284](), [README.md:383-403]()

### Resolution and Size Selection

For each pipeline, the `--size` parameter determines the output resolution:

```mermaid
flowchart TD
    subgraph "Task Resolution Pipeline"
        Task["Task Selection"] --> ResSupport{"Task-Specific<br>Resolution Support"}
        ResSupport -- "t2v-14B" --> Both14B["832*480 or 1280*720"]
        ResSupport -- "t2v-1.3B" --> T2V13B["832*480 (Recommended)<br>1280*720 (Limited)"]
        ResSupport -- "i2v-14B" --> I2V{"Model Version"}
        I2V -- "I2V-14B-480P" --> I2V480["832*480 Only"]
        I2V -- "I2V-14B-720P" --> I2V720["1280*720 Only"]
        ResSupport -- "flf2v-14B" --> FLF2V["1280*720 Only"]
    end

    style Task fill:white,stroke:black
    style ResSupport fill:white,stroke:black
    style Both14B fill:white,stroke:black
    style T2V13B fill:white,stroke:black
    style I2V fill:white,stroke:black
    style I2V480 fill:white,stroke:black
    style I2V720 fill:white,stroke:black
    style FLF2V fill:white,stroke:black
```

The specific meaning of `--size` varies by task:
- For T2V and T2I: Exact output dimensions 
- For I2V and FLF2V: Total area (maintaining input image aspect ratio)

Sources: [generate.py:85-96](), [README.md:295](), [README.md:413]()

### Custom Frame Count

You can customize the number of frames generated using the `--frame_num` parameter:

- Default for video tasks: 81 frames
- Default for image tasks: 1 frame

For video tasks, the frame count must follow the pattern 4n+1 (e.g., 5, 9, 13, 17, 21, ..., 81, ...)

```bash
python generate.py --task t2v-14B --size 1280*720 --ckpt_dir ./Wan2.1-T2V-14B --frame_num 41 --prompt "Your prompt here"
```

Sources: [generate.py:97-102](), [generate.py:64-66]()

## 6.5 Prompt Engineering

Wan2.1 provides advanced prompt extension capabilities to enhance generation quality.

### Prompt Extension Methods

Two prompt extension methods are available:

1. **DashScope API** (cloud-based): Uses Alibaba Cloud's DashScope service
2. **Local Qwen** (local processing): Uses the Qwen language model locally

```mermaid
flowchart TD
    subgraph "Prompt Extension Workflow"
        Input["User Prompt"] --> ExtMethod{"--prompt_extend_method"}
        
        ExtMethod -- "dashscope" --> DS["DashScopePromptExpander<br>Remote API"]
        ExtMethod -- "local_qwen" --> LQ["QwenPromptExpander<br>Local Model"]
        
        DS --> DSModel["DashScope Models:<br>qwen-plus (T2V)<br>qwen-vl-max (I2V)"]
        LQ --> LQModel["Local Models:<br>Qwen/Qwen2.5-*-Instruct"]
        
        DSModel --> Enhanced["Enhanced Prompt"]
        LQModel --> Enhanced
        
        Enhanced --> Generator["Wan Generation Pipeline"]
    end

    style Input fill:white,stroke:black
    style ExtMethod fill:white,stroke:black
    style DS fill:white,stroke:black
    style LQ fill:white,stroke:black
    style DSModel fill:white,stroke:black
    style LQModel fill:white,stroke:black
    style Enhanced fill:white,stroke:black
    style Generator fill:white,stroke:black
```

Sources: [generate.py:150-170](), [README.md:183-205]()

### Prompt Extension Model Selection

The prompt extension model can be customized using the `--prompt_extend_model` parameter:

For text-to-video tasks:
- `Qwen/Qwen2.5-14B-Instruct`
- `Qwen/Qwen2.5-7B-Instruct`
- `Qwen/Qwen2.5-3B-Instruct`

For image-to-video or first-last-frame-to-video tasks:
- `Qwen/Qwen2.5-VL-7B-Instruct`
- `Qwen/Qwen2.5-VL-3B-Instruct`

Larger models generally provide better extension results but require more memory.

Example usage:
```bash
python generate.py --task i2v-14B --size 1280*720 --ckpt_dir ./Wan2.1-I2V-14B-720P --image examples/i2v_input.JPG --use_prompt_extend --prompt_extend_model Qwen/Qwen2.5-VL-7B-Instruct --prompt "A white cat on a surfboard"
```

Sources: [README.md:195-200]()

### Prompt Extension Target Language

Prompt extension can target either Chinese or English using the `--prompt_extend_target_lang` parameter:

```bash
python generate.py --task t2v-14B --size 1280*720 --ckpt_dir ./Wan2.1-T2V-14B --prompt "Two cats boxing" --use_prompt_extend --prompt_extend_method 'local_qwen' --prompt_extend_target_lang 'zh'
```

For the First-Last-Frame-to-Video (FLF2V) task, Chinese prompts are recommended as the model was primarily trained on Chinese text-video pairs.

Sources: [generate.py:165-170](), [README.md:94-95]()

## 6.6 Advanced Command-Line Options

This section summarizes all advanced command-line options available in Wan2.1.

### Distributed Processing Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--t5_fsdp` | flag | False | Enable FSDP for T5 encoder |
| `--dit_fsdp` | flag | False | Enable FSDP for DiT model |
| `--ulysses_size` | int | 1 | Size of Ulysses parallelism |
| `--ring_size` | int | 1 | Size of Ring attention parallelism |

### Memory Optimization Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--offload_model` | bool | False/True* | Offload model to CPU after forward pass |
| `--t5_cpu` | flag | False | Place T5 encoder on CPU |

*Default is `False` for multi-GPU and `True` for single-GPU

### Sampling Configuration Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--sample_solver` | str | 'unipc' | Sampling solver ('unipc' or 'dpm++') |
| `--sample_steps` | int | 50/40* | Number of sampling steps |
| `--sample_shift` | float | 5.0/3.0/16.0* | Flow matching shift parameter |
| `--sample_guide_scale` | float | 5.0 | Classifier-free guidance scale |

*Depends on task and resolution

### Prompt Extension Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--use_prompt_extend` | flag | False | Enable prompt extension |
| `--prompt_extend_method` | str | 'local_qwen' | Method for prompt extension |
| `--prompt_extend_model` | str | None | Model to use for prompt extension |
| `--prompt_extend_target_lang` | str | 'zh' | Target language for extension |

Sources: [generate.py:80-214]()

## 6.7 Integration with Diffusers

Wan2.1 models are available in the Hugging Face Diffusers library, providing an alternative API for generation.

### Available Models in Diffusers

| Task | Model Name | Resolution |
|------|------------|------------|
| T2V | Wan-AI/Wan2.1-T2V-14B-Diffusers | 480P/720P |
| T2V | Wan-AI/Wan2.1-T2V-1.3B-Diffusers | 480P |
| I2V | Wan-AI/Wan2.1-I2V-14B-720P-Diffusers | 720P |
| I2V | Wan-AI/Wan2.1-I2V-14B-480P-Diffusers | 480P |

Example of using T2V with Diffusers:

```python
import torch
from diffusers.utils import export_to_video
from diffusers import AutoencoderKLWan, WanPipeline
from diffusers.schedulers.scheduling_unipc_multistep import UniPCMultistepScheduler

model_id = "Wan-AI/Wan2.1-T2V-14B-Diffusers"
vae = AutoencoderKLWan.from_pretrained(model_id, subfolder="vae", torch_dtype=torch.float32)
flow_shift = 5.0  # 5.0 for 720P, 3.0 for 480P
scheduler = UniPCMultistepScheduler(
    prediction_type='flow_prediction', 
    use_flow_sigmas=True, 
    num_train_timesteps=1000, 
    flow_shift=flow_shift
)
pipe = WanPipeline.from_pretrained(model_id, vae=vae, torch_dtype=torch.bfloat16)
pipe.scheduler = scheduler
pipe.to("cuda")

# Generate video
output = pipe(
    prompt="Your prompt here",
    negative_prompt="Negative prompt here",
    height=720,
    width=1280,
    num_frames=81,
    guidance_scale=5.0,
).frames[0]
export_to_video(output, "output.mp4", fps=16)
```

Sources: [README.md:208-240](), [README.md:320-361]()

---

