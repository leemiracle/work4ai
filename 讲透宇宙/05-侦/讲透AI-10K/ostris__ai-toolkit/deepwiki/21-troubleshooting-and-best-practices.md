<!-- source: DeepWiki mcp.deepwiki.com · repo ostris/ai-toolkit · page 21 Troubleshooting and Best Practices · fetched 2026-11-19 -->

# Troubleshooting and Best Practices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [README.md](README.md)
- [config/examples/train_lora_flux_24gb.yaml](config/examples/train_lora_flux_24gb.yaml)
- [config/examples/train_lora_flux_schnell_24gb.yaml](config/examples/train_lora_flux_schnell_24gb.yaml)
- [extensions_built_in/diffusion_models/__init__.py](extensions_built_in/diffusion_models/__init__.py)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This page provides practical guidance for resolving common issues, optimizing VRAM usage, and achieving stable, high-quality training results with the AI Toolkit. It bridges high-level configuration concepts with specific code behaviors to help technical users debug and tune their training pipelines.

For deep dives into specific optimization areas, refer to the following child pages:
- **[VRAM Optimization Guide](#21.1)** — Detailed settings for quantization (including `convrot` and `nvfp4` backends), memory offloading, and gradient checkpointing to fit large models like FLUX.1, Wan2.1, or MiniMax-H3 on consumer hardware.
- **[Training Stability and Convergence](#21.2)** — Technical guidance on managing loss spikes, selecting learning rates by architecture, and tuning noise schedulers (e.g., Flow Matching and Flow Shifting).
- **[Quality Optimization](#21.3)** — Best practices for dataset preparation, resolution bucketing, caption engineering, and evaluating model output.
- **[Testing and Developer Tooling](#21.4)** — Document the `testing/` directory (model loading, load/save round-trips, bucket dataloader, quantization tests, `stage_profiler`), `scripts/` conversion utilities, and the GitHub issue templates/workflows.

**Sources:** [config/examples/train_lora_flux_24gb.yaml:68-69](), [config/examples/train_lora_flux_schnell_24gb.yaml:69-70]()

---

## System Architecture and Code Mapping

To troubleshoot effectively, it is necessary to understand how high-level training concepts map to specific classes and functions in the codebase.

### Training Lifecycle Mapping

The following diagram associates natural language training phases with the code entities responsible for executing them.

**Training Process Flow:**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Start["Start Training"]
        Load["Load Model & Weights"]
        Data["Prepare Dataset"]
        Loop["Training Loop"]
        Save["Save Checkpoint"]
    end

    subgraph "Code Entity Space"
        Run["run.py"]
        Job["ExtensionJob"]
        Process["SDTrainer"]
        Base["BaseSDTrainProcess"]
        Model["StableDiffusion"]
        Loader["ImageDataset"]
    end

    Start --> Run
    Run --> Job
    Job --> Process
    Load --> Model
    Data --> Loader
    Loop --> Base
    Save --> Base

    Process --"inherits"--> Base
    Base --"calls"--> Model
    Base --"uses"--> Loader
```
**Sources:** [config/examples/train_lora_flux_24gb.yaml:7-8](), [config/examples/train_lora_flux_schnell_24gb.yaml:7-8]()

---

## VRAM Optimization

VRAM management is the most frequent point of failure, especially for large models like FLUX.1 or the 33B MiniMax-H3.

### Memory Management Components

The toolkit uses a combination of quantization, gradient checkpointing, and efficient data handling to enable training on consumer GPUs. The `MemoryManager` and specialized `OstrisModelMixin` adoption facilitate component pooling and hot-swapping.

**Memory Control Diagram:**
```mermaid
graph LR
    subgraph "VRAM Optimization Techniques"
        Quant["Quantization"]
        GradCP["Gradient Checkpointing"]
        Offload["Aggressive Offloading"]
        Cache["Latent Caching"]
    end

    subgraph "Code Implementation"
        QConfig["ModelConfig.quantize"]
        GCPConfig["TrainConfig.gradient_checkpointing"]
        AUnload["AggressiveWanUnloadPipeline"]
        LCache["DatasetConfig.cache_latents_to_disk"]
        V2Mix["OstrisModelMixin"]
    end

    Quant --> QConfig
    Quant --> V2Mix
    GradCP --> GCPConfig
    Offload --> AUnload
    Cache --> LCache
```
**Sources:** [config/examples/train_lora_flux_24gb.yaml:38](), [config/examples/train_lora_flux_24gb.yaml:46](), [config/examples/train_lora_flux_24gb.yaml:68](), [config/examples/train_lora_flux_schnell_24gb.yaml:38](), [config/examples/train_lora_flux_schnell_24gb.yaml:46](), [config/examples/train_lora_flux_schnell_24gb.yaml:69]()

### Quick Fixes for OOM
1.  **Enable Quantization:** Set `model.quantize: true` in your YAML config. The toolkit supports `optimum.quanto` and `torchao` backends, including `fp8` and `int4` types. [config/examples/train_lora_flux_24gb.yaml:68]()
2.  **Gradient Checkpointing:** Set `train.gradient_checkpointing: true` to trade compute for memory. [config/examples/train_lora_flux_24gb.yaml:46]()
3.  **Cache Latents:** Set `cache_latents_to_disk: true` to avoid keeping the VAE in VRAM during training. [config/examples/train_lora_flux_24gb.yaml:38]()
4.  **Low VRAM Mode:** Setting `model.low_vram: true` triggers component unloading. [config/examples/train_lora_flux_24gb.yaml:69]()
5.  **Aggressive Offloading:** For video models like Wan2.1, the `AggressiveWanUnloadPipeline` moves components to CPU between inference steps.

For detailed implementation details, see **[VRAM Optimization Guide](#21.1)**.

**Sources:** [config/examples/train_lora_flux_24gb.yaml:38](), [config/examples/train_lora_flux_24gb.yaml:46](), [config/examples/train_lora_flux_24gb.yaml:68-69](), [config/examples/train_lora_flux_schnell_24gb.yaml:38](), [config/examples/train_lora_flux_schnell_24gb.yaml:46](), [config/examples/train_lora_flux_schnell_24gb.yaml:69-71]()

---

## Training Stability and Convergence

Achieving convergence requires balancing learning rates and noise schedules.

### Common Stability Issues
-   **Loss Spikes:** Often caused by a learning rate that is too high. Learning rates are managed via `train.lr`. [config/examples/train_lora_flux_24gb.yaml:49]()
-   **Divergence:** Can occur if `dtype` is incompatible; `bf16` or `bfloat16` is recommended for modern GPUs to prevent overflow. [config/examples/train_lora_flux_24gb.yaml:63]()
-   **EMA Usage:** Using `ema_config.use_ema: true` helps smooth out learning by maintaining a moving average of weights. [config/examples/train_lora_flux_24gb.yaml:58]()
-   **Scheduler Selection:** Ensure the `noise_scheduler` (e.g., `flowmatch`) matches the architecture. The toolkit supports a wide variety of `diffusers` schedulers. [config/examples/train_lora_flux_24gb.yaml:47]()

For architecture-specific learning rates and scheduler tuning, see **[Training Stability and Convergence](#21.2)**.

**Sources:** [config/examples/train_lora_flux_24gb.yaml:47](), [config/examples/train_lora_flux_24gb.yaml:49](), [config/examples/train_lora_flux_24gb.yaml:58](), [config/examples/train_lora_flux_24gb.yaml:63](), [config/examples/train_lora_flux_schnell_24gb.yaml:47](), [config/examples/train_lora_flux_schnell_24gb.yaml:49](), [config/examples/train_lora_flux_schnell_24gb.yaml:58](), [config/examples/train_lora_flux_schnell_24gb.yaml:63]()

---

## Quality Optimization

High-quality output is a result of dataset hygiene and proper captioning.

### Best Practices
-   **Resolution Bucketing:** The toolkit resizes and buckets images based on `resolution` settings in the dataset configuration. [config/examples/train_lora_flux_24gb.yaml:39]()
-   **Caption Quality:** Use the `caption_ext` and `caption_dropout_rate` settings. The toolkit supports cleaning captions to remove newlines and empty strings. [config/examples/train_lora_flux_24gb.yaml:34-35]()
-   **Trigger Words:** Use `trigger_word` to dynamically inject keywords into prompts during training. [config/examples/train_lora_flux_24gb.yaml:15]()
-   **Sample Monitoring:** Configure `sample_every` in the `sample` section to visually inspect progress. [config/examples/train_lora_flux_24gb.yaml:72]()
-   **Accuracy Recovery Adapters:** When using quantization, the toolkit can apply an `accuracy_recovery_adapter` to mitigate quality loss.

For a full guide on dataset preparation and evaluation, see **[Quality Optimization](#21.3)**.

**Sources:** [config/examples/train_lora_flux_24gb.yaml:15](), [config/examples/train_lora_flux_24gb.yaml:34-35](), [config/examples/train_lora_flux_24gb.yaml:39](), [config/examples/train_lora_flux_24gb.yaml:72](), [config/examples/train_lora_flux_schnell_24gb.yaml:15](), [config/examples/train_lora_flux_schnell_24gb.yaml:34-35](), [config/examples/train_lora_flux_schnell_24gb.yaml:39](), [config/examples/train_lora_flux_schnell_24gb.yaml:72]()

---

## Troubleshooting Checklist

If training fails or produces poor results, verify the following:

| Symptom | Check | Code Reference |
| :--- | :--- | :--- |
| **Immediate Crash** | Check `torch` installation and CUDA availability. | [requirements.txt:2]() |
| **Stuck at 0%** | Verify `folder_path` contains supported formats (jpg, png, webp, mp4). | [config/examples/train_lora_flux_24gb.yaml:33]() |
| **Blurry Samples** | Check if the correct `dtype` is being used for the VAE and model. | [config/examples/train_lora_flux_24gb.yaml:63]() |
| **No Trigger Effect** | Ensure `trigger_word` is defined and present in captions. | [config/examples/train_lora_flux_24gb.yaml:15]() |
| **Noise Artifacts** | Verify if `noise_offset` is applied; it is not supported for video models yet. | |
| **Invalid Latents** | Ensure `latent_space_version` in `FileItemDTO` matches the model architecture. | |
| **Quantization Errors** | Check if `quantize_model` exclude patterns are correctly masking incompatible layers. | [config/examples/train_lora_flux_24gb.yaml:68]() |

**Sources:** [requirements.txt:2](), [config/examples/train_lora_flux_24gb.yaml:15](), [config/examples/train_lora_flux_24gb.yaml:33](), [config/examples/train_lora_flux_24gb.yaml:63](), [config/examples/train_lora_flux_24gb.yaml:68](), [config/examples/train_lora_flux_schnell_24gb.yaml:15](), [config/examples/train_lora_flux_schnell_24gb.yaml:33](), [config/examples/train_lora_flux_schnell_24gb.yaml:63](), [config/examples/train_lora_flux_schnell_24gb.yaml:69]()

---

