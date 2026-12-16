<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMOSS/MOSS-TTSD · page 8 Deployment and Configuration · fetched 2026-11-12 -->

# Deployment and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- requirements.txt

</details>



This document provides high-level guidance for deploying MOSS-TTSD in various environments, including hardware requirements, dependency management, performance tuning, and configuration options. This page serves as a central hub for technical infrastructure requirements across different deployment scenarios: local inference, web interface, streaming service, and accelerated SGLang deployment.

For detailed technical specifications, refer to the child pages linked in each section.

## Installation and Dependencies

MOSS-TTSD requires a modern Python environment (3.10+) and a specific stack of machine learning and audio processing libraries. The core dependencies include `torch`, `transformers`, `torchaudio`, and `gradio` for the web interface.

- **Python Version**: 3.12 is recommended for the latest v1.0 release [README.md:82]().
- **Core ML Stack**: Built on `torch==2.9.1+cu128` and `transformers==5.0.0` [requirements.txt:1-3]().
- **Audio Processing**: Relies on `librosa`, `soundfile`, and `torchaudio` for waveform manipulation and I/O [requirements.txt:11-13]().
- **Performance**: `flash-attn` is highly recommended for Linux-based GPU environments to optimize memory and speed [README.md:84]().

For step-by-step setup instructions and a complete list of required packages, see **[Installation and Dependencies](#8.1)**.

**Sources:** [README.md:82-85](), [requirements.txt:1-15]()

## Hardware Requirements and Performance

MOSS-TTSD v1.0 is designed for extreme long-context modeling, supporting up to 60 minutes of coherent audio in a single session [README.md:41](). This capability places specific demands on hardware, particularly VRAM.

### Hardware-Software Interaction

The following diagram illustrates how the system interfaces with hardware through different attention implementations and precision modes.

**Diagram: Hardware Interface and Execution Logic**

```mermaid
graph TD
    subgraph "Hardware Layer"
        GPU["NVIDIA GPU (CUDA)"]
        CPU["System CPU"]
    end

    subgraph "Execution Backend"
        BF16["bf16 Precision"]
        FP32["fp32 Precision"]
        FLASH["flash_attention_2"]
        SDPA["SDPA (Scaled Dot Product)"]
        EAGER["Eager Implementation"]
    end

    subgraph "Code Entities"
        MODEL["MossTTSDelay"]
        PROC["AutoProcessor"]
        RES_ATTN["resolve_attn_implementation"]
    end

    GPU --> BF16
    CPU --> FP32
    BF16 --> FLASH
    BF16 --> SDPA
    FP32 --> EAGER
    
    FLASH --> MODEL
    SDPA --> MODEL
    EAGER --> MODEL
    
    MODEL --> RES_ATTN
```

- **VRAM Requirements**: Scaling is roughly linear based on context length. For v1.0, 60-minute sessions require significant VRAM, typically necessitating high-end data center GPUs (e.g., A100/H100).
- **Attention Backends**: The system dynamically selects between `flash_attention_2`, `sdpa`, and `eager` based on available hardware and installed packages [README.md:106-110]().

For detailed VRAM formulas and performance tuning tips, see **[Hardware Requirements and Performance](#8.2)**.

**Sources:** [README.md:41](), [README.md:101-110]()

## Configuration Files and Parameters

The behavior of MOSS-TTSD is governed by several configuration files that define model architecture, processing logic, and generation sampling strategies.

- **Generation Config**: Controls the "creativity" and stability of the output via parameters like `temperature`, `top_p`, and `repetition_penalty`.
- **Processor Config**: Defines how text is normalized and how audio is tokenized by the `MOSS-Audio-Tokenizer` [README.md:102]().
- **Model Fusion**: For high-performance deployment, the model can be fused with the codec using `fuse_moss_tts_delay_with_codec.py` to streamline the inference pipeline.

For a full breakdown of parameter priority chains and configuration schemas, see **[Configuration Files and Parameters](#8.3)**.

**Sources:** [README.md:101-112]()

## Development Workflow

The MOSS-TTSD project maintains high code quality standards through automated linting and pre-commit hooks.

### Code Quality and Integration

**Diagram: Development and CI Workflow**

```mermaid
graph LR
    subgraph "Local Development"
        PRE["pre-commit hooks"]
        LINT_LOC["Local Linting"]
    end

    subgraph "GitHub Actions"
        LINT_YAML["lint.yaml"]
        CI_CHECK["CI Quality Check"]
    end

    subgraph "Codebase"
        MOD_AST["MossTTSDelay"]
        PROC_AST["MossTTSDelayWithCodecProcessor"]
    end

    PRE --> LINT_LOC
    LINT_LOC --> LINT_YAML
    LINT_YAML --> CI_CHECK
    CI_CHECK --> MOD_AST
    CI_CHECK --> PROC_AST
```

- **Linting**: Automated checks are defined in `.github/workflows/lint.yaml`.
- **Pre-commit**: The `.pre-commit-config.yaml` file ensures code adheres to formatting standards before being committed.

For contribution guidelines and setup instructions for the development environment, see **[Development Workflow](#8.4)**.

**Sources:** [README.md:49-57]() (implied by versioning and release history)

---

