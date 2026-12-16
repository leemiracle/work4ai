<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent-Hunyuan/HunyuanVideo · extra page Prompt Rewrite Model · fetched 2026-11-19 -->

# Prompt Rewrite Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hyvideo/prompt_rewrite.py](hyvideo/prompt_rewrite.py)

</details>



## Purpose and Scope

This document describes the Prompt Rewrite Model component of HunyuanVideo, which transforms user-provided text prompts into model-preferred descriptions. The rewrite model addresses variability in linguistic style, language, and prompt length to improve the quality and consistency of video generation. For information about how the rewritten prompts are encoded, see [Text Encoders](#2.1.2). For the complete video generation pipeline, see [Pipeline Flow](#2.2).

**Sources:** [README.md:177-182]()

---

## Overview

The Prompt Rewrite Model is a fine-tuned version of the [Hunyuan-Large model](https://github.com/Tencent/Tencent-Hunyuan-Large) that specializes in rewriting video descriptions. It serves as a preprocessing step in the video generation pipeline, adapting user input to formats that the video generation model can interpret more effectively.

**Key Functions:**
- Translates Chinese prompts to English
- Enhances basic prompts with visual details
- Adds style, lighting, and atmospheric elements when appropriate
- Preserves all original information and technical terms
- Outputs standardized English descriptions

The model operates in two distinct modes—**Normal** and **Master**—each optimized for different use cases.

**Sources:** [README.md:177-182](), [hyvideo/prompt_rewrite.py:1-46]()

---

## Model Architecture

```mermaid
graph LR
    subgraph "Base Model"
        HYLarge["Hunyuan-Large<br/>(Base LLM)"]
    end
    
    subgraph "Fine-tuning Process"
        VideoTask["Video Recaption<br/>Task Specialization"]
        ModeTraining["Dual Mode Training<br/>Normal + Master"]
    end
    
    subgraph "Deployed Model"
        PRModel["HunyuanVideo-PromptRewrite<br/>(Fine-tuned Model)"]
    end
    
    subgraph "Model Weights"
        HFRepo["HuggingFace Repository<br/>tencent/HunyuanVideo-PromptRewrite"]
    end
    
    HYLarge --> VideoTask
    VideoTask --> ModeTraining
    ModeTraining --> PRModel
    PRModel --> HFRepo
    
    style PRModel stroke-width:3px
```

**Diagram: Prompt Rewrite Model Architecture**

The Prompt Rewrite Model is derived from the Hunyuan-Large language model through fine-tuning on video recaption tasks. The fine-tuning process specializes the model to understand and transform video descriptions according to two distinct operational modes. The resulting model weights are distributed via HuggingFace and can be deployed using the original Hunyuan-Large inference code.

**Sources:** [README.md:178-182](), [hyvideo/prompt_rewrite.py:1-36]()

---

## Operating Modes

The Prompt Rewrite Model supports two operational modes that serve different video generation objectives. Mode selection is controlled through the prompt template passed to the model.

### Mode Comparison

| Aspect | Normal Mode | Master Mode |
|--------|-------------|-------------|
| **Primary Focus** | User intent comprehension | Aesthetic quality enhancement |
| **Enhancement Level** | Moderate (preserves semantics) | Aggressive (visual aesthetics) |
| **Detail Addition** | Conservative | Extensive |
| **Risk** | Minimal semantic drift | Possible semantic detail loss |
| **Use Case** | General-purpose generation | High-quality cinematic output |

**Sources:** [README.md:180-181](), [hyvideo/prompt_rewrite.py:1-36]()

---

## Normal Mode

Normal mode prioritizes faithful interpretation of user intent while providing reasonable enhancements. It is the recommended default for general video generation tasks.

### Normal Mode Behavior

The mode follows these processing rules:

1. **Information Preservation**: All original information, including style words and technical terms, is retained
2. **Language Translation**: Chinese input is translated to English
3. **Basic Object Expansion**: Simple 1-2 word inputs receive brief visual descriptions (1-2 sentences)
4. **Conservative Enhancement**: Missing style, lighting, or atmosphere elements are added through reasonable associations
5. **English Output**: All output is standardized to English

### Normal Mode Template

The template structure is defined in [hyvideo/prompt_rewrite.py:1-17]():

```python
normal_mode_prompt = """Normal mode - Video Recaption Task:

You are a large language model specialized in rewriting video descriptions. Your task is to modify the input description.

0. Preserve ALL information, including style words and technical terms.

1. If the input is in Chinese, translate the entire description to English. 

2. If the input is just one or two words describing an object or person, provide a brief, simple description focusing on basic visual characteristics. Limit the description to 1-2 short sentences.

3. If the input does not include style, lighting, atmosphere, you can make reasonable associations.

4. Output ALL must be in English.

Given Input:
input: "{input}"
"""
```

**Sources:** [hyvideo/prompt_rewrite.py:1-17]()

---

## Master Mode

Master mode prioritizes aesthetic quality and visual appeal, making it suitable for generating cinematic or highly polished video content. It applies more aggressive enhancements to create visually striking outputs.

### Master Mode Behavior

The mode follows these processing rules:

1. **Information Preservation**: All original information is maintained
2. **Language Translation**: Chinese input is translated to English
3. **Aesthetic Enhancement**: Each visual element is carefully depicted to create unique aesthetic appeal
4. **Aggressive Association**: Missing elements (style, lighting, atmosphere) are filled with detailed visual descriptions
5. **English Output**: All output is standardized to English

### Master Mode Template

The template structure is defined in [hyvideo/prompt_rewrite.py:20-36]():

```python
master_mode_prompt = """Master mode - Video Recaption Task:

You are a large language model specialized in rewriting video descriptions. Your task is to modify the input description.

0. Preserve ALL information, including style words and technical terms.

1. If the input is in Chinese, translate the entire description to English. 

2. To generate high-quality visual scenes with aesthetic appeal, it is necessary to carefully depict each visual element to create a unique aesthetic.

3. If the input does not include style, lighting, atmosphere, you can make reasonable associations.

4. Output ALL must be in English.

Given Input:
input: "{input}"
"""
```

**Trade-off Warning:** Master mode's emphasis on aesthetic enhancement may occasionally result in loss of semantic details from the original prompt.

**Sources:** [README.md:180-181](), [hyvideo/prompt_rewrite.py:20-36]()

---

## Prompt Template Processing

```mermaid
graph TB
    subgraph "User Input"
        UserPrompt["User Text Prompt<br/>(Any language)"]
        ModeSelect["Mode Selection<br/>'Normal' or 'Master'"]
    end
    
    subgraph "Template Selection"
        GetRewritePrompt["get_rewrite_prompt()<br/>hyvideo/prompt_rewrite.py:38-45"]
        NormalTemplate["normal_mode_prompt<br/>Template"]
        MasterTemplate["master_mode_prompt<br/>Template"]
    end
    
    subgraph "Template Formatting"
        FormatPrompt["Format Template<br/>with User Input"]
        FormattedPrompt["Formatted Prompt<br/>(System + User Input)"]
    end
    
    subgraph "Model Inference"
        HYLargeInference["Hunyuan-Large<br/>Inference Engine"]
        RewrittenPrompt["Rewritten Prompt<br/>(English, Enhanced)"]
    end
    
    UserPrompt --> GetRewritePrompt
    ModeSelect --> GetRewritePrompt
    
    GetRewritePrompt --> |"mode == 'Normal'"| NormalTemplate
    GetRewritePrompt --> |"mode == 'Master'"| MasterTemplate
    
    NormalTemplate --> FormatPrompt
    MasterTemplate --> FormatPrompt
    UserPrompt --> FormatPrompt
    
    FormatPrompt --> FormattedPrompt
    FormattedPrompt --> HYLargeInference
    HYLargeInference --> RewrittenPrompt
    
    style GetRewritePrompt stroke-width:3px
    style RewrittenPrompt stroke-width:2px
```

**Diagram: Prompt Template Processing Flow**

This diagram illustrates how user input flows through the template selection and formatting process. The `get_rewrite_prompt()` function selects the appropriate template based on the mode parameter, formats it with the user's input, and produces a complete prompt for the Hunyuan-Large model inference.

**Sources:** [hyvideo/prompt_rewrite.py:38-45]()

---

## Integration with HunyuanVideo Pipeline

```mermaid
graph LR
    subgraph "User Interface Layer"
        CLI["sample_video.py<br/>or gradio_server.py"]
        UserInput["--prompt<br/>argument"]
    end
    
    subgraph "Prompt Rewrite Layer (Optional)"
        RewriteFunc["get_rewrite_prompt()<br/>hyvideo/prompt_rewrite.py"]
        HYLargeModel["Hunyuan-Large Model<br/>(External Deployment)"]
        RewrittenText["Enhanced Prompt<br/>(English)"]
    end
    
    subgraph "Text Encoding Layer"
        MLLMEncoder["MLLM Text Encoder<br/>(LLaVA-based)"]
        CLIPEncoder["CLIP Text Encoder"]
    end
    
    subgraph "Video Generation"
        Transformer["HYVideoDiffusionTransformer"]
    end
    
    CLI --> UserInput
    UserInput --> RewriteFunc
    RewriteFunc --> HYLargeModel
    HYLargeModel --> RewrittenText
    
    UserInput -.Optional Path.-> MLLMEncoder
    RewrittenText --> MLLMEncoder
    UserInput --> CLIPEncoder
    
    MLLMEncoder --> Transformer
    CLIPEncoder --> Transformer
    
    style HYLargeModel stroke-width:3px
    style RewriteFunc stroke-width:2px
```

**Diagram: Prompt Rewrite Model in Video Generation Pipeline**

The Prompt Rewrite Model operates as an optional preprocessing step in the video generation pipeline. User input can either bypass the rewrite step entirely or flow through the Hunyuan-Large model for enhancement before being encoded by the MLLM and CLIP text encoders. The rewrite step is particularly valuable for non-English prompts and simple descriptions that benefit from elaboration.

**Sources:** [README.md:177-182](), [hyvideo/prompt_rewrite.py:1-52]()

---

## Code Implementation

### Template Formatting Function

The core implementation is the `get_rewrite_prompt()` function in [hyvideo/prompt_rewrite.py:38-45]():

```python
def get_rewrite_prompt(ori_prompt, mode="Normal"):
    if mode == "Normal":
        prompt = normal_mode_prompt.format(input=ori_prompt)
    elif mode == "Master":
        prompt = master_mode_prompt.format(input=ori_prompt)
    else:
        raise Exception("Only supports Normal and Normal", mode)
    return prompt
```

### Usage Example

The file includes a usage example at [hyvideo/prompt_rewrite.py:47-51]():

```python
ori_prompt = "一只小狗在草地上奔跑。"
normal_prompt = get_rewrite_prompt(ori_prompt, mode="Normal")
master_prompt = get_rewrite_prompt(ori_prompt, mode="Master")

# Then you can use the normal_prompt or master_prompt to access 
# the hunyuan-large rewrite model to get the final prompt.
```

**Sources:** [hyvideo/prompt_rewrite.py:38-52]()

---

## Model Deployment

### External Deployment

The Prompt Rewrite Model is deployed separately from the main HunyuanVideo inference pipeline. It uses the original Hunyuan-Large inference infrastructure.

**Deployment Steps:**

1. **Download Model Weights**: Obtain the fine-tuned weights from [HuggingFace](https://huggingface.co/Tencent/HunyuanVideo-PromptRewrite)
2. **Setup Hunyuan-Large Infrastructure**: Use the [Hunyuan-Large repository](https://github.com/Tencent/Tencent-Hunyuan-Large) for model loading and inference
3. **Format Prompts**: Use `get_rewrite_prompt()` from [hyvideo/prompt_rewrite.py]() to prepare inputs
4. **Run Inference**: Execute the Hunyuan-Large model with the formatted prompt
5. **Extract Output**: Parse the model's response to obtain the rewritten prompt

### Integration Points

```mermaid
graph TB
    subgraph "HunyuanVideo Repository"
        PromptRewriteModule["hyvideo/prompt_rewrite.py<br/>Template Definitions"]
        GetRewriteFunc["get_rewrite_prompt()<br/>Function"]
    end
    
    subgraph "External Infrastructure"
        HYLargeRepo["Hunyuan-Large Repository<br/>github.com/Tencent/Tencent-Hunyuan-Large"]
        HYLargeWeights["Model Weights<br/>HuggingFace: tencent/HunyuanVideo-PromptRewrite"]
        InferenceEngine["Hunyuan-Large<br/>Inference Engine"]
    end
    
    subgraph "User Workflow"
        UserScript["User Script<br/>(Custom Integration)"]
        VideoGeneration["HunyuanVideo<br/>sample_video.py"]
    end
    
    GetRewriteFunc --> UserScript
    UserScript --> InferenceEngine
    
    HYLargeRepo --> InferenceEngine
    HYLargeWeights --> InferenceEngine
    
    InferenceEngine --> UserScript
    UserScript --> VideoGeneration
    
    style PromptRewriteModule stroke-width:2px
    style InferenceEngine stroke-width:3px
```

**Diagram: Prompt Rewrite Model Deployment Architecture**

The Prompt Rewrite Model requires external deployment infrastructure. The HunyuanVideo repository provides only the template definitions in `hyvideo/prompt_rewrite.py`. Users must set up the Hunyuan-Large inference environment separately, integrate the rewrite step into their workflow, and then pass the rewritten prompts to HunyuanVideo's main generation pipeline.

**Sources:** [README.md:182](), [hyvideo/prompt_rewrite.py:1-52]()

---

## Configuration and Parameters

### Mode Selection

| Parameter | Type | Values | Default | Description |
|-----------|------|--------|---------|-------------|
| `mode` | string | `"Normal"`, `"Master"` | `"Normal"` | Operating mode for prompt rewriting |
| `ori_prompt` | string | Any text | Required | Original user input prompt |

### Function Signature

```python
get_rewrite_prompt(ori_prompt: str, mode: str = "Normal") -> str
```

**Returns:** Formatted prompt string ready for Hunyuan-Large model inference

**Raises:** `Exception` if mode is not "Normal" or "Master"

**Sources:** [hyvideo/prompt_rewrite.py:38-45]()

---

## Example Transformations

### Normal Mode Example

**Input (Chinese):**
```
一只小狗在草地上奔跑。
```

**Expected Output (English, Enhanced):**
```
A small puppy running energetically on a lush green grass field.
```

### Master Mode Example

**Input (Simple English):**
```
cat walking
```

**Expected Output (Detailed, Aesthetic):**
```
A graceful cat walks elegantly across the frame, its fur catching the soft, 
golden hour lighting. The scene has a cinematic quality with shallow depth 
of field, emphasizing the cat's fluid movement against a subtly blurred 
background with warm, natural tones.
```

**Sources:** [README.md:180-181](), [hyvideo/prompt_rewrite.py:47-51]()

---

## Technical Specifications

### Model Base
- **Base Model:** Hunyuan-Large
- **Specialization:** Video description recaption
- **Training Task:** Fine-tuned for video prompt enhancement

### Input/Output Specifications
- **Input Languages:** Any language (with automatic translation)
- **Output Language:** English only
- **Input Length:** Flexible (from single words to detailed descriptions)
- **Output Length:** Variable based on input and mode

### Preservation Guarantees
- All original information is preserved
- Style words and technical terms are maintained
- Semantic content is retained (with caution in Master mode)

**Sources:** [README.md:177-182](), [hyvideo/prompt_rewrite.py:1-46]()

---

