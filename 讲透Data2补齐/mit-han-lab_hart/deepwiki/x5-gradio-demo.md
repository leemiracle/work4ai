<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/hart · extra page Gradio Demo · fetched 2026-11-22 -->

# Gradio Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app.py](app.py)

</details>



This document explains how to use the interactive Gradio web interface for generating images with HART (Hybrid Autoregressive Transformer). The Gradio demo provides a user-friendly way to interact with the HART model through a browser, allowing users to input text prompts and generate high-quality 1024×1024 images. For command-line usage options, see [Command Line Usage](#2.2.2).

## Overview

The HART Gradio demo creates a simple web interface where users can:
- Enter text prompts to generate images
- Adjust generation parameters (seed, guidance scale)
- View generated images in the browser
- Try predefined example prompts

The demo includes an integrated safety filter that automatically replaces unsafe prompts with a safe default prompt.

```mermaid
graph TD
    User["User"] --> |"Enters text prompt"| UI["Gradio Web Interface"]
    UI --> |"Sends prompt"| Safety["Safety Check\n(ShieldGemma-2B)"]
    Safety --> |"Safe prompt"| TextEnc["Text Encoder\n(Qwen2-VL-1.5B)"]
    Safety --> |"Unsafe prompt"| Default["Default Safe Prompt"]
    Default --> TextEnc
    TextEnc --> |"Text embeddings"| HART["HART Generator"]
    HART --> |"Generated image"| UI
    UI --> |"Displays image"| User
```

Sources: [app.py:51-114](), [README.md:52-59]()

## Setup Requirements

Before running the Gradio demo, you need to install the HART system and download the required models:

1. **HART Model** - The main image generation model
2. **Qwen2-VL-1.5B-Instruct** - Used for text encoding
3. **ShieldGemma-2B** - Used for safety filtering (optional but recommended)

Follow the installation instructions from the main [Installation](#2.1) guide before proceeding.

## Running the Demo

The Gradio demo can be launched using the `app.py` script with the following command:

```bash
python app.py --model_path /path/to/model/llm \
   --text_model_path /path/to/Qwen2 \
   --shield_model_path /path/to/ShieldGemma2B 
```

Important: The `model_path` should point to the `llm` folder within your HART checkpoint directory. For example, if your model is at `checkpoints/hart-0.7b-1024px`, use `--model_path checkpoints/hart-0.7b-1024px/llm`.

### Command-line Arguments

| Argument | Description | Default Value |
|----------|-------------|---------------|
| `--model_path` | Path to the HART model | `"pretrained_models/HART-1024"` |
| `--text_model_path` | Path to the text encoding model | `"Qwen2-VL-1.5B-Instruct"` |
| `--shield_model_path` | Path to the safety model | `"google/shieldgemma-2b"` |
| `--seed` | Default random seed | `42` |
| `--cfg` | Classifier-free guidance scale | `4.5` |
| `--max_token_length` | Maximum token length for text encoding | `300` |
| `--more_smooth` | Enable smoother visual samples | `True` |

Sources: [app.py:117-150]()

## Using the Interface

Once launched, the Gradio interface provides a straightforward way to generate images:

```mermaid
sequenceDiagram
    participant User
    participant Interface as "Gradio Interface"
    participant Backend as "HART Backend"
    
    User->>Interface: Enter text prompt
    User->>Interface: (Optional) Adjust parameters
    User->>Interface: Click "Run" or press Enter
    Interface->>Backend: Send prompt and parameters
    Backend->>Backend: Check prompt safety
    Backend->>Backend: Encode text with Qwen2
    Backend->>Backend: Generate image with HART
    Backend->>Interface: Return generated image
    Interface->>User: Display image
```

Sources: [app.py:184-253]()

### Interface Components

The Gradio demo includes the following UI components:

| Component | Description | Location in Code |
|-----------|-------------|------------------|
| Prompt text input | Main text input for describing the image to generate | [app.py:198-204]() |
| Run button | Initiates the generation process | [app.py:205]() |
| Gallery | Displays the generated image(s) | [app.py:207-212]() |
| Advanced options | Expandable section with additional parameters | [app.py:213]() |
| Seed slider | Controls the random seed for generation | [app.py:214-220]() |
| Randomize seed checkbox | Toggles automatic randomization of seeds | [app.py:221]() |
| Guidance Scale slider | Controls the classifier-free guidance strength | [app.py:223-229]() |
| Examples | Pre-defined prompts that users can try | [app.py:231-237]() |

Sources: [app.py:184-253]()

## Implementation Details

The Gradio demo integrates several components of the HART system to provide a seamless image generation experience:

### Loading Models

When starting the app, three main models are loaded:

1. **HART Model** - The main image generation model loaded from the specified path
2. **Text Model (Qwen2-VL)** - Used to encode text prompts into embeddings for HART
3. **Safety Checker Model (ShieldGemma)** - Used to filter unsafe prompts

```mermaid
graph TD
    subgraph "Model Initialization"
        LoadHART["Load HART Model"]
        LoadText["Load Qwen2-VL Model"]
        LoadSafety["Load ShieldGemma Model"]
    end
    
    subgraph "Generation Pipeline"
        Prompt["User Prompt"] --> SafetyCheck["Check Safety"]
        SafetyCheck --> |"Safe"| TextEncode["Encode Text"]
        SafetyCheck --> |"Unsafe"| DefaultPrompt["Default Prompt: 'A red heart'"]
        DefaultPrompt --> TextEncode
        TextEncode --> GenerateImage["Generate Image"]
        GenerateImage --> DisplayImage["Display Image"]
    end
    
    LoadHART --> GenerateImage
    LoadText --> TextEncode
    LoadSafety --> SafetyCheck
```

Sources: [app.py:151-173]()

### Generation Process

The image generation process follows these steps:

1. **Safety Check** - The prompt is checked for safety using ShieldGemma
2. **Text Encoding** - The safe prompt is encoded using Qwen2-VL
3. **Context Preparation** - The encoded text is prepared for the model
4. **Image Generation** - The HART model generates the image
5. **Post-Processing** - The generated image is processed for display

This is implemented in the `generate()` function which is annotated with `@spaces.GPU(enable_queue=True)` to ensure proper GPU queuing when multiple users access the demo.

Sources: [app.py:51-114]()

## Example Prompts

The demo includes several example prompts that showcase HART's capabilities:

- "melting apple"
- "neon holography crystal cat"
- "A dog that has been meditating all the time"
- "An astronaut riding a horse on the moon, oil painting by Van Gogh."
- "8k uhd A man looks up at the starry sky, lonely and ethereal, Minimalism, Chaotic composition Op Art"
- "Full body shot, a French woman, Photography, French Streets background, backlighting, rim light, Fujifilm."
- "Steampunk makeup, in the style of vray tracing, colorful impasto, uhd image, indonesian art, fine feather details..."

Sources: [app.py:175-183]()

## Safety Filtering

The demo integrates ShieldGemma-2B to filter unsafe prompts. When an unsafe prompt is detected, it's automatically replaced with the safe default prompt "A red heart." This helps ensure that the demo cannot be used to generate harmful or inappropriate content.

The safety check is implemented in the `generate()` function by calling `safety_check.is_dangerous()` with the prompt:

```python
if safety_check.is_dangerous(safety_checker_tokenizer, safety_checker_model, prompt):
    prompt = "A red heart."
```

Sources: [app.py:66-69](), [README.md:43-47]()

## Troubleshooting

- **CPU Warning**: The demo will display a warning if running on CPU as this will likely result in poor performance
- **Path Configuration**: Ensure that model paths point to the correct locations as described in the setup section
- **CUDA Requirements**: The demo requires CUDA for efficient operation

If you encounter issues with the Gradio demo, check that all required models are properly downloaded and that paths are correctly specified in the command-line arguments.

---

