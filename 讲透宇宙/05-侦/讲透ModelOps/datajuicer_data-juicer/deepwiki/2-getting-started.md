<!-- source: DeepWiki mcp.deepwiki.com · repo datajuicer/data-juicer · page 2 Getting Started · fetched 2026-11-28 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_juicer/core/__init__.py](data_juicer/core/__init__.py)
- [data_juicer/core/analyzer.py](data_juicer/core/analyzer.py)
- [data_juicer/core/data/dj_dataset.py](data_juicer/core/data/dj_dataset.py)
- [data_juicer/core/ray_analyzer.py](data_juicer/core/ray_analyzer.py)
- [data_juicer/utils/logger_utils.py](data_juicer/utils/logger_utils.py)
- [demos/analyze_simple/ray_analyzer.yaml](demos/analyze_simple/ray_analyzer.yaml)
- [docs/Distributed.md](docs/Distributed.md)
- [docs/Distributed_ZH.md](docs/Distributed_ZH.md)
- [docs/tutorial/Installation.md](docs/tutorial/Installation.md)
- [docs/tutorial/Installation_ZH.md](docs/tutorial/Installation_ZH.md)
- [docs/tutorial/QuickStart.md](docs/tutorial/QuickStart.md)
- [docs/tutorial/QuickStart_ZH.md](docs/tutorial/QuickStart_ZH.md)
- [tests/config/demo_4_test_bad_val.yaml](tests/config/demo_4_test_bad_val.yaml)
- [tools/analyze_data.py](tools/analyze_data.py)
- [tools/process_data.py](tools/process_data.py)

</details>



This page guides users through initial setup, environment configuration, basic data processing execution, and specialized multimodal workflows in Data-Juicer. As a parent page, it provides a high-level overview and links to detailed child pages for installation, quick start guides, and video processing initiatives.

Sources: [docs/tutorial/Installation.md:1-5](), [docs/tutorial/QuickStart.md:1-10]()

## Setup and Installation Overview

Getting started with Data-Juicer involves preparing your Python environment, selecting the appropriate installation extras based on your modality requirements (such as NLP, vision, audio, or distributed computing), and verifying your setup [docs/tutorial/Installation.md:1-44](). Data-Juicer supports installation via PyPI (`py-data-juicer`), directly from source using `uv` [docs/tutorial/Installation.md:30-120](), or through pre-built Docker containers [docs/tutorial/Installation.md:147-172]().

For detailed installation instructions, environment dependencies, optional feature groups, and troubleshooting, see [Installation](#2.1).

Sources: [docs/tutorial/Installation.md:1-172](), [pyproject.toml:51-185]()

## Quick Start Workflow

The standard Data-Juicer workflow moves from input data ingestion through a YAML-defined recipe (`process.yaml`) executed by the CLI or Python API to produce clean, AI-ready datasets [docs/tutorial/QuickStart.md:1-138](). 

The following diagram bridges natural language descriptions of the setup and execution steps to the underlying codebase entities.

**Getting Started Workflow to Code Entities**

```mermaid
graph TD
    subgraph "Natural Language Space"
        Install["Install Package & Extras"]
        Recipe["Write YAML Recipe"]
        Run["Run Processing Pipeline"]
        Inspect["Inspect Processed Output"]
    end

    subgraph "Code Entity Space"
        PyProject["pyproject.toml<br/>Dependency Management"]
        DjInstall["tools/dj_install.py<br/>Dependency Resolver"]
        ProcessData["tools/process_data.py<br/>CLI Entry Point"]
        DefaultExec["DefaultExecutor<br/>(executor/default_executor.py)"]
        RayExec["RayExecutor<br/>(executor/ray_executor.py)"]
    end

    Install --> PyProject
    Install --> DjInstall
    Recipe --> ProcessData
    Run --> DefaultExec
    Run --> RayExec
    DefaultExec --> Inspect
    RayExec --> Inspect

    Sources: [tools/process_data.py:18-42](), [docs/tutorial/QuickStart.md:9-92](), [pyproject.toml:51-185]()
```

Sources: [tools/process_data.py:1-45](), [docs/tutorial/QuickStart.md:1-138]()

For a complete walkthrough of a basic processing example, dataset analysis using `dj-analyze` [data_juicer/core/analyzer.py:28-172](), and Python API usage, see [Quick Start Tutorial](#2.2).

Sources: [docs/tutorial/QuickStart.md:1-138](), [data_juicer/core/analyzer.py:28-172]()

## DJ-SORA Project and Advanced Multimodal Processing

Data-Juicer extends beyond standard text processing into large-scale multimodal and video data curation through initiatives like DJ-SORA [docs/Distributed.md:1-20](). This includes specialized video reading backends, captioning, tagging, human track extraction, and distributed video processing pipelines optimized for large foundation models [docs/Distributed.md:1-41]().

The following diagram illustrates how high-level video and multimodal processing tasks map onto distributed and core execution classes in the repository.

**Multimodal Space to Execution Entities**

```mermaid
graph LR
    subgraph "Multimodal Processing Space"
        VideoInput["Video & Cross-Modal Dataset"]
        VideoOps["Video Readers & Splitters"]
    end

    subgraph "Execution Entity Space"
        RayDataset["RayDataset<br/>(core/data/ray_dataset.py)"]
        RayExec["RayExecutor<br/>(core/executor/ray_executor.py)"]
        RayExporter["RayExporter<br/>(core/ray_exporter.py)"]
    end

    VideoInput --> VideoOps
    VideoOps --> RayDataset
    RayDataset --> RayExec
    RayExec --> RayExporter

    Sources: [docs/Distributed.md:16-21](), [data_juicer/core/ray_analyzer.py:49-77]()
```

Sources: [docs/Distributed.md:1-41](), [data_juicer/core/ray_analyzer.py:49-77]()

For an introduction to the DJ-SORA initiative, specialized video operators, and high-quality multimodal dataset curation, see [DJ-SORA Project](#2.3).

Sources: [docs/Distributed.md:1-21]()

---

