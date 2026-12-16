<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/sop-monitoring-blueprints · page 1 Overview · fetched 2026-11-24 -->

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

