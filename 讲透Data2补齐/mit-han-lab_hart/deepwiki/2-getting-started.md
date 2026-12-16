<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/hart · page 2 Getting Started · fetched 2026-11-22 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app.py](app.py)

</details>



This guide will walk you through the process of setting up and using the HART (Hybrid Autoregressive Transformer) system for visual generation. You'll learn how to install the required dependencies, download pre-trained models, and generate high-quality 1024x1024 images using different interfaces.

For a general introduction to the HART system and its architecture, see [Overview](#1). For detailed technical implementation details, see [Technical Implementation](#3).

## System Requirements

HART is designed to run on GPU-accelerated systems. While a CPU-only setup is possible, it is not recommended for performance reasons.

### Hardware Requirements
- CUDA-compatible GPU with at least 16GB VRAM (recommended)
- Sufficient disk space for model storage (~10GB)

### Software Requirements
- Python 3.10
- CUDA Toolkit
- Git LFS (for downloading models)

Sources: [README.md:15-27]()

## Installation

### 1. Setting Up the Environment

First, clone the repository and set up a dedicated conda environment:

```bash
git clone https://github.com/mit-han-lab/hart
cd hart
conda create -n hart python=3.10
conda activate hart
conda install -c nvidia cuda-toolkit -y
pip install -e .
cd hart/kernels && python setup.py install
```

### 2. Downloading Required Models

HART depends on three main models that need to be downloaded:

#### Text Encoder (Qwen2-VL-1.5B-Instruct)
```bash
git clone https://huggingface.co/mit-han-lab/Qwen2-VL-1.5B-Instruct
```

#### HART Model
```bash
git clone https://huggingface.co/mit-han-lab/hart-0.7b-1024px
```

#### Safety Filter (ShieldGemma-2B)
```bash
git clone https://huggingface.co/google/shieldgemma-2b
```

> **Note**: The safety filter (ShieldGemma-2B) is strongly recommended if you plan to distribute the demo publicly, as it helps filter out unsafe prompts.

Sources: [README.md:15-47]()

## Installation Process Diagram

```mermaid
flowchart TD
    A["Clone HART Repository"] --> B["Create conda Environment"]
    B --> C["Install Dependencies"]
    C --> D["Install CUDA Kernels"]
    
    subgraph "Download Models"
        E["Download Qwen2-VL-1.5B-Instruct\n(Text Encoder)"]
        F["Download HART Model\n(Image Generator)"]
        G["Download ShieldGemma-2B\n(Safety Filter)"]
    end
    
    D --> E
    E --> F
    F --> G
    G --> H["Ready to Use HART"]
```

Sources: [README.md:15-47]()

## System Components

HART consists of several key components that work together to generate images from text prompts:

```mermaid
graph TD
    subgraph "User Interfaces"
        GradioDemo["Gradio Demo\n(app.py)"]
        CLI["Command Line Interface\n(sample.py)"]
        Benchmark["Latency Benchmarking\n(latency_profile.py)"]
    end
    
    subgraph "Core Models"
        TextEncoder["Qwen2-VL-1.5B-Instruct\nText Encoder"]
        HART["HART Generator\n(HARTForT2I)"]
        Safety["ShieldGemma-2B\nSafety Filter"]
    end
    
    User["User"] -->|"Provides text prompt"| GradioDemo
    User -->|"Provides text prompt"| CLI
    User -->|"Runs benchmark"| Benchmark
    
    GradioDemo & CLI -->|"Filters prompt"| Safety
    Safety -->|"Safe prompt"| TextEncoder
    TextEncoder -->|"Encoded text"| HART
    HART -->|"Generated image"| GradioDemo
    HART -->|"Generated image"| CLI
    HART -->|"Performance metrics"| Benchmark
    
    Benchmark --> HART
```

Sources: [README.md:49-93](), [app.py:22-24](), [app.py:152-173]()

## Running HART

HART offers three main interfaces:

1. **Gradio Demo**: An interactive web interface for image generation
2. **Command Line Interface**: For batch generation of images
3. **Latency Benchmarking**: For evaluating the system's performance

### Gradio Demo

The Gradio demo provides an intuitive web interface for generating images from text prompts:

```bash
python app.py --model_path /path/to/model/llm \
   --text_model_path /path/to/Qwen2-VL-1.5B-Instruct \
   --shield_model_path /path/to/shieldgemma-2b
```

> **Important**: For `model_path`, point to the `llm` folder under the pretrained checkpoint. For example, if your model is stored at `checkpoints/hart-0.7b-1024px`, then `model_path` should be `checkpoints/hart-0.7b-1024px/llm`.

Sources: [README.md:51-61](), [app.py:117-255]()

### Command Line Inference

For programmatic image generation, use the command line interface:

#### Single Prompt Generation
```bash
python sample.py --model_path /path/to/model/llm \
   --text_model_path /path/to/Qwen2-VL-1.5B-Instruct \
   --prompt "YOUR_PROMPT" \
   --sample_folder_dir /path/to/save_dir \
   --shield_model_path /path/to/shieldgemma-2b
```

#### Multiple Prompt Generation
```bash
python sample.py --model_path /path/to/model/llm \
   --text_model_path /path/to/Qwen2-VL-1.5B-Instruct \
   --prompt_list "[Prompt1, Prompt2, ..., PromptN]" \
   --sample_folder_dir /path/to/save_dir \
   --shield_model_path /path/to/shieldgemma-2b \
   --store_separately  # Optional: store each image individually
```

Sources: [README.md:63-84]()

### Latency Benchmarking

To evaluate the performance of HART:

```bash
python latency_profile.py --model_path /path/to/model/llm \
   --text_model_path /path/to/Qwen2-VL-1.5B-Instruct
```

Sources: [README.md:86-93]()

## Image Generation Process

The following diagram illustrates the flow of data during image generation with HART:

```mermaid
sequenceDiagram
    participant User
    participant Interface as "Interface (app.py/sample.py)"
    participant Safety as "safety_check (ShieldGemma-2B)"
    participant TextEncoder as "text_model (Qwen2-VL)"
    participant HART as "model (HARTForT2I)"
    participant ImageDecoder as "Image Processing"
    
    User->>Interface: Input text prompt
    Interface->>Safety: Check prompt safety
    
    alt Unsafe prompt
        Safety->>Interface: Replace with safe prompt
    else Safe prompt
        Safety->>Interface: Return original prompt
    end
    
    Interface->>TextEncoder: Encode prompt
    TextEncoder->>Interface: Return context_tensor, position_ids, mask
    Interface->>HART: Call autoregressive_infer_cfg()
    
    HART->>HART: Generate image tokens
    HART->>ImageDecoder: Process raw output
    ImageDecoder->>Interface: Return PIL Image
    Interface->>User: Display generated image
```

Sources: [app.py:44-114]()

## Common Parameters and Options

When running HART, several parameters can be adjusted to control the generation process:

| Parameter | Description | Default | File Reference |
|-----------|-------------|---------|----------------|
| `model_path` | Path to the HART model | - | [app.py:119-124]() |
| `text_model_path` | Path to the text encoder model | - | [app.py:125-129]() |
| `shield_model_path` | Path to the safety filter model | - | [app.py:130-135]() |
| `seed` | Random seed for reproducibility | 42 | [app.py:137]() |
| `cfg` | Classifier-free guidance scale | 4.5 | [app.py:141-143]() |
| `more_smooth` | Enable more visually smooth samples | True | [app.py:144-148]() |
| `max_token_length` | Maximum token length for text encoder | 300 | [app.py:139]() |

Sources: [app.py:117-150](), [README.md:51-93]()

## HART Components and Code Structure

```mermaid
graph LR
    subgraph "User Interfaces"
        app["app.py\nGradio Interface"]
        sample["sample.py\nCLI Interface"]
        latency["latency_profile.py\nBenchmarking"]
    end
    
    subgraph "Core HART Modules"
        HARTForT2I["HARTForT2I\nMain Model Class"]
        encode_prompts["encode_prompts()\nText Encoding"]
        safety_check["safety_check()\nPrompt Safety"]
        autoregressive_infer_cfg["autoregressive_infer_cfg()\nImage Generation"]
    end
    
    app & sample & latency -->|"Import and use"| HARTForT2I
    app & sample -->|"Call"| encode_prompts
    app & sample -->|"Call"| safety_check
    HARTForT2I -->|"Implements"| autoregressive_infer_cfg
```

Sources: [app.py:22-24](), [app.py:65-114]()

## Next Steps

Now that you have HART set up and running, you may want to explore:

- [Architecture](#1.1) for a deeper understanding of HART's hybrid tokenizer approach
- [Features and Capabilities](#1.2) to learn about HART's image quality and computational efficiency
- [Technical Implementation](#3) for details on the core components and CUDA optimizations

Sources: [README.md:1-14]()

---

