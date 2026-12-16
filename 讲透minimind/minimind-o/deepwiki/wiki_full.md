# Page: MiniMind-O Overview

# MiniMind-O Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [images/architecture.jpg](images/architecture.jpg)
- [images/logo.png](images/logo.png)
- [images/omni_io_flow.png](images/omni_io_flow.png)

</details>



MiniMind-O is an end-to-end "Omni" multimodal model designed to listen, see, think, and speak within a single unified framework [README_en.md:53-55](). Unlike cascaded systems that chain separate ASR (Automatic Speech Recognition), LLM (Large Language Model), and TTS (Text-to-Speech) modules, MiniMind-O connects speech and text directly at the hidden-state level [README_en.md:57-59]().

The project emphasizes extreme efficiency and accessibility, featuring a core "Thinker" backbone of approximately 0.1B parameters [README_en.md:31-31](). This allows for training on consumer-grade GPUs (e.g., a single RTX 3090) and real-time inference on CPUs [README_en.md:31-33]().

## Key Capabilities

*   **Multimodal Input**: Jointly handles text, audio (via `SenseVoice-Small`), and images (via `SigLIP2`) [README_en.md:30-30](), [README_en.md:94-94]().
*   **Dual-Path Output**: Generates text and streaming speech (24 kHz) simultaneously using a Thinker-Talker architecture [README_en.md:92-93]().
*   **Real-Time Interaction**: Supports barge-in (interruption) and near-duplex communication via Voice Activity Detection (VAD) [README_en.md:33-33](), [README_en.md:59-59]().
*   **Voice Cloning**: Capable of zero-shot voice cloning from arbitrary reference audio using `CAMPPlus` speaker embeddings [README_en.md:72-73](), [README_en.md:137-138]().
*   **Efficient Training**: Provides a `mini` dataset that allows running the full training pipeline in approximately 2 hours on a single GPU [README_en.md:37-37]().

## High-Level System Architecture

The MiniMind-O architecture is divided into a "Thinker" path for reasoning and text generation, and a "Talker" path for speech synthesis. These paths are bridged by shared hidden states, ensuring that the generated speech is semantically aligned with the model's "thoughts."

### Logical Component Relationship
This diagram illustrates how external encoders feed into the MiniMind core and how the dual outputs are generated.

```mermaid
graph TD
    subgraph "Input Space"
        A["Audio Signal"] --> SV["SenseVoiceSmall (Encoder)"]
        I["Image Signal"] --> SL["SigLIP2 (Encoder)"]
        T["Text Tokens"]
    end

    subgraph "MiniMind-O Core"
        SV --> AP["MMAudioProjector"]
        SL --> VP["MMVisionProjector"]
        AP --> MM["Thinker (MiniMindModel)"]
        VP --> MM
        T --> MM
        
        MM --> BL["Bridge Layer"]
        BL --> TH["Thinker Head (Text)"]
        BL --> TK["Talker Path (Audio)"]
    end

    subgraph "Output Space"
        TH --> OT["Text Output"]
        TK --> TM["Mimi (Codec)"]
        TM --> OA["24kHz Streaming Audio"]
    end
```
**Sources:** [README_en.md:61-62](), [README_en.md:92-95]()

## Code Entity Map: From Signals to Objects

The following diagram maps the conceptual multimodal flow to the specific classes and modules defined in the codebase.

```mermaid
graph LR
    subgraph "Encoders & Projectors"
        SVE["SenseVoiceSmall"] -- "features" --> MAP["MMAudioProjector"]
        SLE["SigLIP2"] -- "features" --> MVP["MMVisionProjector"]
    end

    subgraph "Backbone (model_omni.py)"
        MAP & MVP --> MMO["MiniMindOmni"]
        MMO -- "hidden_states" --> BRL["Bridge Layer (Layer N-1)"]
    end

    subgraph "Heads"
        BRL -- "Causal LM" --> LMH["lm_head (Text)"]
        BRL -- "Talker Branch" --> TALK["TalkerModule"]
        TALK --> ATH["TalkerHead (MTP)"]
    end

    subgraph "Decoding"
        ATH -- "Mimi Codes" --> MIMI["Mimi Model"]
    end
```
**Sources:** [README_en.md:69-70](), [README_en.md:92-95]()

## Subsystem Overviews

### 1. Training Pipeline
MiniMind-O uses a Supervised Fine-Tuning (SFT) approach covering three main data types: Text-to-Audio (T2A), Image-to-Text (I2T), and Audio-to-Audio (A2A) [README_en.md:70-70](). The training is orchestrated via `train_sft_omni.py` and supports Distributed Data Parallel (DDP) [README_en.md:70-71]().
*   For details, see [Training Pipeline](#3).

### 2. Architecture & Models
The system is built upon the `MiniMind` language model, extending it with `MiniMindOmni` to handle multimodal projectors and the `TalkerModule` for speech [README_en.md:69-70](). It utilizes the `Mimi` codec for efficient audio representation via 8-layer codebooks [README_en.md:93-94]().
*   For details, see [Core Architecture](#2).

### 3. Inference & Tooling
Inference can be performed via a CLI evaluator (`eval_omni.py`) or interactive WebUIs [README_en.md:73-74](). The system includes a "Phone Mode" for natural voice interaction and supports real-time streaming [README_en.md:33-33]().
*   For details, see [Inference and Evaluation](#4).

## Getting Started & Conventions
To begin working with the repository, users must set up the environment using `requirements.txt` and download the necessary pre-trained encoders and weights into the `model/` and `out/` directories [README_en.md:118-158](). The project is licensed under the Apache-2.0 license [README_en.md:12-12]() and adheres to the Contributor Covenant Code of Conduct.

*   For environment setup, see [Getting Started](#1.1).
*   For directory layout and contribution rules, see [Project Structure and Conventions](#1.2).

---
**Sources:**
* [README_en.md:30-158]()
* [README.md:30-158]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_en.md](README_en.md)
- [requirements.txt](requirements.txt)
- [webui/web_demo.py](webui/web_demo.py)

</details>



This page provides a comprehensive guide for setting up the MiniMind-O environment, acquiring necessary model weights, and executing your first inference. MiniMind-O is a lightweight (~0.1B) end-to-end Omni model capable of processing text, audio, and images while generating text and streaming speech [README.md:30-33]().

## Environment Setup

MiniMind-O requires a Python 3.10+ environment. While the model is optimized for small-scale GPUs like the NVIDIA RTX 3090, it can also perform inference on a CPU [README.md:31-37]().

### 1. Installation
Clone the repository and install the dependencies defined in `requirements.txt`.

```bash
# Clone the repository
git clone --depth 1 https://github.com/jingyaogong/minimind-o
cd minimind-o

# Install dependencies
pip install -r requirements.txt
```

### 2. Dependency Breakdown
The project relies on several key libraries for multimodal processing and model execution:

| Category | Packages | Purpose |
| :--- | :--- | :--- |
| **Core AI** | `torch`, `transformers` | Model backbone and tokenizer handling [requirements.txt:6-10]() |
| **Audio** | `soundfile`, `librosa`, `speechbrain`, `funasr`, `snac`, `pydub` | Audio loading, processing, and codec interfacing [requirements.txt:1-9,15]() |
| **Inference/Web** | `onnxruntime`, `flask`, `flask-sock`, `gradio` | VAD execution, WebSocket-based WebUI, and Gradio demo [requirements.txt:8,11-14]() |
| **Logging** | `swanlab` | Training visualization and logging [requirements.txt:18]() |

### 3. Project Directory Layout
The project follows a modular structure to separate model logic, data, and serving tools.

```text
minimind-o/
├── model/             # External encoders and codec weights
├── dataset/           # Training data (Parquet files) and eval assets
├── trainer/           # Training scripts and orchestration
├── scripts/           # Web demos and conversion utilities
├── out/               # Checkpoints and local weight storage
└── webui/             # Frontend assets for the Flask interface
```
Sources: [README.md:148-158](), [README.md:210-213]()

---

## Resource Acquisition

MiniMind-O utilizes several pre-trained external encoders to process audio and visual signals. These must be downloaded and placed in the `./model/` directory before running the model.

### External Encoders and Codecs
Execute the following commands (using `modelscope` or `git lfs`) to populate the environment:

```bash
# Audio Encoder: SenseVoice-Small
modelscope download --model gongjy/SenseVoiceSmall --local_dir ./model/SenseVoiceSmall

# Visual Encoder: SigLIP2
modelscope download --model gongjy/siglip2-base-p32-256-ve --local_dir ./model/siglip2-base-p32-256-ve

# Audio Codec: Mimi (for Talker output)
modelscope download --model gongjy/mimi --local_dir ./model/mimi

# Speaker Encoder: CAMPPlus (for voice cloning)
modelscope download --model gongjy/campplus --local_dir ./model/campplus
```
Sources: [README.md:130-141]()

---

## Data and Code Entity Mapping

The following diagram illustrates the relationship between external assets and the internal Python classes that manage them.

### Entity Relationship: External Models to Code Objects
```mermaid
graph TD
    subgraph "External_Model_Assets"
        SV["SenseVoice-Small_Audio"]
        SL["SigLIP2_Vision"]
        MI["Mimi_Codec"]
        CP["CAMPPlus_Speaker"]
    end

    subgraph "MiniMind-O_Code_Entities"
        MAP["MMAudioProjector"]
        MVP["MMVisionProjector"]
        TH["TalkerHead"]
        TM["TalkerModule"]
        MO["MiniMindOmni"]
    end

    SV --> MAP
    SL --> MVP
    MI --> TH
    CP --> TM
    MAP --> MO
    MVP --> MO
    TH --> TM
    TM --> MO
```
Sources: [README.md:69-70](), [README.md:94-95](), [webui/web_demo.py:11]()

---

## First Inference

Once the environment is set up and external encoders are downloaded, you can run the model using the CLI evaluator or the Web UI.

### 1. Download MiniMind-O Weights
Download the pre-trained SFT weights into the `./out` directory.

```bash
modelscope download --model gongjy/minimind-3o-pytorch --local_dir ./out
```
Sources: [README.md:165-167]()

### 2. CLI Evaluation
The `eval_omni.py` script provides a direct interface to interact with the model. It supports loading from native PyTorch `.pth` files or HuggingFace-formatted directories.

```bash
# Using native weights
python eval_omni.py --load_from model --weight sft_omni
```
Sources: [README.md:172]()

### 3. Web UI (Phone Mode)
The project includes a Gradio-based WebUI that simulates a phone call interface, supporting streaming audio and real-time barge-in.

```bash
# Copy weights to scripts for auto-scanning
cp -r minimind-3o ./scripts/minimind-3o
cd scripts && python web_demo_omni.py
```
Sources: [README.md:185-187]()

---

## Data Flow: From Input to Output

The following diagram traces the path of a multimodal prompt through the system components, showing how `MiniMindOmni` handles the transition from signals to tokens and audio frames.

### System Data Flow
```mermaid
sequenceDiagram
    participant U as "User_(Audio/Image/Text)"
    participant E as "Encoders_(SenseVoice/SigLIP)"
    participant P as "Projectors_(MLP)"
    participant TK as "Thinker_(MiniMind_Backbone)"
    participant TL as "Talker_(MTP_Head)"
    participant C as "Codec_(Mimi)"

    U->>E: "Raw_Signal"
    E->>P: "Feature_Vectors"
    P->>TK: "Hidden_States"
    TK->>U: "Text_Output_(Streaming)"
    TK->>TL: "Bridge_Layer_Features"
    TL->>C: "Mimi_Code_Indices_(8_Layers)"
    C->>U: "24kHz_Audio_Waveform"
```
Sources: [README.md:59-62](), [README.md:92-95](), [webui/web_demo.py:69-76]()

## Development Conventions

*   **Version Control**: The `.gitignore` file is configured to ignore Python bytecode (`__pycache__`), environment files (`.env`), and IDE-specific metadata (`.vscode`, `.cursor`, `.claude`) [ .gitignore:1-8]().
*   **Weights**: Native weights are typically stored in `.pth` format within `./out/` (e.g., `llm_768.pth`), while HuggingFace-compatible weights include a `config.json` and `tokenizer.json` [README.md:140-143](), [webui/web_demo.py:33-44]().
*   **Training**: Training is orchestrated via `trainer/train.sh`, which utilizes `torchrun` for Distributed Data Parallel (DDP) execution [README.md:210-213]().
*   **Real-time Interaction**: The system uses a `RealtimeSession` for managing stateful streaming interactions and `Mimi` for low-latency audio decoding [webui/web_demo.py:11, 69-76]().

Sources: [README.md:1-213](), [requirements.txt:1-19](), [.gitignore:1-8](), [webui/web_demo.py:1-100]()

---

# Page: Project Structure and Conventions

# Project Structure and Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [images/training_pipeline.jpg](images/training_pipeline.jpg)

</details>



This page provides a technical overview of the MiniMind-O repository layout, coding standards, and governance. MiniMind-O is organized to separate the multimodal model architecture from the training orchestration, dataset processing, and deployment interfaces.

## Top-Level Directory Layout

The codebase is structured into functional modules that isolate the model definition from the execution logic.

| Directory | Purpose | Key Components |
|:---|:---|:---|
| `model/` | Core architecture definitions | `MiniMindOmni`, `MiniMindForCausalLM`, `MMAudioProjector`, `MMVisionProjector`. |
| `dataset/` | Data loading and preprocessing | `OmniDataset`, audio augmentation, `omni_collate_fn`, evaluation assets. |
| `trainer/` | Training utilities and logic | `trainer_utils.py`, `train_sft_omni.py`, distributed initialization. |
| `scripts/` | Tooling and conversion | `convert_omni.py`, `web_demo_omni.py` (Gradio). |
| `webui/` | Interactive interfaces | Flask/WebSocket server and HTML frontend. |
| `images/` | Documentation assets | Architecture diagrams and project logos. |

### Data Flow and Component Interaction

The following diagram illustrates how the top-level components interact during the training and inference lifecycles.

**System Component Interaction**
```mermaid
graph TD
    subgraph "Training_Logic"
        A["train_sft_omni.py"] --> B["dataset/omni_dataset.py"]
        A --> C["trainer/trainer_utils.py"]
        A --> D["model/model_omni.py"]
    end

    subgraph "Inference_and_UI"
        E["eval_omni.py"] --> D
        F["webui/web_demo.py"] --> D
        G["scripts/web_demo_omni.py"] --> D
    end

    subgraph "Persistence"
        H[".pth_Weights"] <--> I["scripts/convert_omni.py"]
        I <--> J["HuggingFace_Format"]
    end

    B -.->|"Audio/Text/Vision"| D
    C -.->|"Distributed/LR/Freeze"| A
```
Sources: [README.md:149-158](), [README.md:213-215](), [README.md:70-75]().

---

## Weight Naming and Conventions

MiniMind-O follows specific naming conventions for model weights to distinguish between the various training stages and model variants.

### Checkpoint Categories
1.  **Native PyTorch (`.pth`)**: Used during training and by the local `eval_omni.py` script. These files contain the raw `state_dict` [README.md:140-141]().
2.  **HuggingFace Transformers**: Converted via `scripts/convert_omni.py` for compatibility with the `transformers` library and `AutoModel` API [README.md:178-180]().

### Training Stage Indicators
Checkpoints are typically named based on the training curriculum defined in `train.sh`:
*   `llm`: The base language model weight used as a starting point [README.md:213]().
*   `sft_zero`: The initial SFT stage output [README.md:213]().
*   `sft_omni`: The final Omni model weights, often loaded for evaluation [README.md:172]().

### External Encoder Paths
The project expects specific subdirectories within `model/` for frozen encoders:
*   `SenseVoiceSmall/`: Audio encoder [README.md:132]().
*   `siglip2-base-p32-256-ve/`: Vision encoder [README.md:134]().
*   `mimi/`: Audio codec (codec-head) [README.md:136]().
*   `campplus/`: Speaker encoder [README.md:138]().

Sources: [README.md:130-141](), [README.md:172-180](), [README.md:213-215]().

---

## Code Entity Space: Repository Mapping

The relationship between high-level project concepts and specific code entities is mapped below.

**Project Concepts to Code Entities**
```mermaid
graph LR
    subgraph "Model_Space"
        M1["model/model_minimind.py"] --- C1["MiniMindForCausalLM"]
        M2["model/model_omni.py"] --- C2["MiniMindOmni"]
        M2 --- C4["TalkerModule"]
    end

    subgraph "Data_Space"
        D1["dataset/omni_dataset.py"] --- C3["OmniDataset"]
        D1 --- F1["omni_collate_fn"]
    end

    subgraph "Utility_Space"
        U1["trainer/trainer_utils.py"] --- F2["init_omni_model"]
        U1 --- F3["init_distributed_mode"]
    end

    C2 -->|"uses"| C1
    C3 -->|"feeds"| C2
    F2 -->|"initializes"| C2
```
Sources: [README.md:70-71](), [README.md:92-95]().

---

## Governance and Licensing

### Apache-2.0 License
The project is released under the **Apache License, Version 2.0** [LICENSE:1-2](). This allows for:
*   **Commercial Use**: You may use the code for commercial purposes [LICENSE:66-72]().
*   **Modification**: You may modify the source code [LICENSE:66-72]().
*   **Distribution**: You may distribute the original or modified code [LICENSE:89-93]().
*   **Patent Grant**: Contributors provide an explicit grant of patent rights [LICENSE:73-87]().

Key requirement: You must include a copy of the license and copyright notice in any redistribution [LICENSE:89-105]().

### Contributor Covenant
MiniMind-O adopts the **Contributor Covenant, version 2.0** to ensure a welcoming environment [CODE_OF_CONDUCT.md:117-119](). 
*   **Standards**: Emphasizes empathy, kindness, and graceful acceptance of constructive feedback [CODE_OF_CONDUCT.md:17-27]().
*   **Enforcement**: Community leaders are responsible for enforcing standards and may issue warnings or bans for unacceptable behavior such as harassment or trolling [CODE_OF_CONDUCT.md:41-50]().

Sources: [LICENSE:1-130](), [CODE_OF_CONDUCT.md:1-129]().

## Development Conventions

*   **Environment**: Dependencies are managed via `requirements.txt` [README.md:125]().
*   **Git**: The `.gitignore` file is configured to exclude Python artifacts (`__pycache__`, `.pyc`), IDE configurations (`.vscode`, `.cursor`, `.claude`), and local environment variables (`.env`) [.gitignore:1-8]().
*   **Multimodal Integration**: Audio and vision features are injected into the LLM space via 2-layer MLP projectors [README.md:95]().
*   **Static Assets**: The `images/` directory contains binary assets like the project logo and pipeline diagrams [README.md:3](), [README.md:62]().

Sources: [.gitignore:1-8](), [README.md:92-98](), [README.md:125]().

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [images/architecture.jpg](images/architecture.jpg)
- [images/input_token_layout.jpg](images/input_token_layout.jpg)
- [images/sequence_format.jpg](images/sequence_format.jpg)
- [model/model_minimind.py](model/model_minimind.py)
- [model/model_omni.py](model/model_omni.py)

</details>



The MiniMind-O architecture is designed as an end-to-end multimodal system that integrates text, audio, and vision into a unified processing pipeline. Unlike traditional cascaded systems (ASR + LLM + TTS), MiniMind-O connects multimodal signals directly at the hidden-state level, enabling low-latency streaming interactions and preserving prosodic information [README_en.md:55-63]().

The system is built upon a **Thinker-Talker dual-path** design. The "Thinker" serves as the primary reasoning engine (LLM), while the "Talker" branches off from an intermediate layer to generate speech tokens (Mimi codes) in parallel with text generation [README_en.md:92-93]().

### High-Level System Flow

The following diagram illustrates how input signals are processed through projectors into the shared embedding space and how the dual-path output is generated.

**MiniMind-O I/O Flow and Entity Mapping**
```mermaid
graph TD
    subgraph "Input Modalities"
        A["Audio (SenseVoice-Small)"] -- "MMAudioProjector" --> TS["Thinker Space"]
        V["Vision (SigLIP2)"] -- "MMVisionProjector" --> TS
        T["Text (Tokenizer)"] --> TS
    end

    subgraph "MiniMindOmni Model"
        TS --> THINKER["Thinker (MiniMindModel)"]
        THINKER -- "bridge_layer" --> TALKER["Talker (TalkerModule)"]
    end

    subgraph "Output Modalities"
        THINKER --> OUT_T["Text Tokens (lm_head)"]
        TALKER --> OUT_A["8-Layer Mimi Codes (TalkerHead)"]
    end

    style THINKER stroke-width:2px
    style TALKER stroke-width:2px
```
Sources: [model/model_omni.py:105-122](), [README_en.md:55-63](), [README_en.md:92-94]()

---

### 1. MiniMind Base LLM (Thinker)
The "Thinker" is the core language model backbone, based on the `MiniMindModel` [model/model_minimind.py:165-173](). It is a standard decoder-only Transformer featuring:
*   **Attention:** Grouped-Query Attention (GQA) [model/model_minimind.py:91-109]() with Rotary Positional Embeddings (RoPE) and YaRN scaling [model/model_minimind.py:62-78]().
*   **Normalization:** `RMSNorm` [model/model_minimind.py:50-60]() applied before attention and FFN blocks.
*   **Variants:** Supports both dense and Mixture-of-Experts (MoE) FFN layers via `MiniMindMoE` [model/model_minimind.py:146-163]().

For a deep dive into the transformer blocks and MoE gating, see [MiniMind Base LLM (model_minimind.py)](#2.1).

---

### 2. MiniMind-O Omni Extension
The `MiniMindOmni` class extends the base LLM to handle multimodal inputs and the dual-path output [model/model_omni.py:105-112](). 

*   **Multimodal Projectors:** Frozen encoders (SenseVoice for audio, SigLIP2 for vision) extract features which are mapped to the LLM's `hidden_size` via `MMAudioProjector` [model/model_omni.py:31-41]() and `MMVisionProjector` [model/model_omni.py:44-54]().
*   **The Talker Path:** A `TalkerModule` [model/model_omni.py:88-103]() branches from the Thinker at a specific `bridge_layer` (typically the middle layer) [model/model_omni.py:29-29](). It uses Multi-Token Prediction (MTP) to predict 8 layers of Mimi audio codes simultaneously using a `TalkerHead` with specialized adapters for each codebook layer [model/model_omni.py:57-65]().

For details on the bridge-layer mechanism and audio/vision injection, see [MiniMind-O Omni Extension (model_omni.py)](#2.2).

---

### 3. Tokenizer, Config, and Speaker Assets
The architecture relies on a unified configuration and specialized tokenization to handle modality-specific placeholders.
*   **Config:** `OmniConfig` [model/model_omni.py:10-29]() manages hyperparameters for both the Thinker and Talker, including the `bridge_layer` index and audio vocabulary sizes.
*   **Special Tokens:** The system uses reserved tokens like `<|audio_pad|>` (ID 16) and `<|image_pad|>` (ID 12) to represent multimodal segments within the text stream [model/model_omni.py:16-28]().
*   **Speaker Embeddings:** Audio generation is conditioned on 192-dimensional speaker vectors processed through `spk_proj` [model/model_omni.py:99-99]() to enable zero-shot voice cloning.

For details on the tokenization scheme and speaker asset management, see [Tokenizer, Config, and Speaker Assets](#2.3).

---

### Architectural Component Interaction

This diagram maps the logical architecture to specific code entities within `model_omni.py` and `model_minimind.py`.

**Code Entity Space Architecture**
```mermaid
graph LR
    subgraph "model_omni.py"
        OMNI["MiniMindOmni"]
        T_MOD["TalkerModule"]
        A_PROJ["MMAudioProjector"]
        V_PROJ["MMVisionProjector"]
        T_HEAD["TalkerHead"]
        T_EMB["TalkerEmbedding"]
    end

    subgraph "model_minimind.py"
        BASE["MiniMindModel (Thinker)"]
        BLOCK["MiniMindBlock"]
        MOE["MiniMindMoE"]
    end

    OMNI -- "contains (self.thinker)" --> BASE
    OMNI -- "contains (self.talker)" --> T_MOD
    OMNI -- "uses" --> A_PROJ
    OMNI -- "uses" --> V_PROJ
    
    BASE -- "composed of" --> BLOCK
    BLOCK -- "optional FFN" --> MOE
    
    T_MOD -- "predicts via" --> T_HEAD
    T_MOD -- "embeds via" --> T_EMB
    BASE -- "hidden state @ bridge_layer" --> T_MOD
```
Sources: [model/model_omni.py:88-122](), [model/model_minimind.py:165-200]()

---

# Page: MiniMind Base LLM (model_minimind.py)

# MiniMind Base LLM (model_minimind.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/__init__.py](model/__init__.py)
- [model/model_minimind.py](model/model_minimind.py)
- [model/model_omni.py](model/model_omni.py)

</details>



The MiniMind base model is the transformer backbone of the MiniMind-O system. It is a decoder-only architecture that supports both dense and Mixture-of-Experts (MoE) configurations. It incorporates modern LLM features including Grouped-Query Attention (GQA), Root Mean Square Layer Normalization (RMSNorm), Rotary Positional Embeddings (RoPE) with YaRN scaling, and Flash Attention support.

## MiniMind Configuration

The `MiniMindConfig` class manages the architectural hyperparameters. It inherits from `PretrainedConfig` to ensure compatibility with the HuggingFace ecosystem [model/model_minimind.py:10-13]().

| Parameter | Description | Default |
| :--- | :--- | :--- |
| `hidden_size` | Dimensionality of the encoder layers and the pooler layer. | 768 |
| `num_hidden_layers` | Number of hidden layers in the Transformer decoder. | 8 |
| `num_attention_heads` | Number of attention heads for the query projection. | 8 |
| `num_key_value_heads` | Number of attention heads for key and value projections (GQA). | 4 |
| `use_moe` | Boolean flag to enable Mixture-of-Experts FFN layers. | False |
| `rope_theta` | The base period of the RoPE embeddings. | 1e6 |
| `max_position_embeddings` | Maximum sequence length the model might ever be used with. | 32768 |

Sources: [model/model_minimind.py:10-46]()

## Architectural Components

### RMSNorm
MiniMind uses `RMSNorm` for layer normalization, which scales the input by the root mean square of its elements. This is computationally more efficient than standard LayerNorm as it avoids mean subtraction [model/model_minimind.py:50-60]().

### Attention (GQA & RoPE)
The `Attention` class implements Grouped-Query Attention (GQA) where `num_key_value_heads` (4) is less than `num_attention_heads` (8) [model/model_minimind.py:92-103](). 

Key features:
- **KV Caching**: Supports incremental decoding via `past_key_value` [model/model_minimind.py:120-123]().
- **RoPE**: Applies rotary embeddings using `apply_rotary_pos_emb` [model/model_minimind.py:80-84]().
- **YaRN Scaling**: When `inference_rope_scaling` is enabled, the model uses "Yet another RoPE extensioN" (YaRN) to extend the context window by interpolating frequencies [model/model_minimind.py:31-39](), [model/model_minimind.py:62-78]().
- **Flash Attention**: Utilizes `torch.nn.functional.scaled_dot_product_attention` if available and configured [model/model_minimind.py:109](), [model/model_minimind.py:126-130]().

### Mixture-of-Experts (MoE)
When `use_moe` is set to `True`, the standard Feed-Forward Network (FFN) is replaced by `MiniMindMoE`.
- **MoEGate**: A top-k router that computes logits for each expert and selects `num_experts_per_tok` (default 1) [model/model_minimind.py:176-189]().
- **MiniMindMoE**: Manages a collection of `Expert` modules (standard SwiGLU FFNs). It computes an auxiliary load balancing loss (`router_aux_loss`) to ensure experts are utilized evenly [model/model_minimind.py:192-225]().

### Code Entity Relationship: Attention and MoE
The following diagram maps the high-level transformer components to the specific class entities in `model_minimind.py`.

**MiniMind Layer Architecture**
```mermaid
graph TD
    subgraph "MiniMindBlock [model/model_minimind.py:230]"
        A["Input Tensor"] --> B["RMSNorm [model/model_minimind.py:235]"]
        B --> C["Attention [model/model_minimind.py:91]"]
        C --> D["Residual Add"]
        D --> E["RMSNorm [model/model_minimind.py:238]"]
        
        subgraph "FFN Selection Logic"
            E --> F{config.use_moe?}
            F -- "True" --> G["MiniMindMoE [model/model_minimind.py:192]"]
            F -- "False" --> H["FeedForward [model/model_minimind.py:157]"]
        end
        
        G --> I["Residual Add"]
        H --> I["Residual Add"]
        I --> J["Output Tensor"]
    end

    subgraph "MoE Internals [model/model_minimind.py:207]"
        G --> G1["MoEGate [model/model_minimind.py:176]"]
        G1 --> G2["Top-K Routing"]
        G2 --> G3["Expert_0...N [model/model_minimind.py:141]"]
    end
```
Sources: [model/model_minimind.py:141-247]()

## Model Hierarchy

The model is structured into three primary levels:

1.  **MiniMindModel**: The raw transformer trunk. It handles embedding lookups and iterates through `num_hidden_layers` of `MiniMindBlock`. It returns the final hidden states [model/model_minimind.py:252-300]().
2.  **MiniMindForCausalLM**: A wrapper around `MiniMindModel` that adds a language modeling head (`lm_head`) to project hidden states back to the vocabulary size for token prediction [model/model_minimind.py:303-316]().
3.  **GenerationMixin**: Inherited by `MiniMindForCausalLM`, providing standard HuggingFace generation methods like `.generate()` [model/model_minimind.py:303]().

### Data Flow: From Token to Logit
The following diagram traces the data flow through the system classes.

**Token Processing Pipeline**
```mermaid
sequenceDiagram
    participant T as Tokenizer
    participant C as MiniMindForCausalLM
    participant M as MiniMindModel
    participant B as MiniMindBlock
    participant L as lm_head

    T->>C: input_ids (indices)
    C->>M: forward(input_ids) [model/model_minimind.py:321]
    M->>M: tok_embeddings(input_ids) [model/model_minimind.py:274]
    loop for each layer
        M->>B: forward(h, pos_emb) [model/model_minimind.py:285]
        B-->>M: hidden_states
    end
    M->>M: norm(hidden_states) [model/model_minimind.py:290]
    M-->>C: last_hidden_state
    C->>L: Linear(last_hidden_state) [model/model_minimind.py:330]
    L-->>C: logits
    C-->>T: next_token_probabilities
```
Sources: [model/model_minimind.py:252-340]()

## Key Implementation Details

### YaRN RoPE Scaling
YaRN (Yet another RoPE extensioN) is implemented in `precompute_freqs_cis`. It calculates a `ramp` to interpolate between `beta_fast` and `beta_slow` frequencies, allowing the model to handle sequences longer than its training length (`original_max_position_embeddings`) [model/model_minimind.py:64-73]().

### Forward Pass and Loss Calculation
`MiniMindForCausalLM.forward` supports both training and inference:
- **Training**: If `labels` are provided, it computes the CrossEntropyLoss. For MoE models, the `router_aux_loss` is scaled by `router_aux_loss_coef` and added to the total loss [model/model_minimind.py:332-343]().
- **Inference**: Returns a `MoeCausalLMOutputWithPast` object containing logits and KV caches [model/model_minimind.py:345-351]().

Sources: [model/model_minimind.py:62-78](), [model/model_minimind.py:318-353]()

---

# Page: MiniMind-O Omni Extension (model_omni.py)

# MiniMind-O Omni Extension (model_omni.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [model/model_minimind.py](model/model_minimind.py)
- [model/model_omni.py](model/model_omni.py)

</details>



The MiniMind-O Omni extension enables the core transformer backbone to process multimodal inputs (audio and vision) and produce multimodal outputs (text and streaming audio). It extends the base `MiniMindForCausalLM` by introducing a dual-path architecture: a **Thinker** (the base LLM) and a **Talker** (an audio-specific generation branch).

## Architecture Overview

MiniMind-O utilizes a "bridge-layer" mechanism to connect the linguistic reasoning of the Thinker with the acoustic generation of the Talker. Multimodal signals are projected into the Thinker's hidden space, and at a specific intermediate layer, the Talker branch diverges to generate audio codebook frames.

### System to Code Entity Mapping

The following diagram bridges the conceptual "Omni" components to their specific class implementations within the codebase.

**Omni Architecture Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Audio Input"]
        V["Vision Input"]
        T["Text Output"]
        S["Speech Output"]
    end

    subgraph "Code Entity Space (model_omni.py)"
        AP["MMAudioProjector"]
        VP["MMVisionProjector"]
        TM["TalkerModule"]
        TH["TalkerHead (MTP)"]
        TE["TalkerEmbedding"]
        MMO["MiniMindOmni"]
    end

    A -->|"Features"| AP
    V -->|"Features"| VP
    AP -->|"Injected Tokens"| MMO
    VP -->|"Injected Tokens"| MMO
    MMO -->|"Hidden States"| TM
    TM --> TH
    TH -->|"Mimi Codes"| S
    MMO -->|"Logits"| T
```
Sources: [model/model_omni.py:31-114](), [model/model_omni.py:57-102]()

## Configuration: OmniConfig

`OmniConfig` inherits from `MiniMindConfig` and adds parameters for multimodal integration, specifically defining the Talker's capacity and the bridge layer index.

| Parameter | Default | Description |
| :--- | :--- | :--- |
| `bridge_layer` | `layers // 2 - 1` | The layer index in the Thinker from which the Talker branches off [model/model_omni.py:29-29](). |
| `num_talker_hidden_layers` | 4 | Number of transformer blocks in the Talker module [model/model_omni.py:14-14](). |
| `talker_hidden_size` | 768 | Hidden dimension size for the Talker branch [model/model_omni.py:15-15](). |
| `audio_vocab_size` | 2112 | Size of the Mimi audio codebook vocabulary [model/model_omni.py:19-19](). |
| `image_token_len` | 64 | Number of visual tokens injected into the sequence [model/model_omni.py:28-28](). |

Sources: [model/model_omni.py:10-30]()

## Input Projectors and Processors

### MMAudioProjector & MMVisionProjector
Both projectors use a two-layer MLP with LayerNorm and GELU activation to align external encoder features (SenseVoice for audio, SigLIP2 for vision) with the Thinker's hidden dimension.
*   **Audio**: Projects `audio_hidden_size` (512) to `hidden_size` [model/model_omni.py:31-41]().
*   **Vision**: Projects `image_hidden_size` (768) to `hidden_size` [model/model_omni.py:44-54]().

### SenseVoiceAudioProcessor
This class acts as a wrapper for the SenseVoice frontend, converting raw waveforms into Fbank features suitable for the frozen audio encoder [model/model_omni.py:78-86]().

Sources: [model/model_omni.py:31-54](), [model/model_omni.py:78-86]()

## Talker Module (TalkerModule)

The `TalkerModule` is a dedicated transformer branch responsible for predicting audio tokens.

### Multi-Token Prediction (MTP)
Unlike the text head, the Talker uses a specialized `TalkerHead` and `TalkerEmbedding` to handle the hierarchical nature of Mimi codes (8 layers of codebooks).
*   **TalkerHead**: Uses a shared `base` linear layer and a `ModuleList` of `adapters` to predict 8 layers of audio codes simultaneously [model/model_omni.py:57-66]().
*   **TalkerEmbedding**: Aggregates embeddings from multiple codebook layers by summing the base embedding with layer-specific adapters [model/model_omni.py:68-77]().

### Bridge Mechanism
The Talker receives input from two sources:
1.  **Text Context**: Hidden states from the Thinker's `bridge_layer` are projected via `embed_proj` [model/model_omni.py:97-97]().
2.  **Acoustic Context**: Previous audio tokens are embedded and projected via `codec_proj` [model/model_omni.py:96-96]().

These are combined using learnable scalars `text_scale` and `audio_scale` to balance linguistic and acoustic influence [model/model_omni.py:98-98]().

Sources: [model/model_omni.py:57-77](), [model/model_omni.py:88-102]()

## Forward Pass Logic (MiniMindOmni.forward)

The `forward()` method manages the injection of multimodal features and the branching of the Talker.

**Data Flow in MiniMindOmni.forward()**
```mermaid
sequenceDiagram
    participant I as Input (Text/Img/Aud)
    participant E as Encoders (SigLIP/SenseVoice)
    participant P as Projectors (Vision/Audio)
    participant TK as Thinker (Layers 0 to N)
    participant TL as TalkerModule
    participant H as Heads (LM Head / Talker Head)

    I->>E: Raw Signals
    E->>P: Features
    P->>TK: Injected Embeddings
    loop Thinker Layers
        TK->>TK: Self-Attention & FFN
        Note over TK: At bridge_layer
        TK-->>TL: Hidden States (Projected)
    end
    TK->>H: Final Hidden States
    TL->>H: Audio Hidden States
    H->>I: Text Logits & Audio Codes
```

### Feature Injection
`MiniMindOmni` identifies placeholder tokens (`<|audio_pad|>` and `<|image_pad|>`) in the input sequence and replaces their embeddings with features from the projectors [model/model_omni.py:164-187]().

### Branching
During the Thinker's forward loop, if the current layer matches the `bridge_layer`, the hidden states are captured. These states are then passed to the `TalkerModule` to compute audio-specific logits alongside the standard text generation [model/model_omni.py:202-212]().

Sources: [model/model_omni.py:164-220]()

---

# Page: Tokenizer, Config, and Speaker Assets

# Tokenizer, Config, and Speaker Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/speaker/voice_clone.pt](model/speaker/voice_clone.pt)
- [model/speaker/voices.pt](model/speaker/voices.pt)
- [model/speaker/voices_unseen.pt](model/speaker/voices_unseen.pt)
- [model/tokenizer.json](model/tokenizer.json)
- [model/tokenizer_config.json](model/tokenizer_config.json)
- [model/vad/silero_vad.onnx](model/vad/silero_vad.onnx)

</details>



This section documents the foundational assets required for multimodal processing in MiniMind-O. It covers the custom tokenizer and its special tokens, the pre-computed speaker embeddings used for voice conditioning and cloning, and the external Silero VAD model used for real-time interaction.

## Tokenizer and Special Tokens

MiniMind-O utilizes a custom Byte-Pair Encoding (BPE) tokenizer defined in `tokenizer.json` and `tokenizer_config.json`. The tokenizer is extended with a significant number of special tokens to handle multimodal boundaries and structural formatting.

### Multimodal Placeholder Tokens
To represent non-textual data within the LLM's causal sequence, specific tokens act as placeholders or boundary markers.

| Token | ID | Purpose |
| :--- | :--- | :--- |
| `<|audio_start|>` | 14 | Marks the beginning of an audio feature sequence [model/tokenizer.json:134-140](). |
| `<|audio_end|>` | 15 | Marks the end of an audio feature sequence [model/tokenizer.json:141-147](). |
| `<|audio_pad|>` | 16 | Placeholder for audio frames in the input sequence [model/tokenizer.json:151-157](). |
| `<|image_pad|>` | 12 | Placeholder for vision patches in the input sequence [model/tokenizer.json:116-122](). |
| `<|vision_start|>` | 9 | Boundary for vision-related content [model/tokenizer.json:88-94](). |
| `<|vision_end|>` | 10 | Boundary for vision-related content [model/tokenizer.json:96-102](). |

### Talker-Specific Tokens
The Talker module (TTS path) uses a separate set of special tokens to manage the generation of audio frames.

| Token | ID | Purpose |
| :--- | :--- | :--- |
| `<|audio_stop|>` | 35 | Signals the end of audio generation for the Talker [model/tokenizer.json:320-326](). |
| `<|audio_spk|>` | 36 | Used for speaker conditioning in the Talker sequence [model/tokenizer.json:328-334](). |

### Logical and Structural Tokens
The model also includes tokens for chain-of-thought reasoning and tool use.

| Token | ID | Purpose |
| :--- | :--- | :--- |
| `` | 26 | Ends a reasoning block [model/tokenizer.json:241-247](). |
| `<|im_start|>` | 1 | Start of a chat message (ChatML format) [model/tokenizer.json:16-22](). |
| `<|im_end|>` | 2 | End of a chat message [model/tokenizer.json:25-31](). |

**Sources:** [model/tokenizer.json:1-334](), [model/tokenizer_config.json:1-247]()

---

## Speaker Assets (.pt files)

MiniMind-O stores pre-computed speaker characteristics in PyTorch serialized files. These files contain two primary components for each speaker: `spk_emb` (speaker embedding) and `ref_codes` (reference Mimi code frames).

### Asset Categories
*   **`voices.pt`**: Contains embeddings for the standard set of internal voices used during training and common inference (e.g., "dylan", "eric", "serena", "uncle_fu", "vivian") [model/speaker/voices.pt:1-12]().
*   **`voices_unseen.pt`**: Contains embeddings for speakers not encountered during specific training stages, used to evaluate zero-shot voice generalization (e.g., "arthur", "chelsie", "momo", "moon") [model/speaker/voices_unseen.pt:1-10]().
*   **`voice_clone.pt`**: A dynamic asset used by the WebUI and inference scripts to store temporary embeddings generated from user-provided reference audio for voice cloning [model/speaker/voice_clone.pt:1-3]().

### Data Structure
Each speaker entry is a dictionary containing:
1.  **`spk_emb`**: A `FloatStorage` tensor representing the latent identity of the speaker [model/speaker/voices.pt:8-10]().
2.  **`ref_codes`**: A `LongStorage` tensor containing 8-layer Mimi codes from a reference audio clip, providing prosodic and stylistic guidance to the Talker module [model/speaker/voices.pt:1-5]().

**Sources:** [model/speaker/voices.pt:1-13](), [model/speaker/voices_unseen.pt:1-10](), [model/speaker/voice_clone.pt:1-3]()

---

## Silero VAD (Voice Activity Detection)

The project includes `silero_vad.onnx`, a pre-trained Silero VAD model exported to the ONNX format. This is a critical asset for real-time duplex interaction.

### Implementation Role
In the streaming inference pipeline (specifically in the WebUI and CLI real-time sessions), the VAD model is used to:
1.  Monitor the microphone input stream.
2.  Detect the start of human speech to trigger the "Barge-in" mechanism (interrupting the model's current audio output).
3.  Detect the end of speech to signal the LLM to begin processing the user's query.

The model architecture includes operators such as `Conv`, `Relu`, `ReduceMean`, and `Sigmoid` (implied by the VAD task) to process audio features and output a probability of speech presence [model/vad/silero_vad.onnx:191-224]().

**Sources:** [model/vad/silero_vad.onnx:1-365]()

---

## Data Flow and Code Entity Mapping

The following diagrams illustrate how these assets are loaded and utilized by the system's code entities.

### Tokenizer and Config Integration
This diagram bridges the natural language tokens to the internal `MiniMindOmni` processing logic.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserText["User Text/Prompt"]
        SpecialTokens["<|audio_pad|>, <|image_pad|>"]
    end

    subgraph "CodeEntitySpace"
        T["AutoTokenizer (tokenizer.json)"]
        OC["OmniConfig"]
        MMO["MiniMindOmni (model_omni.py)"]
    end

    UserText --> T
    SpecialTokens --> T
    T -- "token_ids" --> MMO
    OC -- "vocab_size / pad_token_id" --> MMO
```

**Sources:** [model/tokenizer.json:1-160](), [model/tokenizer_config.json:1-141]()

### Speaker Asset Flow
This diagram shows how speaker identity is injected into the Talker module.

```mermaid
graph LR
    subgraph "SpeakerAssets"
        VPT["voices.pt / voices_unseen.pt"]
    end

    subgraph "SystemLogic"
        Eval["eval_omni.py / web_demo_omni.py"]
        TM["TalkerModule (model_omni.py)"]
    end

    VPT -- "torch.load()" --> Eval
    Eval -- "spk_emb (Conditioning)" --> TM
    Eval -- "ref_codes (Style)" --> TM
```

**Sources:** [model/speaker/voices.pt:1-12](), [model/speaker/voices_unseen.pt:1-10]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/a2a_training_curves.jpg](images/a2a_training_curves.jpg)
- [images/t2a_training_curves.jpg](images/t2a_training_curves.jpg)
- [images/training_pipeline.jpg](images/training_pipeline.jpg)
- [trainer/train.sh](trainer/train.sh)
- [trainer/train_sft_omni.py](trainer/train_sft_omni.py)
- [trainer/trainer_utils.py](trainer/trainer_utils.py)

</details>



The MiniMind-O training pipeline is designed as a multi-stage Supervised Fine-Tuning (SFT) curriculum. It transitions the model from text-to-audio generation (T2A) to full omni-modal interaction (A2A and I2T). The pipeline leverages distributed training, mixed precision, and a unique "Talker warm-start" strategy to efficiently align multimodal inputs with the model's latent space.

### Pipeline Overview

The training process is orchestrated by `train_sft_omni.py`, which supports three primary training modes: `audio_proj` (aligning audio features), `vision_proj` (aligning visual features), and `all` (full parameter tuning) [trainer/train_sft_omni.py:155-157]().

#### Training Workflow
The following diagram illustrates the progression from data ingestion to the evolution of the `MiniMindOmni` model state.

**Training Flow and Code Entity Mapping**
```mermaid
graph TD
    subgraph "Data_Preparation"
        A["sft_t2a.parquet"] --> D["OmniDataset"]
        B["sft_a2a.parquet"] --> D["OmniDataset"]
        C["sft_i2t.parquet"] --> D["OmniDataset"]
    end

    subgraph "Training_Orchestration_[train_sft_omni.py]"
        D --> E["omni_collate_fn"]
        E --> F["train_epoch()"]
        F --> G["Loss_Calculation"]
        G --> H["Text_Loss_(CE)"]
        G --> I["Audio_Loss_(8-layer_CE)"]
    end

    subgraph "Model_State_Evolution"
        J["LLM_Weights"] -- "init_omni_model" --> K["MiniMindOmni"]
        K -- "T2A_Stage" --> L["sft_zero.pth"]
        L -- "A2A/I2T_Stage" --> M["sft_omni.pth"]
    end

    F -.-> |"Update_Params"| K
```
**Sources:** [trainer/train_sft_omni.py:25-49](), [trainer/train_sft_omni.py:52-138](), [trainer/train.sh:23-25](), [trainer/trainer_utils.py:66-91]()

---

### Three-Stage SFT Approach

The training is divided into three distinct stages to ensure stable convergence and effective multimodal alignment.

1.  **Stage 1: Text-to-Audio (T2A):** Focuses on teaching the `TalkerHead` to generate Mimi acoustic codes from text tokens. This establishes the foundation for the model's "voice" [trainer/train.sh:3]().
2.  **Stage 2: Audio-to-Audio (A2A):** Introduces the `MMAudioProjector`. Initial sub-steps often freeze the backbone and only train the projector (`--mode audio_proj`) before moving to full-parameter fine-tuning [trainer/train.sh:4-5]().
3.  **Stage 3: Image-to-Text (I2T):** Integrates the `MMVisionProjector` to allow the model to perceive images and respond via text or audio [trainer/train.sh:6-7]().

The execution of these stages is defined in `train.sh` [trainer/train.sh:1-25]().

For details on the dataset structure and sequence construction, see [Dataset: OmniDataset](#3.1).

---

### Distributed Training and Utilities

MiniMind-O utilizes PyTorch Distributed Data Parallel (DDP) for scaling across multiple GPUs.

*   **Distributed Setup:** `init_distributed_mode` initializes the NCCL backend and sets the local rank [trainer/trainer_utils.py:31-38]().
*   **Checkpointing:** The `omni_checkpoint` function manages saving both the "clean" model weights (stripping external encoders like `audio_encoder` to save space) and the full resume state [trainer/trainer_utils.py:108-163]().
*   **Talker Warm-Start:** During the first initialization, if the `Talker` layers are uninitialized, `init_omni_model` copies weights from the top layers of the `Thinker` (LLM) to the `Talker` to provide a strong semantic starting point [trainer/trainer_utils.py:82-90]().
*   **Freeze Strategies:** The trainer supports freezing the entire backbone (`all`) or all but the last layer (`last1`) to facilitate efficient projector alignment [trainer/trainer_utils.py:92-104]().

**Distributed Training Architecture**
```mermaid
graph LR
    subgraph "DDP_Environment"
        P1["Process_0_(Main)"]
        P2["Process_1"]
        P3["Process_N"]
    end

    subgraph "Trainer_Utilities_[trainer_utils.py]"
        U1["get_lr_(Cosine)"]
        U2["SkipBatchSampler"]
        U3["omni_checkpoint"]
    end

    P1 --> U3
    P1 & P2 & P3 --> U1
    P1 & P2 & P3 --> U2
    
    subgraph "Weight_Management"
        W1["thinker.layers"] -- "init_omni_model_(Copy)" --> W2["talker.layers"]
    end
    
    P1 -.-> W1
```
**Sources:** [trainer/trainer_utils.py:26-28](), [trainer/trainer_utils.py:31-38](), [trainer/trainer_utils.py:82-90](), [trainer/trainer_utils.py:108-127]()

For more information on optimization parameters and command-line arguments, see [Training Script and Stages (train_sft_omni.py)](#3.2).

---

### Training Components

| Component | File | Responsibility |
| :--- | :--- | :--- |
| **Orchestrator** | `train_sft_omni.py` | Implements the `train_epoch` loop, loss weighting (including `stop_mask` for audio), and gradient accumulation [trainer/train_sft_omni.py:52-138](). |
| **Dataset Loader** | `omni_dataset.py` | Handles Parquet loading, `augment_wav` (noise, speed, reverb), and `augment_mel` (SpecAugment) [dataset/omni_dataset.py:44-147](). |
| **Optimization** | `trainer_utils.py` | Cosine learning rate scheduling (`get_lr`) and distributed initialization [trainer/trainer_utils.py:26-38](). |
| **Shell Script** | `train.sh` | Provides the curriculum sequences and hyperparameters for both Dense and MoE model variants [trainer/train.sh:1-25](). |

For a deep dive into the helper functions and weight initialization logic, see [Trainer Utilities (trainer_utils.py)](#3.3).

---

# Page: Dataset: OmniDataset

# Dataset: OmniDataset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dataset/omni_dataset.py](dataset/omni_dataset.py)
- [images/sequence_format.jpg](images/sequence_format.jpg)

</details>



The `OmniDataset` class is the core data loading and preprocessing engine for MiniMind-O. It handles the unification of text, audio, and vision signals into a single sequence format suitable for training the Thinker-Talker architecture. It implements complex audio augmentations, scheduled sampling for robust audio generation, and precise sequence layout construction.

## Dataset Structure and Loading

The dataset is built on the **Apache Parquet** format for efficient storage and retrieval [dataset/omni_dataset.py:13-14](). The `OmniDataset` class supports loading from multiple Parquet files simultaneously by concatenating tables [dataset/omni_dataset.py:54-56](). It utilizes `pyarrow` to handle large-scale string and binary data [dataset/omni_dataset.py:13-14]().

### Sequence Layout Construction
The model processes a unified sequence where different modalities are represented by specific token segments. The `OmniDataset` prepares these sequences by interleaving text tokens with placeholders for multimodal features.

| Token Type | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `<|audio_pad|>` | Placeholder for audio features | Mapped to `audio_token_id` [dataset/omni_dataset.py:71]() |
| `<|image_pad|>` | Placeholder for vision features | Mapped to `image_token_id` [dataset/omni_dataset.py:70]() |
| `Mimi Codes` | Talker output labels | 8 layers of acoustic codes (0-2047) [dataset/omni_dataset.py:50]() |
| `Special Tokens` | Control flow | `<|audio_stop|>`, `<|audio_spk|>`, `<|audio_pad|>` [dataset/omni_dataset.py:47-49]() |

**Sources:** [dataset/omni_dataset.py:44-75]()

## Audio Processing and Augmentation

Audio data undergoes a two-stage transformation: raw waveform augmentation and spectral feature extraction.

### Waveform Augmentation (`augment_wav`)
To improve model robustness against diverse acoustic environments, the dataset applies several stochastic augmentations to the raw 16kHz audio [dataset/omni_dataset.py:89-121]():
*   **Speed Perturbation:** Randomly scales duration/pitch between 0.7x and 1.6x using `scipy.signal.resample` [dataset/omni_dataset.py:91-93]().
*   **Noise Injection:** Adds Gaussian white noise and pink noise (1/f) to simulate background environments [dataset/omni_dataset.py:95-97, 117-120]().
*   **Time Masking:** Zeroes out 0.25s segments to simulate packet loss or silence [dataset/omni_dataset.py:101-104]().
*   **Filtering & Reverb:** Applies low-pass filters (moving average) and exponential decay impulse responses to simulate telephony or room reflections [dataset/omni_dataset.py:105-115]().

### Spectral Augmentation (`augment_mel`)
After conversion to Filterbank (fbank) features via the `SenseVoiceAudioProcessor` [dataset/omni_dataset.py:144](), the dataset applies **SpecAugment** logic [dataset/omni_dataset.py:123-136]():
*   **Frequency Masking:** Randomly masks up to 64 frequency bins [dataset/omni_dataset.py:127-130]().
*   **Time Masking:** Randomly masks up to 10 frames [dataset/omni_dataset.py:132-135]().

**Sources:** [dataset/omni_dataset.py:89-146]()

## Data Flow: From Parquet to Training Batch

The following diagram illustrates how the `OmniDataset` transforms raw Parquet columns into the structured tensors required by the `MiniMindOmni` model.

### Data Transformation Pipeline
```mermaid
graph TD
    subgraph "Data Storage (Parquet Columns)"
        A["'conversations' (JSON)"]
        B["'audio' (Bytes)"]
        C["'image' (Bytes)"]
        D["'mimi_codes' (List[List[int]])"]
    end

    subgraph "OmniDataset Processing Logic"
        E["pre_processing_chat"]
        F["augment_wav & audio_processor"]
        G["vision_processor"]
        H["scheduled_sampling"]
    end

    subgraph "Sequence Layout (omni_collate_fn)"
        I["input_ids (Text + <|audio_pad|>)"]
        J["audio_features (fbank)"]
        K["pixel_values"]
        L["labels (8-layer Mimi Codes)"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
    E & F & G --> I
    F --> J
    G --> K
    H --> L
```
**Sources:** [dataset/omni_dataset.py:18-36, 54-56, 138-154, 156-200]()

## Scheduled Sampling and Talker Labels

The `OmniDataset` prepares labels for the Talker module, which predicts 8 layers of Mimi acoustic codes [dataset/omni_dataset.py:50]().

1.  **Code Retrieval:** Mimi codes are extracted from the Parquet file and converted to a long tensor [dataset/omni_dataset.py:165]().
2.  **Scheduled Sampling:** To bridge the gap between training and inference, the dataset implements a `scheduled_sampling_prob` (default 0.05) [dataset/omni_dataset.py:51, 68](). It randomly replaces a small percentage of ground-truth codes with random tokens from the audio vocabulary (0 to `audio_vocab_size`) [dataset/omni_dataset.py:167-169]().
3.  **Special Token Padding:** The code sequence is appended with an `<|audio_stop|>` token and padded to match the maximum audio length using `audio_pad_token` [dataset/omni_dataset.py:171-177]().

**Sources:** [dataset/omni_dataset.py:156-177]()

## Batching with `omni_collate_fn`

Since multimodal sequences vary significantly in length, the `omni_collate_fn` manages padding and tensor alignment for the training loop [dataset/omni_dataset.py:203-247]().

### Sequence Alignment Logic
The collate function ensures that all tensors in a batch are padded to the length of the longest sequence in that specific batch [dataset/omni_dataset.py:220]().

| Output Tensor | Content | Shape |
| :--- | :--- | :--- |
| `input_ids` | Text tokens and `<|audio_pad|>`/`<|image_pad|>` placeholders | `(B, L)` |
| `labels` | Text labels (shifted) and 8-layer Mimi code targets | `(B, L, 8)` |
| `audio_features` | Fbank features for the `MMAudioProjector` | `(B, T, 560)` |
| `pixel_values` | Image features for the `MMVisionProjector` | `(B, C, H, W)` |

### Logic for Multimodal Injection
```mermaid
graph LR
    subgraph "omni_collate_fn Alignment"
        direction TB
        S1["Find max_len in batch samples"]
        S2["Pad input_ids with tokenizer.pad_token_id"]
        S3["Pad audio_features with zeros"]
        S4["Pad labels with -100 (Loss Ignore)"]
    end

    S1 --> S2
    S1 --> S3
    S1 --> S4
```

**Sources:** [dataset/omni_dataset.py:203-247]()

---

# Page: Training Script and Stages (train_sft_omni.py)

# Training Script and Stages (train_sft_omni.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/training_pipeline.jpg](images/training_pipeline.jpg)
- [trainer/train.sh](trainer/train.sh)
- [trainer/train_sft_omni.py](trainer/train_sft_omni.py)
- [trainer/trainer_utils.py](trainer/trainer_utils.py)

</details>



The `train_sft_omni.py` script is the primary entry point for supervised fine-tuning (SFT) of the MiniMind-O model. It implements a multi-modal training loop that handles text, audio, and vision signals simultaneously. The training process is orchestrated through a staged curriculum defined in `train.sh`, which transitions the model from text-to-audio alignment to full omni-modal interaction.

## Training Orchestration and Curriculum

The training of MiniMind-O is not a single-pass process but a sequence of stages designed to build capabilities incrementally. This is managed via `trainer/train.sh` [trainer/train.sh:1-25]().

### Staged Training Strategy
The pipeline typically follows these stages:
1.  **T2A (Text-to-Audio) Warmup**: Initial training on text-to-audio data to establish the Talker's basic synthesis capabilities [trainer/train.sh:3,12,23]().
2.  **Audio Projection Alignment**: Training with `--mode audio_proj` to align the `MMAudioProjector` while freezing other components [trainer/train.sh:4,13,24]().
3.  **A2A (Audio-to-Audio) SFT**: Full model fine-tuning on audio conversation data to enable real-time speech interaction [trainer/train.sh:5,14,25]().
4.  **Vision Projection Alignment**: Training with `--mode vision_proj` to align the `MMVisionProjector` for image understanding [trainer/train.sh:6,9,15,18]().
5.  **Full Omni SFT**: Final stages of joint training across all modalities [trainer/train.sh:7-8,16-17]().

### Training Pipeline Data Flow
The following diagram illustrates how the `train_sft_omni.py` script processes multimodal inputs through the architecture.

**Multimodal Training Data Flow**
```mermaid
graph TD
    subgraph "Input_Processing"
        A["OmniDataset"] --> B["omni_collate_fn"]
        B --> C["Batch (input_ids, audio_inputs, pixel_values, spk_emb)"]
    end

    subgraph "Model_Forward_(MiniMindOmni)"
        C --> D["Thinker (MiniMindForCausalLM)"]
        C --> E["MMAudioProjector / MMVisionProjector"]
        E --> D
        D --> F["Bridge Layer"]
        F --> G["Talker (TalkerHead)"]
    end

    subgraph "Loss_Calculation"
        D --> H["Text CrossEntropyLoss"]
        G --> I["Audio CrossEntropyLoss (8 layers)"]
        D -- "MoE Only" --> J["aux_loss"]
        H & I & J --> K["Total Loss"]
    end

    K --> L["Optimizer Step (scaler)"]
```
**Sources:** [trainer/train_sft_omni.py:25-49](), [trainer/train_sft_omni.py:73-96]()

## Implementation Details

### Dual Cross-Entropy Loss
The `train_epoch` function [trainer/train_sft_omni.py:52-138]() calculates two primary losses to supervise the "Thinker" and "Talker" paths respectively:

*   **Text Loss**: Standard cross-entropy on `res.logits` against `labels`. Tokens marked with `-100` are ignored [trainer/train_sft_omni.py:77-80]().
*   **Audio Loss**: Calculated across 8 layers of Mimi codebooks. Each layer's loss is averaged [trainer/train_sft_omni.py:82-94]().
    *   **Stop-Token Weighting**: To ensure the model learns when to stop speaking, the `<|audio_stop|>` token (ID 2050) is given a 10x weight (1 + 9) in the audio loss calculation [trainer/train_sft_omni.py:88-90]().

### Distributed and Precision Setup
The script utilizes several PyTorch features for efficient training:
*   **DDP (Distributed Data Parallel)**: Initialized via `init_distributed_mode` [trainer/trainer_utils.py:31-38]() for multi-GPU scaling [trainer/train_sft_omni.py:16]().
*   **AMP (Automatic Mixed Precision)**: Uses `torch.cuda.amp.autocast` (via `autocast_ctx`) and `GradScaler` to accelerate training while maintaining stability [trainer/train_sft_omni.py:73](), [trainer/train_sft_omni.py:98]().
*   **Gradient Accumulation**: Simulated larger batch sizes by accumulating gradients over `args.accumulation_steps` before calling `scaler.step(optimizer)` [trainer/train_sft_omni.py:99-103]().

### Training Modes and Freeze Logic
The script supports specific modes that determine which parameters are trainable. The `init_omni_model` utility [trainer/trainer_utils.py:66-105]() also handles backbone freezing strategies:
| Mode | Description | Implementation |
| :--- | :--- | :--- |
| `audio_proj` | Only trains the `MMAudioProjector`. | [trainer/train.sh:4,13,24]() |
| `vision_proj` | Only trains the `MMVisionProjector`. | [trainer/train.sh:6,9,15,18]() |
| `all` | Trains all parameters (default). | [trainer/train_sft_omni.py:140-155]() |

**Sources:** [trainer/train_sft_omni.py:140-155](), [trainer/trainer_utils.py:92-104]()

## Command-Line Arguments
The script exposes numerous arguments to control the training process [trainer/train_sft_omni.py:141-180]():

| Argument | Default | Description |
| :--- | :--- | :--- |
| `--data_path` | `../dataset/sft_omni.parquet` | Path to the training parquet file. |
| `--mode` | `all` | Training mode (`all`, `audio_proj`, `vision_proj`). |
| `--from_weight` | `llm` | Initial weights to load via `init_omni_model`. |
| `--learning_rate` | `5e-4` | Initial learning rate for `get_lr` cosine schedule. |
| `--use_moe` | `0` | Whether to use the Mixture-of-Experts (MoE) variant. |
| `--use_compile` | `0` | Enables `torch.compile` for kernel fusion. |

## Training Loop Logic
The `train_epoch` function iterates through the `DataLoader`, performing the forward pass, loss computation, and optimization steps.

**Code Entity Interaction: Training Loop**
```mermaid
sequenceDiagram
    participant D as "DataLoader (omni_collate_fn)"
    participant M as "MiniMindOmni (model)"
    participant O as "Optimizer (AdamW)"
    participant S as "GradScaler (scaler)"

    loop "Every Step"
        D->>M: "input_ids, audio_inputs, pixel_values, spk_emb"
        M->>M: "res = model.forward()"
        M-->>M: "Calculate Text Loss + Audio Loss"
        M->>S: "scaler.scale(loss).backward()"
        alt "step % accumulation_steps == 0"
            S->>O: "scaler.step(optimizer)"
            O->>M: "update weights"
            O->>O: "optimizer.zero_grad()"
            S->>S: "scaler.update()"
        end
    end
    Note over M,O: "Periodic Checkpointing via omni_checkpoint()"
```
**Sources:** [trainer/train_sft_omni.py:55-105](), [trainer/train_sft_omni.py:126-127]()

### Checkpointing and Talker Warm-start
During training, the script periodically saves the model state.
*   **Encoder Filtering**: It specifically filters out the `audio_encoder` weights from the saved `.pth` file [trainer/train_sft_omni.py:124](), as these are fixed external components.
*   **Talker Initialization**: If starting from a base LLM without a Talker, `init_omni_model` can copy weights from the Thinker's last layers to the Talker's layers to provide a warm start [trainer/trainer_utils.py:82-90]().
*   **Full State**: The `omni_checkpoint` utility [trainer/trainer_utils.py:108-163]() saves full training states, including optimizer parameters, current epoch/step, and the `GradScaler` state [trainer/train_sft_omni.py:126-127]().

**Sources:**
- `trainer/train_sft_omni.py` [1-180]()
- `trainer/train.sh` [1-25]()
- `trainer/trainer_utils.py` [26-28, 31-38, 66-105, 108-163]()

---

# Page: Trainer Utilities (trainer_utils.py)

# Trainer Utilities (trainer_utils.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trainer/train.sh](trainer/train.sh)
- [trainer/train_sft_omni.py](trainer/train_sft_omni.py)
- [trainer/trainer_utils.py](trainer/trainer_utils.py)

</details>



The `trainer_utils.py` module provides a comprehensive suite of helper functions and classes designed to manage the training lifecycle of MiniMind-O. It handles distributed environment initialization, model weight management (including cross-module initialization), learning rate scheduling, and checkpointing for both the Thinker and Talker components.

## Distributed and Environment Setup

MiniMind-O utilizes the NCCL backend for distributed training. The utility functions ensure that random seeds are synchronized across processes and that logging is restricted to the primary process to prevent terminal clutter.

*   **`init_distributed_mode`**: Initializes the process group using the NCCL backend. It detects the `RANK` from environment variables and sets the corresponding `LOCAL_RANK` as the CUDA device [trainer/trainer_utils.py:31-38]().
*   **`setup_seed`**: Ensures reproducibility by setting seeds for `random`, `numpy`, and `torch` (including `torch.backends.cudnn.deterministic` and `torch.backends.cudnn.benchmark` flags) [trainer/trainer_utils.py:41-48]().
*   **`is_main_process`**: A utility to check if the current process is the rank 0 process or if distributed mode is not initialized [trainer/trainer_utils.py:17-18]().
*   **`Logger`**: Wraps the standard `print` function to ensure output only occurs on the main process [trainer/trainer_utils.py:21-23]().

Sources: [trainer/trainer_utils.py:17-48]()

## Model Initialization and Weight Loading

The `init_omni_model` function is the primary entry point for constructing the `MiniMindOmni` architecture and loading pre-trained weights. It features a unique "warm-start" mechanism for the Talker module.

### Talker Warm-Start Mechanism
If the `TalkerModule` has the same hidden dimension as the `Thinker` backbone and no Talker-specific weights are found in the checkpoint, the utility copies the weights from the final layers of the Thinker to the Talker. This allows the Talker to inherit the language modeling capabilities of the Thinker before audio-specific SFT begins [trainer/trainer_utils.py:82-90]().

### Freeze Strategies
The utility supports granular freezing of the model backbone to facilitate different training stages (e.g., training only projectors or the Talker head):
*   **`all`**: Freezes the entire `MiniMindModel` backbone within the Omni wrapper [trainer/trainer_utils.py:93-96]().
*   **`last1`**: Freezes all layers in the backbone except for the final transformer block [trainer/trainer_utils.py:97-104]().

### Parameter Logging
The `log_model_params` function calculates and logs the total and active parameter counts. It specifically handles MoE (Mixture of Experts) configurations by distinguishing between `n_routed_experts` and `n_shared_experts`, while ignoring external encoders like `audio_encoder` or `vision_encoder` [trainer/trainer_utils.py:51-63]().

Sources: [trainer/trainer_utils.py:51-104]()

## Training Utilities Logic Flow

The following diagram illustrates how `init_omni_model` orchestrates the setup of the model, encoders, and weights.

**Model Initialization Flow**
```mermaid
graph TD
    subgraph "init_omni_model_Process"
        START["Start"] --> TOK["Initialize_AutoTokenizer"]
        TOK --> OMNI["Instantiate_MiniMindOmni"]
        OMNI --> LOAD_W["Load_.pth_Weights"]
        
        LOAD_W --> SHAPE_CHK{"Shape_Match?"}
        SHAPE_CHK -- "No" --> SKIP["Log_&_Skip_Incompatible_Layers"]
        SHAPE_CHK -- "Yes" --> SD["load_state_dict_strict_False"]
        
        SD --> TALK_INIT{"Talker_Empty_&_Dim_Match?"}
        TALK_INIT -- "Yes" --> COPY["Copy_Thinker_Layers_N-K_to_N_to_Talker_Layers_0_to_K"]
        TALK_INIT -- "No" --> FRZ["Apply_Freeze_Strategy"]
        COPY --> FRZ
        
        FRZ --> END["Return_model_tokenizer"]
    end

    subgraph "Code_Entities"
        OMNI_C["MiniMindOmni"]
        SD_C["load_state_dict"]
        FRZ_C["freeze_backbone"]
        INIT_F["init_omni_model"]
    end
    
    OMNI --- OMNI_C
    SD --- SD_C
    FRZ --- FRZ_C
    START --- INIT_F
```
Sources: [trainer/trainer_utils.py:66-105]()

## Learning Rate and Optimization

MiniMind-O employs a cosine annealing schedule for the learning rate.

*   **`get_lr`**: Implements a cosine decay where the learning rate starts at the base `lr` and decays to 10% of that value by the end of the total steps: $lr \times (0.1 + 0.45 \times (1 + \cos(\pi \times \frac{step}{total})))$ [trainer/trainer_utils.py:26-28]().
*   **`SkipBatchSampler`**: A custom `Sampler` used during resume operations to skip already processed batches in a specific epoch by iterating through the internal sampler without yielding until the `skip_id` is reached [trainer/trainer_utils.py:167-183]().

Sources: [trainer/trainer_utils.py:26-28](), [trainer/trainer_utils.py:167-183]()

## Checkpointing and Resuming

The `omni_checkpoint` function manages two types of files: the standard model weights and a "resume" file containing optimizer states and metadata.

| Feature | Implementation Detail |
| :--- | :--- |
| **Weight Stripping** | Automatically removes `audio_encoder.` and `vision_encoder.` parameters from saved files to save space [trainer/trainer_utils.py:118-119](). |
| **Precision** | Weights are converted to `.half()` precision and moved to `.cpu()` before saving [trainer/trainer_utils.py:120](). |
| **Step Scaling** | If resuming on a different number of GPUs, the `step` count is automatically scaled by the ratio of `saved_ws` to `current_ws` [trainer/trainer_utils.py:159-161](). |
| **Atomic Save** | Uses `.tmp` file extensions and `os.replace` to prevent checkpoint corruption [trainer/trainer_utils.py:121-123](). |

**Checkpoint Data Structure**
```mermaid
graph LR
    subgraph "omni_checkpoint_Save_Mode"
        MODEL["raw_model.state_dict"] --> FILTER["Filter_audio_vision_encoders"]
        FILTER --> HALF["Convert_to_Half_CPU"]
        HALF --> SAVE_PTH["Save_weight.pth"]
        
        SAVE_PTH --> META["Gather_Metadata"]
        META --> OPT["optimizer.state_dict"]
        META --> STEP["Current_Step_Epoch"]
        META --> WS["World_Size"]
        META --> WANDB["WandB_Run_ID"]
        
        OPT & STEP & WS & WANDB --> SAVE_RES["Save_weight_resume.pth"]
    end
```
Sources: [trainer/trainer_utils.py:108-163]()

## Data Flow: From Utilities to Trainer

The following diagram maps the utility functions to their roles within the training loop.

**Utility Integration Map**
```mermaid
sequenceDiagram
    participant T as train_sft_omni.py
    participant U as trainer_utils.py
    participant M as MiniMindOmni
    
    T->>U: init_distributed_mode()
    U-->>T: local_rank
    T->>U: setup_seed(42)
    T->>U: init_omni_model(...)
    U->>M: MiniMindOmni(omni_config)
    U->>U: load_state_dict()
    U-->>T: model, tokenizer
    
    loop Training Steps
        T->>U: get_lr(step, total, base_lr)
        U-->>T: current_lr
        T->>T: train_epoch
        T->>U: omni_checkpoint(model, optimizer, ...)
    end
```
Sources: [trainer/train_sft_omni.py:20-127](), [trainer/trainer_utils.py:26-163]()

---

# Page: Inference and Evaluation

# Inference and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval_omni.py](eval_omni.py)
- [images/image2audio_qualitative.jpg](images/image2audio_qualitative.jpg)
- [images/qual_a2a.jpg](images/qual_a2a.jpg)
- [images/realtime_interaction.jpg](images/realtime_interaction.jpg)
- [requirements.txt](requirements.txt)
- [scripts/web_demo_omni.py](scripts/web_demo_omni.py)
- [webui/web_demo.py](webui/web_demo.py)

</details>



This section provides an overview of the inference and evaluation ecosystem for MiniMind-O. The project supports multimodal interaction through a Command Line Interface (CLI) for batch evaluation and two distinct web-based demonstration interfaces for real-time interaction.

MiniMind-O is designed to process text, audio, and vision signals simultaneously, producing both text and streaming audio outputs. The inference pipeline bridges the **Thinker** (LLM backbone) and the **Talker** (audio generation head) to provide a unified "Omni" experience [eval_omni.py:50-54]().

### Inference Workflow Overview

The following diagram illustrates the data flow from multimodal inputs through the code entities that manage the inference process.

**MiniMind-O Inference Flow**
```mermaid
graph TD
    subgraph "Input Space"
        A["Text Prompt"]
        B["Audio File (.mp3/.wav)"]
        C["Image File (.jpg)"]
    end

    subgraph "Inference Logic (eval_omni.py)"
        D["init_model()"]
        E["eval_sample()"]
        F["MiniMindOmni.generate()"]
    end

    subgraph "Output Space"
        G["Thinker Text Output"]
        H["Talker Mimi Codes"]
        I["MimiModel.decode()"]
        J["Final Audio (.mp3)"]
    end

    A --> E
    B --> E
    C --> E
    D --> E
    E --> F
    F --> G
    F --> H
    H --> I
    I --> J
```
**Sources:** [eval_omni.py:17-88](), [eval_omni.py:43-54]()

---

### 4.1 CLI Inference (`eval_omni.py`)
The primary tool for quantitative and qualitative evaluation is `eval_omni.py`. It supports loading models in both native PyTorch `.pth` format (from a local directory) and the HuggingFace `transformers` format via `AutoModelForCausalLM` [eval_omni.py:17-33]().

*   **Capabilities**: It performs streaming generation where text tokens and audio frames (Mimi codes) are collected concurrently in a loop [eval_omni.py:57-64]().
*   **Voice Conditioning**: Users can specify speaker embeddings (`spk_emb`) or reference audio codes (`ref_codes`) to control the output voice identity [eval_omni.py:43-54]().
*   **Audio Decoding**: The script utilizes the `MimiModel` to convert 8-layer codebook frames into 24 kHz audio signals, which are then exported as MP3 files [eval_omni.py:75-81]().
*   **CLI Arguments**: Supports extensive configuration including `--temperature`, `--top_p`, `--open_thinking` (thinking mode), and `--decode_audio` [eval_omni.py:91-109]().

For details, see [CLI Inference (eval_omni.py)](#4.1).

**Sources:** [eval_omni.py:17-88](), [eval_omni.py:92-108]()

---

### 4.2 Evaluation Dataset (`dataset/eval_omni/`)
To ensure consistent testing, the project includes a standardized evaluation directory containing assets for various modalities.

| Asset Type | Naming Convention | Content Description |
|:---|:---|:---|
| **Audio Prompts** | `audio-{lang}-{id}_{slug}.mp3` | 28 prompts (14 EN, 14 ZH) for speech-to-speech testing [eval_omni.py:103](). |
| **Test Images** | `image-{id}-{desc}.jpg` | Images for vision-language tasks [eval_omni.py:104](). |
| **Multimodal** | `img-{id}_{slug}.mp3` | Audio questions specifically paired with visual inputs. |

The `eval_omni.py` script iterates through these assets based on the selected `--mode` (e.g., text, audio, image, or clone) [eval_omni.py:107-110]().

For details, see [Evaluation Dataset (dataset/eval_omni/)](#4.2).

**Sources:** [eval_omni.py:103-104](), [eval_omni.py:116-140]()

---

### 4.3 Web Demo Interfaces
MiniMind-O provides two distinct web interfaces to demonstrate real-time capabilities, including "barge-in" (the ability to interrupt the model) and voice cloning [scripts/web_demo_omni.py:17-18](), [webui/web_demo.py:4-6]().

1.  **Gradio Demo (`scripts/web_demo_omni.py`)**: A mobile-optimized interface supporting streaming playback, voice selection, and on-the-fly ASR using `funasr` [scripts/web_demo_omni.py:128-133]().
2.  **Flask + WebSocket Demo (`webui/web_demo.py`)**: A high-performance web interface using Server-Sent Events (SSE) for text and WebSockets for audio [webui/web_demo.py:4-20](). It utilizes a `RealtimeSession` [webui/web_demo.py:11]() to manage the state of the conversation and includes a dedicated VAD loop for user input detection.

Both interfaces support a voice cloning workflow where a short recording is processed to extract `spk_emb` and `ref_codes` [webui/web_demo.py:164-180]().

For details, see [Web Demo Interfaces](#4.3).

**Sources:** [scripts/web_demo_omni.py:107-160](), [webui/web_demo.py:11-28]()

---

### System Component Interaction

This diagram bridges the high-level inference modes to the underlying code entities and model components.

**Multimodal Entity Mapping**
```mermaid
graph LR
    subgraph "Inference Modes"
        M1["Text-to-Audio"]
        M2["Audio-to-Audio"]
        M3["Vision-to-Text"]
    end

    subgraph "Core Components (model_omni.py)"
        C1["MiniMindOmni"]
        C2["MMAudioProjector"]
        C3["MMVisionProjector"]
        C4["TalkerHead"]
    end

    subgraph "External Encoders"
        E1["SenseVoiceSmall"]
        E2["SigLIP2"]
        E3["MimiModel"]
    end

    M1 --> C1
    M2 --> E1
    E1 --> C2
    C2 --> C1
    M3 --> E2
    E2 --> C3
    C3 --> C1
    C1 --> C4
    C4 --> E3
```
**Sources:** [eval_omni.py:22-39](), [scripts/web_demo_omni.py:76-81]()

---

# Page: CLI Inference (eval_omni.py)

# 4.1 CLI Inference (eval_omni.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval_omni.py](eval_omni.py)
- [model/model_minimind.py](model/model_minimind.py)
- [model/model_omni.py](model/model_omni.py)

</details>



The `eval_omni.py` script serves as the primary command-line interface for performing inference with the MiniMind-O model. It supports multimodal inputs (text, audio, and images) and provides a comprehensive environment for evaluating the model's performance across various interaction modes, including streaming text generation and audio synthesis via the Mimi codec.

## Model Initialization

The initialization process handles two primary weight formats: native PyTorch `.pth` files and the HuggingFace Transformers format.

### init_model Function
The `init_model` function [eval_omni.py:17-40]() orchestrates the loading of the Thinker (LLM), the multimodal projectors, and the Talker (audio generation) components.

*   **Native Loading**: If the path indicates a native model, it initializes a `MiniMindOmni` instance using `OmniConfig` [eval_omni.py:22-27](). It then loads the state dictionary from the specified directory [eval_omni.py:31](). The filename is constructed dynamically based on `hidden_size` and `use_moe` flags [eval_omni.py:20-21]().
*   **HuggingFace Loading**: If a HuggingFace path is provided, it uses `AutoModelForCausalLM` with `trust_remote_code=True` [eval_omni.py:33]().
*   **Encoders**: External encoders for audio (SenseVoice) and vision (SigLIP) are loaded into the model object using `MiniMindOmni.load_sensevoice` and `MiniMindOmni.load_vision` [eval_omni.py:28-29, 34-35]().
*   **Audio Codec**: The `MimiModel` from HuggingFace is initialized to decode the Talker's discrete code outputs into listenable audio [eval_omni.py:39]().

Sources: [eval_omni.py:17-40](), [model/model_omni.py:105-121]()

## Inference Data Flow

The script processes inputs through the `eval_sample` function, which manages the lifecycle of a single generation request.

### Generation Process
1.  **Template Application**: The input prompt is wrapped in a chat template using the tokenizer's `apply_chat_template`. This function handles the `open_thinking` mode by appending specific triggers to the prompt [eval_omni.py:45]().
2.  **Streaming Execution**: `model.generate` is called with `stream=True` and `return_audio_codes=True` [eval_omni.py:50-54](). This method returns a generator yielding tuples of `(text_token, audio_frame)`.
3.  **Dual Output Handling**:
    *   **Thinker**: Text tokens are decoded and printed to the console in real-time. The script tracks `history_idx` to ensure only new characters are printed [eval_omni.py:58-62]().
    *   **Talker**: Mimi audio frames (8-layer code vectors) are collected into an `audio_frames` list for post-generation decoding [eval_omni.py:63-64]().

### Audio Decoding
If `--decode_audio` is enabled, the collected frames are processed after the Thinker finishes:
*   **Filtering**: Frames are validated to ensure they contain 8 layers [eval_omni.py:71]().
*   **Tensor Construction**: Frames are stacked and transposed to a tensor of shape `[1, 8, sequence_length]` [eval_omni.py:75]().
*   **Clamping**: Values are clamped to the valid codebook range (indices >= 2049 are zeroed) to prevent decoding errors [eval_omni.py:76](). This corresponds to the special tokens defined in `OmniConfig` like `audio_pad_token` (2049) [model/model_omni.py:20]().
*   **Waveform Synthesis**: The `mimi_model.decode` function converts codes to raw waveforms [eval_omni.py:77]().
*   **Export**: The resulting audio is saved as a `.wav` file at 24kHz and then exported to `.mp3` using `pydub` with a 64k bitrate [eval_omni.py:80-81]().

Sources: [eval_omni.py:43-88](), [model/model_omni.py:16-22]()

## Logic and Code Entity Mapping

The following diagram illustrates how CLI arguments and user inputs map to specific code entities and data structures within the inference pipeline.

### Inference Entity Bridge
```mermaid
graph TD
    subgraph "User Space (CLI Args)"
        ARGS["argparse.Namespace"]
        LT["--load_from"]
        OT["--open_thinking"]
        DA["--decode_audio"]
    end

    subgraph "Code Entity Space"
        MMO["MiniMindOmni (model_omni.py)"]
        GEN["model.generate()"]
        MIMI["MimiModel (transformers)"]
        TOK["AutoTokenizer"]
    end

    subgraph "Data Structures"
        TENS["Input Tensor (x)"]
        FRAMES["audio_frames (list)"]
        CODES["mimi_codes (Tensor)"]
    end

    LT --> TOK
    LT --> MMO
    OT --> GEN
    TOK --> TENS
    TENS --> GEN
    GEN -- "yields (y, audio_frame)" --> FRAMES
    DA --> MIMI
    FRAMES --> CODES
    CODES --> MIMI
```
Sources: [eval_omni.py:17-109]()

## Multimodal Evaluation Modes

The `main()` function implements several evaluation modes, selected via the `--mode` argument [eval_omni.py:107-110]().

| Mode ID | Name | Description | Source |
| :--- | :--- | :--- | :--- |
| `0` | Text-only | Standard text prompts generating text/audio responses. Supports EN/ZH. | [eval_omni.py:116-129]() |
| `1` | Multi-turn | Contextual dialogue evaluation using `history` lists. | [eval_omni.py:131]() |
| `2` | Audio-only | Speech-to-Speech (S2S) using prompts from `dataset/eval_omni/`. | [eval_omni.py:143]() |
| `3` | Voice Clone | Uses `spk_emb` and `ref_codes` for zero-shot voice conditioning. | [eval_omni.py:157]() |
| `4` | Image-only | Image-to-Text/Audio using SigLIP features. | [eval_omni.py:180]() |
| `5` | Mixed | Combined Image + Audio prompts for complex scene understanding. | [eval_omni.py:195]() |

Sources: [eval_omni.py:107-210]()

## CLI Argument Reference

The script uses `argparse` to configure the inference environment [eval_omni.py:91-109]().

| Argument | Default | Description |
| :--- | :--- | :--- |
| `--load_from` | `'model'` | Path to model weights. Set to `'model'` for native `.pth` loading. |
| `--weight` | `'sft_omni'` | Prefix of the `.pth` file to load. |
| `--hidden_size` | `768` | Transformer hidden dimension. |
| `--num_hidden_layers`| `8` | Number of transformer layers. |
| `--use_moe` | `0` | Whether to use Mixture-of-Experts architecture. |
| `--temperature` | `0.7` | Softmax temperature for Thinker token sampling. |
| `--top_p` | `0.85` | Nucleus sampling threshold. |
| `--open_thinking` | `0` | If `1`, enables Chain-of-Thought (CoT) markers; disables audio. |
| `--decode_audio` | `1` | If `1`, runs the Mimi decoder to generate audio files. |

Sources: [eval_omni.py:91-109]()

## System Data Flow

The diagram below shows the sequence of operations from loading a prompt to generating an MP3 file.

### Sequential Data Flow
```mermaid
sequenceDiagram
    participant CLI as eval_omni.py (main)
    participant INIT as init_model
    participant EVAL as eval_sample
    participant MODEL as MiniMindOmni
    participant MIMI as MimiModel

    CLI->>INIT: args
    INIT->>MODEL: load_state_dict()
    INIT->>CLI: (model, tokenizer)
    CLI->>EVAL: prompt, audio/image assets
    EVAL->>MODEL: generate(stream=True)
    loop Generation Loop
        MODEL-->>EVAL: text token (y)
        MODEL-->>EVAL: audio frame (Mimi codes)
        EVAL->>EVAL: print text to console
    end
    EVAL->>MIMI: decode(stacked_frames)
    MIMI-->>EVAL: raw audio waveform
    EVAL->>EVAL: save as .wav -> .mp3
```
Sources: [eval_omni.py:43-88, 113-210]()

---

# Page: Evaluation Dataset (dataset/eval_omni/)

# Evaluation Dataset (dataset/eval_omni/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dataset/eval_omni/audio-en-01_what_do_you_usually_like_to_eat.mp3](dataset/eval_omni/audio-en-01_what_do_you_usually_like_to_eat.mp3)
- [dataset/eval_omni/audio-en-02_what_fields_does_artificial_intelligence_include.mp3](dataset/eval_omni/audio-en-02_what_fields_does_artificial_intelligence_include.mp3)
- [dataset/eval_omni/audio-en-03_please_tell_me_a_story_about_a_little_cat.mp3](dataset/eval_omni/audio-en-03_please_tell_me_a_story_about_a_little_cat.mp3)
- [dataset/eval_omni/audio-en-04_please_introduce_spring_in_one_sentence.mp3](dataset/eval_omni/audio-en-04_please_introduce_spring_in_one_sentence.mp3)
- [dataset/eval_omni/audio-en-05_why_is_the_sky_blue.mp3](dataset/eval_omni/audio-en-05_why_is_the_sky_blue.mp3)
- [dataset/eval_omni/audio-en-06_how_can_we_maintain_a_healthy_lifestyle.mp3](dataset/eval_omni/audio-en-06_how_can_we_maintain_a_healthy_lifestyle.mp3)
- [dataset/eval_omni/audio-en-07_what_is_a_black_hole.mp3](dataset/eval_omni/audio-en-07_what_is_a_black_hole.mp3)
- [dataset/eval_omni/audio-en-08_why_do_cats_like_catching_mice.mp3](dataset/eval_omni/audio-en-08_why_do_cats_like_catching_mice.mp3)
- [dataset/eval_omni/audio-en-09_how_can_i_improve_my_study_efficiency.mp3](dataset/eval_omni/audio-en-09_how_can_i_improve_my_study_efficiency.mp3)
- [dataset/eval_omni/audio-en-10_how_many_kinds_of_animals_are_there_on_earth.mp3](dataset/eval_omni/audio-en-10_how_many_kinds_of_animals_are_there_on_earth.mp3)
- [dataset/eval_omni/audio-en-11_why_does_it_snow_in_winter.mp3](dataset/eval_omni/audio-en-11_why_does_it_snow_in_winter.mp3)
- [dataset/eval_omni/audio-en-12_how_do_i_make_a_good_cup_of_coffee.mp3](dataset/eval_omni/audio-en-12_how_do_i_make_a_good_cup_of_coffee.mp3)
- [dataset/eval_omni/audio-en-13_what_is_quantum_mechanics.mp3](dataset/eval_omni/audio-en-13_what_is_quantum_mechanics.mp3)
- [dataset/eval_omni/audio-en-14_why_do_stars_twinkle.mp3](dataset/eval_omni/audio-en-14_why_do_stars_twinkle.mp3)
- [dataset/eval_omni/image-01-orange-cat-moon-desk.jpg](dataset/eval_omni/image-01-orange-cat-moon-desk.jpg)

</details>



The `dataset/eval_omni/` directory serves as a standardized technical test suite for the MiniMind-O multimodal model. It contains a curated collection of audio and image assets designed to evaluate the model's capabilities in text-to-audio (T2A), image-to-text (I2T), and complex multimodal reasoning (Audio+Image $\to$ Text/Audio). This dataset is primarily consumed by the `eval_omni.py` script to perform batch inference and quality checks.

## Directory Structure and Naming Conventions

The dataset follows a strict naming convention to facilitate automated iteration and categorization during the evaluation process [eval_omni.py:228-260]().

### 1. Audio Prompts
The directory contains 28 primary audio prompts (14 English and 14 Chinese). These files are used to test the model's speech understanding and its ability to generate relevant responses.
*   **Naming Convention:** `audio-{lang}-{id}_{slug}.mp3`
*   **Examples:**
    *   `audio-en-01_what_do_you_usually_like_to_eat.mp3` [dataset/eval_omni/audio-en-01_what_do_you_usually_like_to_eat.mp3:1-32]()
    *   `audio-en-02_what_fields_does_artificial_intelligence_include.mp3` [dataset/eval_omni/audio-en-02_what_fields_does_artificial_intelligence_include.mp3:1-40]()
    *   `audio-en-03_please_tell_me_a_story_about_a_little_cat.mp3` [dataset/eval_omni/audio-en-03_please_tell_me_a_story_about_a_little_cat.mp3:1-44]()
    *   `audio-en-04_please_introduce_spring_in_one_sentence.mp3` [dataset/eval_omni/audio-en-04_please_introduce_spring_in_one_sentence.mp3:1-47]()
    *   `audio-en-05_why_is_the_sky_blue.mp3` [dataset/eval_omni/audio-en-05_why_is_the_sky_blue.mp3:1-30]()
    *   `audio-en-06_how_can_ we_maintain_a_healthy_lifestyle.mp3` [dataset/eval_omni/audio-en-06_how_can_we_maintain_a_healthy_lifestyle.mp3:1-30]()
    *   `audio-en-07_what_is_a_black_hole.mp3` [dataset/eval_omni/audio-en-07_what_is_a_black_hole.mp3:1-23]()
    *   `audio-en-08_why_do_cats_like_catching_mice.mp3` [dataset/eval_omni/audio-en-08_why_do_cats_like_catching_mice.mp3:1-33]()
    *   `audio-en-09_how_can_i_improve_my_study_efficiency.mp3` [dataset/eval_omni/audio-en-09_how_can_i_improve_my_study_efficiency.mp3:1-43]()
    *   `audio-en-10_how_many_kinds_of_animals_are_there_on_earth.mp3` [dataset/eval_omni/audio-en-10_how_many_kinds_of_animals_are_there_on_earth.mp3:1-51]()
    *   `audio-en-11_why_does_it_snow_in_winter.mp3` [dataset/eval_omni/audio-en-11_why_does_it_snow_in_winter.mp3:1-33]()
    *   `audio-en-12_how_do_i_make_a_good_cup_of_coffee.mp3` [dataset/eval_omni/audio-en-12_how_do_i_make_a_good_cup_of_coffee.mp3:1-44]()

### 2. Visual Assets
There are 9 test images representing various scenarios, from natural scenes to complex compositions.
*   **Naming Convention:** `image-{id}-{description}.jpg`
*   **Example:** `image-01-orange-cat-moon-desk.jpg` [dataset/eval_omni/image-01-orange-cat-moon-desk.jpg:1-1]()

### 3. Multimodal (Image-Question) Audio
To evaluate the model's ability to "see" and "hear" simultaneously, the dataset includes 7 audio files that contain spoken questions specifically about the provided images.
*   **Naming Convention:** `img-{id}_{slug}.mp3` (where `{id}` corresponds to the associated image).

---

## Data Flow in Evaluation

The `eval_omni.py` script uses this directory to perform batch inference. It iterates through the assets to verify the performance of the **Thinker** (LLM backbone) and the **Talker** (Audio generation head).

### Logical Asset Mapping

| Asset Type | Count | Primary Use Case | Code Entity Association |
| :--- | :--- | :--- | :--- |
| **Pure Audio** | 28 | Speech-to-Speech (S2S) | `MMAudioProjector` $\to$ `MiniMindOmni` |
| **Pure Image** | 9 | Image Captioning / VQA | `MMVisionProjector` $\to$ `MiniMindOmni` |
| **Audio + Image** | 7 | Multimodal Reasoning | `SenseVoiceAudioProcessor` + `VisionProjector` $\to$ `Thinker` |

### Multimodal Input Integration Diagram
This diagram illustrates how assets from `dataset/eval_omni/` are transformed from raw files into the embedding space within the `MiniMindOmni` architecture.

**Asset Processing Pipeline**
```mermaid
graph TD
    subgraph "dataset/eval_omni/ (File System)"
        A1["audio-en-01_....mp3"]
        I1["image-01-....jpg"]
        M1["img-01_....mp3"]
    end

    subgraph "Preprocessing (eval_omni.py)"
        P1["librosa.load()"]
        P2["PIL.Image.open()"]
        AV["SenseVoiceAudioProcessor"]
        IV["CLIP/SigLIP (Encoder)"]
    end

    subgraph "Model Integration (model_omni.py)"
        AP["MMAudioProjector"]
        VP["MMVisionProjector"]
        TK["MiniMindModel (Thinker)"]
    end

    A1 --> P1
    M1 --> P1
    I1 --> P2
    
    P1 --> AV
    P2 --> IV
    
    AV --> AP
    IV --> VP
    
    AP --> TK
    VP --> TK
    TK --> OUT["Generated Text / Talker Audio"]
```
*Sources: [model_omni.py:341-380](), [eval_omni.py:228-260]()*

---

## Implementation Detail: `eval_omni.py` Iteration

The evaluation script automates the traversal of these assets to ensure model stability across different modalities.

### Execution Logic
1.  **Audio-Only Loop:** The script glob-searches for `audio-*.mp3` [eval_omni.py:228-235](). For each file, it extracts features via the audio encoder and feeds them into `MiniMindOmni.forward()` to generate a response.
2.  **Vision-Only Loop:** It searches for `image-*.jpg` [eval_omni.py:237-245](). It uses a default text prompt combined with the image features processed through the `MMVisionProjector`.
3.  **Multimodal Loop:** It pairs `image-{id}` with `img-{id}_*.mp3` [eval_omni.py:247-260](). The model receives both the visual tokens and the audio prompt tokens in its context window.

### Bridge Layer Data Flow
This diagram shows how the `eval_omni` assets are routed through the internal architecture defined in `model_omni.py`, specifically through the bridge layer.

**Internal Signal Routing**
```mermaid
graph LR
    subgraph "Input Assets"
        Audio["audio-*.mp3"]
        Image["image-*.jpg"]
    end

    subgraph "Projectors"
        ProjA["MMAudioProjector"]
        ProjV["MMVisionProjector"]
    end

    subgraph "Architecture (model_omni.py)"
        Thinker["MiniMindModel (Layers 0-N)"]
        Bridge["Bridge Layer (Layer N)"]
        Talker["TalkerModule (Mimi Gen)"]
        TextHead["LM Head (Text)"]
    end

    Audio --> ProjA
    Image --> ProjV
    
    ProjA --> Thinker
    ProjV --> Thinker
    
    Thinker --> Bridge
    Bridge --> Talker
    Bridge --> TextHead
```
*Sources: [model_omni.py:382-415](), [eval_omni.py:165-210]()*

---

## Summary of Assets

| Filename Pattern | Category | Description |
| :--- | :--- | :--- |
| `audio-en-*.mp3` | English Audio | General questions (e.g., AI fields [audio-en-02](), storytelling [audio-en-03](), science facts [audio-en-05]()). |
| `audio-zh-*.mp3` | Chinese Audio | Equivalent Chinese linguistic tests. |
| `image-*.jpg` | Images | Test images including cats [image-01](), fruit baskets [image-02](), and pandas [image-03](). |
| `img-*.mp3` | Multimodal Audio | Spoken questions referring to the content of specific images. |

**Sources:**
*   `dataset/eval_omni/audio-en-01_what_do_you_usually_like_to_eat.mp3`
*   `dataset/eval_omni/audio-en-02_what_fields_does_artificial_intelligence_include.mp3`
*   `dataset/eval_omni/audio-en-03_please_tell_me_a_story_about_a_little_cat.mp3`
*   `dataset/eval_omni/audio-en-04_please_introduce_spring_in_one_sentence.mp3`
*   `dataset/eval_omni/audio-en-05_why_is_the_sky_blue.mp3`
*   `dataset/eval_omni/audio-en-06_how_can_we_maintain_a_healthy_lifestyle.mp3`
*   `dataset/eval_omni/audio-en-07_what_is_a_black_hole.mp3`
*   `dataset/eval_omni/audio-en-08_why_do_cats_like_catching_mice.mp3`
*   `dataset/eval_omni/audio-en-09_how_can_i_improve_my_study_efficiency.mp3`
*   `dataset/eval_omni/audio-en-10_how_many_kinds_of_animals_are_there_on_earth.mp3`
*   `dataset/eval_omni/audio-en-11_why_does_it_snow_in_winter.mp3`
*   `dataset/eval_omni/audio-en-12_how_do_i_make_a_good_cup_of_coffee.mp3`
*   `model_omni.py:341-415`
*   `eval_omni.py:228-260`

---

# Page: Web Demo Interfaces

# Web Demo Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/realtime_interaction.jpg](images/realtime_interaction.jpg)
- [requirements.txt](requirements.txt)
- [scripts/web_demo_omni.py](scripts/web_demo_omni.py)
- [webui/web_demo.html](webui/web_demo.html)
- [webui/web_demo.py](webui/web_demo.py)

</details>



MiniMind-O provides two distinct web-based interfaces for interacting with the multimodal model. These interfaces facilitate real-time streaming of text and audio, vision-based question answering, and voice cloning.

## 1. Gradio-Based Interface (`web_demo_omni.py`)

The Gradio interface serves as a high-featured demonstration tool, supporting "phone-mode" interaction, streaming playback, and a comprehensive voice management system.

### Implementation and Data Flow
The script initializes several global models: the `MiniMindOmni` causal LM, the `MimiModel` for audio codec operations, and a `funasr` model for Automatic Speech Recognition (ASR) [scripts/web_demo_omni.py:35-37]().

1.  **Input Processing**: Audio inputs are resampled to 16kHz and processed via `model.audio_processor` to extract Mel-spectrogram features [scripts/web_demo_omni.py:112-124](). Images are processed into pixel values via `model.vision_processor` [scripts/web_demo_omni.py:135-137]().
2.  **ASR Threading**: To provide immediate feedback, an ASR thread runs concurrently with the model's audio processing to transcribe user speech [scripts/web_demo_omni.py:128-133]().
3.  **Streaming Generation**: The `chat_stream` function calls `model.generate` with `stream=True`. It iterates over the results, yielding text chunks for the UI and accumulating audio frames [scripts/web_demo_omni.py:151-163]().
4.  **Audio Decoding**: Mimi code frames (8-layer indices) are converted to a tensor via `frames_to_mimi` and decoded by the `MimiModel` into 24kHz waveforms via `decode_mimi` [scripts/web_demo_omni.py:40-53]().

### Voice Selection and Cloning
The interface loads pre-computed speaker embeddings from `voices.pt` (builtin) and `voices_unseen.pt` [scripts/web_demo_omni.py:93-105]().
*   **Voice Conditioning**: When a voice is selected, `ref_codes` (Mimi reference frames) and `spk_emb` (CAM++ speaker embeddings) are passed to the generator to guide the Talker module's output style [scripts/web_demo_omni.py:140-143]().

**Sources**: [scripts/web_demo_omni.py:33-163](), [scripts/web_demo_omni.py:40-53]()

---

## 2. Flask + WebSocket Interface (`web_demo.py`)

The Flask-based interface provides a more robust environment using WebSockets for duplex communication and Server-Sent Events (SSE) for text streaming.

### Architecture: Real-Time Session
This implementation utilizes the `RealtimeSession` class to maintain state during long-running audio interactions [webui/web_demo.py:11]().

| Entity | Role |
| :--- | :--- |
| `M` (Global Dict) | Holds references to `model`, `tokenizer`, `mimi`, and `asr` [webui/web_demo.py:21](). |
| `MODEL_LOCK` | A `threading.Lock` ensuring thread-safe inference across concurrent requests [webui/web_demo.py:24](). |
| `sse(d)` | Formats data for Server-Sent Events text streaming [webui/web_demo.py:31](). |
| `stream_pcm` | Yields PCM bytes on Mimi frame boundaries for low-latency audio playback [webui/web_demo.py:85-98](). |

### Data Flow Diagram (WebUI)

The following diagram illustrates the interaction between the Flask backend, the WebSocket for audio, and the SSE stream for text.

**WebUI System Integration**
```mermaid
graph TD
    subgraph "Frontend_web_demo_html"
        UI["User_Interface"]
        WS_Client["WebSocket_Client"]
        SSE_Client["SSE_Receiver"]
    end

    subgraph "Backend_web_demo_py"
        Flask["Flask_app"]
        WS_Handler["sock_route_audio"]
        SSE_Handler["chat_stream_SSE"]
        Realtime["RealtimeSession_class"]
    end

    subgraph "Model_Space"
        MMO["MiniMindOmni_Model"]
        Mimi["MimiModel_Codec"]
        ASR["funasr_SenseVoice"]
    end

    UI -->|"/chat_stream"| Flask
    Flask --> SSE_Handler
    SSE_Handler -->|sse_function| SSE_Client
    
    UI -->|Audio_Stream| WS_Client
    WS_Client <-->|Bi-directional_PCM| WS_Handler
    WS_Handler --> Realtime
    Realtime --> MMO
    MMO -->|audio_frames| Mimi
    Mimi -->|pcm_bytes| WS_Handler
    
    WS_Handler -->|asr_run| ASR
```
**Sources**: [webui/web_demo.py:18-31](), [webui/web_demo.py:85-98](), [webui/web_demo.html:1-109]()

---

## 3. Voice Clone Workflow

The `web_demo.py` script implements a voice cloning workflow that extracts features from a short user recording to condition the Talker module.

### Implementation Details
1.  **Validation**: The `validate_clone_audio` function checks the recording for duration (min 1.8s), peak volume, Signal-to-Noise Ratio (SNR), and clipping [webui/web_demo.py:146-162]().
2.  **Feature Extraction**:
    *   **Mimi Codes**: The audio is resampled to 24kHz and passed through the `MimiModel` encoder to extract `ref_codes` [webui/web_demo.py:174-183]().
    *   **Speaker Embedding**: The audio is resampled to 16kHz and processed by the `campplus` model (via `M['campplus']`) to generate a `spk_emb` vector [webui/web_demo.py:175-190]().
3.  **Persistence**: Cloned voices are saved to `model/speaker/voice_clone.pt` via `clone_voice_path` and registered in the `V_manual` list [webui/web_demo.py:109-120]().

**Voice Cloning Pipeline**
```mermaid
graph LR
    User["User_Recording"] -->|base64_audio| Flask["web_demo_py"]
    Flask -->|set_frame_rate_24000| MimiEnc["MimiModel_encode"]
    Flask -->|set_frame_rate_16000| Camp["CAMplus_Model"]
    
    MimiEnc -->|ref_codes| Save["voice_clone_pt"]
    Camp -->|spk_emb| Save
    
    Save -->|register_voice| V_manual["V_manual_List"]
```
**Sources**: [webui/web_demo.py:109-120](), [webui/web_demo.py:146-190]()

## 4. Real-time Features

### VAD and Barge-in
The system supports "Barge-in" (interrupting the model while it is speaking). This is handled by the `RealtimeSession` (detailed in Section 5.2), which monitors incoming audio via a Voice Activity Detection (VAD) loop. When user speech is detected, the model's current generation is truncated.

### SSE Streaming
The `/chat_stream` route in `web_demo.py` uses the `Response` object with a generator to push JSON-encoded updates to the client via the `sse` helper [webui/web_demo.py:31]().
*   **Event Types**: The stream sends `text` chunks for the UI, `audio` metadata, and `finish` signals.

**Sources**: [webui/web_demo.py:31](), [webui/web_demo.py:100-107]()

---

# Page: Model Export and Deployment

# Model Export and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/model_minimind.py](model/model_minimind.py)
- [model/model_omni.py](model/model_omni.py)
- [model/tokenizer_config.json](model/tokenizer_config.json)
- [scripts/convert_omni.py](scripts/convert_omni.py)

</details>



MiniMind-O supports two primary weight formats: native PyTorch (`.pth`) files used during training and HuggingFace Transformers-compatible directories for broad ecosystem integration. This page outlines the mechanisms for converting between these formats and provides an overview of the real-time streaming infrastructure required for deployment.

## Weight Conversion and Interoperability

The script `scripts/convert_omni.py` serves as the central utility for format conversion. It bridges the gap between the raw `state_dict` generated by the training pipeline and the structured format expected by the `transformers` library.

### Native to Transformers Conversion
The `convert_torch2transformers` function performs several critical steps to ensure the exported model is fully functional within the HuggingFace ecosystem:
*   **Auto-Class Registration**: It calls `OmniConfig.register_for_auto_class()` and `MiniMindOmni.register_for_auto_class("AutoModelForCausalLM")` to allow the model to be loaded via `AutoModel.from_pretrained` without manual class imports [scripts/convert_omni.py:17-18]().
*   **Encoder Stripping**: To minimize the saved weight size, the frozen `audio_encoder` (SenseVoice) and `vision_encoder` (Siglip) are deleted from the model object before calling `save_pretrained`, as these are typically loaded from external paths during initialization [scripts/convert_omni.py:25-26]().
*   **Config Patching**: The script updates `config.json` to set `tie_word_embeddings` to `True` [scripts/convert_omni.py:32]().
*   **Transformers v5+ Compatibility**: For newer versions of the library, it patches `tokenizer_config.json` to include `"tokenizer_class": "PreTrainedTokenizerFast"` and ensures `rope_theta` and `rope_scaling` are correctly mapped from `lm_config` to avoid compatibility warnings [scripts/convert_omni.py:33-37]().

### Transformers to Native Conversion
For users who download weights from HuggingFace but wish to resume training or use native inference scripts, `convert_transformers2torch` provides a reverse path. It loads the model using `AutoModelForCausalLM.from_pretrained` with `trust_remote_code=True` and saves the underlying `state_dict` to a `.pth` file [scripts/convert_omni.py:41-44]().

For details, see [Weight Conversion (convert_omni.py)](#5.1).

### Weight Conversion Flow
The following diagram illustrates the transformation of a trained MiniMind-O checkpoint into a deployable HuggingFace asset.

**Weight Export Pipeline**
```mermaid
graph LR
    subgraph "Native_Space"
        PTH["sft_omni.pth_(state_dict)"]
        OCFG["OmniConfig"]
    end

    subgraph "Conversion_Logic_(convert_omni.py)"
        C2T["convert_torch2transformers"]
        REG["MiniMindOmni.register_for_auto_class"]
        STRIP["Delete_model.audio_encoder_&_model.vision_encoder"]
        PATCH["Patch_config.json_&_tokenizer_config.json"]
    end

    subgraph "HuggingFace_Space"
        HF_DIR["minimind-3o/"]
        HF_DIR --> SAFE["pytorch_model.bin"]
        HF_DIR --> JSON["config.json"]
        HF_DIR --> TOK["tokenizer_config.json"]
    end

    PTH & OCFG --> C2T
    C2T --> REG
    REG --> STRIP
    STRIP --> PATCH
    PATCH --> HF_DIR
```
Sources: [scripts/convert_omni.py:16-38](), [scripts/convert_omni.py:41-44](), [model/model_omni.py:10-30]()

---

## Streaming and Real-Time Interaction

Deployment of MiniMind-O involves more than simple text generation; it requires a sophisticated streaming architecture to handle the concurrent output of the **Thinker** (text) and **Talker** (audio).

### Dual-Path Generation
The model utilizes a streaming mechanism where text tokens and Mimi audio code frames are emitted simultaneously. The `TalkerModule` generates 8 layers of Mimi codes per step [model/model_omni.py:94-95](), which are then decoded incrementally into 24 kHz audio signals. This allows for a "voice-first" experience where the user hears the response as it is being "thought" by the LLM backbone.

### Session Management
For interactive applications, the `RealtimeSession` class (defined in `model_omni.py`) manages the state of a single conversation. It handles:
*   **VAD-based Barge-in**: Monitoring user audio input via Silero Voice Activity Detection (VAD) to allow the user to interrupt the model's speech.
*   **Duplex Communication**: Coordinating the asynchronous flow of audio data between the client and the server using SSE or WebSockets.

For details, see [Streaming and Real-Time Interaction](#5.2).

### Deployment Architecture
This diagram maps the interaction between the core model entities and the deployment interfaces.

**Inference and Deployment Entity Map**
```mermaid
graph TD
    subgraph "Core_Model_Space"
        MMO["MiniMindOmni"]
        RS["RealtimeSession"]
        TM["TalkerModule"]
    end

    subgraph "Deployment_Interfaces"
        CLI["eval_omni.py_(CLI)"]
        WEB["web_demo_omni.py_(Gradio)"]
        API["webui/web_demo.py_(Flask/WS)"]
    end

    subgraph "External_Dependencies"
        MIMI["Mimi_Codec_(24kHz)"]
        VAD["Silero_VAD_(ONNX)"]
        SV["SenseVoiceSmall"]
    end

    CLI --> MMO
    WEB --> RS
    API --> RS
    RS --> MMO
    RS --> VAD
    MMO --> TM
    MMO --> SV
    TM --> MIMI
```
Sources: [model/model_omni.py:105-121](), [scripts/convert_omni.py:11](), [model/tokenizer_config.json:119-141]()

---

## Deployment Summary

| Feature | Native (.pth) | Transformers (HF) |
| :--- | :--- | :--- |
| **Primary Use** | Training, CLI Evaluation | Web Demos, Ecosystem Integration |
| **Loading Method** | `torch.load()` [scripts/convert_omni.py:20]() | `AutoModel.from_pretrained()` [scripts/convert_omni.py:42]() |
| **Config File** | `OmniConfig` (Python) [model/model_omni.py:10]() | `config.json` (JSON) [scripts/convert_omni.py:30]() |
| **Tokenizer Config** | `tokenizer_config.json` | Patched `tokenizer_config.json` [scripts/convert_omni.py:34]() |

Sources: [scripts/convert_omni.py:16-51](), [model/tokenizer_config.json:1-35]()

---

# Page: Weight Conversion (convert_omni.py)

# Weight Conversion (convert_omni.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/tokenizer_config.json](model/tokenizer_config.json)
- [scripts/convert_omni.py](scripts/convert_omni.py)

</details>



The `scripts/convert_omni.py` script serves as the bridge between the native PyTorch training environment and the HuggingFace Transformers ecosystem. It facilitates the bidirectional conversion of model weights, ensuring that models trained using the MiniMind-O pipeline can be shared on the HuggingFace Hub and loaded using standard `AutoModel` classes.

## Purpose and Scope

MiniMind-O utilizes a custom architecture defined in `model/model_omni.py`. To make this architecture compatible with the HuggingFace `transformers` library, the conversion script handles:
*   **AutoClass Registration**: Registering custom config and model classes so `AutoModel.from_pretrained` can instantiate them [scripts/convert_omni.py:17-18]().
*   **State Dict Management**: Loading raw `.pth` weights and preparing them for HuggingFace's `save_pretrained` format [scripts/convert_omni.py:20-27]().
*   **Resource Optimization**: Removing heavy external encoders (SenseVoice and SigLIP) from the saved state dict to keep the repository lightweight, as these are typically loaded from their own hubs during inference [scripts/convert_omni.py:25-26]().
*   **Config Patching**: Adjusting `config.json` and `tokenizer_config.json` for compatibility with specific Transformers versions (v5+) [scripts/convert_omni.py:30-37]().

---

## Technical Implementation

### HuggingFace AutoClass Registration
The script uses the `register_for_auto_class()` method to inject the custom MiniMind-O logic into the Transformers registry. This allows the `MiniMindOmni` class to be identified as a valid `AutoModelForCausalLM` [scripts/convert_omni.py:18]().

### Conversion Logic Flow: Torch to Transformers
The primary function `convert_torch2transformers` performs a sequence of operations to transform a raw checkpoint into a distributable HuggingFace model.

#### Data Flow: Torch to Transformers
The following diagram illustrates the transformation of the model object and its configuration during the conversion process.

**Diagram: Weight and Config Transformation Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Raw PyTorch Weights (.pth)"]
        B["Local Model Config"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        C["OmniConfig.register_for_auto_class()"]
        D["MiniMindOmni.register_for_auto_class('AutoModelForCausalLM')"]
        E["MiniMindOmniInstance"]
        F["model.load_state_dict(state_dict)"]
        G["del model.audio_encoder"]
        H["del model.vision_encoder"]
        I["model.save_pretrained()"]
        J["config.json Patching"]
    end

    A --> F
    B --> E
    C --> E
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
```
**Sources:** [scripts/convert_omni.py:16-38](), [model/model_omni.py:11-12]()

### Key Functions and Classes

| Entity | Role | File Reference |
| :--- | :--- | :--- |
| `OmniConfig` | Defines the model hyperparameters (hidden size, layers, MoE status). | [model/model_omni.py:11-12]() |
| `MiniMindOmni` | The core multimodal model class. | [model/model_omni.py:11-12]() |
| `convert_torch2transformers` | Main conversion routine for exporting trained weights. | [scripts/convert_omni.py:16-39]() |
| `convert_transformers2torch` | Reverse routine for importing HF weights back to native PyTorch. | [scripts/convert_omni.py:41-44]() |

---

## Config Patching and Compatibility

The script performs critical modifications to the generated `config.json` to ensure the model behaves correctly in different environments:

1.  **Tie Word Embeddings**: Sets `tie_word_embeddings: True` to ensure the input embeddings and output head share weights, which is standard for the MiniMind architecture [scripts/convert_omni.py:32]().
2.  **Transformers v5+ Compatibility**: If the library version is 5.0.0 or higher, it adjusts RoPE (Rotary Positional Embedding) parameters:
    *   Directly sets `rope_theta` from the `lm_config` [scripts/convert_omni.py:36]().
    *   Clears `rope_scaling` and removes the legacy `rope_parameters` key [scripts/convert_omni.py:36]().
3.  **Tokenizer Fixes**: Updates `tokenizer_config.json` to force the `tokenizer_class` to `PreTrainedTokenizerFast`, ensuring efficient tokenization during inference [scripts/convert_omni.py:35]().

### Reverse Path: Transformers to Torch
The `convert_transformers2torch` function allows developers to take a model downloaded from HuggingFace and convert it back into a standard PyTorch state dict [scripts/convert_omni.py:41-44](). This is useful for resuming training using the native `train_sft_omni.py` script.

**Diagram: Code Entity Interaction for Reverse Conversion**
```mermaid
graph LR
    subgraph "HuggingFaceEnvironment"
        HF_Model["AutoModelForCausalLM"]
        HF_Path["transformers_path"]
    end

    subgraph "MiniMind-OLogic"
        Load["from_pretrained(trust_remote_code=True)"]
        SD["model.state_dict()"]
        Save["torch.save()"]
    end

    HF_Path --> Load
    Load --> HF_Model
    HF_Model --> SD
    SD --> Save
    Save --> Out[".pth file"]
```
**Sources:** [scripts/convert_omni.py:41-44]()

## Summary of Operations
The script executes the following sequence in its `__main__` block:
1.  Initializes an `OmniConfig` (default: 768 hidden size, 8 layers) [scripts/convert_omni.py:48]().
2.  Determines the input `.pth` path based on whether MoE (Mixture of Experts) is enabled [scripts/convert_omni.py:49]().
3.  Executes the conversion to the `../minimind-3o` directory [scripts/convert_omni.py:50-51]().

**Sources:**
*   `scripts/convert_omni.py`: [16-51]()
*   `model/model_omni.py`: [11-12]()

---

# Page: Streaming and Real-Time Interaction

# Streaming and Real-Time Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/realtime_interaction.jpg](images/realtime_interaction.jpg)
- [model/model_minimind.py](model/model_minimind.py)
- [model/model_omni.py](model/model_omni.py)
- [model/vad/silero_vad.onnx](model/vad/silero_vad.onnx)
- [requirements.txt](requirements.txt)
- [webui/web_demo.html](webui/web_demo.html)
- [webui/web_demo.py](webui/web_demo.py)

</details>



MiniMind-O implements a low-latency, duplex streaming mechanism where the **Thinker** (LLM backbone) and **Talker** (Audio head) operate concurrently. This allows the model to emit text tokens and Mimi audio code frames in parallel, enabling real-time voice interaction with minimal perceived delay.

## Streaming Generation Mechanism

The core of MiniMind-O's real-time capability is the interleaved generation of text and audio. Unlike traditional cascaded TTS systems, the Talker module branches off from an intermediate "bridge layer" of the Thinker, allowing audio generation to begin before the full text response is finalized [model/model_omni.py:29-30]().

### Interleaved Emission
The generation process follows a specific delay schedule to ensure acoustic coherence:
1.  **Thinker Path**: Generates standard text tokens (Natural Language Space).
2.  **Talker Path**: Uses the hidden states from the bridge layer to predict 8 layers of Mimi code frames (Code Entity Space) [model/model_omni.py:57-65]().
3.  **Concurrency**: The `generate` function in `MiniMindOmni` supports a `stream=True` mode, yielding text chunks and audio frames simultaneously.

### Incremental Mimi Decoding
Audio is not decoded in one block. Instead, predicted Mimi codes are accumulated and decoded incrementally into 24 kHz audio signals [webui/web_demo.py:69-76]().

| Component | Function | Implementation Detail |
| :--- | :--- | :--- |
| **TalkerHead** | Predicts 8-layer hierarchical codes | `nn.ModuleList` of adapters [model/model_omni.py:57-65]() |
| **Mimi Decoder** | Converts codes to 24kHz waveform | `M['mimi'].decode(mc)` [webui/web_demo.py:74-75]() |
| **Chunking** | Buffers frames for stable playback | `audio_chunk_frames` parameter [webui/web_demo.py:88-92]() |

**Sources:** [model/model_omni.py:29-102](), [webui/web_demo.py:69-98]()

---

## Real-Time Session Management

The `RealtimeSession` class (and its integration in the WebUI) manages the state of a live interaction, including history, multimodal inputs, and the generation loop [model/model_omni.py:11]().

### Data Flow: Input to Audio Output
The following diagram illustrates how multimodal inputs (SenseVoice features, SigLIP features) are processed through the `MiniMindOmni` architecture to produce streaming audio.

**System Data Flow (Multimodal to Code Space)**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["User_Text/Audio_Prompt"] --> B["tokenizer.apply_chat_template"]
        B --> C["MiniMindModel_Thinker"]
    end

    subgraph "Feature_Space"
        D["SenseVoiceSmall_Audio"] --> E["MMAudioProjector"]
        F["SigLIP-2_Vision"] --> G["MMVisionProjector"]
        E --> C
        G --> C
    end

    subgraph "Code_Entity_Space"
        C -- "bridge_layer_hidden_states" --> H["TalkerModule"]
        H --> I["TalkerHead_8_layer_prediction"]
        I --> J["Mimi_Code_Frames_2048/layer"]
    end

    subgraph "Playback"
        J --> K["_mimi_decode"]
        K --> L["24kHz_PCM_Audio_Stream"]
    end
```
**Sources:** [model/model_omni.py:105-121](), [webui/web_demo.py:50-76]()

---

## VAD-Based Barge-In and Duplex Patterns

Real-time interaction requires the ability for the user to interrupt the model (barge-in). This is handled via a Voice Activity Detection (VAD) loop using the Silero VAD ONNX model [model/vad/silero_vad.onnx:1-10]().

### VAD and Session Control
In the web demo, the VAD monitors the incoming audio stream from the user's microphone.
- **Barge-in Detection**: If the VAD detects speech while the model is still streaming audio, the current generation is truncated.
- **State Reset**: The model clears pending audio buffers and prepares for the new user input immediately.

### WebUI Communication Loop
The WebUI uses WebSockets (via `flask_sock`) to maintain a duplex connection [webui/web_demo.py:6-20]().

**Duplex Interaction Sequence**
```mermaid
sequenceDiagram
    participant U["User_Browser_web_demo.html"]
    participant V["VAD_Loop_silero_vad.onnx"]
    participant M["MiniMindOmni_Model"]
    participant S["Streaming_Audio_Buffer"]

    U->>V: "Send Audio Chunk (WebSocket)"
    V->>V: "Speech Detected?"
    alt "Speech Detected"
        V->>M: "Interrupt Current Generation"
        M->>S: "Clear Buffer"
        V->>M: "Process New Input"
    else "Silence"
        M->>S: "Append Predicted Mimi Frames"
        S->>U: "Stream PCM Bytes (SSE/WebSocket)"
    end
```

### Delay and Overlap Schedule
To prevent audio artifacts during streaming, the `stream_pcm` function implements an overlap-and-add strategy:
- **`audio_chunk_frames`**: The number of frames required before a chunk is sent to the decoder [webui/web_demo.py:88-89]().
- **`audio_overlap`**: Small overlap between chunks to ensure smooth transitions in the Mimi decoder [webui/web_demo.py:90-91]().

**Sources:** [webui/web_demo.py:85-98](), [model/vad/silero_vad.onnx:1-10]()

---

## Technical Classes and Functions

### RealtimeSession and Streaming Logic
- **`TalkerModule`**: Contains the `TalkerHead` and `TalkerEmbedding` that map LLM hidden states to audio code space [model/model_omni.py:88-102]().
- **`_mimi_decode`**: A utility function in the WebUI that takes a list of code frames, converts them to a tensor, and invokes the Mimi decoder [webui/web_demo.py:69-76]().
- **`stream_pcm`**: Generator that yields PCM bytes as the model produces enough frames to satisfy the `cf` (chunk frames) threshold [webui/web_demo.py:85-98]().
- **`pcm_bytes`**: Converts decoded Mimi audio into 16-bit PCM bytes for browser playback [webui/web_demo.py:78-83]().

### Audio Processing Parameters
| Parameter | Value | Source |
| :--- | :--- | :--- |
| **Sampling Rate** | 24,000 Hz | [webui/web_demo.py:174]() |
| **Mimi Code Layers** | 8 | [model/model_omni.py:60]() |
| **Audio Vocab Size** | 2112 (2048 codes + special) | [model/model_omni.py:19]() |
| **SAMPLES_PER_FRAME**| 1920 | [webui/web_demo.py:25]() |
| **REF_FRAMES** | 300 | [webui/web_demo.py:26]() |

**Sources:** [model/model_omni.py:10-30](), [webui/web_demo.py:25-28](), [webui/web_demo.py:69-98]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [dataset/omni_dataset.py](dataset/omni_dataset.py)
- [model/model_minimind.py](model/model_minimind.py)
- [model/model_omni.py](model/model_omni.py)
- [requirements.txt](requirements.txt)
- [trainer/train_sft_omni.py](trainer/train_sft_omni.py)
- [trainer/trainer_utils.py](trainer/trainer_utils.py)
- [webui/web_demo.html](webui/web_demo.html)
- [webui/web_demo.py](webui/web_demo.py)

</details>



This page provides definitions for the technical terms, abbreviations, and domain-specific concepts used throughout the MiniMind-O codebase. It serves as a reference for onboarding engineers to understand the relationship between the multimodal architecture and its implementation.

## Domain Concepts

### 1. Thinker-Talker Architecture
The core design pattern of MiniMind-O, splitting the model into two functional paths that share a common hidden space.
*   **Thinker**: The primary transformer backbone (based on MiniMind) responsible for processing text, image, and audio inputs and generating text responses. It is implemented in `MiniMindModel` [model/model_minimind.py:165-197]() and aliased within `MiniMindOmni` [model/model_omni.py:110-111]().
*   **Talker**: A secondary module that branches off from a middle layer of the Thinker to generate audio tokens (Mimi codes). It is implemented as `TalkerModule` [model/model_omni.py:88-103]().

### 2. Bridge Layer
The specific layer index in the Thinker's transformer stack where the hidden states are extracted and passed into the Talker module. This allows the Talker to "listen" to the Thinker's internal representations.
*   **Implementation**: Defined in `OmniConfig` as `bridge_layer`, defaulting to the middle of the Thinker stack [model/model_omni.py:29-29]().
*   **Data Flow**: In `MiniMindOmni.forward`, the hidden states are extracted after the specified layer and processed by the Talker's projection layer `embed_proj` [model/model_omni.py:228-232]().

### 3. Mimi Codebook
A hierarchical neural audio codec used to discretize audio into 8 layers of tokens. MiniMind-O predicts these tokens to generate speech.
*   **Layers**: 8 layers of codebooks used for MTP [model/model_omni.py:60-60]().
*   **Sampling Rate**: 24 kHz audio compressed to 12.5 Hz token frequency [README.md:93-93]().
*   **Special Tokens**: Includes `<|audio_pad|>` (2049), `<|audio_stop|>` (2050), and `<|audio_spk|>` (2051) [model/model_omni.py:20-22]().

### 4. MTP (Multi-Token Prediction)
A technique where the Talker predicts multiple Mimi codebook layers simultaneously for a single time step, rather than predicting them sequentially.
*   **Implementation**: Handled by `TalkerHead`, which uses a shared `base` linear layer and 8 separate `adapters` (one for each Mimi layer) [model/model_omni.py:57-66]().

---

## Architectural Mapping

The following diagram bridges the conceptual "Omni" space to the specific classes and files in the repository.

**Diagram: Conceptual to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural-Language-Multimodal-Space"
        InputAudio["Audio Input (SenseVoice)"]
        InputVision["Image Input (SigLIP2)"]
        OutputText["Text Generation"]
        OutputAudio["Speech Generation (Mimi)"]
    end

    subgraph "Code-Entity-Space (model_omni.py / model_minimind.py)"
        AudioEnc["SenseVoiceAudioProcessor"]
        VisionEnc["SiglipVisionModel"]
        
        ProjA["MMAudioProjector"]
        ProjV["MMVisionProjector"]
        
        Backbone["MiniMindModel (Thinker)"]
        Talker["TalkerModule (Talker)"]
        
        HeadT["lm_head (Linear)"]
        HeadA["TalkerHead (MTP)"]
    end

    InputAudio --> AudioEnc
    InputVision --> VisionEnc
    
    AudioEnc --> ProjA
    VisionEnc --> ProjV
    
    ProjA --> Backbone
    ProjV --> Backbone
    
    Backbone -- "bridge_layer" --> Talker
    Backbone --> HeadT
    Talker --> HeadA
    
    HeadT --> OutputText
    HeadA --> OutputAudio
```
**Sources:** [model/model_omni.py:31-122](), [model/model_minimind.py:165-226](), [README.md:54-64]()

---

## Terminology Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **SFT** | Supervised Fine-Tuning. The primary training method used in the pipeline. | [trainer/train_sft_omni.py:141-141]() |
| **VAD** | Voice Activity Detection. Used in the WebUI and inference to detect speech boundaries via Silero VAD. | [model/model_omni.py:311-311]() |
| **Barge-in** | The ability for a user to interrupt the model's audio output with new speech. | [README.md:33-33](), [model/model_omni.py:341-344]() |
| **MoE** | Mixture of Experts. A sparse architecture variant supported by the backbone. | [model/model_minimind.py:140-163]() |
| **GQA** | Grouped Query Attention. Used in the transformer blocks for efficiency. | [model/model_minimind.py:91-125]() |
| **YaRN** | Yet another RoPE extensioN. A scaling method for Rotary Positional Embeddings. | [model/model_minimind.py:64-73]() |
| **Speaker Embedding** | A vector (dim 192) representing a specific voice's characteristics for zero-shot cloning. | [model/model_omni.py:23-23]() |
| **RealtimeSession** | A class managing the state of a duplex conversation, including VAD and streaming. | [model/model_omni.py:304-304]() |

---

## Data Flow: Training vs. Inference

The training process involves a complex collation of text, audio, and vision tokens into a single batch, while inference focuses on streaming generation.

**Diagram: Training Data Flow (omni_collate_fn)**
```mermaid
graph LR
    subgraph "Dataset-omni_dataset.py"
        Raw["Parquet Row"]
        LoadA["load_audio_inputs"]
        LoadI["load_image_inputs"]
    end

    subgraph "Collation-train_sft_omni.py"
        Collate["omni_collate_fn"]
        PadA["Pad Audio Features"]
        Stack["Stack Tensors"]
    end

    subgraph "Loss-Calculation"
        TLoss["Text CrossEntropy"]
        ALoss["Audio CrossEntropy (MTP)"]
        Aux["MoE Aux Loss"]
    end

    Raw --> LoadA
    Raw --> LoadI
    LoadA --> Collate
    LoadI --> Collate
    Collate --> PadA
    PadA --> Stack
    Stack -- "MiniMindOmni.forward()" --> TLoss
    Stack -- "MiniMindOmni.forward()" --> ALoss
    Stack -- "MiniMindOmni.forward()" --> Aux
```
**Sources:** [dataset/omni_dataset.py:44-75](), [trainer/train_sft_omni.py:25-49](), [trainer/train_sft_omni.py:73-96]()

### Key Implementation Details
*   **Audio Loss Weighting**: The `audio_stop_token` (2050) is given a 10x weight (1 + 9) during training to ensure the model learns when to finish speaking [trainer/train_sft_omni.py:89-90]().
*   **Scheduled Sampling**: Used during training to bridge the gap between teacher forcing and auto-regressive generation, where the model sometimes uses its own predicted audio tokens [dataset/omni_dataset.py:68-68]().
*   **Dual-Path Loss**: The total loss is a summation of `text_loss`, `audio_loss`, and `res.aux_loss` (for MoE) [trainer/train_sft_omni.py:96-96]().
*   **Talker Warm-start**: During initialization, the Talker's transformer layers can be initialized by copying weights from the final layers of the Thinker [trainer/trainer_utils.py:86-90]().
*   **Audio Augmentation**: The dataset applies various perturbations (speed, noise, volume, time masking, low-pass filter, reverb) to the input audio to improve robustness [dataset/omni_dataset.py:89-121]().

**Sources:** [dataset/omni_dataset.py:1-158](), [model/model_minimind.py:10-46](), [model/model_omni.py:10-122](), [trainer/train_sft_omni.py:25-139](), [trainer/trainer_utils.py:66-105](), [README.md:1-100]()