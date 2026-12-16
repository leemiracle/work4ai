<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/DeepStream · page 9 AI Coding Agent Skills & Example Prompts · fetched 2026-11-22 -->

# AI Coding Agent Skills & Example Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/README.md](skills/README.md)

</details>



## Purpose & Scope

The DeepStream codebase includes an agentic skills framework under `skills/` and `.claude/skills`, designed to accelerate video analytics application development using AI coding assistants such as Cursor and Claude Code [skills/README.md:6-8](). This framework provides domain-specific knowledge packages, reference documentation, validation guardrails, and executable scripts that guide AI agents to produce idiomatic C, Python (`pyservicemaker`), and configuration artifacts [skills/README.md:91-95](). 

This parent page provides a high-level overview of the twenty-one available agentic skills, installation workflows, and the companion `example_prompts/` catalog [skills/README.md:75-95](). For detailed technical references, see the child pages:
- **[Available Skills Reference](#9.1)** — Detailed breakdowns for `deepstream-dev`, pipeline generators, config auditors, profilers, import tools, and RTVI/AMC microservices.
- **[Example Prompts Catalog](#9.2)** — Pre-built prompt specifications for video inference, multi-stream tracking, VLM pipelines, and parallel inference.
- **[Skill Evaluation & Benchmarks](#9.3)** — Validation datasets (`evals/evals.json`), benchmark reports, and skill-card metadata.

---

## 9.1. Agentic Skills Framework & Installation

An **agentic skill** is a structured knowledge package conforming to the standard `SKILL.md` convention [skills/README.md:91-93](). It encapsulates reference files, preflight check scripts, and automation hooks that allow AI assistants to query deep architectural details without manual file referencing [skills/README.md:89-93]().

### Ecosystem Overview
The framework ships twenty-one distinct skills categorized into core development, inspection, generation, auditing, profiling, model onboarding, and application-specific microservices [skills/README.md:71-75]():

| Skill Category | Key Skills | Primary Function |
| :--- | :--- | :--- |
| **Core Dev & Pipeline** | `deepstream-dev`, `deepstream-generate-pipeline`, `deepstream-generate-config` | Hand-authoring `pyservicemaker` code, retrieving 270+ verified `gst-launch` patterns [skills/README.md:99-101]() |
| **Inspection & Audit** | `deepstream-inspect-stack`, `deepstream-audit-config`, `deepstream-inspect-rtsp` | Diagnosing CUDA/TensorRT/driver compatibility and auditing configuration files |
| **Profiling & Setup** | `deepstream-profile-pipeline`, `deepstream-setup-on-wsl`, `deepstream-build-compute-stack` | Nsight Systems profiling and host provisioning for x86 and Jetson |
| **Model & Vision** | `deepstream-import-vision-model`, `deepstream-eval-and-finetune` | End-to-end model onboarding and AutoML fine-tuning pipelines |
| **Domain Apps & RTVI** | `deepstream-run-mv3dt`, `deepstream-sop`, `rtvi-cv-*`, `rtvi-vlm-*`, `amc-*` | Multi-view 3D tracking, SOP compliance, VSS alerts, and AutoMagicCalib stacks |

Sources: [skills/README.md:54-74](), [skills/README.md:97-101]()

### Natural Language to Code Mapping (Core Framework)
The following diagram illustrates how user intent in natural language is transformed into concrete DeepStream SDK code entities via the agentic skills framework.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["'Create a pyservicemaker pipeline'"]
        B["'Audit deepstream-app configuration'"]
        C["'Import YOLOv11 ONNX model'"]
    end

    subgraph "AgenticSkillLayer"
        D["deepstream-dev"]
        E["deepstream-audit-config"]
        F["deepstream-import-vision-model"]
    end

    subgraph "CodeEntitySpace"
        G["pyservicemaker.Pipeline"]
        H["nvds_config_file_parser"]
        I["nvinfer / NvDsInferContext"]
    end

    A --> D --> G
    B --> E --> H
    C --> F --> I
```
Sources: [skills/README.md:54-61](), [skills/README.md:97-101]()

For complete documentation on each skill's usage, inputs, and outputs, see **[Available Skills Reference](#9.1)**.

---

## 9.2. Example Prompts Catalog

The top-level `example_prompts/` directory provides production-ready prompt templates designed to be executed with AI coding assistants alongside the `deepstream-dev` and `import-vision-model` skills [skills/README.md:75-86](). These prompts supply strict architectural constraints, expected input formats, and target performance metrics.

### Featured Prompt Categories
* **Video Inference & Tracking**: Multi-stream RTSP ingestion with `nvstreammux` and `nvmultiobjecttracker` [skills/README.md:75]().
* **Vision-Language Models (VLM) & RTVI**: Real-time video intelligence pipelines bridging visual encoders with multimodal LLMs and Kafka messaging [skills/README.md:73]().
* **Parallel Inference & Analytics**: Branched pipelines utilizing `nvdsmetamux` and `nvdsanalytics` spatial filtering [skills/README.md:58]().

### Natural Language to Artifact Flow
This diagram maps prompt inputs to generated DeepStream configuration and code artifacts.

```mermaid
graph LR
    subgraph "PromptInputs"
        P1["rtvi_vlm_core_app.md"]
        P2["import_vision_model_detection_pipeline.md"]
    end

    subgraph "AgentProcessing"
        Agent["AIAssistant"]
    end

    subgraph "GeneratedArtifacts"
        A1["src/rtvi_app/main.py"]
        A2["models/yolov11/engine.plan"]
        A3["configs/nvinfer_config.txt"]
    end

    P1 --> Agent
    P2 --> Agent
    Agent --> A1
    Agent --> A2
    Agent --> A3
```
Sources: [skills/README.md:75-86]()

For the complete catalog of prompts, parameter configurations, and expected outputs, see **[Example Prompts Catalog](#9.2)**.

---

## 9.3. Skill Evaluation & Benchmarks

To ensure the reliability and correctness of generated code and agent workflows, the framework maintains an evaluation suite located under skill-specific `evals/` directories and BENCHMARK reports [skills/README.md:34]().

* **Evaluation Datasets (`evals.json`)**: Curated test cases assessing code generation accuracy, configuration validity, and model conversion success rates.
* **Skill Metadata (`skill-card.md`)**: Embedded performance cards tracking token efficiency, tool invocation success, and execution preflight criteria.

For details on test harnesses, validation scripts, and benchmark metrics, see **[Skill Evaluation & Benchmarks](#9.3)**.

---

## Related Child Pages

- [Available Skills Reference](#9.1)
- [Example Prompts Catalog](#9.2)
- [Skill Evaluation & Benchmarks](#9.3)

---

