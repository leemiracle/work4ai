<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/VoxCPM · page 3 User Interfaces · fetched 2026-11-19 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.py](app.py)
- [src/voxcpm/cli.py](src/voxcpm/cli.py)
- [src/voxcpm/core.py](src/voxcpm/core.py)

</details>



## Purpose and Scope

This page provides an overview of the primary ways to interact with VoxCPM for text-to-speech synthesis, voice design, and voice cloning. VoxCPM offers a high-level Python API for programmatic control, a command-line interface (CLI) for shell-based workflows, a Gradio-based Web Demo for interactive exploration, and high-throughput production serving via Nano-vLLM.

For detailed documentation of each interface:
- **[Python API](#3.1)** — Document `VoxCPM` class, `from_pretrained`, `generate`, `generate_streaming` methods, LoRA API, and parameters.
- **[Command Line Interface](#3.2)** — Document `voxcpm` CLI tool including `design`, `clone`, and `batch` sub-commands.
- **[Web Demo](#3.3)** — Document the Gradio web interface (`app.py`), its generation modes, and ASR integration.
- **[Production Deployment](#3.4)** — Document high-throughput serving via Nano-vLLM-VoxCPM and FastAPI setup.

---

## Interface Architecture

All interfaces act as consumers of the `VoxCPM` orchestration class [src/voxcpm/core.py:14-150](), which manages the lifecycle of the underlying `VoxCPMModel` [src/voxcpm/core.py:74-81]() or `VoxCPM2Model` [src/voxcpm/core.py:66-73]().

### From Natural Language to Code Entities
The following diagram maps high-level user actions to the specific code entities that handle them across the different interfaces.

```mermaid
graph TD
    subgraph "User Interface Layer"
        CLI["voxcpm CLI<br/>(src/voxcpm/cli.py)"]
        WebUI["Gradio App<br/>(app.py)"]
        API["Python Script<br/>(User Code)"]
    end

    subgraph "Orchestration Layer (src/voxcpm/core.py)"
        VoxCPMClass["class VoxCPM"]
        FromPretrained["VoxCPM.from_pretrained()"]
        Generate["VoxCPM.generate()"]
        Stream["VoxCPM.generate_streaming()"]
    end

    subgraph "Model Space (src/voxcpm/model/)"
        V2Model["class VoxCPM2Model"]
        V1Model["class VoxCPMModel"]
        LoRA["class LoRAConfig"]
    end

    CLI --> FromPretrained
    WebUI --> FromPretrained
    API --> FromPretrained

    FromPretrained --> V2Model
    FromPretrained --> V1Model

    CLI -- "sub-commands" --> Generate
    WebUI -- "Generate button" --> Generate
    API -- "method call" --> Generate
    API -- "iterator" --> Stream
    
    API -- "LoRA injection" --> LoRA
```
**Sources:** [src/voxcpm/core.py:14-150](), [src/voxcpm/cli.py:161-202](), [app.py:206-224]()

---

## Interface Comparison

The interfaces provide equivalent core functionality but target different environments and performance requirements.

| Feature | Python API | CLI | Web Demo | Production (Nano-vLLM) |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Entry** | `VoxCPM` class | `voxcpm` command | `python app.py` | `python -m nanovllm` |
| **Best For** | Integration | Automation | Exploration | High Throughput |
| **Voice Design** | Parenthetical prefix | `design` sub-cmd | UI Textbox | API Request |
| **Streaming** | `generate_streaming` | Not supported | Not supported | HTTP Streaming |
| **LoRA Support** | `load_lora_weights` | `--lora-path` | LoRA WebUI | Dynamic Loading |
| **Audio Quality** | Up to 48kHz | Up to 48kHz | Up to 48kHz | Up to 48kHz |

**Sources:** [src/voxcpm/core.py:107-150](), [src/voxcpm/cli.py:170-188](), [app.py:105-125]()

---

## Key Entry Points

### Python API
The `VoxCPM` class in `src/voxcpm/core.py` is the recommended entry point for most developers. It handles model initialization via `from_pretrained` [src/voxcpm/core.py:107-119]() and manages auxiliary tools like the `ZipEnhancer` denoiser [src/voxcpm/core.py:93-96]().

```python
from voxcpm import VoxCPM
# Initialize from Hugging Face or local path
model = VoxCPM.from_pretrained("openbmb/VoxCPM2")
# Generate audio
wav = model.generate(target_text="(gentle voice) Hello world")
```
**Sources:** [src/voxcpm/core.py:14-105](), [src/voxcpm/core.py:107-150]()

### Command Line Interface (CLI)
The CLI in `src/voxcpm/cli.py` provides a "no-code" way to access VoxCPM2 features like **Voice Design** and **Controllable Cloning** directly from the terminal. It uses sub-commands to enforce valid argument combinations [src/voxcpm/cli.py:132-153]().

```bash
# Voice Design Example
voxcpm design --control "A young woman, gentle voice" --text "Hello!" --output out.wav

# Voice Cloning Example (Controllable)
voxcpm clone --reference-audio voice.wav --control "Happy tone" --text "Cloned speech" --output clone.wav
```
**Sources:** [src/voxcpm/cli.py:5-13](), [src/voxcpm/cli.py:68-70](), [src/voxcpm/cli.py:132-153]()

### Web Demo
The `app.py` script launches a Gradio interface [app.py:7-11](). It is particularly useful for **Ultimate Cloning**, where users can upload a reference audio and have the system automatically transcribe it using ASR (via `funasr.AutoModel`) before synthesis [app.py:9-10](), [app.py:128-131]().
**Sources:** [app.py:1-22](), [app.py:126-148]()

### Production Serving
For high-concurrency environments, VoxCPM integrates with **Nano-vLLM**. This interface uses a FastAPI-based HTTP server to provide low-latency, streaming synthesis with significantly improved throughput and concurrent request support.
**Sources:** [src/voxcpm/core.py:99-104]()

---

## Data Flow: Input to Audio

The following diagram bridges the "Natural Language Space" (user inputs) to the "Code Entity Space" (internal processing modules).

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserText["'Hello' (Target Text)"]
        UserDesc["'(Deep voice)' (Instruction)"]
        UserWav["reference.wav (Timbre)"]
    end

    subgraph "Code Entity Space"
        Normalizer["TextNormalizer<br/>(text_normalize.py)"]
        Enhancer["ZipEnhancer<br/>(zipenhancer.py)"]
        LM["VoxCPM2Model<br/>(voxcpm2.py)"]
        DiT["VoxCPMLocDiT<br/>(diffusion.py)"]
        VAE["AudioVAE<br/>(vae.py)"]
    end

    UserText --> Normalizer
    UserDesc --> LM
    UserWav --> Enhancer
    
    Normalizer --> LM
    Enhancer --> DiT
    LM --> DiT
    DiT --> VAE
    VAE --> Output["48kHz Audio"]
```
**Sources:** [src/voxcpm/core.py:61-83](), [src/voxcpm/core.py:93-98](), [app.py:138-141]()

---

