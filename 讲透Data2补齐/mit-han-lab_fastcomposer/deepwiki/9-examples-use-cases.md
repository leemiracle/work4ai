<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/fastcomposer · page 9 Examples & Use Cases · fetched 2026-11-22 -->

# Examples & Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/einstein.jpeg](data/einstein.jpeg)
- [data/newton.jpeg](data/newton.jpeg)
- [figures/multi-subject.png](figures/multi-subject.png)
- [outputs/newton_einstein/output_0.png](outputs/newton_einstein/output_0.png)

</details>



This page provides an overview of practical usage scenarios for FastComposer, demonstrating how to generate personalized multi-subject images using the system. It covers the main use cases, typical workflows, input/output formats, and the different interfaces available for interacting with the model.

**Scope:** This page focuses on concrete examples of using FastComposer for image generation tasks. For detailed single-subject generation examples, see [Single Subject Examples](#9.1). For multi-subject generation examples, see [Multi-Subject Examples](#9.2). For configuration parameters, see [Generation Parameters](#5.3). For detailed interface documentation, see [User Interfaces](#6).

## Overview of Use Cases

FastComposer addresses the following key use cases:

| Use Case | Description | Key Benefit |
|----------|-------------|-------------|
| **Multi-Subject Personalization** | Generate images containing multiple specific individuals with accurate identity preservation | Core capability - no identity blending |
| **Single-Subject Generation** | Create personalized images of a single subject in various contexts | Fast, tuning-free alternative to DreamBooth/LoRA |
| **Style Transfer** | Apply different artistic styles while maintaining subject identity | Flexible conditioning without retraining |
| **Action/Pose Control** | Place subjects in specific poses or actions via text prompts | Natural language control of composition |
| **Scene Composition** | Insert subjects into complex scenes with multiple objects/backgrounds | Cross-attention localization prevents feature mixing |
| **Batch Evaluation** | Systematically test model quality across subject-prompt combinations | Reproducible quality assessment |

**Sources:** [README.md:5-7](), [README.md:44-50]()

## Main Workflows

### Workflow 1: Interactive Exploration via Gradio

```mermaid
graph LR
    subgraph "User Actions"
        U1["Upload reference images<br/>(1-2 subject photos)"]
        U2["Enter text prompt<br/>with &lt;|image|&gt; tokens"]
        U3["Adjust parameters<br/>(guidance_scale, alpha, etc)"]
    end
    
    subgraph "Gradio Interface"
        GR["run_gradio.py<br/>ModelWrapper.inference()"]
        CONV["demo/pipeline.py<br/>convert_model_to_pipeline()"]
    end
    
    subgraph "Pipeline Execution"
        PIPE["StableDiffusionFastComposerPipeline<br/>Delayed conditioning"]
        ENC["Encode: text+image fusion<br/>PostFuseModule"]
        GEN["Generate: UNet denoising<br/>+ VAE decode"]
    end
    
    subgraph "Output"
        OUT["Generated images<br/>512x512 RGB"]
        DISP["Display in browser"]
    end
    
    U1 --> GR
    U2 --> GR
    U3 --> GR
    GR --> CONV
    CONV --> PIPE
    PIPE --> ENC
    ENC --> GEN
    GEN --> OUT
    OUT --> DISP
```

**Sources:** [README.md:30-36](), Diagram 1 (Gradio Demo System), Diagram 4 (User Interface Ecosystem)

### Workflow 2: Production API Integration via Cog

```mermaid
graph TB
    subgraph "Client Application"
        API["HTTP POST request"]
        PARAMS["Parameters:<br/>- prompt: str<br/>- image_paths: List[str]<br/>- alpha_: float<br/>- guidance_scale: float"]
    end
    
    subgraph "Cog Container"
        PRED["predict.py<br/>Predictor.predict()"]
        SETUP["Predictor.setup()<br/>Load pytorch_model.bin"]
        MODEL["FastComposerModel"]
    end
    
    subgraph "Generation Pipeline"
        PROC["Process inputs<br/>PadToSquare, Resize"]
        ENCODE["Text+Image encoding<br/>FastComposerTextEncoder<br/>FastComposerCLIPImageEncoder"]
        DENOISE["Denoising loop<br/>UNet2DConditionModel"]
        DECODE["VAE decode<br/>AutoencoderKL"]
    end
    
    subgraph "Response"
        IMG["Generated image files"]
        JSON["Metadata JSON"]
    end
    
    API --> PRED
    PARAMS --> PRED
    PRED --> SETUP
    SETUP --> MODEL
    MODEL --> PROC
    PROC --> ENCODE
    ENCODE --> DENOISE
    DENOISE --> DECODE
    DECODE --> IMG
    IMG --> JSON
```

**Sources:** [README.md:1](), Diagram 4 (Cog Prediction System), Diagram 6 (Production Deployment)

### Workflow 3: Batch Inference for Evaluation

```mermaid
graph LR
    subgraph "Input Specification"
        DATASET["Dataset folder<br/>data/celeba_test_single/"]
        COMBOS["get_combinations()<br/>single_object/run.py"]
        METADATA["JSON metadata files<br/>celeba_test_single.json"]
    end
    
    subgraph "Generation Loop"
        SCRIPT["evaluation/single_object/run.py"]
        PIPELINE["convert_model_to_pipeline()"]
        GEN["Generate multiple images<br/>per prompt-subject pair"]
    end
    
    subgraph "Outputs"
        IMGS["Generated images<br/>OUTPUT_DIR/*.jpg"]
        METRICS["Evaluation metrics<br/>single_object_evaluation.py"]
    end
    
    DATASET --> COMBOS
    METADATA --> COMBOS
    COMBOS --> SCRIPT
    SCRIPT --> PIPELINE
    PIPELINE --> GEN
    GEN --> IMGS
    IMGS --> METRICS
```

**Sources:** [README.md:44-50](), Diagram 3 (Evaluation System), Diagram 4 (Evaluation System)

## Input Formats

### Text Prompts with Special Tokens

FastComposer uses special `<|image|>` tokens to mark where subject identities should be inserted:

| Pattern | Description | Example |
|---------|-------------|---------|
| Single token | One subject | `"a photo of <|image|> person"` |
| Multiple tokens | Multiple subjects | `"<|image|> and <|image|> sitting together"` |
| Ordered positioning | Token order matters | First `<|image|>` → first reference image |

**Code Reference:** The tokenizer handles special tokens in [fastcomposer/model.py]() via `CLIPTokenizer` with custom token handling.

**Sources:** README.md context, Diagram 2 (Preprocessing Layer)

### Reference Images

Reference images must be processed through the image encoder:

```python
# Image preprocessing pipeline (conceptual, not actual code)
# Implemented in: data.py, PadToSquare transform

Input: Raw image (any size, RGB)
  ↓
PadToSquare (make square with padding)
  ↓
Resize to 224x224 (CLIP ViT-L/14 input size)
  ↓
Normalize (CLIP preprocessing)
  ↓
FastComposerCLIPImageEncoder
  ↓
Output: Image embeddings (768-dim features)
```

**Sources:** Diagram 2 (Preprocessing Layer), [fastcomposer/data.py]()

### Configuration Parameters

Common parameters for generation:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `prompt` | str | - | Text prompt with `<|image|>` tokens |
| `alpha_` | float | 0.7 | Weight for image conditioning vs text |
| `guidance_scale` | float | 5.0 | Classifier-free guidance strength |
| `num_inference_steps` | int | 50 | Number of denoising steps |
| `start_merge_step` | int | 15 | When to enable full text+image conditioning |
| `num_images_per_prompt` | int | 1 | Batch size for generation |
| `seed` | int | - | Random seed for reproducibility |

**Sources:** [README.md:35](), Diagram 3 (Inference Workflow), [fastcomposer/pipeline.py]()

## Usage Patterns by Interface

### Pattern A: Gradio Web Demo

**Launch command:**
```bash
python demo/run_gradio.py \
  --finetuned_model_path model/fastcomposer/pytorch_model.bin \
  --mixed_precision "fp16"
```

**User interaction flow:**
1. Open browser to `http://localhost:8080`
2. Upload 1-2 reference images using file upload widget
3. Type prompt in text box (e.g., `"a photo of <|image|> person wearing a hat"`)
4. Adjust sliders for `alpha`, `guidance_scale`, `num_steps`
5. Click "Generate" button
6. View generated images in output gallery

**Key files:**
- [demo/run_gradio.py]() - Main Gradio app entry point
- [demo/pipeline.py]() - Model loading and pipeline conversion

**Sources:** [README.md:30-36](), [scripts/run_gradio.sh]()

### Pattern B: Command-Line Batch Inference

**Launch command:**
```bash
bash scripts/run_inference.sh
```

**Internal process:**
1. Script sets CUDA environment variables
2. Calls [fastcomposer/inference.py]() with parameters
3. Loads model from checkpoint via [fastcomposer/utils.py:parse_args()]()
4. Iterates through prompt-image combinations
5. Saves outputs to `outputs/` directory

**Output structure:**
```
outputs/
├── sample_001.png
├── sample_002.png
├── sample_003.png
└── metadata.json
```

**Sources:** [README.md:39-42](), [scripts/run_inference.sh](), Diagram 3 (Inference Execution)

### Pattern C: Evaluation on Test Sets

**Launch command:**
```bash
python evaluation/single_object/run.py \
  --finetuned_model_path model/fastcomposer/pytorch_model.bin \
  --mixed_precision "fp16" \
  --dataset_name data/celeba_test_single/ \
  --seed 42 \
  --num_images_per_prompt 4 \
  --output_dir outputs/evaluation/
```

**Process:**
1. [evaluation/single_object/run.py]() loads test dataset
2. `get_combinations()` generates all prompt-subject pairs
3. For each combination, generate `num_images_per_prompt` images
4. Save with structured naming: `{subject_id}_{prompt_id}_{sample_num}.jpg`
5. Run metrics: `python evaluation/single_object/single_object_evaluation.py`

**Metrics computed:**
- CLIP-T (text-image similarity)
- CLIP-I (reference-generated similarity)
- FID (distribution quality)
- Identity preservation scores

**Sources:** [README.md:44-50](), Diagram 3 (Evaluation Workflow)

### Pattern D: Programmatic API via Cog

**Cog prediction input format:**
```json
{
  "input": {
    "prompt": "a photo of <|image|> person and <|image|> person at the beach",
    "image_paths": ["subject1.jpg", "subject2.jpg"],
    "alpha_": 0.7,
    "guidance_scale": 5.0,
    "num_inference_steps": 50,
    "start_merge_step": 15,
    "seed": 42
  }
}
```

**Container configuration:**
- Defined in [cog.yaml]() 
- GPU: CUDA 11.6
- Python 3.10
- Pre-loaded model in `Predictor.setup()`

**Output format:**
```json
{
  "output": [
    "https://.../output_0.png",
    "https://.../output_1.png"
  ]
}
```

**Sources:** [predict.py](), [cog.yaml](), Diagram 6 (Production Deployment)

## Example Use Case: Multi-Subject Portrait

### Scenario
Generate an image of two specific people (Alice and Bob) having coffee together.

### Inputs
- **Reference Image 1:** `alice_portrait.jpg` (headshot of Alice)
- **Reference Image 2:** `bob_portrait.jpg` (headshot of Bob)
- **Prompt:** `"<|image|> and <|image|> having coffee at a cafe, sitting at a table, smiling, natural lighting"`

### Code Entities Involved

```mermaid
graph TB
    subgraph "Input Processing"
        IMG1["alice_portrait.jpg"]
        IMG2["bob_portrait.jpg"]
        PROMPT["Text prompt with 2 tokens"]
        TRANS["data.py<br/>PadToSquare<br/>Resize(224)"]
    end
    
    subgraph "Encoding"
        IMGENC["FastComposerCLIPImageEncoder<br/>model.py:300-400"]
        TXTENC["FastComposerTextEncoder<br/>model.py:200-300"]
        POSTFUSE["FastComposerPostfuseModule<br/>model.py:500-600"]
    end
    
    subgraph "Generation"
        SCHED["DDIMScheduler<br/>num_steps=50"]
        UNET["UNet2DConditionModel<br/>Cross-attention layers"]
        MERGE["start_merge_step=15<br/>Delayed conditioning"]
        VAE["AutoencoderKL.decode()"]
    end
    
    subgraph "Output"
        OUT["output.png<br/>512x512 RGB<br/>Alice & Bob at cafe"]
    end
    
    IMG1 --> TRANS
    IMG2 --> TRANS
    TRANS --> IMGENC
    PROMPT --> TXTENC
    IMGENC --> POSTFUSE
    TXTENC --> POSTFUSE
    POSTFUSE --> SCHED
    SCHED --> UNET
    UNET --> MERGE
    MERGE --> VAE
    VAE --> OUT
```

### Key Mechanism: Delayed Conditioning

The generation process uses a two-phase approach implemented in [demo/pipeline.py]():

**Phase 1 (Steps 0-14):** Text-only conditioning
- Establishes overall scene layout and composition
- `start_merge_step = 15` controls the transition point

**Phase 2 (Steps 15-49):** Full text+image conditioning
- Incorporates subject identities from reference images
- `alpha_ = 0.7` controls the weight of image features

This prevents identity blending between subjects.

**Sources:** [fastcomposer/pipeline.py](), Diagram 3 (Training vs Inference Workflows), Diagram 5 (PostFuse Module)

## Example Use Case: Single Subject with Style Transfer

### Scenario
Generate an artistic portrait of Einstein in various painting styles.

### Inputs
- **Reference Image:** `data/einstein.jpeg` (provided sample)
- **Prompts:**
  - `"<|image|> person in the style of Van Gogh, oil painting"`
  - `"<|image|> person in watercolor style, soft colors"`
  - `"<|image|> person as a comic book character, bold lines"`

### Expected Outputs
Three 512x512 images maintaining Einstein's identity while applying different artistic styles.

### Parameters Tuning

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| `alpha_` | 0.8 | Higher weight for identity preservation |
| `guidance_scale` | 7.0 | Stronger adherence to text prompt for style |
| `num_inference_steps` | 50 | Standard quality |
| `start_merge_step` | 10 | Earlier identity injection for portraits |

**Sources:** [data/einstein.jpeg](), [evaluation/single_object/run.py]()

## Common Patterns and Tips

### Pattern: Balanced Multi-Subject Generation

For best results with multiple subjects:
1. Use high-quality, well-lit reference images
2. Keep subjects roughly the same distance from camera
3. Use clear positional language: `"<|image|> on the left and <|image|> on the right"`
4. Set `alpha_` between 0.6-0.8 (higher = stronger identity)
5. Use `guidance_scale` 5.0-7.0 for good text adherence

### Pattern: Background Replacement

To change only the background while preserving subject:
```
Prompt: "<|image|> person standing in [new location], photorealistic"
Alpha: 0.75 (strong identity preservation)
Guidance scale: 6.0
```

### Pattern: Reproducible Generation

For reproducible results:
```bash
python demo/run_gradio.py --seed 42
```

Or via API:
```python
# In predict.py Predictor.predict()
generator = torch.Generator(device="cuda").manual_seed(seed)
```

**Sources:** [fastcomposer/inference.py](), [predict.py](), [demo/pipeline.py]()

## Supported vs. Unsupported Use Cases

### ✅ Supported

- 1-2 subjects per image (tested configuration)
- Human subjects (trained on FFHQ dataset)
- 512x512 output resolution
- Natural language prompts
- Various artistic styles
- Different poses, actions, contexts
- Batch generation for evaluation

### ❌ Currently Unsupported/Untested

- More than 2 subjects (may cause identity blending)
- Non-human subjects (animals, objects)
- Resolutions other than 512x512
- Real-time video generation
- Fine-grained attribute editing (e.g., "make smile wider")
- 3D/multi-view consistency

**Sources:** [README.md:5-7](), [fastcomposer/data.py]() (FFHQ training data), Diagram 2 (Training Data)

## Next Steps

- For concrete single-subject examples with reference images and outputs, see [Single Subject Examples](#9.1)
- For concrete multi-subject examples demonstrating the core capability, see [Multi-Subject Examples](#9.2)
- For detailed parameter effects and tuning guidance, see [Generation Parameters](#5.3)
- For setting up the Gradio demo, see [Gradio Web Demo](#6.1)
- For production API deployment, see [Cog API Interface](#6.2)

**Sources:** [README.md]() (entire file), All architecture diagrams provided in context

---

