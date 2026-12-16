<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/fastcomposer · page 6 User Interfaces · fetched 2026-11-22 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo/run_gradio.py](demo/run_gradio.py)
- [predict.py](predict.py)

</details>



## Purpose and Scope

This document provides an overview of the three primary user interfaces for interacting with FastComposer: the Gradio web demo, the Cog API interface, and the command-line inference tools. These interfaces provide different access patterns for the same underlying model, enabling interactive experimentation, production deployment, and automated evaluation respectively.

For detailed configuration of model parameters used across these interfaces, see [Configuration System](#7). For information about the underlying pipeline and generation process, see [Pipeline System](#3.2) and [Inference Pipeline](#5.1).

## Overview

FastComposer provides three distinct user interfaces, each optimized for different use cases:

1. **Gradio Web Demo**: An interactive browser-based interface for experimenting with multi-subject image generation
2. **Cog API Interface**: A containerized prediction API for production deployments and external integrations
3. **Command-Line Interface**: Shell scripts for batch inference and automated evaluation workflows

All three interfaces share the same core components and pipeline, ensuring consistent behavior and image quality across different access methods. They differ primarily in their input/output handling, deployment model, and user interaction patterns.

**Sources:** [README.md:1-87](), [demo/run_gradio.py:1-187](), [predict.py:1-285]()

## System Architecture

The following diagram illustrates how the three user interfaces connect to the shared pipeline infrastructure:

```mermaid
graph TB
    subgraph "User Interfaces"
        GradioUI["Gradio Web UI<br/>run_gradio.py<br/>Browser-based"]
        CogAPI["Cog Predictor<br/>predict.py<br/>HTTP API"]
        CLI["CLI Scripts<br/>run_inference.sh<br/>run.py"]
    end
    
    subgraph "Interface Adapters"
        ModelWrapper["ModelWrapper<br/>inference() method"]
        PredictorSetup["Predictor.setup()<br/>Predictor.predict()"]
        CLIRunner["Script execution<br/>parse_args()"]
    end
    
    subgraph "Pipeline Layer"
        ConvertModel["convert_model_to_pipeline()<br/>demo/pipeline.py"]
        SDPipeline["StableDiffusionFastCompposerPipeline<br/>pipeline.py"]
    end
    
    subgraph "Core Components"
        FCModel["FastComposerModel<br/>model.py"]
        UNet["UNet2DConditionModel"]
        TextEnc["Text Encoder + PostFuse"]
        ImgEnc["Image Encoder"]
        Tokenizer["CLIPTokenizer<br/>special token: img"]
    end
    
    subgraph "Outputs"
        GradioOut["Gallery display<br/>PIL Images"]
        CogOut["File paths<br/>/tmp/out_*.png"]
        CLIOut["Saved images<br/>output directories"]
    end
    
    GradioUI --> ModelWrapper
    CogAPI --> PredictorSetup
    CLI --> CLIRunner
    
    ModelWrapper --> ConvertModel
    PredictorSetup --> SDPipeline
    CLIRunner --> ConvertModel
    
    ConvertModel --> SDPipeline
    
    SDPipeline --> FCModel
    FCModel --> UNet
    FCModel --> TextEnc
    FCModel --> ImgEnc
    SDPipeline --> Tokenizer
    
    ModelWrapper --> GradioOut
    PredictorSetup --> CogOut
    CLIRunner --> CLIOut
```

**Sources:** [demo/run_gradio.py:4-86](), [predict.py:22-76](), [README.md:30-50]()

## Interface Comparison

The following table summarizes the key characteristics of each interface:

| Feature | Gradio Web Demo | Cog API Interface | Command-Line Interface |
|---------|----------------|-------------------|------------------------|
| **Entry Point** | `demo/run_gradio.py` | `predict.py` | `scripts/run_inference.sh` |
| **User Interaction** | Web browser UI | HTTP API calls | Shell commands |
| **Input Method** | File upload + form | JSON parameters + file paths | Command-line arguments + config files |
| **Output Format** | Gallery display in browser | File paths to saved images | Directory of saved images |
| **Deployment** | Local server (port 8080) | Docker container via Cog | Direct Python execution |
| **Primary Use Case** | Interactive exploration | Production API, external integrations | Batch processing, evaluation |
| **Concurrency** | Queue-based (via Gradio) | Single prediction per container | Script-level parallelization |
| **Configuration** | UI controls + defaults | Function parameters + defaults | Command-line args + config files |
| **Dependencies** | Gradio library | Cog framework | Accelerate library |
| **Number of Images** | Up to 2 reference images | Up to 2 reference images | Configurable (dataset-based) |

**Sources:** [demo/run_gradio.py:1-187](), [predict.py:1-285](), [README.md:30-66]()

## Gradio Web Demo

The Gradio interface provides an interactive web application accessible through a browser at `http://0.0.0.0:8080`. Users can:

- Upload up to 2 reference subject images (`image1`, `image2`)
- Enter text prompts with special `img` tokens marking subject positions
- Adjust generation parameters via sliders and text inputs
- View generated images in a gallery layout
- Receive real-time error messages about input validation

The interface is implemented through the `ModelWrapper` class [demo/run_gradio.py:13-71]() which wraps the pipeline and provides the `inference()` method. The demo validates that the number of `img` tokens in the prompt matches the number of uploaded images [demo/run_gradio.py:41-49]().

Key parameters exposed in the UI:
- `alpha_`: Controls identity preservation vs. prompt consistency (slider: 0-1)
- `guidance_scale`: Classifier-free guidance strength (slider: 1-10)
- `num_steps`: Number of denoising steps (slider: 1-300)
- `num_images`: Number of images to generate (slider: 1-8)
- `seed`: Random seed for reproducibility (slider: -1 to 1000000)

For detailed usage instructions, see [Gradio Web Demo](#6.1).

**Sources:** [demo/run_gradio.py:13-176](), [README.md:30-36]()

## Cog API Interface

The Cog interface provides a containerized prediction API suitable for production deployments. It implements the Cog `BasePredictor` interface with two key methods:

- `setup()`: Loads the model into memory once during container initialization [predict.py:23-76]()
- `predict()`: Processes individual prediction requests with input validation [predict.py:78-160]()

The predictor loads the FastComposer model checkpoint from `model/fastcomposer/pytorch_model.bin` and constructs a `StableDiffusionFastCompposerPipeline` with all necessary components (UNet, text encoder, image encoder, postfuse module) [predict.py:36-74]().

Input parameters are defined using Cog's `Input` type annotations with validation constraints:
- `image1`: Required first reference image (Path)
- `image2`: Optional second reference image (Path, default=None)
- `prompt`: Text description with `img` tokens (str)
- `alpha`: Identity preservation weight (float, range: 0-1)
- `num_steps`: Denoising steps (int, range: 1-300)
- `num_images_per_prompt`: Number of outputs (int, range: 1-4)
- `guidance_scale`: CFG scale (float, range: 1.5-50)
- `width`, `height`: Output dimensions (int, default: 512)
- `seed`: Random seed (int, optional)

The predictor returns a list of `Path` objects pointing to saved PNG files [predict.py:154-160]().

For deployment details and API usage, see [Cog API Interface](#6.2).

**Sources:** [predict.py:22-161](), [README.md:1-87]()

## Command-Line Interface

The command-line interface provides shell scripts for batch inference and evaluation workflows. Two primary scripts are available:

1. **Batch Inference**: `scripts/run_inference.sh` - Generates images for predefined prompts and subjects
2. **Single Object Evaluation**: `evaluation/single_object/run.py` - Automated quality assessment

Both interfaces use the same underlying pipeline but differ in their orchestration:

```mermaid
graph LR
    ShellScript["run_inference.sh<br/>Environment setup<br/>CUDA config"]
    InferencePy["inference.py<br/>Generation loop"]
    EvalScript["run.py<br/>Test combinations"]
    EvalMetrics["single_object_evaluation.py<br/>Quality metrics"]
    
    Pipeline["convert_model_to_pipeline()<br/>Model loading"]
    
    ShellScript --> InferencePy
    EvalScript --> Pipeline
    InferencePy --> Pipeline
    EvalScript --> EvalMetrics
    
    Pipeline --> Output["Generated images<br/>Saved to disk"]
```

The inference script accepts command-line arguments through `parse_args()` [demo/run_gradio.py:5]() and supports:
- `--finetuned_model_path`: Path to model checkpoint
- `--mixed_precision`: Precision mode (fp16, bf16)
- `--dataset_name`: Dataset directory for batch processing
- `--output_dir`: Directory for saving generated images
- `--seed`: Random seed for reproducibility
- `--num_images_per_prompt`: Number of outputs per prompt

The evaluation interface extends this with additional functionality for generating test combinations and computing quality metrics [README.md:44-50]().

For detailed command-line usage, see [Command Line Interface](#6.3).

**Sources:** [README.md:39-50](), [demo/run_gradio.py:4-6]()

## Common Pipeline Integration

All three interfaces converge on a shared pipeline construction pattern that ensures consistent behavior:

```mermaid
graph TB
    Interface["Any Interface<br/>Gradio / Cog / CLI"]
    
    subgraph "Model Loading"
        LoadArgs["parse_args() or<br/>load_default_args()"]
        LoadCheckpoint["Load pytorch_model.bin<br/>from disk or HuggingFace"]
        CreateModel["FastComposerModel.from_pretrained()"]
    end
    
    subgraph "Pipeline Construction"
        LoadPipeline["StableDiffusionFastCompposerPipeline<br/>.from_pretrained()"]
        SetComponents["Assign components:<br/>unet, text_encoder,<br/>image_encoder, postfuse_module"]
        SetTokenizer["Setup CLIPTokenizer<br/>Add special token: img"]
        SetTransforms["Setup object_transforms:<br/>PadToSquare + Resize"]
    end
    
    subgraph "Inference Execution"
        PrepareInputs["Process reference images<br/>Parse prompt tokens"]
        ValidateInputs["Validate #img tokens<br/>matches #images"]
        RunPipeline["pipeline.__call__()<br/>Delayed conditioning"]
        ReturnImages["Return PIL Images"]
    end
    
    Interface --> LoadArgs
    LoadArgs --> LoadCheckpoint
    LoadCheckpoint --> CreateModel
    CreateModel --> LoadPipeline
    LoadPipeline --> SetComponents
    SetComponents --> SetTokenizer
    SetTokenizer --> SetTransforms
    SetTransforms --> PrepareInputs
    PrepareInputs --> ValidateInputs
    ValidateInputs --> RunPipeline
    RunPipeline --> ReturnImages
```

**Key Shared Components:**

| Component | Type | Purpose |
|-----------|------|---------|
| `FastComposerModel` | Model class | Core model with UNet, encoders, and postfuse module |
| `StableDiffusionFastCompposerPipeline` | Pipeline class | Orchestrates delayed conditioning and generation |
| `CLIPTokenizer` | Tokenizer | Processes prompts with special `img` tokens |
| `PadToSquare` + `Resize` | Transforms | Preprocesses reference images to 224×224 or 256×256 |
| `image_token_id` | int | Token ID for `img` special token |
| `object_transforms` | torch.nn.Sequential | Image preprocessing pipeline |

**Validation Pattern:**

All interfaces validate that the number of `img` tokens in the prompt matches the number of reference images provided:

```
num_subject_in_text = (tokenizer.encode(prompt) == image_token_id).sum()
assert num_subject_in_text == len(reference_images)
```

This validation occurs at [demo/run_gradio.py:41-49](), [predict.py:128-135](), ensuring consistent error handling across interfaces.

**Sources:** [demo/run_gradio.py:13-86](), [predict.py:23-76](), [README.md:1-87]()

## Input Format Specification

All interfaces accept the same logical input format but differ in how users provide these inputs:

### Text Prompts

Prompts must include the special token `img` at positions where reference subjects should appear. The token must come **after** the subject noun:

- Valid: `"A woman img and a man img in the snow"`
- Valid: `"A painting of a man img in the style of Van Gogh"`
- Invalid: `"A img woman and a img man in the snow"` (token before noun)

### Reference Images

- **Number**: 1-2 images (single or multi-subject generation)
- **Order**: Must match the order of `img` tokens in the prompt
- **Format**: PIL Image or file path (depending on interface)
- **Preprocessing**: Automatically padded to square and resized to `object_resolution` (224×224 or 256×256)

### Generation Parameters

Standard parameters across all interfaces:

- `alpha` (or `alpha_`): Range [0, 1], controls identity preservation
- `guidance_scale`: Range [1, 50], controls prompt adherence
- `num_inference_steps` (or `num_steps`): Range [1, 300], typically 50
- `num_images_per_prompt`: Number of output images to generate
- `seed`: Random seed for reproducibility
- `width`, `height`: Output image dimensions (default: 512×512)

**Sources:** [demo/run_gradio.py:106-124](), [predict.py:83-118]()

## Error Handling and Validation

All interfaces implement common validation checks:

1. **Image Upload Validation**: At least one reference image must be provided
   - Gradio: Returns empty gallery with error message [demo/run_gradio.py:38-39]()
   - Cog: Raises assertion error [predict.py:126]()

2. **Token Count Validation**: Number of `img` tokens must match number of images
   - Gradio: Returns error message to UI [demo/run_gradio.py:46-49]()
   - Cog: Raises assertion with descriptive message [predict.py:132-135]()

3. **Seed Handling**: Random seed generation when not specified
   - Gradio: `-1` triggers random seed [demo/run_gradio.py:51-52]()
   - Cog: `None` triggers random seed from OS entropy [predict.py:137-139]()

These consistent validation patterns ensure predictable behavior regardless of which interface is used.

**Sources:** [demo/run_gradio.py:38-54](), [predict.py:126-139]()

---

