<!-- source: DeepWiki mcp.deepwiki.com · repo guillaumemeyer/watermarks-remover · page 1 Overview · fetched 2026-11-28 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/remove-ai-marks/SKILL.md](skills/remove-ai-marks/SKILL.md)
- [skills/remove-ai-marks/references/removal-matrix.md](skills/remove-ai-marks/references/removal-matrix.md)

</details>



`watermarks-remover` is a specialized toolkit and agent skill designed to identify and strip multi-vendor AI provenance marks from text and files [README.md:16-17](). The project bridges agent workflows and deterministic Python machinery, providing hygiene and privacy on content you own [README.md:16-17]().

Sources: [README.md:16-17]()

## The Split: Agent Skills and HTTP Service

The architecture is split into a thin agent skill (`skills/remove-ai-marks/`) and a robust HTTP service (`service/`) [README.md:16-17](). Because the skill ships no Python dependencies and acts purely as an HTTP client via `curl`, the agent host requires no specialized runtimes [README.md:34](), [skills/remove-ai-marks/SKILL.md:26-29](). All deterministic parsing, metadata stripping, and script execution reside within the backend service, while optional heavy modules (such as ML-based detectors and pixel-removal backends) run in isolated containers [skills/remove-ai-marks/SKILL.md:26-29]().

Sources: [README.md:16-17](), [skills/remove-ai-marks/SKILL.md:26-29]()

## The Three-Layer Watermark Model

Watermark removal is organized into a three-layer taxonomy that targets different stages of embedding:

| Layer | Target | Mechanism | Code Modules |
| :--- | :--- | :--- | :--- |
| **Layer A** | Invisible Unicode, exotic spaces, bidi controls, tag characters [README.md:18]() | Deterministic codepoint filtering and normalization | `service/scripts/text_unicode.py` [README.md:18]() |
| **Layer B** | Statistical token-sampling and generative watermarks [README.md:19]() | Agent rewrites and optional iterative paraphrasing/MLM | `service/scripts/rewrite_text.py` [README.md:19]() |
| **Files** | Container metadata, C2PA, EXIF, XMP, and document properties [README.md:20]() | Format-specific container parsing and tag stripping | `service/scripts/image_meta.py`, `service/scripts/container_meta.py`, `service/scripts/av_meta.py` [README.md:20]() |

Sources: [README.md:18-20]()

## Supported Formats and Ecosystems

The tool targets provenance implementations from major AI providers and open-weight ecosystems [README.md:24]():
*   **Vendors:** Claude (Anthropic), Gemini / SynthID-Text, OpenAI provenance surfaces, and open-LLM Kirchenbauer-style (green-list) or keyed-Gumbel / EXP marks [README.md:24]().
*   **Containers & Media:** PNG, JPEG, WebP, AVIF, HEIC, BMP, GIF, TIFF, SVG, PDF, DOCX, XLSX, PPTX, EPUB, ODT, HTML, Markdown, MP4/MOV/M4A/M4V, WAV, MP3, FLAC [README.md:22]().

Sources: [README.md:22](), [README.md:24]()

## Repository Layout

The codebase is organized into discrete functional directories:
*   `service/`: The core Python service, HTTP API server (`server.py`), and processing scripts (`scripts/`) [README.md:29]()
*   `skills/`: Agent skill definitions, packaging configs, and reference documentation (`remove-ai-marks/`) [README.md:28]()
*   `tests/`: Comprehensive unit and integration test suites covering text, image, AV, container, and PDF modules
*   `benchmarks/`: Evaluation harnesses, text corpora, and performance benchmarking scripts
*   `stealer/`: Research modules for black-box watermark estimation and analysis

Sources: [README.md:28-29]()

## System Architecture & Code Entity Mapping

The following diagram maps high-level user actions to their respective entry-point scripts and processing modules within the codebase.

Title: High-Level Processing Flow
```mermaid
graph TD
    User["User/Agent"] -- "HTTP Request" --> Server["server.py"]
    Server -- "Inspects" --> Inspect["inspect_file.py"]
    Server -- "Cleans" --> Clean["clean_file.py"]

    subgraph "Core Processing Modules"
        Inspect --> ImageMeta["image_meta.py"]
        Inspect --> ContainerMeta["container_meta.py"]
        Inspect --> TextUnicode["text_unicode.py"]

        Clean --> TextUnicode
        Clean --> Rewrite["rewrite_text.py"]
        Clean --> ImageMeta
        Clean --> ContainerMeta
    end

    subgraph "External Tooling"
        ImageMeta --> C2PA["c2patool"]
        ContainerMeta --> Exif["exiftool"]
        Rewrite --> Ollama["Ollama / OpenAI API"]
    end
```
Sources: [README.md:16-22](), [skills/remove-ai-marks/SKILL.md:67-80]()

The repository structure isolates agent interfaces from testing, benchmarking, and research components:

Title: Repository Directory Layout
```mermaid
graph DIR
    Root["Repository Root"]
    Root --> Service["service/"]
    Root --> Skills["skills/"]
    Root --> Tests["tests/"]
    Root --> Benchmarks["benchmarks/"]
    Root --> Stealer["stealer/"]

    subgraph "Service Directory"
        Service --> Scripts["scripts/"]
        Service --> Dockerfile["Dockerfile"]
    end

    subgraph "Skills Directory"
        Skills --> RemoveAIMarks["remove-ai-marks/"]
        RemoveAIMarks --> SkillMD["SKILL.md"]
        RemoveAIMarks --> Refs["references/"]
    end
```
Sources: [README.md:28-29]()

## Child Pages

For detailed instructions and deeper technical context, refer to the following child pages:
*   [Getting Started](#1.1) — Prerequisites, service execution, installer targets, test suite commands, and configuration.
*   [Ethics and Intended Use](#1.2) — Ethical guidelines, appropriate use cases, honesty-in-reports principles, and license notes.

Sources: [README.md:29-50](), [README.md:127-130]()

---

