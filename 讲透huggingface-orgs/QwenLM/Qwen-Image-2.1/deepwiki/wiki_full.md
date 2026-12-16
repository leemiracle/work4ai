# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/logo.png](assets/logo.png)

</details>



This document serves as the top-level technical overview for the Qwen-Image-2.1 repository (`https://github.com/QwenLM/Qwen-Image-2.1`). It introduces the core 7B single-stream Diffusion Transformer (DiT) model, details the repository layout, and provides navigation links to child pages covering architectural specifics, pipeline usage, and licensing terms.

Sources: [README.md:1-22]()

## Repository Structure and Layout

The codebase is organized to support text-to-image generation, complex multi-reference image editing, prompt rewriting preprocessing utilities, and standard documentation assets. 

| Path / Entity | Role / Description |
|---|---|
| `README.md` | Primary user-facing documentation, Day-0 ecosystem links, and quick-start code snippets [README.md:1-171]() |
| `assets/` | Repository images, logos, and visual documentation elements [README.md:1-10](), [assets/logo.png:1-2]() |
| `prompt_rewrite/` | Subsystem containing prompt parsing, system prompts, offline batch utilities (`run_vllm.py`), and transformers integration (`run_transformers.py`) |

Sources: [README.md:1-10](), [assets/logo.png:1-2]()

### Diagram: Repository Subsystem Overview

```mermaid
graph TD
    Root["Qwen-Image-2.1 Repo Root"] --> Readme["README.md"]
    Root --> Assets["assets/logo.png"]
    Root --> PromptRewrite["prompt_rewrite/"]
    
    Readme --> QuickStart["Quick Start & Diffusers Pipeline"]
    PromptRewrite --> T2I["Text-to-Image Profiles"]
    PromptRewrite --> Edit["Image Editing Profiles"]
    
    sub5["Natural Language Space"]
    sub5 --> PromptRewrite
    
    sub6["Code Entity Space"]
    sub6 --> Readme
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class Root,Readme,Assets,PromptRewrite default;
```
Sources: [README.md:1-35]()

### Diagram: Concept to Pipeline Execution Map

```mermaid
graph TD
    NLSpace["Natural Language Prompt Space"] -->|User Query| CodeSpace["QwenImage21Pipeline"]
    CodeSpace -->|Parameters| DiTModel["32 Single-Stream DiT Layers"]
    DiTModel -->|Latents| VAE["Image Output"]
    
    sub7["Natural Language Space"]
    sub7 --> NLSpace
    
    sub8["Code Entity Space"]
    sub8 --> CodeSpace
    sub8 --> DiTModel
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class NLSpace,CodeSpace,DiTModel,VAE default;
```
Sources: [README.md:14-15](), [README.md:52-65]()

## Architectural Core and Capabilities

Qwen-Image-2.1 features a compact and efficient 7B parameter visual generation component built on top of 32 Single-Stream DiT layers [README.md:12-15](). It unifies text-to-image generation and image editing while introducing native transparency (RGBA) support and multi-reference composition using up to 10 reference images [README.md:16-21](). 

For deep technical details regarding mixed-granularity attention, block-causal attention, flow matching, and prefix KV cache reuse, see [Model Architecture & Capabilities](#1.1).

Sources: [README.md:12-22]()

## Diffusers Pipeline and Integration

Day-0 support is natively provided via the Hugging Face `diffusers` library through the `QwenImage21Pipeline` class [README.md:30](). Users can initialize the model, execute text-to-image generation at native 2K resolutions, handle single or multi-image editing tasks, and manage RGBA transparency channels seamlessly [README.md:50-161]().

For installation prerequisites, complete code walkthroughs, and usage examples, see [Getting Started with the Diffusers Pipeline](#1.2).

Sources: [README.md:30](), [README.md:50-161]()

## License and Usage Scope

The model weights and source materials are provided under specific usage terms governing open-source research and deployment constraints within the Qwen ecosystem. 

For full details regarding non-commercial scope, redistribution requirements, and attribution rules, see [License and Usage Terms](#1.3).

Sources: [README.md:1-10]()

---

# Page: Model Architecture & Capabilities

# Model Architecture & Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page details the underlying architecture and core capabilities of **Qwen-Image-2.1**, a unified text-to-image generation and image editing model. Operating with a 7-parameter visual generation component built on a 32-layer Single-Stream Diffusion Transformer (DiT), Qwen-Image-2.1 combines text comprehension, flow matching, block-causal attention, prefix KV caching, native RGBA transparency, and multi-reference image editing into a single coherent framework [README.md:14-22]().

---

## 1. Single-Stream DiT Core Architecture

Qwen-Image-2.1 departs from traditional dual-stream architectures (where text and image features are processed via cross-attention layers separately) by adopting a **Single-Stream Diffusion Transformer (DiT)** design. 

- **Parameter Scale**: The visual generation component consists of **32 Single-Stream DiT layers** totaling 7 billion parameters [README.md:14]().
- **Unified Modality Processing**: Text tokens and visual patch tokens are concatenated and passed through the same transformer blocks. This allows deep, bidirectional interaction between textual semantics and visual structures without the bottleneck of traditional cross-attention mechanisms.
- **Granular Control**: Mixed-granularity attention handles both high-level semantic alignment and fine-grained pixel texture generation.

```mermaid
graph TD
    sub5[""Natural_Language_Input""] -->|Prompt| sub6[""Text_Tokenizer""]
    sub6 --> sub7[""Token_Embeddings""]
    sub1[""Visual_Input""] -->|Latents/Images| sub2[""Patchifier""]
    sub2 --> sub3[""Visual_Patch_Tokens""]
    sub7 --> sub4[""Concatenation""]
    sub3 --> sub4
    sub4 --> sub8[""QwenImage21Pipeline""]
    sub8 --> sub9[""SingleStreamDiT_32_Layers""]
    sub9 --> sub10[""FlowMatching_Denoising""]
    sub10 --> sub11[""Output_Image""]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 1: Modality Fusion and DiT Execution Flow mapping natural language prompts and visual inputs to the `QwenImage21Pipeline` execution blocks.*

**Sources:** `[README.md:14-22](), [README.md:50-65]()`

---

## 2. Attention Mechanisms and Prefix KV Cache

To handle long prompts, multi-reference image inputs, and high-resolution latents efficiently, Qwen-Image-2.1 integrates specialized attention routing:

- **Block-Causal Attention**: Ensures that text conditioning elements and reference images maintain correct autoregressive or causal visibility structures relative to the generated target image latents, preventing prompt leakage or cross-contamination between reference subjects.
- **Prefix KV Cache**: During iterative denoising and multi-reference encoding, static components such as system instructions, text prompt tokens, and reference image tokens maintain invariant Key-Value (KV) states across steps. The prefix KV cache caches these states to avoid redundant computation. Day-0 runtimes (`vLLM-Omni`, `SGLang`, and `LightX2V`) leverage this structure for acceleration [README.md:32-34]().

```mermaid
graph TD
    sub21[""Text_Prompt_Tokens""] --> sub24[""Prefix_KV_Cache_Manager""]
    sub22[""Reference_Image_Tokens""] --> sub24
    sub23[""Noisy_Latents_t""] --> sub25[""BlockCausalAttention_Layer""]
    sub24 -->|Cached_K_and_V| sub25
    sub25 --> sub26[""DiT_Block_Execution""]
    sub26 --> sub27[""Next_Denoising_Step_t_minus_1""]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 2: Prefix KV Cache reuse mechanism interacting with `BlockCausalAttention_Layer` during iterative diffusion steps.*

**Sources:** `[README.md:18](), [README.md:32-34]()`

---

## 3. Flow Matching & Denoising Dynamics

Qwen-Image-2.1 uses **Flow Matching** as its continuous-time generative modeling framework, replacing traditional discrete diffusion formulations.

- **Denoising Schedule**: The model maps noise distributions directly to data distributions along straight vector field trajectories. 
- **Inference Steps**: The standard pipeline defaults to `num_inference_steps = 40`, offering a robust balance between generation speed and texture fidelity [README.md:163-167]().
- **Resolution Handling**: Native support extends up to 2K resolution (e.g., $2048 \times 2048$ pixels for 1:1 aspect ratios, or specialized configurations like $2752 \times 1536$ for 16:9) managed via the `QwenImage21Pipeline` parameters [README.md:140-161]().

**Sources:** `[README.md:30](), [README.md:140-169]()`

---

## 4. Native Transparency (RGBA) and Multi-Reference Editing

The architecture supports advanced editing and generation modalities natively without requiring auxiliary adapter networks:

### RGBA Transparency Generation
The model supports four-channel RGBA output. By incorporating explicit text guidance, the alpha channel is predicted jointly with RGB latents:
- *Recommended Prompt Structure*: `This is an RGBA image with transparency. <your description>. The image has alpha channel and the background is transparent.` [README.md:117-119]()

### Multi-Reference Image Editing
Qwen-Image-2.1 supports up to **10 reference images** simultaneously [README.md:20](). This allows complex multi-subject composition, style transfer, and identity preservation where multiple characters or products are passed as a list of `PIL.Image` objects to `QwenImage21Pipeline` [README.md:90-113]().

```python
import torch
from PIL import Image
from diffusers import QwenImage21Pipeline

pipe = QwenImage21Pipeline.from_pretrained(
    "Qwen/Qwen-Image-2.1", torch_dtype=torch.bfloat16
).to("cuda")

images = [Image.open(f"ref_{i}.png") for i in range(3)]

result = pipe(
    prompt="These three characters are sitting around a campfire in a forest",
    image=images,
    num_inference_steps=40,
    generator=torch.Generator("cuda").manual_seed(42),
).images[0]
```

**Sources:** `[README.md:19-20](), [README.md:90-113](), [README.md:115-136]()`

---

# Page: Getting Started with the Diffusers Pipeline

# Getting Started with the Diffusers Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/example-38.jpg](assets/example-38.jpg)

</details>



## Purpose and Scope

This document provides a technical guide for setting up and utilizing the Hugging Face `Diffusers` integration for **Qwen-Image-2.1**. It covers package requirements, pipeline initialization using `QwenImage21Pipeline`, and code examples for text-to-image generation, single-image editing, multi-reference composition, and native RGBA transparency generation. 

Sources: `README.md:1-171`

---

## Installation and Environment Setup

To run Qwen-Image-2.1 via the Diffusers library, ensure your environment meets the minimum version requirements for PyTorch, Transformers, Accelerate, and the development branch of Diffusers.

```bash
pip install torch>=2.4.0
pip install transformers>=5.17
pip install git+https://github.com/huggingface/diffusers
pip install accelerate
pip install pillow
```

Sources: `README.md:38-46`

---

## Pipeline Initialization and Data Flow

The primary entry point for inference is `QwenImage21Pipeline`, loaded via Hugging Face weights (`Qwen/Qwen-Image-2.1`) [README.md:52-56](). 

### Pipeline Execution Architecture

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub6["CodeEntitySpace"]

    sub5 -->| "UserPrompt" | A["TextPrompt"]
    sub5 -->| "ReferenceImages" | B["PIL.Image.Image"]
    
    sub6 -->| "PipelineInstantiation" | C["QwenImage21Pipeline.from_pretrained"]
    sub6 -->| "RandomnessControl" | D["torch.Generator"]
    sub6 -->| "DenoisingExecution" | E["pipe.__call__"]

    A --> E
    B --> E
    C -->| "Returns" | E
    D --> E
    E -->| "Outputs" | F["Generated PIL.Image"]

    style sub5 fill:none,stroke:#000,stroke-width:1px
    style sub6 fill:none,stroke:#000,stroke-width:1px
```
Sources: `README.md:52-113`

---

## Text-to-Image Generation

Text-to-image generation is initialized by passing a descriptive prompt and optional configuration parameters (such as `num_inference_steps` and `generator`) to the `QwenImage21Pipeline` instance [README.md:58-62]().

```python
import torch
from diffusers import QwenImage21Pipeline

pipe = QwenImage21Pipeline.from_pretrained(
    "Qwen/Qwen-Image-2.1", torch_dtype=torch.bfloat16
).to("cuda")

image = pipe(
    prompt="A neon shop sign that reads \"QWEN IMAGE 2.1\", rainy night, reflections on wet pavement",
    num_inference_steps=40,
    generator=torch.Generator("cuda").manual_seed(42),
).images[0]

image.save("t2i_example.png")
```

Sources: `README.md:48-65`

---

## Image Editing Capabilities

Qwen-Image-2.1 unifies generation and editing within a single DiT architecture [README.md:14-19](). It supports both single-image edits and multi-reference composition (up to 10 images) [README.md:20,92]().

### Single Image Editing

```python
import torch
from PIL import Image
from diffusers import QwenImage21Pipeline

pipe = QwenImage21Pipeline.from_pretrained(
    "Qwen/Qwen-Image-2.1", torch_dtype=torch.bfloat16
).to("cuda")

input_image = Image.open("input.png")

image = pipe(
    prompt="Change the background to a sunset beach",
    image=input_image,
    num_inference_steps=40,
    generator=torch.Generator("cuda").manual_seed(42),
).images[0]

image.save("edit_example.png")
```

Sources: `README.md:67-88`

### Multiple Reference Images

```python
import torch
from PIL import Image
from diffusers import QwenImage21Pipeline

pipe = QwenImage21Pipeline.from_pretrained(
    "Qwen/Qwen-Image-2.1", torch_dtype=torch.bfloat16
).to("cuda")

images = [Image.open(f"ref_{i}.png") for i in range(3)]

result = pipe(
    prompt="These three characters are sitting around a campfire in a forest",
    image=images,
    num_inference_steps=40,
    generator=torch.Generator("cuda").manual_seed(42),
).images[0]

result.save("multi_ref_example.png")
```

Sources: `README.md:90-113`

---

## Advanced Features: RGBA Transparency and Resolution

### Transparent Image Generation (RGBA)

To trigger native transparency generation, use the recommended prompt prefix and structure [README.md:117-119]():

```python
import torch
from diffusers import QwenImage21Pipeline

pipe = QwenImage21Pipeline.from_pretrained(
    "Qwen/Qwen-Image-2.1", torch_dtype=torch.bfloat16
).to("cuda")

image = pipe(
    prompt="This is an RGBA image with transparency. A cute cartoon dragon sticker. The image has alpha channel and the background is transparent.",
    num_inference_steps=40,
    generator=torch.Generator("cuda").manual_seed(42),
).images[0]

image.save("transparent_example.png")
```

Sources: `README.md:115-136`

### Supported Aspect Ratios and Resolutions

Qwen-Image-2.1 natively supports 2K resolution across multiple aspect ratios [README.md:140]().

```python
aspect_ratios = {
    "1:1":  (2048, 2048),
    "4:3":  (2400, 1792),
    "3:4":  (1792, 2400),
    "3:2":  (2528, 1696),
    "2:3":  (1696, 2528),
    "16:9": (2752, 1536),
    "9:16": (1536, 2752),
}

width, height = aspect_ratios["1:1"]

image = pipe(
    prompt="A panoramic mountain landscape",
    width=width,
    height=height,
    num_inference_steps=40,
).images[0]
```

Sources: `README.md:138-161`

### Default Inference Parameters

| Parameter | Default | Notes |
|---|---|---|
| `num_inference_steps` | 40 | Number of denoising steps [README.md:167]() |
| `width` / `height` | 2048 × 2048 | Native 2K resolution; see aspect ratio mappings [README.md:168]() |

Sources: `README.md:163-169`

---

# Page: License and Usage Terms

# License and Usage Terms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



## Purpose and Scope

The purpose of this page is to detail the legal and operational constraints governing the use, modification, and redistribution of the Qwen-Image-2.1 repository and its associated assets. The terms are defined by the **Qwen Research License Agreement**, established by Hangzhou Tongyi Laboratory Technology Co., Ltd. [LICENSE:1-13]. 

The scope encompasses all "Materials" distributed under the repository, which include trained model weights, parameters, machine-learning model code, inference-enabling code, training scripts, fine-tuning utilities, and documentation [LICENSE:12-13].

```mermaid
graph TD
    A["Natural Language Space: Qwen Materials"] --> B["Code Entity Space: Model Weights & Codebase"]
    B --> C["LICENSE: Qwen Research License Agreement"]
    C --> D["Non-Commercial Scope LICENSE:16"]
    C --> E["Redistribution Rules LICENSE:23"]
    C --> F["Attribution & Notice LICENSE:26"]

    sub5["Sources: LICENSE:1-13"]
    style sub5 fill:none,stroke:none
```
*Diagram 1: Mapping Natural Language Concepts of Qwen Materials to Legal and Repository Code Entities.*

**Sources:** `[LICENSE:1-13]()`

---

## Non-Commercial Limitation and Commercial Licensing

The Qwen Research License grants a non-exclusive, worldwide, non-transferable, and royalty-free limited license to use, reproduce, distribute, copy, create derivative works of, and modify the Materials **strictly for non-commercial purposes** [LICENSE:18-19]. 

* **Non-Commercial Definition:** Restricted strictly to research or evaluation purposes [LICENSE:16].
* **Commercial Restrictions:** Any commercial use is prohibited without a separate commercial license negotiated directly with the copyright holders [LICENSE:20]. Inquiries regarding commercial utilization must be directed to `model-business@notice.qwencloud.com` [LICENSE:20].

```mermaid
graph TD
    A["User Intent"] --> B{"Is Use Commercial? LICENSE:20"}
    B -- "Yes" --> C["Require Separate Commercial License LICENSE:20"]
    B -- "No" --> D["Permitted under Non-Commercial Scope LICENSE:19"]
    C --> E["Contact model-business@notice.qwencloud.com LICENSE:20"]
    D --> F["Execute Research & Evaluation LICENSE:16"]

    sub5["Sources: LICENSE:16-20"]
    style sub5 fill:none,stroke:none
```
*Diagram 2: Decision Flow for Commercial vs Non-Commercial Usage Boundaries.*

**Sources:** `[LICENSE:16-20]()`

---

## Redistribution and Attribution Requirements

Users may distribute copies of the Materials or derivative works thereof—in either Source or Object form—provided that strict compliance conditions are met [LICENSE:23]:

1. **Agreement Distribution:** Any recipient of the Materials or derivative works must be provided a copy of the Qwen Research License Agreement [LICENSE:24].
2. **Modification Notices:** Any modified files must carry prominent notices explicitly stating that the files have been changed [LICENSE:25].
3. **Attribution Requirement:** All distributed copies must retain the exact attribution notice within a text file named `Notice`:
   > `"Qwen is licensed under the Qwen RESEARCH LICENSE AGREEMENT, Copyright (c) 2026 Hangzhou Tongyi Laboratory Technology Co., Ltd. All Rights Reserved."` [LICENSE:26]
4. **Additional Terms:** Creators may add their own copyright statements and different license terms to their specific modifications or derivative works as a whole, provided the base distribution complies with the primary agreement [LICENSE:27].

**Sources:** `[LICENSE:23-27]()`

---

## Rules of Use and Derivative Work Guidelines

Operational deployment of the repository and its derivatives must adhere to strict behavioral and naming conventions:

* **Export Controls:** Users must comply with all applicable export control laws and regulations in China, the United States, and other relevant jurisdictions [LICENSE:29-30].
* **Attribution in Derived Models:** If the Materials (or any outputs/results) are used to create, train, fine-tune, or improve an AI model that is subsequently distributed or made available, the product documentation must prominently display **“Built with Qwen”** or **“Improved using Qwen”** [LICENSE:31].
* **Naming Restrictions:** The term "Qwen" cannot be used as the primary name or primary identifier of any derivative works or products [LICENSE:32]. Reasonable descriptive phrasing (such as *"fine-tuned from Qwen Image"*) is permitted [LICENSE:32].

**Sources:** `[LICENSE:29-32]()`

---

## Intellectual Property, Warranties, and Termination

### Intellectual Property Ownership
Hangzhou Tongyi Laboratory Technology Co., Ltd. retains ownership of all intellectual property rights in and to the original Materials and any derivatives made by or for them [LICENSE:34-35]. Users retain ownership of any distinct modifications or derivative works they create, conditioned upon full compliance with the license terms [LICENSE:35]. No trademark license is granted for trade names or service marks beyond what is necessary to satisfy attribution notices [LICENSE:36].

### Disclaimer of Warranty
The Materials are provided **"AS IS"** without warranty of any kind, express or implied, including warranties of merchantability, fitness for a particular purpose, or non-infringement [LICENSE:39-41]. The authors assume no responsibility for the safety, stability, or outputs of the model [LICENSE:41].

### Termination
The agreement terminates automatically if a user breaches any of its terms, requiring immediate deletion and cessation of use of all Materials [LICENSE:45-47]. Furthermore, initiating any lawsuit or legal proceeding against the licensors alleging patent or intellectual property infringement by the Materials results in the immediate termination of all granted licenses [LICENSE:37].

**Sources:** `[LICENSE:34-47]()`

---

# Page: Prompt Rewriting Subsystem

# Prompt Rewriting Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompt_rewrite/README.md](prompt_rewrite/README.md)
- [prompt_rewrite/pe_core.py](prompt_rewrite/pe_core.py)

</details>



The prompt rewriting subsystem (`prompt_rewrite/`) provides prompt expansion for text-to-image (t2i) and instruction rewriting for image editing (edit) tasks using fine-tuned Qwen3.5-VL 9B checkpoints `[prompt_rewrite/README.md:1-15]`. It translates rough user inputs into structured, actionable prompts and canvas parameters (`wh_ratio`, `ratio_follow`) consumed by downstream diffusion pipelines `[prompt_rewrite/README.md:7-119]`.

For detailed specifications, see the child pages linked throughout this document.

---

## Overview of Tasks and Architecture

The subsystem splits execution across two primary task profiles (`t2i` and `edit`) governed by a shared core library (`pe_core.py`) and multiple execution entrypoints (`run_vllm.py`, `run_transformers.py`, `serve.sh`, and `client.py`) `[prompt_rewrite/README.md:26-38]`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["RoughTextPrompt"]
        NL2["UserTextAndSourceImages"]
    end

    subgraph "CodeEntitySpace"
        PC["prompt_rewrite/pe_core.py:load_cases()"]
        PR["prompt_rewrite/pe_core.py:Profile"]
        RV["prompt_rewrite/run_vllm.py"]
        RT["prompt_rewrite/run_transformers.py"]
        SV["prompt_rewrite/serve.sh"]
        CL["prompt_rewrite/client.py"]
    end

    NL1 -->|t2i| PC
    NL2 -->|edit| PC
    PC --> PR
    PR --> RV
    PR --> RT
    PR --> SV
    SV --> CL
```

Sources: `[prompt_rewrite/README.md:26-38]`, `[prompt_rewrite/pe_core.py:1-106]()`

---

## 2.1. pe_core: Profiles, Messages, and Records

The `pe_core.py` module defines the shared state, dataclasses, input loaders, and output formatters used across all execution modes `[prompt_rewrite/pe_core.py:1-24]`. It establishes the `Profile` dataclass containing execution parameters like `temperature`, `top_p`, `max_new_tokens`, and `presence_penalty` (`1.5` for t2i, `0.0` for edit) `[prompt_rewrite/pe_core.py:46-98]`.

For deep technical details on profile configurations, system prompt resolution via `load_system_prompt()`, case ingestion via `load_cases()`, image resolution rules, thinking block parsing, and the output record schema (`positive_prompt`, `wh_ratio`, `ratio_follow`, `parse_ok`), see [pe_core: Profiles, Messages, and Records](#2.1).

Sources: `[prompt_rewrite/pe_core.py:1-170]()`

---

## 2.2. Execution Modes

The subsystem supports both offline batch inference and online serving architectures, ensuring that prompt generation outputs remain identical regardless of the chosen runtime pathway `[prompt_rewrite/README.md:36-38]`.

```mermaid
graph TD
    subgraph "ExecutionModes"
        Offline["Offline Batch Processing"]
        Online["Online Serving Stack"]
    end

    subgraph "CodeEntities"
        RV["prompt_rewrite/run_vllm.py"]
        RT["prompt_rewrite/run_transformers.py"]
        SV["prompt_rewrite/serve.sh"]
        CL["prompt_rewrite/client.py"]
    end

    Offline --> RV
    Offline --> RT
    Online --> SV
    Online --> CL
```

For comprehensive guides on setup, command-line flags, HuggingFace integration, vLLM engine initialization, and OpenAI-compatible client wrappers, see [Execution Modes](#2.2).

Sources: `[prompt_rewrite/README.md:28-38]()`, `[prompt_rewrite/pe_core.py:1-24]()`

---

## 2.3. System Prompts (t2i and edit)

Each task uses a dedicated system prompt file (`system_prompt_t2i.txt` or `system_prompt_edit.txt`) stored within the respective checkpoint directories `[prompt_rewrite/README.md:16-20]`. These prompts enforce strict JSON output contracts, govern aspect ratio determination (`wh_ratio`), dictate attribute disentanglement, and manage image tag indexing (`<image1>`, `<image2>`) `[prompt_rewrite/README.md:67-75]`.

For the complete text rules, structural constraints, and schema expectations of both system prompts, see [System Prompts (t2i and edit)](#2.3).

Sources: `[prompt_rewrite/README.md:16-25]()`, `[prompt_rewrite/pe_core.py:111-135]()`

---

## 2.4. Example Data and Assets

Validating and testing the subsystem relies on structured input data formats and reference media assets `[prompt_rewrite/README.md:58-88]`. Inputs are supplied as JSONL files containing task records, optional multi-image paths, and user prompts `[prompt_rewrite/README.md:60-88]`.

For sample JSONL layouts, multi-image reference handling, and expected output row schemas, see [Example Data and Assets](#2.4).

Sources: `[prompt_rewrite/README.md:58-131]()`

---

# Page: pe_core: Profiles, Messages, and Records

# pe_core: Profiles, Messages, and Records

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompt_rewrite/README.md](prompt_rewrite/README.md)
- [prompt_rewrite/pe_core.py](prompt_rewrite/pe_core.py)

</details>



This page documents the shared core subsystem `prompt_rewrite/pe_core.py` for the Qwen3.5-VL 9B prompt-enhancer family [prompt_rewrite/README.md:1-30](). The `pe_core` module unifies task profiles, system prompt resolution, JSONL case loading, image validation, and answer parsing across both text-to-image (`t2i`) and image-editing (`edit`) pipelines [prompt_rewrite/pe_core.py:1-24]().

---

## 1. Task Profiles and Sampling Configuration

The subsystem uses a frozen `Profile` dataclass to encapsulate all task-specific parameters [prompt_rewrite/pe_core.py:46-54](). Because `t2i` and `edit` rely on distinct generation distributions, sampling parameters such as `presence_penalty` differ significantly between them and are not interchangeable [prompt_rewrite/pe_core.py:50-54]().

### The `Profile` Dataclass

Defined in `prompt_rewrite/pe_core.py` [prompt_rewrite/pe_core.py:46-68](), the `Profile` class tracks:
- `name` (`str`): Identifier (`"t2i"` or `"edit"`) [prompt_rewrite/pe_core.py:56]()
- `takes_images` (`bool`): Determines whether input images are expected [prompt_rewrite/pe_core.py:57]()
- `has_ratio_follow` (`bool`): Indicates if `ratio_follow` is populated [prompt_rewrite/pe_core.py:58-59]()
- `temperature`, `top_p`, `top_k`, `min_p`: Core sampling hyperparameters [prompt_rewrite/pe_core.py:60-63]()
- `presence_penalty` (`float`): Repetition penalty (set to `1.5` for `t2i` to expand descriptions, `0.0` for `edit`) [prompt_rewrite/pe_core.py:64]()
- `max_new_tokens` (`int`): Generation token limit (`16256` for `t2i`, `24000` for `edit`) [prompt_rewrite/pe_core.py:65](), [prompt_rewrite/pe_core.py:84-97]()
- `image_max_pixels` (`int`): Pixel count cap per source image (`1024 * 1024`) [prompt_rewrite/pe_core.py:67]()

```python
@dataclass(frozen=True)
class Profile:
    name: str
    takes_images: bool
    has_ratio_follow: bool
    temperature: float = 1.0
    top_p: float = 0.95
    top_k: int = 20
    min_p: float = 0.0
    presence_penalty: float = 0.0
    max_new_tokens: int = 24000
    image_max_pixels: int = 1024 * 1024
```
*[prompt_rewrite/pe_core.py:46-68]*

Sources: `prompt_rewrite/pe_core.py:46-98`

---

## 2. System Prompt Resolution

System prompts are tightly coupled with the model weights [prompt_rewrite/README.md:16-20](). The function `load_system_prompt(explicit, ckpt)` manages prompt selection [prompt_rewrite/pe_core.py:111-135]().

```mermaid
graph TD
    Start["Call load_system_prompt()"] --> CheckExplicit{"explicit provided?"}
    CheckExplicit -- Yes --> ReadExplicit["Read explicit path"]
    ReadExplicit --> ValidateFile{"Is file?"}
    ValidateFile -- Yes --> ReturnPrompt["Return system prompt text"]
    ValidateFile -- No --> ExitError["Raise SystemExit"]
    CheckExplicit -- No --> CheckCkpt{"ckpt provided?"}
    CheckCkpt -- Yes --> CheckCkptFile["Check ckpt/system_prompt.txt"]
    CheckCkptFile --> FileExists{"File exists?"}
    FileExists -- Yes --> ReturnPrompt
    FileExists -- No --> ExitError
    CheckCkpt -- No --> ExitError
```
*(Figure 1: System Prompt Resolution Logic)*
Sources: `prompt_rewrite/pe_core.py:111-135`

By checking the checkpoint directory for `system_prompt.txt` as a fallback, the system prevents silent failures where weights are swapped without updating the corresponding prompt contract [prompt_rewrite/pe_core.py:111-120]().

Sources: `prompt_rewrite/pe_core.py:111-135`, `prompt_rewrite/README.md:16-25`

---

## 3. Case Loading and Image Resolution

Input cases are parsed from JSONL files, where each line represents a single task execution request [prompt_rewrite/README.md:58-64]().

### Functions
- `load_cases(input_path, limit)`: Reads line-delimited JSON objects, sets defaults for missing fields (`id`, `input_images`, `task_type`), and enforces the presence of a `prompt` field [prompt_rewrite/pe_core.py:140-153]().
- `resolve_image_paths(case, base_dir, profile)`: Resolves relative image paths against the JSONL parent directory [prompt_rewrite/pe_core.py:155-170](). It explicitly raises a `SystemExit` if a `t2i` case contains input images, avoiding silent data dropping [prompt_rewrite/pe_core.py:159-169]().

```mermaid
graph TD
    NaturalLanguageSpace["JSONL Input File & CLI Flags"] --> CodeSpaceLoadCases["load_cases() in pe_core.py"]
    CodeSpaceLoadCases --> ValidatePrompt["Check 'prompt' key existence"]
    ValidatePrompt --> AssignDefaults["Assign default id, input_images, task_type"]
    AssignDefaults --> CodeSpaceResolveImages["resolve_image_paths() in pe_core.py"]
    CodeSpaceResolveImages --> ProfileCheck{"profile.takes_images"}
    ProfileCheck -- False --> T2ICheck{"input_images present?"}
    T2ICheck -- Yes --> ErrorOut["SystemExit: t2i takes no images"]
    T2ICheck -- No --> ReturnEmpty["Return []"]
    ProfileCheck -- True --> ValidateImages["Resolve relative paths against base_dir"]
    ValidateImages --> ReturnPaths["Return list[Path]"]
```
*(Figure 2: Natural Language Space to Code Entity Space for Input Processing)*
Sources: `prompt_rewrite/pe_core.py:140-170`

Sources: `prompt_rewrite/pe_core.py:140-170`

---

## 4. Record Schema and Answer Contract

Regardless of whether inference runs via vLLM batch (`run_vllm.py`), HuggingFace transformers (`run_transformers.py`), or online serving (`client.py`), output records adhere to a uniform JSON schema [prompt_rewrite/README.md:36-38]().

### Output Fields
- `positive_prompt` (`str`): The rewritten, expanded prompt ready for downstream rendering [prompt_rewrite/README.md:107]()
- `wh_ratio` (`str`): Aspect ratio chosen by the model (e.g., `"16:9"`), utilized by `t2i` and composition-changing `edit` tasks [prompt_rewrite/README.md:111-115]()
- `ratio_follow` (`str`): Inherits the aspect ratio of a specific source image (e.g., `"<image1>"`) for `edit` tasks where the source frame acts as the canvas [prompt_rewrite/README.md:113-115]()
- `parse_ok` (`bool`): Set to `false` if the model's output cannot be parsed into the expected JSON structure. When `false`, `positive_prompt` captures the raw text output [prompt_rewrite/README.md:120-122]()
- `negative_prompt` (`str`): Always `""`, maintained for compatibility with downstream editor interfaces [prompt_rewrite/README.md:128-129]()
- `thinking` (`str`): Captures the model's intermediate reasoning block before the JSON payload [prompt_rewrite/README.md:99]()

Sources: `prompt_rewrite/README.md:89-131`, `prompt_rewrite/pe_core.py:16-24`

---

# Page: Execution Modes

# Execution Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompt_rewrite/README.md](prompt_rewrite/README.md)

</details>



## Purpose and Scope

The execution modes subsystem defines the runtime mechanisms used to invoke the Qwen-Image-2.1 prompt-enhancer models (`Qwen/Qwen-Image-2.1-PE-T2I` and `Qwen/Qwen-Image-2.1-PE-I2I`) [prompt_rewrite/README.md:138-144]. Depending on throughput requirements, debugging workflows, or production serving constraints, users can select between offline batch processing, reference HuggingFace execution, or an OpenAI-compatible online serving architecture. 

For a complete overview of the prompt-enhancer repository layout and underlying design, consult the parent module documentation [prompt_rewrite/README.md:1-39].

Sources: [prompt_rewrite/README.md:1-165]()

***

### Title: Execution Mode Code Entity Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["OfflineBatchProcessing"]
        B["ReferenceInspection"]
        C["OnlineAPIEndpoint"]
    end

    subgraph "CodeEntitySpace"
        D["prompt_rewrite/run_vllm.py"]
        E["prompt_rewrite/run_transformers.py"]
        F["prompt_rewrite/serve.sh"]
        G["prompt_rewrite/client.py"]
    end

    A --> D
    B --> E
    C --> F
    C --> G
```
Sources: [prompt_rewrite/README.md:30-34]()

***

## 2.2.1 Offline Batch with vLLM (`run_vllm.py`)

The offline batch execution path utilizes vLLM's optimized execution engine to process large JSONL files containing text-to-image or image-editing requests. It initializes the vLLM engine, performs environment sanitation, converts local image paths into data URI representations, applies sampling configurations, and serializes structured JSONL outputs. 

For full technical details, engine initialization parameters, and batch execution scripts, see [Offline Batch with vLLM (run_vllm.py)](#2.2.1).

Sources: [prompt_rewrite/README.md:31-31](), [prompt_rewrite/README.md:134-146]()

***

## 2.2.2 Reference Inference with Transformers (`run_transformers.py`)

The reference inference path relies directly on HuggingFace Transformers (`AutoModelForImageTextToText` and `AutoProcessor`) rather than vLLM serving stacks [prompt_rewrite/README.md:32-32, 47-48]. It processes requests sequentially (batch size 1), providing a hackable code path for debugging generation behavior, inspecting custom logits processors, and running sanity checks.

For detailed information on processor arguments, custom logits processors, and CLI flags, see [Reference Inference with Transformers (run_transformers.py)](#2.2.2).

Sources: [prompt_rewrite/README.md:32-32](), [prompt_rewrite/README.md:46-48](), [prompt_rewrite/README.md:148-154]()

***

## 2.2.3 Online Serving (`serve.sh` and `client.py`)

The online serving subsystem enables long-running API deployments. `serve.sh` spins up an OpenAI-compatible vLLM server instance configured for the prompt-enhancer checkpoints, while `client.py` provides a programmatic wrapper to query the server using either single string inputs or batch JSONL payloads [prompt_rewrite/README.md:33-34].

For configuration flags, tensor parallel settings, quantization options, and client invocation examples, see [Online Serving (serve.sh and client.py)](#2.2.3).

Sources: [prompt_rewrite/README.md:33-34](), [prompt_rewrite/README.md:156-164]()

***

### Title: Execution Path Selection Workflow
```mermaid
graph TD
    Start([StartWorkflow]) --> CheckGoal{"SelectExecutionGoal"}
    
    CheckGoal -->|HighThroughputBatch| PathVLLM["run_vllm.py"]
    CheckGoal -->|SingleSampleDebug| PathTF["run_transformers.py"]
    CheckGoal -->|ProductionAPI| PathServe["serve.sh & client.py"]
    
    PathVLLM --> OutputJSONL([JSONLOutput])
    PathTF --> OutputDebug([SingleSampleOutput])
    PathServe --> OutputEndpoint([RESTEndpoint])
```
Sources: [prompt_rewrite/README.md:30-34](), [prompt_rewrite/README.md:134-164]()

---

# Page: Offline Batch with vLLM (run_vllm.py)

# Offline Batch with vLLM (run_vllm.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompt_rewrite/run_vllm.py](prompt_rewrite/run_vllm.py)

</details>



## Purpose and Scope

The `prompt_rewrite/run_vllm.py` script serves as the high-throughput offline batch inference engine for prompt enhancement across both text-to-image (`t2i`) and image-editing (`edit`) tasks [prompt_rewrite/run_vllm.py:2-13](). By loading the checkpoint into memory once and processing input records via vLLM's optimized `LLM.chat()` interface, it avoids the per-sample overhead of online APIs, making it recommended for processing large JSONL datasets [prompt_rewrite/run_vllm.py:4-5]().

Sources: [prompt_rewrite/run_vllm.py:1-18]()

---

## Environment Sanitation & Cluster Compatibility

Before importing vLLM or initializing any runtime components, `run_vllm.py` sanitizes environment variables related to distributed socket interfaces [prompt_rewrite/run_vllm.py:28-34](). Certain compute clusters preset environment variables like `GLOO_SOCKET_IFNAME`, `TP_SOCKET_IFNAME`, or `NVSHMEM_BOOTSTRAP_UID_SOCK_IFNAME` to network interfaces (such as `bond1`) that may be absent on specific worker hosts [prompt_rewrite/run_vllm.py:28-33](). 

The script checks the `/sys/class/net/` directory for each specified interface and drops any variable whose interface cannot be found, allowing vLLM's distributed backend to fall back to an active network interface [prompt_rewrite/run_vllm.py:31-34]().

```mermaid
graph TD
  Start(["Start Script"]) --> CheckEnv["Check GLOO/TP/NVSHMEM Socket Envs"]
  CheckEnv --> ValidateSys["Verify /sys/class/net/{interface}"]
  ValidateSys --> Exists{"Interface Exists?"}
  Exists -- "No" --> DropEnv["os.environ.pop(var)"]
  Exists -- "Yes" --> KeepEnv["Keep Environment Variable"]
  DropEnv --> ImportVLLM["Import vLLM LLM & SamplingParams"]
  KeepEnv --> ImportVLLM

  sub: "Code Entity Space: prompt_rewrite/run_vllm.py"
  classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 1: Environment sanitation logic bridging host configuration checks to vLLM imports.*

Sources: [prompt_rewrite/run_vllm.py:28-36]()

---

## Data URI Image Encoding Pipeline

For image-editing tasks, input records contain references to source images on disk. To safely pass these inputs into vLLM's multimodal chat structure (`LLM.chat`), source images are processed through a pre-flight encoding pipeline [prompt_rewrite/run_vllm.py:103-109]().

The helper function `image_to_data_uri` uses `pe_core.load_image` to downscale and load the source image up to a specified pixel limit, compresses it into an in-memory PNG byte buffer using `io.BytesIO()`, and encodes it into a standard base64 data URI string [prompt_rewrite/run_vllm.py:41-46]().

```mermaid
graph TD
  LoadPath["core.resolve_image_paths"] --> LoadImg["core.load_image(path, max_pixels)"]
  LoadImg --> SaveBuf["im.save(buf, format='PNG')"]
  SaveBuf --> Base64["base64.b64encode(buf.getvalue())"]
  Base64 --> DataURI["Return 'data:image/png;base64,...'"]

  sub: "Code Entity Space: image_to_data_uri in prompt_rewrite/run_vllm.py"
  classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 2: Data URI encoding workflow mapping image paths to base64 strings.*

Sources: [prompt_rewrite/run_vllm.py:41-48](), [prompt_rewrite/run_vllm.py:103-110]()

---

## Configuration, Task Profiles, and CLI Arguments

Execution parameters are parsed via `argparse` to establish task configurations, hardware parallelism, and generation controls [prompt_rewrite/run_vllm.py:50-86](). The script supports two primary tasks via `core.PROFILES`: `t2i` (text-only expansion) and `edit` (instruction rewriting with source images) [prompt_rewrite/run_vllm.py:51-52]().

CLI arguments are merged with task-specific defaults retrieved via `core.get_profile(args.task)` [prompt_rewrite/run_vllm.py:88-96](). Unset CLI parameters (defaulting to `None`) fall back to production profile settings [prompt_rewrite/run_vllm.py:72-73](), ensuring safe hyperparameter defaults for temperature, top-p, top-k, min-p, presence penalty, and max new tokens [prompt_rewrite/run_vllm.py:90-96]().

Sources: [prompt_rewrite/run_vllm.py:50-97]()

---

## Engine Initialization and Execution

Once configuration parameters and system prompts are resolved, input records from the JSONL file are loaded, paths are verified, and messages are compiled into conversation lists [prompt_rewrite/run_vllm.py:98-109](). Early validation ensures that missing images fail immediately before heavy GPU allocations occur [prompt_rewrite/run_vllm.py:103-104]().

The vLLM engine is instantiated via the `LLM` class with parameters governing tensor parallelism (`--tp`), model length, memory utilization, and prefix caching constraints [prompt_rewrite/run_vllm.py:114-128](). Sampling configurations are packaged into `SamplingParams`, and execution proceeds via `llm.chat()` with `enable_thinking=True` passed through chat template keywords [prompt_rewrite/run_vllm.py:129-138]().

```mermaid
graph TD
  CLI["CLI Arguments (--task, --ckpt, --input)"] --> Parse["argparse.ArgumentParser"]
  Parse --> GetProfile["core.get_profile(args.task)"]
  GetProfile --> LoadSys["core.load_system_prompt()"]
  LoadSys --> LoadCases["core.load_cases(in_path)"]
  LoadCases --> EncodeImg["image_to_data_uri()"]
  EncodeImg --> InitLLM["vllm.LLM(model=args.ckpt, tp=args.tp)"]
  InitLLM --> InitSampling["vllm.SamplingParams()"]
  InitSampling --> RunChat["llm.chat(conversations, chat_template_kwargs)"]
  RunChat --> WriteOut["Output JSONL Records"]

  sub: "Code Entity Space: main() in prompt_rewrite/run_vllm.py"
  classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 3: Execution lifecycle from CLI ingestion to vLLM batch generation.*

Sources: [prompt_rewrite/run_vllm.py:50-139]()

---

# Page: Reference Inference with Transformers (run_transformers.py)

# Reference Inference with Transformers (run_transformers.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompt_rewrite/run_transformers.py](prompt_rewrite/run_transformers.py)

</details>



## Purpose and Scope

The `prompt_rewrite/run_transformers.py` script provides the reference Hugging Face implementation for prompt enhancement tasks (`t2i` and `edit`) under batch size 1 [prompt_rewrite/run_transformers.py:1-16](). It serves as a clear, hackable execution path that avoids heavy serving frameworks, using standard transformers primitives like `AutoProcessor` and `AutoModelForImageTextToText` [prompt_rewrite/run_transformers.py:12-16](). This page documents its core components, including multimodal token type management, custom logit penalties, and command-line interfaces.

Sources:
- `prompt_rewrite/run_transformers.py:1-16`

---

## Model Loading and Initialization

The script utilizes Hugging Face's `AutoProcessor` and `AutoModelForImageTextToText` to load both text-only (`t2i`) and multimodal (`edit`) checkpoints uniformly [prompt_rewrite/run_transformers.py:12-15](). Because the processor acts as a tokenizer superset for this architecture, text-only tasks share the exact same code path [prompt_rewrite/run_transformers.py:12-15]().

In `main()`, model weights are loaded with `low_cpu_mem_usage=True` to stream weights directly into the target data type (`bfloat16`, `float16`, or `float32`) without incurring a full-precision CPU memory duplication penalty [prompt_rewrite/run_transformers.py:137-143]().

```mermaid
graph TD
    A["CLIArguments"] --> B["core.get_profile"]
    B --> C["core.load_cases"]
    C --> D["AutoProcessor.from_pretrained"]
    C --> E["AutoModelForImageTextToText.from_pretrained"]
    D --> F["ProcessorInstance"]
    E --> G["ModelInstance"]
    F --> H["rewrite()"]
    G --> H
```
*Figure 1: Initialization and model loading data flow.*

Sources:
- `prompt_rewrite/run_transformers.py:12-15`
- `prompt_rewrite/run_transformers.py:137-143`

---

## Tokenization, Chat Templates, and Multimodal Token Types (`mm_token_type_ids`)

Within the `rewrite()` function, messages are formatted and tokenized via the processor's chat template engine [prompt_rewrite/run_transformers.py:57-64]().

```mermaid
graph TD
    A["messages"] --> B["processor.apply_chat_template"]
    B --> C["inputs['input_ids']"]
    C --> D{"mm_token_type_ids in inputs?"}
    D -- "No" --> E["processor.create_mm_token_type_ids"]
    D -- "Yes" --> F["ReadyForGeneration"]
    E --> F
```
*Figure 2: Multimodal token preparation pipeline.*

The Qwen-Image-2.1 architecture marks image spans using `mm_token_type_ids` to compute Multimodal Rotary Position Embeddings (M-RoPE) [prompt_rewrite/run_transformers.py:66-68](). Because tokenizer/processor versions vary in whether they populate `mm_token_type_ids` automatically during `apply_chat_template`, the script explicitly checks for its presence and constructs it if missing [prompt_rewrite/run_transformers.py:66-70]().

Sources:
- `prompt_rewrite/run_transformers.py:57-70`

---

## Custom Logits Processing (`PresencePenalty`)

Hugging Face `transformers` does not include a native vLLM-style `presence_penalty` [prompt_rewrite/run_transformers.py:32-39](). Standard alternatives like `repetition_penalty` apply multiplicative math and penalize prompt tokens [prompt_rewrite/run_transformers.py:36-37](). 

To match production behavior (especially for the `t2i` profile which applies a presence penalty of 1.5), `run_transformers.py` defines a custom `LogitsProcessor` subclass called `PresencePenalty` [prompt_rewrite/run_transformers.py:32-51]().

```mermaid
graph TD
    A["LogitsProcessorList"] --> B["PresencePenalty.__call__"]
    B --> C["ExtractGeneratedTokens"]
    C --> D["IdentifyUniqueTokens"]
    D --> E["SubtractPenaltyFromScores"]
    E --> F["ReturnModifiedScores"]
```
*Figure 3: Logits processing execution flow via PresencePenalty.*

The `PresencePenalty` class isolates generated token IDs past the prompt length boundary, identifies unique tokens, and subtracts a constant scalar from their logits [prompt_rewrite/run_transformers.py:41-50]().

Sources:
- `prompt_rewrite/run_transformers.py:32-51`

---

## Execution Loop and CLI Arguments

The CLI accepts parameters for task routing, checkpoint resolution, input data files, and generation hyperparameters [prompt_rewrite/run_transformers.py:92-116](). Unset sampling CLI parameters automatically fall back to the task profile defaults (`profile.temperature`, `profile.top_p`, `profile.top_k`, `profile.presence_penalty`, `profile.max_new_tokens`) [prompt_rewrite/run_transformers.py:105-125]().

```mermaid
graph TD
    A["NaturalLanguageSpace: CLI Input"] -->|"--task t2i --ckpt ... --input ..."| B(CodeEntitySpace: main)
    B -->|"--presence-penalty"| C(CodeEntitySpace: PresencePenalty)
    B -->|"--max-new-tokens --temperature"| D(CodeEntitySpace: rewrite)
    D -->|"processor.apply_chat_template"| E(CodeEntitySpace: AutoModelForImageTextToText.generate)
    E --> F(CodeEntitySpace: core.split_thinking)
    F --> G["NaturalLanguageSpace: JSONL Output Record"]
```
*Figure 4: Bridge from Natural Language space CLI configuration to execution code entities.*

During the iteration loop over input cases, images are loaded, message structures are compiled, and generation outputs are split into thinking blocks and final rewritten prompts [prompt_rewrite/run_transformers.py:147-151]().

Sources:
- `prompt_rewrite/run_transformers.py:92-125`
- `prompt_rewrite/run_transformers.py:147-151`

---

# Page: Online Serving (serve.sh and client.py)

# Online Serving (serve.sh and client.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompt_rewrite/client.py](prompt_rewrite/client.py)
- [prompt_rewrite/serve.sh](prompt_rewrite/serve.sh)

</details>



## Purpose and Scope
This section covers the online serving subsystem for Qwen-Image-2.1 prompt enhancement checkpoints. It details how to deploy the model using an OpenAI-compatible vLLM server via `prompt_rewrite/serve.sh` and how to interact with it using the client script `prompt_rewrite/client.py` for both single prompts and batch JSONL workloads.

---

## 1. Server Deployment and Configuration (`serve.sh`)

The `prompt_rewrite/serve.sh` script launches a production-grade vLLM OpenAI-compatible API server tailored for the prompt-enhancer checkpoints (`CKPT`). It abstracts complex vLLM arguments into shell environment variables.

### Environment Parameters and Defaults
The server behavior is controlled by several optional environment variables [prompt_rewrite/serve.sh:10-21]():
- `CKPT`: Path to the prompt-enhancer checkpoint directory (required, no default) [prompt_rewrite/serve.sh:11]().
- `NAME`: Served model identifier registered with vLLM, defaulting to the basename of `CKPT` [prompt_rewrite/serve.sh:12]().
- `PORT`: Network port for the HTTP server, default `8100` [prompt_rewrite/serve.sh:13]().
- `GPUS`: Target `CUDA_VISIBLE_DEVICES`, default spans `0..TP-1` [prompt_rewrite/serve.sh:14]().
- `TP`: Tensor-parallel size, automatically inferred or set in `{1, 2, 4, 8}` [prompt_rewrite/serve.sh:15]().
- `MAX_LEN`: Maximum sequence length, default `24576` [prompt_rewrite/serve.sh:16]().
- `MEM_UTIL`: GPU memory fraction allocation, default `0.90` [prompt_rewrite/serve.sh:17]().
- `MAX_IMGS`: Maximum number of images per request (relevant for image-to-image/edit tasks), default `10` [prompt_rewrite/serve.sh:18]().
- `QUANT`: Quantization format (e.g., `fp8`), default `""` (`bf16`) [prompt_rewrite/serve.sh:19]().
- `EAGER`: Controls CUDA-graph capture (`1` enables `--enforce-eager`), default `0` [prompt_rewrite/serve.sh:20]().

### Initialization Flow and vLLM Invocation
Before invoking the server, the script performs hardware discovery and sanitizes environment variables [prompt_rewrite/serve.sh:43-58](). Specifically, it unsets stale distributed socket interface variables (`GLOO_SOCKET_IFNAME`, `TP_SOCKET_IFNAME`, `NVSHMEM_BOOTSTRAP_UID_SOCK_IFNAME`) if the target interface does not exist in `/sys/class/net/` to prevent Gloo backend initialization faults [prompt_rewrite/serve.sh:53-58]().

The core execution invokes `vllm.entrypoints.openai.api_server` with `--reasoning-parser qwen3` [prompt_rewrite/serve.sh:67-73]():

```bash
exec env CUDA_VISIBLE_DEVICES="$GPUS" "$PY" -m vllm.entrypoints.openai.api_server \
    --model "$CKPT" --served-model-name "$NAME" --port "$PORT" \
    --dtype bfloat16 "${EXTRA[@]}" \
    --tensor-parallel-size "$TP" --max-model-len "$MAX_LEN" \
    --gpu-memory-utilization "$MEM_UTIL" \
    --limit-mm-per-prompt "{\"image\": $MAX_IMGS}" \
    --reasoning-parser qwen3
```

The `--reasoning-parser qwen3` flag instructs the server to parse `` tag [prompt_rewrite/client.py:69-72, 102]().
Sources: [prompt_rewrite/client.py:62-103]()

---

## 3. Serving Architecture Diagram

The following diagram maps the logical components of the online serving subsystem to their physical script and function counterparts.

```mermaid
graph TD
    subgraph "Server_Side [serve.sh]"
        ENV["Environment_Vars<br>CKPT, PORT, TP, QUANT"] --> VLLM_INIT["vllm.entrypoints.openai.api_server"]
        VLLM_INIT --> PARSER["--reasoning-parser qwen3"]
        PARSER --> API["OpenAI_Compatible_Endpoint<br>localhost:PORT/v1"]
    end

    subgraph "Client_Side [client.py]"
        CLI["CLI_Arguments<br>--task, --model, --input"] --> PROFILE["core.get_profile()"]
        PROFILE --> PREP["image_to_data_uri() & _flatten()"]
        PREP --> REQ["openai.OpenAI() Client"]
        REQ --> STREAM["rewrite_one()<br>chat.completions.create(stream=True)"]
    end

    API -->|"HTTP / SSE"| STREAM

    Sources: [prompt_rewrite/serve.sh:1-73](), [prompt_rewrite/client.py:1-160]()
```

Sources: [prompt_rewrite/serve.sh:1-73](), [prompt_rewrite/client.py:1-160]()

---

# Page: System Prompts (t2i and edit)

# System Prompts (t2i and edit)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompt_rewrite/prompts/system_prompt_edit.txt](prompt_rewrite/prompts/system_prompt_edit.txt)
- [prompt_rewrite/prompts/system_prompt_t2i.txt](prompt_rewrite/prompts/system_prompt_t2i.txt)

</details>



This page details the technical rules, structural directives, and operational contracts defined in `prompt_rewrite/prompts/system_prompt_t2i.txt` and `prompt_rewrite/prompts/system_prompt_edit.txt`. These system prompts govern how raw user inputs—either for text-to-image (t2i) generation or image-to-image editing (edit)—are translated into structured, unambiguous directives and JSON schemas consumable by the Qwen-Image-2.1 execution pipelines.

---

## 1. Text-to-Image Prompt Architecture (`system_prompt_t2i.txt`)

The text-to-image prompt rewriter transforms a user's brief into a single, detailed English paragraph paired with a specific aspect ratio field (`wh_ratio`) [prompt_rewrite/prompts/system_prompt_t2i.txt:1-6](). The model acts as an objective observer reporting the contents of a finished frame rather than interacting with the user or renderer [prompt_rewrite/prompts/system_prompt_t2i.txt:3-6]().

The rewrite process follows an enforced eight-step sequential pipeline where later steps never revise earlier ones [prompt_rewrite/prompts/system_prompt_t2i.txt:8-9]():

1. **Read & Split Brief:** Separate fixed user constraints (text strings, named objects, counts, colors, positions, aspect ratios) from open design space (everything unspecified) [prompt_rewrite/prompts/system_prompt_t2i.txt:11-28]().
2. **Fix the Frame (`wh_ratio`):** Determine orientation and aspect ratio (`3:2`, `2:3`, `1:1`, `16:9`, etc.). The ratio must live exclusively in the `wh_ratio` JSON field and never inside the descriptive text [prompt_rewrite/prompts/system_prompt_t2i.txt:29-42]().
3. **Opening Sentence:** Write an approximately 20-word opening sentence establishing the medium, style, subject, background, and orientation: `The image is a ⟨vertical / wide / square / tall⟩ ⟨style⟩ ⟨medium⟩ of ⟨subject⟩, ⟨background and palette⟩` [prompt_rewrite/prompts/system_prompt_t2i.txt:43-56]().
4. **Inventory:** Establish spatial layout (8 to 14 positional phrases reaching corners and edges) and exact text strings in reading order before writing prose [prompt_rewrite/prompts/system_prompt_t2i.txt:57-68]().
5. **Walk the Frame:** Describe regional layouts (background, top band, body, bottom band) or single subjects sequentially, anchoring roughly a third of sentences with explicit positional phrasing [prompt_rewrite/prompts/system_prompt_t2i.txt:69-97]().
6. **Set Text:** Format legible text strings in straight double quotes using their native script (Chinese, Russian, Korean, Japanese, Arabic, etc.), defining typographic attributes like weight and color [prompt_rewrite/prompts/system_prompt_t2i.txt:98-114]().
7. **Lighting Sentence:** Explicitly state light source, direction, quality, and shadows in a dedicated sentence or integrated surface description [prompt_rewrite/prompts/system_prompt_t2i.txt:115-125]().
8. **Close Frame:** Conclude with a single summary sentence capturing overall composition, balance, symmetry, palette, style, and mood [prompt_rewrite/prompts/system_prompt_t2i.txt:126-136]().

```mermaid
graph TD
    UserBrief["User Input Brief"] --> Step1["Step 1: Split Fixed vs Open"]
    Step1 --> Step2["Step 2: Fix Frame wh_ratio"]
    Step2 --> Step3["Step 3: Opening Sentence"]
    Step3 --> Step4["Step 4: Inventory Positions & Text"]
    Step4 --> Step5["Step 5: Walk the Frame"]
    Step5 --> Step6["Step 6: Set Text Strings"]
    Step6 --> Step7["Step 7: Lighting Definition"]
    Step7 --> Step8["Step 8: Closing Composition Summary"]
    Step8 --> JSONOutput["Structured JSON Record: positive_prompt & wh_ratio"]

    subgraph CodeSpace ["Code Entity Space"]
        PECore["prompt_rewrite/pe_core.py"]
        T2IProfile["Profile(task='t2i')"]
        Record["Record Schema"]
    end

    UserBrief --> PECore
    PECore --> T2IProfile
    JSONOutput --> Record
```
*Sources: `prompt_rewrite/prompts/system_prompt_t2i.txt:1-137`*, `prompt_rewrite/pe_core.py`

---

## 2. Image Editing Prompt Architecture (`system_prompt_edit.txt`)

The image editing prompt rewriter (`system_prompt_edit.txt`) handles ambiguous or vague edit instructions coupled with reference images [prompt_rewrite/prompts/system_prompt_edit.txt:18](). It establishes strict linguistic boundaries and execution rules.

### 2.1 Language Disambiguation Rules
The prompt defines two entirely separate language decisions that must never be conflated [prompt_rewrite/prompts/system_prompt_edit.txt:3-16]():
1. **Descriptive Prose (External):** All words outside double quotes (describing the diffusion scene) follow the user instruction's language (Chinese instructions yield Chinese descriptions; English or any other language yields English descriptions) [prompt_rewrite/prompts/system_prompt_edit.txt:5-9]().
2. **Rendered Text (Internal Quotes):** Text rendered inside double quotes follows a strict priority order:
   - User-specified text or target language (e.g., "write in Thai") [prompt_rewrite/prompts/system_prompt_edit.txt:11]().
   - The dominant language of the input image's existing text [prompt_rewrite/prompts/system_prompt_edit.txt:12]().
   - The language of the user instruction itself [prompt_rewrite/prompts/system_prompt_edit.txt:13]().

### 2.2 Attribute Disentanglement and Invariants
The governing principle for image editing is **Attribute Disentanglement at Full Strength** [prompt_rewrite/prompts/system_prompt_edit.txt:26-28](). The model must guard against two symmetric failure modes:
* **Leakage:** Modifying attributes or regions not specified by the user (e.g., regrading color during a sharpen operation) [prompt_rewrite/prompts/system_prompt_edit.txt:32]().
* **Under-editing:** Applying the requested change too faintly, resulting in an output indistinguishable from the input [prompt_rewrite/prompts/system_prompt_edit.txt:33-34]().

Identity (facial features, personal accessories, exact product markings) and rendering medium (photograph, anime, sketch, 3D render) serve as core invariants that survive every edit unless explicitly targeted [prompt_rewrite/prompts/system_prompt_edit.txt:43]().

```mermaid
graph TD
    EditInput["User Edit Brief + Input Images"] --> LangSplit["Dual Language Routing"]
    LangSplit --> ProseLang["Descriptive Prose: Match User Instruction Language"]
    LangSplit --> RenderLang["Rendered Text Quotes: Priority (User Spec -> Image Dominant -> Instruction Lang)"]
    
    ProseLang --> Disentangle["Attribute Disentanglement Engine"]
    RenderLang --> Disentangle
    
    Disentangle --> CheckLeak["Prevent Leakage (Hold Untargeted Attributes)"]
    Disentangle --> CheckUnder["Prevent Under-Editing (Full Strength Target Modification)"]
    CheckLeak --> FinalEditDirective["Actionable Editing Directive"]
    CheckUnder --> FinalEditDirective

    subgraph CodeSpaceEdit ["Code Entity Space"]
        EditProfile["Profile(task='edit')"]
        CaseLoader["prompt_rewrite/pe_core.py Case Loading"]
        VLLMExecutor["run_vllm.py / run_transformers.py"]
    end

    EditInput --> EditProfile
    EditProfile --> CaseLoader
    FinalEditDirective --> VLLMExecutor
```
*Sources: `prompt_rewrite/prompts/system_prompt_edit.txt:1-54`*, `prompt_rewrite/pe_core.py`

---

## 3. JSON Output Contract and Schema Integration

Both `system_prompt_t2i.txt` and `system_prompt_edit.txt` enforce a strict JSON output contract when processed through the backend execution scripts (`prompt_rewrite/run_vllm.py` and `prompt_rewrite/run_transformers.py`). 

The generated records conform to a shared schema managed by `prompt_rewrite/pe_core.py`:
* `positive_prompt`: The synthesized English (or prose-compliant) description.
* `wh_ratio`: The chosen aspect ratio string (e.g., `1:1`, `16:9`, `3:2`).
* `ratio_follow`: Boolean or status indicating adherence to user aspect ratio constraints.
* `parse_ok`: Validation flag verifying that the language model emitted valid JSON matching the expected keys.

---
Sources: `prompt_rewrite/prompts/system_prompt_t2i.txt`, `prompt_rewrite/prompts/system_prompt_edit.txt`, `prompt_rewrite/pe_core.py`

---

# Page: Example Data and Assets

# Example Data and Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompt_rewrite/data/edit_example.jsonl](prompt_rewrite/data/edit_example.jsonl)
- [prompt_rewrite/data/images/1412128.png](prompt_rewrite/data/images/1412128.png)
- [prompt_rewrite/data/images/1549226_a.png](prompt_rewrite/data/images/1549226_a.png)
- [prompt_rewrite/data/t2i_example.jsonl](prompt_rewrite/data/t2i_example.jsonl)

</details>



This section covers the example data formats and sample assets utilized within the `prompt_rewrite/` subsystem for both Text-to-Image (T2I) and image editing tasks. These example files serve as structural references for batch inference scripts and API integration.

## Purpose and Scope

The `prompt_rewrite/data/` directory contains JSONL (JSON Lines) input templates and sample image assets (`.png`) used to test, validate, and demonstrate offline and online prompt rewriting pipelines [prompt_rewrite/data/t2i_example.jsonl:1-3] [prompt_rewrite/data/edit_example.jsonl:1-4]. This page details the formatting schemas for text-to-image and editing JSONL records, along with the organization of accompanying sample images.

Sources:
- `prompt_rewrite/data/t2i_example.jsonl`
- `prompt_rewrite/data/edit_example.jsonl`

---

## Text-to-Image (T2I) JSONL Format

The T2I input file `prompt_rewrite/data/t2i_example.jsonl` defines records for translating simple user text prompts into structured rewriting formats optimized for DiT generation. Each line is a self-contained JSON object.

### Schema Definition

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | `string` | Unique identifier for the generation task. |
| `prompt` | `string` | Raw user input prompt (can be in any language, e.g., Chinese or English). |

### Example File Contents

```jsonl
{"id": "t2i_1", "prompt": "一只在雨中弹吉他的柯基"}
{"id": "t2i_2", "prompt": "cyberpunk noodle stall at night, wide shot"}
{"id": "t2i_3", "prompt": "minimalist poster for a jazz festival"}
```

Sources:
- `prompt_rewrite/data/t2i_example.jsonl:1-3`

---

## Image Editing JSONL Format

The editing input file `prompt_rewrite/data/edit_example.jsonl` structures multi-modal editing and manipulation prompts. It associates text instructions with one or more input images and categorizes the specific operation type.

### Schema Definition

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | `string` | Unique identifier for the editing task. |
| `prompt` | `string` | Text instructions describing the requested edit (supports tag syntax like `<image1>`). |
| `input_images` | `array of strings` | Relative paths to input images stored in the asset directory. |
| `task_type` | `string` | Categorization of the edit type (e.g., `single_scene_complex`, `text_edit`, `basic_edit`, `multi_portrait`). |

### Example File Contents

```jsonl
{"id": "1412128", "prompt": "Depict this symbol as a flag waving in the sky", "input_images": ["images/1412128.png"], "task_type": "single_scene_complex"}
{"id": "1412215", "prompt": "Translate into Hindi.", "input_images": ["images/1412215.png"], "task_type": "text_edit"}
{"id": "1413730", "prompt": "can u this image so that the head twist to the left while the body and arms not moved", "input_images": ["images/1413730.png"], "task_type": "basic_edit"}
{"id": "1549226", "prompt": "将<image1>中的人物和<image2>中的人物置入一个现代抖音直播间的场景中，生成一张两人并排坐在直播桌后共同面向镜头介绍产品的合影照片。保持两位人物的面部特征、发型和服装外观完全不变。", "input_images": ["images/1549226_a.png", "images/1549226_b.png"], "task_type": "multi_portrait"}
```

Sources:
- `prompt_rewrite/data/edit_example.jsonl:1-4`

---

## Sample Images and Asset Layout

Sample images referenced in editing tasks are stored under the `prompt_rewrite/data/images/` directory. These assets are consumed by the inference pipelines (`run_vllm.py` or `run_transformers.py`) via local file loading or data URI encoding.

### Directory Structure

```mermaid
graph TD
    A["prompt_rewrite/data/"] --> B["t2i_example.jsonl"]
    A --> C["edit_example.jsonl"]
    A --> D["images/"]
    D --> E["1412128.png"]
    D --> F["1412215.png"]
    D --> G["1413730.png"]
    D --> H["1549226_a.png"]
    D --> I["1549226_b.png"]
```

Sources:
- `prompt_rewrite/data/edit_example.jsonl:1-4`
- `prompt_rewrite/data/images/1412128.png`
- `prompt_rewrite/data/images/1549226_a.png`

---

## Data Flow for Example Processing

When execution scripts parse these JSONL files, they initialize task profiles and feed records through the prompt rewriting engine.

```mermaid
sequenceDiagram
    participant JSONL as "JSONL File\n(edit_example.jsonl)"
    participant Loader as "Case Loader\n(pe_core)"
    participant Processor as "AutoProcessor\n(Transformers/vLLM)"
    participant Model as "Qwen-Image-2.1 Rewriter"

    JSONL->>Loader: "Read record (prompt, input_images, task_type)"
    Loader->>Loader: "Resolve relative paths under images/"
    Loader->>Processor: "Construct messages with image tags & URIs"
    Processor->>Model: "Tokenize text and encode vision inputs"
    Model--Y->Processor: "Generate structured JSON response"
```

Sources:
- `prompt_rewrite/data/edit_example.jsonl:1-4`

---

# Page: Deployment & Environment

# Deployment & Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [prompt_rewrite/requirements.txt](prompt_rewrite/requirements.txt)

</details>



The purpose of this page is to provide a high-level overview of the runtime environments, dependency management strategies, and high-performance serving stacks required to execute both the Qwen-Image-2.1 generation pipeline and its associated prompt rewriting subsystem. 

Because this is a parent page, deep configuration steps and installation nuances are kept brief. For comprehensive details, refer to the designated child pages:
- For specific version constraints and framework alignment, see [Dependencies and Versions](#3.1).
- For serving frameworks like `vLLM-Omni` and `SGLang`, see [High-Performance Serving (vLLM-Omni, SGLang, FlagOS)](#3.2).

---

## 3.1 Dependencies and Versions

Running Qwen-Image-2.1 and its prompt rewriter requires carefully matched library versions. Specifically, the prompt rewriting subsystem relies on components tailored for the `qwen3_5` architecture family, making version alignment critical [prompt_rewrite/requirements.txt:1-3](). 

The ecosystem utilizes pinned dependencies for PyTorch, Transformers, and vLLM to maintain stability across offline batch processing, interactive pipelines, and online server deployments [prompt_rewrite/requirements.txt:1-18](). Standard interactive setups also require `diffusers` integrated via Day-0 pull requests, alongside `accelerate` and `pillow` for image handling [README.md:40-46]().

For a complete breakdown of version requirements, rationale for specific pins, and compatibility tables, see [Dependencies and Versions](#3.1).

```mermaid
graph TD
    sub5["NaturalLanguageSpace:EnvironmentSetup"] --> ent5["CodeEntitySpace:prompt_rewrite/requirements.txt"]
    sub6["NaturalLanguageSpace:DayZeroDiffusers"] --> ent6["CodeEntitySpace:README.md"]
    
    ent5 -->|"pins"| v1["transformers==5.4.0"]
    ent5 -->|"pins"| v2["vllm==0.19.1"]
    ent5 -->|"pins"| v3["torch==2.10.0"]
    ent6 -->|"requires"| d1["diffusers>=0.x"]
    ent6 -->|"requires"| d2["accelerate"]

    style sub5 fill:none,stroke:#000,stroke-width:1px
    style sub6 fill:none,stroke:#000,stroke-width:1px
    style ent5 fill:none,stroke:#000,stroke-width:1px
    style ent6 fill:none,stroke:#000,stroke-width:1px
    style v1 fill:none,stroke:#000,stroke-width:1px
    style v2 fill:none,stroke:#000,stroke-width:1px
    style v3 fill:none,stroke:#000,stroke-width:1px
    style d1 fill:none,stroke:#000,stroke-width:1px
    style d2 fill:none,stroke:#000,stroke-width:1px
```
*Diagram 1: Mapping natural language environment requirements to configuration code entities (`prompt_rewrite/requirements.txt` and `README.md`).*

Sources: `prompt_rewrite/requirements.txt:1-19`, `README.md:38-46`

---

## 3.2 High-Performance Serving (vLLM-Omni, SGLang, FlagOS)

Production deployment of Qwen-Image-2.1 benefits from high-throughput serving engines capable of advanced optimizations such as prefix KV caching, Tensor Parallelism (TP), Ulysses/Ring parallelism, and CUDA Graph execution [README.md:32-33](). 

Day-0 integrations provide multiple pathways for serving:
- **vLLM-Omni**: Powers high-performance REST APIs via `vllm serve --omni`, supporting step-wise execution and FP8 quantization [README.md:32]().
- **SGLang**: Offers specialized CLI options and component offloading for diffusion workloads [README.md:33]().
- **Alternative Runtimes**: LightX2V and ComfyUI offer accelerated execution and community workflow templates for image editing and text-to-image tasks [README.md:31-34]().

For detailed deployment instructions, server configurations, and hardware acceleration guides (including non-NVIDIA environments), see [High-Performance Serving (vLLM-Omni, SGLang, FlagOS)](#3.2).

```mermaid
graph TD
    sub7["NaturalLanguageSpace:ProductionServing"] --> ent7["CodeEntitySpace:README.md"]
    
    ent7 -->|"supports"| s1["vLLM-Omni"]
    ent7 -->|"supports"| s2["SGLang"]
    ent7 -->|"supports"| s3["LightX2V"]
    ent7 -->|"supports"| s4["ComfyUI"]
    
    s1 -->|"enables"| f1["PrefixKVCache"]
    s2 -->|"enables"| f2["CUDAGraphs"]

    style sub7 fill:none,stroke:#000,stroke-width:1px
    style ent7 fill:none,stroke:#000,stroke-width:1px
    style s1 fill:none,stroke:#000,stroke-width:1px
    style s2 fill:none,stroke:#000,stroke-width:1px
    style s3 fill:none,stroke:#000,stroke-width:1px
    style s4 fill:none,stroke:#000,stroke-width:1px
    style f1 fill:none,stroke:#000,stroke-width:1px
    style f2 fill:none,stroke:#000,stroke-width:1px
```
*Diagram 2: Mapping production serving frameworks mentioned in the README to execution backend features.*

Sources: `README.md:30-34`

---

# Page: Dependencies and Versions

# Dependencies and Versions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompt_rewrite/requirements.txt](prompt_rewrite/requirements.txt)

</details>



## Purpose and Scope

This page documents the runtime environment requirements and pinned dependency versions specified in `prompt_rewrite/requirements.txt` [prompt_rewrite/requirements.txt:1-18](). These packages govern the prompt-rewriting subsystem (supporting both offline batch processing and online serving workflows for text-to-image and image editing tasks). 

Crucially, specific versions such as `transformers==5.4.0` and `vllm==0.19.1` are strictly mandated because the prompt rewriter relies on the `qwen3_5` multimodal model architecture, which introduces unique tokenization handles, multi-modal token type management, and specialized tensor structures [prompt_rewrite/requirements.txt:2-3]().

---

## Dependency Breakdown and Architectural Significance

The environment is strictly pinned to guarantee reproducible parsing behavior, correct handling of image-text interleaving, and compatibility with the `qwen3_5` model structures utilized by execution entrypoints.

### Core Model & Tokenization Packages
* **`transformers==5.4.0`**: Provides the foundational model classes (`AutoModelForImageTextToText`, `AutoProcessor`) required to load and run inference against the `qwen3_5` architecture [prompt_rewrite/requirements.txt:3](). Version `5.4.0` introduces core schema updates for multimodal inputs and multi-image token handling.
* **`tokenizers==0.22.1`**: Handles fast vocabulary encoding and decoding, ensuring alignment with the tokenizer configurations baked into the `qwen3_5` checkpoints [prompt_rewrite/requirements.txt:4]().
* **`huggingface_hub==1.27.0`**: Manages remote asset downloads, model snapshot caching, and revision verification from the Hugging Face Hub [prompt_rewrite/requirements.txt:5]().

### Deep Learning Runtime
* **`torch==2.10.0` & `torchvision==0.25.0`**: The core tensor computation and vision preprocessing backends [prompt_rewrite/requirements.txt:7-8](). These versions are tested for native CUDA/FlashAttention kernels utilized by `qwen3_5` attention blocks.
* **`accelerate==1.11.0`**: Simplifies multi-GPU dispatch, device placement, and weight loading for large-scale reference pipelines [prompt_rewrite/requirements.txt:6]().

### High-Throughput Serving and API Clients
* **`vllm==0.19.1`**: Powers high-performance batch offline inference (`run_vllm.py`) and OpenAI-compatible online serving (`serve.sh`) [prompt_rewrite/requirements.txt:12-13](). Version `0.19.1` matches the specific kernel requirements and PagedAttention optimizations needed for `qwen3_5` generation loops.
* **`openai==2.21.0`**: Acts as the client-side communication bridge for interacting with the online serving stack (`client.py`) [prompt_rewrite/requirements.txt:12-14]().

### Parsing Robustness and Utilities
* **`pillow==11.1.0`**: Manages image loading, resizing, and Data URI conversions (`data:image/...`) [prompt_rewrite/requirements.txt:9]().
* **`tqdm==4.67.1`**: Provides progress bars for batch processing loops [prompt_rewrite/requirements.txt:10]().
* **`json-repair>=0.5`**: An optional resilience layer used to automatically correct nearly-valid JSON outputs from the LLM (e.g., trailing commas or stray quotes) [prompt_rewrite/requirements.txt:16-18](). Without it, strict parsing handles fully valid outputs, but `json-repair` prevents job failures on marginal syntax drift.

```mermaid
title "Dependency Ecosystem to Code Entity Mapping"
graph TD
    ReqFile[""prompt_rewrite/requirements.txt""] --> Trans[""transformers==5.4.0""]
    ReqFile --> VLLM[""vllm==0.19.1""]
    ReqFile --> Torch[""torch==2.10.0""]
    ReqFile --> Repair[""json-repair>=0.5""]

    Trans --> ModelCode[""AutoModelForImageTextToText""]
    Trans --> ProcCode[""AutoProcessor""]
    
    VLLM --> BatchScript[""run_vllm.py""]
    VLLM --> ServerScript[""serve.sh""]
    
    Repair --> ParserCode[""pe_core parsing logic""]
```
*Sources: [prompt_rewrite/requirements.txt:1-18]()*

---

## Execution Path Dependency Mapping

Different scripts within the prompt-rewriting subsystem rely on specific subsets of these dependencies. The mapping below outlines how the runtime packages interface with operational scripts:

```mermaid
title "Execution Path Package Dependencies"
graph LR
    subgraph "Offline Batch Pipeline"
        V1[""run_vllm.py""] --> VLLMDep[""vllm==0.19.1""]
        V1 --> TorchDep[""torch==2.10.0""]
    end

    subgraph "Transformers Reference Pipeline"
        V2[""run_transformers.py""] --> TransDep[""transformers==5.4.0""]
        V2 --> AccelDep[""accelerate==1.11.0""]
    end

    subgraph "Online Serving and Client"
        V3[""serve.sh""] --> VLLMDep
        V4[""client.py""] --> OpenAIDep[""openai==2.21.0""]
    end
```
*Sources: [prompt_rewrite/requirements.txt:1-18]()*

---

# Page: High-Performance Serving (vLLM-Omni, SGLang, FlagOS)

# High-Performance Serving (vLLM-Omni, SGLang, FlagOS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page provides technical documentation on deploying and serving the **Qwen-Image-2.1** 7B single-stream Diffusion Transformer (DiT) model using high-performance serving frameworks [README.md:14-34](). It details production-grade inference pipelines via **vLLM-Omni** and **SGLang**, multi-dimensional parallelism strategies, quantization techniques, and hardware acceleration pathways on non-NVIDIA platforms utilizing **FlagOS** and related runtime stacks [README.md:32-34]().

---

## 1. vLLM-Omni REST API Serving

The **vLLM-Omni** framework provides Day-0 production serving capabilities tailored for diffusion models and unified multimodal architectures [README.md:32](). It replaces traditional iterative Python loops with optimized engine execution primitives.

### Key Engine Features

- **Step-Wise Execution**: Decouples the diffusion denoising loop into managed scheduler steps, allowing concurrent batching of requests across different timesteps [README.md:32]().
- **Prefix KV Caching**: Shares common prefix representations (such as system prompts, style templates, and reference image embeddings) across requests to reduce memory overhead and time-to-first-token/step [README.md:32]().
- **CUDA Graph Decode**: Captures execution kernels into CUDA graphs to eliminate CPU launch overhead during the multi-step denoising phase [README.md:32]().
- **FP8 Quantization**: Supports 8-bit floating-point weight and activation quantization to shrink the memory footprint of the 7B DiT model and increase token/step throughput [README.md:32]().

### Serving Command

To launch Qwen-Image-2.1 using the vLLM-Omni REST API interface, execute the server daemon with appropriate tensor parallelism (TP) and quantization flags:

```bash
python -m vllm.entrypoints.openai.api_server \
    --model Qwen/Qwen-Image-2.1 \
    --omni \
    --tensor-parallel-size 2 \
    --quantization fp8 \
    --enable-prefix-caching \
    --port 8000
```

Sources: [README.md:32-32]()

---

## 2. SGLang-Diffusion CLI & Serving

**SGLang** provides native Day-0 support for Qwen-Image-2.1, introducing specialized scheduling and memory management primitives for diffusion workloads [README.md:33]().

### Architecture & Optimization Techniques

- **Cache-DiT**: Optimizes attention block execution in DiT layers by caching redundant KV states across diffusion steps [README.md:33]().
- **Multi-Dimensional Parallelism**: Supports Tensor Parallelism (TP), Megatron-Ulysses, Ring Attention, and Classifier-Free Guidance (CFG) parallel execution modes to scale across multi-node GPU clusters [README.md:33]().
- **Component Offload**: Dynamically offloads text encoders (e.g., Qwen language backbone components) to CPU memory or secondary storage when idle during heavy iterative image generation steps [README.md:33]().

### Serving Command

To run Qwen-Image-2.1 via the SGLang runtime:

```bash
python -m sglang.launch_server \
    --model-path Qwen/Qwen-Image-2.1 \
    --tp-size 2 \
    --enable-cache-dit \
    --port 30000
```

Sources: [README.md:33-33]()

---

## 3. Parallelism, Quantization, and Non-NVIDIA Hardware (FlagOS)

Scaling Qwen-Image-2.1 across diverse hardware topologies requires careful coordination of memory layout, compilation backends, and parallelism topologies.

### Parallelism Strategies

| Parallelism Type | Scope / Target | Description |
|---|---|---|
| **Tensor Parallelism (TP)** | Intra-node / Intra-layer | Splits individual DiT attention and MLP projection weights across multiple GPUs [README.md:32](). |
| **Megatron-Ulysses** | Sequence length | Distributes sequence chunks across attention heads to accelerate long-context multi-reference editing workflows [README.md:32](). |
| **CFG Parallelism** | Batch dimension | Splits conditional and unconditional forward passes onto separate worker groups to optimize Classifier-Free Guidance overhead [README.md:33](). |

### Non-NVIDIA Hardware Acceleration (FlagOS & FlagGems)

For deployments on non-NVIDIA architectures (such as alternative accelerator hardware), integration with **FlagOS** and **FlagGems** provides optimized operator kernels and compilation runtimes. These layers translate PyTorch operations into hardware-native instruction sets, ensuring that high-performance primitives like prefix KV caching and CUDA/accelerator graph equivalents function efficiently outside the CUDA ecosystem [README.md:32-33]().

Sources: [README.md:32-33]()

---

## 4. Serving Architecture & Request Flow

The following diagram illustrates the execution flow from an incoming client REST API request through the high-performance serving engines down to the single-stream DiT layers.

```mermaid
graph TD
    Client[Client REST API Request] -->|HTTP / JSON| API[vLLM-Omni / SGLang Server]
    API -->|Prompt Parsing & Prefix Match| Engine[Execution Engine]
    Engine -->|Prefix KV Caching| Cache[(Prefix KV Cache)]
    Engine -->|Step-Wise Scheduler| DiT[QwenImage21Pipeline / DiT Layers]
    DiT -->|CUDA Graph / Cache-DiT| Hardware[GPU / FlagOS Accelerator]
    Hardware -->|Rendered Tensor| Output[Generated Image / RGBA Asset]

    subgraph "Serving Framework Layer"
        API
        Engine
        Cache
    end

    subgraph "Model Execution Layer"
        DiT
        Hardware
    end
```

Sources: [README.md:32-33]()

---

## 5. System to Code Entity Mapping

This diagram bridges user-facing serving concepts and natural language parameters to their underlying runtime classes, CLI arguments, and engine entrypoints.

```mermaid
graph LR
    UserReq["User Prompt & Reference Images"] --> CLIParam["vllm serve --omni / sglang.launch_server"]
    CLIParam --> EngineClass["QwenImage21Pipeline"]
    
    subgraph "Code Entity Space"
        EngineClass --> DiTBlock["Single-Stream DiT Layers (32 Layers)"]
        DiTBlock --> KVManager["Prefix KV Cache / Cache-DiT"]
        KVManager --> ParallelExec["TP / Ulysses / CFG Parallelism"]
    end
```

Sources: [README.md:14-33]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [prompt_rewrite/README.md](prompt_rewrite/README.md)
- [prompt_rewrite/prompts/system_prompt_edit.txt](prompt_rewrite/prompts/system_prompt_edit.txt)
- [prompt_rewrite/prompts/system_prompt_t2i.txt](prompt_rewrite/prompts/system_prompt_t2i.txt)

</details>



## Purpose and Scope
This page provides comprehensive technical definitions for repository-specific terms, architectural concepts, failure modes, and operational parameters used across the Qwen-Image-2.1 codebase and its prompt-rewriting subsystem. Each definition outlines the underlying mechanism, role in data flow, and relevant code pointers.

---

## Technical Definitions

### Block-Causal Attention
An attention variant utilized within the single-stream Diffusion Transformer (`DiT`) layers. It balances global context aggregation for text tokens with restricted spatial receptive fields for visual tokens, optimizing multi-modal cross-attention.

Sources: [`README.md:14-18`]()

### Canvas Image
The primary base image or reference plane upon which an image-editing operation or outpainting task is performed. In `prompt_rewrite/`, the canvas aspect ratio is dictated either by the model's generated `wh_ratio` or inherited via `ratio_follow`.

Sources: [`prompt_rewrite/README.md:111-114`]()

### CUDA Graph
A hardware-level execution optimization technique capturing sequences of CUDA kernels into a static graph structure. This eliminates CPU launch overhead during repetitive diffusion denoising steps or vLLM text generation decodes.

Sources: [`README.md:32-33`]()

### Data URI
A uniform resource identifier scheme used to inline image binary data directly into multimodal LLM chat payloads via base64 encoding (`data:image/png;base64,...`), avoiding disk roundtrips during online/offline API serving.

Sources: [`prompt_rewrite/README.md:60-64`]()

### DiT (Diffusion Transformer)
The core visual generation architecture of Qwen-Image-2.1. It relies on 32 Single-Stream DiT layers to process unified text and visual tokens without separate cross-attention modules.

Sources: [`README.md:14-15`]()

### FlagGems
A high-performance operator acceleration library integrated into serving environments to optimize tensor operations across diverse hardware backends.

Sources: [`README.md:34`]()

### Flow Matching
A generative modeling framework used for continuous normalizing flows during diffusion training and inference, replacing traditional noise-prediction objectives with velocity-field regression.

Sources: [`README.md:16-21`]()

### Leakage
A critical failure mode in image editing where the model unintentionally modifies image regions, styles, or subjects that were explicitly excluded from the user's edit instruction.

Sources: [`prompt_rewrite/prompts/system_prompt_edit.txt:32-33`]()

### Outpainting
An image editing operation that extends the canvas outward beyond its original boundaries, requiring the model to generate physically coherent new visual regions.

Sources: [`prompt_rewrite/prompts/system_prompt_edit.txt:49-50`]()

### Parse_ok
A boolean flag (`true` or `false`) within output records indicating whether the LLM prompt-enhancer output successfully parsed as the expected JSON answer contract.

Sources: [`prompt_rewrite/README.md:104-127`]()

### PE / t2i / edit
**PE** refers to the Prompt Enhancer subsystem (`prompt_rewrite/`). It branches into two specific tasks: **`t2i`** (Text-to-Image prompt expansion) and **`edit`** (Image Editing instruction rewriting).

Sources: [`prompt_rewrite/README.md:1-9`]()

### Prefix KV Cache
An optimization technique that caches and reuses Key-Value states for shared prompt prefixes (such as system prompts and multi-image templates) across inference batches to lower time-to-first-token latency.

Sources: [`README.md:18-33`]()

### Presence_penalty
A generation parameter used in transformers pipelines to penalize new tokens based on their presence in the generated text so far, preventing repetitive descriptions during prompt expansion.

Sources: [`prompt_rewrite/README.md:32-55`]()

### Profile
A configuration structure (defined in `pe_core.py`) that encapsulates task-specific parameters, system prompt paths, and schema validators for prompt rewriting.

Sources: [`prompt_rewrite/README.md:30-38`]()

### Ratio_follow
An output field unique to the `edit` task specifying which input image (e.g., `"<image1>"`) dictates the aspect ratio of the output canvas.

Sources: [`prompt_rewrite/README.md:108-115`]()

### RGBA
An image color format consisting of Red, Green, Blue, and Alpha channels. Qwen-Image-2.1 natively generates transparent images using alpha transparency via specialized prompt instructions.

Sources: [`README.md:19-120`]()

### TP (Tensor Parallelism)
A model-parallel strategy that splits individual transformer weight matrices across multiple GPUs (e.g., `--tp 2`) to accommodate large checkpoints within limited VRAM.

Sources: [`prompt_rewrite/README.md:55-56`]()

### Under-editing
A failure mode in image editing where the applied modification is too subtle or faint, causing the final output to be nearly indistinguishable from the unedited source image.

Sources: [`prompt_rewrite/prompts/system_prompt_edit.txt:34-35`]()

### vLLM-Omni
A high-performance serving stack providing step-wise execution, prefix KV caching, CUDA Graph decoding, and FP8 quantization for Qwen-Image-2.1.

Sources: [`README.md:32-33`]()

### Wh_ratio
An output field storing the selected aspect ratio string (e.g., `"16:9"`, `"1:1"`, `"2048x2048"`) used to initialize the generation canvas.

Sources: [`prompt_rewrite/README.md:102-113`]()

---

## System to Code Entity Mapping

The following diagrams bridge the natural language concepts of the prompting and generation pipelines to their concrete code entities.

### Prompt Rewriting Data Flow & Code Entities

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        UserInput["Raw User Prompt & Images"]
        TaskSelection["Task Selection (t2i / edit)"]
        EnhancedPrompt["Rewritten Descriptive Prompt"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        CoreModule["pe_core.py"]
        ProfileObj["Profile Dataclass"]
        InferenceEngine["run_vllm.py / run_transformers.py"]
        JSONOutput["Output Record (positive_prompt, wh_ratio, ratio_follow, parse_ok)"]
    end

    UserInput --> CoreModule
    TaskSelection --> ProfileObj
    CoreModule --> InferenceEngine
    InferenceEngine --> JSONOutput
    JSONOutput --> EnhancedPrompt
```

Sources: [`prompt_rewrite/README.md:26-38`]()

### Diffusion Pipeline Execution Mapping

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        TextQuery["Text Prompt / RGBA Request"]
        ImageRefs["Reference Images (Up to 10)"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        DiffusersPipeline["QwenImage21Pipeline"]
        DiTBackbone["32 Single-Stream DiT Layers"]
        FlowMatcher["Flow Matching Scheduler"]
    end

    TextQuery --> DiffusersPipeline
    ImageRefs --> DiffusersPipeline
    DiffusersPipeline --> DiTBackbone
    DiTBackbone --> FlowMatcher
```

Sources: [`README.md:14-20`, `README.md:52-111`]()