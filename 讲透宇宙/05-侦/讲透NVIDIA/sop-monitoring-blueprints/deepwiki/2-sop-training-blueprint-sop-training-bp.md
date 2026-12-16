<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/sop-monitoring-blueprints · page 2 SOP Training Blueprint (sop-training-bp) · fetched 2026-11-24 -->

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

