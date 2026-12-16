<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/InternLM-XComposer · page 3 Projects · fetched 2026-11-19 -->

# Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [InternLM-XComposer-2.5-OmniLive/README.md](InternLM-XComposer-2.5-OmniLive/README.md)
- [InternLM-XComposer-2.5-OmniLive/README_CN.md](InternLM-XComposer-2.5-OmniLive/README_CN.md)
- [InternLM-XComposer-2.5-OmniLive/__init__.py](InternLM-XComposer-2.5-OmniLive/__init__.py)
- [InternLM-XComposer-2.5-OmniLive/benchmarks/SimHei.ttf](InternLM-XComposer-2.5-OmniLive/benchmarks/SimHei.ttf)
- [InternLM-XComposer-2.5-OmniLive/benchmarks/__init__.py](InternLM-XComposer-2.5-OmniLive/benchmarks/__init__.py)
- [InternLM-XComposer-2.5-OmniLive/benchmarks/mlvu/__init__.py](InternLM-XComposer-2.5-OmniLive/benchmarks/mlvu/__init__.py)
- [InternLM-XComposer-2.5-OmniLive/benchmarks/mlvu/eval_mlvu.py](InternLM-XComposer-2.5-OmniLive/benchmarks/mlvu/eval_mlvu.py)
- [InternLM-XComposer-2.5-OmniLive/benchmarks/mlvu/json/1_plotQA.json](InternLM-XComposer-2.5-OmniLive/benchmarks/mlvu/json/1_plotQA.json)
- [InternLM-XComposer-2.5-OmniLive/benchmarks/mlvu/json/2_needle.json](InternLM-XComposer-2.5-OmniLive/benchmarks/mlvu/json/2_needle.json)
- [InternLM-XComposer-2.5-OmniLive/benchmarks/mlvu/json/3_ego.json](InternLM-XComposer-2.5-OmniLive/benchmarks/mlvu/json/3_ego.json)
- [InternLM-XComposer-2.5-OmniLive/benchmarks/mlvu/json/4_count.json](InternLM-XComposer-2.5-OmniLive/benchmarks/mlvu/json/4_count.json)
- [README.md](README.md)
- [docs/install.md](docs/install.md)
- [docs/install_CN.md](docs/install_CN.md)
- [finetune/ds_config_zero2.json](finetune/ds_config_zero2.json)
- [projects/DualFocus/README.md](projects/DualFocus/README.md)
- [projects/DualFocus/dualfocus/constants.py](projects/DualFocus/dualfocus/constants.py)
- [projects/DualFocus/dualfocus/conversation.py](projects/DualFocus/dualfocus/conversation.py)
- [projects/DualFocus/dualfocus/eval/eval_textvqa.py](projects/DualFocus/dualfocus/eval/eval_textvqa.py)
- [projects/DualFocus/dualfocus/eval/m4c_evaluator.py](projects/DualFocus/dualfocus/eval/m4c_evaluator.py)
- [projects/DualFocus/dualfocus/eval/model_vqa_gqa.py](projects/DualFocus/dualfocus/eval/model_vqa_gqa.py)
- [projects/DualFocus/dualfocus/eval/model_vqa_mmbench.py](projects/DualFocus/dualfocus/eval/model_vqa_mmbench.py)
- [projects/DualFocus/dualfocus/eval/model_vqa_seed.py](projects/DualFocus/dualfocus/eval/model_vqa_seed.py)
- [projects/DualFocus/dualfocus/eval/model_vqa_textvqa.py](projects/DualFocus/dualfocus/eval/model_vqa_textvqa.py)
- [projects/ShareGPT4V/README.md](projects/ShareGPT4V/README.md)
- [projects/ShareGPT4V/docs/ModelZoo.md](projects/ShareGPT4V/docs/ModelZoo.md)
- [projects/ShareGPT4Video/README.md](projects/ShareGPT4Video/README.md)

</details>



## Purpose and Scope

This page provides an overview of the major projects within the InternLM-XComposer-2.5 repository. These projects extend and enhance the core vision-language capabilities of the base model in specific domains or for targeted use cases. Each project leverages the foundational architecture of InternLM-XComposer while focusing on particular multimodal challenges or applications.

For information about the core model architecture, see [Model Architecture](#2).

## Project Overview

```mermaid
graph TD
    subgraph "InternLM-XComposer-2.5 Projects"
        ShareGPT4V["ShareGPT4V - Multimodal Enhancement<br>with Better Captions"]
        ShareGPT4Video["ShareGPT4Video - Video Understanding<br>with Better Captions"]
        DualFocus["DualFocus - Macro-Micro<br>Perspective Integration"]
        OmniLive["InternLM-XComposer-2.5-OmniLive<br>Streaming Multimodal System"]
        Reward["InternLM-XComposer-2.5-Reward<br>Multimodal Reward Model"]
    end
    
    ShareGPT4V --> ShareGPT4Video["extends to video domain"]
    ShareGPT4V --> |"enhances"| VisionCapability["Image Understanding"]
    ShareGPT4Video --> |"enhances"| VideoCapability["Video Understanding"]
    DualFocus --> |"improves"| DetailedUnderstanding["Detailed Object Understanding"]
    OmniLive --> |"enables"| StreamingCapability["Streaming Video/Audio Processing"]
    Reward --> |"improves"| ModelQuality["Model Quality through Feedback"]
```

Sources: [README.md:31-60](), [projects/ShareGPT4V/README.md:1-27](), [projects/ShareGPT4Video/README.md:1-26](), [projects/DualFocus/README.md:1-20](), [InternLM-XComposer-2.5-OmniLive/README.md:1-40]()

## Project Architecture and Relationships

```mermaid
graph TD
    subgraph "Core Repository"
        CoreModel["InternLM-XComposer-2.5<br>Base Model"]
    end

    subgraph "Project Modules"
        P1["ShareGPT4V"]
        P2["ShareGPT4Video"]
        P3["DualFocus"]
        P4["OmniLive"]
        P5["Reward"]
    end

    subgraph "Components"
        C1["ShareCaptioner<br>Image Captioning"]
        C2["ShareCaptioner-Video<br>Video Captioning"]
        C3["Dual Perspective<br>Processing"]
        C4["Streaming Processing"]
        C5["Reward Modeling"]
    end

    CoreModel --> P1
    CoreModel --> P2
    CoreModel --> P3
    CoreModel --> P4
    CoreModel --> P5

    P1 --> C1
    P2 --> C2
    P3 --> C3
    P4 --> C4
    P5 --> C5

    P1 --> |"enhanced by"| P3
    P1 --> |"extended to"| P2
    P4 --> |"uses"| P2
    P5 --> |"improves"| P1
    P5 --> |"improves"| P2
    P5 --> |"improves"| P4
```

Sources: [README.md:40-60](), [README.md:125-140]()

## ShareGPT4V

ShareGPT4V is a project focused on improving large multi-modal models through better image captions. It provides both a high-quality image captioning dataset and pretrained models for vision-language tasks.

### Key Features

- Large-scale highly descriptive image-text dataset
- 100K GPT4-Vision-generated captions and 1.2M high-quality captions
- General image captioner (ShareCaptioner) approaching GPT4-Vision's captioning capability
- Superior large multi-modal models (ShareGPT4V-7B and ShareGPT4V-13B)

### Architecture and Implementation

```mermaid
graph TD
    subgraph "ShareGPT4V System"
        Dataset["ShareGPT4V Dataset"]
        Captioner["ShareCaptioner"]
        Model["ShareGPT4V Model"]
    end

    subgraph "Dataset Components"
        GPT4V["100K GPT4V Captions"]
        HighQuality["1.2M High-Quality Captions"]
    end

    subgraph "Model Implementation"
        VisionEncoder["CLIP-L-336px-ft-l12"]
        Projection["MLP-2x Projector"]
        LLM["Vicuna LLM"]
        PretrainStage["Feature Alignment Stage"]
        TuningStage["Visual Instruction Tuning Stage"]
    end

    Dataset --> GPT4V
    Dataset --> HighQuality
    Dataset --> PretrainStage
    Captioner --> HighQuality

    Model --> VisionEncoder
    Model --> Projection
    Model --> LLM
    
    PretrainStage --> TuningStage
    
    VisionEncoder --> |"processes"| ImageInput["Image Input"]
    ImageInput --> Projection
    Projection --> |"connects to"| LLM
```

Sources: [projects/ShareGPT4V/README.md:1-60](), [projects/ShareGPT4V/README.md:134-154]()

### Training Methodology

ShareGPT4V model training consists of two stages:

1. **Feature Alignment Stage**: Uses the ShareGPT4V-PT dataset with 1.2M ShareCaptioner-generated high-quality image-text pairs to finetune the vision encoder, projector, and the LLM to align textual and visual modalities.

2. **Visual Instruction Tuning Stage**: Finetunes the projector and LLM to teach the model to follow multimodal instructions.

Training hyperparameters:

| Stage | Global Batch Size | Learning Rate | Epochs | Max Length | Weight Decay |
|-------|------------------|---------------|--------|------------|--------------|
| Pretraining | 256 | 2e-5 | 1 | 2048 | 0 |
| Finetuning | 128 | 2e-5 | 1 | 2048 | 0 |

Sources: [projects/ShareGPT4V/README.md:134-154](), [projects/ShareGPT4V/docs/ModelZoo.md:1-30]()

## ShareGPT4Video

ShareGPT4Video is an extension of ShareGPT4V focused on video understanding and generation with better captions. It applies the insights and methodologies from ShareGPT4V to the video domain.

### Key Features

- Large-scale highly descriptive video-text dataset with 40K GPT4-Vision-generated video captions
- General video captioner (ShareCaptioner-Video) for various video durations, resolutions, and aspect ratios
- Superior large video-language model (ShareGPT4Video-8B)
- Improved Text-to-Video performance with high-quality captions

### Implementation Details

```mermaid
graph TD
    subgraph "ShareGPT4Video System"
        Dataset["ShareGPT4Video Dataset"]
        Captioner["ShareCaptioner-Video"]
        Model["ShareGPT4Video-8B Model"]
    end

    subgraph "Dataset Components"
        GPT4VVideoCap["40K GPT4V Video Captions"]
        ImplicitSplit["400K Implicit Video Split Captions"]
    end

    subgraph "Inference Modes"
        QualityMode["Quality-Focused Mode"]
        EfficiencyMode["Efficiency-Focused Mode"]
    end

    Dataset --> GPT4VVideoCap
    Dataset --> ImplicitSplit

    Captioner --> QualityMode
    Captioner --> EfficiencyMode

    Model --> |"trained on"| Dataset
    Captioner --> |"generates"| HighQualityCaptions["High-Quality Video Captions"]
    HighQualityCaptions --> |"improves"| T2V["Text-to-Video Generation"]
```

Sources: [projects/ShareGPT4Video/README.md:1-43]()

## DualFocus

DualFocus is a framework for integrating macro and micro perspectives within multi-modal large language models to enhance vision-language task performance. It improves the model's ability to focus on both the overall image context and specific details.

### Architecture

```mermaid
graph TD
    subgraph "DualFocus Framework"
        MacroView["Macro Perspective"]
        MicroView["Micro Perspective"]
        Integration["Perspective Integration"]
    end

    subgraph "Implementation"
        ExpandBox["dualfocus.misc.expand_box()"]
        EnlargeBox["dualfocus.misc.enlarge_box()"]
        FindBoxes["dualfocus.misc.find_boxes()"]
        ModelEval["dualfocus.eval.model_vqa_*.py"]
    end

    subgraph "Base Models"
        LLaVA["LLaVA-1.5"]
        ShareGPT4V["ShareGPT4V"]
    end

    MacroView --> |"implemented via"| ExpandBox
    MicroView --> |"implemented via"| EnlargeBox
    Integration --> |"uses"| FindBoxes
    
    LLaVA --> |"enhanced with"| DualFocus["DualFocus Framework"]
    ShareGPT4V --> |"enhanced with"| DualFocus
    
    DualFocus --> |"evaluated via"| ModelEval
```

Sources: [projects/DualFocus/README.md:1-40](), [projects/DualFocus/dualfocus/misc.py]() (inferred), [projects/DualFocus/dualfocus/eval/model_vqa_textvqa.py:1-70](), [projects/DualFocus/dualfocus/eval/model_vqa_mmbench.py:1-70](), [projects/DualFocus/dualfocus/eval/model_vqa_seed.py:1-70](), [projects/DualFocus/dualfocus/eval/model_vqa_gqa.py:1-70]()

### Performance Improvements

DualFocus significantly improves performance across multiple benchmark datasets:

| Base Model | Enhanced Model | SEED Benchmark | MMBench | GQA | TextVQA |
|------------|----------------|----------------|---------|-----|---------|
| LLaVA-1.5-7B | DualFocus-LLaVA-1.5-7B | +2.7% | +2.5% | +2.2% | +3.9% |
| LLaVA-1.5-13B | DualFocus-LLaVA-1.5-13B | +2.8% | +3.7% | +5.2% | +4.4% |
| ShareGPT4V-13B | DualFocus-ShareGPT4V-13B | +2.1% | +3.5% | +4.6% | +4.5% |

Sources: [projects/DualFocus/README.md:27-40]()

## InternLM-XComposer-2.5-OmniLive

InternLM-XComposer-2.5-OmniLive (IXC2.5-OL) is a comprehensive multimodal system for long-term streaming video and audio interactions. It extends the capabilities of InternLM-XComposer-2.5 to handle real-time multimodal content streams.

### Architecture and Components

```mermaid
graph TD
    subgraph "OmniLive System"
        Audio["Audio Understanding"]
        Image["Image Understanding"]
        Video["Video Understanding with Memory"]
        Interactive["Interactive Demos"]
    end

    subgraph "Code Implementation"
        AudioModel["Audio Processing Module"]
        VideoModel["Video Processing with Memory"]
        StreamingProcessor["Streaming Content Processor"]
        DemoAPI["Frontend + FastAPI Backend"]
    end

    subgraph "Benchmarks"
        ASR["ASR: WenetSpeech, LibriSpeech"]
        VideoQA["Video QA: MLVU, Video-MME"]
        Streaming["StreamingBench"]
        VidBench["MVBench, MMBench-Video"]
    end

    Audio --> AudioModel
    Image --> ImageModel["Image Processing Module"]
    Video --> VideoModel
    Interactive --> DemoAPI

    AudioModel --> |"evaluated on"| ASR
    VideoModel --> |"evaluated on"| VideoQA
    VideoModel --> |"evaluated on"| VidBench
    StreamingProcessor --> |"evaluated on"| Streaming
    
    AudioModel --> StreamingProcessor
    ImageModel --> StreamingProcessor
    VideoModel --> StreamingProcessor
```

Sources: [InternLM-XComposer-2.5-OmniLive/README.md:1-60](), [InternLM-XComposer-2.5-OmniLive/README.md:130-160](), [InternLM-XComposer-2.5-OmniLive/README.md:160-190](), [InternLM-XComposer-2.5-OmniLive/README.md:190-220]()

### Implementation and Deployment

The OmniLive system can be deployed in two ways:

1. **SRS Server + Frontend based on JavaScript + Backend with FastAPI**: Supports real-time interruption
2. **Frontend based on Gradio + Backend with FastAPI**: Simpler setup without the need for an SRS Server

Code examples for various capabilities:

1. **Audio Understanding**:
```python
import os
os.environ['USE_HF'] = 'True'

import torch
from swift.llm import get_model_tokenizer, get_template, ModelType, get_default_template_type, inference
from swift.utils import seed_everything

# Initialize model
model_type = ModelType.qwen2_audio_7b_instruct
model_id_or_path = 'internlm/internlm-xcomposer2d5-ol-7b'
# Process audio input
query = '<audio>Detect the language and recognize the speech.'
response, _ = inference(model, template, query, audios='examples/audios/chinese.mp3')
```

2. **Video Understanding**:
```python
import torch
from transformers import AutoModel, AutoTokenizer

# Initialize model
model = AutoModel.from_pretrained('internlm/internlm-xcomposer2d5-ol-7b', ...)
tokenizer = AutoTokenizer.from_pretrained('internlm/internlm-xcomposer2d5-ol-7b', ...)

# Process video input
query = 'Describe this video in detail'
image = ['./examples/liuxiang.mp4']
response, _ = model.chat(tokenizer, query, image, do_sample=False, num_beams=3, use_meta=True)
```

Sources: [InternLM-XComposer-2.5-OmniLive/README.md:54-120](), [InternLM-XComposer-2.5-OmniLive/README.md:130-375]()

### Benchmark Performance

OmniLive demonstrates superior performance across multiple benchmarks:

**MLVU (Video Understanding):**
| Model | Topic Reasoning | Anomaly Recognition | Needle QA | Ego Reasoning | Plot QA | Action Order | Action Count | Average |
|-------|----------------|-------------------|-----------|--------------|---------|--------------|--------------|---------|
| IXC2.5-OL | 84.1% | 68.5% | 76.6% | 60.8% | 75.1% | 57.1% | 41.3% | 66.2% |

**StreamingBench:**
| Model | Overall Performance |
|-------|---------------------|
| OmniLive | 73.79% |
| Human | 91.46% |
| Gemini 1.5 Pro | 75.69% |
| GPT-4o | 73.28% |

Sources: [InternLM-XComposer-2.5-OmniLive/README.md:166-217](), [InternLM-XComposer-2.5-OmniLive/README.md:267-315]()

## InternLM-XComposer-2.5-Reward

InternLM-XComposer2.5-Reward is a simple yet effective multi-modal reward model. It's designed to enhance the quality of the InternLM-XComposer-2.5 system by providing feedback signals for training.

```mermaid
graph TD
    subgraph "Reward Model System"
        Input["Multimodal Input<br>(Text + Vision)"]
        RewardModel["Reward Model"]
        QualityScoring["Quality Scoring"]
        Feedback["Training Feedback"]
    end

    subgraph "Integration"
        CoreModels["IXC Models"]
        TrainingPipeline["Model Training Pipeline"]
    end

    Input --> RewardModel
    RewardModel --> QualityScoring
    QualityScoring --> Feedback
    Feedback --> TrainingPipeline
    TrainingPipeline --> CoreModels
```

Sources: [README.md:31-33]()

## Installation and Usage

All projects share common installation requirements:

- Python 3.8+
- PyTorch 1.12+ (2.0+ recommended)
- CUDA 11.4+ (for GPU users)
- flash-attention2 (for high-resolution processing)

For detailed installation instructions, refer to the [installation instructions](docs/install.md).

Each project has specific dependencies and setup steps:

- **ShareGPT4V**:
  ```bash
  git clone https://github.com/InternLM/InternLM-XComposer --depth=1
  cd projects/ShareGPT4V
  conda create -n share4v python=3.10 -y
  conda activate share4v
  pip install -e .
  pip install -e ".[train]"
  pip install flash-attn --no-build-isolation
  ```

- **DualFocus**:
  ```bash
  git clone https://github.com/InternLM/InternLM-XComposer --depth=1
  cd projects/DualFocus
  conda create -n DualFocus python=3.9 -y
  conda activate DualFocus
  pip install -e .
  pip install -e ".[train]"
  pip install flash-attn --no-build-isolation
  ```

- **OmniLive**: Offers a Docker image to simplify setup:
  ```bash
  docker pull yhcao6/ixc2.5-ol:latest
  ```

Sources: [docs/install.md:1-47](), [projects/ShareGPT4V/README.md:109-121](), [projects/DualFocus/README.md:41-53](), [InternLM-XComposer-2.5-OmniLive/README.md:35-52]()

## Project Integration and Extensions

The projects in the InternLM-XComposer ecosystem are designed to complement each other and can be integrated for enhanced functionality:

- **ShareGPT4V** + **DualFocus**: Improves the detailed understanding of images with both global and local perspectives.
- **ShareGPT4V** → **ShareGPT4Video**: Extends high-quality captioning techniques from images to videos.
- **OmniLive** + **ShareGPT4Video**: Leverage video understanding capabilities for streaming content processing.
- **Reward Model** applied to any of the other systems: Enhances the quality of generated content through feedback.

For evaluation metrics and benchmarking across projects, refer to the detailed benchmark results in each project's documentation.

Sources: [README.md:125-145](), [README.md:141-157]()

---

