<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/hart · extra page Command Line Usage · fetched 2026-11-22 -->

# Command Line Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides detailed instructions for using HART's command line interface for generating images. The command line tools allow for efficient batch generation without the need for a graphical interface. For using the interactive web interface, see [Gradio Demo](#2.2.1).

## Overview

HART provides a Python script (`sample.py`) that enables image generation from text prompts via command line. This interface supports both single prompt and batch processing modes, with various customization options.

```mermaid
graph TD
    subgraph "Command Line Interface"
        CLI["sample.py"]
    end
    
    subgraph "Core Components"
        TEncoder["Text Encoder\n(Qwen2-VL-1.5B)"]
        Safety["Safety Filter\n(ShieldGemma-2B)"]
        HART["HART Generator"]
    end
    
    Input["User Input\n(Text Prompts)"] --> CLI
    CLI --> Safety
    Safety --> TEncoder
    TEncoder --> HART
    HART --> Output["Generated Images"]
    Output --> OutputDir["Output Directory"]
```

Sources: [README.md:63-84]()

## Basic Usage

### Single Prompt Generation

To generate an image from a single text prompt:

```bash
python sample.py --model_path /path/to/model/llm \
   --text_model_path /path/to/Qwen2-VL-1.5B-Instruct \
   --prompt "YOUR_PROMPT" \
   --sample_folder_dir /path/to/save_dir \
   --shield_model_path /path/to/shieldgemma-2b
```

> **Important**: The `--model_path` should point to the `llm` folder under the HART checkpoint directory. For example, if your model is stored at `checkpoints/hart-0.7b-1024px`, then `model_path` should be `checkpoints/hart-0.7b-1024px/llm`.

Sources: [README.md:65-73]()

### Multiple Prompt Generation

To generate images from multiple prompts:

```bash
python sample.py --model_path /path/to/model/llm \
   --text_model_path /path/to/Qwen2-VL-1.5B-Instruct \
   --prompt_list ["Prompt1", "Prompt2", "Prompt3"] \
   --sample_folder_dir /path/to/save_dir \
   --shield_model_path /path/to/shieldgemma-2b
```

By default, the generated images will be combined into a grid. To save each image separately, add the `--store_separately` flag.

Sources: [README.md:75-84]()

## Command Line Parameters

The following table lists all available parameters for `sample.py`:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `--model_path` | string | Path to the HART model directory (should point to the `llm` folder) | Required |
| `--text_model_path` | string | Path to the Qwen2-VL-1.5B-Instruct model | Required |
| `--prompt` | string | Single text prompt for image generation | Required if not using `--prompt_list` |
| `--prompt_list` | list | List of text prompts for batch image generation | Required if not using `--prompt` |
| `--sample_folder_dir` | string | Directory to save generated images | Required |
| `--shield_model_path` | string | Path to ShieldGemma-2B model for safety filtering | Optional but recommended |
| `--store_separately` | flag | Store each image separately rather than in a grid | False |

Sources: [README.md:65-84]()

## Workflow Diagram

The following diagram illustrates the data flow during command line image generation:

```mermaid
sequenceDiagram
    participant User
    participant Sample as "sample.py"
    participant Safety as "ShieldGemma-2B"
    participant TextEncoder as "Qwen2-VL-1.5B"
    participant HART as "HART Generator"
    participant Filesystem
    
    User->>Sample: Execute with prompt(s)
    
    alt Safety filtering enabled
        Sample->>Safety: Check prompt safety
        Safety-->>Sample: Return safe prompt
    end
    
    Sample->>TextEncoder: Process text prompt
    TextEncoder-->>Sample: Return text embedding
    
    Sample->>HART: Generate image with embedding
    HART-->>Sample: Return generated image
    
    alt Multiple prompts without --store_separately
        Sample->>Sample: Combine images into grid
    end
    
    Sample->>Filesystem: Save image(s) to sample_folder_dir
    Filesystem-->>User: Image(s) available in output directory
```

Sources: [README.md:63-84]()

## Code Architecture

The following diagram shows how the command line parameters map to HART system components:

```mermaid
graph TD
    subgraph "Command Line Parameters"
        ModelPath["--model_path"]
        TextModelPath["--text_model_path"]
        Prompt["--prompt/--prompt_list"]
        ShieldPath["--shield_model_path"]
        OutputDir["--sample_folder_dir"]
        StoreSeparately["--store_separately"]
    end
    
    subgraph "System Components"
        HARTModel["HARTGenerator"]
        TextEncoder["TextEncoder\n(Qwen2-VL)"]
        SafetyFilter["SafetyFilter\n(ShieldGemma)"]
        ImageSaver["ImageSaver"]
    end
    
    ModelPath -->|Initializes| HARTModel
    TextModelPath -->|Initializes| TextEncoder
    ShieldPath -->|Initializes| SafetyFilter
    Prompt -->|Input to| SafetyFilter
    SafetyFilter -->|Filtered prompt| TextEncoder
    TextEncoder -->|Text embedding| HARTModel
    HARTModel -->|Generated image| ImageSaver
    OutputDir -->|Save location| ImageSaver
    StoreSeparately -->|Save mode| ImageSaver
```

Sources: [README.md:65-84]()

## Example Use Cases

### Generating a Nature Scene

```bash
python sample.py --model_path hart-0.7b-1024px/llm \
   --text_model_path Qwen2-VL-1.5B-Instruct \
   --prompt "A serene mountain landscape with a lake reflecting the sunset" \
   --sample_folder_dir ./outputs \
   --shield_model_path shieldgemma-2b
```

### Batch Generation for an Art Project

```bash
python sample.py --model_path hart-0.7b-1024px/llm \
   --text_model_path Qwen2-VL-1.5B-Instruct \
   --prompt_list ["A cubist painting of a city", "An impressionist painting of a garden", "A surrealist painting of dreams"] \
   --sample_folder_dir ./art_project \
   --store_separately \
   --shield_model_path shieldgemma-2b
```

## Safety Considerations

While the `--shield_model_path` parameter is technically optional, it is strongly recommended for filtering out potentially unsafe prompts. HART uses ShieldGemma-2B from Google DeepMind for safety filtering.

Sources: [README.md:40-47]()

## Related Tools

For measuring the performance of HART, you can use the latency profiling tool. For more information on performance benchmarking, see [Benchmarking](#2.2.3).

Sources: [README.md:85-93]()

---

