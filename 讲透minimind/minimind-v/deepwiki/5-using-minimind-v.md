<!-- source: DeepWiki mcp.deepwiki.com · repo jingyaogong/minimind-v · page 5 Using MiniMind-V · fetched 2026-11-26 -->

# Using MiniMind-V

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval_vlm.py](eval_vlm.py)
- [scripts/convert_vlm.py](scripts/convert_vlm.py)
- [scripts/web_demo_vlm.py](scripts/web_demo_vlm.py)

</details>



This page provides practical guidance on how to use MiniMind-V after model training is complete. It covers model variants, hardware requirements, inference setup, evaluation methods, and how to use the web demo interface. For information about training or fine-tuning MiniMind-V, see [Training Pipeline](#3).

## Model Variants and Requirements

MiniMind-V is available in several variants with different parameter sizes to accommodate various hardware constraints. The system supports both native PyTorch weights (`.pth`) and HuggingFace Transformers formats. 

For detailed comparisons of model sizes, hardware requirements, and the conversion workflow (using `scripts/convert_vlm.py`), see **[Model Variants & Requirements](#5.1)**.

### Model Conversion Logic
The `scripts/convert_vlm.py` script facilitates moving between training and deployment formats:
*   `convert_torch2transformers_minimind`: Converts native `MiniMindVLM` weights to a format compatible with `AutoModelForCausalLM` [scripts/convert_vlm.py:16-40]().
*   `convert_transformers2torch`: Reverts Transformers-formatted models back to standard PyTorch state dicts [scripts/convert_vlm.py:43-46]().

Sources: [scripts/convert_vlm.py:16-53]()

## Inference Workflow

The following diagram illustrates the bridge between the high-level inference process and the specific code entities responsible for execution.

### Inference Entity Mapping
```mermaid
flowchart LR
    subgraph "Natural Language Space"
        User["User Prompt"]
        Img["Input Image"]
    end

    subgraph "Code Entity Space (eval_vlm.py)"
        INIT["init_model()"] --> |"returns"| MODEL["MiniMindVLM"]
        PROC["MiniMindVLM.image2tensor()"]
        GEN["model.generate()"]
    end

    User --> GEN
    Img --> PROC
    PROC --> GEN
    INIT --> GEN
    GEN --> |"TextStreamer"| Output["Generated Text"]

    style INIT stroke-dasharray: 5 5
    style GEN stroke-width:2px
```
Sources: [eval_vlm.py:13-28](), [eval_vlm.py:58-73]()

### Running Inference
Inference is primarily handled via `eval_vlm.py`. The script supports loading from both local PyTorch checkpoints and HuggingFace repositories [eval_vlm.py:13-25]().

Key parameters for `eval_vlm.py`:
*   `--load_from`: Path to the model. If it contains "model", the script assumes native PyTorch weights [eval_vlm.py:33]().
*   `--image_dir`: Directory containing images for automated batch evaluation [eval_vlm.py:42]().
*   `--open_thinking`: Enables adaptive thinking mode for reasoning tasks [eval_vlm.py:45]().

Sources: [eval_vlm.py:32-46]()

## Evaluation Methods

MiniMind-V includes automated scripts to evaluate model performance across a directory of images. The `eval_vlm.py` script iterates through supported formats (`.png`, `.jpg`, `.jpeg`, `.bmp`) and generates descriptions based on a predefined prompt [eval_vlm.py:51-54]().

For detailed instructions on CLI arguments and structured evaluation, see **[Evaluation Methods](#5.2)**.

Sources: [eval_vlm.py:50-75]()

## Web Demo Interface

The project provides a sophisticated Gradio-based interface for interactive testing. Unlike the basic CLI, the web demo supports dynamic model switching and real-time streaming.

### Web Demo Component Architecture
```mermaid
flowchart TD
    subgraph "Gradio Interface (scripts/web_demo_vlm.py)"
        DROPDOWN["model_dropdown"]
        CHAT["chatbot"]
        INPUT["MultimodalTextbox"]
    end

    subgraph "Backend Logic"
        SCAN["scan_vlm_models()"]
        LOAD["load_vlm_model()"]
        GEN_FUNC["chat()"]
        STREAM["CustomStreamer"]
    end

    DROPDOWN --> |"triggers"| LOAD
    SCAN --> |"populates"| DROPDOWN
    INPUT --> |"submits to"| GEN_FUNC
    GEN_FUNC --> |"yields tokens"| STREAM
    STREAM --> |"updates"| CHAT

    style LOAD stroke-width:2px
    style GEN_FUNC stroke-width:2px
```
Sources: [scripts/web_demo_vlm.py:22-33](), [scripts/web_demo_vlm.py:36-51](), [scripts/web_demo_vlm.py:66-112]()

### Features
*   **Model Scanning**: Automatically detects compatible models in the base directory [scripts/web_demo_vlm.py:22-33]().
*   **Dynamic Loading**: Switches models at runtime using `AutoModelForCausalLM.from_pretrained` with `trust_remote_code=True` [scripts/web_demo_vlm.py:41]().
*   **Multimodal Input**: Handles both text and image uploads via `gr.MultimodalTextbox` [scripts/web_demo_vlm.py:141]().

For a step-by-step guide on setting up the Gradio server, see **[Web Demo Interface](#5.3)**.

Sources: [scripts/web_demo_vlm.py:135-151]()

## Advanced Usage Tips

### Token Processing
When an image is provided, the system prepends visual tokens to the text prompt. The number of tokens is determined by `model.config.image_token_len` [eval_vlm.py:60](). The `apply_chat_template` is then used to format the conversation for the LLM [eval_vlm.py:61]().

### Performance Optimization
The models are typically loaded in half-precision (`.half()`) to reduce VRAM usage during inference [eval_vlm.py:28](), [scripts/web_demo_vlm.py:46]().

Sources: [eval_vlm.py:28](), [scripts/web_demo_vlm.py:46]()

---

