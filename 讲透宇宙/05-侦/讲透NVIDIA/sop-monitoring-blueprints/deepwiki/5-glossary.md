<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/sop-monitoring-blueprints · page 5 Glossary · fetched 2026-11-24 -->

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