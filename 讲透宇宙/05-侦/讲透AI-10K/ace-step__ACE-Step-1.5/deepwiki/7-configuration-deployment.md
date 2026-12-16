<!-- source: DeepWiki mcp.deepwiki.com · repo ace-step/ACE-Step-1.5 · page 7 Configuration & Deployment · fetched 2026-11-19 -->

# 7. Configuration & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/container.yml](.github/workflows/container.yml)
- [Dockerfile](Dockerfile)
- [Dockerfile.jetson](Dockerfile.jetson)
- [README.md](README.md)
- [acestep/core/generation/handler/memory_utils.py](acestep/core/generation/handler/memory_utils.py)
- [acestep/gpu_config.py](acestep/gpu_config.py)
- [acestep/ui/gradio/api/api_routes.py](acestep/ui/gradio/api/api_routes.py)
- [docker-compose.jetson.yml](docker-compose.jetson.yml)
- [docker-compose.yml](docker-compose.yml)
- [docs/.vitepress/config.mts](docs/.vitepress/config.mts)
- [docs/en/INSTALL.md](docs/en/INSTALL.md)
- [docs/en/UI_SUPPORT.md](docs/en/UI_SUPPORT.md)
- [docs/ja/INSTALL.md](docs/ja/INSTALL.md)
- [docs/zh/INSTALL.md](docs/zh/INSTALL.md)
- [start_api_server_rocm.bat](start_api_server_rocm.bat)

</details>





This page provides a high-level guide to system configuration, hardware adaptation, and deployment strategies for ACE-Step 1.5. The system is designed to be "hardware-aware," automatically scaling its features—such as the 5Hz Language Model (LM) and diffusion optimizations—based on detected VRAM and platform capabilities.

For detailed procedures, refer to the child pages:
*   [Environment Variables](#7.1) — Reference for all `.env` and system variables.
*   [GPU Configuration & Auto-Detection](#7.2) — Details on the tier system and VRAM optimization.
*   [Platform-Specific Setup](#7.3) — Guides for CUDA, ROCm, MLX (Apple), and Intel XPU.
*   [Model Selection Guide](#7.4) — Choosing DiT and LM variants based on hardware.

---

## Configuration Architecture

ACE-Step 1.5 utilizes a layered configuration system where explicit user intent (CLI/Env) overrides automated hardware detection. The system supports multiple entry points including a Gradio Web UI, a REST API server, and a CLI wizard.

### Configuration Resolution Flow
The following diagram illustrates how the system transitions from environment detection to the initialization of code entities like `AceStepHandler`.

```mermaid
graph TD
    subgraph "Input_Layer"
        CLI["cli.py / sys.argv"]
        DotEnv[".env File / dotenv"]
        Scripts["Launch Scripts (.bat/.sh)"]
    end

    subgraph "Logic_Layer_gpu_config_py"
        Detect["get_gpu_memory_gb<br/>[acestep/gpu_config.py:422-581]"]
        Tier["get_gpu_tier<br/>[acestep/gpu_config.py:689-722]"]
        Config["get_gpu_config<br/>[acestep/gpu_config.py:725-799]"]
    end

    subgraph "Code_Entity_Space"
        Handler["AceStepHandler<br/>[acestep/handler.py]"]
        Init["initialize_service<br/>[acestep/core/generation/handler/init_service_orchestrator.py:48-182]"]
        LLM["LLMHandler<br/>[acestep/llm_inference.py]"]
    end

    CLI --> Detect
    DotEnv --> Detect
    Scripts --> DotEnv
    Detect --> Tier
    Tier --> Config
    Config --> Init
    Init --> Handler
    Init --> LLM
```

Sources: `acestep/gpu_config.py:422-799`(), `acestep/core/generation/handler/init_service_orchestrator.py:48-182`(), `docs/en/INSTALL.md:83-114`()

---

## GPU Tiers & Auto-Detection

The system categorizes hardware into "Tiers" based on available VRAM. This determines whether the 5Hz LM is enabled by default and which model sizes (0.6B, 1.7B, or 4B) are recommended. The `VRAM_AUTO_OFFLOAD_THRESHOLD_GB` is set to 20.0GB, above which the system attempts to keep all models in VRAM simultaneously [acestep/gpu_config.py:34-36]().

| Tier | VRAM | Default LM | Optimization |
| :--- | :--- | :--- | :--- |
| **Low** | < 6GB | Disabled | DiT-only mode, forced offloading |
| **Medium** | 6-12GB | 0.6B | CPU Offloading enabled [acestep/gpu_config.py:160-164]() |
| **High** | 12-20GB | 1.7B | Partial Offloading, 16GB tolerance applied [acestep/gpu_config.py:31-32]() |
| **XL/Ultra**| 20GB+ | 4B | `auto_offload` disabled, `xl` model support [acestep/gpu_config.py:148-152]() |

**VRAM Simulation:** For testing, you can force a specific memory profile using `MAX_CUDA_VRAM`, `MAX_MPS_VRAM`, or `MAX_XPU_VRAM` environment variables [acestep/gpu_config.py:24-27]().

For details, see [GPU Configuration & Auto-Detection](#7.2).

Sources: `acestep/gpu_config.py:24-36`(), `acestep/gpu_config.py:148-182`(), `acestep/gpu_config.py:689-722`()

---

## Platform-Specific Deployment

ACE-Step 1.5 supports diverse backends including NVIDIA (CUDA), AMD (ROCm), Apple Silicon (MLX), and Intel (XPU).

### Hardware to Backend Mapping
This diagram bridges physical hardware platforms to the specific code modules and third-party integrations used for inference.

```mermaid
graph LR
    subgraph "Hardware_Platforms"
        NVIDIA["NVIDIA GPU<br/>(Compute >= 7.0)"]
        AMD["AMD GPU<br/>(ROCm/HIP)"]
        Apple["Apple Silicon<br/>(M1/M2/M3/M4)"]
        Intel["Intel XPU<br/>(Ultra/Arc)"]
    end

    subgraph "Backend_Entities"
        VLLM["nano-vllm<br/>[acestep/third_parts/nano-vllm]"]
        MLX_B["MLX Backend<br/>[acestep/third_parts/mlx_lm]"]
        PT["PyTorch Eager<br/>(torch.nn.Module)"]
    end

    subgraph "Optimizations"
        FA2["Flash Attention 2<br/>(In nano-vllm)"]
        AO["torchao (Quantization)<br/>[acestep/core/generation/handler/init_service_loader.py:92-114]"]
    end

    NVIDIA --> VLLM
    VLLM --> FA2
    AMD --> PT
    Apple --> MLX_B
    Intel --> PT
    PT --> AO
```

*   **NVIDIA:** Uses `nano-vllm` for LLM acceleration. Legacy GPUs (Pre-Volta, Capability < 7) are detected to avoid incompatible defaults [acestep/gpu_config.py:136-139]().
*   **Apple Silicon:** Automatically switches to the `mlx` backend for native ARM64 acceleration [acestep/gpu_config.py:44-58]().
*   **AMD ROCm:** Requires `ACESTEP_LM_BACKEND=pt` as `nano-vllm` is currently CUDA-only. It uses `MIOPEN_FIND_MODE=FAST` to prevent VAE decoding hangs [start_api_server_rocm.bat:9-22]().
*   **CPU-Only:** The system can run in CPU-only mode, though performance will be significantly reduced. This is typically used for development or environments without compatible GPUs.

For details, see [Platform-Specific Setup](#7.3).

Sources: `acestep/gpu_config.py:42-139`(), `start_api_server_rocm.bat:9-22`(), `docs/en/INSTALL.md:133-151`()

---

## Model Selection & Initialization

The `initialize_service` method in `InitServiceOrchestratorMixin` is the central entry point for loading model weights. It orchestrates several specialized mixins:
1.  **Downloading**: `ModelDownloader` fetches weights from HuggingFace or ModelScope [acestep/model_downloader.py:214-220]().
2.  **Memory Management**: `MemoryUtilsMixin` calculates optimal `VAE_DECODE_CHUNK_SIZE` based on free VRAM to prevent OOM during the final audio synthesis step [acestep/core/generation/handler/memory_utils.py:81-116]().
3.  **Offloading**: `InitServiceOffloadContextMixin` manages the movement of the DiT, VAE, and LM between GPU and system RAM [acestep/core/generation/handler/init_service.py:8-22]().

For details, see [Model Selection Guide](#7.4).

Sources: `acestep/core/generation/handler/init_service_orchestrator.py:48-182`(), `acestep/core/generation/handler/memory_utils.py:81-116`(), `acestep/model_downloader.py:1-220`()

---

