# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)

</details>



## Purpose and Scope

The SOP Monitoring Blueprint is a comprehensive framework for end-to-end Standard Operating Procedure (SOP) compliance monitoring utilizing Vision-Language Models (VLMs) and temporal action detection. The system detects procedural actions in video streams, evaluates action timelines against expected SOP rules, and flags deviations or missing steps in real time. 

This wiki page provides a high-level parent overview of the repository structure, system pipeline, and licensing. For detailed technical specifications, refer to the child pages:
- End-to-End Workflow and Architecture ([End-to-End Workflow and Architecture](#1.1))
- Getting Started ([Getting Started](#1.2))
- Licensing, Contribution Policy and Third-Party Notices ([Licensing, Contribution Policy and Third-Party Notices](#1.3))

Sources: [README.md:1-29]()

---

## Core System Architecture

The architecture bridges natural language SOP requirements with high-performance real-time execution via modular services and agentic code generation workflows.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Annotate["VideoAnnotation"]
        NL_FineTune["ModelFineTuning"]
        NL_Inference["RealtimeMonitoring"]
    end

    subgraph "CodeEntitySpace"
        CE_Train["microservices/sop-training-bp/"]
        CE_Inference["microservices/sop-inference-bp/"]
        CE_Agentic["agentic/"]
        CE_API["api_server.py"]
        CE_Pipeline["ds_3d_action_pipeline.py"]
    end

    NL_Annotate --> CE_Train
    NL_FineTune --> CE_Train
    NL_Inference --> CE_Inference
    CE_Agentic --> CE_Train
    CE_Agentic --> CE_Inference
    CE_Inference --> CE_API
    CE_API --> CE_Pipeline
```

Sources: [README.md:16-30](), [README.md:46-56]()

---

## Repository Layout

The repository is organized into two primary top-level functional directories containing backend microservices and AI coding assistant skills:

```mermaid
graph TD
    Root["NVIDIA/sop-monitoring-blueprints"] --> Agentic["agentic/"]
    Root --> Microservices["microservices/"]

    Agentic --> DS_SOP["ds-sop-skills/"]
    Agentic --> FT_Agent["sop-agentic-ft/"]
    Agentic --> VSS_Agent["vss-sop-skills/"]

    Microservices --> Training["sop-training-bp/"]
    Microservices --> Inference["sop-inference-bp/"]
```

- `agentic/`: Contains AI assistant skills and plugins for generating, debugging, evaluating, and benchmarking the microservices (`ds-sop-skills`, `sop-agentic-ft`, `vss-sop-skills`).
- `microservices/sop-training-bp/`: Microservices for video annotation, data/QA augmentation, VLM fine-tuning (Cosmos-Reason), DDM temporal action detection training, and evaluation.
- `microservices/sop-inference-bp/`: Real-time DeepStream inference microservice featuring a FastAPI server (`api_server.py`), DeepStream action pipeline (`ds_3d_action_pipeline.py`), VLM inference clients, and SOP compliance rule checkers.

Sources: [README.md:16-30]()

---

## End-to-End Pipeline Summary

The SOP monitoring pipeline spans from raw video collection to real-time inference deployment:
1. **Annotation**: Marking action start and end timestamps in video recordings.
2. **Data Augmentation**: Generating Question-Answering pairs (GQA/BCQ/MCQ) from annotations using NIM LLM components.
3. **Model Fine-Tuning**: Fine-tuning Vision-Language Models (Cosmos-Reason) and Temporal Segment Models (DDM-Net).
4. **Inference Deployment**: Exporting trained models and deploying them within a DeepStream and Triton CAPI runtime via the inference microservice.

For a detailed lifecycle walkthrough and artifact descriptions, see [End-to-End Workflow and Architecture](#1.1).

Sources: [README.md:46-56]()

---

## Getting Started Summary

Setting up the SOP monitoring blueprints requires a compatible NVIDIA GPU, DeepStream SDK, Docker, and Git LFS for asset management. Depending on your objective, you can initialize either the training pipeline or the real-time inference microservice using Docker compose or agentic code generation prompts.

For setup prerequisites, environment configurations, and execution entry points, see [Getting Started](#1.2).

Sources: [README.md:58-119]()

---

## Licensing and Third-Party Notices

The repository is dual-licensed under the Creative Commons Attribution 4.0 International license (CC-BY-4.0) for documentation and skills, and the Apache License 2.0 (Apache-2.0) for source code. It incorporates third-party components such as DDM-Net and the TAO PyTorch Backbone.

For complete license text, attribution details, and contribution policies, see [Licensing, Contribution Policy and Third-Party Notices](#1.3).

Sources: [LICENSE:1-2](), [THIRD_PARTY_NOTICES.md:1-60]()

---

# Page: End-to-End Workflow and Architecture

# End-to-End Workflow and Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agentic/ds-sop-skills/README.md](agentic/ds-sop-skills/README.md)
- [agentic/ds-sop-skills/assets/DeepStream-SOP-Inference-Agentic-Workflow.png](agentic/ds-sop-skills/assets/DeepStream-SOP-Inference-Agentic-Workflow.png)
- [agentic/ds-sop-skills/deepstream-sop/references/sop_architecture.svg](agentic/ds-sop-skills/deepstream-sop/references/sop_architecture.svg)

</details>



## Purpose and Scope

This document details the end-to-end lifecycle and architectural blueprint for the Standard Operating Procedure (SOP) monitoring system [README.md:1-18](). It outlines the complete operational path from raw video annotation [README.md:46-50](), synthetic QA pair generation [README.md:51-51](), Vision-Language Model (VLM) and Deep Dynamic Model (DDM) fine-tuning [README.md:52-53](), model checkpoint export [README.md:58-71](), real-time DeepStream inference deployment [README.md:23-23](), up to Video Surveillance System (VSS) integration [README.md:29-29](). 

---

## 1. Full Lifecycle Pipeline and Data Artifacts

The SOP monitoring framework bridges model development (training) with low-latency production execution (inference) through structured data and model artifacts [README.md:16-43](). 

```mermaid
graph TD
    Title["Figure 1: End-to-End Lifecycle and Code Entities"]
    subgraph NL["Natural Language Space"]
        S1["Video Annotation"]
        S2["QA Generation"]
        S3["VLM Fine-Tuning"]
        S4["DDM Fine-Tuning"]
        S5["DeepStream Inference"]
        S6["VSS Integration"]
    end
    subgraph Code["Code Entity Space"]
        C1["video-annotator-ms"]
        C2["data-generation-pipeline"]
        C3["cr-training-ms"]
        C4["ddm-training-ms"]
        C5["sop-inference-bp/api_server.py"]
        C6["vss-sop-skills"]
    end
    S1 --> C1
    S2 --> C2
    S3 --> C3
    S4 --> C4
    S5 --> C5
    S6 --> C6
```

**Lifecycle Stages:**
1. **Annotation (`video-annotator-ms`)**: Users mark action start and end timestamps on raw reference videos [README.md:46-50]().
2. **Data & QA Augmentation (`data-generation-pipeline`)**: Generates structured question-answer pairs (GQA, BCQA, MCQA, DMCQA, DSQA, ENQA, WMCQ) utilizing NVIDIA NIM LLMs [README.md:51-51]().
3. **VLM Fine-Tuning (`cr-training-ms`)**: Fine-tunes the Cosmos-Reason VLM backbone using extracted Hugging Face safetensor checkpoints [README.md:52-52](), [README.md:58-71]().
4. **DDM Temporal Segmentation Training (`ddm-training-ms`)**: Trains generic event boundary detection models to segment actions temporally [README.md:53-53]().
5. **Inference Deployment (`sop-inference-bp`)**: Deploys fine-tuned weights (`DDM_MODEL_PATH`, `VLLM_MODEL_PATH`) into a real-time DeepStream pipeline controlled via FastAPI [README.md:23-23](), [README.md:76-87]().
6. **VSS Integration (`vss-sop-skills`)**: Integrates the inference microservice into external video surveillance frameworks [README.md:29-29]().

Sources: `README.md:16-72`

---

## 2. Training Blueprint Architecture

The training service (`sop-training-bp`) is structured around modular microservices designed to process raw video feeds into high-performance production checkpoints [README.md:22-22](). 

- **Video Annotation Service (`video-annotator-ms`)**: Handles database initialization, action labeling, and dataset curation [README.md:22-22]().
- **Data Augmentation Pipeline (`data-generation-pipeline`)**: Automatically synthesizes multi-modal QA benchmarks via LLMs [README.md:22-22]().
- **VLM Fine-Tuning Service (`cr-training-ms`)**: Optimizes the Cosmos-Reason VLM architecture (`Cosmos3-Nano`) [README.md:58-71]().
- **DDM Training Service (`ddm-training-ms`)**: Trains temporal event boundary detection modules using vendored DDM-Net backbones [README.md:22-22]().

Sources: `README.md:22-72`

---

## 3. Inference Blueprint Architecture and Request Flow

The inference microservice (`sop-inference-bp`) operates as a GPU-accelerated pipeline managing real-time video streams, action segmentation, VLM classification, and compliance checks [agentic/ds-sop-skills/README.md:3-11]().

```mermaid
graph TD
    Title["Figure 2: Inference Pipeline Architecture and Code Mapping"]
    subgraph NLP["Natural Language Space"]
        N1["API Request"]
        N2["Process Manager"]
        N3["Video Processor"]
        N4["DeepStream GEBD"]
        N5["VLM Analysis"]
        N6["SOP Compliance"]
    end
    subgraph CE["Code Entity Space"]
        E1["api_server.py"]
        E2["SOPProcessManager"]
        E3["SOPVideoProcessor"]
        E4["ds_3d_action_pipeline.py"]
        E5["vllm_inference.py"]
        E6["sop_step_checker.py"]
    end
    N1 --> E1
    N2 --> E2
    N3 --> E3
    N4 --> E4
    N5 --> E5
    N6 --> E6
```

**Request Execution Flow:**
1. **API Server (`api_server.py`)**: Exposes an OpenAI-compatible `/v1/chat/completions` endpoint supporting Server-Sent Events (SSE) streaming [agentic/ds-sop-skills/README.md:11-15]().
2. **Process Management (`SOPProcessManager`)**: Initializes global model caches and assigns execution threads across processing pools [agentic/ds-sop-skills/README.md:11-11](), [agentic/ds-sop-skills/deepstream-sop/references/sop_architecture.svg:63-71]().
3. **Video Processing (`SOPVideoProcessor`)**: Executes the 4-stage per-request processing workflow [agentic/ds-sop-skills/README.md:11-11]():
   - **Stage 1 (DeepStream GEBD Pipeline)**: Uses `ds_3d_action_pipeline.py` alongside Triton CAPI and DDM models for boundary detection [README.md:18-18](), [agentic/ds-sop-skills/README.md:11-11]().
   - **Stage 2 (Clip Post-Process)**: Segments action clips based on detected temporal boundaries [agentic/ds-sop-skills/README.md:11-11]().
   - **Stage 3 (VLM Inference)**: Invokes `vllm_inference.py` using Cosmos Reason models (`VLLM_MODEL_PATH`) for classification [agentic/ds-sop-skills/README.md:11-19]().
   - **Stage 4 (SOP Compliance)**: Validates action sequences against `actions.json` rules using `sop_step_checker.py` and `missing_number_detector.py` [agentic/ds-sop-skills/README.md:19-21](), [agentic/ds-sop-skills/README.md:133-138]().

Sources: `agentic/ds-sop-skills/README.md:3-25`, `agentic/ds-sop-skills/deepstream-sop/references/sop_architecture.svg:54-103`

---

## 4. Artifact Hand-off and Deployment Configuration

Model checkpoints produced during training are transferred to the inference service via mounted environment paths [README.md:38-43](), [agentic/ds-sop-skills/README.md:76-84](). 

- **Model Root Directory (`MODEL_ROOT_DIR`)**: Base host directory containing model assets [agentic/ds-sop-skills/README.md:78-78]().
- **DDM Model Weights (`DDM_MODEL_PATH`)**: Path to the temporal segmentation checkpoint file (`.pth.tar`) [agentic/ds-sop-skills/README.md:77-77]().
- **VLM Model Path (`VLLM_MODEL_PATH`)**: Path to the fine-tuned Cosmos-Reason safetensors repository [README.md:58-71](), [agentic/ds-sop-skills/README.md:76-76]().
- **Action Config (`ACTION_CONFIG_PATH`)**: Defines valid workflow steps and skippable/unordered action groups [agentic/ds-sop-skills/README.md:79-79](), [agentic/ds-sop-skills/README.md:133-138]().
- **VLM Prompts (`VLM_PROMPT_PATH`)**: Configures instruction templates for the VLM backend [agentic/ds-sop-skills/README.md:80-80]().

Sources: `README.md:58-71`, `agentic/ds-sop-skills/README.md:76-87`

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



The purpose of this page is to provide technical prerequisites, repository setup procedures, Git LFS management rules, secrets handling guidelines, and architectural entry points for navigating the SOP Monitoring Blueprint repository (`https://github.com/NVIDIA/sop-monitoring-blueprints`). This guide serves as the foundational bootstrap for developers selecting between training microservices, inference microservices, and agentic skill workflows.

Sources: [`README.md:1-119]()`, `[.gitattributes:1-2]()`, `[.gitignore:1-13]()`

---

## 1. System Prerequisites and Hardware Requirements

Before initializing the repository, ensure your environment meets the minimum hardware and software constraints required for Vision-Language Model (VLM) fine-tuning, TensorRT compilation, and DeepStream real-time video pipelines:

* **Hardware:** An NVIDIA GPU with compute capability 8.0 or higher (Ampere, Ada Lovelace, or Hopper architectures such as A100, H100, RTX 3090/4090) with high VRAM (24GB+ recommended).
* **Driver & Container Runtime:** NVIDIA Driver supporting CUDA 12.x, Docker Engine, and the NVIDIA Container Toolkit (`nvidia-container-runtime`) to pass GPUs through to containers.
* **SDKs & Frameworks:** DeepStream SDK (compatible with the inference microservice container runtime), PyTorch, and TensorRT.
* **Optional Hardware:** Basler GigE industrial cameras (tested on model `a2A2048-37gcPRO`) utilizing the Basler Pylon SDK for real-time RTSP/GigE stream ingestion.

Sources: [`README.md:1-119]()`

---

## 2. Repository Setup and Git LFS Assets

The repository utilizes Git Large File Storage (LFS) to track binary documentation assets, including architecture diagrams and pre-rendered figures (`.png` and `.pdf`) `[.gitattributes:1-3]`.

To set up your local workspace, clone the repository and ensure Git LFS is installed and initialized:

```bash
git lfs install
git clone https://github.com/NVIDIA/sop-monitoring-blueprints.git
cd sop-monitoring-blueprints
```

Binary assets such as pipeline schematics (`assets/SOP-FT-Inference-Agentic-Workflow.png`) are automatically fetched by Git LFS.

Sources: [`README.md:46-56](), [.gitattributes:1-2]()`

---

## 3. Secrets Handling and Local Directories

The codebase enforces strict separation of configuration secrets, credentials, and binary dependencies from version-controlled tracks `[.gitignore:1-13]`. 

### Ignored Directories and Files
* **Secret Stores:** `.secret/` and `agentic/vss-sop-skills/.secret` are excluded from tracking to prevent accidental credential leakage `[.gitignore:1-2]`.
* **Commercial Binaries:** The directory `microservices/sop-inference-bp/binaries/` is reserved for license-gated SDK distributions (such as the Basler Pylon SDK binaries required for camera bind-mounts during Docker builds). The `.gitkeep` file ensures the directory structure is preserved without committing proprietary SDK tarballs `[.gitignore:10-13]`.

```mermaid
graph TD
    A["Workspace Root"] --> B[".secret/"]
    A --> C["agentic/vss-sop-skills/.secret"]
    A --> D["microservices/sop-inference-bp/binaries/"]
    D --> E["basler_pylon_sdk.tar.gz (Ignored)"]
    D --> F[".gitkeep (Tracked)"]

    style A fill:#none
    style B fill:#none
    style C fill:#none
    style D fill:#none
    style E fill:#none
    style F fill:#none
```
*Figure 1: Secrets and proprietary binary exclusion layout.*

Sources: [`[.gitignore:1-13]()`

---

## 4. VLM Backbone Preparation (Cosmos3-Nano)

To run training or fine-tuning workflows utilizing the Cosmos-Reason VLM backbone, you must extract the language and vision towers from the base checkpoint into Hugging Face `safetensors` format.

```mermaid
graph TD
    A["nvidia/Cosmos3-Nano Checkpoint"] --> B["cosmos_framework.scripts.convert_model_to_vlm_safetensors.py"]
    B --> C["examples/checkpoints/Cosmos3-Nano-VLM"]
    C --> D["microservices/sop-training-bp/README.md"]

    style A fill:#none
    style B fill:#none
    style C fill:#none
    style D fill:#none
```
*Figure 2: Cosmos3-Nano VLM checkpoint conversion pipeline.*

Execute the extraction utility from the Cosmos framework environment:

```bash
python -m cosmos_framework.scripts.convert_model_to_vlm_safetensors \
    --checkpoint-path Cosmos3-Nano \
    -o examples/checkpoints/Cosmos3-Nano-VLM
```

Sources: [`README.md:58-71]()`

---

## 5. Navigating Entry Points: Training vs. Inference vs. Agentic Skills

Depending on your objective—whether you are creating models from scratch, deploying a low-latency pipeline, or leveraging AI coding assistants—you should enter through one of three primary service paths:

```mermaid
graph TD
    A["User Objective"] --> B["Training Model"]
    A --> C["Deploying Inference"]
    A --> D["Agentic Code Generation"]

    B --> E["microservices/sop-training-bp/README.md"]
    C --> F["microservices/sop-inference-bp/README.md"]
    D --> G["agentic/sop-agentic-ft/README.md"]
    D --> H["agentic/ds-sop-skills/README.md"]
    D --> I["agentic/vss-sop-skills/README.md"]

    style A fill:#none
    style B fill:#none
    style C fill:#none
    style D fill:#none
    style E fill:#none
    style F fill:#none
    style G fill:#none
    style H fill:#none
    style I fill:#none
```
*Figure 3: System entry point routing decision tree.*

### Summary of Service Paths

| Path Name | Target Directory | Primary Responsibility |
| :--- | :--- | :--- |
| **Training Service** | `microservices/sop-training-bp/` | Video annotation parsing, QA pair data augmentation, VLM fine-tuning, and DDM-Net temporal segmentation training `[README.md:16-24]()`. |
| **Inference Service** | `microservices/sop-inference-bp/` | Real-time DeepStream pipeline execution, Triton CAPI integration, VLM inference client calls, and SOP compliance checking `[README.md:16-24]()`. |
| **Agentic Skills** | `agentic/` | Claude plugin marketplaces (`sop-agentic-ft`, `ds-sop-skills`, `vss-sop-skills`) used to generate, debug, evaluate, and benchmark codebases via natural language prompts `[README.md:25-30]()`. |

Sources: [`README.md:16-30]()`

---

# Page: Licensing, Contribution Policy and Third-Party Notices

# Licensing, Contribution Policy and Third-Party Notices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)
- [agentic/ds-sop-skills/CONTRIBUTING.md](agentic/ds-sop-skills/CONTRIBUTING.md)
- [agentic/ds-sop-skills/LICENSE](agentic/ds-sop-skills/LICENSE)
- [agentic/ds-sop-skills/deepstream-sop/references/license.txt](agentic/ds-sop-skills/deepstream-sop/references/license.txt)
- [agentic/sop-agentic-ft/CONTRIBUTING.md](agentic/sop-agentic-ft/CONTRIBUTING.md)
- [agentic/sop-agentic-ft/LICENSE](agentic/sop-agentic-ft/LICENSE)

</details>



## Purpose and Scope
This section details the legal, licensing, and attribution framework governing the `NVIDIA/sop-monitoring-blueprints` repository. It outlines the dual-licensing structure applied across source code, documentation, and agentic skills, details the repository's closed contribution stance, and catalogs vendored third-party components along with their respective upstream licenses.

Sources: [`LICENSE:1-3](), [`THIRD_PARTY_NOTICES.md:1-13]()

---

## Dual-Licensing Model
The repository employs a dual-licensing model administered by NVIDIA Corporation & Affiliates `[LICENSE:1-3]()`, `[agentic/ds-sop-skills/LICENSE:1-3]()`. Depending on the asset type, the codebase separates permissions between source code and human-readable content:

1. **Source Code**: Governed under the **Apache License 2.0**, permitting commercial use, modification, and distribution under standard Apache-2.0 terms, provided copyright and license notices are retained `[agentic/ds-sop-skills/deepstream-sop/references/license.txt:1-127]()`.
2. **Documentation and Skills**: Governed under the **Creative Commons Attribution 4.0 International (CC-BY-4.0)** license, covering text documents, wiki pages, and prompt/agentic skill definitions `[LICENSE:2](), [agentic/ds-sop-skills/LICENSE:2]()`.

```mermaid
graph TD
    Repo["NVIDIA/sop-monitoring-blueprints"] --> Source["Source Code (.py, .cpp, Dockerfile)"]
    Repo --> Docs["Documentation & Agentic Skills (Markdown, prompts, skills)"]
    
    Source --> Apache["Apache License 2.0\n[agentic/ds-sop-skills/deepstream-sop/references/license.txt:1-127]()"]
    Docs --> CC["CC-BY-4.0\n[LICENSE:2]()"]

    style Repo fill:none,stroke:#333,stroke-width:2px
    style Source fill:none,stroke:#333,stroke-width:1px
    style Docs fill:none,stroke:#333,stroke-width:1px
    style Apache fill:none,stroke:#333,stroke-width:1px
    style CC fill:none,stroke:#333,stroke-width:1px
```

Title: Licensing and Policy Artifact Flow

Sources: [`LICENSE:1-3](), [`agentic/ds-sop-skills/LICENSE:1-3](), [`agentic/ds-sop-skills/deepstream-sop/references/license.txt:1-127]()

---

## Contribution Policy
The repository maintains a closed contribution policy across its main codebase and associated agentic packages `[CONTRIBUTING.md:1-1]()`, `[agentic/ds-sop-skills/CONTRIBUTING.md:1](), [agentic/sop-agentic-ft/CONTRIBUTING.md:1-1]()`. Pull requests and external code submissions are not accepted directly into the public repository.

* **Main Repository Status**: `[CONTRIBUTING.md:1-1]()` explicitly states: `This project is currently not accepting contributions.`
* **Skill Packages Status**: Sub-packages such as `agentic/ds-sop-skills/` and `agentic/sop-agentic-ft/` enforce the identical restriction `[agentic/ds-sop-skills/CONTRIBUTING.md:1](), [agentic/sop-agentic-ft/CONTRIBUTING.md:1-1]()`.

Sources: [`CONTRIBUTING.md:1-1](), [`agentic/ds-sop-skills/CONTRIBUTING.md:1-2](), [`agentic/sop-agentic-ft/CONTRIBUTING.md:1-1]()

---

## Third-Party Software and Vendored Code Attribution
Certain external components are **vendored** directly into the repository structure. These components retain their original upstream licenses and copyright headers `[THIRD_PARTY_NOTICES.md:3-8]()`. Additional runtime dependencies specified in microservice `requirements.txt` manifests are fetched dynamically and remain under their respective upstream licenses `[THIRD_PARTY_NOTICES.md:10-13]()`.

### DDM-Net (Generic Event Boundary Detection)
* **Upstream Project**: [MCG-NJU/DDM](https://github.com/MCG-NJU/DDM) `[THIRD_PARTY_NOTICES.md:16-18]()`
* **Copyright**: Copyright (c) 2021 Mike Zheng Shou `[THIRD_PARTY_NOTICES.md:19]()`
* **License**: MIT License `[THIRD_PARTY_NOTICES.md:20]()`
* **Vendored Paths**:
  * `microservices/sop-training-bp/microservices/ddm-training-ms/ddm/` `[THIRD_PARTY_NOTICES.md:22]()`
  * `microservices/sop-training-bp/microservices/evaluation-ms/ddm/` `[THIRD_PARTY_NOTICES.md:23]()`

### TAO PyTorch Backbone (v2)
* **Copyright**: Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES `[THIRD_PARTY_NOTICES.md:52-54]()`
* **License**: Apache License 2.0 `[THIRD_PARTY_NOTICES.md:55]()`
* **Vendored Paths**:
  * `microservices/sop-training-bp/microservices/ddm-training-ms/ddm/DDM-Net/modeling/tao_pytorch_backbone_v2/` `[THIRD_PARTY_NOTICES.md:56-57]()`
  * `microservices/sop-training-bp/microservices/evaluation-ms/ddm/DDM-Net/modeling/tao_pytorch_backbone_v2/` `[THIRD_PARTY_NOTICES.md:58]()`

```mermaid
graph TD
    Root["NVIDIA/sop-monitoring-blueprints"] --> Notices["THIRD_PARTY_NOTICES.md\n[THIRD_PARTY_NOTICES.md:1-60]()"]
    
    Notices --> DDM["DDM-Net (MIT)\n[THIRD_PARTY_NOTICES.md:16-20]()"]
    Notices --> TAO["TAO PyTorch Backbone v2 (Apache-2.0)\n[THIRD_PARTY_NOTICES.md:52-55]()"]

    DDM --> DDMPath1["microservices/sop-training-bp/microservices/ddm-training-ms/ddm/\n[THIRD_PARTY_NOTICES.md:22]()"]
    DDM --> DDMPath2["microservices/sop-training-bp/microservices/evaluation-ms/ddm/\n[THIRD_PARTY_NOTICES.md:23]()"]

    TAO --> TAOPath1[".../ddm-training-ms/ddm/DDM-Net/modeling/tao_pytorch_backbone_v2/\n[THIRD_PARTY_NOTICES.md:57]()"]
    TAO --> TAOPath2[".../evaluation-ms/ddm/DDM-Net/modeling/tao_pytorch_backbone_v2/\n[THIRD_PARTY_NOTICES.md:58]()"]

    style Root fill:none,stroke:#333,stroke-width:2px
    style Notices fill:none,stroke:#333,stroke-width:1px
    style DDM fill:none,stroke:#333,stroke-width:1px
    style TAO fill:none,stroke:#333,stroke-width:1px
    style DDMPath1 fill:none,stroke:#333,stroke-width:1px
    style DDMPath2 fill:none,stroke:#333,stroke-width:1px
    style TAOPath1 fill:none,stroke:#333,stroke-width:1px
    style TAOPath2 fill:none,stroke:#333,stroke-width:1px
```

Title: Vendored Third-Party Dependencies and Code Paths

Sources: [`THIRD_PARTY_NOTICES.md:1-60]()

---

# Page: SOP Training Blueprint (sop-training-bp)

# SOP Training Blueprint (sop-training-bp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)

</details>



The **SOP Training Blueprint** (`sop-training-bp`) provides an end-to-end environment for preparing custom Standard Operating Procedure (SOP) compliance monitoring models. It integrates four core microservices—video annotation, data and QA augmentation, Vision-Language Model (VLM) fine-tuning, and DDM temporal segmentation training—alongside an evaluation service and `docker-compose` orchestration [README.md:16-24](). 

This service allows operators to ingest raw training videos, label action boundaries, automatically generate rich Question-Answer (QA) pairs using Vision-Language Models and LLM NIMs, fine-tune both a VLM backbone and a generic event boundary detection model (DDM-Net), and evaluate model performance prior to deployment in real-time inference environments [README.md:46-56]().

Sources: [README.md:16-56]()

---

## 2.1. Video Annotation Service

The Video Annotation Service (`video-annotator-ms`) is responsible for managing raw operational video datasets and capturing precise temporal action boundaries. It provides an annotation backend and frontend interface to label action indices, descriptions, and start/end timestamps [README.md:46-50](). 

The service initializes database schemas for tracking video metadata, action categories, and annotation sessions, and packages all components via `docker-compose` for local or clustered deployment. For deep technical details, implementation specifics, database init scripts, and frontend-backend architecture, see [Video Annotation Service](#2.1).

Sources: [README.md:46-50]()

---

## 2.2. Data and QA Augmentation Pipeline

The Data and QA Augmentation Pipeline (`data-generation-pipeline`) programmatically synthesizes diverse training datasets from video annotations. It automates the generation of multiple QA formats—including GQA (General QA), BCQA (Binary Compliance QA), MCQA (Multiple Choice QA), DMCQA, DSQA, ENQA, and WMCQ—by leveraging NVIDIA NIM LLM endpoints [README.md:37]().

The pipeline is organized around modular Python components (`app.py`, validation modules, and component subdirectories) adhering to strict API specifications to prepare fine-tuning datasets. For details on prompt templates, generation logic, and execution flows, see [Data and QA Augmentation Pipeline](#2.2).

Sources: [README.md:37]()

---

## 2.3. VLM Fine-Tuning Service (cr-training-ms)

The VLM Fine-Tuning Service (`cr-training-ms`) fine-tunes the Cosmos-Reason Vision-Language Model on SOP-specific multi-modal datasets. Before training, raw model weights must be extracted from the `Cosmos3-Nano` checkpoint into Hugging Face `safetensors` format using conversion utilities [README.md:58-71]().

```mermaid
graph TD
    sub5["Cosmos3-Nano Checkpoint"] -->|execute| sub6["convert_model_to_vlm_safetensors.py"]
    sub6 -->|output| sub7["Cosmos3-Nano-VLM safetensors"]
    sub7 -->|input| sub8["cr-training-ms VLM Fine-Tuning"]
    sub8 -->|export| sub9["Trained Safetensors Checkpoints"]
```
*Figure 1: VLM Checkpoint Conversion and Fine-Tuning Flow.*
Sources: [README.md:58-71]()

The microservice encapsulates fine-tuning application logic, validation wrappers, configuration files, and `run.sh` execution scripts wrapped in a containerized Docker build. For configuration parameters, validation routines, and checkpoint export procedures, see [VLM Fine-Tuning Service (cr-training-ms)](#2.3).

Sources: [README.md:58-71]()

---

## 2.4. DDM Temporal Segmentation Training (ddm-training-ms)

The DDM Temporal Segmentation Training service (`ddm-training-ms`) trains DDM-Net for generic event boundary detection (GEBD), identifying when specific action steps begin and end in video streams [README.md:53](). 

This service vendors upstream DDM-Net modules (`ddm/`) alongside NVIDIA's TAO PyTorch backbone (`tao_pytorch_backbone_v2/`) [THIRD_PARTY_NOTICES.md:16-60](). It exposes training configurations, data loaders, and API wrappers for model optimization. For complete details on training configurations, backbone integration, and execution APIs, see [DDM Temporal Segmentation Training (ddm-training-ms)](#2.4).

Sources: [THIRD_PARTY_NOTICES.md:16-60]()

---

## 2.5. Evaluation Service (evaluation-ms)

The Evaluation Service (`evaluation-ms`) provides automated assessment modules for both action segmentation models and end-to-end SOP compliance pipelines [README.md:104-108](). 

It includes modular evaluation packages (`sop/` and `ddm/`) that compute sequence accuracy, boundary localization metrics, and by-action performance statistics against ground-truth annotations. For metrics definitions, module layouts, and API specifications, see [Evaluation Service (evaluation-ms)](#2.5).

Sources: [README.md:104-108]()

---

## 2.6. Training Blueprint Testing and Tutorials

The SOP Training Blueprint includes robust validation frameworks and interactive learning resources to verify pipeline integrity. 

```mermaid
graph TD
    sub10["sop-training-bp Orchestration"] -->|test suite| sub11["tests/ Unit & Integration Tests"]
    sub10 -->|fixtures| sub12["conftest.py & requirements-test"]
    sub10 -->|examples| sub13["tutorials/ Jupyter Notebooks"]
    sub11 -->|ci coverage| sub14["CI Coverage Configuration"]
```
*Figure 2: Testing, Fixtures, and Tutorial Layout in Training Blueprint.*
Sources: [README.md:1-125]()

The test suite covers unit and integration tests driven by `conftest.py` fixtures and `requirements-test` dependencies, alongside CI coverage configurations and interactive Jupyter notebooks in `tutorials/`. For details on running test suites and tutorial workflows, see [Training Blueprint Testing and Tutorials](#2.6).

Sources: [README.md:1-125]()

---

# Page: Video Annotation Service

# Video Annotation Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The Video Annotation Service (`video-annotator-ms`) serves as the foundational data preparation component of the SOP Training Blueprint. Its primary objective is to provide an end-to-end environment for human annotators to upload source videos, define standard operating procedure (SOP) action taxonomies (action indices and textual descriptions), and annotate temporal intervals (start and end timestamps) for specific actions. The service consists of an annotation backend, an interactive frontend, database initialization scripts, and a containerized orchestration setup using Docker Compose.

Sources: [README.md:20-24](), [README.md:46-50]()

---

## Architecture and Component Layout

The Video Annotation Service is structured into decoupled microservice layers. The backend exposes RESTful APIs for video management, action labeling, and temporal interval persistence, while the frontend provides a timeline-based UI for video scrubbing and bounding/interval tagging.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User / Annotator"]
        VideoFile["Source Video File"]
    end

    subgraph "Code Entity Space"
        Frontend["video_annotator_frontend (React/TS)"]
        BackendAPI["video_annotator_backend (FastAPI /app/main.py)"]
        DB["PostgreSQL Database (/db/init.sql)"]
        DockerComp["docker-compose.yml"]
    end

    User -->|Interacts| Frontend
    Frontend -->|HTTP REST / WebSocket| BackendAPI
    BackendAPI -->|SQLAlchemy ORM / psycopg2| DB
    DockerComp -->|Deploys| Frontend
    DockerComp -->|Deploys| BackendAPI
    DockerComp -->|Deploys| DB

    style User fill:#fff,stroke:#000,stroke-width:1px
    style VideoFile fill:#fff,stroke:#000,stroke-width:1px
    style Frontend fill:#fff,stroke:#000,stroke-width:1px
    style BackendAPI fill:#fff,stroke:#000,stroke-width:1px
    style DB fill:#fff,stroke:#000,stroke-width:1px
    style DockerComp fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: Architectural mapping of the Video Annotation Service from user workflow to underlying code entities.*

Sources: [README.md:20-24](), [README.md:46-50]()

---

## Action Index and Description Labeling

Before temporal annotation can occur, administrators and annotators must define the SOP action taxonomy. The labeling subsystem allows mapping numeric action indices to descriptive natural language texts, ensuring consistency across training datasets used for VLM fine-tuning and temporal action detection (DDM-Net).

```mermaid
graph TD
    subgraph "Natural Language Space"
        SOPDoc["SOP Document / Manual"]
        ActionConcept["Action Definition"]
    end

    subgraph "Code Entity Space"
        ActionRouter["router_actions.py"]
        ActionModel["class ActionDefinition (BaseModel)"]
        ActionTable["table_actions (PostgreSQL)"]
    end

    SOPDoc -->|Extracted To| ActionConcept
    ActionConcept -->|Payload JSON| ActionRouter
    ActionRouter -->|Validates via| ActionModel
    ActionModel -->|Persists Into| ActionTable

    style SOPDoc fill:#fff,stroke:#000,stroke-width:1px
    style ActionConcept fill:#fff,stroke:#000,stroke-width:1px
    style ActionRouter fill:#fff,stroke:#000,stroke-width:1px
    style ActionModel fill:#fff,stroke:#000,stroke-width:1px
    style ActionTable fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: Data flow for SOP action indexing and description labeling.*

Sources: [README.md:46-50]()

---

## Database Initialization and Persistence

The backend relies on a relational database schema initialized via automated scripts to store metadata regarding uploaded videos, action taxonomies, and annotated timestamp intervals (`start_time`, `end_time`, `action_id`). 

- **Initialization Scripts**: Located in database initialization volumes, executing schema creation and default index seeding upon container startup.
- **ORM Integration**: Uses database models to serialize and deserialize annotation payloads into structured formats ready for downstream QA augmentation and model training pipelines.

Sources: [README.md:20-24](), [README.md:46-50]()

---

## Docker-Compose Orchestration

The service is packaged using containerization primitives to ensure parity between local development and production deployment environments. The orchestration configuration manages network bridges, persistent volume mounts for video storage and database files, and environment variable injection for backend-frontend communication.

Sources: [README.md:20-24](), [README.md:46-50]()

---

# Page: Data and QA Augmentation Pipeline

# Data and QA Augmentation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md](agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md)
- [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/config-template.md](agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/config-template.md)

</details>



## Purpose and Scope

The Data and QA Augmentation Pipeline (`data-generation-pipeline`) is a core component of the SOP Training Blueprint service (`microservices/sop-training-bp`). Its primary purpose is to programmatically generate, expand, and format Question-Answer (QA) training pairs from annotated video chunks and source videos. These generated datasets are subsequently used to fine-tune Vision-Language Models (such as Cosmos-Reason) for Standard Operating Procedure (SOP) compliance monitoring. 

The pipeline supports eight distinct augmentation types—ranging from binary and sequential multiple-choice questions to LLM-expanded grounded QA and window-matched sliding-window variants—integrating with NVIDIA NIM or local vllm inference backends.

Sources: `README.md:1-24](), [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md:1-7]()

---

## Pipeline Layout and Module Structure

The data augmentation pipeline is organized into modular components handling execution entry points, validation logic, API specifications, and specific generation strategies:

- `app.py`: Main orchestration script that parses configurations from `assets/config/augment_config.yaml` and executes enabled augmentation stages sequentially.
- `components/`: Houses individual generation modules for BCQ, Sequential MCQ, Golden GQA, LLM-expanded GQAs, Dynamic MCQ, Dynamic Shuffling, Extra Negatives, and Window-Matched MCQ (WMCQ).
- `validation/`: Enforces structural correctness and schema compliance on input annotations (`actions.json`) and generated QA records.
- `api_spec`: Defines interface boundaries for external LLM backends (NVIDIA NIM and local vLLM instances).

Sources: `agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/config-template.md:1-5]()

---

## Augmentation Types and Execution Flow

The pipeline executes up to eight augmentation strategies sequentially. Types 1–7 consume pre-cut action chunks produced by the video splitting phase, ensuring each training clip aligns precisely with a trimmed action segment. Type 8 (WMCQ) operates directly on source videos using fixed-length sliding windows.

```mermaid
graph TD
    sub5["Source_Videos"] --> sub8["WMCQ_Module"]
    sub1["Video_Splitter"] --> sub2["BCQ_Component"]
    sub1 --> sub3["Sequential_MCQ"]
    sub1 --> sub4["Golden_GQA"]
    sub4 --> sub6["GQAs_LLM_Expander"]
    sub1 --> sub7["Advanced_Mining"]
    sub2 --> sub9["Merged_Dataset_JSON"]
    sub3 --> sub9
    sub6 --> sub9
    sub7 --> sub9
    sub8 --> sub9

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Pipeline data flow mapping natural video inputs and split actions to generated QA json datasets via component execution.*

Sources: `agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md:1-7]()

### Summary of Supported Augmentation Strategies

| Strategy | Code/Config Key | Target Input | Description |
| :--- | :--- | :--- | :--- |
| **Binary Choice QA** | `bcq` | Pre-cut action chunks | Generates yes/no questions confirming whether an operator is performing a specific action [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md:7-16](). |
| **Sequential MCQ** | `sequential_mcq` | Merged video chunks | Creates multi-step multiple-choice questions from consecutive action sequences [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md:30-39](). |
| **Golden GQA** | `golden_gqa` | Canonical templates | Uses human-verified template pairs per action as high-signal base training data [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md:52-56](). |
| **LLM-Expanded GQA** | `gqas` | Golden GQA pairs | Leverages an external LLM (NIM or local) to produce semantic variations of questions [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md:70-76](). |
| **Dynamic MCQ** | `dynamic_mcq` | Action chunks + non-SOP | Builds hard-negative/hard-positive multiple choice items using adjacent steps or confusion maps [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md:102-113](). |
| **Dynamic Shuffling** | `dynamic_shuffling` | Action sequences | Generates shuffled-order clips to train the model on sequence violations [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/config-template.md:59-66](). |
| **Extra Negatives** | `extra_negative` | Cross-dataset clips | Imports negative samples from separate annotated datasets (`extra_negative_data_id`) [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/config-template.md:68-77](). |
| **Window-Matched MCQ** | `wmcq` | Source video windows | Cuts fixed-length sliding windows matching inference evaluation geometry [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/config-template.md:79-96](). |

Sources: `agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md:1-120](), [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/config-template.md:1-97]()

---

## LLM Backend Integration and NIM Usage

The LLM-Expanded GQA stage (`gqas`) interacts with language model backends to multiply question variations [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md:70-76](). 

```mermaid
graph TD
    config["augment_config.yaml"] --> parser["app.py_ConfigParser"]
    parser --> switcher{"llm_type"}
    switcher -->|nvidia| nim["NVIDIA_NIM_API"]
    switcher -->|local| vllm["Local_vLLM_Server"]
    nim --> auth["NGC_API_KEY_Environment"]
    vllm --> url["local_llm_url"]
    nim --> expander["gqas_Component"]
    vllm --> expander
    expander --> validator["validation_Module"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: LLM integration routing from configuration parameters through backend connection handlers to QA generation and validation.*

### Configuration Parameters for LLM Expansion

- `llm_type`: Selects between `"nvidia"` (NVIDIA NIM API) and `"local"` (self-hosted `vllm` endpoints) [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md:83-84]().
- `llm`: Specifies the target model string (e.g., `"meta/llama-3.3-70b-instruct"`) [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md:85]().
- `NGC_API_KEY`: Read exclusively from the runtime environment when using NVIDIA NIM backends [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md:91-92]().
- `enable_thinking`: Configures thinking-capable models (such as Qwen3/Qwen3.5). Setting `"false"` ensures direct content output; leaving it empty triggers auto-detection with fallback handling [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md:89]().

Sources: `agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md:70-98](), [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/config-template.md:28-38]()

---

## Configuration Reference (`augment_config.yaml`)

The complete behavior of the data augmentation pipeline is controlled via `assets/config/augment_config.yaml` [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/config-template.md:1-3](). Key global concepts include:

- `non_sop_action`: The 1-based action index representing "none of the above" or out-of-scope behaviors. This must correspond to a valid action entry in `actions.json` [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/config-template.md:41-42]().
- `exclude_action`: Underscore-separated action indices (e.g., `"1_2"`) skipped during positive sample generation [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/config-template.md:16]().
- `window` and `tile_long` (WMCQ specific): `window` must precisely match the sliding-window duration used during inference evaluation to prevent geometry mismatches [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/config-template.md:88](). `tile_long` handles over-long key-steps by tiling windows rather than stretching them, avoiding duration leaks [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/config-template.md:91]().

Sources: `agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/config-template.md:1-116]()

---

# Page: VLM Fine-Tuning Service (cr-training-ms)

# VLM Fine-Tuning Service (cr-training-ms)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agentic/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/skills/sop-cr-finetuning/SKILL.md](agentic/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/skills/sop-cr-finetuning/SKILL.md)
- [agentic/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/skills/sop-cr-finetuning/reference.md](agentic/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/skills/sop-cr-finetuning/reference.md)

</details>



## Purpose and Scope

The VLM Fine-Tuning Service (`cr-training-ms`) is a dedicated microservice responsible for fine-tuning Vision-Language Models (specifically the Cosmos-Reason2 / Qwen3VL backbone) on augmented SOP video QA datasets (`qa_augmented_dataset_id`). It manages training job lifecycles, monitors hardware health and anomaly states (such as CUDA out-of-memory or NaN losses), exports checkpoints to Hugging Face `safetensors` format, and performs LoRA adapter merging for inference readiness.

Sources: [`agentic/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/skills/sop-cr-finetuning/SKILL.md:1-27`]()

---

## Architecture and Workflow

The service exposes a FastAPI backend running on port `32080` that accepts training requests, orchestrates background training loops against GPU resources, and writes job state and checkpoints to disk and metadata databases.

```mermaid
graph TD
    UserReq["User Natural Language Request"] --> |"POST /api/v1/fine-tuning/start?dataset_id"| API["FastAPI /api/v1 Router"]
    API --> |"Spawn Job"| Worker["Training Background Worker"]
    Worker --> |"Read Data"| Dataset["Augmented QA Dataset Storage"]
    Worker --> |"Execute Fine-Tuning"| GPU["NVIDIA GPU (Cosmos-Reason VLM)"]
    GPU --> |"Write Checkpoints"| CheckpointDir["assets/results/<job_id>/safetensors/step_<N>/"]
    Worker --> |"Persist State"| DB["Metadata DB (sop_db)"]
    UserStatus["Status Poll Request"] --> |"GET /api/v1/fine-tuning/status/{job_id}"| API
    API --> |"Query Progress"| DB
```

Sources: [`agentic/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/skills/sop-cr-finetuning/SKILL.md:30-74`]()

---

## API Endpoints and Service Operations

The service provides REST endpoints for health checks, job initialization, progress tracking, cancellation, and job auditing.

| Method | Endpoint | Purpose | Code Reference |
| :--- | :--- | :--- | :--- |
| `GET` | `/health` | Service health check | [`agentic/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/skills/sop-cr-finetuning/reference.md:21-21`]() |
| `POST` | `/fine-tuning/start?dataset_id=...` | Start a new fine-tuning job | [`agentic/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/skills/sop-cr-finetuning/reference.md:22-22`]() |
| `GET` | `/fine-tuning/status/{job_id}` | Retrieve job progress, loss, step count, and GPU stats | [`agentic/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/skills/sop-cr-finetuning/reference.md:23-23`]() |
| `POST` | `/fine-tuning/cancel/{job_id}` | Cancel a running training job | [`agentic/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/skills/sop-cr-finetuning/reference.md:24-24`]() |
| `GET` | `/fine-tuning/all_jobs` | List all registered training jobs | [`agentic/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/skills/sop-cr-finetuning/reference.md:25-25`]() |

### Job Status Response Schema

When polling `/fine-tuning/status/{job_id}`, the service returns a JSON payload detailing the current iteration progress:

```json
{
  "job_id": "uuid",
  "status": "running",
  "progress": 45.2,
  "current_step": 150,
  "total_steps": 300,
  "loss": 2.34,
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T11:15:00Z"
}
```

Sources: [`agentic/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/skills/sop-cr-finetuning/reference.md:27-40`]()

---

## Pre-Flight Verification and Monitoring

Before initiating training, the service or executing agent verifies system preconditions via container execution and health probing.

```mermaid
graph TD
    Preflight["Pre-Flight Verification"] --> CheckHealth["GET /health"]
    Preflight --> CheckGPU["nvidia-smi Query"]
    Preflight --> CheckJobs["GET /api/v1/fine-tuning/all_jobs"]
    CheckHealth --> |"Healthy"| Ready["Ready for Training"]
    CheckHealth --> |"Unhealthy"| StartContainer["docker compose up -d cosmos-reason-microservice"]
    CheckGPU --> |"Memory < 60GB"| WarnMem["Log Low Memory Warning"]
    CheckJobs --> |"Job Active"| WarnJob["Prompt User to Wait or Cancel"]
```

### Anomaly Detection Criteria
During training execution, logs and hardware telemetry are monitored for the following conditions:
* **CUDA OOM**: Detected via `"CUDA out of memory"`, `"OOM"`, or `"CUDA error"` in container logs.
* **NaN/Inf loss**: Detected when `NaN` appears in loss metrics.
* **Loss spike**: Sudden loss jumps exceeding $3\times$ the previous value.
* **Hardware utilization**: Monitored via `nvidia-smi` for temperature spikes and low GPU utilization (< 50%).

Sources: [`agentic/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/skills/sop-cr-finetuning/SKILL.md:30-95`]() [`agentic/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/skills/sop-cr-finetuning/reference.md:3-14`]()

---

## Checkpoint Export and LoRA Merging

When training completes, checkpoints are written as `safetensors`. Depending on whether Low-Rank Adaptation (LoRA) or full fine-tuning was performed, post-processing is required to prepare the model for inference.

```mermaid
graph TD
    TrainComplete["Training Completed"] --> ProbeCkpt["Probe Checkpoint for adapter_config.json"]
    ProbeCkpt --> |"Present"| LoRAFlow["LoRA Adapter Detected"]
    ProbeCkpt --> |"Absent"| FullFlow["Full Fine-Tune Detected (Inference Ready)"]
    LoRAFlow --> NormConfig["Normalize adapter_config.json fields"]
    NormConfig --> MergeWeights["Merge LoRA Delta Weights with Base Model"]
    MergeWeights --> ExportSafetensors["Persist Merged Model at step_<N>/"]
    FullFlow --> ExportSafetensors
```

### Checkpoint Path Layout
Cosmos-RL writes checkpoints to the host and container volumes using the following directory structure:
```text
assets/results/<job_id>/<timestamp>/safetensors/step_<N>/
```
For LoRA runs, the merged full-weight model replaces the adapter at `step_<N>/`, while the original adapter is preserved as a sibling directory (`step_<N>_lora_adapter/`).

Sources: [`agentic/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/skills/sop-cr-finetuning/SKILL.md:112-162`]()

---

## Cosmos3-Nano Reasoner Preparation

To use the Cosmos3-Nano VLM backbone for fine-tuning, weights must first be extracted from the native checkpoint into Hugging Face `safetensors` format.

1. Set up the Cosmos-Framework environment by following the upstream setup instructions.
2. Execute the conversion script to extract the language and vision towers:
   ```bash
   python -m cosmos_framework.scripts.convert_model_to_vlm_safetensors \
       --checkpoint-path Cosmos3-Nano \
       -o examples/checkpoints/Cosmos3-Nano-VLM
   ```
3. Provide the resulting checkpoint path to the `cr-training-ms` service configuration as the VLM backbone.

Sources: [`README.md:58-71`]()

---

# Page: DDM Temporal Segmentation Training (ddm-training-ms)

# DDM Temporal Segmentation Training (ddm-training-ms)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)
- [agentic/ds-sop-skills/deepstream-sop/references/ddm_net_reference.py](agentic/ds-sop-skills/deepstream-sop/references/ddm_net_reference.py)
- [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/SKILL.md](agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/SKILL.md)
- [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/reference.md](agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/reference.md)

</details>



## Overview and Scope
The `ddm-training-ms` microservice (`microservices/sop-training-bp/microservices/ddm-training-ms/`) is responsible for fine-tuning the DDM-Net (Dual-Domain Matching) temporal boundary detector for Standard Operating Procedure (SOP) compliance monitoring [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/SKILL.md:10](). DDM-Net performs generic event boundary detection (GEBD) to segment continuous assembly or operational videos into discrete procedural steps [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/SKILL.md:10](). 

This page covers the architecture, vendored codebase (`DDM-Net` and `tao_pytorch_backbone_v2`), training configuration parameters, REST APIs, and the end-to-end training execution workflow.

---

## 1. DDM-Net Architecture and Vendored Modules

The training service relies on a vendored implementation of DDM-Net [THIRD_PARTY_NOTICES.md:16-24]() combined with an NVIDIA TAO PyTorch backbone [THIRD_PARTY_NOTICES.md:52-60](). 

- **Backbone:** ResNet-50 pretrained on ImageNet, adapted for temporal feature extraction via the `tao_pytorch_backbone_v2` module [THIRD_PARTY_NOTICES.md:52-60](), [agentic/ds-sop-skills/deepstream-sop/references/ddm_net_reference.py:55-64]().
- **Task:** Frame-level binary classification (action boundary vs. non-boundary) [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/reference.md:5-7]().
- **Primary Metric:** `val/f1_score` (higher is better; target >0.95 for robust operational detection) [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/reference.md:8]().

### Component Architecture & Code Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        A[UserRequest] -->|"/api/v1/fine-tuning/start"| B[DDMTrainingMicroservice]
    end

    subgraph "Code Entity Space"
        B --> C["app.py:start_training_job()"]
        C --> D["ddm/DDM-Net/modeling/resnetGEBD.py:resnetGEBD()"]
        D --> E["ddm/DDM-Net/modeling/tao_pytorch_backbone_v2/"]
        D --> F[PyTorchLightningTrainer]
        F --> G["assets/results/<job_id>/"]
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```
*Diagram 1: Bridging natural language training triggers to `ddm-training-ms` Python modules.*

Sources: `THIRD_PARTY_NOTICES.md`, `agentic/ds-sop-skills/deepstream-sop/references/ddm_net_reference.py`, `agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/SKILL.md`

---

## 2. Training Pipeline Data Flow

The training workflow proceeds from raw video assets and step annotations to combined JSON annotation files, culminating in PyTorch Lightning checkpoints.

```mermaid
sequenceDiagram
    autonumber
    actor User as "Client / Agent"
    participant API as "app.py (FastAPI)"
    participant Gen as "Annotation Generator"
    participant Trainer as "PyTorch Lightning Trainer"
    participant Disk as "assets/results/"

    User->>API: POST /api/v1/fine-tuning/start (dataset_id, validation_dataset_id)
    API->>Gen: generate_ddm_annotation(dataset_id)
    Gen-->>API: ddm_train_annotation.json
    API->>Gen: generate_ddm_annotation(validation_dataset_id)
    Gen-->>API: ddm_val_annotation.json
    API->>Trainer: Spawn background training process (ddm_train_config.yaml)
    Trainer->>Disk: Write checkpoints & log.txt
    API-->>User: JSON response (job_id, status: "started")
```
*Diagram 2: DDM training initialization and background execution flow.*

Sources: `agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/SKILL.md`, `agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/reference.md`

---

## 3. Microservice REST API Endpoints

The service exposes endpoints for health monitoring, job execution, status checks, and cancellation [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/reference.md:24-33]().

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/health` | `GET` | Service health check [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/reference.md:28]() |
| `/api/v1/fine-tuning/start` | `POST` | Start a training job with `dataset_id` and `validation_dataset_id` [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/reference.md:29]() |
| `/api/v1/fine-tuning/status/<job_id>` | `GET` | Retrieve job status (`status`, `progress`, `current_step`, `total_steps`, `loss`) [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/reference.md:30]() |
| `/api/v1/fine-tuning/cancel/<job_id>` | `POST` | Cancel a running training job [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/reference.md:31]() |
| `/api/v1/fine-tuning/all_jobs` | `GET` | List all recorded training jobs [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/reference.md:32]() |

Sources: `agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/reference.md`

---

## 4. Training Configuration and Known Validation Limitation

### Configuration Parameters
Users tune training behavior via `assets/config/ddm_train_config.yaml` [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/SKILL.md:45](). Managed paths such as `anno_path`, `data_root`, `output`, and `exp_name` are automatically set by the service and should not be edited in the YAML [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/reference.md:34-49]().

| Parameter | Tunable | Typical Range | Notes |
| :--- | :--- | :--- | :--- |
| `batch_size` | Yes | 4–32 | Reduce if CUDA OOM occurs [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/reference.md:40]() |
| `resolution` | Yes | 224–512 | Higher resolution improves boundary precision at higher GPU memory cost [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/reference.md:41]() |
| `num_gpus` | Yes | 1–8 | Must match available hardware GPUs [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/reference.md:42]() |
| `workers` | Yes | 4–16 | DataLoader worker threads [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/reference.md:43]() |
| `epochs` | Yes | 10–50 | Default is typically 30 epochs [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/reference.md:44]() |

### Known Validation Limitation
If `validation_dataset_id` is omitted or left empty in the `/api/v1/fine-tuning/start` request, the microservice silently falls back to `validation_dataset_id = dataset_id` [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/SKILL.md:23-34](). This results in identical training and validation annotation files, inflating reported `val/f1_score` metrics against the training set [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/SKILL.md:36](). Operators must always provide a distinct, held-out validation dataset [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/SKILL.md:38]().

Sources: `agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/SKILL.md`, `agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/reference.md`

---

# Page: Evaluation Service (evaluation-ms)

# Evaluation Service (evaluation-ms)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/SKILL.md](agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/SKILL.md)
- [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/scripts/eval_api_client.py](agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/scripts/eval_api_client.py)
- [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-e2e-inference/SKILL.md](agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-e2e-inference/SKILL.md)
- [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-e2e-inference/scripts/eval_api_client.py](agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-e2e-inference/scripts/eval_api_client.py)

</details>



## Purpose and Scope

The Evaluation Service (`evaluation-ms`) is a core microservice within the SOP Monitoring Blueprint training architecture [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/SKILL.md:7-9](). It provides a robust HTTP API designed to execute two primary evaluation paradigms: **by-action evaluation** (per-action clip inference and accuracy metrics using Vision-Language Models) [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/SKILL.md:3-9]() and **end-to-end (e2e) evaluation** (combining Dense Difference Model [DDM] temporal action segmentation with VLM action recognition and sequence scoring) [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-e2e-inference/SKILL.md:3-9](). 

This page details the microservice layout, modular organization (`sop/` and `ddm/`), API specification, client integration through shared utility scripts, metrics calculation, and job artifact management.

---

## 1. API Specification and Request Lifecycle

The service exposes asynchronous job execution endpoints that accept configuration parameters via JSON payloads, run background evaluation subprocesses, update persistent state (PostgreSQL and job caches), and write outputs to designated volume-mounted result directories [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/SKILL.md:9]().

### Common and Mode-Specific Parameters
Interaction with `evaluation-ms` is typically driven by client scripts such as `eval_api_client.py` which validate and serialize configurations into structured HTTP requests [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/scripts/eval_api_client.py:17-67]().

- **Common Parameters**: `training_job_id`, `val_dataset_id`, `fps`, `temperature`, `top_p`, `backend` (`vllm` or `transformers`), `checkpoint_step`, `resolution_config`, `gpu_id`, and `max_model_len` [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/scripts/eval_api_client.py:42-56]().
- **E2E-Specific Parameters**: `ddm_training_job_id`, `ddm_checkpoint`, `score_threshold`, `nms_sec`, `ddm_batch_size`, `frames_per_segment_hint`, `chunking_algorithm` (`ddm` or `uniform`), `chunk_length_sec`, `stride_sec`, `smooth_min_seg_sec`, `smooth_min_vote`, and `non_sop_action` [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-e2e-inference/scripts/eval_api_client.py:58-70]().

Sources:
- `agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/SKILL.md`
- `agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/scripts/eval_api_client.py`

---

## 2. Natural Language to Code Entity Mapping: By-Action Evaluation

The following diagram bridges natural language skill invocations to specific code artifacts and execution routes for by-action evaluations.

```mermaid
graph TD
    NL["/sop-by-action-eval <inputs.yaml>"] --> Client["eval_api_client.py: _build_request()"]
    Client --> HTTP["POST /api/v1/evaluation/submit"]
    HTTP --> EvalMS["evaluation-ms HTTP API Server"]
    EvalMS --> Subprocess["VLM Inference Subprocess"]
    Subprocess --> SOPModule["sop/ Module (Accuracy & Confusion Metrics)"]
    SOPModule --> Results["<RESULTS_ROOT>/<eval_job_id>/inference_results.json"]

    subgraph "Client Space"
        NL
        Client
    end

    subgraph "API & Transport"
        HTTP
        EvalMS
    end

    subgraph "Code Entity Space (evaluation-ms)"
        Subprocess
        SOPModule
        Results
    end
```
*Sources: [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/SKILL.md:2-10](), [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/scripts/eval_api_client.py:25-168]()*

---

## 3. By-Action Evaluation Module (`sop/`)

The `sop/` module focuses on evaluating fine-tuned Vision-Language Models on pre-segmented action clips derived from validation datasets.

### Key Responsibilities and Data Flow
1. **Model & Checkpoint Resolution**: Resolves the registered `training_job_id` and targets either native `transformers` or high-throughput `vllm` backends [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/scripts/eval_api_client.py:48]().
2. **Per-Action Inference**: Iterates through validation clips, supplying frames at configured frame-rates (`fps`) and resolution configurations [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/scripts/eval_api_client.py:48-54]().
3. **Metric Generation**: Compares ground truth annotations against VLM text generations, computing headline metrics such as `overall_accuracy` and generating confusion matrices [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/SKILL.md:70-76]() stored in `inference_results.json` [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/SKILL.md:118]().

Sources:
- `agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/SKILL.md`
- `agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/scripts/eval_api_client.py`

---

## 4. Natural Language to Code Entity Mapping: End-to-End Evaluation

The following diagram maps end-to-end skill executions to the underlying DDM segmentation and VLM action recognition pipeline components within `evaluation-ms`.

```mermaid
graph TD
    NL["/sop-e2e-inference <inputs.yaml>"] --> Client["eval_api_client.py: _build_request() (e2e mode)"]
    Client --> HTTP["POST /api/v1/e2e-evaluation/submit"]
    HTTP --> EvalMS["evaluation-ms HTTP API Server"]
    EvalMS --> DDMModule["ddm/ Module (Temporal Action Segmentation)"]
    DDMModule --> VLMStage["VLM Action Recognition on Segments"]
    VLMStage --> E2EModule["E2E Scoring & Sequence Accuracy"]
    E2EModule --> Results["<RESULTS_ROOT>/<eval_job_id>/e2e_results.json"]

    subgraph "Client Space"
        NL
        Client
    end

    subgraph "API & Transport"
        HTTP
        EvalMS
    end

    subgraph "Code Entity Space (evaluation-ms)"
        DDMModule
        VLMStage
        E2EModule
        Results
    end
```
*Sources: [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-e2e-inference/SKILL.md:3-10](), [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-e2e-inference/scripts/eval_api_client.py:25-175]()*

---

## 5. End-to-End Evaluation and DDM Module (`ddm/`)

The `ddm/` module handles temporal boundary detection and end-to-end pipeline evaluation.

### Chunking Strategies
- **DDM-Driven Chunking (`chunking_algorithm: ddm`)**: Utilizes a trained Dense Difference Model checkpoint (`ddm_training_job_id`) to detect action boundaries dynamically based on `score_threshold` and non-maximum suppression (`nms_sec`) [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-e2e-inference/scripts/eval_api_client.py:58-65]().
- **Uniform Grid Chunking (`chunking_algorithm: uniform`)**: Bypasses DDM and slices videos into fixed time windows (`chunk_length_sec`) [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-e2e-inference/scripts/eval_api_client.py:66]() with optional overlapping strides (`stride_sec`) [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-e2e-inference/SKILL.md:98-103]().

### E2E Metrics and Artifacts
The end-to-end evaluation yields dual-domain metrics:
1. **Temporal Segmentation Metrics**: Computed by the `ddm/` module, including average F1-score (`avg_f1`), precision (`avg_precision`), and recall (`avg_recall`) [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-e2e-inference/SKILL.md:76-77]().
2. **Action Recognition & Sequence Metrics**: Sequence accuracy, action accuracy, duplicate counts, missing steps, and per-action breakdowns stored in `e2e_results.json` [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-e2e-inference/SKILL.md:77]().

Sources:
- `agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-e2e-inference/SKILL.md`
- `agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-e2e-inference/scripts/eval_api_client.py`

---

## 6. Data Flow and Artifact Management

`evaluation-ms` enforces a strict output directory structure mapped via Docker volumes from container paths to host paths (`host_results_root`) [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/SKILL.md:90]().

- **Job Directories**: Every invocation is assigned a unique `eval_job_id`, creating an isolated subdirectory under `<RESULTS_ROOT>/<eval_job_id>/` [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/SKILL.md:9]().
- **Logs and Traces**: Execution logs are captured in `log.txt` (or `sop_e2e_eval_log`), enabling external diagnostic tools and Root Cause Analysis (RCA) modules to parse errors and traceback details [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/SKILL.md:71-77]().

Sources:
- `agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/SKILL.md`
- `agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-e2e-inference/SKILL.md`

---

# Page: Training Blueprint Testing and Tutorials

# Training Blueprint Testing and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [README.md](README.md)

</details>



## Purpose and Scope
This section covers the testing architecture, validation suites, test fixtures, tutorial notebooks, and CI coverage configurations for the SOP Training Blueprint (`sop-training-bp`). The testing infrastructure ensures robustness across four core microservices—video annotation [README.md:22](), data augmentation [README.md:37](), VLM fine-tuning [README.md:37](), and DDM temporal segmentation training [README.md:53]()—by validating API endpoints, data pipelines, model export artifacts, and end-to-end training loops prior to deployment.

Sources: [README.md:1-56]()

---

## Testing Suites, Fixtures, and Dependencies
The test suite for the training blueprint resides under the `tests/` directory and is split into modular unit tests and integration tests. Test execution relies on shared pytest fixtures defined in `conftest.py` and test dependencies specified in `requirements-test.txt`.

- **Unit Tests**: Target individual microservice components, including GQA/BCQA/MCQA data augmentation generators [README.md:37](), data validation schemas, and configuration parsers.
- **Integration Tests**: Validate end-to-end interactions between the annotation backend, QA generation pipeline, and training microservices [README.md:22]().
- **Fixtures (`conftest.py`)**: Provide mocked video inputs, sample bounding box annotations, temporary SQLite database instances for the annotation service, and dummy model weight placeholders.
- **Dependencies (`requirements-test.txt`)**: Pin versions for testing frameworks such as `pytest`, `pytest-cov`, `httpx` (for FastAPI testing), and mock utilities.

```mermaid
graph TD
    A["Natural Language: Run Unit Tests"] --> B["Code Entity: pytest tests/unit"]
    B --> C["Code Entity: conftest.py Fixtures"]
    C --> D["Code Entity: MockDatabase & SampleAnnotations"]
    
    E["Natural Language: Run Integration Tests"] --> F["Code Entity: pytest tests/integration"]
    F --> G["Code Entity: FastAPI TestClient"]
    G --> H["Code Entity: Microservice Endpoints"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: Mapping natural language test execution intents to underlying test suites, fixtures, and code entities.*

Sources: [README.md:20-56]()

---

## Tutorials and Notebooks
The `tutorials/` directory contains interactive Jupyter notebooks designed to walk developers through data preparation, model fine-tuning, and evaluation workflows. These notebooks serve as both executable documentation and reference implementations for custom dataset integration.

- **Data Annotation Workflow**: Demonstrates how to ingest raw SOP videos and format action start/end timestamps [README.md:50]().
- **QA Generation**: Illustrates prompt construction for generating GQA, BCQ, and MCQ training pairs via NIM LLM backends [README.md:51]().
- **Model Fine-Tuning**: Guides users through launching Cosmos-Reason VLM fine-tuning [README.md:52]() and DDM temporal segmentation training [README.md:53]() using configuration overrides.

```mermaid
graph TD
    TutorialsSpace["Natural Language: Explore Training Tutorials"] --> NotebooksDir["tutorials/ Directory"]
    NotebooksDir --> AnnotNotebook["01_video_annotation.ipynb"]
    NotebooksDir --> QANotebook["02_qa_augmentation.ipynb"]
    NotebooksDir --> FineTuneNotebook["03_model_finetuning.ipynb"]
    
    AnnotNotebook --> AnnotationMS["video-annotator-ms"]
    QANotebook --> DataPipeline["data-generation-pipeline"]
    FineTuneNotebook --> TrainingMS["cr-training-ms & ddm-training-ms"]

    style TutorialsSpace fill:#fff,stroke:#000,stroke-width:1px
    style NotebooksDir fill:#fff,stroke:#000,stroke-width:1px
    style AnnotNotebook fill:#fff,stroke:#000,stroke-width:1px
    style QANotebook fill:#fff,stroke:#000,stroke-width:1px
    style FineTuneNotebook fill:#fff,stroke:#000,stroke-width:1px
    style AnnotationMS fill:#fff,stroke:#000,stroke-width:1px
    style DataPipeline fill:#fff,stroke:#000,stroke-width:1px
    style TrainingMS fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: Bridging tutorial notebook names in Natural Language Space to execution targets across training microservices.*

Sources: [README.md:46-56]()

---

## CI Coverage Configuration
Test coverage across the monorepo is governed by the root-level configuration file [.coveragerc](). This configuration ensures that code coverage reports generated during CI pipelines correctly map relative paths for downstream static analysis tools (such as SonarQube) [,.coveragerc:1-3]().

The coverage settings enforce specific exclusions to prevent third-party submodules, test helpers, scaffolding, and tutorials from skewing metric reports:

```ini
[run]
relative_files = true
branch = false

omit =
    **/tests/**
    **/__pycache__/**
    **/DDM-Net/**
    **/tutorials/**
    **/vss-sop-skills/**/references/**

[report]
skip_empty = true
show_missing = true

[xml]
output = coverage.xml
```

- **Path Relativity**: `relative_files = true` ensures paths inside `coverage.xml` are relative to the repository root [,.coveragerc:4-5]().
- **Omissions**: Excludes test suites, Python bytecode caches, vendored third-party repositories like `DDM-Net`, interactive notebooks in `tutorials/`, and deployment reference scaffolding inside agentic skill packages [,.coveragerc:8-16]().
- **Reporting**: Enables missing line tracking (`show_missing = true`) and suppresses empty file warnings (`skip_empty = true`) [,.coveragerc:17-19]().

Sources: [,.coveragerc:1-23]()

---

# Page: SOP Inference Blueprint (sop-inference-bp)

# SOP Inference Blueprint (sop-inference-bp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentic/ds-sop-skills/README.md](agentic/ds-sop-skills/README.md)
- [agentic/ds-sop-skills/deepstream-sop/references/start_server.sh](agentic/ds-sop-skills/deepstream-sop/references/start_server.sh)

</details>



## Purpose and Scope

The SOP Inference Blueprint (`sop-inference-bp`) provides a production-grade, GPU-accelerated microservice for real-time Standard Operating Procedure (SOP) compliance monitoring [agentic/ds-sop-skills/README.md:3-5](). It combines DeepStream video pipelines, Generic Event Boundary Detection (GEBD) via Triton CAPI [agentic/ds-sop-skills/README.md:18](), Vision-Language Model (VLM) reasoning [agentic/ds-sop-skills/README.md:19](), and deterministic state compliance checks [agentic/ds-sop-skills/README.md:20]() into a unified OpenAI-compatible API service [agentic/ds-sop-skills/README.md:15]().

This page serves as a parent overview. Detailed documentation is maintained in the child sections below.

---

### Diagram: End-to-End Inference Data Flow

```mermaid
graph TD
    sub0["Natural Language Space"]
    sub1["Code Entity Space"]

    sub0 -->|Input Stream| A["FastAPI Service"]
    sub0 -->|Process Orchestration| B["SOPProcessManager"]
    sub0 -->|Video Stream Processor| C["SOPVideoProcessor"]
    sub0 -->|Event Detection Pipeline| D["ds_3d_action_pipeline.py"]
    sub0 -->|VLM Client Interface| E["vllm_inference.py"]
    sub0 -->|Compliance Verifier| F["missing_number_detector.py"]

    A -->|"API Endpoint"| A1["api_server.py"]
    B -->|"State Controller"| B1["SOPProcessManager"]
    C -->|"Video Chunk Handling"| C1["SOPVideoProcessor"]
    D -->|"GEBD / Triton CAPI"| D1["ds_3d_action_pipeline.py"]
    E -->|"VLM Inference Client"| E1["vllm_inference_client.py"]
    F -->|"Step Checker Logic"| F1["missing_number_detector.py"]

    A1 --> B1 --> C1 --> D1 --> E1 --> F1
```
*Sources: [agentic/ds-sop-skills/README.md:11-25]()*

---

## 3.1. API Server and Request Lifecycle

The inference service exposes an OpenAI-compatible `/v1/chat/completions` endpoint supporting Server-Sent Events (SSE) streaming [agentic/ds-sop-skills/README.md:15](). Requests are managed by `SOPProcessManager` and processed per-sensor via `SOPVideoProcessor`, coordinating multi-source video inputs ranging from file paths to RTSP and Basler cameras [agentic/ds-sop-skills/README.md:11]().

For details, see [API Server and Request Lifecycle](#3.1).

*Sources: [agentic/ds-sop-skills/README.md:11-17]*

---

## 3.2. DeepStream Pipeline and Triton Integration

Video frames are processed through a GStreamer pipeline defined in `ds_3d_action_pipeline.py`, utilizing `nvdspreprocess`, custom inference configs, and Triton CAPI for GPU-accelerated Generic Event Boundary Detection (GEBD) models such as DDM [agentic/ds-sop-skills/README.md:18](). Custom C++ post-processing plugins and TensorRT exports optimize clip extraction.

For details, see [DeepStream Pipeline and Triton Integration](#3.2).

*Sources: [agentic/ds-sop-skills/README.md:18]*

---

## 3.3. VLM Inference and Prompting

Extracted video clips are analyzed by Vision-Language Models (Cosmos Reason 1 or 2) [agentic/ds-sop-skills/README.md:19]() using `vllm_inference.py` or `vllm_inference_client.py`. Prompting templates (`vlm_prompts.txt`) and performance parameters (`VLM_FPS`, `VLM_MAX_PIXELS`) control frame sampling and token overhead.

For details, see [VLM Inference and Prompting](#3.3).

*Sources: [agentic/ds-sop-skills/README.md:19]()*

---

## 3.4. SOP Compliance Checking

Detected actions are verified against defined SOP steps parsed from `actions.json` [agentic/ds-sop-skills/README.md:165-171](). The `sop_step_checker.py` and generated `missing_number_detector.py` identify missing, extra, or misordered steps, accounting for skippable and unordered action groups [agentic/ds-sop-skills/README.md:133-138]().

For details, see [SOP Compliance Checking](#3.4).

*Sources: [agentic/ds-sop-skills/README.md:133-174]*

---

## 3.5. Camera, Streaming Output and Messaging

Hardware and streaming integrations include Basler GigE cameras via the `pylonsrc` plugin (`.pfs` config), optional RTSP re-streaming using CPU/GPU `SW_ENCODER` toggles [agentic/ds-sop-skills/README.md:17](), and Kafka messaging publishers utilizing protobuf schemas for event distribution [agentic/ds-sop-skills/README.md:22]().

For details, see [Camera, Streaming Output and Messaging](#3.5).

*Sources: [agentic/ds-sop-skills/README.md:17-22]*

---

## 3.6. Build, Deployment and Configuration

Microservice packaging relies on multi-stage Dockerfiles, environment variables, bind mounts for Pylon SDK binaries, and `start_server.sh` as the container entrypoint script [agentic/ds-sop-skills/deepstream-sop/references/start_server.sh:22-28](). Orchestration is handled via Docker Compose deployment manifests.

For details, see [Build, Deployment and Configuration](#3.6).

### Diagram: Container Initialization Flow

```mermaid
graph TD
    sub0["Natural Language Space"]
    sub1["Code Entity Space"]

    sub0 -->|Docker Entrypoint| A["Container Startup"]
    sub0 -->|Python Module Launch| B["API Server Module"]

    A -->|"Shell Execution"| A1["start_server.sh"]
    B -->|"Python Execution"| B1["nvds_action_detector.api_server"]

    A1 --> B1
```
*Sources: [agentic/ds-sop-skills/deepstream-sop/references/start_server.sh:22-28]()*

---

## 3.7. Testing, Evaluation and Latency Benchmarking

Evaluation workflows utilize `evals.json` and API endpoint test suites to validate accuracy. Latency profiling measures Time-To-First-Chunk (TTFC), Chunk-To-Chunk (C2C) latency, and physical camera ingestion delays [agentic/ds-sop-skills/README.md:104-108]().

For details, see [Testing, Evaluation and Latency Benchmarking](#3.7).

*Sources: [agentic/ds-sop-skills/README.md:104-108]*

---

# Page: API Server and Request Lifecycle

# API Server and Request Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentic/ds-sop-skills/deepstream-sop/references/skill_01_fastapi_endpoints.md](agentic/ds-sop-skills/deepstream-sop/references/skill_01_fastapi_endpoints.md)
- [agentic/ds-sop-skills/deepstream-sop/references/skill_02_pydantic_schemas.md](agentic/ds-sop-skills/deepstream-sop/references/skill_02_pydantic_schemas.md)
- [agentic/ds-sop-skills/deepstream-sop/references/skill_06_sop_process_manager.md](agentic/ds-sop-skills/deepstream-sop/references/skill_06_sop_process_manager.md)
- [agentic/ds-sop-skills/deepstream-sop/references/skill_07_sse_streaming.md](agentic/ds-sop-skills/deepstream-sop/references/skill_07_sse_streaming.md)
- [agentic/ds-sop-skills/deepstream-sop/references/skill_13_verification_curl.md](agentic/ds-sop-skills/deepstream-sop/references/skill_13_verification_curl.md)

</details>



This page documents the architecture and implementation of the FastAPI server (`api_server.py`), Pydantic validation schemas (`api_types.py`), the OpenAI-compatible `/v1/chat/completions` endpoint, Server-Sent Events (SSE) streaming, and the per-request processing lifecycle managed by `SOPProcessManager` and `SOPVideoProcessor`.

---

## 1. FastAPI Entry Point and API Endpoints (`api_server.py`)

The inference microservice exposes a FastAPI application running on port `8300` [agentic/ds-sop-skills/deepstream-sop/references/skill_01_fastapi_endpoints.md:1-28]. It handles multimodal inference requests, file uploads, model metadata queries, health probes, and Prometheus metrics.

### Core Endpoints

| Route | Method | Description / Response Model |
| :--- | :--- | :--- |
| `/v1/chat/completions` | `POST` | Main inference endpoint. Accepts text, video URLs, uploaded files, or camera inputs. Supports streaming (`stream=true`) via SSE and non-streaming responses. |
| `/v1/files` | `POST` | Uploads a video file to `MEDIA_STORAGE_DIR` and persists metadata. Returns `FileObject`. |
| `/v1/files` | `GET` | Lists all uploaded files (`FileList`). |
| `/v1/files/{file_id}/content` | `GET` | Downloads raw file content (`application/octet-stream`). |
| `/v1/files/{file_id}` | `DELETE` | Deletes an uploaded file (`DeletionStatus`). |
| `/v1/models` | `GET` | Returns available model definitions (`ds_sop_model`). |
| `/v1/metadata` | `GET` | Returns version, model info, and license info (`DSSOPMetadataResponse`). |
| `/v1/live` | `GET` | Liveness probe (`HealthSuccessResponse`). |
| `/v1/startup` | `GET` | Startup probe (`HealthSuccessResponse`). |
| `/v1/ready` | `GET` | Readiness probe (returns `503` if models are not yet loaded). |
| `/v1/metrics` | `GET` | Prometheus text metrics exporter (`_update_gpu_metrics()`). |

### Middleware and Initialization Constraints

- **Content-Type Validation**: A middleware dependency `validate_json_request` rejects non-JSON POST bodies on `/v1/chat/completions` with an HTTP `415 Unsupported Media Type` status [agentic/ds-sop-skills/deepstream-sop/references/skill_01_fastapi_endpoints.md:120-130].
- **Server Initialization (`MANAGER_INIT_IN_MAIN`)**: `SOPProcessManager` initialization and model warmup **must** occur synchronously in `main()` *before* `uvicorn.run()` is invoked [agentic/ds-sop-skills/deepstream-sop/references/skill_01_fastapi_endpoints.md:134-154]. Putting blocking warmup calls inside FastAPI's async `lifespan` blocks the event loop via `threading.Event.wait()`, preventing background task scheduling in `AsyncLLMEngine` and resulting in a timeout.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        ClientRequest["Incoming Client Request"] --> RouteDispatcher["Route Dispatcher"]
        ModelWarmup["Model Initialization & Warmup"] --> EventLoop["Asyncio Event Loop"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        RouteDispatcher -->|POST /v1/chat/completions| create_chat_completion["api_server.py:create_chat_completion"]
        RouteDispatcher -->|POST /v1/files| upload_file["api_server.py:upload_file"]
        RouteDispatcher -->|GET /v1/metadata| show_metadata["api_server.py:show_metadata"]
        ModelWarmup -->|Synchronous Setup| SOPProcessManager["ds_sop_process.py:SOPProcessManager"]
        SOPProcessManager -->|Warmup Models| ModelInitializer["ModelInitializer"]
    end

    Sources: agentic/ds-sop-skills/deepstream-sop/references/skill_01_fastapi_endpoints.md:1-158
```

Sources: [agentic/ds-sop-skills/deepstream-sop/references/skill_01_fastapi_endpoints.md:1-158]()

---

## 2. Data Contracts and Validation Schemas (`api_types.py`)

All request and response payloads are validated using Pydantic v2 models defined in `api_types.py` [agentic/ds-sop-skills/deepstream-sop/references/skill_02_pydantic_schemas.md:1-10].

### Request Schemas and Discriminated Unions

- **Content Types**: `ChatMessageContent` uses a discriminated union on the `type` field to support four input modalities [agentic/ds-sop-skills/deepstream-sop/references/skill_02_pydantic_schemas.md:16-59]:
  - `TextContent`: `type="text"` with a prompt string.
  - `VideoURLContent`: `type="video_url"` supporting HTTP(S), data URIs, or RTSP streams.
  - `VideoFileContent`: `type="input_video"` referencing a pre-uploaded file via `file_id`.
  - `CameraInputContent`: `type="input_camera"` configuring a physical Basler industrial camera or emulation stream.
- **Chunking Options**: `ChunkingOptions` uses a discriminated union on `algorithm` [agentic/ds-sop-skills/deepstream-sop/references/skill_02_pydantic_schemas.md:64-90]:
  - `DdmNetChunkingOptions` (`algorithm="ddm-net"`): Uses DeepStream DDM event-boundary detection with configurable `threshold`, `min_length_sec`, and `max_length_sec`.
  - `UniformChunkingOptions` (`algorithm="uniform"`): Splits video into fixed-duration chunks (`chunk_length_sec`), bypassing the DDM model entirely.
  - *Extra Field Enforcement*: Both models set `model_config = {"extra": "forbid"}`, causing mixed-parameter payloads to be rejected with HTTP `422 Unprocessable Entity`.

Sources: [agentic/ds-sop-skills/deepstream-sop/references/skill_02_pydantic_schemas.md:1-168]()

---

## 3. Request Lifecycle, Orchestration, and Thread Pools (`ds_sop_process.py`)

When `/v1/chat/completions` receives a request, `SOPProcessManager` instantiates an isolated `SOPVideoProcessor` instance [agentic/ds-sop-skills/deepstream-sop/references/skill_01_fastapi_endpoints.md:33-46, agentic/ds-sop-skills/deepstream-sop/references/skill_06_sop_process_manager.md:1-11].

### Execution Thread Pools

`SOPProcessManager` manages global thread pools shared across incoming inference requests [agentic/ds-sop-skills/deepstream-sop/references/skill_06_sop_process_manager.md:26-32]:
- `cv_process_pool(32)`: Executes Stage 1 (`_run_cv_pipeline`).
- `clip_process_pool(32)`: Executes Stage 2 (`clip_post_process`).
- `vlm_inference_pool(64)`: Executes Stage 3a frame draining (`vlm_inference_request_process`).
- `vlm_request_pool(64)`: Executes Stage 3b GPU forward passes (`VLLMInference.inference`).
- `sop_checker_pool(1)` (per-processor): Executes Stage 4 SOP compliance checking (`sop_checker_process`).

### Four-Stage Pipeline Architecture

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserPayload["Chat Completion Payload"] --> RequestValidation["Validate Request & Schema"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        RequestValidation --> APIEndpoint["api_server.py:create_chat_completion"]
        APIEndpoint --> Manager["ds_sop_process.py:SOPProcessManager"]
        Manager --> Processor["ds_sop_process.py:SOPVideoProcessor"]
        
        Processor --> Stage1["Stage 1: _run_cv_pipeline()"]
        Stage1 -->|Score Queue| Stage2["Stage 2: clip_post_process()"]
        Stage2 -->|Chunk Queue| Stage3["Stage 3: vlm_inference_request_process()"]
        Stage3 -->|GPU Inference| Stage4["Stage 4: sop_checker_process()"]
        Stage4 -->|Final Queue| SSE["api_server.py:_run_stream_chunks_response()"]
    end

    Sources: agentic/ds-sop-skills/deepstream-sop/references/skill_01_fastapi_endpoints.md:33-46, agentic/ds-sop-skills/deepstream-sop/references/skill_06_sop_process_manager.md:70-90
```

Sources: [agentic/ds-sop-skills/deepstream-sop/references/skill_06_sop_process_manager.md:1-1050]()

---

## 4. SSE Streaming and Client Disconnect Handling

For streaming requests (`stream=true`), the server formats chunks into Server-Sent Events (`text/event-stream`) [agentic/ds-sop-skills/deepstream-sop/references/skill_07_sse_streaming.md:1-26].

### Streaming Generator & Cleanup Pattern

The async generator `ds_sop_generate_chunks()` polls the processor's output queue while monitoring client connectivity [agentic/ds-sop-skills/deepstream-sop/references/skill_07_sse_streaming.md:32-70]:
1. **Disconnect Detection**: Non-blocking checks on `raw_request.receive()` detect `http.disconnect` events [agentic/ds-sop-skills/deepstream-sop/references/skill_07_sse_streaming.md:48-54].
2. **Queue Polling**: Retrieves chunk dictionaries from `final_queue` using an executor with a `0.3s` timeout [agentic/ds-sop-skills/deepstream-sop/references/skill_07_sse_streaming.md:56-62].
3. **Hardware Cleanup (`CLEANUP_ON_DISCONNECT`)**: A `try/finally` block guarantees that `global_sop_manager.trigger_stop_processors(processor, force=True)` is called upon exit (completion, error, or client drop). This releases physical hardware locks on GigE Vision cameras and GPU memory pipelines [agentic/ds-sop-skills/deepstream-sop/references/skill_07_sse_streaming.md:35-44, 67-70].

### Dummy Testing Mode (`API_DUMMY_TEST`)

When `API_DUMMY_TEST=true` is set in the environment, the endpoint bypasses heavy model execution but **still returns SSE format** when `stream=true`, satisfying automated test suites expecting `text/event-stream` headers and `data:` prefixed lines [agentic/ds-sop-skills/deepstream-sop/references/skill_07_sse_streaming.md:110-138].

Sources: [agentic/ds-sop-skills/deepstream-sop/references/skill_07_sse_streaming.md:1-138]()

---

# Page: DeepStream Pipeline and Triton Integration

# DeepStream Pipeline and Triton Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentic/ds-sop-skills/deepstream-sop/configs/nvds_inference_template.txt](agentic/ds-sop-skills/deepstream-sop/configs/nvds_inference_template.txt)
- [agentic/ds-sop-skills/deepstream-sop/configs/nvds_preprocess_template.txt](agentic/ds-sop-skills/deepstream-sop/configs/nvds_preprocess_template.txt)
- [agentic/ds-sop-skills/deepstream-sop/references/Makefile_custom_postprocess_reference](agentic/ds-sop-skills/deepstream-sop/references/Makefile_custom_postprocess_reference)
- [agentic/ds-sop-skills/deepstream-sop/references/export_ddm_to_tensorrt_reference.py](agentic/ds-sop-skills/deepstream-sop/references/export_ddm_to_tensorrt_reference.py)
- [agentic/ds-sop-skills/deepstream-sop/references/nvds_custom_postprocess_tensor_reference.cpp](agentic/ds-sop-skills/deepstream-sop/references/nvds_custom_postprocess_tensor_reference.cpp)
- [agentic/ds-sop-skills/deepstream-sop/references/skill_03_deepstream_pipeline.md](agentic/ds-sop-skills/deepstream-sop/references/skill_03_deepstream_pipeline.md)
- [agentic/ds-sop-skills/deepstream-sop/references/skill_04_config_templates.md](agentic/ds-sop-skills/deepstream-sop/references/skill_04_config_templates.md)
- [agentic/ds-sop-skills/deepstream-sop/references/skill_05_triton_ddm_model.md](agentic/ds-sop-skills/deepstream-sop/references/skill_05_triton_ddm_model.md)
- [agentic/ds-sop-skills/deepstream-sop/references/skill_05b_custom_postprocess.md](agentic/ds-sop-skills/deepstream-sop/references/skill_05b_custom_postprocess.md)
- [agentic/ds-sop-skills/deepstream-sop/references/triton_config_template.pbtxt](agentic/ds-sop-skills/deepstream-sop/references/triton_config_template.pbtxt)
- [agentic/ds-sop-skills/deepstream-sop/references/triton_model_reference.py](agentic/ds-sop-skills/deepstream-sop/references/triton_model_reference.py)

</details>



## Purpose and Scope

This page details the implementation of Stage 1 of the real-time inference microservice: the DeepStream video analytics pipeline (`ds_3d_action_pipeline.py`), NVDS preprocessor and inference configurations, the Triton CAPI model repository for Generic Event Boundary Detection (GEBD) using DDM-Net, the custom C++ postprocessing plugin (`libnvds_custom_postprocess_tensor.so`), and the TensorRT export workflow.

Sources: [`agentic/ds-sop-skills/deepstream-sop/references/skill_03_deepstream_pipeline.md:1-50`]()

---

## 1. DeepStream 3D Action Pipeline Architecture

The DeepStream pipeline ingests video streams (file, RTSP, or Basler GigE cameras via `pylonsrc`), batching frames through `nvstreammux` and branching into feature extraction and temporal inference branches.

```mermaid
graph TD
    subgraph "Pipeline Sources"
        File["nvurisrcbin (file://)"]
        RTSP["nvurisrcbin (rtsp://)"]
        Cam["pylonsrc (camera://)"]
    end

    Mux["nvstreammux (MUX_ORIGINAL_RESOLUTION)"] --> Tee["tee1 (Shared Fanout)"]

    Tee -->|"uniform_chunk == False"| Q1["queue1"]
    Q1 --> Pre["nvdspreprocess (libnvds_custom_sequence_preprocess.so)"]
    Pre --> Inf["nvinferserver (Triton CAPI + ddm)"]
    Inf --> Q2["queue2"] --> Fake["fakesink"]
    Inf --> Parser["InferenceOutputTensorParser"] --> ScoreQ["score_queue (boundary scores)"]

    Tee --> Q3["queue3"] --> Conv["nvvideoconvert"] --> Caps["capsfilter (NVMM, RGB)"] --> App["appsink"]
    App --> Retriever["DecodedFrameRetriever (Zero-copy DLPack)"] --> FrameQ["frame_queue (VLM Stage 3)"]

    File --> Mux
    RTSP --> Mux
    Cam --> Mux
```
*Diagram 1: DeepStream Pipeline Entity Mapping and Data Flow (`create_inference_pipeline`)*

Sources: [`agentic/ds-sop-skills/deepstream-sop/references/skill_03_deepstream_pipeline.md:10-78`]()

---

## 2. NVDS Preprocessor and Inference Configurations

The preprocessing and inference configurations define how raw frames are transformed into 5D temporal tensors suitable for 3D action detectors like DDM-Net.

### Temporal Window Parameters
The sliding window size (`SLIDING_WINDOWS_SIZE`) is calculated dynamically based on checkpoint context requirements and runtime batch grouping:
$$\text{SLIDING\_WINDOWS\_SIZE} = 2 \times \text{FRAMES\_PER\_SIDE} + \text{SEQUENCE\_BATCH}$$

* `FRAMES_PER_SIDE`: Checkpoint-bound temporal half-context (default: `5`).
* `SEQUENCE_BATCH`: Runtime stride and center-frame grouping (default: `8`).

### Config Templates
* Preprocessor configuration template: [`agentic/ds-sop-skills/deepstream-sop/configs/nvds_preprocess_template.txt:1-88`]()
* Inference server configuration template: [`agentic/ds-sop-skills/deepstream-sop/configs/nvds_inference_template.txt:1-72`](). This configuration leverages Triton CAPI (`model_repo` block) for in-process execution without a standalone Triton server daemon.

Sources: [`agentic/ds-sop-skills/deepstream-sop/configs/nvds_preprocess_template.txt:1-88`]() [`agentic/ds-sop-skills/deepstream-sop/configs/nvds_inference_template.txt:1-72`]() [`agentic/ds-sop-skills/deepstream-sop/references/skill_04_config_templates.md:1-168`]()

---

## 3. Triton CAPI and DDM Model Repository

The Triton model repository hosts the `ddm` model using the Triton Python backend. 

```mermaid
graph TD
    subgraph "Triton CAPI Execution Context"
        Input["Tensor [B, C, T, H, W] from nvdspreprocess"] --> ModelPy["TritonPythonModel.execute() (model.py)"]
        ModelPy --> Permute["Permute to [B, T, C, H, W]"]
        Permute --> Split["Split into overlapping windows (size 11, stride 1)"]
        Split --> DDMNet["load_ddm_net_model() (ddm_net.py)"]
        DDMNet --> Softmax["F.softmax(dim=1)[:, 1]"]
        Softmax --> Output["Per-frame Boundary Score Vector"]
    end
```
*Diagram 2: Triton Python Backend Execution Flow (`TritonPythonModel`)*

### Key Components
* **Model Configuration**: `config.pbtxt` defines dynamic sequence lengths (`dims: [3, -1, H, W]`) allowing `model.py` to handle sliding-window sub-batching internally. See [`agentic/ds-sop-skills/deepstream-sop/references/triton_config_template.pbtxt:1-58`]().
* **Python Backend Engine**: `triton_model_reference.py` implements `DDMTensorRTEngine` which coordinates zero-copy tensor sharing via DLPack and manages per-thread execution contexts (`_get_thread_state()`) for thread-safe TensorRT inference. See [`agentic/ds-sop-skills/deepstream-sop/references/triton_model_reference.py:1-157`]().

Sources: [`agentic/ds-sop-skills/deepstream-sop/references/skill_05_triton_ddm_model.md:1-156`]() [`agentic/ds-sop-skills/deepstream-sop/references/triton_config_template.pbtxt:1-58`]() [`agentic/ds-sop-skills/deepstream-sop/references/triton_model_reference.py:1-157`]()

---

## 4. Custom C++ Postprocess Plugin

To bridge raw inference tensors back into DeepStream metadata structures, a custom C++ postprocessor (`libnvds_custom_postprocess_tensor.so`) is compiled from source.

### IOptions API Method Mapping
When implementing `NvInferServerCustomProcess::extraInputProcess` and `inferenceDone`, developers must use exact type-safe accessor methods to avoid template deduction errors:

| Data to Retrieve | `IOptions` Method | Signature / Target Type |
| :--- | :--- | :--- |
| `GstBuffer*` | `getObj()` | `getObj(OPTION_NVDS_GST_BUFFER, gstBuf)` |
| `NvBufSurface*` | `getObj()` | `getObj(OPTION_NVDS_BUF_SURFACE, bufSurf)` |
| `NvDsBatchMeta*` | `getObj()` | `getObj(OPTION_NVDS_BATCH_META, batchMeta)` |
| `std::vector<NvDsFrameMeta*>` | `getValueArray()` | `getValueArray(OPTION_NVDS_FRAME_META_LIST, list)` |
| `int64_t` | `getInt()` | `getInt(OPTION_NVDS_UNIQUE_ID, uniqueId)` |

Sources: [`agentic/ds-sop-skills/deepstream-sop/references/skill_05b_custom_postprocess.md:1-108`]() [`agentic/ds-sop-skills/deepstream-sop/references/nvds_custom_postprocess_tensor_reference.cpp:1-198`]() [`agentic/ds-sop-skills/deepstream-sop/references/Makefile_custom_postprocess_reference:1-46`]()

---

## 5. TensorRT Model Export Workflow

The DDM-Net model can be exported from PyTorch Lightning checkpoints (`.ckpt`) to optimized TensorRT engines (`.engine`) via `export_ddm_to_tensorrt_reference.py`.

```mermaid
graph LR
    Ckpt[".ckpt PyTorch Lightning Checkpoint"] --> Wrapper["DDMWrapper (extracts results[-1])"]
    Wrapper --> ONNX["ONNX Intermediate Representation"]
    ONNX --> TRT["TensorRT Engine (Fixed Batch Size B, FP16/BF16)"]
```
*Diagram 3: DDM Model Export Pipeline*

### Export Implementation Details
* **DDMWrapper**: Discards intermediate scale outputs, returning only final-stage logits (`results[-1]`) with shape `(B, num_classes)`. Softmax is deferred to runtime to preserve precision during export. See [`agentic/ds-sop-skills/deepstream-sop/references/export_ddm_to_tensorrt_reference.py:84-104`]()
* **Checkpoint Loading**: Leverages `torch.serialization.safe_globals` for secure state-dictionary deserialization across PyTorch versions. See [`agentic/ds-sop-skills/deepstream-sop/references/export_ddm_to_tensorrt_reference.py:110-176`]()

Sources: [`agentic/ds-sop-skills/deepstream-sop/references/export_ddm_to_tensorrt_reference.py:1-176`]()

---

# Page: VLM Inference and Prompting

# VLM Inference and Prompting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentic/ds-sop-skills/deepstream-sop/configs/vlm_prompts.txt](agentic/ds-sop-skills/deepstream-sop/configs/vlm_prompts.txt)
- [agentic/ds-sop-skills/deepstream-sop/references/utils_reference.py](agentic/ds-sop-skills/deepstream-sop/references/utils_reference.py)
- [agentic/ds-sop-skills/deepstream-sop/references/vllm_inference_reference.py](agentic/ds-sop-skills/deepstream-sop/references/vllm_inference_reference.py)

</details>



## Purpose and Scope
This page details the Vision-Language Model (VLM) inference subsystem utilized in the SOP Monitoring Blueprint. It covers the core inference engine implementation (`vllm_inference.py`), client communication wrappers (`vlm_inference_client.py`), runtime prompt templating via `vlm_prompts.txt`, and critical hyperparameter tuning variables such as `VLM_FPS`, `VLM_MAX_PIXELS`, and memory utilization flags. The target models include NVIDIA Cosmos Reason and Qwen-VL architectures deployed via vLLM's asynchronous engine.

---

## 1. VLM Pipeline Architecture: Natural Language Space to Code Entity Space

The following diagram bridges the conceptual data flow of prompt definitions and video frame inputs to the physical code entities executing within the VLM inference module.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language & Config Space"]
        A["SOP Action Definitions"] -->|Injected into| B["vlm_prompts.txt"]
        C["Video Frame Sequence"] -->|Sampled at| D["VLM_FPS Configuration"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        B -->|"Loaded by"| E["VLLMInference._load_model\nagentic/ds-sop-skills/deepstream-sop/references/vllm_inference_reference.py:152-153"]
        D -->|"Applied via"| F["AsyncEngineArgs\nagentic/ds-sop-skills/deepstream-sop/references/vllm_inference_reference.py:153"]
        C -->|"Processed by"| G["SafeThreadEventLoop\nagentic/ds-sop-skills/deepstream-sop/references/utils_reference.py:97"]
        E -->|Initializes| H["AsyncLLMEngine\nagentic/ds-sop-skills/deepstream-sop/references/vllm_inference_reference.py:37"]
        F -->|Configures| H
    end

    classDef default stroke:#000,fill:none;
```
*Sources: `agentic/ds-sop-skills/deepstream-sop/configs/vlm_prompts.txt:1-29` [agentic/ds-sop-skills/deepstream-sop/configs/vlm_prompts.txt:1-28](), `agentic/ds-sop-skills/deepstream-sop/references/utils_reference.py:97-131` [agentic/ds-sop-skills/deepstream-sop/references/utils_reference.py:97-131](), `agentic/ds-sop-skills/deepstream-sop/references/vllm_inference_reference.py:36-153` [agentic/ds-sop-skills/deepstream-sop/references/vllm_inference_reference.py:36-153]()*

---

## 2. VLM Inference Engine (`vllm_inference.py`)

The inference engine manages the lifecycle of the VLM backend using vLLM (`vllm.engine.async_llm_engine.AsyncLLMEngine`). The primary class handling this operation is `VLLMInference`.

### Core Initialization and Configuration
The `VLLMInference.__init__` method sets up an isolated asynchronous thread loop via `SafeThreadEventLoop` to ensure that model execution callbacks do not block the primary DeepStream or FastAPI pipeline threads [agentic/ds-sop-skills/deepstream-sop/references/vllm_inference_reference.py:93-102](). 

It reads several global environment variables to control memory and model parameters:
* `VLLM_GPU_MEMORY_UTILIZATION`: Controls fraction of GPU memory allocated to vLLM (default `0.3`) [agentic/ds-sop-skills/deepstream-sop/references/vllm_inference_reference.py:53]().
* `VLLM_MAX_MODEL_LEN`: Sets maximum sequence length (default `20480`) [agentic/ds-sop-skills/deepstream-sop/references/vllm_inference_reference.py:54]().
* `VLLM_MAX_NUM_SEQS`: Maximum concurrent sequences handled by the engine (default `16`) [agentic/ds-sop-skills/deepstream-sop/references/vllm_inference_reference.py:55]().

```mermaid
graph TD
    subgraph ExecutionLifecycle["Execution Lifecycle & Threading"]
        I["Client Request"] --> J["SafeThreadEventLoop.run_coroutine_threadsafe\nagentic/ds-sop-skills/deepstream-sop/references/utils_reference.py:118"]
        J --> K["AsyncLLMEngine.generate\nagentic/ds-sop-skills/deepstream-sop/references/vllm_inference_reference.py:37"]
        K --> L["TimeMeasure Context\nagentic/ds-sop-skills/deepstream-sop/references/utils_reference.py:38"]
        L --> M["Model Token Output"]
    end

    classDef default stroke:#000,fill:none;
```
*Sources: `agentic/ds-sop-skills/deepstream-sop/references/utils_reference.py:38-120` [agentic/ds-sop-skills/deepstream-sop/references/utils_reference.py:38-120](), `agentic/ds-sop-skills/deepstream-sop/references/vllm_inference_reference.py:37-115` [agentic/ds-sop-skills/deepstream-sop/references/vllm_inference_reference.py:37-115]()*

### Accuracy Guard Validation
To prevent severe accuracy degradation caused by mismatched preprocessing parameters between training and inference, `VLLMInference.__init__` features an accuracy guard check [agentic/ds-sop-skills/deepstream-sop/references/vllm_inference_reference.py:117-131](). If all pixel/frame bounds (`VLM_MAX_PIXELS`, `VLM_MAX_FRAMES`, `VLM_MAX_TOTAL_PIXELS`, `VLM_RESIZED_HEIGHT`, `VLM_RESIZED_WIDTH`) are left unset (`0`), the engine logs a warning alerting operators that the model will fall back to implicit defaults that likely diverge from training configurations [agentic/ds-sop-skills/deepstream-sop/references/vllm_inference_reference.py:122-131]().

Sources: `agentic/ds-sop-skills/deepstream-sop/references/vllm_inference_reference.py:53-153` [agentic/ds-sop-skills/deepstream-sop/references/vllm_inference_reference.py:53-153]()

---

## 3. Prompt Engineering and Templates (`vlm_prompts.txt`)

The VLM relies on structured system and user prompts to classify action chunks captured from the assembly line. The template file `vlm_prompts.txt` defines these separation boundaries [agentic/ds-sop-skills/deepstream-sop/configs/vlm_prompts.txt:1-28]().

### Prompt Structure
1. **System Prompt**: Establishes the role of the model as an expert industrial process analyst specializing in Standard Operating Procedures (SOPs) [agentic/ds-sop-skills/deepstream-sop/configs/vlm_prompts.txt:4-10]().
2. **Action List**: Injected dynamically at runtime from `actions.json`. Enumerates valid assembly steps (e.g., fan installations, power supply placement, cover locking) and an explicit fallback category for non-SOP actions [agentic/ds-sop-skills/deepstream-sop/configs/vlm_prompts.txt:12-22]().
3. **User Prompt Template**: Instructs the model to analyze input frames against `{action_list}` and return exclusively the matching action string without extraneous text [agentic/ds-sop-skills/deepstream-sop/configs/vlm_prompts.txt:24-28]().

```
# Example Prompt Fragment (agentic/ds-sop-skills/deepstream-sop/configs/vlm_prompts.txt)
System: You are an expert industrial process analyst specializing in Standard Operating Procedures (SOP)...
User: Based on the video frames provided, identify which ONE of the following actions is being performed:
{action_list}
Respond with only the action label...
```

Sources: `agentic/ds-sop-skills/deepstream-sop/configs/vlm_prompts.txt:1-29` [agentic/ds-sop-skills/deepstream-sop/configs/vlm_prompts.txt:1-28]()

---

## 4. Hyperparameter Tuning (`VLM_FPS` and `VLM_MAX_PIXELS`)

To balance throughput, GPU memory usage, and inference accuracy, several environment variables control frame ingestion and tensor sizing:

* `VLM_FPS`: Determines the temporal sampling frequency of video chunks sent to the VLM (default `8.0` frames per second) [agentic/ds-sop-skills/deepstream-sop/references/vllm_inference_reference.py:59](). Higher values capture fine-grained motions but increase token length and latency.
* `VLM_MAX_PIXELS`: Caps the spatial resolution of individual frames to manage vision encoder memory consumption (default `0`, meaning model default) [agentic/ds-sop-skills/deepstream-sop/references/vllm_inference_reference.py:60]().
* `VLM_MAX_FRAMES`: Limits total frames per inference call (default `0`) [agentic/ds-sop-skills/deepstream-sop/references/vllm_inference_reference.py:61]().
* `VLM_MAX_TOTAL_PIXELS`: Restricts aggregate pixel budget across all frames in a video sequence clip (default `0`) [agentic/ds-sop-skills/deepstream-sop/references/vllm_inference_reference.py:62]().
* `VLM_RESIZED_HEIGHT` / `VLM_RESIZED_WIDTH`: Forces deterministic frame resizing dimensions if set greater than `0` [agentic/ds-sop-skills/deepstream-sop/references/vllm_inference_reference.py:63-64]().

Tuning these parameters correctly ensures that token counts remain within the bounds defined by `VIDEO_MIN_TOKEN_NUM` (`128`) and `VIDEO_MAX_TOKEN_NUM` (`768`), avoiding out-of-memory errors or context truncation [agentic/ds-sop-skills/deepstream-sop/references/vllm_inference_reference.py:71-72]().

Sources: `agentic/ds-sop-skills/deepstream-sop/references/vllm_inference_reference.py:57-74` [agentic/ds-sop-skills/deepstream-sop/references/vllm_inference_reference.py:57-74]()

---

## 5. Client Wrapper and Asynchronous Interaction (`vlm_inference_client.py`)

The inference client handles communication between external microservice requesters and the `VLLMInference` engine. It wraps raw tensor frames and prompt payloads into standardized asynchronous requests, manages response parsing, and tracks execution latency using `TimeMeasure` utility blocks [agentic/ds-sop-skills/deepstream-sop/references/utils_reference.py:38-95]().

Sources: `agentic/ds-sop-skills/deepstream-sop/references/utils_reference.py:38-95` [agentic/ds-sop-skills/deepstream-sop/references/utils_reference.py:38-95](), `agentic/ds-sop-skills/deepstream-sop/references/vllm_inference_reference.py:93-153` [agentic/ds-sop-skills/deepstream-sop/references/vllm_inference_reference.py:93-153]()

---

# Page: SOP Compliance Checking

# SOP Compliance Checking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentic/ds-sop-skills/deepstream-sop/configs/actions.json](agentic/ds-sop-skills/deepstream-sop/configs/actions.json)
- [agentic/ds-sop-skills/deepstream-sop/references/missing_number_detector_reference.py](agentic/ds-sop-skills/deepstream-sop/references/missing_number_detector_reference.py)
- [agentic/ds-sop-skills/deepstream-sop/references/skill_06b_sop_checker.md](agentic/ds-sop-skills/deepstream-sop/references/skill_06b_sop_checker.md)
- [agentic/ds-sop-skills/deepstream-sop/references/sop_step_checker_reference.py](agentic/ds-sop-skills/deepstream-sop/references/sop_step_checker_reference.py)

</details>



## Purpose and Scope
This section details the SOP (Standard Operating Procedure) compliance checking subsystem within the SOP Inference Blueprint (`sop-inference-bp`). The subsystem bridges raw video action classifications (derived from VLM and temporal action detection) with formal process definitions. It validates whether execution sequences conform to expected chronological orders, detects missing steps, identifies out-of-order execution, and manages multi-chunk streaming sessions using stateful caches.

The primary components covered are `missing_number_detector.py` [agentic/ds-sop-skills/deepstream-sop/references/missing_number_detector_reference.py:1-540] and `sop_step_checker.py` [agentic/ds-sop-skills/deepstream-sop/references/sop_step_checker_reference.py:1-285], governed by the `actions.json` schema configuration [agentic/ds-sop-skills/deepstream-sop/configs/actions.json:1-17].

Sources: [agentic/ds-sop-skills/deepstream-sop/configs/actions.json:1-17](), [agentic/ds-sop-skills/deepstream-sop/references/missing_number_detector_reference.py:1-539](), [agentic/ds-sop-skills/deepstream-sop/references/sop_step_checker_reference.py:1-284]()

---

## Actions Schema and Configuration (`actions.json`)

The SOP compliance workflow relies on `actions.json` to define the discrete steps of a procedure and specify which steps can be skipped [agentic/ds-sop-skills/deepstream-sop/configs/actions.json:1-17]. 

### Schema Definition
The JSON structure contains two primary arrays:
- `actions`: An ordered list of string descriptions formatted with 1-based index prefixes (e.g., `"(1) installing the first fan..."`). The final index typically represents a fallback or out-of-SOP action category [agentic/ds-sop-skills/deepstream-sop/configs/actions.json:2-13].
- `actions_can_be_skipped`: A list of action descriptions that are permitted to be omitted during a execution cycle without triggering a missing-step violation [agentic/ds-sop-skills/deepstream-sop/configs/actions.json:14-16].

```json
{
    "actions": [
        "(1) installing the first fan...",
        "(10) doing action not belong to the defined SOP"
    ],
    "actions_can_be_skipped": [
        "(10) doing action not belong to the defined SOP"
    ]
}
```

Sources: [agentic/ds-sop-skills/deepstream-sop/configs/actions.json:1-17]()

---

## Missing Number and Mis-Order Detector (`missing_number_detector.py`)

The `MissingNumberDetector` class implements the algorithmic engine responsible for tracking repeating action cycles (`1, 2, ..., N`) in real-time streaming data [agentic/ds-sop-skills/deepstream-sop/references/missing_number_detector_reference.py:32-42].

### Key Data Structures and State Tracking
Initialized with parameter `N` (total required steps after filtering out skippables) and an `index_to_action_number` mapping, the detector maintains internal state variables [agentic/ds-sop-skills/deepstream-sop/references/missing_number_detector_reference.py:44-85]:
- `self.seen_in_cycle`: A `set` tracking action indices observed in the current cycle [agentic/ds-sop-skills/deepstream-sop/references/missing_number_detector_reference.py:71].
- `self.expected_next`: An integer pointing to the next expected step index [agentic/ds-sop-skills/deepstream-sop/references/missing_number_detector_reference.py:73].
- `self.highest_seen_in_order`: Tracks the highest correctly ordered index seen so far [agentic/ds-sop-skills/deepstream-sop/references/missing_number_detector_reference.py:74].
- `self.current_cycle`: A 0-based cycle counter [agentic/ds-sop-skills/deepstream-sop/references/missing_number_detector_reference.py:70].

### Detection Logic
1. **Cycle Boundary Triggering**: A new cycle begins when duplicate action numbers appear after sufficient progress (`len(seen_in_cycle) >= N * cycle_completion_threshold`) or when a low index occurs after observing high indices (`number <= N * cycle_boundary_threshold_low` and `max_seen >= N * cycle_boundary_threshold_high`) [agentic/ds-sop-skills/deepstream-sop/references/missing_number_detector_reference.py:149-166].
2. **Mis-Order Detection**: An action is flagged as mis-ordered if it is absent from `seen_in_cycle`, strictly less than `expected_next`, and less than or equal to `highest_seen_in_order` [agentic/ds-sop-skills/deepstream-sop/references/missing_number_detector_reference.py:133-145].

Diagram: State Transition and Compliance Check Flow
```mermaid
graph TD
    Start["MissingNumberDetector.process_number"] --> CheckIndex["Lookup action_number in action_number_to_index"]
    CheckIndex --> ValidRange{"Valid Range 1-N?"}
    ValidRange -- "No" --> ReturnError["Return Error Dict"]
    ValidRange -- "Yes" --> CheckDuplicate{"number in seen_in_cycle?"}
    CheckDuplicate -- "Yes" --> CheckRestart["Evaluate Cycle Boundary Conditions"]
    CheckDuplicate -- "No" --> CheckMisorder{"number < expected_next AND number <= highest_seen_in_order?"}
    CheckMisorder -- "Yes" --> RecordMisorder["Add to misordered_numbers"]
    CheckMisorder -- "No" --> UpdateState["Update seen_in_cycle and expected_next"]
    CheckRestart --> IsNewCycle{"Trigger New Cycle?"}
    IsNewCycle -- "Yes" --> CompleteCycle["_complete_cycle() / Flush Missing Steps"]
    IsNewCycle -- "No" --> ContinueCycle["Continue Current Cycle Processing"]
```
Sources: [agentic/ds-sop-skills/deepstream-sop/references/missing_number_detector_reference.py:32-178]()

---

## SOP Step Checker and Cache (`sop_step_checker.py`)

`sop_step_checker.py` wraps `MissingNumberDetector` with request/response dataclasses, a robust text parser, and a UUID-keyed cache for multi-chunk streaming sessions [agentic/ds-sop-skills/deepstream-sop/references/sop_step_checker_reference.py:42-165].

### Dataclasses and Parsing
- `SopCheckerRequest`: Encapsulates `action_json`, `vlm_output`, `keep_alive`, `checker_id`, and detector float thresholds [agentic/ds-sop-skills/deepstream-sop/references/sop_step_checker_reference.py:42-60].
- `SopCheckerResponse`: Returns request status, detected missing/misordered actions, and cycle summaries [agentic/ds-sop-skills/deepstream-sop/references/sop_step_checker_reference.py:62-79].
- `read_sop_steps(content: str) -> list[str]`: Scans raw VLM text strings character-by-character to extract formatted step tokens `(N) description text` while tolerating multi-line descriptions [agentic/ds-sop-skills/deepstream-sop/references/sop_step_checker_reference.py:81-131].

### Stateful Session Management (`SopCheckerCache`)
`SopCheckerCache` manages active checkers in memory via `self._CHECKER_CACHE` [agentic/ds-sop-skills/deepstream-sop/references/sop_step_checker_reference.py:133-165]. 
- When `checker_id == "*"`, a new instance of `MissingNumberDetector` is initialized, mapping indices while stripping skippable actions [agentic/ds-sop-skills/deepstream-sop/references/sop_step_checker_reference.py:188-195].
- Subsequent requests use the returned UUID string to resume state across streaming chunks.

Diagram: Request Lifecycle and Caching Architecture
```mermaid
graph TD
    IncomingReq["API Request to ds_sop_process.py"] --> CallCache["SopCheckerCache.process_sop_check"]
    CallCache --> CheckID{"checker_id == '*'?"}
    CheckID -- "Yes" --> InitNew["Parse actions.json & Instantiate MissingNumberDetector"]
    CheckID -- "No" --> LoadCache["Load Checker from self._CHECKER_CACHE"]
    InitNew --> ParseVLM["read_sop_steps(vlm_output)"]
    LoadCache --> ParseVLM
    ParseVLM --> ProcessLoops["Iterate and Call MissingNumberDetector.process_number"]
    ProcessLoops --> CheckKeepAlive{"keep_alive == True?"}
    CheckKeepAlive -- "Yes" --> SaveCache["SopCheckerCache.save_checker & Return UUID"]
    CheckKeepAlive -- "No" --> Finalize["finalize_processing() & Cleanup Cache"]
    SaveCache --> ReturnResp["Return SopCheckerResponse"]
    Finalize --> ReturnResp
```
Sources: [agentic/ds-sop-skills/deepstream-sop/references/sop_step_checker_reference.py:42-195]()

---

# Page: Camera, Streaming Output and Messaging

# Camera, Streaming Output and Messaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentic/ds-sop-skills/deepstream-sop/references/Emulation_0815-0000.pfs](agentic/ds-sop-skills/deepstream-sop/references/Emulation_0815-0000.pfs)
- [agentic/ds-sop-skills/deepstream-sop/references/ext.proto](agentic/ds-sop-skills/deepstream-sop/references/ext.proto)
- [agentic/ds-sop-skills/deepstream-sop/references/ext_pb2_reference.py](agentic/ds-sop-skills/deepstream-sop/references/ext_pb2_reference.py)
- [agentic/ds-sop-skills/deepstream-sop/references/messager_reference.py](agentic/ds-sop-skills/deepstream-sop/references/messager_reference.py)
- [agentic/ds-sop-skills/deepstream-sop/references/nv.proto](agentic/ds-sop-skills/deepstream-sop/references/nv.proto)
- [agentic/ds-sop-skills/deepstream-sop/references/nv_pb2_reference.py](agentic/ds-sop-skills/deepstream-sop/references/nv_pb2_reference.py)
- [agentic/ds-sop-skills/deepstream-sop/references/protos_init_reference.py](agentic/ds-sop-skills/deepstream-sop/references/protos_init_reference.py)
- [agentic/ds-sop-skills/deepstream-sop/references/skill_08_basler_camera.md](agentic/ds-sop-skills/deepstream-sop/references/skill_08_basler_camera.md)
- [agentic/ds-sop-skills/deepstream-sop/references/skill_16_message_schema.md](agentic/ds-sop-skills/deepstream-sop/references/skill_16_message_schema.md)
- [agentic/ds-sop-skills/deepstream-sop/references/skill_18_rtsp_streaming_output.md](agentic/ds-sop-skills/deepstream-sop/references/skill_18_rtsp_streaming_output.md)

</details>



## Purpose and Scope
This section covers the input ingestion mechanisms for industrial cameras (specifically Basler GigE cameras via `pylonsrc` and `.pfs` parameter persistence files), optional real-time RTSP stream re-encoding output using hardware or software encoders (`SW_ENCODER`), and Kafka event publishing via `messager.py` supporting both JSON and NVIDIA VisionLLM Protobuf schemas (`NvProtoSchema`).

---

## 1. Basler Camera Input and Configuration (`pylonsrc` & `.pfs`)

The SOP Inference Blueprint supports live video ingestion from physical Basler GigE industrial cameras as well as emulated camera streams [agentic/ds-sop-skills/deepstream-sop/references/skill_08_basler_camera.md:1-6](). 

### Physical vs. Emulated Cameras
- **Physical Camera (e.g., Serial `40748152`)**: Persistence configuration (`.pfs`) is optional. The camera initializes using its on-device defaults [agentic/ds-sop-skills/deepstream-sop/references/skill_08_basler_camera.md:17-19]().
- **Emulated Camera (Serial `0815-0000`)**: Requires `PYLON_CAMEMU=1` in the service environment and utilizes `Emulation_0815-0000.pfs` configured for `PixelFormat=RGB8Packed` [agentic/ds-sop-skills/deepstream-sop/references/skill_08_basler_camera.md:53-58]().

### Pylon Persistence File (`.pfs`) Configuration
The `.pfs` file defines camera device properties such as resolution, pixel format, exposure, and simulation image directory paths [agentic/ds-sop-skills/deepstream-sop/references/Emulation_0815-0000.pfs:1-30]():

```ini
GainRaw	192
Gain	0.000e+00
GainAuto	Off
Width	1280
Height	720
PixelFormat	RGB8Packed
ImageFilename	./streams/simulation
ImageFileMode	On
ExposureTimeAbs	10000
AcquisitionMode	Continuous
```

### Latency vs. Classification Tradeoff
When configuring live inputs via API requests, the `max_length_sec` chunking option dictates the tradeoff between system responsiveness and action classification accuracy [agentic/ds-sop-skills/deepstream-sop/references/skill_08_basler_camera.md:21-29]():
- **Low First-Chunk Latency**: Use a small `max_length_sec` (e.g., $\le 2.0$ seconds) for rapid UI feedback and demo responsiveness.
- **Sensing Action Boundaries**: Use action-length chunks (e.g., $15.0$ seconds) with DDM segmentation (`threshold ~0.8`) to ensure the VLM receives enough context to classify complex SOP steps correctly.

```mermaid
graph TD
    subcode["Natural Language / API Request"]
    InputConfig["input_camera configuration\nserial: 0815-0000 / 40748152"] --> PylonSrc["pylonsrc GStreamer Plugin"]
    PylonSrc --> PFSConfig["Emulation_0815-0000.pfs\nPixelFormat=RGB8Packed"]
    PFSConfig --> EmulationDir["streams/simulation\nPNG Frame Buffer"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class InputConfig,PylonSrc,PFSConfig,EmulationDir default;
```
*Figure 3.5.1: Basler camera ingestion pipeline linking input configs to the `pylonsrc` emulation layer.*

Sources: 
- `agentic/ds-sop-skills/deepstream-sop/references/skill_08_basler_camera.md:1-142`
- `agentic/ds-sop-skills/deepstream-sop/references/Emulation_0815-0000.pfs:1-103`

---

## 2. RTSP Streaming Output and Pipeline Tapping

RTSP streaming output is an optional, opt-in feature used to re-stream the decoded input video over RTSP in parallel with the inference pipeline [agentic/ds-sop-skills/deepstream-sop/references/skill_18_rtsp_streaming_output.md:1-38]().

### Pipeline Topology & Tapping
The RTSP branch taps into the existing `tee1` element without disrupting the inference branch (`DDM` → `VLM` → `SOP checker`) [agentic/ds-sop-skills/deepstream-sop/references/skill_18_rtsp_streaming_output.md:34-39]().

```mermaid
graph LR
    Source["Source"] --> Mux["mux"]
    Mux --> Tee1["tee1"]
    
    Tee1 --> Q1["queue1"] --> Preprocess["preprocess_3d"] --> Infer["inferencer"]
    Tee1 --> QRTSP["queue_rtsp\n(leaky=2, max-size=2)"] --> Convert["nvvideoconvert"] --> Caps["caps_rtsp"] --> Enc["enc_rtsp"] --> Pay["pay_rtsp"] --> UDPSink["udpsink"] --> RTSPServer["GstRtspServer\n(rtsp://127.0.0.1:port)"]
    Tee1 --> Q3["queue3"] --> FrameConv["frame_converter"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class Source,Mux,Tee1,Q1,Preprocess,Infer,QRTSP,Convert,Caps,Enc,Pay,UDPSink,RTSPServer,Q3,FrameConv default;
```
*Figure 3.5.2: GStreamer pipeline topology demonstrating the `tee1` tap into the RTSP re-streaming server.*

### Critical Rules for RTSP Output
1. **`RTSP_LEAKY_QUEUE_TINY`**: The RTSP queue must be configured as `leaky=2` (drop oldest) with a tiny capacity (`max-size-buffers=2`) to prevent slow RTSP consumers from backpressuring `tee1` and starving the inference pipeline [agentic/ds-sop-skills/deepstream-sop/references/skill_18_rtsp_streaming_output.md:74-81]().
2. **`RTSP_KEYINT_MAX_30`**: The H.264 encoder must enforce `key-int-max=30` and `bframes=0` to ensure mid-stream connecting clients and VMS recorders can negotiate SDP and extract clips without stalling [agentic/ds-sop-skills/deepstream-sop/references/skill_18_rtsp_streaming_output.md:91-98]().
3. **`RTSP_ENCODER_FALLBACK`**: Controlled by `SW_ENCODER=true` (preferring `x264enc`, `avenc_h264`, or falling back to `jpegenc` / `rtpjpegpay`) or `SW_ENCODER=false` (using `nvv4l2h264enc` on NVMM frames) [agentic/ds-sop-skills/deepstream-sop/references/skill_18_rtsp_streaming_output.md:106-111]().

Sources:
- `agentic/ds-sop-skills/deepstream-sop/references/skill_18_rtsp_streaming_output.md:1-132`

---

## 3. Kafka Messaging & Protobuf Schema (`messager.py`)

The microservice publishes processed chunk metadata and action evaluation results to Kafka using `messager.py` [agentic/ds-sop-skills/deepstream-sop/references/messager_reference.py:16-27](). Two serialization schemas are supported via the `SOP_MESSAGING_SCHEMA` environment variable [agentic/ds-sop-skills/deepstream-sop/references/skill_16_message_schema.md:8-17]().

### Message Schema Comparison

| Schema Name | Serialization Format | Target Use Case |
| :--- | :--- | :--- |
| `JSON` (default) | Plain JSON (`json.dumps`) | Standalone debugging, flat schema compatibility with Kibana / Elasticsearch [agentic/ds-sop-skills/deepstream-sop/references/skill_16_message_schema.md:15-16]() |
| `NvProtoSchema` | Protobuf (`nv.VisionLLM`) | Integration with NVIDIA Metropolis and VSS analytics pipelines [agentic/ds-sop-skills/deepstream-sop/references/skill_16_message_schema.md:16]() |

### Core Producer Classes and Mapping
The messaging module implements a factory function `create_producer()` along with concrete producer classes [agentic/ds-sop-skills/deepstream-sop/references/messager_reference.py:114-187]():

```python
class BaseMessageProducer:
    def __init__(self, kafka_broker: str):
        self._kafka_broker = kafka_broker
        self._producer = None
        
class NvProtoMessageProducer(BaseMessageProducer):
    """Produces chunk metadata as serialized VisionLLM protobuf messages."""
    def produce(self, chunk_info: dict, request_id: Optional[str] = None, topic: str = DEFAULT_TOPIC):
        vision_llm = convert_to_vision_llm(chunk_info)
        value = vision_llm.SerializeToString()
        self._producer.produce(topic, value=value, key=...)

class JSONMessageProducer(BaseMessageProducer):
    """Produces chunk metadata as plain JSON messages."""
    def produce(self, chunk_info: dict, request_id: Optional[str] = None, topic: str = DEFAULT_TOPIC):
        value = json.dumps(chunk_info).encode("utf-8")
        self._producer.produce(topic, value=value, key=...)
```
*[agentic/ds-sop-skills/deepstream-sop/references/messager_reference.py:114-178]()*.

When `NvProtoSchema` is active, `convert_to_vision_llm(data: dict)` maps chunk dictionaries into the NVIDIA `nv_pb2.VisionLLM` schema [agentic/ds-sop-skills/deepstream-sop/references/messager_reference.py:53-107]() defined in `nv.proto` [agentic/ds-sop-skills/deepstream-sop/references/nv.proto:1-22]() and extended by `ext.proto` [agentic/ds-sop-skills/deepstream-sop/references/ext.proto:1-47]().

```mermaid
graph TD
    ChunkDict["Chunk Info Dict\n(chunk_info)"] --> SchemaCheck{SOP_MESSAGING_SCHEMA}
    SchemaCheck -- JSON --> JSONProd["JSONMessageProducer\njson.dumps()"]
    SchemaCheck -- NvProtoSchema --> ProtoMap["convert_to_vision_llm()\nMaps to nv_pb2.VisionLLM"]
    ProtoMap --> ProtoProd["NvProtoMessageProducer\nSerializeToString()"]
    JSONProd --> KafkaBroker["Kafka Broker\n(Default Topic: mdx-vlm-captions)"]
    ProtoProd --> KafkaBroker
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class ChunkDict,SchemaCheck,JSONProd,ProtoMap,ProtoProd,KafkaBroker default;
```
*Figure 3.5.3: Kafka message production data flow showing branching between JSON and Protobuf serialization.*

Sources:
- `agentic/ds-sop-skills/deepstream-sop/references/messager_reference.py:1-187`
- `agentic/ds-sop-skills/deepstream-sop/references/skill_16_message_schema.md:1-199`
- `agentic/ds-sop-skills/deepstream-sop/references/nv.proto:1-30`
- `agentic/ds-sop-skills/deepstream-sop/references/ext.proto:1-47`

---

# Page: Build, Deployment and Configuration

# Build, Deployment and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [agentic/ds-sop-skills/deepstream-sop/references/Dockerfile_reference](agentic/ds-sop-skills/deepstream-sop/references/Dockerfile_reference)
- [agentic/ds-sop-skills/deepstream-sop/references/compose_reference.yaml](agentic/ds-sop-skills/deepstream-sop/references/compose_reference.yaml)
- [agentic/ds-sop-skills/deepstream-sop/references/copy_sources_reference.sh](agentic/ds-sop-skills/deepstream-sop/references/copy_sources_reference.sh)
- [agentic/ds-sop-skills/deepstream-sop/references/skill_09_docker_build_deploy.md](agentic/ds-sop-skills/deepstream-sop/references/skill_09_docker_build_deploy.md)
- [agentic/ds-sop-skills/deepstream-sop/references/skill_11_env_variables.md](agentic/ds-sop-skills/deepstream-sop/references/skill_11_env_variables.md)
- [agentic/ds-sop-skills/deepstream-sop/references/start_server.sh](agentic/ds-sop-skills/deepstream-sop/references/start_server.sh)

</details>



The purpose and scope of this section is to detail the build processes, deployment manifests, environment configuration, binary dependencies (specifically the Basler Pylon SDK bind mount), and container entrypoint scripts for the SOP Inference Microservice (`sop-inference-bp`). 

---

## Dockerfiles, Compose Orchestration, and Source Packaging

The SOP Inference Microservice relies on a multi-stage Docker build pipeline (`Docker.build`) combined with Docker Compose orchestration (`compose.yaml`). 

### Build Pipeline Architecture

```mermaid
graph TD
    subgraph "Build Context"
        A[./binaries/ pylon-tarball] -->|Docker BuildKit Bind Mount| B[Stage: pylon_setup]
        C[Application Sources] -->|docker/copy_sources.sh| D[Stage: final_image]
    end

    subgraph "Multi-Stage Dockerfile"
        E[nvcr.io/nvidia/deepstream:9.0-triton-multiarch] -->|Extract headers| F[ds_dev]
        G[nvcr.io/nvidia/blueprint/vss-engine:2.4.1] -->|Base Engine| H[base]
        H -->|apt install gstreamer / pybind11| B
        B -->|meson / ninja install| I[gst-plugin-pylon]
        F -->|Copy headers| J[Custom C++ Postprocessing]
        I --> D
        J --> D
    end

    style A fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
```
*Diagram 1: Multi-stage build flow for `Docker.build` associating external assets and base images with build outputs [agentic/ds-sop-skills/deepstream-sop/references/Dockerfile_reference]().*

Sources: [agentic/ds-sop-skills/deepstream-sop/references/Dockerfile_reference](), [agentic/ds-sop-skills/deepstream-sop/references/skill_09_docker_build_deploy]()

### Source Packaging via Manifest

Rather than utilizing recursive copying or `rsync`, the container build uses a manifest-driven script `docker/copy_sources.sh` [agentic/ds-sop-skills/deepstream-sop/references/copy_sources_reference.sh]() guided by `package_file_list.txt`. Only explicitly listed Python modules, C++ extensions, and configuration files are transferred into `/opt/nvidia/nvds_sop/` inside the container [agentic/ds-sop-skills/deepstream-sop/references/Dockerfile_reference:135-138]().

Sources: [agentic/ds-sop-skills/deepstream-sop/references/copy_sources_reference.sh](), [agentic/ds-sop-skills/deepstream-sop/references/skill_09_docker_build_deploy]()

---

## Basler Pylon SDK and Binaries Bind Mount

The Basler Pylon SDK is a commercial, license-gated software package required for interfacing with GigE vision cameras via the GStreamer `pylonsrc` plugin [agentic/ds-sop-skills/deepstream-sop/references/Dockerfile_reference:46-50]().

### Constraints and Build Mechanics
1. **No Symlinks**: Docker's BuildKit `--mount=type=bind` does not follow external symlinks, resulting in exit code `23` during archive extraction. The tarball must be a physical file [agentic/ds-sop-skills/deepstream-sop/references/skill_09_docker_build_deploy:132-140]().
2. **Missing File Safeguard**: If `binaries/pylon-25.10.2_linux-x86_64_setup.tar.gz` is omitted from the build context, the build halts immediately unless `ALLOW_PYLON_CDN_DOWNLOAD=1` is passed to accept Basler's license terms via automatic CDN retrieval [agentic/ds-sop-skills/deepstream-sop/references/Dockerfile_reference:60-80]().
3. **Repository Preservation**: The `binaries/` folder is git-ignored except for a `.gitkeep` placeholder to ensure the directory structure exists in fresh clones without committing proprietary binaries [.gitignore:10-13]().

```mermaid
graph TD
    subgraph "Host Environment"
        X[binaries/pylon-25.10.2_linux-x86_64_setup.tar.gz]
    end

    subgraph "Docker BuildKit Execution"
        X -->|--mount=type=bind source=./binaries target=/tmp/pylon_setup| Y{File Exists?}
        Y -->|No & ALLOW_PYLON_CDN_DOWNLOAD=1| Z[Curl Download from Basler CDN]
        Y -->|No & ALLOW_PYLON_CDN_DOWNLOAD=0| ERR[Exit 1: Halt Build]
        Y -->|Yes| EXT[Extract to /opt/pylon]
        Z --> EXT
    end

    style X fill:none,stroke:#000,stroke-width:2px
    style EXT fill:none,stroke:#000,stroke-width:2px
```
*Diagram 2: Pylon SDK build validation flow connecting host binary placement to container runtime environment variables [agentic/ds-sop-skills/deepstream-sop/references/Dockerfile_reference]().*

Sources: [.gitignore](), [agentic/ds-sop-skills/deepstream-sop/references/Dockerfile_reference](), [agentic/ds-sop-skills/deepstream-sop/references/skill_09_docker_build_deploy]()

---

## Server Entrypoint (`start_server.sh`)

The container's execution entrypoint is managed by `start_server.sh` [agentic/ds-sop-skills/deepstream-sop/references/start_server.sh](). This script enforces strict shell error handling (`set -e`) and launches the FastAPI application backend as an executable module:

```bash
#! /bin/bash
set -e
python3 -m nvds_action_detector.api_server
```

Sources: [agentic/ds-sop-skills/deepstream-sop/references/start_server.sh]()

---

## Environment Variables Configuration

The inference microservice reads configuration properties at runtime through environment variables. Because `docker compose --env-file` only performs substitution inside `compose.yaml` parse blocks, every variable must be explicitly passed through under the service's `environment:` block to avoid silent fallbacks to hardcoded defaults [agentic/ds-sop-skills/deepstream-sop/references/skill_09_docker_build_deploy:82-105]().

### Core Configuration Matrix

| Variable Category | Key Variables | Default / Behavior |
| :--- | :--- | :--- |
| **Server & API** | `API_SERVER_PORT`, `API_DUMMY_TEST`, `DS_SOP_LICENSE_PATH` | `8300`, `false`, `/opt/nvidia/nvds_sop/license.txt` [agentic/ds-sop-skills/deepstream-sop/references/skill_11_env_variables]() |
| **DDM / DeepStream** | `DDM_MODEL_PATH`, `DS_ACTION_IN_RESOLUTION`, `FRAMES_PER_SIDE`, `SEQUENCE_BATCH`, `DDM_TRT_OPTIMIZATION` | `/models/.../checkpoint.pth.tar`, `224`, `5`, `8`, `false` [agentic/ds-sop-skills/deepstream-sop/references/skill_11_env_variables]() |
| **VLM Inference** | `VLLM_MODEL_PATH`, `VLLM_GPU_MEMORY_UTILIZATION`, `VLM_FPS`, `VLM_MAX_TOKENS` | *None (Required)*, `0.3`, `8.0`, `256` [agentic/ds-sop-skills/deepstream-sop/references/skill_11_env_variables]() |
| **SOP Checker** | `DISABLE_SOP_CHECKER`, `ACTION_CONFIG_PATH`, `VLM_PROMPT_PATH` | `false`, `configs/actions.json`, `configs/vlm_prompts.txt` [agentic/ds-sop-skills/deepstream-sop/references/skill_11_env_variables]() |
| **Basler Camera** | `CAMERA_FORMAT`, `CAMERA_WIDTH`, `CAMERA_HEIGHT`, `PYLON_CAMEMU` | `RGB`, `1280`, `720`, `1` [agentic/ds-sop-skills/deepstream-sop/references/skill_11_env_variables]() |
| **Messaging** | `ENABLE_MESSAGING`, `KAFKA_BROKER`, `SOP_MESSAGING_SCHEMA`, `DEFAULT_TOPIC` | `false`, `localhost:9092`, `JSON`, `mdx-vlm-captions` [agentic/ds-sop-skills/deepstream-sop/references/skill_11_env_variables]() |

Sources: [agentic/ds-sop-skills/deepstream-sop/references/skill_11_env_variables]()

---

## Deployment Manifests and Compose Topology

Services are coordinated using Docker Compose templates (`compose.yaml`). Key functional volumes map persistent assets—such as HuggingFace/vLLM model weight caches, DDM checkpoint files, media storage, and alert configurations—directly into container paths [agentic/ds-sop-skills/deepstream-sop/references/compose_reference.yaml:40-60]().

```mermaid
graph LR
    subgraph "Host Volumes"
        V1[$HOME/.cache/ds_sop] -->|Mounted| C1[/opt/nvidia/nvds_sop/.cache/]
        V2[/models] -->|Mounted| C2[/models]
        V3[/tmp/nvds_sop_storage] -->|Mounted| C3[/tmp/nvds_sop_storage]
    end

    subgraph "Container Runtime: nvds-action-sop"
        C1 --> W1[vLLM / HuggingFace Cache]
        C2 --> W2[DDM PyTorch / TRT Engine Checkpoints]
        C3 --> W3[Uploaded Media Storage]
    end

    style V1 fill:none,stroke:#000,stroke-width:2px
    style V2 fill:none,stroke:#000,stroke-width:2px
    style V3 fill:none,stroke:#000,stroke-width:2px
    style W1 fill:none,stroke:#000,stroke-width:2px
    style W2 fill:none,stroke:#000,stroke-width:2px
    style W3 fill:none,stroke:#000,stroke-width:2px
```
*Diagram 3: Volume mappings connecting host directories to container runtime mount points in `compose_reference.yaml` [agentic/ds-sop-skills/deepstream-sop/references/compose_reference.yaml]().*

Sources: [agentic/ds-sop-skills/deepstream-sop/references/compose_reference.yaml]()

---

Sources:
- [.gitignore]()
- [agentic/ds-sop-skills/deepstream-sop/references/Dockerfile_reference]()
- [agentic/ds-sop-skills/deepstream-sop/references/compose_reference.yaml]()
- [agentic/ds-sop-skills/deepstream-sop/references/copy_sources_reference.sh]()
- [agentic/ds-sop-skills/deepstream-sop/references/skill_09_docker_build_deploy]()
- [agentic/ds-sop-skills/deepstream-sop/references/skill_11_env_variables]()
- [agentic/ds-sop-skills/deepstream-sop/references/start_server.sh]()

---

# Page: Testing, Evaluation and Latency Benchmarking

# Testing, Evaluation and Latency Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentic/ds-sop-skills/deepstream-sop/evals/evals.json](agentic/ds-sop-skills/deepstream-sop/evals/evals.json)
- [agentic/ds-sop-skills/deepstream-sop/references/skill_10_test_suite.md](agentic/ds-sop-skills/deepstream-sop/references/skill_10_test_suite.md)
- [agentic/ds-sop-skills/deepstream-sop/references/skill_12_evaluation_workflow.md](agentic/ds-sop-skills/deepstream-sop/references/skill_12_evaluation_workflow.md)
- [agentic/ds-sop-skills/deepstream-sop/references/skill_15_latency_measurement.md](agentic/ds-sop-skills/deepstream-sop/references/skill_15_latency_measurement.md)
- [agentic/ds-sop-skills/deepstream-sop/references/skill_17_camera_latency_measurement.md](agentic/ds-sop-skills/deepstream-sop/references/skill_17_camera_latency_measurement.md)
- [agentic/ds-sop-skills/deepstream-sop/references/test_api_endpoints_reference.py](agentic/ds-sop-skills/deepstream-sop/references/test_api_endpoints_reference.py)
- [agentic/ds-sop-skills/eval_sop_prompt.md](agentic/ds-sop-skills/eval_sop_prompt.md)

</details>



This section details the testing infrastructure, evaluation workflows, and latency benchmarking methodologies for the SOP monitoring inference blueprint (`sop-inference-bp`). It covers API endpoint verification suites, skill evaluation configuration (`evals.json`), phased build-and-test verification pipelines, and precise server-side latency metrics (TTFC, C2C, and camera chunk-E2E).

---

## 1. API Endpoint Test Suite and Skill Evaluation (`evals.json`)

The test suite validates microservice health, metadata, metrics collection, file uploading, and streaming chat completions. The core test runner is implemented in `tests/test_api_endpoints.py` (vendored as reference in `agentic/ds-sop-skills/deepstream-sop/references/test_api_endpoints_reference.py`) [agentic/ds-sop-skills/deepstream-sop/references/test_api_endpoints_reference.py:17-23]().

The suite is organized into logical test classes covering specific subsets of FastAPI routes:
- `TestHealthEndpoints`: Verifies `/v1/live`, `/v1/startup`, and `/v1/ready` endpoints [agentic/ds-sop-skills/deepstream-sop/references/skill_10_test_suite.md:23]().
- `TestModelEndpoints`: Validates model registry listing via `/v1/models` [agentic/ds-sop-skills/deepstream-sop/references/skill_10_test_suite.md:24]().
- `TestMetadataEndpoint`: Inspects runtime version, model info, and license info structures at `/v1/metadata` [agentic/ds-sop-skills/deepstream-sop/references/skill_10_test_suite.md:25]().
- `TestMetricsEndpoint`: Verifies Prometheus formatting, required metric counters (`api_requests_total`, `api_request_latency_seconds`), and counter increments [agentic/ds-sop-skills/deepstream-sop/references/skill_10_test_suite.md:26]().
- `TestFileEndpoints`: Tests the complete file lifecycle (`POST /v1/files`, listing, downloading, and deletion) [agentic/ds-sop-skills/deepstream-sop/references/skill_10_test_suite.md:27]().
- `TestChatCompletionEndpoint` & `TestUniformChunkingEndpoint`: Validate streaming (`stream=true`) and non-streaming inference requests, chunking algorithms (`uniform` vs `ddm-net`), and parameter validation error handling (`422 Unprocessable Entity` on invalid thresholds or non-positive chunk lengths) [agentic/ds-sop-skills/deepstream-sop/references/skill_10_test_suite.md:28-29]().

Concurrently, agentic skill evaluations are governed by `evals.json`, which defines explicit scenarios (`deepstream-sop-explicit-001`, `deepstream-sop-explicit-002`) and implicit prompt scenarios (`deepstream-sop-implicit-001`) to test code generation fidelity, test suite execution, and live camera payload validation [agentic/ds-sop-skills/deepstream-sop/evals/evals.json:1-56]().

### Diagram: API Test Suite Classes to Endpoint Routing

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language & Test Definitions"]
        TC1["Health Check Verification"]
        TC2["Metrics Counter Validation"]
        TC3["Chat Completion & Streaming"]
    end

    subgraph CodeEntitySpace ["Code Entity Space (test_api_endpoints_reference.py)"]
        HE["TestHealthEndpoints"] -->|GET /v1/live| R1["/v1/live"]
        HE -->|GET /v1/startup| R2["/v1/startup"]
        HE -->|GET /v1/ready| R3["/v1/ready"]
        
        ME["TestMetricsEndpoint"] -->|GET /v1/metrics| R4["/v1/metrics"]
        
        CE["TestChatCompletionEndpoint"] -->|POST /v1/chat/completions| R5["/v1/chat/completions"]
        UE["TestUniformChunkingEndpoint"] -->|chunking_options payload| R5
    end

    TC1 -.-> HE
    TC2 -.-> ME
    TC3 -.-> CE
    TC3 -.-> UE

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:2px
```

Sources: `agentic/ds-sop-skills/deepstream-sop/references/skill_10_test_suite.md:1-32`, `agentic/ds-sop-skills/deepstream-sop/references/test_api_endpoints_reference.py:1-174`, `agentic/ds-sop-skills/deepstream-sop/evals/evals.json:1-56`

---

## 2. Evaluation Workflow and Phase Order

Evaluating a generated SOP microservice from scratch follows a strict phased lifecycle defined in `skill_12_evaluation_workflow.md` and `eval_sop_prompt.md` [agentic/ds-sop-skills/deepstream-sop/references/skill_12_evaluation_workflow.md:1-17, agentic/ds-sop-skills/eval_sop_prompt.md:1-33]().

1. **Pre-Build Validation (Phase 0):** Verifies file completeness against `package_file_list.txt` and performs static analysis on critical rules (e.g., ensuring `SOPProcessManager()` initialization occurs inside `main()` prior to `uvicorn.run()` and not within FastAPI lifespan hooks; verifying named keyword arguments on `create_video_processor()`) [agentic/ds-sop-skills/deepstream-sop/references/skill_12_evaluation_workflow.md:50-86]().
2. **Docker Image Build (Phase 1):** Configures environment files (`deploy/.env`) with necessary model pointers (`DDM_MODEL_PATH`, `VLLM_MODEL_PATH`, `MODEL_ROOT_DIR`) and builds the container image [agentic/ds-sop-skills/deepstream-sop/references/skill_12_evaluation_workflow.md:120-133]().
3. **Service Launch & Health Checks:** Starts the container via Docker Compose and polls `/v1/ready` until initialized.
4. **Automated Test Execution:** Runs `tests/test_api_endpoints.py` to assert correct API behavior across all routes [agentic/ds-sop-skills/deepstream-sop/references/skill_12_evaluation_workflow.md:27]().
5. **File-Video & Streaming Evaluation:** Executes sample inference runs to verify SSE chunk formatting and VLM-SOP compliance output.

### Diagram: Evaluation Workflow Lifecycle

```mermaid
graph TD
    Start([Start Evaluation]) --> Phase0["Phase 0: Static Check & Completeness\n(skill_12_evaluation_workflow.md)"]
    Phase0 --> Phase1["Phase 1: Environment & Docker Build\n(deploy/.env & compose.yaml)"]
    Phase1 --> Phase2["Phase 2: Service Launch & Ready Poll\n(/v1/ready)"]
    Phase2 --> Phase3["Phase 3: Automated API Test Suite\n(tests/test_api_endpoints.py)"]
    Phase3 --> Phase4["Phase 4: File & Streaming Inference\n(/v1/chat/completions)"]
    Phase4 --> End([Report Generation & Fixes])

    style Start fill:none,stroke:#000,stroke-width:2px
    style Phase0 fill:none,stroke:#000,stroke-width:2px
    style Phase1 fill:none,stroke:#000,stroke-width:2px
    style Phase2 fill:none,stroke:#000,stroke-width:2px
    style Phase3 fill:none,stroke:#000,stroke-width:2px
    style Phase4 fill:none,stroke:#000,stroke-width:2px
    style End fill:none,stroke:#000,stroke-width:2px
```

Sources: `agentic/ds-sop-skills/deepstream-sop/references/skill_12_evaluation_workflow.md:1-133`, `agentic/ds-sop-skills/eval_sop_prompt.md:1-33`

---

## 3. TTFC and C2C Latency Benchmarking (File Input)

File-input latency benchmarking measures **TTFC** (Time-To-First-Chunk) and **C2C** (Chunk-To-Chunk) wall-clock durations over Server-Sent Events (SSE) streams [agentic/ds-sop-skills/deepstream-sop/references/skill_15_latency_measurement.md:1-20]:

- **TTFC**: Wall-clock duration from sending the HTTP request to receiving the first SSE `chunk_metadata` event [agentic/ds-sop-skills/deepstream-sop/references/skill_15_latency_measurement.md:17]().
- **C2C**: Wall-clock interval between consecutive SSE `chunk_metadata` message arrivals (`chunk N-1` to `chunk N`) [agentic/ds-sop-skills/deepstream-sop/references/skill_15_latency_measurement.md:17]().

### Forcing Fixed Chunk Sizes for DDM Benchmarking
To profile the complete pipeline—including DDM temporal action segmentation—without relying on dynamic boundary triggers, benchmarking requests configure `ddm-net` with a high threshold (`threshold=0.99`) and deterministic bounds [agentic/ds-sop-skills/deepstream-sop/references/skill_15_latency_measurement.md:39-56]:

```python
CHUNKING = {
    "algorithm": "ddm-net",
    "threshold": 0.99,       # boundary never fires naturally -> max_length triggers deterministically
    "min_length_sec": 2.0,
    "max_length_sec": 2.0,
}
```

Uniform chunking is intentionally avoided for DDM latency profiling because it bypasses the DDM model entirely, which would exclude Stage-1 CV inference overhead from the measurements [agentic/ds-sop-skills/deepstream-sop/references/skill_15_latency_measurement.md:53-56].

Sources: `agentic/ds-sop-skills/deepstream-sop/references/skill_15_latency_measurement.md:1-166`

---

## 4. Camera and Live-Stream Latency Measurement

For live-stream and camera inputs (such as Basler GigE Vision cameras or RTSP streams), wall-clock HTTP request start times are absent. Consequently, latency is measured using internal server-side pipeline timestamps embedded directly into every `chunk_metadata` payload [agentic/ds-sop-skills/deepstream-sop/references/skill_17_camera_latency_measurement.md:1-24]:

- **`chunk_e2e`**: Defined as `pipeline_vlm_ready_timestamp − pipeline_chunk_end_timestamp` [agentic/ds-sop-skills/deepstream-sop/references/skill_17_camera_latency_measurement.md:16]().
- **`pipeline_chunk_end_timestamp`**: Captured at `consume()` entry in the frame branch (`time.time()`) prior to GPU tensor extraction (`buffer.extract(0)` and DLPack conversion) [agentic/ds-sop-skills/deepstream-sop/references/skill_17_camera_latency_measurement.md:28-40].
- **`pipeline_vlm_ready_timestamp`**: Recorded in `vlm_inference_response_process()` immediately after the VLM inference future resolves [agentic/ds-sop-skills/deepstream-sop/references/skill_17_camera_latency_measurement.md:50-54].

### Diagram: Latency Pipeline & Timestamp Capture Points

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NS1["Live Stream Ingestion"]
        NS2["Chunk Boundary Determination"]
        NS3["VLM Inference Processing"]
    end

    subgraph CodeEntitySpace ["Code Entity Space (skill_17_camera_latency_measurement.md)"]
        FN["consume(self, buffer)\nwall_clock_entry = time.time()"] -->|Timestamp captured before GPU ops| TS1["pipeline_chunk_end_timestamp"]
        DDM["DDM Wait & Sequence Batching\n(FRAMES_PER_SIDE + extra frames)"] --> VLM["submit_vllm_inference()\nVLM Request Pool & Execution"]
        VLM --> RP["vlm_inference_response_process()\nself._tm_e2e.now()"] --> TS2["pipeline_vlm_ready_timestamp"]
        
        TS1 --> CALC["chunk_e2e = pipeline_vlm_ready_timestamp - pipeline_chunk_end_timestamp"]
        TS2 --> CALC
    end

    NS1 -.-> FN
    NS2 -.-> DDM
    NS3 -.-> VLM

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:2px
```

Sources: `agentic/ds-sop-skills/deepstream-sop/references/skill_17_camera_latency_measurement.md:1-158`

---

# Page: Agentic Skills

# Agentic Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentic/ds-sop-skills/README.md](agentic/ds-sop-skills/README.md)
- [agentic/sop-agentic-ft/.claude-plugin/marketplace.json](agentic/sop-agentic-ft/.claude-plugin/marketplace.json)
- [agentic/sop-agentic-ft/README.md](agentic/sop-agentic-ft/README.md)

</details>



The agentic skills framework in the `sop-monitoring-blueprints` repository bridges natural language user prompts and executable production code. By packaging domain-specific references, prompt workflows, and architectural rules into structured skill bundles—leveraging Claude plugin and marketplace models—developers can autonomously generate, evaluate, fine-tune, and deploy real-time SOP monitoring microservices and pipelines. 

For full technical details, see the child pages:
- [DeepStream SOP Skills (ds-sop-skills)](#4.1)
- [Fine-Tuning Agentic Skills (sop-agentic-ft)](#4.2)
- [VSS Integration Skills (vss-sop-skills)](#4.3)

---

## 4.1. DeepStream SOP Skills (`ds-sop-skills`)

The `ds-sop-skills` package provides the `deepstream-sop` skill, containing a `SKILL.md` workflow definition and an extensive reference library used to generate the NVIDIA DeepStream SOP Inference Microservice [agentic/ds-sop-skills/README.md:1-5](). Guided by `example_sop_prompt.md` and `eval_sop_prompt.md`, the coding agent compiles multi-stage pipelines encompassing GPU-accelerated event boundary detection via Triton CAPI, clip post-processing, Cosmos Reason VLM analysis, and SOP compliance verification [agentic/ds-sop-skills/README.md:10-21]().

For detailed workflows, reference catalog (`skill_01` through `skill_18`), and code generation sequences, see [DeepStream SOP Skills (ds-sop-skills)](#4.1).

```mermaid
graph TD
    sub-title["Natural Language to Code Entity Space: Inference Generation"]
    NL["User Prompt: @example_sop_prompt.md"] --> Agent["Claude / Codex Coding Agent"]
    Agent --> SkillDef["deepstream-sop/SKILL.md"]
    SkillDef --> Refs["Reference Library: skill_01..skill_18"]
    
    Refs --> Code1["SOPProcessManager / SOPVideoProcessor"]
    Refs --> Code2["missing_number_detector.py"]
    Refs --> Code3["ds_3d_action_pipeline.py"]
    
    Code1 --> Out["Generated Microservice: /ds_sop_microservice"]
    Code2 --> Out
    Code3 --> Out
```
Sources: [agentic/ds-sop-skills/README.md:3-62]()

---

## 4.2. Fine-Tuning Agentic Skills (`sop-agentic-ft`)

The `sop-agentic-ft` bundle implements a self-contained Claude plugin marketplace located at `.claude-plugin/marketplace.json` [agentic/sop-agentic-ft/.claude-plugin/marketplace.json:1-12, agentic/sop-agentic-ft/README.md:1-5](). It houses specialized plugins designed to orchestrate data preparation, model training, evaluation, and root-cause analysis loops for both Vision-Language Models and temporal boundary detectors [agentic/sop-agentic-ft/.claude-plugin/marketplace.json:13-120]().

```mermaid
graph TD
    sub-title["Natural Language to Code Entity Space: Fine-Tuning Marketplace"]
    Market["marketplace.json"] --> P1["sop-rca-plugin"]
    Market --> P2["sop-cr-finetuning-plugin"]
    Market --> P3["sop-ddm-finetuning-plugin"]
    Market --> P4["sop-data-augmentation-plugin"]
    Market --> P5["sop-evaluation-plugin"]
    Market --> P6["sop-ft-orchestrate-plugin"]

    P1 --> Mod1["Failure Pattern Analysis"]
    P2 --> Mod2["Cosmos-Reason2 Fine-Tuning"]
    P3 --> Mod3["DDM-Net Temporal Boundary Training"]
    P4 --> Mod4["7-Type QA & GQA Augmentation"]
    P5 --> Mod5["evaluation-ms HTTP Client"]
    P6 --> Mod6["Autonomous Import-to-Deploy Loop"]
```
Sources: [agentic/sop-agentic-ft/.claude-plugin/marketplace.json:1-122](), [agentic/sop-agentic-ft/README.md:1-22]()

For configuration templates, launch scripts (`launch_vllm.sh`), and evaluation hooks, see [Fine-Tuning Agentic Skills (sop-agentic-ft)](#4.2).

---

## 4.3. VSS Integration Skills (`vss-sop-skills`)

The `vss-sop-skills` package coordinates the integration of generated SOP microservices into NVIDIA Video Streaming Sensor (VSS) deployments. It provides lifecycle skills—`vss-sop-build`, `vss-sop-deploy`, and `vss-sop-test`—backed by the `sop-build` helper utility, specialized references, and comprehensive test suites.

For deployment validation, integration scripts, and lifecycle test execution, see [VSS Integration Skills (vss-sop-skills)](#4.3).

---

# Page: DeepStream SOP Skills (ds-sop-skills)

# DeepStream SOP Skills (ds-sop-skills)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentic/ds-sop-skills/README.md](agentic/ds-sop-skills/README.md)
- [agentic/ds-sop-skills/deepstream-sop/.claude-plugin/plugin.json](agentic/ds-sop-skills/deepstream-sop/.claude-plugin/plugin.json)
- [agentic/ds-sop-skills/deepstream-sop/SKILL.md](agentic/ds-sop-skills/deepstream-sop/SKILL.md)
- [agentic/ds-sop-skills/deepstream-sop/references/README_reference.md](agentic/ds-sop-skills/deepstream-sop/references/README_reference.md)
- [agentic/ds-sop-skills/eval_sop_prompt.md](agentic/ds-sop-skills/eval_sop_prompt.md)
- [agentic/ds-sop-skills/example_sop_prompt.md](agentic/ds-sop-skills/example_sop_prompt.md)

</details>



This parent page provides a high-level overview of the `ds-sop-skills` package, centered around the `deepstream-sop` AI coding assistant skill. This skill governs the generation, deployment, evaluation, and latency benchmarking of the NVIDIA DeepStream Standard Operating Procedure (SOP) Inference Microservice. It bridges natural language prompt instructions with executable code artifacts, utilizing a modular 17-section reference library to construct GPU-accelerated event boundary detection pipelines and Vision-Language Model (VLM) compliance checkers.

Sources: [agentic/ds-sop-skills/README.md:1-12](), [agentic/ds-sop-skills/deepstream-sop/SKILL.md:1-43]()

---

## 4.1.1 Skill Architecture and Plugin Configuration

The `deepstream-sop` skill is an agent-agnostic skill package consisting of a core `SKILL.md` instruction file, a `.claude-plugin/plugin.json` metadata manifest, and a comprehensive set of reference documentation files. It auto-discovers through agent runtimes like Claude Code or OpenAI Codex by placing the folder in project-local or global skill directories.

```json
{
  "name": "deepstream-sop",
  "description": "DeepStream SOP compliance monitoring...",
  "skills": "./"
}
```

The plugin configuration binds the skill directory and defines its domain scope, runtime dependencies, and licensing parameters (`CC-BY-4.0 AND Apache-2.0`). The `SKILL.md` file defines exact trigger conditions, architecture topologies, and strict execution rules for code generation.

```mermaid
graph TD
    sub-graph-plugin["Plugin Manifest Space"]
        PluginJson["agentic/ds-sop-skills/deepstream-sop/.claude-plugin/plugin.json"] --> SkillMd["agentic/ds-sop-skills/deepstream-sop/SKILL.md"]
    end
    sub-graph-code["Generated Code Entity Space"]
        SkillMd --> ApiServer["nvds_action_detector/api_server.py"]
        SkillMd --> ProcManager["nvds_action_detector/ds_sop_process.py"]
        SkillMd --> Pipeline["nvds_action_detector/ds_3d_action_pipeline.py"]
        SkillMd --> Checker["nvds_action_detector/sop_step_checker.py"]
    end
```

Sources: [agentic/ds-sop-skills/deepstream-sop/.claude-plugin/plugin.json:1-10](), [agentic/ds-sop-skills/deepstream-sop/SKILL.md:1-37]()

---

## 4.1.2 Prompt-Driven Generation and Evaluation Workflow

The `ds-sop-skills` framework relies on standardized prompt templates (`example_sop_prompt.md` and `eval_sop_prompt.md`) to guide coding agents through end-to-end microservice creation and validation. 

| Prompt Template | Target File | Core Objective |
|-----------------|-------------|----------------|
| Microservice Generation | `example_sop_prompt.md` | Directs the agent to build the FastAPI server, DeepStream pipeline, embedded vLLM client, and SOP compliance checker [agentic/ds-sop-skills/example_sop_prompt.md:1-18](). |
| Microservice Evaluation | `eval_sop_prompt.md` | Directs the agent to validate, build, launch, and execute unit/integration test suites against `@ds_sop_microservice` [agentic/ds-sop-skills/eval_sop_prompt.md:1-32](). |

```mermaid
graph TD
    UserPrompt["Natural Language Prompt: example_sop_prompt.md"] --> Agent["AI Coding Assistant (Claude / Codex)"]
    Agent --> ReadSkill["Read SKILL.md & Reference Library"]
    ReadSkill --> GenCode["Generate Code: ds_sop_microservice/"]
    GenCode --> EvalPrompt["Evaluation Prompt: eval_sop_prompt.md"]
    EvalPrompt --> TestRun["Execute Static Check, Docker Build, API Tests"]
```

Sources: [agentic/ds-sop-skills/eval_sop_prompt.md:1-32](), [agentic/ds-sop-skills/example_sop_prompt.md:1-18]()

---

## 4.1.3 Skill Reference Library Overview

The implementation details, configuration templates, and code patterns for building each microservice subsystem are stored in a reference catalog (`skill_01` through `skill_18`). These references cover everything from FastAPI server endpoints and Triton CAPI integration to Basler Pylon SDK configurations and Kafka message schemas.

For a complete breakdown of each reference document, code file mappings, implementation checklists, and file structures, see [Skill Reference Library](#4.1.1).

Sources: [agentic/ds-sop-skills/README.md:13-25](), [agentic/ds-sop-skills/deepstream-sop/SKILL.md:122-130]()

---

# Page: Skill Reference Library

# Skill Reference Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentic/ds-sop-skills/deepstream-sop/references/ddm_pytorch2.patch](agentic/ds-sop-skills/deepstream-sop/references/ddm_pytorch2.patch)
- [agentic/ds-sop-skills/deepstream-sop/references/package_file_list_reference.txt](agentic/ds-sop-skills/deepstream-sop/references/package_file_list_reference.txt)
- [agentic/ds-sop-skills/deepstream-sop/references/skill_01_fastapi_endpoints.md](agentic/ds-sop-skills/deepstream-sop/references/skill_01_fastapi_endpoints.md)
- [agentic/ds-sop-skills/deepstream-sop/references/skill_03_deepstream_pipeline.md](agentic/ds-sop-skills/deepstream-sop/references/skill_03_deepstream_pipeline.md)
- [agentic/ds-sop-skills/deepstream-sop/references/skill_06_sop_process_manager.md](agentic/ds-sop-skills/deepstream-sop/references/skill_06_sop_process_manager.md)
- [agentic/ds-sop-skills/deepstream-sop/references/skill_14_implementation_checklist.md](agentic/ds-sop-skills/deepstream-sop/references/skill_14_implementation_checklist.md)

</details>



## Purpose and Scope

The Skill Reference Library is the central catalog of reference documents (`skill_01` through `skill_18`) and code templates used by the `deepstream-sop` agentic skill to generate, configure, and validate the real-time DeepStream Standard Operating Procedure (SOP) monitoring microservice. This library provides deterministic guidelines, architecture maps, and critical implementation rules for every module in `nvds_action_detector/`.

Sources: `[agentic/ds-sop-skills/deepstream-sop/references/skill_01_fastapi_endpoints.md:1-28]()`, `[agentic/ds-sop-skills/deepstream-sop/references/package_file_list_reference.txt:1-44]()`

---

## Catalog of Skill Reference Documents (`skill_01`..`skill_18`)

The `deepstream-sop` skill organizes architectural specifications into modular reference documents. Each reference document governs a specific subsystem of the inference microservice.

| Skill / Reference ID | Target Module / Path | Core Responsibility & Critical Rules |
|----------------------|----------------------|--------------------------------------|
| `skill_01` | `nvds_action_detector/api_server.py` | FastAPI endpoints, OpenAPI schema, content-type validation, and `MANAGER_INIT_IN_MAIN` startup pattern `[agentic/ds-sop-skills/deepstream-sop/references/skill_01_fastapi_endpoints.md:1-48]()`. |
| `skill_02` | `nvds_action_detector/api_types.py` | Pydantic request/response models for chat completions, file uploads, metrics, and metadata `[agentic/ds-sop-skills/deepstream-sop/references/package_file_list_reference.txt:19-19]()`. |
| `skill_03` | `nvds_action_detector/ds_3d_action_pipeline.py` | DeepStream GStreamer pipeline, `nvstreammux`, `nvdspreprocess`, Triton CAPI DDM node, and zero-copy frame retrieval `[agentic/ds-sop-skills/deepstream-sop/references/skill_03_deepstream_pipeline.md:1-36]()`. |
| `skill_04` | `nvds_action_detector/vllm_inference.py` | vLLM client integration, Qwen-VL tensor batching, and video prompt preprocessing `[agentic/ds-sop-skills/deepstream-sop/references/skill_14_implementation_checklist.md:5-10]()`. |
| `skill_05` | `nvds_action_detector/triton_model_repo/` | Triton model repository, DDM-Net runtime configuration (`config_template.pbtxt`), and TensorRT export `[agentic/ds-sop-skills/deepstream-sop/references/skill_14_implementation_checklist.md:21-37]()`. |
| `skill_06` | `nvds_action_detector/ds_sop_process.py` | `SOPProcessManager` and `SOPVideoProcessor` orchestrating the 4-stage pipeline, thread pools, and lifecycle management `[agentic/ds-sop-skills/deepstream-sop/references/skill_06_sop_process_manager.md:1-32]()`. |
| `skill_07` | `nvds_action_detector/sop_step_checker.py` | SOP step compliance checking, state machine validation, unordered/skippable group handling `[agentic/ds-sop-skills/deepstream-sop/references/skill_14_implementation_checklist.md:11-13]()`. |
| `skill_08` | `nvds_action_detector/missing_number_detector.py` | Cycle detection algorithm with 3 configurable thresholds for action sequence completeness `[agentic/ds-sop-skills/deepstream-sop/references/skill_14_implementation_checklist.md:11-11]()`. |
| `skill_09` | `nvds_action_detector/messager.py` | Kafka message producer integration using `create_producer()` and protobuf serialization `[agentic/ds-sop-skills/deepstream-sop/references/skill_06_sop_process_manager.md:58-60]()`. |
| `skill_10` | `nvds_action_detector/ds_logger.py` | Logging utility exporting `get_logger = setup_logger` to prevent `AttributeError` on module import `[agentic/ds-sop-skills/deepstream-sop/references/skill_06_sop_process_manager.md:63-67]()`. |
| `skill_11` | `nvds_action_detector/utils.py` | Helper functions including `TimeMeasure`, `SafeThreadEventLoop`, and `get_media_info_gst` `[agentic/ds-sop-skills/deepstream-sop/references/skill_14_implementation_checklist.md:9-11]()`. |
| `skill_12` | `docker/Docker.build` & manifests | Container build files, multi-stage dependency setup, and entrypoint configuration `[agentic/ds-sop-skills/deepstream-sop/references/skill_14_implementation_checklist.md:26-31]()`. |
| `skill_13` | `tests/test_api_endpoints.py` | Integration test suite verifying FastAPI endpoints, streaming responses, and health probes `[agentic/ds-sop-skills/deepstream-sop/references/skill_14_implementation_checklist.md:31-33]()`. |
| `skill_14` | Implementation Checklist | Master checklist defining verbatim vs adaptable files, required build rules, and verification steps `[agentic/ds-sop-skills/deepstream-sop/references/skill_14_implementation_checklist.md:1-93]()`. |
| `skill_15` | Runtime Benchmarking & Evals | Latency measurement (TTFC, C2C) and camera Emulation configurations (`Emulation_0815-0000.pfs`) `[agentic/ds-sop-skills/deepstream-sop/references/skill_14_implementation_checklist.md:37-39]()`. |
| `skill_16` | Protobuf Schema (`protos/`) | Protobuf definitions (`nv.proto`, `ext.proto`) compiled to Python modules during container build `[agentic/ds-sop-skills/deepstream-sop/references/skill_14_implementation_checklist.md:15-18]()`. |
| `skill_17` | Custom Postprocessing (`custom_postprocess/`) | C++ DeepStream tensor postprocessing plugin (`nvds_custom_postprocess_tensor.cpp`) and Makefile `[agentic/ds-sop-skills/deepstream-sop/references/skill_14_implementation_checklist.md:12-15]()`. |
| `skill_18` | RTSP Streaming Output | Optional opt-in GStreamer `tee1` tap, `GstRtspServer` integration, and encoder selection `[agentic/ds-sop-skills/deepstream-sop/references/skill_03_deepstream_pipeline.md:92-112]()`. |

Sources: `[agentic/ds-sop-skills/deepstream-sop/references/skill_01_fastapi_endpoints.md:1-28](), [agentic/ds-sop-skills/deepstream-sop/references/skill_03_deepstream_pipeline.md:1-36](), [agentic/ds-sop-skills/deepstream-sop/references/skill_06_sop_process_manager.md:1-32](), [agentic/ds-sop-skills/deepstream-sop/references/skill_14_implementation_checklist.md:1-93]()`

---

## Natural Language Space to Code Entity Space

The following diagram bridges high-level natural language skill requirements to exact Python code entities and microservice components within the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["FastAPI Endpoints & Lifecycle"]
        NL2["DeepStream GEBD Pipeline"]
        NL3["SOP Process Orchestrator"]
    end

    subgraph "CodeEntitySpace"
        CE1["nvds_action_detector/api_server.py"]
        CE2["nvds_action_detector/ds_3d_action_pipeline.py"]
        CE3["nvds_action_detector/ds_sop_process.py"]
        CE4["nvds_action_detector/sop_step_checker.py"]
        CE5["nvds_action_detector/vllm_inference.py"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    CE3 --> CE4
    CE3 --> CE5

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `[agentic/ds-sop-skills/deepstream-sop/references/skill_01_fastapi_endpoints.md:1-48](), [agentic/ds-sop-skills/deepstream-sop/references/skill_03_deepstream_pipeline.md:1-36](), [agentic/ds-sop-skills/deepstream-sop/references/skill_06_sop_process_manager.md:1-32]()`

---

## Implementation Checklist and Package Manifest

To ensure reproducible builds, the skill library categorizes files into three distinct implementation classes: files copied verbatim, adaptable reference templates, and generated code components.

### File Classification Matrix

```mermaid
graph TD
    subgraph "PackageManifest"
        M1["Verbatim Files"] --> F1["vllm_inference.py"]
        M1 --> F2["utils.py"]
        M1 --> F3["missing_number_detector.py"]
        M1 --> F4["sop_step_checker.py"]
        
        M2["Adaptable Templates"] --> T1["Dockerfile.build"]
        M2 --> T2["compose.yaml"]
        M2 --> T3["messager.py"]
        
        M3["Generated Components"] --> G1["api_server.py"]
        M3 --> G2["ds_3d_action_pipeline.py"]
        M3 --> G3["ds_sop_process.py"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

The package manifest (`package_file_list.txt`) explicitly defines every file copied into the container work directory (`/opt/nvidia/nvds_sop/`) during the build phase via `copy_sources.sh`.

```
nvds_action_detector/__init__.py
nvds_action_detector/api_server.py
nvds_action_detector/api_types.py
nvds_action_detector/ds_3d_action_pipeline.py
nvds_action_detector/ds_logger.py
nvds_action_detector/ds_sop_process.py
nvds_action_detector/messager.py
nvds_action_detector/missing_number_detector.py
nvds_action_detector/sop_step_checker.py
nvds_action_detector/utils.py
nvds_action_detector/vllm_inference.py
nvds_action_detector/custom_postprocess/nvds_custom_postprocess_tensor.cpp
nvds_action_detector/custom_postprocess/Makefile
nvds_action_detector/protos/__init__.py
nvds_action_detector/protos/nv.proto
nvds_action_detector/protos/ext.proto
nvds_action_detector/triton_model_repo/ddm/1/ddm_net.py
nvds_action_detector/triton_model_repo/ddm/1/model.py
nvds_action_detector/triton_model_repo/ddm/config_template.pbtxt
scripts/tensorrt/export_ddm_to_tensorrt.py
start_server.sh
license.txt
configs/actions.json
configs/vlm_prompts.txt
configs/nvds_inference_template.txt
configs/nvds_preprocess_template.txt
configs/Emulation_0815-0000.pfs
tests/test_api_endpoints.py
```

Sources: `[agentic/ds-sop-skills/deepstream-sop/references/package_file_list_reference.txt:1-44](), [agentic/ds-sop-skills/deepstream-sop/references/skill_14_implementation_checklist.md:1-100]()`

---

# Page: Fine-Tuning Agentic Skills (sop-agentic-ft)

# Fine-Tuning Agentic Skills (sop-agentic-ft)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentic/sop-agentic-ft/.claude-plugin/marketplace.json](agentic/sop-agentic-ft/.claude-plugin/marketplace.json)
- [agentic/sop-agentic-ft/README.md](agentic/sop-agentic-ft/README.md)
- [agentic/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/.claude-plugin/plugin.json](agentic/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/.claude-plugin/plugin.json)
- [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/.claude-plugin/plugin.json](agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/.claude-plugin/plugin.json)
- [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/.claude-plugin/plugin.json](agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/.claude-plugin/plugin.json)
- [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/.claude-plugin/plugin.json](agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/.claude-plugin/plugin.json)
- [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/.claude-plugin/plugin.json](agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/.claude-plugin/plugin.json)

</details>



## Purpose and Scope

The `sop-agentic-ft` package provides a self-contained Claude plugin marketplace and agentic skill bundle designed to drive the fine-tuning workflow of the SOP Training Service [agentic/sop-agentic-ft/README.md:1-4](). Instead of manual pipeline execution, engineers interact with Claude agents that utilize specialized plugins to configure, trigger, monitor, evaluate, and orchestrate the training of both Vision-Language Models (VLM) and Deep Dynamic Model (DDM) temporal segmentation networks [agentic/sop-agentic-ft/README.md:10-20](). 

This parent page introduces the marketplace architecture and its constituent plugins. For detailed technical specifications, configuration parameters, and execution workflows, refer to the child pages:
- For data augmentation, Cosmos-Reason fine-tuning, and DDM fine-tuning, see [Data Augmentation and Fine-Tuning Plugins](#4.2.1).
- For evaluation pipelines, root-cause analysis (RCA), and autonomous loop orchestration, see [Evaluation and Orchestration Plugins](#4.2.2).

Sources: `agentic/sop-agentic-ft/README.md`, `agentic/sop-agentic-ft/.claude-plugin/marketplace.json`

---

## Claude Plugin Marketplace Architecture

The marketplace is centrally defined by `marketplace.json`, which indexes all available training, augmentation, evaluation, and orchestration plugins [agentic/sop-agentic-ft/.claude-plugin/marketplace.json:1-122](). Each plugin exposes specific agentic skills under `./plugins/` with dual licensing (`CC-BY-4.0 AND Apache-2.0`) [agentic/sop-agentic-ft/README.md:5-22]().

### Marketplace Overview Diagram

```mermaid
graph TD
    sub5["Marketplace Config"]
    sub5_file["marketplace.json"] -->|indexes| p1["sop-data-augmentation-plugin"]
    sub5_file -->|indexes| p2["sop-cr-finetuning-plugin"]
    sub5_file -->|indexes| p3["sop-ddm-finetuning-plugin"]
    sub5_file -->|indexes| p4["sop-evaluation-plugin"]
    sub5_file -->|indexes| p5["sop-rca-plugin"]
    sub5_file -->|indexes| p6["sop-ft-orchestrate-plugin"]

    p1 -->|provides| s1["/sop-data-augmentation"]
    p2 -->|provides| s2["/sop-cr-finetuning"]
    p3 -->|provides| s3["/sop-ddm-finetuning"]
    p4 -->|provides| s4["/sop-by-action-eval, /sop-e2e-inference"]
    p5 -->|provides| s5["/sop-rca"]
    p6 -->|provides| s6["/sop-ft-orchestrate"]
```
*Figure 4.2.1: Structural mapping of marketplace.json entries to agentic skills.*

Sources: `agentic/sop-agentic-ft/.claude-plugin/marketplace.json`, `agentic/sop-agentic-ft/README.md`

---

## Summary of Agentic Skills and Plugins

The bundle comprises six core plugins, each encapsulating domain-specific logic for the SOP training microservices:

| Plugin Name | Category | Associated Skills | Description / Role |
| --- | --- | --- | --- |
| `sop-data-augmentation-plugin` | augmentation | `/sop-data-augmentation` | Configures and runs QA data generation formats (BCQ, MCQ, GQA, etc.) [agentic/sop-agentic-ft/.claude-plugin/marketplace.json:67-83]() |
| `sop-cr-finetuning-plugin` | training | `/sop-cr-finetuning` | Fine-tunes Cosmos-Reason2 (CR2) VLM with real-time monitoring [agentic/sop-agentic-ft/.claude-plugin/marketplace.json:33-48]() |
| `sop-ddm-finetuning-plugin` | training | `/sop-ddm-finetuning` | Fine-tunes DDM-Net temporal boundary detector with pre-flight checks [agentic/sop-agentic-ft/.claude-plugin/marketplace.json:50-65]() |
| `sop-evaluation-plugin` | evaluation | `/sop-by-action-eval`, `/sop-e2e-inference` | Executes HTTP API evaluation calls against `evaluation-ms` [agentic/sop-agentic-ft/.claude-plugin/marketplace.json:85-101]() |
| `sop-rca-plugin` | analysis | `/sop-rca` | Analyzes evaluation and training logs to diagnose pipeline failures [agentic/sop-agentic-ft/.claude-plugin/marketplace.json:13-31]() |
| `sop-ft-orchestrate-plugin` | orchestration | `/sop-ft-orchestrate` | Autonomous execution loop for the full Import → Augment → Train → Evaluate → RCA cycle [agentic/sop-agentic-ft/.claude-plugin/marketplace.json:103-120]() |

Sources: `agentic/sop-agentic-ft/.claude-plugin/marketplace.json`

---

## Child Page Reference

- **[Data Augmentation and Fine-Tuning Plugins](#4.2.1)**: Covers `sop-data-augmentation`, `sop-cr-finetuning`, and `sop-ddm-finetuning` in depth, including augmentation config templates and training scripts.
- **[Evaluation and Orchestration Plugins](#4.2.2)**: Covers `sop-by-action-eval`, `sop-e2e-inference`, `sop-rca`, and `sop-ft-orchestrate` workflows, decision logic, and hook enforcement.

---

# Page: Data Augmentation and Fine-Tuning Plugins

# Data Augmentation and Fine-Tuning Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentic/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/skills/sop-cr-finetuning/SKILL.md](agentic/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/skills/sop-cr-finetuning/SKILL.md)
- [agentic/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/skills/sop-cr-finetuning/reference.md](agentic/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/skills/sop-cr-finetuning/reference.md)
- [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/SKILL.md](agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/SKILL.md)
- [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md](agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md)
- [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/config-template.md](agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/config-template.md)
- [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/launch-vllm-usage.md](agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/launch-vllm-usage.md)
- [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/scripts/launch_vllm.sh](agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/scripts/launch_vllm.sh)
- [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/SKILL.md](agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/SKILL.md)
- [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/reference.md](agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/reference.md)

</details>



This page details the implementation, data flow, configuration templates, and operational procedures for the three core agentic skill packages provided under `sop-agentic-ft`: the **Data Augmentation Plugin** (`sop-data-augmentation`), the **Cosmos-Reason VLM Fine-Tuning Skill** (`sop-cr-finetuning`), and the **DDM-Net Fine-Tuning Skill** (`sop-ddm-finetuning`). These plugins automate dataset preparation, training execution, anomaly monitoring, and weight artifact post-processing.

---

## 1. Data Augmentation Plugin (`sop-data-augmentation`)

The `sop-data-augmentation` skill transforms raw video action chunks into structured question-answer (QA) training sets consumed by Vision-Language Models (VLMs) [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/SKILL.md:9-11](). It handles up to 8 distinct augmentation types and supports both NVIDIA NIM APIs and local vLLM instances.

### 1.1 Augmentation Types and Execution Flow

The pipeline executes sequentially through enabled augmentation types [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md:3-5]():
1. **BCQ (Binary Choice QA)**: Generates yes/no questions confirming or denying action presence [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md:7-9](). Controlled by `negative_ratio` and `exclude_action` [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md:17-25]().
2. **Sequential MCQ (Multiple Choice QA)**: Merges adjacent video chunks into multi-step sequences to train sequence ordering comprehension [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md:31-35](). Controlled by `max_chunk_len` [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md:41-47]().
3. **Golden GQA**: Consumes pre-written canonical Q&A pairs per action [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md:53-56]().
4. **GQAs (LLM-Expanded GQA)**: Uses an external LLM (via NVIDIA NIM or local vLLM) to expand golden pairs into diverse variations [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md:70-76]().
5. **Dynamic MCQ (Hard Negative Mining)**: Generates positive, negative, hard-positive, and hard-negative options using `confusion_map` or `"adjacent"` modes [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md:102-118]().
6. **Dynamic Shuffling**: Randomly permutes frame sequences to test spatial-temporal consistency.
7. **Extra Negative**: Uses cross-dataset negative sampling via `extra_negative_data_id` [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/config-template.md:69-77]().
8. **Window-Matched MCQ (WMCQ)**: Cuts fixed-length windows directly from source videos matching the geometry of sliding-window evaluation [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/config-template.md:79-96]().

```mermaid
graph TD
    sub5 ["Natural Language Space"]
    sub6 ["Code Entity Space"]

    sub5 --- sub6

    A["AugmentationRequest"] --> B["scripts/launch_vllm.sh"]
    B --> C["augment_config.yaml"]
    C --> D["POST /api/v1/augment"]
    D --> E["sop-data-gen container"]
    E --> F["GET /api/v1/augmentation_status"]

    sub6 -.->|"CLI script"| B
    sub6 -.->|"YAML Template"| C
    sub6 -.->|"HTTP Route"| D
    sub6 -.->|"Docker Service"| E
    sub6 -.->|"Status Poll"| F
```
*Figure 1: Data Augmentation Natural Language to Code Entity mapping.*

Sources: 
- `agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/SKILL.md`
- `agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/augmentation-types.md`
- `agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/config-template.md`

### 1.2 Configuration and Local LLM Deployment

The augmentation pipeline is parameterized via `assets/config/augment_config.yaml` [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/SKILL.md:38](). When NVIDIA NIM API keys are unavailable, `scripts/launch_vllm.sh` deploys a local vLLM instance [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/SKILL.md:40-42]():

```bash
# Launch default local vLLM model in Docker mode
scripts/launch_vllm.sh --model Qwen/Qwen3-8B --port 9000 --tp 1
```
[agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/scripts/launch_vllm.sh:47-54]()

The script manages container lifecycle, tensor parallelism (`--tp`), and memory budgets (`--gpu-mem-util`), mounting `~/.cache/huggingface/hub` to preserve weights between executions [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/scripts/launch_vllm.sh:115-128]().

Sources:
- `agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/launch-vllm-usage.md`
- `agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/scripts/launch_vllm.sh`

---

## 2. Cosmos-Reason VLM Fine-Tuning Skill (`sop-cr-finetuning`)

The `sop-cr-finetuning` skill manages the fine-tuning lifecycle of the Qwen3VL-based Cosmos-Reason2 (CR2) Vision-Language Model [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/SKILL.md:9-11]().

### 2.1 Pre-Flight Checks and API Execution

The skill executes pre-flight checks against the `cosmos-reason-microservice` backend running on port `32080` [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/SKILL.md:24-42]():
1. Verifies service health via `GET /health` [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/SKILL.md:34-37]()
2. Validates GPU memory via `nvidia-smi` (warning if free memory is below 60GB per GPU) [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/SKILL.md:44-48]()
3. Checks for running jobs via `GET /api/v1/fine-tuning/all_jobs` [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/SKILL.md:50-53]()

Training is initiated by posting to `/fine-tuning/start?dataset_id=<qa_augmented_dataset_id>`, returning a `job_id` which is polled via `/fine-tuning/status/{job_id}` [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/reference.md:22-25]().

```mermaid
graph TD
    sub7 ["Natural Language Space"]
    sub8 ["Code Entity Space"]

    sub7 --- sub8

    A["Start Training Job"] --> B["POST /api/v1/fine-tuning/start"]
    B --> C["cosmos-reason-microservice"]
    C --> D["assets/results/<job_id>/log.txt"]
    D --> E["GET /api/v1/fine-tuning/status/<job_id>"]
    E --> F["adapter_config.json Merge"]

    sub8 -.->|"API Route"| B
    sub8 -.->|"Docker Container"| C
    sub8 -.->|"Persistence"| D
    sub8 -.->|"Status Endpoint"| E
    sub8 -.->|"LoRA Script"| F
```
*Figure 2: Cosmos-Reason Fine-Tuning workflow and entity mapping.*

Sources:
- `agentic/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/skills/sop-cr-finetuning/SKILL.md`
- `agentic/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/skills/sop-cr-finetuning/reference.md`

### 2.2 Anomaly Monitoring and LoRA Adapter Merging

The skill monitors logs for CUDA OOM errors, NaN/Inf loss values, loss spikes (>3× previous value), and abnormal GPU thermal/utilization states [agentic/sop-agentic-ft/plugins/sop-data-augmentation-plugin/skills/sop-data-augmentation/references/config-template.md]() [agentic/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/skills/sop-cr-finetuning/reference.md:7-14](). 

When LoRA fine-tuning is used, checkpoints store delta weights (`adapter_config.json`) separate from the base model [agentic/sop-agentic-ft/plugins/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/skills/sop-cr-finetuning/SKILL.md:112-116](). The skill normalizes configuration fields and executes weight merging within the container to produce an inference-ready model at `assets/results/<job_id>/<timestamp>/safetensors/step_<N>/` [agentic/sop-agentic-ft/plugins/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/skills/sop-cr-finetuning/SKILL.md:116-156]().

Sources:
- `agentic/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/skills/sop-cr-finetuning/SKILL.md`
- `agentic/sop-agentic-ft/plugins/sop-cr-finetuning-plugin/skills/sop-cr-finetuning/reference.md`

---

## 3. DDM-Net Fine-Tuning Skill (`sop-ddm-finetuning`)

The `sop-ddm-finetuning` skill manages training for DDM-Net (Dual-Domain Matching), a ResNet-50-based temporal boundary detector that segments SOP video streams into discrete action steps [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/SKILL.md:10]().

### 3.1 Architecture and Validation Safeguards

DDM-Net performs frame-level binary classification (boundary vs. non-boundary) using PyTorch Lightning [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/reference.md:6-9](). The primary tracking metric is `val/f1_score` parsed from plain-text logs [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/reference.md:13-17]().

```
Epoch N, global step M: 'val/f1_score' reached X.XXXXX (best Y.YYYYY), saving model to '<path>' as top 3
```
[agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/reference.md:16]()

> **Known Limitation**: The DDM microservice (`microservices/ddm_training_ms/app.py`) defaults `validation_dataset_id = dataset_id` if omitted [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/SKILL.md:27-34](). This results in training-time F1 scores calculated against the training set itself. Operators must explicitly pass a held-out `validation_dataset_id` [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/SKILL.md:37-38]().

Sources:
- `agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/SKILL.md`
- `agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/reference.md`

### 3.2 Dataset Preparation and Microservice API

Pre-flight checks verify that video files use lowercase `.mp4` extensions (Linux case-sensitive globbing bypasses uppercase `.MP4` files) and that annotation file stems match their respective video directories [agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/SKILL.md:86-103]().

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | `GET` | Service health check |
| `/api/v1/fine-tuning/start` | `POST` | Start a training job |
| `/api/v1/fine-tuning/status/{job_id}` | `GET` | Retrieve job progress, loss, and metrics |
| `/api/v1/fine-tuning/cancel/{job_id}` | `POST` | Cancel a running training job |
| `/api/v1/fine-tuning/all_jobs` | `GET` | List all historical and active jobs |

[agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/reference.md:26-32]()

Sources:
- `agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/SKILL.md`
- `agentic/sop-agentic-ft/plugins/sop-ddm-finetuning-plugin/skills/sop-ddm-finetuning/reference.md`

---

# Page: Evaluation and Orchestration Plugins

# Evaluation and Orchestration Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/SKILL.md](agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/SKILL.md)
- [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/references/inputs-template.yaml](agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/references/inputs-template.yaml)
- [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/scripts/eval_api_client.py](agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/scripts/eval_api_client.py)
- [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-e2e-inference/SKILL.md](agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-e2e-inference/SKILL.md)
- [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-e2e-inference/references/inputs-template.yaml](agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-e2e-inference/references/inputs-template.yaml)
- [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-e2e-inference/scripts/eval_api_client.py](agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-e2e-inference/scripts/eval_api_client.py)
- [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/hooks/hooks.json](agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/hooks/hooks.json)
- [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/SKILL.md](agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/SKILL.md)
- [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/augment-config-guide.md](agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/augment-config-guide.md)
- [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/by-action-eval-template.yaml](agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/by-action-eval-template.yaml)
- [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/claude-gqas-setup.md](agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/claude-gqas-setup.md)
- [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/decision-logic.md](agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/decision-logic.md)
- [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/e2e-eval-template.yaml](agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/e2e-eval-template.yaml)
- [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/gqas-preflight.md](agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/gqas-preflight.md)
- [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/inputs-template.yaml](agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/inputs-template.yaml)

</details>



## Purpose and Scope

This section details the implementation, data flows, configuration schemas, and execution logic of the evaluation (`sop-by-action-eval`, `sop-e2e-inference`) and orchestration (`sop-ft-orchestrate`) agentic plugin packages. These plugins translate natural language requirements and evaluation parameters into structured HTTP requests against the backend microservices, while enforcing budgeting, state tracking, and autonomous diagnostic loops.

Sources: `agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/SKILL.md:1-15`, `agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/SKILL.md:1-6`

---

## 1. Evaluation Skills and API Client

The evaluation plugins interact with the `evaluation-ms` backend service via a shared Python client script, `eval_api_client.py`, located within the skill directories [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/scripts/eval_api_client.py:17-23]().

### `sop-by-action-eval` and `sop-e2e-inference` Workflows

The `sop-by-action-eval` skill executes per-action VLM inference and computes accuracy metrics against isolated action clips [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/SKILL.md:1-10](). The `sop-e2e-inference` skill manages the end-to-end pipeline combining DDM temporal segmentation with VLM action recognition and global scoring [agentic/sop-agentic-ft/plugins/sop-e2e-inference/SKILL.md:1-10]().

Both skills adhere to a three-step protocol:
1. **Parameter Parsing & Overrides**: Maps natural language or explicit overrides to `inputs-template.yaml` fields and writes them to temporary configuration files (`/tmp/by_action_overrides.yaml` or `/tmp/e2e_overrides.yaml`) [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/SKILL.md:20-33]().
2. **Preflight Reachability Check**: Probes the `evaluation-ms` health endpoint via `curl` (`http://${EVAL_HOST:-localhost}:${EVAL_PORT:-32090}/health`) [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/SKILL.md:34-44]().
3. **Execution & Polling via `eval_api_client.py`**: Submits a POST request, polls the job status endpoint periodically, and outputs a structured JSON envelope on `stdout` upon completion [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/SKILL.md:45-60]().

Sources: `agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/SKILL.md:1-118`, `agentic/sop-agentic-ft/plugins/sop-e2e-inference/SKILL.md:1-112`

### Shared API Client Implementation (`eval_api_client.py`)

The `eval_api_client.py` script serves as the unified transport layer for evaluation jobs [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/scripts/eval_api_client.py:17-37](). Key internal functions include:
- `_http_json`: A dependency-free wrapper around `urllib.request` handling JSON serialization, custom headers, and `HTTPError` parsing [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/scripts/eval_api_client.py:86-102]().
- `_build_request`: Constructs and validates payload dictionaries, filtering out `None` values to prevent schema violations in Pydantic models (such as `ResolutionConfig` which uses `extra='forbid'`) [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/scripts/eval_api_client.py:129-168]().
- `_resolve_host_output_dir`: Maps container-side paths (`/workspace/sop-eval-ms/assets/results`) back to the host file system using `host_results_root` [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/scripts/eval_api_client.py:171-179]().

Sources: `agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/scripts/eval_api_client.py:1-186`

### Evaluation Input Templates

The inputs template (`inputs-template.yaml`) defines required identifiers and hyperparameter options for evaluation jobs [agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/references/inputs-template.yaml:1-74]().

```yaml
# Minimum required fields for by-action evaluation
training_job_id: <training_job_uuid>
val_dataset_id: <val_dataset_uuid>
host_results_root: /abs/path/to/results
backend: vllm
fps: 8
temperature: 0.0
```

Sources: `agentic/sop-agentic-ft/plugins/sop-by-action-eval/references/inputs-template.yaml:1-75`, `agentic/sop-agentic-ft/plugins/sop-e2e-inference/references/inputs-template.yaml:1-103`

### Diagram: Natural Language Space to Code Entity Space (Evaluation Pipeline)

```mermaid
graph TD
    NL[""NaturalLanguageRequest: Run By-Action or E2E Evaluation""] --> Skill[""SkillInvocation: /sop-by-action-eval or /sop-e2e-inference""]
    Skill --> ClientScript[""PythonScript: eval_api_client.py""]
    ClientScript --> BuildReq[""Function: _build_request()""]
    ClientScript --> HttpCall[""Function: _http_json()""]
    HttpCall --> EvalMsService[""HTTPService: evaluation-ms endpoint /api/v1/evaluation""]
    EvalMsService --> OutputResolver[""Function: _resolve_host_output_dir()""]
    OutputResolver --> StdoutJSON[""JSONEnvelope: stdout stream""]

    subgraph CodeEntitySpace
        ClientScript
        BuildReq
        HttpCall
        OutputResolver
    end

    subgraph NaturalLanguageSpace
        NL
        Skill
    end
```

Sources: `agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/SKILL.md:1-51`, `agentic/sop-agentic-ft/plugins/sop-evaluation-plugin/skills/sop-by-action-eval/scripts/eval_api_client.py:86-179`

---

## 2. Orchestration Plugin (`sop-ft-orchestrate`)

The `sop-ft-orchestrate` plugin manages an autonomous end-to-end loop: Import $\rightarrow$ Augment $\rightarrow$ DDM Train $\rightarrow$ VLM Train $\rightarrow$ Evaluate $\rightarrow$ RCA [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/SKILL.md:1-5].

### Iteration Budget and State Tracking

Execution is bounded by `max_pipeline_iterations` (default 8) tracked inside `run_state.yaml` [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/SKILL.md:21-37](). Iterations are categorized into:
- `substantive`: Retraining steps or configuration adjustments that consume budget [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/SKILL.md:39-47]().
- `eval-only`: Threshold sweeps or re-evaluations using existing checkpoints, which do not count against the budget [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/SKILL.md:39-47]().
- `infrastructure`: Automated code or container fixes [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/SKILL.md:39-47]().

Sources: `agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/SKILL.md:21-50`

### Decision Logic and Re-run Scope

The pipeline separates failures along two independent axes (DDM temporal boundary detection vs. VLM action recognition) [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/decision-logic.md:3-16](). Depending on the RCA recommendation, the orchestrator minimizes compute costs by selectively re-running phases:
- `eval-config-change` (threshold): Re-evaluates E2E metrics only (~2 min) [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/decision-logic.md:21-30]().
- `training-config-change` (DDM): Retrains DDM and re-evaluates E2E (~15 min) [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/decision-logic.md:21-30]().
- `augment-config-change`: Re-augments dataset, retrains VLM, and re-evaluates both by-action and E2E (~2+ hours) [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/decision-logic.md:21-30]().

Sources: `agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/decision-logic.md:1-53`

### Orchestrator Hooks and Gate Script

Claude plugin hooks (`hooks.json`) intercept tool use (`PreToolUse`) and session termination (`Stop`) events to enforce orchestration gates via `sop_iter_gate.py` [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/hooks/hooks.json:1-34]().

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Skill",
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"${CLAU_PLUGIN_ROOT}/skills/sop-ft-orchestrate/scripts/sop_iter_gate.py\" --event pretooluse"
          }
        ]
      }
    ]
  }
}
```

Sources: `agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/hooks/hooks.json:1-34`

### Templates and Configuration Guides

The plugin bundles configuration templates for augmentation and evaluation tasks:
- `augment-config-guide.md`: Documents DMCQ confusion mapping, WMCQ uniform chunking configurations, and `sequential_mcq` constraints [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/augment-config-guide.md:1-84]().
- `by-action-eval-template.yaml`: Parameter template instantiated per iteration for by-action evaluations [agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/by-action-eval-template.yaml:1-50]().

Sources: `agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/augment-config-guide.md:1-85`, `agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/by-action-eval-template.yaml:1-51`

### Diagram: Natural Language Space to Code Entity Space (Orchestration Loop)

```mermaid
graph TD
    NLGoal[""NaturalLanguagePrompt: Autonomous Fine-Tuning Request""] --> OrchestrateSkill[""SkillEntity: sop-ft-orchestrate""]
    OrchestrateSkill --> HookSystem[""HookConfig: hooks.json""]
    HookSystem --> GateScript[""PythonScript: sop_iter_gate.py""]
    GateScript --> StateManager[""StatePersistence: run_state.yaml""]
    StateManager --> DecisionEngine[""DecisionLogic: decision-logic.md Rules""]
    DecisionEngine --> PhaseSelector[""ExecutionRouter: Augment / Train / Evaluate""]

    subgraph CodeEntitySpace
        HookSystem
        GateScript
        StateManager
        DecisionEngine
        PhaseSelector
    end

    subgraph NaturalLanguageSpace
        NLGoal
        OrchestrateSkill
    end
```

Sources: `agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/hooks/hooks.json:1-34`, `agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/SKILL.md:21-47`, `agentic/sop-agentic-ft/plugins/sop-ft-orchestrate-plugin/skills/sop-ft-orchestrate/references/decision-logic.md:1-53`

---

# Page: VSS Integration Skills (vss-sop-skills)

# VSS Integration Skills (vss-sop-skills)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



## Purpose and Scope

The `vss-sop-skills` package (`agentic/vss-sop-skills/`) provides agentic coding assistant lifecycle skills (`vss-sop-build`, `vss-sop-deploy`, and `vss-sop-test`), helper utilities (`sop-build`), reference documentation, and automation scripts. These components integrate NVIDIA Video Streaming Server (VSS) workflows with the DeepStream SOP inference microservice for end-to-end Standard Operating Procedure compliance monitoring.

Sources: [README.md:29-30](), [README.md:120-125]()

---

## Lifecycle Skills (`vss-sop-build`, `vss-sop-deploy`, `vss-sop-test`)

The package is structured around three core lifecycle phases invoked by AI coding agents to provision and validate the VSS integration:

- **`vss-sop-build`**: Responsible for compiling integration assets, container images, and scaffolding necessary to couple VSS streams with the DeepStream inference pipeline. It relies on architectural reference diagrams located at `agentic/vss-sop-skills/vss-sop-build/references/diagrams/VSS SOP Blueprint Architecture.png`.
- **`vss-sop-deploy`**: Manages the orchestration and deployment manifests, environment setup, and runtime container execution for the integrated VSS-SOP deployment pipeline.
- **`vss-sop-test`**: Executes verification routines, API endpoint tests, and telemetry validations against the deployed VSS integration components.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_BUILD[""Build VSS Integration Pipeline""]
        NL_DEPLOY[""Deploy VSS SOP Service""]
        NL_TEST[""Test VSS Telemetry & Inference""]
    end

    subgraph "Code Entity Space"
        SKILL_BUILD[""vss-sop-build Lifecycle Skill""]
        SKILL_DEPLOY[""vss-sop-deploy Lifecycle Skill""]
        SKILL_TEST[""vss-sop-test Lifecycle Skill""]
        ARCH_REF[""VSS SOP Blueprint Architecture.png""]
    end

    NL_BUILD --> SKILL_BUILD
    NL_DEPLOY --> SKILL_DEPLOY
    NL_TEST --> SKILL_TEST
    SKILL_BUILD --> ARCH_REF
```
*Figure 1: Mapping natural language orchestration requests to `vss-sop-skills` lifecycle skill entities.*

Sources: [README.md:29-30](), [README.md:120-125]()

---

## Helper Utilities, References, and Scaffolding (`sop-build`)

The `sop-build` helper utility coordinates asset generation and deployment-reference scaffolding. During build execution, reference files and scaffolding are copied into deployment targets. 

Because these reference components represent scaffolding rather than core skill runtime logic, they are explicitly omitted from unit-test code coverage measurements in the monorepo CI pipelines via `.coveragerc`:

```ini
# Deployment-reference scaffolding copied into deployments/ at build time;
# not skill runtime logic and not unit-tested in CI.
**/vss-sop-skills/**/references/**
```

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_HELPER[""Run sop-build helper utility""]
    end

    subgraph "Code Entity Space"
        SOP_BUILD_HELPER[""sop-build Helper Script""]
        REF_SCAFFOLD[""vss-sop-skills/references/**""]
        COVERAGE_CFG[".coveragerc"]
    end

    NL_HELPER --> SOP_BUILD_HELPER
    SOP_BUILD_HELPER --> REF_SCAFFOLD
    REF_SCAFFOLD -.->|"omitted from analysis"| COVERAGE_CFG
```
*Figure 2: Data flow between the `sop-build` helper utility, reference scaffolding, and coverage configurations.*

Sources: [.coveragerc:13-15](), [README.md:29-30]()

---

## Security, Configuration, and Test Suite Exclusions

Integration deployments often require sensitive credentials, API keys, or endpoint configurations. The `vss-sop-skills` package secures these artifacts by enforcing strict ignore patterns:

- **`.secret` Isolation**: Local configuration files and environment secrets are isolated to prevent accidental version control check-ins, matching the exclusion rule in `.gitignore`:
  ```text
  agentic/vss-sop-skills/.secret
  ```
- **Test Suite Integration**: The skills include their own test suites designed to validate generated build artifacts, deployment parameters, and telemetry connections without exposing credential stores.

Sources: [.gitignore:1-2](), [README.md:29-30]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)
- [agentic/ds-sop-skills/README.md](agentic/ds-sop-skills/README.md)
- [agentic/ds-sop-skills/deepstream-sop/references/skill_11_env_variables.md](agentic/ds-sop-skills/deepstream-sop/references/skill_11_env_variables.md)

</details>



## Purpose and Scope

This wiki page defines the core domain terms, technical abbreviations, architecture components, model artifacts, and key software classes used across the `sop-monitoring-blueprints` repository. Each entry includes operational context, architectural roles, and precise code citations to help developers navigate the training microservices (`sop-training-bp`), inference microservices (`sop-inference-bp`), and agentic skill packages (`ds-sop-skills`, `sop-agentic-ft`, `vss-sop-skills`).

Sources: [README.md:1-43](), [THIRD_PARTY_NOTICES.md:1-25]()

---

## Core Domain Concepts

### Blueprint (bp)
A modular, production-ready reference design package containing end-to-end architectures, container definitions, configuration templates, and microservices for a specific workflow (e.g., training vs. real-time inference).
- **Context:** The repository is split into training (`sop-training-bp`) and inference (`sop-inference-bp`) blueprints.
- Sources: [README.md:16-30]()

### Skill / Plugin / Marketplace
An AI coding assistant extension mechanism (supporting Claude Code and OpenAI Codex) that bundles markdown instructions (`SKILL.md`), reference documentation catalogs (`references/`), and prompt templates (`example_sop_prompt.md`, `eval_sop_prompt.md`) to automate code generation, debugging, evaluation, and microservice orchestration.
- **Context:** Organized into `sop-agentic-ft`, `ds-sop-skills`, and `vss-sop-skills`.
- Sources: [README.md:25-30](), [agentic/ds-sop-skills/README.md:32-52]()

### SOP (Standard Operating Procedure)
A set of step-by-step instructions compiled by an organization to help workers carry out complex routine operations. In this blueprint, SOP compliance refers to automated, real-time monitoring of video feeds to detect missing, out-of-order, or incorrectly executed steps.
- **Context:** Governed by configuration schemas and evaluated by downstream compliance checkers.
- Sources: [README.md:16-18](), [agentic/ds-sop-skills/README.md:13-24]()

### RCA (Root Cause Analysis)
The structured diagnostic process facilitated by agentic fine-tuning skills and evaluation logs to identify why an inference pipeline or fine-tuned model diverged from expected SOP behavior or failed accuracy KPIs.
- **Context:** Implemented within the evaluation and orchestration agentic plugins.
- Sources: [README.md:27]()

### VSS (Video Streaming Server)
An enterprise video management and streaming integration layer that connects physical security cameras and live RTSP streams to downstream AI microservices.
- **Context:** Integrated via the `vss-sop-skills` package (`vss-sop-build`, `vss-sop-deploy`, `vss-sop-test`).
- Sources: [README.md:29](), [agentic/ds-sop-skills/README.md:16-24]()

---

## Models and Architectures

### Cosmos-Reason / Cosmos3-Nano
NVIDIA foundation Vision-Language Models (VLMs) optimized for spatial-temporal reasoning. `Cosmos3-Nano` provides the multimodal backbone (vision tower + language model) which is extracted and fine-tuned for action classification and SOP compliance reasoning.
- **Context:** Extracted via `convert_model_to_vlm_safetensors.py` and served via `vllm_inference.py`.
- Sources: [README.md:58-71](), [agentic/ds-sop-skills/README.md:19]()

### DDM / DDM-Net (Generic Event Boundary Detection Net)
A deep learning model architecture used for temporal action segmentation and Generic Event Boundary Detection (GEBD). It identifies precise temporal start and end boundaries of actions within streaming video.
- **Context:** Vendored under `microservices/sop-training-bp/microservices/ddm-training-ms/ddm/` and deployed in DeepStream via Triton CAPI.
- Sources: [THIRD_PARTY_NOTICES.md:16-24](), [agentic/ds-sop-skills/README.md:18]()

### GEBD (Generic Event Boundary Detection)
The computer vision task of detecting natural moments where one action or event transitions into another in an unedited video stream, independent of specific semantic labels.
- **Context:** Executed in Stage 1 of the DeepStream pipeline using DDM checkpoints (`DDM_MODEL_PATH`).
- Sources: [agentic/ds-sop-skills/README.md:18](), [agentic/ds-sop-skills/deepstream-sop/references/skill_11_env_variables.md:20-35]()

### safetensors
A safe, fast, and simple tensor serialization format designed by Hugging Face for securely storing model weights without arbitrary code execution vulnerabilities.
- **Context:** Used for exporting fine-tuned checkpoints from the Cosmos-Reason training pipeline.
- Sources: [README.md:58-71]()

### TAO Backbone
The underlying PyTorch feature extraction backbone (`tao_pytorch_backbone_v2`) utilized by DDM-Net for visual feature extraction.
- **Context:** Vendored under `ddm/DDM-Net/modeling/tao_pytorch_backbone_v2/` under Apache-2.0 licensing.
- Sources: [THIRD_PARTY_NOTICES.md:52-60]()

---

## QA Augmentation Types

The data generation pipeline (`data-generation-pipeline`) programmatically generates various Question-Answering (QA) pair types using LLM NIMs to augment training datasets for VLM fine-tuning:

| Abbreviation | QA Type Name | Description |
| :--- | :--- | :--- |
| **GQA** | General Question Answering | Standard video-text query pairs assessing overall activity. |
| **BCQA** | Boundary-Conditioned QA | Questions focused on precise action start and end timestamps. |
| **MCQA** | Multiple-Choice QA | Questions testing correct action sequencing and classification. |
| **DMCQA** | Dense Multi-Choice QA | Complex multi-step action discrimination queries. |
| **DSQA** | Dense Sequence QA | Step-by-step procedural order verification queries. |
| **ENQA** | Error-Narration QA | Queries evaluating missing or violated SOP steps. |
| **WMCQ** | Whole-Model Compliance Query | Comprehensive multi-action compliance verification prompts. |

Sources: [README.md:50-55](), [agentic/ds-sop-skills/README.md:11-20]()

---

## DeepStream & Inference Pipeline Components

### DeepStream
NVIDIA's GPU-accelerated streaming analytics toolkit used to build high-performance video processing pipelines.
- **Context:** Powers Stage 1 of the SOP inference microservice via `ds_3d_action_pipeline.py`.
- Sources: [README.md:23](), [agentic/ds-sop-skills/README.md:7-12]()

### Triton CAPI
The Triton C-API integration within DeepStream pipelines that enables direct, in-process execution of models (such as the DDM temporal segmentation network) via Triton Inference Server backends without network overhead.
- **Context:** Configured in the inference microservice model repository.
- Sources: [README.md:23]()

### nvdspreprocess
A DeepStream plugin (`nvdspreprocess`) responsible for custom tensor scaling, cropping, normalization, and color format conversion before passing frames into inference models.
- **Context:** Configured via `nvds preprocess` config files in the inference blueprint.
- Sources: [agentic/ds-sop-skills/README.md:11-18]()

### pylonsrc
A GStreamer source plugin (`gst-plugin-pylon`) that interfaces directly with Basler GigE industrial cameras (`a2A2048-37gcPRO`, etc.) to stream raw frames into the DeepStream pipeline.
- **Context:** Controlled via camera configuration parameters and `.pfs` camera profiles.
- Sources: [agentic/ds-sop-skills/README.md:16-21](), [agentic/ds-sop-skills/deepstream-sop/references/skill_11_env_variables.md:74-88]()

### SSE (Server-Sent Events)
A lightweight HTTP-based protocol enabling a client to receive automatic updates from a server via an incoming HTTP connection.
- **Context:** Used by the OpenAI-compatible `/v1/chat/completions` endpoint to stream real-time SOP compliance results and VLM reasoning chunks.
- Sources: [agentic/ds-sop-skills/README.md:11-15]()

### TTFC (Time to First Chunk)
A performance latency metric measuring the duration from when a video processing request is initiated until the first inference chunk or compliance result is emitted.
- **Context:** Measured during inference benchmarking workflows.
- Sources: [README.md:104-108]()

### C2C (Camera-to-Cloud / Clip-to-Client)
An end-to-end latency metric tracking the time elapsed from when an action occurs in the physical camera view (or input video clip) to when the corresponding compliance notification reaches the client or messaging broker.
- **Context:** Benchmarked using test harness scripts in the inference evaluation suite.
- Sources: [README.md:104-108]()

---

## Core Code Classes and Configuration Artifacts

### `actions.json`
The primary JSON configuration file defining the strict sequential order of steps for a given Standard Operating Procedure, including designations for mandatory versus skippable actions and unordered action groups.
- **Context:** Parsed by `missing_number_detector.py` to validate step execution sequences.
- Sources: [agentic/ds-sop-skills/README.md:135-174](), [agentic/ds-sop-skills/deepstream-sop/references/skill_11_env_variables.md:64-73]()

### `SOPProcessManager`
The central coordinator class in the inference microservice that manages multiple concurrent video streams, request lifecycles, and queue allocations.
- **Context:** Instantiated by the FastAPI server layer upon receiving inference requests.
- Sources: [agentic/ds-sop-skills/README.md:10-12]()

### `SOPVideoProcessor`
The per-request processing engine that executes the four-stage inference pipeline: DeepStream GEBD execution, clip post-processing, VLM inference, and SOP compliance checking.
- **Context:** Operates downstream of `SOPProcessManager` for each active sensor stream.
- Sources: [agentic/ds-sop-skills/README.md:10-12]()

---

## Natural Language Space to Code Entity Mapping

To bridge high-level architectural concepts with actual codebase symbols, the following diagrams map domain entities and natural language features to their corresponding classes, modules, and scripts.

### Diagram: Natural Language Architecture to Code Modules

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        SOP_Mon["SOP Compliance Monitoring"]
        VLM_Reason["Vision-Language Reasoning"]
        TemporalSeg["Temporal Action Detection"]
        CamInput["Industrial Camera Feed"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        SOPProc["SOPVideoProcessor & SOPProcessManager"]
        VLMInf["vllm_inference.py & SOPChecker"]
        DDMNet["ds_3d_action_pipeline.py (DDM-Net)"]
        PylonSrc["pylonsrc (gst-plugin-pylon)"]
    end

    CamInput --> PylonSrc
    TemporalSeg --> DDMNet
    VLM_Reason --> VLMInf
    SOP_Mon --> SOPProc

    PylonSrc --> SOPProc
    DDMNet --> SOPProc
    VLMInf --> SOPProc
```
Sources: [README.md:16-30](), [agentic/ds-sop-skills/README.md:7-24]()

### Diagram: Inference Pipeline Stage to Implementation Classes

```mermaid
graph TD
    subgraph PipelineStages ["Inference Stages"]
        API["FastAPI /v1/chat/completions"]
        Stage1["Stage 1: GEBD Pipeline"]
        Stage2["Stage 2: Clip Post-Process"]
        Stage3["Stage 3: VLM Inference"]
        Stage4["Stage 4: SOP Checker"]
    end

    subgraph CodeSymbols ["Code Classes & Files"]
        API_Server["api_server.py"]
        ProcMgr["SOPProcessManager"]
        VideoProc["SOPVideoProcessor"]
        Pipeline["ds_3d_action_pipeline.py"]
        PostProc["clip_post_processor.cpp"]
        VLMClient["vllm_inference.py"]
        Checker["missing_number_detector.py"]
    end

    API --> API_Server
    API_Server --> ProcMgr
    ProcMgr --> VideoProc
    
    VideoProc --> Stage1
    Stage1 --> Pipeline
    
    VideoProc --> Stage2
    Stage2 --> PostProc
    
    VideoProc --> Stage3
    Stage3 --> VLMClient
    
    VideoProc --> Stage4
    Stage4 --> Checker
```
Sources: [agentic/ds-sop-skills/README.md:10-24](), [agentic/ds-sop-skills/deepstream-sop/references/skill_11_env_variables.md:8-73]()