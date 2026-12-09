# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [Makefile](Makefile)
- [compose.yaml](compose.yaml)
- [docs/windows-autostart.md](docs/windows-autostart.md)
- [install-skill.sh](install-skill.sh)
- [install_skill.py](install_skill.py)
- [integrations/cursor/clean-user-facing-text.mdc](integrations/cursor/clean-user-facing-text.mdc)
- [service/Dockerfile.markllm](service/Dockerfile.markllm)
- [skills/clean-user-facing-text/references/responsible-use.md](skills/clean-user-facing-text/references/responsible-use.md)
- [skills/clean-user-facing-text/references/watermark-notes.md](skills/clean-user-facing-text/references/watermark-notes.md)
- [skills/remove-ai-marks/references/ethics.md](skills/remove-ai-marks/references/ethics.md)
- [skills/remove-ai-marks/references/vendor-notes.md](skills/remove-ai-marks/references/vendor-notes.md)
- [tests/test_install_skill.py](tests/test_install_skill.py)
- [tests/test_synthid_text_server.py](tests/test_synthid_text_server.py)
- [tests/test_watermark_endpoint.py](tests/test_watermark_endpoint.py)

</details>



## Purpose and Scope

This page provides technical instructions for setting up the `watermarks-remover` environment, configuring environment variables, running the HTTP service, executing `Makefile` targets, deploying agent skills via `install_skill.py`, and executing the test suite. The project utilizes a **stdlib-first** core architecture for maximum portability while supporting optional external binaries and heavy research backends [CONTRIBUTING.md:26-27]().

Sources: [CONTRIBUTING.md:24-30](), [Makefile:1-10]()

---

## Prerequisites and Optional Binaries

The system requires **Python 3.12** for core script execution and testing [CONTRIBUTING.md:26-27](). While core text cleaning and metadata stripping rely entirely on the Python standard library, several specialized file processing and provenance checks leverage optional external binaries.

| Component / Tool | Requirement Level | Purpose in Codebase |
| :--- | :--- | :--- |
| **Python 3.12+** | Mandatory | Core runtime for `service/scripts/` execution and `pytest` suite [CONTRIBUTING.md:26-27](). |
| **`c2patool`** | Optional | Verification and inspection of C2PA Content Credentials in media files [skills/remove-ai-marks/references/vendor-notes.md:9-10](). |
| **`exiftool`** | Optional | Deep XMP/EXIF metadata stripping across containers and PDF documents [docs/windows-autostart.md:1-51](). |
| **`qpdf`** | Optional | Structural PDF rewriting to eliminate incremental update leaks and ghost metadata. |
| **`ghostscript`** | Optional | Deep image pass rungs during complex PDF remediation pipelines. |
| **`ffmpeg`** | Optional | Audio and video container parsing and metadata manipulation (`av_meta.py`) [Makefile:1-10](). |

Sources: [CONTRIBUTING.md:24-30](), [Makefile:1-10](), [skills/remove-ai-marks/references/vendor-notes.md:1-12]()

---

## Configuration (`.env.example`)

The service and its sidecars can be configured by copying `.env.example` to `.env`. Docker Compose automatically loads `.env` from the repository root, though the core HTTP service functions with no configuration by default [.env.example:1-3]().

Key configuration options include:
- `WATERMARKS_SERVER_API_KEY`: Optional bearer token protecting the HTTP API (`Authorization: Bearer <key>`) [.env.example:8-10]().
- `WATERMARKS_SYNTHID_SCORER_URL` & `WATERMARKS_SYNTHID_SCORER_API_KEY`: Endpoints and auth for the heavy SynthID image scoring sidecar [compose.yaml:30-32]().
- `WATERMARKS_REWRITE_BACKEND`, `WATERMARKS_REWRITE_MODEL`, `WATERMARKS_REWRITE_BASE_URL`: Layer B statistical rewrite parameters for local Ollama or OpenAI-compatible endpoints [.env.example:56-63]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        EnvConfig["Environment Configuration (.env)"]
    end

    subgraph "Code Entity Space"
        EnvExample[".env.example"]
        ServerPy["service/scripts/server.py"]
        ComposeYaml["compose.yaml"]
        RewritePy["service/scripts/rewrite_text.py"]
    end

    EnvConfig --> EnvExample
    EnvExample --> ComposeYaml
    ComposeYaml --> ServerPy
    EnvExample --> RewritePy

    style EnvConfig stroke-dasharray: 5 5
    style EnvExample stroke-dasharray: 5 5
```
> Sources: [.env.example:1-63](), [compose.yaml:1-43](), [service/scripts/server.py:1-50]()

Sources: [.env.example:1-63](), [compose.yaml:1-43]()

---

## Running the HTTP Service

The core HTTP service is implemented using the Python standard library (`http.server`) inside `service/scripts/server.py`. It can be run locally via the `Makefile` or via Docker Compose.

### Local Execution
To run the service locally on loopback (`127.0.0.1:8765`):
```bash
make serve
```
This target invokes `service/scripts/server.py` using the detected virtual environment or system Python [Makefile:11-13](), [Makefile:123-124]().

### Containerized Execution
To start the core HTTP service via Docker Compose:
```bash
docker compose up --build -d
```
To bring up the whole infrastructure including optional heavy and harness sidecars:
```bash
docker compose --profile harness --profile heavy up --build -d
```

```mermaid
graph TD
    subgraph "Natural Language Space"
        HTTPService["HTTP Service Bring-Up"]
    end

    subgraph "Code Entity Space"
        MakeServe["Makefile.serve"]
        ServerScript["service/scripts/server.py"]
        HttpServer["http.server.ThreadingHTTPServer"]
        HttpHandler["server.Handler"]
    end

    HTTPService --> MakeServe
    MakeServe --> ServerScript
    ServerScript --> HttpServer
    HttpServer --> HttpHandler

    style HTTPService stroke-dasharray: 5 5
    style MakeServe stroke-dasharray: 5 5
```
> Sources: [Makefile:123-124](), [compose.yaml:20-43](), [service/scripts/server.py:1-100]()

Sources: [Makefile:123-124](), [compose.yaml:20-43](), [service/scripts/server.py:1-100]()

---

## Makefile Targets and Workflow Automation

The repository includes a comprehensive `Makefile` to orchestrate testing, linting, formatting, service management, and skill installation [Makefile:1-171]().

| Target | Command / Implementation | Description |
| :--- | :--- | :--- |
| `test` | `$(PYTHON) -m pytest` | Runs the full `pytest` suite [Makefile:21-23](). |
| `lint` | `$(PYTHON) -m ruff check service tests` | Runs Ruff linter on code [Makefile:24-26](). |
| `format` | `$(PYTHON) -m ruff format --check service tests` | Verifies code formatting [Makefile:27-29](). |
| `serve` | `$(PYTHON) $(SCRIPTS)/server.py` | Starts the local HTTP service [Makefile:123-124](). |
| `compose-up` | `docker compose up --build -d` | Launches the core HTTP container [Makefile:126-127](). |
| `install-skill` | Symlink creation | Links `remove-ai-marks` to `~/.grok/skills` [Makefile:136-139](). |
| `clean` | `rm -rf dist` | Cleans build artifacts [Makefile:170-171](). |

Sources: [Makefile:1-171]()

---

## Agent Skill Installation (`install_skill.py`)

The repository includes `install_skill.py`, which validates and deploys agent skills (`remove-ai-marks` and `clean-user-facing-text`) to various target environments [install_skill.py:1-185]().

Supported installation targets:
- `claude-code`: Installs to `~/.claude/skills/<skill>` for personal use across all projects [install_skill.py:6]()
- `claude-project`: Installs to `<project>/.claude/skills/<skill>` scoped to a single repository [install_skill.py:7]()
- `cowork`: Packages the skill into a `<skill>.zip` upload bundle for account-level sync via `Customize > Skills` on claude.ai [install_skill.py:8-13]()
- `cursor`: Installs to `~/.cursor/skills/<skill>` [install_skill.py:9]()

```mermaid
graph TD
    subgraph "Natural Language Space"
        SkillDeploy["Agent Skill Deployment"]
    end

    subgraph "Code Entity Space"
        InstallScript["install_skill.py"]
        ValidateFn["validate_skill()"]
        ParseFm["parse_frontmatter()"]
        ZipPack["zipfile.ZipFile"]
    end

    SkillDeploy --> InstallScript
    InstallScript --> ValidateFn
    ValidateFn --> ParseFm
    InstallScript --> ZipPack

    style SkillDeploy stroke-dasharray: 5 5
    style InstallScript stroke-dasharray: 5 5
```
> Sources: [install_skill.py:1-185](), [Makefile:136-163]()

Sources: [install_skill.py:1-185](), [Makefile:136-163]()

---

## Running the Test Suite

The test suite is organized under `tests/` and executed using `pytest`. It covers endpoint routing, Unicode cleaning, metadata stripping, sidecar servers, and skill spec compliance [tests/test_watermark_endpoint.py:1-20](), [tests/test_synthid_text_server.py:1-20](), [tests/test_install_skill.py:1-16]().

To run all unit and integration tests:
```bash
make test
```
Or directly via `pytest`:
```bash
python3 -m pytest
```

Sources: [Makefile:21-23](), [tests/test_watermark_endpoint.py:1-70]()

---

# Page: Ethics and Intended Use

# Ethics and Intended Use

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [install-skill.sh](install-skill.sh)
- [install_skill.py](install_skill.py)
- [integrations/cursor/clean-user-facing-text.mdc](integrations/cursor/clean-user-facing-text.mdc)
- [skills/clean-user-facing-text/references/responsible-use.md](skills/clean-user-facing-text/references/responsible-use.md)
- [skills/clean-user-facing-text/references/watermark-notes.md](skills/clean-user-facing-text/references/watermark-notes.md)
- [skills/remove-ai-marks/references/ethics.md](skills/remove-ai-marks/references/ethics.md)
- [skills/remove-ai-marks/references/vendor-notes.md](skills/remove-ai-marks/references/vendor-notes.md)
- [tests/test_install_skill.py](tests/test_install_skill.py)

</details>



The `watermarks-remover` project is designed as a technical utility for privacy, engineering hygiene, and research. Because the tool operates on the boundary of AI transparency and content provenance, its use is governed by a set of ethical guidelines and a strict "honesty-in-reports" principle to prevent misrepresentation of the tool's capabilities.

Sources: `skills/remove-ai-marks/references/ethics.md:1-4]()`, `skills/clean-user-facing-text/references/responsible-use.md:1-7]()`

---

## 1. Ethical Guidelines and Scope

The tool is intended for content that the user owns or is authorized to process [skills/remove-ai-marks/references/ethics.md:3-4](), [skills/clean-user-facing-text/references/responsible-use.md:3-3](). It distinguishes between technical cleaning (removing metadata and invisible characters) and the social context of content disclosure.

### Appropriate vs. Inappropriate Use

| Category | Appropriate Use Cases | Inappropriate Use Cases |
| :--- | :--- | :--- |
| **Privacy** | Stripping tool/device/AI provenance from personal files before sharing [skills/remove-ai-marks/references/ethics.md:7-7](). | Circumventing lawful transparency or platform disclosure rules [skills/remove-ai-marks/references/ethics.md:15-15](). |
| **Hygiene** | Removing invisible Unicode that breaks diffs, search, or copy-paste [skills/remove-ai-marks/references/ethics.md:8-8](). | Academic fraud or misrepresenting AI assistance where disclosure is required [skills/remove-ai-marks/references/ethics.md:14-14](), [skills/clean-user-facing-text/references/responsible-use.md:5-5](). |
| **Research** | Understanding how text and C2PA marks work across different vendors [skills/remove-ai-marks/references/ethics.md:9-9](). | Claiming cleaned content is "human-written" for compliance theater [skills/remove-ai-marks/references/ethics.md:16-16](), [skills/clean-user-facing-text/references/responsible-use.md:4-5](). |

Sources: `skills/remove-ai-marks/references/ethics.md:5-18()`, `skills/clean-user-facing-text/references/responsible-use.md:1-7()`

---

## 2. Honesty-in-Reports Principle

A core requirement for any implementation or agent using this skill is to provide an honest assessment of what was removed. The codebase enforces a distinction between **verifiable** actions and **best-effort** statistical modifications [skills/remove-ai-marks/references/ethics.md:20-28]().

### Data Flow: Reporting and Verification

The following diagram illustrates how the system separates verifiable metadata/Unicode actions from statistical rewrites, bridging Natural Language requests to internal code execution scripts.

**System Reporting and Verification Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserReq["UserRequest: 'Remove AI Marks'"]
        EthicCheck["EthicalContextCheck"]
        FinalReport["FinalHonestyReport"]
    end

    subgraph "CodeEntitySpace"
        CleanFile["clean_file.py"]
        CleanText["clean_text.py"]
        RewriteText["rewrite_text.py"]
        ReportClass["TextInspectReport / ImageInspectReport"]
    end

    UserReq --> EthicCheck
    EthicCheck --> CleanFile
    
    CleanFile --> CleanText
    CleanText --> ReportClass
    
    CleanFile --> RewriteText
    
    ReportClass -- "Verifiable (Unicode counts, metadata tags)" --> FinalReport
    RewriteText -- "Best-Effort (Statistical rewrite)" --> FinalReport
    
    FinalReport -- "Residual Risk Notice" --> UserReq
```
Sources: `install_skill.py:1-15()`, `skills/remove-ai-marks/references/ethics.md:20-28()`

---

## 3. Verifiable vs. Best-Effort Removal

The tool categorizes its operations into three distinct levels of certainty.

### Level 1: Verifiable Removals (Layer A & Files)
These are deterministic operations where the presence of a mark can be mathematically or structurally proven before and after the operation.
- **Layer A (Unicode):** The text cleaning scripts identify specific codepoints (e.g., ZWSP, variation selectors) and provide a `TextInspectReport` with exact counts of removed characters [skills/clean-user-facing-text/references/watermark-notes.md:3-7]().
- **File Metadata:** Image and container metadata parsers target specific chunks (PNG `tEXt`, JPEG `APP11`, PDF `XMP`) that are either present or absent [skills/remove-ai-marks/references/vendor-notes.md:9-12]().

### Level 2: Best-Effort Statistical Rewrites (Layer B)
Statistical watermarks (like those used by Gemini/SynthID-Text or Kirchenbauer-style marks) do not exist as specific characters but as a bias in token selection [skills/remove-ai-marks/references/vendor-notes.md:26-34]().
- **Mechanism:** `rewrite_text.py` uses LLM-based paraphrasing to break the statistical signal [skills/remove-ai-marks/references/vendor-notes.md:41-41]().
- **Constraint:** Because vendors do not publish their secret keys or detection thresholds, the tool **cannot** honestly certify that a text is "undetectable" [skills/clean-user-facing-text/references/watermark-notes.md:13-20]().

### Level 3: Out-of-Scope Channels
Users must be informed that the following are not handled by the tool:
- **C2PA Soft Binding:** Metadata stripping does not remove watermarks that re-link to remote manifests via pixel-domain signals [skills/remove-ai-marks/references/vendor-notes.md:9-12]().
- **Pixel/Audio/Video Watermarks:** The core toolkit can detect structural indicators but external deep pixel modifications require optional third-party harnesses [skills/remove-ai-marks/references/vendor-notes.md:38-40]().
- **Training Backdoors:** Data-driven trigger phrases are out of scope [skills/remove-ai-marks/references/vendor-notes.md:31-32]().

Sources: `skills/remove-ai-marks/references/vendor-notes.md:5-40()`, `skills/clean-user-facing-text/references/watermark-notes.md:1-20()`

---

## 4. Model Hygiene, Licenses, and Residual Risk

To minimize the risk of "re-stamping" content with a new watermark, the tool follows a **Cross-Vendor Hygiene Rule**:
- When performing a Layer B rewrite, the system should ideally use a model different from the suspected origin (e.g., do not use Claude to rewrite Claude-generated text) [skills/remove-ai-marks/references/vendor-notes.md:59-69]().
- Local models (e.g., via Ollama) are preferred to avoid cloud-provider provenance injection [skills/remove-ai-marks/references/vendor-notes.md:63-66]().

### License and Responsible-Use Notes
- The core project is distributed under the **MIT License**, permitting free use, modification, and distribution under the condition that copyright notices are preserved [LICENSE:1-21]().
- Users retain full legal responsibility for complying with local regulations and platform disclosure requirements [skills/remove-ai-marks/references/ethics.md:30-32]().

**Entity Mapping: Hygiene and Rewrite Execution**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Source["SuspectedSource (e.g., Claude)"]
        Hygiene["CrossVendorHygieneRule"]
    end

    subgraph "CodeEntitySpace"
        EnvVar["REWRITE_BACKEND"]
        RewriteScript["rewrite_text.py"]
        OllamaServer["Ollama / Local LLM"]
    end

    Source -- "Determines" --> Hygiene
    Hygiene -- "Sets" --> EnvVar
    EnvVar -- "Configures" --> RewriteScript
    RewriteScript -- "Calls" --> OllamaServer
```
Sources: `Makefile:16-19()`, `skills/remove-ai-marks/references/vendor-notes.md:59-70()`, `skills/remove-ai-marks/references/ethics.md:30-33()`, `LICENSE:1-22()`

---

# Page: Watermark Classes and Vendor Notes

# Watermark Classes and Vendor Notes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/remove-ai-marks/references/mark-classes.md](skills/remove-ai-marks/references/mark-classes.md)
- [skills/remove-ai-marks/references/removal-matrix.md](skills/remove-ai-marks/references/removal-matrix.md)
- [tests/test_prose_values_not_provenance.py](tests/test_prose_values_not_provenance.py)

</details>



This page provides a high-level taxonomy of the AI watermarking techniques targeted by `watermarks-remover`. The project categorizes these marks based on their technical implementation—ranging from invisible Unicode characters to statistical sampling biases—and their persistence within file containers.

## Overview of the Watermark Taxonomy

The codebase distinguishes between **hard-bound** marks (removable metadata and characters) and **soft-bound** marks (statistical or signal-based patterns) [skills/remove-ai-marks/references/mark-classes.md:43-50]().

| Category | Type | Scope | Method |
| :--- | :--- | :--- | :--- |
| **Layer A** | Edit-based | In-scope | Deterministic scrubbing of Unicode/homoglyphs via `service/scripts/text_unicode.py` |
| **Layer B** | Generative | In-scope | Statistical rewriting (paraphrase/back-translate) via `service/scripts/rewrite_text.py` |
| **Metadata** | File-based | In-scope | Stripping C2PA, EXIF, XMP, and OOXML properties via `service/scripts/image_meta.py` and `service/scripts/container_meta.py` |
| **Backdoors** | Data-driven | Out-of-scope | Model-side trigger behaviors |
| **Media Signal** | Pixel/Audio | Out-of-scope | Deep-signal watermarks (e.g., SynthID-Pixel) |

Sources: [skills/remove-ai-marks/references/mark-classes.md:1-62](), [service/scripts/text_unicode.py:1-40]()

## Mark Classes: Layer A, B, and File Metadata

The project addresses five distinct mark classes, though only the first four are within the removal scope.

1. **Edit-based Unicode/Homoglyphs (Layer A):** These are "hard" marks injected into text, such as Zero-Width Spaces (ZWSP), bidi controls, or tag characters [skills/remove-ai-marks/references/mark-classes.md:3-18]().
2. **Generative/Statistical Token-Sampling (Layer B):** These marks reside in the statistical distribution of word choices (e.g., SynthID-Text). They are "soft" marks because there is no specific character to delete [skills/remove-ai-marks/references/mark-classes.md:25-32]().
3. **Data-driven Backdoors:** Identifiable behaviors baked into the model weights via fine-tuning. These are out of scope as they require model-side modification [skills/remove-ai-marks/references/mark-classes.md:33-38]().
4. **File Provenance Metadata:** Structured data attached to file containers (PNG chunks, PDF XMP, DOCX properties) often following the C2PA standard [skills/remove-ai-marks/references/mark-classes.md:39-68]().
5. **Pixel/Audio/Video Watermarks:** Signal-level modifications to non-text media [skills/remove-ai-marks/references/mark-classes.md:71-73]().

For a detailed breakdown of these classes, false-positive avoidance regarding prose values vs provenance (`[tests/test_prose_values_not_provenance.py:1-42]()`), and the hard-bound vs soft-bound distinction, see **[Mark Classes: Layer A, B, and File Metadata](#2.1)**.

Sources: [skills/remove-ai-marks/references/mark-classes.md:1-73](), [tests/test_prose_values_not_provenance.py:1-42]()

### Taxonomy to Code Entities

```mermaid
---
title: "Watermark Taxonomy to Code Entities"
---
graph TD
    LayerA["EditBasedUnicode"] --> TextUnicode["service/scripts/text_unicode.py"]
    LayerB["StatisticalSampling"] --> RewriteText["service/scripts/rewrite_text.py"]
    Meta["FileMetadataC2PA"] --> ImageMeta["service/scripts/image_meta.py"]
    Meta --> ContainerMeta["service/scripts/container_meta.py"]
    Meta --> AvMeta["service/scripts/av_meta.py"]
```
Sources: [skills/remove-ai-marks/references/mark-classes.md:1-62](), [service/scripts/text_unicode.py:1-30]()

## Vendor-Specific Watermarking: Claude, Gemini, OpenAI, and Open-Weight Models

Different AI vendors employ varying strategies for content provenance. This project maps these strategies to its internal processing layers [skills/remove-ai-marks/references/vendor-notes.md:1-64]().

* **Anthropic/Claude:** Utilizes Unicode injection (Layer A), C2PA file metadata, and statistical sampling (Layer B) [skills/remove-ai-marks/references/vendor-notes.md:14-25]().
* **Google/Gemini:** Primarily uses SynthID-Text (tournament sampling) and SynthID-Pixel. The project targets text sampling via Layer B [skills/remove-ai-marks/references/vendor-notes.md:26-38]().
* **OpenAI:** Focuses on metadata surfaces like C2PA and generator labels in media exports [skills/remove-ai-marks/references/vendor-notes.md:39-46]().
* **Open-Weight Models:** Implements Kirchenbauer/KGW-style statistical sampling, handled via `service/scripts/rewrite_text.py` [skills/remove-ai-marks/references/vendor-notes.md:47-64]().

For per-vendor analysis and the cross-vendor hygiene rule, see **[Vendor-Specific Watermarking: Claude, Gemini, OpenAI, and Open-Weight Models](#2.2)**.

Sources: [skills/remove-ai-marks/references/vendor-notes.md:1-64](), [service/scripts/rewrite_text.py:1-50]()

## Removal Matrix

The removal process is orchestrated by unified entry points that delegate tasks based on file type and detected watermark classes [skills/remove-ai-marks/references/removal-matrix.md:1-37]().

### Removal Pipeline Dispatch

```mermaid
---
title: "Removal Pipeline Dispatch"
---
graph LR
    CleanFile["service/scripts/clean_file.py"] -->|"Text"| CleanText["service/scripts/clean_text.py"]
    CleanFile -->|"Image"| CleanImage["service/scripts/clean_image.py"]
    CleanFile -->|"Container"| ContainerMeta["service/scripts/container_meta.py"]
    CleanImage --> ExifTool["external:exiftool"]
    CleanImage --> C2PaTool["external:c2patool"]
```
Sources: [skills/remove-ai-marks/references/removal-matrix.md:1-37](), [service/scripts/clean_file.py:1-60]()

The project provides a comprehensive mapping of targets (invisible Unicode, statistical text watermarks, C2PA in images/AV, document metadata, HTML/Markdown frontmatter, and pixel watermarks) to specific removal methods, scripts, side effects, and verifiability [skills/remove-ai-marks/references/removal-matrix.md:1-27](). 

For the complete reference table, default processing pipeline, and the Layer B tactic ladder (`paraphrase`, `mlm`, `humanize`, `backtranslate`, `structural`, `code`), see **[Removal Matrix](#2.3)**.

Sources: [skills/remove-ai-marks/references/removal-matrix.md:1-57]()

---

# Page: Mark Classes: Layer A, B, and File Metadata

# Mark Classes: Layer A, B, and File Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [service/scripts/text_unicode.py](service/scripts/text_unicode.py)
- [skills/clean-user-facing-text/scripts/text_unicode.py](skills/clean-user-facing-text/scripts/text_unicode.py)
- [skills/remove-ai-marks/references/mark-classes.md](skills/remove-ai-marks/references/mark-classes.md)
- [tests/test_clean_image.py](tests/test_clean_image.py)
- [tests/test_clean_text.py](tests/test_clean_text.py)
- [tests/test_prose_values_not_provenance.py](tests/test_prose_values_not_provenance.py)

</details>



This page provides a technical breakdown of the five mark classes targeted, analyzed, or acknowledged by the `watermarks-remover` project [skills/remove-ai-marks/references/mark-classes.md:1-73](). It details the architectural split between edit-based Unicode modifications (Layer A), statistical token sampling (Layer B), file provenance metadata (C2PA/EXIF/XMP), data-driven backdoors, and pixel/audio/video watermarks. It also covers the hard-bound versus soft-bound distinction and the safeguards implemented to prevent false positives when distinguishing ordinary prose from AI provenance.

---

## 1. The Three-Layer Taxonomy and Scope

The project categorizes AI generation disclosures into functional tiers to govern detection, scoring, and remediation behavior.

| Layer | Class | Mechanism | Removal Strategy | Verifiability |
| :--- | :--- | :--- | :--- | :--- |
| **Layer A** | Edit-based Unicode | ZWSP, Bidi controls, Tag chars, Exotic spaces | Deterministic codepoint stripping (`text_unicode.py`) | **High** (Codepoint report) |
| **Layer B** | Generative/Statistical | Token-sampling bias (SynthID-Text, KGW) | Multi-pass LLM rewrite (`rewrite_text.py`) | **Low** (Requires vendor key) |
| **Metadata** | File Provenance | C2PA, XMP, EXIF, OOXML/ODT props | Container-aware parsing (`image_meta.py`, `container_meta.py`) | **High** (Re-inspection) |

**Sources:** [skills/remove-ai-marks/references/mark-classes.md:3-58](), [skills/remove-ai-marks/references/removal-matrix.md:3-17]()

---

## 2. Layer A: Edit-Based Unicode and Homoglyph Marks

Edit-based marks involve embedding invisible or near-invisible characters, format controls, or confusable glyphs into text documents [skills/remove-ai-marks/references/mark-classes.md:3-18](). These are categorized in the codebase via `service/scripts/text_unicode.py` [service/scripts/text_unicode.py:1-12]() and tested in `tests/test_clean_text.py` [tests/test_clean_text.py:1-509]().

### Implementation Details and Codepoint Categories
The cleaning engine inspects and strips specific Unicode ranges and individual control points:
*   **`zwj_family`**: Zero Width Space (`U+200B`), Non-Joiner (`U+200C`), Joiner (`U+200D`), Word Joiner (`U+2060`), and Byte Order Mark (`U+FEFF`) [service/scripts/text_unicode.py:25-50](), [skills/remove-ai-marks/references/mark-classes.md:9-9]().
*   **`bidi`**: Bi-directional formatting controls (LRE `U+202A`, RLO `U+202E`, LRI `U+2066`, etc.) [service/scripts/text_unicode.py:206-221](), [skills/remove-ai-marks/references/mark-classes.md:10-10]().
*   **`tag_chars`**: Supplementary special-purpose language tag characters (`U+E0001`–`U+E007F`) [skills/remove-ai-marks/references/mark-classes.md:11-11]().
*   **`variation_selector`**: Standard variation selectors (`U+FE00`–`U+FE0F`) [service/scripts/text_unicode.py:51-66]() and supplementary variation selectors (`U+E0100`–`U+E01F0`) [service/scripts/text_unicode.py:170-171](), [skills/remove-ai-marks/references/mark-classes.md:12-12]().
*   **`space`**: Exotic space homoglyphs substituting for ASCII space (`U+0020`), including Non-Breaking Space (`U+00A0`), En/Em spaces, and Ideographic Space (`U+3000`) [service/scripts/text_unicode.py:76-93](), [skills/remove-ai-marks/references/mark-classes.md:16-16]().
*   **`confusable`**: Optional aggressive mode mapping Cyrillic and full-width Latin lookalikes (e.g., Cyrillic `а` `U+0430` to Latin `a`) [service/scripts/text_unicode.py:96-168](), [skills/remove-ai-marks/references/mark-classes.md:17-17]().

### Preservation Guards
Load-bearing characters required for rendering complex scripts or emojis are preserved by default [skills/remove-ai-marks/references/mark-classes.md:21-22]():
*   Emoji glue sequences (ZWJ/VS following an emoji base) [tests/test_clean_text.py:95-120]()
*   Script joiners (ZWNJ/ZWJ inside Persian, Arabic, or Indic conjuncts) [tests/test_clean_text.py:195-200]()
*   Valid flag tag sequences and Mongolian/Khmer variation selectors [tests/test_clean_text.py:128-147]()

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Text with ZWSP, Bidi Controls, & Tag Chars"]
    end

    subgraph "Code Entity Space"
        CLI["inspect_text.py"] --> Func["inspect_text() in text_unicode.py"]
        Func --> CharHit["CharHit Dataclass"]
        CharHit --> Report["TextInspectReport"]
        Report --> Clean["clean_text() with STRIP_CODEPOINTS"]
    end

    Input --> CLI
    Clean --> Output["Cleaned Plain Text"]
```
**Sources:** [service/scripts/text_unicode.py:1-230](), [skills/remove-ai-marks/references/mark-classes.md:3-23](), [tests/test_clean_text.py:1-509]()

---

## 3. Layer B: Generative and Statistical Token-Sampling Marks

Statistical marks do not rely on hidden characters or metadata. Instead, they apply a pseudo-random bias during next-token generation (such as Kirchenbauer green-list/red-list sampling or SynthID-Text tournament sampling) [skills/remove-ai-marks/references/mark-classes.md:25-32](). The watermark signal resides purely in the statistical distribution of word choices.

### Removal Strategy
Because metadata stripping and codepoint cleaning have no effect on statistical watermarks, Layer B relies on a multi-pass LLM rewriting pipeline (`service/scripts/rewrite_text.py`) [skills/remove-ai-marks/references/mark-classes.md:29-30]():
1.  **Paraphrase**: Light structural and lexical alteration.
2.  **Back-translate**: Translating through an intermediate language and back to disrupt green-list token probabilities.
3.  **Structural / MLM**: Deep rewrite using masked language models or prompt-driven paraphrasing to suppress watermark detection scores below threshold margins.

**Sources:** [skills/remove-ai-marks/references/mark-classes.md:25-32](), [skills/remove-ai-marks/references/removal-matrix.md:32-39]()

---

## 4. Data-Driven Backdoors and Pixel/Audio/Video Marks (Out of Scope)

The project classifies certain mark types as outside the scope of post-processing file removal tools [skills/remove-ai-marks/references/mark-classes.md:33-38,71-73]():
*   **Data-driven / Backdoor Marks**: Models fine-tuned or trained to trigger specific behavior upon receiving prompt markers. These are model-side artifacts and cannot be removed by inspecting or rewriting output files [skills/remove-ai-marks/references/mark-classes.md:33-38]().
*   **Pixel/Audio/Video Watermarks**: Imperceptible signals embedded directly into media rasters or waveforms (e.g., SynthID for images) [skills/remove-ai-marks/references/mark-classes.md:71-73]().

---

## 5. File Provenance Metadata and Hard-Bound vs. Soft-Bound Distinction

File provenance metadata includes signed Content Credentials, EXIF tags, XMP packets, and OOXML/ODT document properties [skills/remove-ai-marks/references/mark-classes.md:39-42]().

### Hard-Bound vs. Soft-Bound Watermarks
The industry distinguishes two binding models for provenance and watermarks:
*   **Hard-Bound Metadata (In Scope)**: Cryptographic manifests and metadata blocks stored directly inside file containers (e.g., C2PA JUMBF boxes in JPEG APP11 segments, PNG text chunks, PDF XMP streams, DOCX/ODT custom XML parts) [skills/remove-ai-marks/references/mark-classes.md:41-47](). These are fully removable by `clean_file.py`, `image_meta.py`, and `container_meta.py` [skills/remove-ai-marks/references/mark-classes.md:47]().
*   **Soft-Bound Watermarks (Out of Scope for Metadata Scrubbing)**: An imperceptible signal embedded directly into pixel, audio, or video data that resolves to a remote C2PA manifest [skills/remove-ai-marks/references/mark-classes.md:48-50](). Even if local container metadata is completely stripped, a soft-bound media watermark may persist and allow vendor servers to re-link the file to its origin [skills/remove-ai-marks/references/mark-classes.md:69-70]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        MediaFile["Media File with C2PA Manifest & Pixel Watermark"]
    end

    subgraph "Code Entity Space"
        Entry["clean_file.py"] --> Dispatch["format_dispatch.py"]
        Dispatch --> Img["image_meta.py (APP11 / JUMBF Strip)"]
        Dispatch --> Cnt["container_meta.py (XML / XMP Strip)"]
        Img --> HardBound["Hard-bound Metadata Removed"]
        MediaFile --> Entry
    end

    HardBound --> SoftBoundNote["Note: Soft-bound pixel signal may persist"]
```
**Sources:** [skills/remove-ai-marks/references/mark-classes.md:39-73](), [tests/test_clean_image.py:1-193]()

---

## 6. False-Positive Avoidance: Prose Values vs. Provenance

A critical challenge in container and document metadata cleaning is distinguishing between genuine AI provenance declarations and ordinary English prose containing vocabulary words like "generator", "tool", or product names [tests/test_prose_values_not_provenance.py:1-18]().

### The Naming Key vs. Prose Value Rule
As implemented in `container_meta.py` and verified in `tests/test_prose_values_not_provenance.py` [tests/test_prose_values_not_provenance.py:1-178](), the inspection and cleaning logic enforces strict semantic scoping:
*   **Plain Keys with Prose Values**: If a generic key (such as `context:`, `description:`, or `note:`) contains a sentence like *"A generator produced 29 branded PDF datasheets"* or references *"Claude Monet, water lilies"*, it is treated as **ordinary prose** and is **not flagged** as AI metadata [tests/test_prose_values_not_provenance.py:43-68]().
*   **Naming Keys**: Product names and vendor identifiers (e.g., `GPT-4o`, `Midjourney`, `Gemini`) are flagged as provenance **only when paired with dedicated naming keys** (`generator:`, `created_with:`, `software:`, `tool:`) [tests/test_prose_values_not_provenance.py:98-143]().
*   **Unambiguous Markers**: Explicit system terms (such as `c2pa manifest attached`, `SynthID watermark present`, or `digitalSourceType: trainedAlgorithmicMedia`) are flagged regardless of the surrounding key structure [tests/test_prose_values_not_provenance.py:119-134]().

This prevents destructive cleaning operations from deleting an author's legitimate writing during automated remediation passes [tests/test_prose_values_not_provenance.py:70-93]().

**Sources:** [tests/test_prose_values_not_provenance.py:1-178](), [skills/remove-ai-marks/references/mark-classes.md:60-65]()

---

# Page: Vendor-Specific Watermarking: Claude, Gemini, OpenAI, and Open-Weight Models

# Vendor-Specific Watermarking: Claude, Gemini, OpenAI, and Open-Weight Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [service/scripts/detect_text_watermark.py](service/scripts/detect_text_watermark.py)
- [service/scripts/synthid_text_server.py](service/scripts/synthid_text_server.py)
- [service/scripts/text_watermark.py](service/scripts/text_watermark.py)
- [skills/remove-ai-marks/references/ethics.md](skills/remove-ai-marks/references/ethics.md)
- [skills/remove-ai-marks/references/vendor-notes.md](skills/remove-ai-marks/references/vendor-notes.md)

</details>



This page provides a technical analysis of how major AI vendors implement watermarking and how the `watermarks-remover` tool maps its cleaning strategies to these specific implementations. It covers the transition from simple metadata to complex statistical sampling and the project's "Cross-Vendor Hygiene Rule" for effective removal.

Sources: [skills/remove-ai-marks/references/vendor-notes.md:1-10]()

---

## Anthropic / Claude

Anthropic utilizes a multi-layered approach to content provenance, aligning with the EU AI Act (Article 50) compliance timelines. Their system relies on both model-level text modifications and file-level metadata.

### Implementation Details
*   **Embedded Text Watermarks**: These are applied at the model level during inference [skills/remove-ai-marks/references/vendor-notes.md:14-17](). While the exact algorithm is proprietary, it matches the behavior of **statistical token-sampling**.
*   **C2PA Content Credentials**: Claude attaches signed manifests to exported files such as `.png`, `.jpg`, and `.svg`.
*   **Compliance Timeline**: Marking is mandatory for models launched on or after **2026-08-02**, with older models currently in transition [skills/remove-ai-marks/references/vendor-notes.md:18-19]().

### Removal Strategy
The tool addresses Claude marks through three layers:
1.  **Layer A**: Scrubbing Unicode/homoglyph carriers via `clean_text.py`.
2.  **Layer B**: Paraphrasing to disrupt statistical sampling patterns via `rewrite_text.py` [skills/remove-ai-marks/references/vendor-notes.md:22-22]().
3.  **Metadata Strip**: Removing JUMBF/C2PA blocks from images and SVGs using `clean_image.py` or `container_meta.py`.

Sources: [skills/remove-ai-marks/references/vendor-notes.md:14-25]()

---

## Google Gemini / SynthID

Google's SynthID represents the state-of-the-art in generative watermarking, moving away from easily detectable "edit-based" marks to signals embedded in the probability distribution of tokens or pixels.

### SynthID-Text (Tournament Sampling)
Gemini uses a technique called **Tournament Sampling**. Unlike Unicode injection, this modifies the next-token sampling process based on a scoring function and a private key [skills/remove-ai-marks/references/vendor-notes.md:28-29]().
*   **Detection**: Requires a specific key; however, the LLM itself is not needed for detection [skills/remove-ai-marks/references/vendor-notes.md:29-29]().
*   **Robustness**: Highly resistant to light editing but vulnerable to structural rewriting (Layer B) [skills/remove-ai-marks/references/vendor-notes.md:37-37]().
*   **API Status**: Google confirmed the Generative Language API no longer watermarks text output on current 3.x models, and `DETECT_TEXT_WATERMARK` is rejected [skills/remove-ai-marks/references/vendor-notes.md:35-35](). Optional external verification harnesses such as `THU-BPM/MarkLLM` are wired via `service/scripts/detect_text_watermark.py` and `service/scripts/synthid_text_server.py` for research and controlled testing [service/scripts/detect_text_watermark.py:1-22](), [service/scripts/synthid_text_server.py:1-18]().

### SynthID-Pixel
For images, SynthID embeds an imperceptible signal in the pixel domain. While this tool focuses primarily on metadata, it integrates optional external hooks like `reverse-SynthID` or CtrlRegen profiles via `clean_image.py` [skills/remove-ai-marks/references/vendor-notes.md:38-39]().

### Mapping SynthID to Code Entities
The following diagram illustrates how the conceptual SynthID layers are handled by specific scripts in the repository.

**SynthID Processing Flow**
```mermaid
graph TD
    subgraph "Natural Language & Media Space"
        A["GeminiTextOutput"]
        B["GeminiImageOutput"]
    end

    subgraph "Code Entity Space"
        direction LR
        C["rewrite_text.py"]
        D["clean_image.py"]
        E["synthid_text_server.py"]
    end

    A -->|"StatisticalSampling"| C
    A -->|"ExternalHarness"| E
    B -->|"MetadataC2PA"| D

    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
```
Sources: [skills/remove-ai-marks/references/vendor-notes.md:26-41](), [service/scripts/detect_text_watermark.py:1-15](), [service/scripts/synthid_text_server.py:1-18]()

---

## OpenAI / ChatGPT

OpenAI's watermarking strategy focuses on metadata surfaces and UI-level disclosure rather than a fully public text-sampling specification comparable to SynthID-Text.

*   **Metadata Surfaces**: OpenAI predominantly uses **C2PA / Content Credentials** on media exports [skills/remove-ai-marks/references/vendor-notes.md:43-44]().
*   **Text Watermarking**: In the absence of a published spec, the tool treats suspected OpenAI text watermarks as the generic **statistical class**, applying Layer B best-effort rewrites [skills/remove-ai-marks/references/vendor-notes.md:45-46]().

Sources: [skills/remove-ai-marks/references/vendor-notes.md:42-49]()

---

## Open-Weight Models (Kirchenbauer-style)

Open-source models often implement watermarking based on the research by Kirchenbauer et al., which uses a "green-list/red-list" sampling bias.

*   **Mechanism**: The tokenizer biases word choice toward a pseudo-random set of "green" tokens [skills/remove-ai-marks/references/vendor-notes.md:51-52]().
*   **Removal**: These marks are detectable if the key is known via harnesses like `detect_text_watermark.py`, but for removal without the key, the tool utilizes **multi-pass Layer B rewrites** [skills/remove-ai-marks/references/vendor-notes.md:53-55]().

Sources: [skills/remove-ai-marks/references/vendor-notes.md:50-57]()

---

## Cross-Vendor Hygiene Rule

To maximize the effectiveness of Layer B (statistical) removal, the project adheres to a "Model Switch" hygiene rule. Using the same model family to rewrite text that it originally generated is less effective, as the rewrite may inadvertently reinforce the same statistical biases.

### Preferred Rewrite Backends
| Suspected Origin | Prefer Rewrite Backend | Code Implementation |
| :--- | :--- | :--- |
| **Claude** | Non-Claude (Ollama, OpenAI) | `rewrite_text.py` via `WATERMARKS_REWRITE_BACKEND` [Makefile:16-19]() |
| **Gemini** | Non-Gemini | `rewrite_text.py` via `WATERMARKS_REWRITE_BACKEND` [Makefile:16-19]() |
| **OpenAI** | Non-OpenAI | `rewrite_text.py` via `WATERMARKS_REWRITE_BACKEND` [Makefile:16-19]() |
| **Unknown** | Local open-weight (Ollama) | Default `rewrite_text.py` behavior [Makefile:16-19]() |

**Cross-Vendor Hygiene Logic**
```mermaid
graph TD
    Input["SuspectedAIText"] --> Detect["IdentifySuspectedSource"]
    Detect --> Claude["SourceClaude"]
    Detect --> Gemini["SourceGemini"]
    
    Claude --> R1["rewrite_text.py --backend=ollama"]
    Gemini --> R2["rewrite_text.py --backend=openai-compatible"]
    
    R1 --> LayerA["clean_text.py"]
    R2 --> LayerA
    
    LayerA --> Output["CleanedText"]
```
Sources: [skills/remove-ai-marks/references/vendor-notes.md:59-69](), [Makefile:14-20]()

---

## Technical Summary Table

| Vendor | Primary Mark Class | Carrier | Verifiability |
| :--- | :--- | :--- | :--- |
| **Anthropic** | Statistical + C2PA | Tokens + JUMBF | Metadata: High / Text: Best-effort [skills/remove-ai-marks/references/vendor-notes.md:14-24]() |
| **Google** | SynthID (Sampling) | Probability Dist. | Best-effort (Layer B) [skills/remove-ai-marks/references/vendor-notes.md:28-37]() |
| **OpenAI** | C2PA / Metadata | PNG/JPEG Chunks | High (Metadata strip) [skills/remove-ai-marks/references/vendor-notes.md:43-46]() |
| **Open-Weight**| Green-list Sampling | Token Choice | Best-effort (Layer B) [skills/remove-ai-marks/references/vendor-notes.md:50-57]() |

Sources: [skills/remove-ai-marks/references/vendor-notes.md:1-69]()

---

# Page: Removal Matrix

# Removal Matrix

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/frontmatter-scanning.md](docs/frontmatter-scanning.md)
- [skills/remove-ai-marks/references/removal-matrix.md](skills/remove-ai-marks/references/removal-matrix.md)
- [tests/test_frontmatter_false_positives.py](tests/test_frontmatter_false_positives.py)

</details>



## Purpose and Scope

The **Removal Matrix** provides a technical reference mapping each targeted AI watermark and provenance class—ranging from invisible Unicode codepoints and statistical text watermarks to C2PA media manifests, container metadata, and pixel watermarks—to its removal method, implementing script, side effects, and verification status. It serves as the definitive dispatch guide for the system's inspection, deterministic cleaning, and statistical rewriting pipelines.

Sources: [skills/remove-ai-marks/references/removal-matrix.md:1-27]()

---

## Comprehensive Removal Matrix Table

The following reference table outlines the complete taxonomy of targets, methods, scripts, side effects, and verification capabilities supported by the codebase.

| Target | Method | Script / Action | Side Effects | Verifiable today? |
| --- | --- | --- | --- | --- |
| **Invisible Unicode / exotic spaces / bidi / tags** | Strip / normalize | `inspect_text.py`, `clean_text.py`, `clean_file.py` | Minimal | Yes (codepoint report) |
| **Stylometric AI cadence / burstiness / n-grams (zero-LLM)** | Statistical variance & cadence scoring | `score_stylometry.py`, `inspect_text.py --stylometry`, `audit_dir.py --check-stylometry` | None (detection only) | Yes (calibrated score + phrase spans) |
| **Statistical text watermark (SynthID-class / Kirchenbauer)** | Multi-pass paraphrase / humanize / back-translate / structural | Agent Layer B + optional `rewrite_text.py` | Meaning/style drift | No without vendor key/detector; **MarkLLM harness** (`detect_text_watermark.py`) verifies a specific scheme config before/after |
| **C2PA on PNG/JPEG/WebP/AVIF/HEIC** | Drop APP11 / PNG `caBX` / RIFF `C2PA` / ISOBMFF `jumb` & `uuid` / exiftool | `clean_image.py` | Loses provenance metadata | Yes |
| **C2PA on WAV/MP3/MP4/MOV (ISOBMFF boxes, RIFF, ID3v2)** | Drop the C2PA box/chunk/frame (offset-preserving `free` box in ISOBMFF) | `av_meta.py` (`clean_av`) | Loses provenance metadata | Yes (re-inspect) |
| **GIF comment/XMP extensions** | Drop 0xFE / XMP application extensions (keep `NETSCAPE2.0`) | `clean_image.py` | Loses GIF comments/XMP | Yes (re-inspect) |
| **TIFF XMP/EXIF/GPS/IPTC/MakerNote (classic + BigTIFF)** | Drop IFD tags, zero payloads, keep strip offsets | `clean_image.py` | Loses TIFF metadata | Yes (re-inspect) |
| **BMP trailing metadata** | Truncate non-image trailing bytes, fix file-size field | `clean_image.py` | Removes appended metadata | Yes (re-inspect) |
| **EPUB OPF metadata / XHTML meta / embedded media** | Scrub OPF, strip XHTML meta/JSON-LD, clean embedded media, Layer A (skip encrypted parts) | `clean_file.py` | Loses book metadata; rewrites archive | Yes (re-inspect) |
| **SVG metadata / XMP / embedded data URIs** | Drop `<metadata>`, xmpmeta; clean embedded data URIs | `clean_file.py` | Loses SVG metadata; cleans embedded rasters | Yes (re-inspect) |
| **PDF XMP / info** | `exiftool -all=` preferred | `clean_file.py` | Loses PDF metadata; degraded without exiftool | Partial |
| **DOCX / XLSX / PPTX props / customXml / embedded media** | Rewrite OOXML zip, scrub text runs, clean media/ | `clean_file.py` | Loses doc properties; cleans embedded rasters | Yes |
| **ODT meta:generator** | Scrub `meta.xml` | `clean_file.py` | Loses generator tag | Yes |
| **HTML generator / JSON-LD / provenance comments / embedded data URIs** | Strip tags and comments; clean embedded data URIs | `clean_file.py` | Loses meta; cleans embedded rasters; `content` prose under non-naming `<meta name>` left alone | Yes |
| **Markdown AI frontmatter keys / provenance comments / embedded data URIs** | Drop keys and comments outside code fences; clean embedded data URIs | `clean_file.py` | Loses YAML keys; cleans embedded rasters; prose values under non-naming key left alone | Yes |
| **Pixel image watermark (SynthID-media / StegaStamp / Tree-Ring / StableSignature)** | CtrlRegen regeneration (external backend) | `clean_ctrlregen.py` / `clean_image.py --remove-pixel ctrlregen` | Regenerates pixels; heavy compute; detail drift at higher intensity | No without official detector; reverse-SynthID score is local surrogate; **MarkDiffusion harness** (`markdiffusion_harness.py detect`) verifies Tree-Ring scheme config before/after |
| **Pixel image watermark (Tree-Ring-class)** | DiffusionPurification regeneration (external MarkDiffusion backend) | `clean_image.py --remove-pixel diffusion` | Blind regeneration; more drift than CtrlRegen; heavy compute | Same-scheme only via MarkDiffusion harness |
| **TrustMark video watermark (per-frame + temporal vote)** | Per-frame pixel purification + ffmpeg demux/remux, guided by vote-collapse frame planner | `/clean` (kind=av, `options.remove_pixel` = `ctrlregen`\|`diffusion`) | Re-encodes video (lossy); heavy compute; needs `tools.ffmpeg` + `pixel_backends` | Model-based (`vote_threshold`); not vendor-detector-verified |
| **SynthID audio/video watermark** | — | Out of scope | — | — |
| **Audio watermarks (silentcipher / AudioSeal / WavMark)** | Destructive transform chain (tempo + pitch + EQ + low-bitrate lossy re-encode) | `/clean` (kind=av, `options.remove_audio_watermark` = true) | Alters pitch/tempo/quality/duration; returns M4A/AAC; needs `tools.ffmpeg` | Not vendor-detector-verified |
| **C2PA soft binding** | — | Out of scope (survives metadata strip) | — | Vendor detector only |
| **Data-driven model backdoors** | — | Out of scope | — | — |

Sources: [skills/remove-ai-marks/references/removal-matrix.md:3-26]()

---

## Default Pipeline and Execution Flow

The remediation engine executes tasks according to a strict pipeline sequence:
1. **Inspect** (`inspect_file.py` or specific format inspectors).
2. **Deterministic clean** — Layer A text and/or container/image metadata; for images, optionally execute pixel removal (`--remove-pixel ctrlregen`) post-metadata strip.
3. **Offer Layer B** rewrite for prose (paraphrase → optional strong passes: `humanize`, `back-translate`, `structural`).
4. Prefer a **non-origin, open-weight** rewrite model to prevent re-stamping.
5. Re-run Layer A following the rewrite pass.
6. Generate final report (Layer B remains best-effort with residual risk notes).
7. **Optional verification:** `rewrite_text.py --markllm-scheme kgw|synthid` invokes an external MarkLLM detector harness (`detect_text_watermark.py`) before and after execution to verify a specific scheme configuration clears.

### Pipeline to Code Entity Mapping
This diagram bridges Natural Language Space to Code Entity Space by mapping operational pipeline phases to their implementing functions and scripts in `service/scripts/`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User File / Text Input"]
        InspectPhase["Inspection & Classification"]
        CleanDet["Deterministic Cleaning Phase"]
        RewritePhase["Statistical Rewrite Phase Layer B"]
        VerifyPhase["Optional Verification / Reporting"]
    end

    subgraph "Code Entity Space (service/scripts/)"
        InspectEntry["inspect_file.py / inspect_text.py"]
        CleanEntry["clean_file.py"]
        TextUnicode["text_unicode.py:clean_text()"]
        ImageMeta["image_meta.py / clean_image.py"]
        ContainerMeta["container_meta.py:clean_markdown()"]
        RewriteText["rewrite_text.py"]
        MarkLLMHarness["detect_text_watermark.py"]
    end

    Input --> InspectEntry
    InspectEntry --> CleanEntry
    CleanEntry --> TextUnicode
    CleanEntry --> ImageMeta
    CleanEntry --> ContainerMeta
    TextUnicode --> RewriteText
    RewriteText --> MarkLLMHarness
    MarkLLMHarness --> VerifyPhase
```
Sources: [skills/remove-ai-marks/references/removal-matrix.md:28-36]()

---

## Code vs. Prose Processing Rules

Different file types require distinct handling strategies to prevent accidental data loss:
* **Plain-text prose (`.txt`, pasted snippets):** Full Layer A + Layer B processing. `/clean` (kind `text`) executes the Layer B strategy and requires a configured rewrite backend (rejects with 400 if unconfigured).
* **Markdown / HTML body (containers):** `/clean` executes container metadata cleaning and Layer A normalization. Layer B prose rewriting applies when processed via text passes or agent rewrite models.
* **Source Code:** Layer A normalization plus formatting. Statistical marks are weak in code; users are offered `code` rewrites (comments, docstrings, string-literal wording changes, and local identifier renames) with explicit confirmation.

Sources: [skills/remove-ai-marks/references/removal-matrix.md:38-43]()

---

## Layer B Tactic Ladder

When statistical text watermarks require mitigation, the system selects from a graded ladder of rewrite tactics:

| Tactic | When to Use | Description |
| --- | --- | --- |
| `paraphrase` | Default | Explicit word-choice and syntax churn |
| `mlm` | Secondary / Fine-grained | Local masked-LM infill; perturbs token distributions without altering conversational cadence |
| `humanize` | Caution | Zero-shot "write like a human" token reshuffle (note: benchmarks show lower detector human_like scores; combine with paraphrase + mlm) |
| `backtranslate` | Stronger perturbation | Token reshuffle via pivot language translation |
| `structural` | Strongest / High drift | Outline extraction followed by full regeneration |
| `code` | Source code files | Comments, docstrings, and string literals wording changes plus local identifier renames |

Frontline production watermarks operate token-by-token under streaming constraints; paragraph-level robust methods (such as SemStamp or PostMark) are not yet deployed, making paraphrase-class attacks highly effective.

### Tactic Selection and Execution Architecture
This diagram illustrates how request strategies are dispatched through the Layer B tactic handlers.

```mermaid
graph LR
    SubInput["Strategy String (tactic@intensity)"] --> Parse["parse_strategy()"]
    Parse --> Dispatcher{{"Tactic Dispatcher"}}

    Dispatcher -->|paraphrase| TParaphrase["Paraphrase Engine"]
    Dispatcher -->|mlm| TMLM["Masked LM Infill"]
    Dispatcher -->|humanize| THuman["Humanize Reshuffle"]
    Dispatcher -->|backtranslate| TBack["Pivot Back-translation"]
    Dispatcher -->|structural| TStruct["Outline Regeneration"]
    Dispatcher -->|code| TCode["Code Comments & Renames"]

    TParaphrase --> CandidateLoop["Evaluator-Driven Candidate Loop"]
    TMLM --> CandidateLoop
    THuman --> CandidateLoop
    TBack --> CandidateLoop
    TStruct --> CandidateLoop
    TCode --> CandidateLoop

    CandidateLoop --> Output["Rewritten Text Output"]
```
Sources: [skills/remove-ai-marks/references/removal-matrix.md:44-57](), [tests/test_frontmatter_false_positives.py:1-110]()

---

## Container Metadata and Frontmatter Safety

Container metadata cleaning (implemented in `container_meta.py`) [service/scripts/container_meta.py:1-100]() carefully distinguishes between configuration data and AI provenance claims. For example, Markdown frontmatter scanning applies asymmetric validation:
* **Keys:** Evaluated against `AI_FRONTMATTER_KEYS` and `AI_META_NAME_RE` to detect direct provenance claims (`generator:`, `made_with:`).
* **Values:** Evaluated via `named_value_is_ai()` to prevent false positives (such as tool grants in agent definitions containing substrings like `"claude"`) from triggering destructive metadata deletion.

Sources: [docs/frontmatter-scanning.md:1-64](), [tests/test_frontmatter_false_positives.py:1-110]()

---

# Page: Core Scripts Architecture

# Core Scripts Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [service/scripts/clean_file.py](service/scripts/clean_file.py)
- [service/scripts/common.py](service/scripts/common.py)
- [service/scripts/format_dispatch.py](service/scripts/format_dispatch.py)
- [service/scripts/inspect_file.py](service/scripts/inspect_file.py)
- [tests/test_audit.py](tests/test_audit.py)
- [tests/test_clean_file_quiet.py](tests/test_clean_file_quiet.py)
- [tests/test_clean_options_normalize_spaces.py](tests/test_clean_options_normalize_spaces.py)
- [tests/test_json_exit_code.py](tests/test_json_exit_code.py)
- [tests/test_latex_meta.py](tests/test_latex_meta.py)
- [tests/test_pdf_attachments.py](tests/test_pdf_attachments.py)
- [tests/test_pdf_deep_images.py](tests/test_pdf_deep_images.py)
- [tests/test_pdf_structural_rewrite.py](tests/test_pdf_structural_rewrite.py)
- [tests/test_source_extension_coverage.py](tests/test_source_extension_coverage.py)

</details>



The `service/scripts/` directory contains the core technical implementation of the `watermarks-remover` tool. The architecture follows a strict **stdlib-first** design philosophy, ensuring that core inspection and cleaning logic remains lightweight and self-contained, while delegating heavy optional workloads (such as LLM-based statistical rewriting or deep image verification) to specialized modules or backends.

The system is organized around two unified entrypoints—`inspect_file.py` and `clean_file.py`—which abstract away the complexity of handling diverse file formats, ranging from plain text and source code files to raster images, audio/video streams, and complex document containers.

For details on individual processing layers, see the child pages linked below:
- [Layer A: Unicode and Homoglyph Cleaning](#3.1)
- [Layer B: Statistical Watermark Rewriting](#3.2)
- [Image and Media Metadata Cleaning](#3.3)
- [Container and Document Metadata Cleaning](#3.4)
- [Detection, Scoring, and Stylometry](#3.5)

---

## Unified Entrypoints and Dispatch Logic

The unified scripts rely on `format_dispatch.py` and `common.py` to classify incoming file paths or byte streams before routing them to the appropriate format-specific modules.

### Pipeline Dispatch Flow
The following diagram illustrates how user requests bridge Natural Language Space intent to Code Entity Space entrypoints and classifiers.

```mermaid
graph TD
    User["UserCLI"] --> Clean["clean_file.py"]
    User --> Inspect["inspect_file.py"]

    subgraph "Code Entity Space"
        Clean --> Dispatch["format_dispatch.classify()"]
        Inspect --> Dispatch
        Dispatch -->|text| TextMod["text_unicode.py"]
        Dispatch -->|image| ImageMod["image_meta.py"]
        Dispatch -->|av| AVMod["av_meta.py"]
        Dispatch -->|container| ContainerMod["container_meta.py"]
    end

    subgraph "Security Guards"
        Clean --> Guard["common.guard_binary()"]
        Inspect --> Guard
    end
```
**Sources:** [service/scripts/clean_file.py:30-108](), [service/scripts/inspect_file.py:27-72](), [service/scripts/format_dispatch.py:160-189]()

### Entrypoint Reference
*   **`inspect_file.py`**: Performs non-destructive analysis across formats, returning structured diagnostic reports (`TextInspectReport`, `ImageInspectReport`, `ContainerInspectReport`) [service/scripts/inspect_file.py:73-134]().
*   **`clean_file.py`**: Executes deterministic cleaning and provenance stripping. Supports in-place modification (`--in-place`), output redirection (`-o`), and JSON structured output (`--json`) [service/scripts/clean_file.py:30-185]().
*   **`format_dispatch.py`**: Provides `classify()` and `classify_bytes()` which inspect file extensions against known registries (`TEXT_EXTS`, `IMAGE_EXTS`, `CONTAINER_EXTS`, `AV_EXTS`) before falling back to 4096-byte header magic sniffing [service/scripts/format_dispatch.py:26-189]().
*   **`common.py`**: Implements input size bounds (`MAX_INPUT_BYTES`), binary safety checks (`looks_binary()`, `guard_binary()`), and strict child-process resource controls [service/scripts/common.py:15-120]().

**Sources:** [service/scripts/clean_file.py:1-185](), [service/scripts/inspect_file.py:1-138](), [service/scripts/format_dispatch.py:1-189](), [service/scripts/common.py:1-155]()

---

## Processing Layers Overview

### 3.1. Layer A: Unicode and Homoglyph Cleaning
Handled primarily by `text_unicode.py`, Layer A provides deterministic detection and removal of invisible characters, zero-width joiners/spaces, bidi control overrides, variation selectors, tag characters, and confusable Latin homoglyphs. 
* For details, see [Layer A: Unicode and Homoglyph Cleaning](#3.1).

**Sources:** [service/scripts/text_unicode.py:1-300]()

### 3.2. Layer B: Statistical Watermark Rewriting
Handled by `rewrite_text.py`, Layer B targets soft-bound, token-sampling statistical watermarks through multi-backend rewriting strategies (paraphrase, humanize, code, backtranslate, structural, and MLM fill-in-the-middle).
* For details, see [Layer B: Statistical Watermark Rewriting](#3.2).

**Sources:** [service/scripts/rewrite_text.py:1-250]()

### 3.3. Image and Media Metadata Cleaning
Handled by `image_meta.py` and `av_meta.py`, this layer sniffs container headers (PNG, JPEG, WebP, AVIF, HEIC, MP4, FLAC, etc.), parses structure chunks and segments, detects C2PA/JUMBF manifests, and strips AI provenance while preserving asset integrity.
* For details, see [Image and Media Metadata Cleaning](#3.3).

**Sources:** [service/scripts/image_meta.py:1-300](), [service/scripts/av_meta.py:1-200]()

### 3.4. Container and Document Metadata Cleaning
Handled by `container_meta.py`, this module traverses structured markup and archive formats (PDF, SVG, HTML, Markdown, LaTeX, OOXML parts in DOCX/XLSX/PPTX, ODT, and EPUB zip structures) to excise provenance metadata and embedded tracking carriers.
* For details, see [Container and Document Metadata Cleaning](#3.4).

#### 3.4.1. PDF Cleaning Pipeline
PDF cleaning combines multi-stage remediation: document-level metadata purging via `exiftool`, structural rebuilding via `qpdf` to eliminate incremental update leaks, deep image XObject re-distillation through Ghostscript, and recursive attachment cleaning.
* For details, see [PDF Cleaning Pipeline](#3.4.1).

**Sources:** [service/scripts/container_meta.py:1-500](), [tests/test_pdf_deep_images.py:1-164](), [tests/test_pdf_attachments.py:1-179]()

### 3.5. Detection, Scoring, and Stylometry
Covers detection-side adapters (`detect_text_watermark.py`, `text_detectors.py`, `detect_gumbel.py`), keyed-Gumbel and MarkLLM verification harnesses, and stylometric cadence evaluation (`score_stylometry.py`).
* For details, see [Detection, Scoring, and Stylometry](#3.5).

**Sources:** [service/scripts/detect_text_watermark.py:1-200](), [service/scripts/score_stylometry.py:1-150]()

---

# Page: Layer A: Unicode and Homoglyph Cleaning

# Layer A: Unicode and Homoglyph Cleaning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [service/scripts/clean_text.py](service/scripts/clean_text.py)
- [service/scripts/text_unicode.py](service/scripts/text_unicode.py)
- [skills/clean-user-facing-text/scripts/text_unicode.py](skills/clean-user-facing-text/scripts/text_unicode.py)
- [tests/test_backup_preserved.py](tests/test_backup_preserved.py)
- [tests/test_clean_image.py](tests/test_clean_image.py)
- [tests/test_clean_text.py](tests/test_clean_text.py)
- [tests/test_entity_encoded_watermarks.py](tests/test_entity_encoded_watermarks.py)

</details>



The Layer A cleaning module focuses on the detection and removal of "hard-bound" watermarks—deterministic, edit-based markers injected into text that are invisible to the human eye but easily detectable by software. This layer targets steganographic techniques such as Zero-Width Space (ZWSP) injection, Variation Selector abuse, and homoglyph substitution used by various LLM providers to track content provenance.

### Purpose and Scope
`service/scripts/text_unicode.py` provides the logic for scrubbing non-printing characters and normalizing text to a clean ASCII-compatible or standard Unicode state. It is designed to be the first stage in the watermark removal pipeline, addressing marks that do not require generative rewriting to remove.

**Key capabilities:**
*   **Invisible Character Stripping:** Removes ZWSPs, joiners, and control characters [service/scripts/text_unicode.py:11-73]().
*   **Space Normalization:** Maps exotic space homoglyphs (e.g., U+2009 Thin Space) to standard U+0020 [service/scripts/text_unicode.py:76-93]().
*   **Confusable Mapping:** (Aggressive mode) Maps lookalike Cyrillic or Fullwidth characters to their Latin ASCII equivalents [service/scripts/text_unicode.py:96-168]().
*   **Bidi Control Removal:** Strips bidirectional override characters often used to obfuscate text flow [service/scripts/text_unicode.py:206-221]().

Sources: `service/scripts/text_unicode.py:1-221()`

---

### Core Logic and Data Flow

The module operates by iterating through the input string and comparing each codepoint against several predefined sets and dictionaries.

#### Data Structures and Constants
The implementation relies on several `frozenset` and `dict` objects to categorize suspicious characters:

| Constant | Type | Description |
| :--- | :--- | :--- |
| `STRIP_CODEPOINTS` | `frozenset[int]` | Hardcoded list of invisible controls, including ZWSP (U+200B), BOM (U+FEFF), and soft hyphens [service/scripts/text_unicode.py:11-73](). |
| `SPACE_HOMOGLYPHS` | `dict[int, str]` | Maps 16 exotic spaces (e.g., Ogham space mark, Em space) to U+0020 [service/scripts/text_unicode.py:76-93](). |
| `LATIN_CONFUSABLES` | `dict[int, str]` | Maps Cyrillic and Fullwidth characters (e.g., Cyrillic 'А' U+0410) to Latin 'A' [service/scripts/text_unicode.py:96-168](). |
| `_VS_SUPPLEMENT` | `range` | Variation selectors VS17–VS256 (U+E0100–U+E01F0) [service/scripts/text_unicode.py:170-171](). |
| `Tag Characters` | `range` | U+E0001–U+E007F, often used in steganography [service/scripts/text_unicode.py:185-186](). |

#### Entity Relationship Diagram
This diagram bridges the Natural Language Space (the concepts of "invisible marks") to the Code Entity Space.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["InvisibleWatermarks"]
        B["HomoglyphAttacks"]
        C["BidiObfuscation"]
    end

    subgraph "CodeEntitySpace"
        direction LR
        D["STRIP_CODEPOINTS"]
        E["LATIN_CONFUSABLES"]
        F["_BIDI_CPS"]
        G["clean_text()"]
        H["inspect_text()"]
    end

    A -- "detected by" --> D
    B -- "mapped by" --> E
    C -- "flagged by" --> F
    D & E & F -- "consumed by" --> G
    D & E & F -- "analyzed by" --> H
```
Sources: `service/scripts/text_unicode.py:11-221()`

---

### Implementation Details

#### Inspection: `inspect_text()`
The `inspect_text` function performs a non-destructive pass over the text to generate a `TextInspectReport`. It categorizes hits into specific "kinds" (e.g., `zwj_family`, `variation_selector`, `bidi`) using internal strip logic [service/scripts/text_unicode.py:1-500]().

**Data Classes:**
*   **`CharHit`**: Stores the codepoint, human-readable label (via `unicodedata.name`), frequency, and the first 10 sample offsets where the character appears [service/scripts/text_unicode.py:1-500]().
*   **`TextInspectReport`**: A container for all `CharHit` objects and summary statistics [service/scripts/text_unicode.py:1-500]().

#### Cleaning: `clean_text()`
The `clean_text` function performs the actual transformation [service/scripts/text_unicode.py:1-730]().

**Processing Steps:**
1.  **Iterative Scrubbing**: Iterates through every character. If a character is in `STRIP_CODEPOINTS` or the Tag range, it is dropped [service/scripts/text_unicode.py:11-73]().
2.  **Space Normalization**: If `normalize_spaces=True`, it replaces keys in `SPACE_HOMOGLYPHS` with `" "` [service/scripts/text_unicode.py:76-93]().
3.  **Aggressive Homoglyphs**: If `aggressive_homoglyphs=True`, it replaces keys in `LATIN_CONFUSABLES` with their ASCII equivalents [service/scripts/text_unicode.py:96-168]().
4.  **NFKC Normalization**: If `nfkc=True`, the final string is passed through `unicodedata.normalize("NFKC", text)` to decompose and recompose characters into their canonical forms.

Sources: `service/scripts/text_unicode.py:1-731()`

---

### CLI Wrappers

The project provides two command-line interfaces for Layer A operations (`inspect_text.py` and `clean_text.py`). Both support `stdin` (using `-`) and file-based I/O.

#### 1. `inspect_text.py`
Used for auditing files without modifying them. It returns exit code `1` if suspicious characters are found, making it suitable for CI/CD pipelines [service/scripts/clean_text.py:23-60]().

*   **Usage**: `python3 inspect_text.py sample.txt --json`
*   **Key Flag**: `--aggressive` to flag Latin confusables.

#### 2. `clean_text.py`
The primary tool for applying Layer A removals [service/scripts/clean_text.py:23-94]().

*   **Usage**: `python3 clean_text.py input.txt -o output.txt --nfkc` [service/scripts/clean_text.py:27]()
*   **In-place editing**: The `--in-place` flag creates a `.bak` backup before overwriting the original file [service/scripts/clean_text.py:56-81]().
*   **Statistics**: The `--stats` flag outputs a JSON summary of removed/replaced counts to `stderr` [service/scripts/clean_text.py:48-88]().

Sources: `service/scripts/clean_text.py:23-98()`

### Data Flow Diagram: Cleaning Process

```mermaid
graph TD
    Input["RawTextInput"] --> Inspect["inspect_text()"]
    Input --> Clean["clean_text()"]
    
    subgraph "clean_text_Logic"
        C1["FilterSTRIP_CODEPOINTS"]
        C2["MapSPACE_HOMOGLYPHS"]
        C3["MapLATIN_CONFUSABLES"]
        C4["ApplyNFKC"]
        C1 --> C2 --> C3 --> C4
    end
    
    Clean --> C1
    C4 --> Output["CleanedTextAndStats"]
    Inspect --> Report["TextInspectReport"]
```
Sources: `service/scripts/text_unicode.py:1-731()`, `service/scripts/clean_text.py:23-98()`

---

# Page: Layer B: Statistical Watermark Rewriting

# Layer B: Statistical Watermark Rewriting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [config/clean_strategy.json](config/clean_strategy.json)
- [service/scripts/humanize_pass.py](service/scripts/humanize_pass.py)
- [service/scripts/rewrite_text.py](service/scripts/rewrite_text.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_clean_strategy.py](tests/test_clean_strategy.py)
- [tests/test_humanize_pass.py](tests/test_humanize_pass.py)
- [tests/test_rewrite_text.py](tests/test_rewrite_text.py)

</details>



The `service/scripts/rewrite_text.py` script implements **Layer B** of the watermark removal pipeline. While Layer A targets deterministic Unicode and homoglyph marks, Layer B addresses statistical token-sampling watermarks (such as SynthID-Text or Kirchenbauer-style green-listing) by paraphrasing, masking, or regenerating text using configurable backends and iterative evaluation loops.

Sources: `[service/scripts/rewrite_text.py:2-17]()`

---

## Tactics and Rewrite Intensity

Layer B supports a robust ladder of prompt-driven and algorithmic tactics defined in the prompt registry. When invoked, prompts modulate semantic structures while safeguarding facts, numbers, names, and technical identifiers.

### Supported Tactics
- `paraphrase`: Restructures clause order, connectors, and transition words while swapping content and function words. `[service/scripts/rewrite_text.py:81-87]()`
- `humanize`: Prompts the model to adopt natural human cadence and uneven rhythm while avoiding AI vocabulary. `[service/scripts/rewrite_text.py:88-103]()`
- `code`: Rewrites docstrings, comments, string literals, and private symbol names without altering execution semantics. `[service/scripts/rewrite_text.py:104-110]()`
- `backtranslate_out` / `backtranslate_back`: Forces cross-lingual roundtripping to disrupt target token probabilities. `[service/scripts/rewrite_text.py:111-117]()`
- `structural_outline` / `structural_write`: Extracts bulleted claim structures and regenerates prose from them. `[service/scripts/rewrite_text.py:118-126]()`
- `chunk`: Segments long inputs for localized processing.
- `mlm`: Uses Masked Language Modeling via Hugging Face transformers for localized token infilling.

### Rewrite Intensity
The rewrite level (modulated via `--rewrite-level` or intensity syntax) accepts values in $(0, 1]$, controlling how aggressively tokens are modified. An intensity of `0` (unchanged original) is strictly excluded; `1` forces maximum token turnover. 

Sources: `[service/scripts/rewrite_text.py:30-44]()`, `[service/scripts/rewrite_text.py:80-136]()`

---

## Strategy Strings and Configuration

Rather than executing a single pass, complex cleaning workflows are composed using **strategy strings** structured as comma-separated `tactic@intensity` pairs (e.g., `paraphrase@0.8,mlm@0.2`). 

- Strategy strings are parsed by `parse_strategy()` in `[service/scripts/rewrite_text.py]()` and executed sequentially via `apply_strategy()`. `[tests/test_clean_strategy.py:22-24]()`, `[tests/test_clean_strategy.py:70-97]()`
- Default cleaning strategies are loaded from `config/clean_strategy.json`, which defines the production fallback pipeline (`paraphrase@0.8,mlm@0.2`). `[config/clean_strategy.json:1-3]()`, `[tests/test_clean_strategy.py:56-65]()`

Sources: `[config/clean_strategy.json:1-3]()`, `[tests/test_clean_strategy.py:22-97]()`

---

## Backends and Remote-Endpoint Hardening

Layer B delegates execution to one of three supported backends:
1. `print-prompt`: CI-safe dry-run mode emitting the formatted prompt without invoking a model. `[service/scripts/rewrite_text.py:5]()`
2. `ollama`: HTTP POST requests to local Ollama instances (`/api/chat`). `[service/scripts/rewrite_text.py:6]()`
3. `openai-compatible`: HTTP POST requests to OpenAI-style endpoints (`/v1/chat/completions`). `[service/scripts/rewrite_text.py:7()`]

### Remote-Endpoint Security
To prevent accidental data exfiltration and credential leaks, remote endpoints are hardened:
- Only `http(s)` protocols are permitted. `[service/scripts/rewrite_text.py:46-48]()`
- HTTP redirects are refused outright to prevent leaking `WATERMARKS_REWRITE_API_KEY` headers to unvalidated hosts. `[service/scripts/rewrite_text.py:47-48]()`
- Non-loopback hostnames are blocked unless `WATERMARKS_REWRITE_ALLOW_REMOTE=1` (or `--allow-remote`) is explicitly set. `[service/scripts/rewrite_text.py:49-50]()`

Sources: `[service/scripts/rewrite_text.py:4-14]()`, `[service/scripts/rewrite_text.py:46-51]()`

---

## Evaluator-Driven Candidate Loop and No-Op Guard

When generating rewrites, Layer B can operate in an iterative, evaluator-driven loop governed by `--candidates` and `--max-loops`.

- **Candidate Generation**: Each loop generates `--candidates` variants (default `1`). `[service/scripts/rewrite_text.py:15-16]()`
- **Evaluator Hierarchy**: Evaluator selection follows strict priority:
  1. Keyed-Gumbel same-key replay (`--gumbel-key` / `WATERMARKS_GUMBEL_KEY`). `[service/scripts/rewrite_text.py:22-23]()`
  2. MarkLLM same-config detection (`--markllm-scheme`). `[service/scripts/rewrite_text.py:23-24]()`
  3. Bigram-Jaccard lexical divergence (fallback when no detector is configured). `[service/scripts/rewrite_text.py:24-26]()`
- **No-Op Guard**: Ensures that if generated output identically matches the input or fails divergence thresholds, fallback passes or warning tags are triggered.

Sources: `[service/scripts/rewrite_text.py:18-28]()`

---

## Deterministic Humanizer Pass (`humanize_pass.py`)

When the `humanize` tactic is selected, generated candidates pass through a deterministic mechanical filter (`humanize_pass.py`) prior to evaluation. This handles context-free AI writing tropes safely without altering semantic intent:
- Straightens curly quotation marks and apostrophes. `[service/scripts/humanize_pass.py:50-55]()`
- Replaces spaced em/en dashes and double hyphens with commas or clause boundaries. `[service/scripts/humanize_pass.py:58-87]()`
- Collapses verbose filler phrases (e.g., `in order to` $\rightarrow$ `to`, `due to the fact that` $\rightarrow$ `because`). `[service/scripts/humanize_pass.py:90-98]()`
- Performs unambiguous vocabulary swaps (`utilize` $\rightarrow$ `use`). `[service/scripts/humanize_pass.py:101-106]()`

Sources: `[service/scripts/humanize_pass.py:1-115]()`, `[tests/test_humanize_pass.py:1-93]()`

---

## Architecture and Data Flow

The following diagrams bridge the Natural Language Space (prompts and generated text) to the Code Entity Space (`rewrite_text.py`, `humanize_pass.py`, and detector modules).

### Diagram 1: Strategy Parsing and Prompt Construction

Title: "Strategy_Parsing_To_Prompt_Construction"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        StrategyString["Strategy String: paraphrase@0.8,mlm@0.2"]
        RawText["Input Prose"]
        FormattedPrompt["Constructed Prompt Text"]
    end

    subgraph "CodeEntitySpace"
        ParseFn["parse_strategy()"]
        ApplyFn["apply_strategy()"]
        BuildPromptFn["build_prompt()"]
        CleanConfig["config/clean_strategy.json"]
    end

    CleanConfig --> ParseFn
    StrategyString --> ParseFn
    ParseFn --> ApplyFn
    RawText --> BuildPromptFn
    BuildPromptFn --> FormattedPrompt
    ApplyFn --> BuildPromptFn
```
Sources: `[service/scripts/rewrite_text.py:80-136](), [tests/test_clean_strategy.py:22-65]()`

### Diagram 2: Execution Loop and Evaluator Pipeline

Title: "Execution_Loop_And_Evaluator_Pipeline"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        GeneratedCandidate["Candidate Text Output"]
        EvaluatedVerdict["Pass/Fail / Divergence Score"]
    end

    subgraph "CodeEntitySpace"
        RewriteMain["rewrite_text.main()"]
        RewriteFn["rewrite_text.rewrite()"]
        HumanizePass["humanize_pass.humanize_pass()"]
        GumbelDetector["text_detectors.GumbelTextDetector"]
        MarkLLMDetector["text_detectors.MarkLLMTextDetector"]
        BackendDispatcher["_generate_once()"]
    end

    RewriteMain --> RewriteFn
    RewriteFn --> BackendDispatcher
    BackendDispatcher --> GeneratedCandidate
    GeneratedCandidate --> HumanizePass
    HumanizePass --> GumbelDetector
    HumanizePass --> MarkLLMDetector
    GumbelDetector --> EvaluatedVerdict
    MarkLLMDetector --> EvaluatedVerdict
```
Sources: `[service/scripts/rewrite_text.py:18-40](), [service/scripts/humanize_pass.py:109-115](), [service/scripts/text_detectors.py]()`

---

# Page: Image and Media Metadata Cleaning

# Image and Media Metadata Cleaning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [service/Dockerfile](service/Dockerfile)
- [service/scripts/av_meta.py](service/scripts/av_meta.py)
- [service/scripts/clean_audio.py](service/scripts/clean_audio.py)
- [service/scripts/clean_image.py](service/scripts/clean_image.py)
- [service/scripts/clean_video.py](service/scripts/clean_video.py)
- [service/scripts/image_meta.py](service/scripts/image_meta.py)
- [service/scripts/inspect_image.py](service/scripts/inspect_image.py)
- [tests/fixtures/sample_c2pa.avif](tests/fixtures/sample_c2pa.avif)
- [tests/fixtures/sample_c2pa.heic](tests/fixtures/sample_c2pa.heic)
- [tests/test_ai_generator_hints.py](tests/test_ai_generator_hints.py)
- [tests/test_av_meta.py](tests/test_av_meta.py)
- [tests/test_avif_heic.py](tests/test_avif_heic.py)
- [tests/test_c2patool_report.py](tests/test_c2patool_report.py)
- [tests/test_capabilities_tooling.py](tests/test_capabilities_tooling.py)
- [tests/test_clean_audio.py](tests/test_clean_audio.py)
- [tests/test_clean_video.py](tests/test_clean_video.py)
- [tests/test_image_formats_bmp_gif_tiff.py](tests/test_image_formats_bmp_gif_tiff.py)
- [tests/test_inspect_synthid_verdict.py](tests/test_inspect_synthid_verdict.py)
- [tests/test_synthid_score.py](tests/test_synthid_score.py)
- [tests/test_truncated_tail_preserved.py](tests/test_truncated_tail_preserved.py)

</details>



This page details the implementation of the image and media metadata cleaning subsystem (`image_meta.py` and `av_meta.py`), along with their associated CLI wrappers (`clean_image.py`, `inspect_image.py`, `clean_audio.py`, `clean_video.py`) and external tool integrations (`c2patool`, `exiftool`, `ffmpeg`). This subsystem is responsible for detecting and stripping provenance containers (C2PA/JUMBF), AI-related metadata hints, generator product tags, and media container tags from raster images, audio files, and video containers without mutating underlying pixel or audio waveform data. It also bridges into pixel-domain detection (SynthID) and destructive transform chains for uncooperative watermarks.

Sources: `[service/scripts/image_meta.py:1-5]()`, `[service/scripts/av_meta.py:1-23]()`, `[service/scripts/clean_image.py:1-15]()`, `[service/scripts/clean_audio.py:1-12]()`

---

## Format Sniffing and Container Support

The subsystem identifies container formats entirely from magic bytes rather than file extensions to prevent spoofing or misclassification. 

### Supported Raster Image Formats
- **PNG**: `\x89PNG\r\n\x1a\n` [service/scripts/image_meta.py:65-65]()
- **JPEG**: `\xff\xd8` [service/scripts/image_meta.py:66-66]()
- **WebP**: `RIFF` ... `WEBP` [service/scripts/image_meta.py:67-68]()
- **BMP**: `BM` [service/scripts/image_meta.py:69-69]()
- **GIF**: `GIF87a`, `GIF89a` [service/scripts/image_meta.py:70-70]()
- **TIFF (Classic & BigTIFF)**: Little-endian/Big-endian signatures (`II*\x00`, `MM\x00*`, `II+\x00`, `MM\x00+`) [service/scripts/image_meta.py:71-74]()

### Supported Audio and Video Containers
- **MP4 / MOV / M4A / M4V (ISOBMFF)**: `ftyp` box at offset 4 [service/scripts/av_meta.py:68-71]()
- **WAV (RIFF)**: `RIFF` ... `WAVE` [service/scripts/av_meta.py:72-73]()
- **FLAC**: `fLaC` or ID3v2 header preceding `fLaC` [service/scripts/av_meta.py:74-79]()
- **MP3**: ID3v2 header or MPEG frame synchronization bytes [service/scripts/av_meta.py:80-82]()

### Diagram: Format Sniffing to Parser Dispatch
```mermaid
graph TD
    INP["RawFileBytes"] --> SNIFF{"detect_format() or detect_av_format()"}
    
    SNIFF -- "PNG_SIG" --> PNG["inspect_png() / strip_png()"]
    SNIFF -- "JPEG_SOI" --> JPG["inspect_jpeg() / strip_jpeg()"]
    SNIFF -- "WEBP_RIFF" --> WEBP["inspect_webp() / strip_webp()"]
    SNIFF -- "ISOBMFF/AVIF" --> ISOBMFF["inspect_isobmff() / strip_isobmff()"]
    SNIFF -- "RIFF/WAVE" --> WAV["inspect_wav() / strip_wav()"]
    SNIFF -- "ID3v2/MP3" --> MP3["inspect_mp3() / strip_mp3()"]
    SNIFF -- "FLAC" --> FLAC["inspect_flac() / strip_flac()"]
```
Sources: `[service/scripts/image_meta.py:215-235]`, `[service/scripts/av_meta.py:68-83]()`

---

## C2PA/JUMBF Detection and AI Generator Hints

Detection relies on multi-layer pattern scanning across structured metadata chunks and raw byte payloads.

### Marker Taxonomy
1. **`C2PA_MARKERS`**: Targets Coalition for Content Provenance and Authenticity and JUMBF boxes (e.g., `c2pa`, `C2PA`, `jumb`, `JUMB`, `c2ma`, `contentcredentials`, `contentauth`, `cai:`) [service/scripts/image_meta.py:77-87]().
2. **`AI_META_HINTS`**: Broad keyword search for AI provenance flags including `digitalSourceType`, `trainedAlgorithmicMedia`, `compositeWithTrainedAlgorithmicMedia`, `AIGC`, and vendor strings (`Claude`, `Anthropic`, `OpenAI`, `SynthID`) [service/scripts/image_meta.py:89-107]().
3. **Key-Scoped Generator Products (`AI_GENERATOR_PRODUCTS`)**: To prevent false positives from everyday prose (e.g., "Claude Monet" or "Gemini constellation"), generator model names like `ChatGPT`, `DALL-E`, `Midjourney`, `Stable Diffusion`, `FLUX`, `Gemini`, and `Sora` are **only** matched against designated generator-bearing metadata keys (`Software`, `Creator`, `parameters`) in PNG text chunks (`tEXt`, `iTXt`, `zTXt`) [service/scripts/image_meta.py:138-177]().

Sources: `[service/scripts/image_meta.py:77-177]`, `[tests/test_ai_generator_hints.py:1-37]()`

---

## Parsers, Strippers, and Safety Budgets

Each file format parser implements structured inspection and clean stripping while preserving core image rendering or audio bitstreams.

### PNG Text Decompression Budgets
Compressed PNG text segments (`zTXt`, `iTXt`) are protected against decompression bomb attacks. The subsystem enforces `MAX_PNG_TEXT_DECOMPRESSED_BYTES` (1 MiB) via `zlib.decompressobj()`, raising `PngTextBudgetExceeded` if exceeded [service/scripts/image_meta.py:179-188]().

### Truncated-Tail Preservation
When stripping metadata from container edges (such as appended binary signatures or extra JUMBF boxes at the end of JPEGs or PNGs), the parser preserves essential end-of-file markers (`IEND` chunk for PNG, `EOI` marker for JPEG) without corrupting the trailing payload boundary [service/scripts/image_meta.py:1-2355]().

### ISOBMFF Box Walker (`av_meta.py` & `image_meta.py`)
Audio and video containers (MP4, MOV, M4A, M4V, AVIF, HEIC) reuse the robust ISOBMFF box parser from `image_meta.py` (`_parse_isobmff_boxes`, `_inspect_moov_udta`, `_strip_moov_udta`) [service/scripts/av_meta.py:94-140](). Metadata boxes (`uuid` XMP/C2PA boxes, `moov/udta` user-data tags) are either kept byte-identical or replaced with `free` or `skip` padding boxes, ensuring audio and video bitstreams remain bit-for-bit structurally valid.

Sources: `[service/scripts/image_meta.py:179-188]`, `[service/scripts/av_meta.py:94-157]()`

---

## External Tool Integration

When available in the host environment or container, optional system tools augment the standard library parsers:

- **`c2patool`**: Invoked via subprocess to inspect signed manifests and JUMBF claims. Results are verified against crash codes and missing-claim error strings (`No claim found`, `No JUMBF data found`) to prevent false positives [service/scripts/image_meta.py:1-2355](), `[tests/test_c2patool_report.py:49-65]()`.
- **`exiftool`**: Extracts deep XMP, EXIF, and IPTC metadata blocks, scanning for interesting AI lines [service/scripts/image_meta.py:1-2355]().
- **`ffmpeg` / `ffprobe`**: Probes and cleans media stream parameters in `av_meta.py`, `clean_audio.py`, and `clean_video.py` [service/scripts/av_meta.py:1-565](), `[service/scripts/clean_audio.py:1-311]()`.

Sources: `[service/scripts/image_meta.py:1-2356]`, `[tests/test_c2patool_report.py:34-85]()`, `[service/scripts/clean_audio.py:123-191]()`

---

## Destructive Transform Pipelines and Cleaners

When metadata removal is insufficient because watermarks are embedded directly in pixel or audio waveform data (such as SynthID, silentcipher, AudioSeal, or WavMark), auxiliary cleaning scripts execute specialized purification chains.

### Image Cleaning CLI (`clean_image.py`)
Coordinates metadata scrubbing via `clean_image()` and optional neural/diffusion pixel watermark removal models:
- `--remove-pixel ctrlregen`: Invokes CtrlRegen unprivileged subprocess with customized resource limits (`_CTRLREGEN_RLIMIT_AS` = 32 GiB) [service/scripts/image_meta.py:43-64](), `[service/scripts/clean_image.py:39-44]()`.
- `--remove-pixel diffusion`: Invokes MarkDiffusion `DiffusionPurification` [service/scripts/clean_image.py:39-44]().

### Audio Purification (`clean_audio.py`)
Because audio provenance watermarks survive ordinary transcoding, `clean_audio.py` applies a destructive transform chain via `ffmpeg` (tempo scaling, pitch shifting by >1 semitone, EQ highpass/lowpass/treble filters, and low-bitrate lossy re-encoding below 128 kbps) that exits the documented survival envelope of `provcheck` [service/scripts/clean_audio.py:1-120]().

Sources: `[service/scripts/clean_image.py:17-165]`, `[service/scripts/clean_audio.py:1-120]`, `[service/scripts/image_meta.py:43-64]()`

---

## Architecture and Code Entity Mapping

To bridge natural language concepts to concrete codebase entities, the following diagrams associate system functions with their underlying implementation modules.

### Diagram: Raster and Media Inspection Pipeline Entity Map
```mermaid
graph TD
    subgraph "CLI Entrypoints"
        CLIIMG["inspect_image.py:main()"]
        CLIAV["clean_audio.py:audio_purify()"]
    end

    subgraph "Core Parsers & Cleaners"
        IMETA["image_meta.py:inspect_image() / clean_image()"]
        AVMETA["av_meta.py:inspect_av() / clean_av()"]
        COMMON["common.py:classify_finding_confidence()"]
    end

    CLIIMG --> IMETA
    CLIAV --> AVMETA
    IMETA --> COMMON
    AVMETA --> COMMON
```
Sources: `[service/scripts/inspect_image.py:16-32]`, `[service/scripts/image_meta.py:191-212]`, `[service/scripts/av_meta.py:48-65]()`

### Diagram: External Tool and Pixel Watermark Subprocess Execution
```mermaid
graph TD
    subgraph "Cleaner Dispatch"
        CI["clean_image.py:main()"] --> CI_FN["image_meta.clean_image()"]
    end

    subgraph "Subprocess & Verification Subsystem"
        CI_FN --> SYN["image_meta.run_synthid_score()"]
        CI_FN --> C2PA["image_meta.run_optional_tools()"]
        CI_FN --> CTRL["image_meta.ctrlregen_preexec_fn()"]
    end
```
Sources: `[service/scripts/clean_image.py:143-162]`, `[service/scripts/image_meta.py:43-64]()`

---

# Page: Container and Document Metadata Cleaning

# 3.4. Container and Document Metadata Cleaning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [service/scripts/container_meta.py](service/scripts/container_meta.py)
- [tests/fixtures/sample_ai.pptx](tests/fixtures/sample_ai.pptx)
- [tests/fixtures/sample_ai.xlsx](tests/fixtures/sample_ai.xlsx)
- [tests/test_container_meta.py](tests/test_container_meta.py)
- [tests/test_embedded_data_uris.py](tests/test_embedded_data_uris.py)
- [tests/test_epub.py](tests/test_epub.py)
- [tests/test_ooxml_xlsx_pptx.py](tests/test_ooxml_xlsx_pptx.py)
- [tests/test_security_hardening.py](tests/test_security_hardening.py)
- [tests/test_single_quoted_attributes.py](tests/test_single_quoted_attributes.py)
- [tests/test_svg_security_hardening.py](tests/test_svg_security_hardening.py)
- [tests/test_zip_partial_evidence.py](tests/test_zip_partial_evidence.py)

</details>



## Purpose and Scope

The `service/scripts/container_meta.py` module is responsible for identifying and scrubbing AI provenance metadata, creator tags, and C2PA (Coalition for Content Provenance and Authenticity) markers from non-raster file formats [service/scripts/container_meta.py:1-5](). Unlike raster image and audio pipelines, this module targets structured containers and markup documents, including SVG vector graphics, HTML, Markdown, LaTeX, OOXML spreadsheets/presentations/documents (DOCX, XLSX, PPTX), OpenDocument Text (ODT), EPUB books, and PDF documents. 

The architecture is built around standard library primitives with strict security guardrails: zip decompression budgets, relationship/manifest pruning for compressed packages, embedded data URI inspection, and linear-time ReDoS-safe regex scanners. 

> **Child Page Link:** For deep technical details regarding multi-stage PDF remediation (including `exiftool`, `qpdf`, and Ghostscript passes), see [PDF Cleaning Pipeline](#3.4.1).

Sources: [service/scripts/container_meta.py:1-5]()

---

## Format Detection and Container Inspection

Format detection combines file extensions and byte-level sniffing (`detect_container_format`) to route files to appropriate inspection and cleaning handlers [service/scripts/container_meta.py:1-5](). Inspection results are aggregated into a standardized `ContainerInspectReport` dataclass that records whether C2PA markers or AI-specific provenance hints were detected [service/scripts/container_meta.py:1-5]().

### Supported Container Formats
| Format | Extensions | Detection Strategy |
| :--- | :--- | :--- |
| **SVG** | `.svg` | File extension or `b"<svg"` magic in the initial stream [service/scripts/container_meta.py:1-5]() |
| **PDF** | `.pdf` | File extension or `%PDF` header signature [service/scripts/container_meta.py:1-5]() |
| **DOCX** | `.docx` | Zip archive containing `word/document.xml` [service/scripts/container_meta.py:1-5]() |
| **XLSX** | `.xlsx` | Zip archive containing `xl/workbook.xml` [service/scripts/container_meta.py:1-5]() |
| **PPTX** | `.pptx` | Zip archive containing `ppt/presentation.xml` [service/scripts/container_meta.py:1-5]() |
| **ODT** | `.odt` | Zip archive containing `content.xml` and `meta.xml` [service/scripts/container_meta.py:1-5]() |
| **EPUB** | `.epub` | Zip archive containing `META-INF/container.xml` and `.opf` manifests [service/scripts/container_meta.py:1-5]() |
| **HTML** | `.html`, `.htm` | Extension-based markup classification [service/scripts/container_meta.py:1-5]() |
| **Markdown** | `.md`, `.mdx` | Extension-based markup classification [service/scripts/container_meta.py:1-5]() |

### Container Inspection Architecture

```mermaid
graph TD
    subgraph "Entry Point"
        A["inspect_file.py"] -- "dispatches" --> B["detect_container_format()"]
    end

    subgraph "Inspection Routing"
        B -- "SVG" --> C["inspect_svg()"]
        B -- "Markdown/HTML" --> D["inspect_markdown() / inspect_html()"]
        B -- "OOXML/ODT/EPUB" --> E["inspect_zip_container()"]
        B -- "PDF" --> F["inspect_pdf()"]
    end

    subgraph "Reporting"
        C & D & E & F -- "populates" --> G["ContainerInspectReport"]
        G -- "contains" --> H["has_c2pa: bool"]
        G -- "contains" --> I["has_ai: bool"]
        G -- "contains" --> J["findings: list[str]"]
    end
```
Sources: [service/scripts/container_meta.py:1-5](), [tests/test_container_meta.py:20-34]()

---

## Zip Traversal, Decompression Budgets, and Relationship Pruning

Many modern document formats (DOCX, XLSX, PPTX, ODT, EPUB) are ZIP-packaged collections of XML parts, relationships, and embedded media. Processing untrusted archives introduces security risks such as zip bombs and dangling relationship corruption.

### Zip Decompression Budgets
To defend against zip bombs, `container_meta.py` enforces a cumulative uncompressed size cap (`MAX_ZIP_DECOMPRESSED_BYTES = 128 * 1024 * 1024`) [service/scripts/container_meta.py:91-92](). 
- **Fast-Path Check (`_check_zip_budget`)**: Inspects declared central directory sizes (`ZipInfo.file_size`) to reject overtly oversized members immediately [service/scripts/container_meta.py:94-110]().
- **Authoritative Streaming (`_read_zip_member`)**: Because declared headers can be spoofed by malicious archives, member streams are read in chunks (`1 << 16` bytes), charging **actual** decompressed bytes to a shared budget accumulator and raising `ZipBudgetExceeded` the moment the cap is crossed [service/scripts/container_meta.py:112-135]().

### Relationship and Manifest Pruning
When parts containing AI provenance (such as custom XML elements, metadata parts, or AI-generated images) are removed from OOXML or EPUB packages, their corresponding entries must be pruned from packaging manifests (`[Content_Types].xml`, `content.opf`) and relationship parts (`_rels/.rels`, `*.rels`) [service/scripts/container_meta.py:1-5](). The pruners correctly handle both double-quoted and single-quoted XML attributes to prevent corrupting packages generated by third-party tools [tests/test_single_quoted_attributes.py:1-12](). Furthermore, partial read failures on individual members (e.g., corrupt deflate blocks) retain already-collected evidence from earlier parts rather than dropping data [tests/test_zip_partial_evidence.py:1-6]().

Sources: [service/scripts/container_meta.py:91-135](), [tests/test_security_hardening.py:59-130](), [tests/test_single_quoted_attributes.py:1-12](), [tests/test_zip_partial_evidence.py:1-6]()

---

## Markup, Vector, and Embedded Data URI Scrubbing

Markup and vector documents often conceal AI metadata inside XML tags, HTML `<meta>` attributes, JSON-LD provenance blocks, Markdown frontmatter, and base64-encoded embedded data URIs.

### Markup and Frontmatter Cleaning
- **HTML**: Strips `<meta>` tags whose names match generator keys (`GENERATOR_NAME_KEYS`), AI metadata attributes (`data-ai-*`), and JSON-LD script blocks containing provenance markers [service/scripts/container_meta.py:137-215]().
- **Markdown**: Parses YAML frontmatter blocks, dropping keys matching `AI_FRONTMATTER_KEYS` (e.g., `generator`, `ai_generated`, `anthropic`, `openai`) while preserving non-AI keys, markdown comments, and nested structures [tests/test_container_meta.py:47-99]().
- **SVG**: Uses linear-time XML/tag parsers to remove `metadata` elements, RDF/XMP packets, and editor attributes (`sodipodi:*`, `inkscape:*`) while guarding against entity expansion (XXE) attacks [tests/test_svg_security_hardening.py:1-28]().

### Embedded Data URI Inspection and Cleaning
Documents frequently embed raster images as data URIs (e.g., `<img src="data:image/png;base64,...">` or SVG `<image href="...">`) [tests/test_embedded_data_uris.py:1-5](). The inspection and cleaning logic extracts these embedded base64 payloads, passes them through the raster image cleaning pipeline (`image_meta.py`) to strip EXIF, XMP, and C2PA chunks, and re-encodes them into the document structure without disturbing surrounding text offsets or pixel integrity [tests/test_embedded_data_uris.py:30-62]().

Sources: [service/scripts/container_meta.py:137-215](), [tests/test_container_meta.py:47-99](), [tests/test_embedded_data_uris.py:1-62](), [tests/test_svg_security_hardening.py:1-28]()

---

## PDF Cleaning Overview

PDF files combine internal trailer dictionaries, cross-reference streams, XMP metadata streams, incremental update logs, and embedded file attachments. Because PDF remediation requires specialized structural rewriting and raster image recompression passes, it is isolated in a dedicated pipeline.

For detailed documentation on multi-stage remediation—including `exiftool` metadata stripping, `qpdf` structural linearization against incremental update leaks, Ghostscript deep-image passes, and recursive attachment cleaning—see [PDF Cleaning Pipeline](#3.4.1).

Sources: [service/scripts/container_meta.py:1-5]()

---

# Page: PDF Cleaning Pipeline

# PDF Cleaning Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [service/scripts/clean_file.py](service/scripts/clean_file.py)
- [service/scripts/container_meta.py](service/scripts/container_meta.py)
- [tests/test_clean_options_normalize_spaces.py](tests/test_clean_options_normalize_spaces.py)
- [tests/test_container_meta.py](tests/test_container_meta.py)
- [tests/test_embedded_data_uris.py](tests/test_embedded_data_uris.py)
- [tests/test_pdf_attachments.py](tests/test_pdf_attachments.py)
- [tests/test_pdf_deep_images.py](tests/test_pdf_deep_images.py)
- [tests/test_pdf_structural_rewrite.py](tests/test_pdf_structural_rewrite.py)
- [tests/test_security_hardening.py](tests/test_security_hardening.py)

</details>



## Purpose and Scope

The PDF cleaning pipeline provides multi-stage remediation for Portable Document Format (`.pdf`) files. Because PDF documents act as complex compound containers supporting incremental updates, embedded image XObjects, and file attachments (paperclips), standard single-pass metadata stripping leaves critical provenance vectors exposed. The pipeline implemented in `service/scripts/container_meta.py` orchestrates a sequential defense consisting of document-level stripping (`exiftool`), structural rewriting against incremental update leaks (`qpdf`), deep-image re-distillation rungs (`ghostscript`), recursive attachment cleaning, and robust degraded-mode fallbacks when optional binary tools are absent.

Sources: `service/scripts/container_meta.py`, `tests/test_pdf_deep_images.py`, `tests/test_pdf_structural_rewrite.py`, `tests/test_pdf_attachments.py`

---

## Multi-Stage Pipeline Architecture

The PDF remediation workflow flows through distinct sequential stages within `clean_pdf()` in `container_meta.py`. Each stage addresses a specific persistence layer inherent to the PDF format specification.

```mermaid
graph TD
    subcode["Code Entity Space: clean_pdf() execution flow"]
        Start["Input PDF File"] --> Stage1["exiftool -all= document strip"]
        Stage1 --> Stage2["qpdf structural rewrite / linearize"]
        Stage2 --> Stage3{"Deep Images Pass?"}
        Stage3 -- "--deep-images auto/always" --> GS["Ghostscript re-distillation"]
        Stage3 -- "never/lossless" --> Stage4
        GS --> Stage4{"Attachments Pass?"}
        Stage4 -- "--clean-attachments always/auto" --> Att["Extract and Clean Attachments via qpdf"]
        Stage4 -- "never" --> Output["Final Cleaned PDF"]
        Att --> Output
    end
```

Sources: `service/scripts/container_meta.py`, `tests/test_pdf_deep_images.py`, `tests/test_pdf_structural_rewrite.py`

---

## Stage 1: Document-Level Provenance Stripping (`exiftool`)

The initial layer targets document-level metadata dictionaries (`/Info`, `/Metadata` streams containing XMP packets, and catalog-level keys) by invoking `exiftool` with the `-all=` flag. This removes top-level properties such as producer strings, creator tools, and creation timestamps. 

However, `exiftool` operates via incremental updates by default, appending new object definitions and updating the trailer dictionary while leaving the original object payload bytes resident within the file structure.

Sources: `service/scripts/container_meta.py`, `tests/test_pdf_structural_rewrite.py`

---

## Stage 2: Structural Rewrite and Incremental Leak Prevention (`qpdf`)

To neutralize incremental update leaks (where an adversary or automated audit tool can recover pre-cleaning metadata using `-PDF-update:all=` or by scanning unreferenced object streams), `clean_pdf()` subjects the file to a structural rewrite using `qpdf`.

```mermaid
graph LR
    subcode2["Code Entity Space: qpdf Structural Rewrite"]
        Inc["Incremental PDF (Exiftool Updated)"] --> QPDF["qpdf --linearize / --restream"]
        QPDF --> Rebuilt["Fully Serialized Single-Pass PDF"]
        Rebuilt --> Drop["Unreferenced Objects / Info Dictionaries Dropped"]
    end
```

If `qpdf` is unavailable, the pipeline falls back to a degraded mode and reports an incremental leak warning in the inspection and cleaning metadata dictionary (`structural_rewrite: false`), refusing to claim complete erasure of hidden byte sequences.

Sources: `service/scripts/container_meta.py`, `tests/test_pdf_structural_rewrite.py`

---

## Stage 3: Deep-Image Pass Rungs (`ghostscript`)

Metadata such as EXIF blocks, XMP packets, or C2PA JUMBF manifests (APP11 markers) can be embedded directly within raster image XObjects inside the PDF stream. Neither document-level `exiftool` runs nor `qpdf` structural re-serialization inspect or strip payloads encapsulated within compressed image streams.

The pipeline invokes Ghostscript through configurable rungs controlled by the `--deep-images` CLI flag (`auto`, `always`, `lossless`, `never`):
- **`auto`**: Triggers Ghostscript re-distillation only if AI or C2PA markers survive the initial document strip pass.
- **`always`**: Unconditionally processes the document through Ghostscript to clear non-AI EXIF and container metadata from embedded raster objects.
- **`lossless`**: Re-distills while avoiding aggressive lossy recompression of image streams where possible.
- **`never`**: Bypasses the deep-image pass entirely.

Sources: `service/scripts/container_meta.py`, `tests/test_pdf_deep_images.py`

---

## Stage 4: Recursive Attachment Remediation (`clean_attachments`)

PDFs can store arbitrary files as embedded attachments (paperclips). These embedded files may carry their own AI provenance or watermarks. Controlled by the `--clean-attachments` parameter (`always`, `auto`, `never`), the pipeline extracts each attachment using `qpdf` commands (`--show-attachment`), routes it recursively through the unified cleaning router (`clean_file.py`), and re-embeds the cleaned payload back into the container structure.

| Option | Behavior |
| :--- | :--- |
| `always` (Default) | Strips metadata from every embedded file attachment unconditionally. |
| `auto` | Scans attachments and only cleans those exhibiting active AI/C2PA markers. |
| `never` | Leaves file attachments untouched within the container. |

Sources: `service/scripts/container_meta.py`, `service/scripts/clean_file.py`, `tests/test_pdf_attachments.py`

---

## Stage 5: Degraded-Mode Fallbacks and Error Resilience

The PDF pipeline is designed to maintain operational stability even when external binary dependencies (`exiftool`, `qpdf`, `gs`) are partially or entirely missing from the execution environment.

```mermaid
graph TD
    subcode3["Code Entity Space: Binary Probe and Fallback Logic"]
        Probe["which('exiftool'), which('qpdf'), which_ghostscript()"] --> CheckTools{"Binaries Present?"}
        CheckTools -- "Yes" --> FullPipeline["Execute Exiftool -> qpdf -> Ghostscript -> Attachments"]
        CheckTools -- "No / Partial" --> Degraded["Execute Python-native fallback & set status flags"]
        Degraded --> Report["Return actions and metadata dict with warning states"]
    end
```

When required binaries fail with non-zero exit codes (e.g., `qpdf` returning warning code `3` or failure code `2`), the pipeline captures stderr, logs actionable warnings, preserves intermediate safe outputs (such as the base `exiftool` output if `qpdf` encounters a fatal parse error), and populates result dictionaries to inform calling agents or HTTP service endpoints.

Sources: `service/scripts/container_meta.py`, `tests/test_pdf_structural_rewrite.py`, `tests/test_pdf_attachments.py`

---

# Page: Detection, Scoring, and Stylometry

# Detection, Scoring, and Stylometry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [service/scripts/detect_gumbel.py](service/scripts/detect_gumbel.py)
- [service/scripts/detect_text_watermark.py](service/scripts/detect_text_watermark.py)
- [service/scripts/inspect_text.py](service/scripts/inspect_text.py)
- [service/scripts/score_stylometry.py](service/scripts/score_stylometry.py)
- [service/scripts/synthid_text_server.py](service/scripts/synthid_text_server.py)
- [service/scripts/text_detectors.py](service/scripts/text_detectors.py)
- [service/scripts/text_watermark.py](service/scripts/text_watermark.py)
- [skills/clean-user-facing-text/references/detectors.md](skills/clean-user-facing-text/references/detectors.md)
- [tests/fixtures/stylometry_ai_sample.txt](tests/fixtures/stylometry_ai_sample.txt)
- [tests/fixtures/stylometry_human_sample.txt](tests/fixtures/stylometry_human_sample.txt)
- [tests/test_detect_endpoint.py](tests/test_detect_endpoint.py)
- [tests/test_gumbel_detector.py](tests/test_gumbel_detector.py)
- [tests/test_markllm_schemes.py](tests/test_markllm_schemes.py)
- [tests/test_stylometry.py](tests/test_stylometry.py)
- [tests/test_stylometry_empty_sentences.py](tests/test_stylometry_empty_sentences.py)
- [tests/test_text_detectors.py](tests/test_text_detectors.py)

</details>



## Purpose and Scope
This page details the detection, watermarking generation, and stylometric analysis subsystems of `watermarks-remover`. It covers the research watermark harnesses (`detect_text_watermark.py`, `text_detectors.py`), the model-free keyed-Gumbel detection engine (`detect_gumbel.py`), watermark generation and dispatch workflows (`text_watermark.py`, `synthid_text_server.py`), and the zero-LLM statistical stylometry engine (`score_stylometry.py`).

---

## 1. Research and Vendor Detection Protocols (`text_detectors.py`)
The system abstracts text watermark detectors behind a unified protocol interface, ensuring that unconfigured or failing detectors fail soft without blocking core text cleaning operations [service/scripts/text_detectors.py:5-13]().

### The `TextDetector` Protocol
Every detector conforms to a lightweight structural protocol defining a stable string identifier, an availability probe, and a detection execution method [service/scripts/text_detectors.py:54-60]():

```python
class TextDetector(Protocol):
    name: str

    def available(self) -> bool: ...

    def detect(self, text: str) -> dict[str, Any]: ...
```

### MarkLLM Integration (`detect_text_watermark.py`)
The `MarkLLMTextDetector` class coordinates detection against an external, user-provided checkout of the `THU-BPM/MarkLLM` research harness [service/scripts/detect_text_watermark.py:2-6](). Supported schemes are mapped to MarkLLM algorithm configuration identifiers [service/scripts/detect_text_watermark.py:43-53]():

```python
SCHEMES = {
    "kgw": "KGW",
    "synthid": "SynthID",
    "synthid-text": "SynthID",
    "exp": "EXP",
    "unigram": "Unigram",
    "sir": "SIR",
}
```

To prevent heavy transformer cold starts (~20 seconds) on every HTTP request, `text_detectors.py` supports a resident loopback worker daemon via `WATERMARKS_MARKLLM_PORT` [service/scripts/text_detectors.py:70-80](). If unavailable, it falls back to spawning a one-shot subprocess running `detect_text_watermark.py` using either the checkout's virtual environment interpreter or `sys.executable` [service/scripts/text_detectors.py:105-111]().

Sources: `service/scripts/text_detectors.py:1-434`, `service/scripts/detect_text_watermark.py:1-192`

---

## 2. Model-Free Keyed-Gumbel Detection (`detect_gumbel.py`)
The `detect_gumbel.py` script implements a zero-dependency, model-free implementation of the keyed-Gumbel (Aaronson EXP) statistical watermark detection algorithm [service/scripts/text_detectors.py:21-23]().

### Replay Arithmetic and Window Hashing
The detector reconstructs pseudo-random uniform variables over token windows using a secret cryptographic key (`WATERMARKS_GUMBEL_KEY`) [service/scripts/text_detectors.py:21-23](). 

1. **Tokenization:** Text is mapped into token IDs via a simple word tokenizer [tests/test_gumbel_detector.py:38-40]().
2. **Context Windowing:** For each token, the preceding $w$ tokens form a context window tuple [tests/test_gumbel_detector.py:97-98]().
3. **Repeated Window Masking:** To prevent linguistic repetition from artificially inflating statistical significance, identical context windows occurring after the first instance are skipped (`mask_repeated=True`) [tests/test_gumbel_detector.py:158-171]().
4. **Poisson Survival p-Value:** The aggregate score is evaluated against a Poisson survival function to compute a precise probability value (`p_value`) [tests/test_gumbel_detector.py:115-122, 190-194]().

Sources: `service/scripts/detect_gumbel.py`, `tests/test_gumbel_detector.py:1-194`

---

## 3. Watermark Generation and Sidecars (`text_watermark.py`)
Text watermark generation requests are managed by `text_watermark.py`, which validates options against a strict sanitization schema before routing them [service/scripts/text_watermark.py:2-8]().

### Option Validation and Timeout Bounds
The allowed options and their respective value constraints are defined in `ALLOWED_WATERMARK_OPTIONS` [service/scripts/text_watermark.py:29-42]():

```python
ALLOWED_WATERMARK_OPTIONS: frozenset[str] = frozenset({
    "scheme", "seed", "max_new_tokens", "min_length", 
    "temperature", "top_p", "model", "device", "config", "offline"
})
```

Timeouts are explicitly clamped between 1.0 and 600.0 seconds to prevent hanging requests [service/scripts/text_watermark.py:146-165]().

### The HTTP Sidecar (`synthid_text_server.py`)
To keep the core service container lightweight, heavy ML libraries (PyTorch, Transformers, MarkLLM) are isolated inside a sidecar container governed by `synthid_text_server.py` [service/scripts/synthid_text_server.py:1-18](). The sidecar maintains an LRU model cache (`_MODEL_CACHE`, bound by `WATERMARKS_MAX_CACHED_MODELS`) to hold active language models in memory across requests [service/scripts/synthid_text_server.py:51-55]().

Sources: `service/scripts/text_watermark.py:1-199`, `service/scripts/synthid_text_server.py:1-183`

---

## 4. Zero-LLM Stylometric Scoring (`score_stylometry.py`)
`score_stylometry.py` evaluates text for statistical AI cadence markers without relying on external machine learning frameworks [service/scripts/score_stylometry.py:2-6]().

### Core Metrics and Data Structures
The engine computes three primary indicators, packaged into a `StylometryReport` [service/scripts/score_stylometry.py:163-174]():

```mermaid
graph TD
    A["score_text_stylometry(text)"] --> B["compute_burstiness(sentences)"]
    A --> C["compute_mattr(words)"]
    A --> D["scan_ai_phrases(text)"]
    B --> E["StylometryReport"]
    C --> E
    D --> E
    E --> F["density_tier & score"]
```
*Sources: `service/scripts/score_stylometry.py:1-174`*

1. **AI Phrase Density:** Scans text against a tuple of 44 weighted regex patterns (`AI_PHRASE_PATTERNS`) capturing formulaic transitions (e.g., `delve into`, `rich tapestry`, `in today's fast-paced world`) [service/scripts/score_stylometry.py:38-139]().
2. **Burstiness Variance:** Calculates the coefficient of variation (CV) of sentence lengths across the document [service/scripts/score_stylometry.py:44-68](). Uniform sentence lengths strongly indicate machine generation.
3. **Lexical Diversity (MATTR):** Measures Moving-Average Type-Token Ratio to quantify vocabulary richness [tests/test_stylometry.py:71-81]().

### Density Tiers and Thresholds
The composite score maps directly to a discrete `density_tier` (`low`, `medium`, or `high`), where a score exceeding `DEFAULT_THRESHOLD` (0.65) triggers an affirmative suspicion verdict [service/scripts/score_stylometry.py:34-36, tests/test_stylometry.py:93-98](). Short texts below 30 words are flagged as `insufficient_length` [service/scripts/score_stylometry.py:35, tests/test_stylometry.py:101-107]().

Sources: `service/scripts/score_stylometry.py:1-174`, `tests/test_stylometry.py:1-129`

---

## 5. Architectural Bridges

### Natural Language Space to Detection Code Entities
This diagram maps abstract detection concepts and user-facing workflows to their concrete implementing files and functions within the codebase.

```mermaid
graph TD
    NL_Mark[""Research Watermark Detection""] --> Code_MD[""service/scripts/text_detectors.py:MarkLLMTextDetector""]
    NL_Gumbel[""Model-Free Keyed-Gumbel Detection""] --> Code_GB[""service/scripts/detect_gumbel.py:detect_text""]
    NL_Stylo[""Stylometric Cadence & Phrase Scanning""] --> Code_ST[""service/scripts/score_stylometry.py:score_text_stylometry""]
    NL_Side[""Containerized Text Generation Sidecar""] --> Code_SC[""service/scripts/synthid_text_server.py:_generate_watermarked_sample""]

    Code_MD --> Engine[""detect_text_watermark.py""]
    Code_GB --> Engine
    Code_ST --> Engine2[""inspect_text.py""]
    Code_SC --> Engine3[""text_watermark.py""]
```
*Sources: `service/scripts/text_detectors.py:1-150`, `service/scripts/detect_gumbel.py:1-50`, `service/scripts/score_stylometry.py:1-35`, `service/scripts/synthid_text_server.py:60-75`*

### Scoring and Pipeline Evaluation Flow
This diagram illustrates how raw text input flows through inspection scripts and scoring adapters to yield structured audit reports.

```mermaid
graph TD
    Input[""Raw Text Stream / File""] --> Read[""common.read_text_input()""]
    Read --> Insp[""text_unicode.inspect_text()""]
    Read --> Stylo[""score_stylometry.score_text_stylometry()""]
    Read --> Det[""text_detectors.MarkLLMTextDetector.detect()""]
    
    Insp --> Report[""Structured Report Dict""]
    Stylo --> Report
    Det --> Report
    Report --> Audit[""inspect_text.py --audit (SARIF / JSON)""]
```
*Sources: `service/scripts/inspect_text.py:60-116`, `service/scripts/score_stylometry.py:163-174`, `service/scripts/text_detectors.py:166-181`*

---

# Page: HTTP Service and API

# HTTP Service and API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [service/scripts/server.py](service/scripts/server.py)
- [skills/remove-ai-marks/SKILL.md](skills/remove-ai-marks/SKILL.md)
- [tests/test_http_server.py](tests/test_http_server.py)

</details>



This page provides a high-level overview of the HTTP service architecture implemented in `service/scripts/server.py`. The service provides a standard library-based HTTP interface that allows agent skills, web clients, and external tools to interact with the multi-vendor watermark removal and inspection pipelines over a REST API without requiring a local Python runtime or dependencies [README.md:16, service/scripts/server.py:2-5]. 

For granular details on specific endpoints, request validation, authentication, and container deployment, see the child pages:
- [Endpoints and Request Handling](#4.1)
- [Docker and Compose Deployment](#4.2)

---

## Architecture of `server.py` and Stdlib HTTP Stack

The service is built entirely on Python's standard library using `ThreadingHTTPServer` and `BaseHTTPRequestHandler` [service/scripts/server.py:54] to handle concurrent requests safely. Payloads are transmitted using a base64 JSON envelope where binary files and text contents are encoded to ensure safe transport over JSON [README.md:34, service/scripts/server.py:11-16]. 

To safeguard the server against denial-of-service vectors, incoming request sizes are bounded by `MAX_BODY_BYTES`, which accounts for base64 inflation relative to `MAX_INPUT_BYTES` [service/scripts/server.py:96-98]. Security hardening features include optional bearer token authentication (`API_KEY`) [service/scripts/server.py:33-35, 94], atomic temporary file generation, binary-as-text guards, and unprivileged container execution [service/scripts/server.py:33-36].

```mermaid
graph TD
    Client["ClientRequest"] -->|"HTTP POST/GET"| Handler["server.BaseHTTPRequestHandler"]
    Handler -->|"Dispatch"| Server["server.ThreadingHTTPServer"]
    Server -->|"Validate Payload"| Envelope["MAX_BODY_BYTES"]
    Envelope -->|"Decode base64"| Dispatcher["format_dispatch.classify_bytes"]
    Dispatcher -->|"Route Pipeline"| Backend["inspect_image / clean_text / clean_container"]
```
*Figure 1: HTTP request handling and pipeline dispatch flow.*

Sources: [service/scripts/server.py:33-98]()

---

## Overview of Endpoint Categories

The HTTP API exposes a comprehensive set of endpoints for service health discovery, capability probing, OpenAPI specification generation, and single-file or batch processing of text, images, AV media, and documents [service/scripts/server.py:7-24]. 

- **Discovery and Introspection**: `/health`, `/capabilities`, and `/openapi.json` report service version status, runtime dependencies, optional binary availability, and dynamic OpenAPI 3.0.3 definitions [service/scripts/server.py:8-10, tests/test_http_server.py:114-127].
- **Single-File Operations**: `/inspect`, `/detect`, `/clean`, and `/watermark` accept base64-encoded file payloads along with operational parameters and return structured JSON reports and processed assets [service/scripts/server.py:11-16].
- **Batch Operations**: `/inspect/batch`, `/detect/batch`, `/clean/batch`, and `/watermark/batch` process multiple items concurrently while ensuring per-item error isolation so that individual file failures never abort the entire batch [service/scripts/server.py:17-31].

For detailed schemas, request/response formats, error codes, and bearer token handling, see [Endpoints and Request Handling](#4.1).

Sources: [service/scripts/server.py:7-31](), [tests/test_http_server.py:107-140]()

---

## Containerized Deployment and Sidecars

The HTTP service is designed to run inside containerized environments using `service/Dockerfile` alongside specialized sidecar images [README.md:16, service/scripts/server.py:35]. The container environment pre-configures optional CLI binaries and heavy AI research backends such as MarkLLM, SynthID, and CtrlRegen [skills/remove-ai-marks/SKILL.md:58-64].

At startup, `server.py` queries the runtime environment to determine which optional tools (such as `c2patool`, `exiftool`, `qpdf`, `ghostscript`, and `ffmpeg`) are accessible and fully functional via `_tool_usable()` [service/scripts/server.py:170-176]. This capability probing mechanism ensures that `/capabilities` accurately reflects the server's remediation power [skills/remove-ai-marks/SKILL.md:58-65].

```mermaid
graph TD
    Server["service/scripts/server.py"] -->|"Probe Binary"| Capability["_tool_usable"]
    Capability -->|"Check PATH and Execution"| Binaries["c2patool / exiftool / qpdf / ghostscript / ffmpeg"]
    Server -->|"Expose Status"| Endpoint["GET /capabilities"]
    Endpoint -->|"JSON Report"| Client["Agent Skill or UI"]
```
*Figure 2: Capability probing and sidecar integration architecture.*

For instructions on configuring Docker compose profiles, environment variables, and release workflows, see [Docker and Compose Deployment](#4.2).

Sources: [service/scripts/server.py:170-176](), [skills/remove-ai-marks/SKILL.md:58-65]()

---

# Page: Endpoints and Request Handling

# Endpoints and Request Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [service/scripts/detect_gumbel.py](service/scripts/detect_gumbel.py)
- [service/scripts/server.py](service/scripts/server.py)
- [service/scripts/text_detectors.py](service/scripts/text_detectors.py)
- [tests/test_binary_guard.py](tests/test_binary_guard.py)
- [tests/test_clean_file_quiet.py](tests/test_clean_file_quiet.py)
- [tests/test_detect_endpoint.py](tests/test_detect_endpoint.py)
- [tests/test_gumbel_detector.py](tests/test_gumbel_detector.py)
- [tests/test_http_server.py](tests/test_http_server.py)
- [tests/test_json_exit_code.py](tests/test_json_exit_code.py)
- [tests/test_text_detectors.py](tests/test_text_detectors.py)

</details>



## Purpose and Scope
This page provides a technical reference for the HTTP service and request handling architecture implemented in `service/scripts/server.py` [service/scripts/server.py:1-37](). The service provides a stdlib-only HTTP interface exposing the watermark inspection, detection, cleaning, and generation pipelines for agent skills and web applications without requiring local CLI execution [service/scripts/server.py:2-5](). This document details endpoint behaviors, batch request processing with error isolation, security controls (bearer authentication, payload size caps, binary guards), and internal request lifecycles.

---

## Service Architecture and Endpoint Reference
The HTTP service runs on Python's standard library `ThreadingHTTPServer` and `BaseHTTPRequestHandler` [service/scripts/server.py:54](). Incoming requests are processed concurrently across threads, base64-decoded into temporary files, classified using `format_dispatch.py` [service/scripts/server.py:79](), and routed to their respective processing layers.

The service exposes the following endpoint set:

| Endpoint | Method | Description | Source Reference |
| :--- | :--- | :--- | :--- |
| `/health` | `GET` | Health check returning service status and version string. | `[service/scripts/server.py:8]()` |
| `/capabilities` | `GET` | Enumerates available binaries (`c2patool`, `exiftool`, `qpdf`, `ghostscript`, `ffmpeg`), scorers, and detector models. | `[service/scripts/server.py:9]()` |
| `/openapi.json` | `GET` | Dynamically generated OpenAPI 3.0.3 specification covering all routes and payloads. | `[service/scripts/server.py:10]()` |
| `/inspect` | `POST` | Decodes base64 file payload, inspects metadata and structure, and returns findings JSON. | `[service/scripts/server.py:11]()` |
| `/detect` | `POST` | Executes configured statistical and research watermark detectors on the input. | `[service/scripts/server.py:12]()` |
| `/clean` | `POST` | Cleans the input file based on provided options and returns base64-encoded output with reports. | `[service/scripts/server.py:13-14]()` |
| `/watermark` | `POST` | Generates statistical text watermarks given text, keys, and options. | `[service/scripts/server.py:15-16]()` |
| `/inspect/batch` | `POST` | Batch variant of `/inspect` processing multiple files sequentially. | `[service/scripts/server.py:17-18]()` |
| `/detect/batch` | `POST` | Batch variant of `/detect` processing multiple items. | `[service/scripts/server.py:19-20]()` |
| `/clean/batch` | `POST` | Batch variant of `/clean` processing multiple files with per-item isolation. | `[service/scripts/server.py:21-22]()` |
| `/watermark/batch`| `POST` | Batch variant of `/watermark` processing multiple text payloads. | `[service/scripts/server.py:23-24]()` |

Sources: `[service/scripts/server.py:7-24]()`

---

## Request Lifecycle and Dispatch Pipeline
When a request hits a POST endpoint (such as `/clean` or `/inspect`), the request handler validates authentication and body sizes, decodes the base64 `file` field into a secure temporary file, and routes it through classification and processing routines.

```mermaid
graph TD
    Client["HTTPClient"] -->|POST Request| Server["server.py ThreadingHTTPServer"]
    Server -->|Validate Auth| AuthCheck["API_KEY Validation"]
    AuthCheck -->|Validate Length| SizeCheck["MAX_BODY_BYTES Check"]
    SizeCheck -->|Decode Base64| TempFile["tempfile.NamedTemporaryFile"]
    TempFile -->|Detect Format| Classifier["format_dispatch.py classify_bytes()"]
    Classifier -->|Text Format| TextEngine["text_unicode.py clean_text()"]
    Classifier -->|Image Format| ImageEngine["image_meta.py clean_image()"]
    Classifier -->|Container Format| ContainerEngine["container_meta.py clean_container()"]
    TextEngine --> JSONResponse["JSON Response Envelope"]
    ImageEngine --> JSONResponse
    ContainerEngine --> JSONResponse
```
Sources: `[service/scripts/server.py:54-120]`, `[service/scripts/server.py:380-600]()`

---

## Batch Endpoints and Per-Item Error Isolation
Batch variants (`/inspect/batch`, `/detect/batch`, `/clean/batch`, `/watermark/batch`) allow clients to submit collections of files in a single HTTP transaction [service/scripts/server.py:17-24](). 

### Batch Controls and Isolation Rules
* **Batch Size Cap:** Requests are bounded by `MAX_BATCH_FILES` (default `50`), preventing resource exhaustion from excessively large request arrays [service/scripts/server.py:29-31,103](). Total payload size remains bounded by `MAX_BODY_BYTES` [service/scripts/server.py:30-31]().
* **Error Isolation:** Individual items in a batch are processed within isolated try-except blocks. If a single item fails (e.g., due to an unknown format, malformed base64, or option validation error), that entry receives an `"ok": false` flag and an `"error"` string in the response array. **A failure in one item never aborts or fails the remainder of the batch [service/scripts/server.py:26-31]().**

```mermaid
graph TD
    BatchStart["POST /clean/batch Request"] --> ParseJSON["server.py Parse JSON Payload"]
    ParseJSON --> LimitCheck["Check len files <= MAX_BATCH_FILES"]
    LimitCheck --> LoopFiles["For each file item in batch"]
    LoopFiles --> TryItem["try: Single File Pipeline"]
    TryItem -->|Success| ResOK["Set ok: true, populate cleaned/report"]
    TryItem -->|Exception Raised| ResErr["catch Exception: set ok: false, add error string"]
    ResOK --> AppendResult["Append result object to array"]
    ResErr --> AppendResult
    AppendResult --> CheckMore{More files?}
    CheckMore -->|Yes| LoopFiles
    CheckMore -->|No| SendResponse["Return JSON results Envelope"]
```
Sources: `[service/scripts/server.py:26-31]`, `[service/scripts/server.py:103]()`

---

## Security Controls and Hardening
The HTTP service incorporates multi-layered hardening to ensure safe deployment in development and production environments:

1. **Bearer Token Authentication:** If the `WATERMARKS_SERVER_API_KEY` environment variable is configured, every incoming request must provide a matching `Authorization: Bearer <key>` header [service/scripts/server.py:92-94](). Unauthenticated or mismatched requests are rejected with HTTP `401 Unauthorized`.
2. **Payload Envelope Caps (`MAX_BODY_BYTES`):** Total request body size is capped at `MAX_BODY_BYTES`, which accounts for base64 inflation (`MAX_INPUT_BYTES + (MAX_INPUT_BYTES >> 1)`) to ensure decoded files never exceed memory or storage safety limits [service/scripts/server.py:96-98]().
3. **Path-Traversal-Safe Temporary Files:** All binary payloads are written to securely generated, temporary files via `tempfile` with restricted file permissions, avoiding path-traversal vulnerabilities during processing [service/scripts/server.py:48]()
4. **Binary Guards:** Text cleaning and inspection endpoints enforce binary-input guards (`looks_binary`) to prevent binary objects (such as archives or compiled executables) from being incorrectly parsed as prose [service/scripts/server.py:67]().

Sources: `[service/scripts/server.py:33-36]`, `[service/scripts/server.py:92-98]()`, `[tests/test_http_server.py:154-162]()`

---

# Page: Docker and Compose Deployment

# Docker and Compose Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/release-images.yml](.github/workflows/release-images.yml)
- [compose-check.sh](compose-check.sh)
- [compose.yaml](compose.yaml)
- [docs/plans/ideas/deployment-docker-cli-api.md](docs/plans/ideas/deployment-docker-cli-api.md)
- [service/Dockerfile](service/Dockerfile)
- [service/Dockerfile.markllm](service/Dockerfile.markllm)
- [service/Dockerfile.synthid](service/Dockerfile.synthid)
- [service/scripts/clean_video.py](service/scripts/clean_video.py)
- [service/scripts/synthid_score_server.py](service/scripts/synthid_score_server.py)
- [tests/test_capabilities_tooling.py](tests/test_capabilities_tooling.py)
- [tests/test_clean_video.py](tests/test_clean_video.py)
- [tests/test_synthid_text_server.py](tests/test_synthid_text_server.py)
- [tests/test_watermark_endpoint.py](tests/test_watermark_endpoint.py)

</details>



This page details the containerized deployment architecture of `watermarks-remover`, covering the primary HTTP service container (`service/Dockerfile`), optional research and harness containers (`service/Dockerfile.markllm`, `service/Dockerfile.synthid`, `service/Dockerfile.ctrlregen`), multi-container bring-up profiles via `compose.yaml`, environment configuration (`.env.example`), dynamic capability probing for system binaries, and the automated release-images pipeline.

---

## 1. Core Service Container (`service/Dockerfile`)

The core HTTP service image (`wr-core`) packs the Layer A text cleaners, metadata stripping utilities, and external system binaries (`exiftool`, `qpdf`, `ghostscript`, `ffmpeg`, and `c2patool`) into a single unprivileged container image.

### Hardening and Security Features
- **Base Image Digest Pinned**: Built from `python:3.14-slim` pinned by cryptographic digest to prevent drift [service/Dockerfile:28]().
- **External Binaries**: Installs Perl-based ExifTool (`libimage-exiftool-perl`), `qpdf`, `Ghostscript`, and `FFmpeg` via `apt-get` [service/Dockerfile:34-44]().
- **Content Authenticity Tool (`c2patool`)**: Fetched from the upstream `contentauth/contentauth` repository at a pinned release tag and verified via a hardcoded SHA-256 checksum before installation to `/usr/local/bin/c2patool` [service/Dockerfile:23-24, 46-51]().
- **Permissions Normalization**: Explicitly normalizes script permissions (`chmod -R a+rX /app/scripts`) to prevent restrictive host `umask` settings from breaking readability for runtime users [service/Dockerfile:55-60]().
- **Unprivileged Runtime User**: Drops privileges to a dedicated non-root user (`remover`, UID `10001`) with a disabled shell, mitigating potential arbitrary-file-write vulnerabilities in parsing engines [service/Dockerfile:64-67]().
- **Container Hygiene**: Runs with a read-only root filesystem (`read_only: true`), an ephemeral `/tmp` tmpfs mount, and process initialization (`init: true`) [compose.yaml:37-41]().

Sources: [service/Dockerfile:1-76](), [compose.yaml:20-43]()

---

## 2. Sidecar and Research Harness Images

Heavy ML models, proprietary detectors (such as Google SynthID pixel scorers), and research harnesses (MarkLLM) are isolated into separate Dockerfiles due to heavy dependencies (PyTorch) and non-redistributable upstream licenses.

### Sidecar Images Overview
- **`service/Dockerfile.markllm`**: Builds the `wr-markllm` image and the `wr-synthid-text` HTTP sidecar. It clones the THU-BPM/MarkLLM repository at a pinned commit reference (`MARKLLM_REF`), applies a sparse checkout for watermark and evaluation utilities, installs pinned Python requirements including PyTorch, and runs as an unprivileged user (`markllm`, UID `10001`) [service/Dockerfile.markllm:1-82]().
- **`service/Dockerfile.synthid`**: Builds the local-only `watermarks-remover-synthid-scorer` image and the `wr-synthid-score` HTTP sidecar (`synthid_score_server.py`) [compose.yaml:141-180](). Upstream code is subject to non-commercial research licensing terms and is never pushed to public registries [compose.yaml:146-147]().
- **`service/Dockerfile.ctrlregen`**: Builds the `watermarks-remover-ctrlregen:local` image for GPU-accelerated pixel purification using upstream diffusion-based watermark removal tools [compose.yaml:121-140]().

Sources: [service/Dockerfile.markllm:1-82](), [compose.yaml:103-180]()

---

## 3. Docker Compose Deployment Profiles (`compose.yaml`)

Orchestration is managed via `compose.yaml` using Docker Compose profiles (`harness` and `heavy`) to conditionally spin up sidecars alongside the core service (`wr-core`) [compose.yaml:1-186]().

```mermaid
graph TD
    subcol["Client Space"]
    CLI["User CLI / Agent Skill"] -->|"HTTP / REST"| WRCore["wr-core (Port 8765)"]

    subgraph "Docker Compose Infrastructure"
        WRCore -->|"WATERMARKS_SYNTHID_TEXT_URL"| SynthIDText["wr-synthid-text (Sidecar)"]
        WRCore -->|"WATERMARKS_SYNTHID_SCORER_URL"| SynthIDScore["wr-synthid-score (Sidecar)"]
        
        subgraph "Harness Profile"
            MarkLLM["wr-markllm (Evaluation)"]
            MarkDiffusion["wr-markdiffusion (Purification)"]
        end

        subgraph "Heavy Profile"
            CtrlRegen["wr-ctrlregen (Pixel GPU)"]
            SynthIDScore
        end
    end

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: High-level container architecture mapping core HTTP routing to optional profile sidecars.*

### Profile Definitions
- **Default (Core Only)**: Brings up `wr-core` bound to `127.0.0.1:8765` [compose.yaml:20-43]().
- **`harness` Profile**: Activates `wr-markllm`, `wr-synthid-text`, and `wr-markdiffusion` services for evaluation benchmarks and text generation sidecars [compose.yaml:44-120]().
- **`heavy` Profile**: Activates `wr-ctrlregen`, `wr-synthid`, and `wr-synthid-score` services for pixel-domain purification and neural watermark scoring [compose.yaml:121-180]().

Sources: [compose.yaml:1-186]()

---

## 4. Environment Configuration (`.env.example`)

Environment variables configure authentication tokens, sidecar endpoints, and Layer B rewrite models [/.env.example:1-63](). 

| Variable | Scope | Description |
| :--- | :--- | :--- |
| `WATERMARKS_SERVER_API_KEY` | Core Service | Optional shared Bearer token required for all `/v1` or root API requests [/.env.example:10]() |
| `HF_TOKEN` | Harness / Heavy | Hugging Face token for downloading gated models (e.g., CtrlRegen, MarkLLM) [/.env.example:29]() |
| `WATERMARKS_SYNTHID_SCORER_URL` | Heavy Profile | Endpoint URL pointing `wr-core` to the `wr-synthid-score` sidecar [/.env.example:34]() |
| `WATERMARKS_SYNTHID_TEXT_URL` | Harness Profile | Endpoint URL pointing `wr-core` to the `wr-synthid-text` text generation sidecar [/.env.example:41]() |
| `WATERMARKS_REWRITE_BACKEND` | Layer B Rewrite | Backend selection (`ollama` or `openai-compatible`) [/.env.example:56]() |

Sources: [/.env.example:1-63]()

---

## 5. Capability Probing and Optional Binaries

The HTTP service exposes a `/capabilities` endpoint that dynamically inspects the container runtime environment to report which system tools and optional backends are available [tests/test_capabilities_tooling.py:1-46]().

```mermaid
graph TD
    Client["HTTP Client"] -->|"GET /capabilities"| ServerHandler["server.Handler"]
    ServerHandler -->|"Invokes"| CapProbe["server._tool_usable"]
    
    CapProbe -->|"Checks VERSION_FLAG"| ToolCheck{"shutil.which(tool)"}
    ToolCheck -->|Found| RunSubproc["subprocess.run(tool + flag)"]
    ToolCheck -->|Missing| ReportFalse["Return False"]
    
    RunSubproc -->|"Exit Code == 0"| ReportTrue["Return True (Available)"]
    RunSubproc -->|"Exit Code != 0"| ReportFalse

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Capability probing mechanism implemented via `server._tool_usable` and `server._VERSION_FLAG`.*

### Implementation Details
- **Version Flag Mapping**: Because utilities like `ffmpeg` exit with status codes on `--version` without custom flags, `server.py` maintains a `_VERSION_FLAG` mapping dictionary (e.g., mapping `ffmpeg` to `-version`) [tests/test_capabilities_tooling.py:30-31]().
- **Core Image Package Assertion**: Automated tests (`test_capabilities_tooling.py`) parse `service/Dockerfile` to guarantee that all tools advertised by `/capabilities` (`ffmpeg`, `ghostscript`, `qpdf`, `libimage-exiftool-perl`, and `/usr/local/bin/c2patool`) are explicitly installed during image builds [tests/test_capabilities_tooling.py:40-46]().

Sources: [tests/test_capabilities_tooling.py:1-46]()

---

## 6. Release Images Workflow (`release-images.yml`)

Automated publishing of core and harness images to GitHub Container Registry (`ghcr.io`) is managed via GitHub Actions [/.github/workflows/release-images.yml:1-73]().

- **Triggers**: Executes on git tags matching `v*` or manually via `workflow_dispatch` [/.github/workflows/release-images.yml:3-7]().
- **Build-Core Job**: Builds `service/Dockerfile`, pushing tagged versions alongside the `:latest` tag to `ghcr.io/guillaumemeyer/watermarks-remover` with GitHub Actions cache integration [/.github/workflows/release-images.yml:15-42]().
- **Build-Harnesses Job**: Runs a matrix build for `Dockerfile.markllm` and `Dockerfile.markdiffusion`, publishing versioned and `-latest` variants [/.github/workflows/release-images.yml:43-73]().

Sources: [/.github/workflows/release-images.yml:1-73]()

---

# Page: Optional Heavy Backends and Harnesses

# Optional Heavy Backends and Harnesses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [service/Dockerfile.ctrlregen](service/Dockerfile.ctrlregen)
- [service/scripts/requirements-ctrlregen.txt](service/scripts/requirements-ctrlregen.txt)
- [service/scripts/requirements-markllm.txt](service/scripts/requirements-markllm.txt)
- [service/scripts/requirements-synthid-scorer.txt](service/scripts/requirements-synthid-scorer.txt)
- [service/scripts/setup_markdiffusion.sh](service/scripts/setup_markdiffusion.sh)
- [service/scripts/setup_markllm.sh](service/scripts/setup_markllm.sh)

</details>



The `watermarks-remover` architecture isolates research-grade, heavy machine learning backends and evaluation harnesses from the core production removal pipeline. These optional dependencies—including specialized text watermark verifiers, generative diffusion purifiers, spectral pixel scoring sidecars, and black-box watermark stealing modules—are license-restricted, computationally expensive, and depend on exact pinned framework versions (`torch`, `transformers`, `diffusers`). They are never bundled into the core distribution images or installed by default. Instead, they are bootstrapped on demand via dedicated shell scripts [service/scripts/setup_markllm.sh:1-133](), containerized in isolated sidecar Dockerfiles [service/Dockerfile.ctrlregen:1-66](), and governed by explicit environment configuration and strict requirements lockfiles [service/scripts/requirements-markllm.txt:1-35]().

```mermaid
graph TD
    sub5["Optional Heavy Backends"]
    sub5 --> synthid["SynthID Scorers (Pixel & Text)"]
    sub5 --> harness["MarkLLM, MarkDiffusion, CtrlRegen"]
    sub5 --> stealer["Watermark Stealing Module (stealer/)"]
    
    synthid -->|"References"| reqsSynth["service/scripts/requirements-synthid-scorer.txt"]
    harness -->|"Bootstrap"| setupMark["service/scripts/setup_markllm.sh"]
    harness -->|"Containerize"| dockerCtrl["service/Dockerfile.ctrlregen"]
    harness -->|"Isolate Pins"| reqsCtrl["service/scripts/requirements-ctrlregen.txt"]

    Sources: service/scripts/requirements-markllm.txt:1-36, service/scripts/requirements-synthid-scorer.txt:1-18, service/scripts/requirements-ctrlregen.txt:1-33, service/scripts/setup_markllm.sh:1-134, service/Dockerfile.ctrlregen:1-67
```

Sources: `service/scripts/requirements-markllm.txt:1-36`, `service/scripts/requirements-synthid-scorer.txt:1-18`, `service/scripts/requirements-ctrlregen.txt:1-33`, `service/scripts/setup_markllm.sh:1-134`, `service/Dockerfile.ctrlregen:1-67`

---

## 5.1 SynthID Scorers (Pixel and Text)

The system supports reverse-engineered SynthID detection for both text and pixel domains via dedicated sidecars and adapters. These rely on specialized spectral codebooks, numerical scoring scripts, and isolated Python environments. Pixel scoring uses strict version pins for scientific libraries to ensure stable array manipulation and frequency domain analysis [service/scripts/requirements-synthid-scorer.txt:1-17](). 

For full technical details on the `score_synthid.py` adapter, exit codes, spectral artifact recovery, `synthid_score_server.py` and `synthid_text_server.py` sidecars, bootstrap scripts (`setup_synthid.sh`/`.ps1`), and `Dockerfile.synthid`, see [SynthID Scorers (Pixel and Text)](#5.1).

Sources: `service/scripts/requirements-synthid-scorer.txt:1-18`

---

## 5.2 MarkLLM, MarkDiffusion, and CtrlRegen

The optional research harnesses provide verification and purification capabilities for generative AI watermarks across text and image domains:
- **MarkLLM**: Implements statistical text watermark detection harnesses (such as KGW and SynthID text variants) through explicit framework locking and sparse-checkout mechanisms [service/scripts/setup_markllm.sh:1-133](), [service/scripts/requirements-markllm.txt:1-35]().
- **MarkDiffusion**: Provides image-watermark evaluation and purification scripts via PyPI or editable checkouts [service/scripts/setup_markdiffusion.sh:1-137]().
- **CtrlRegen**: Implements pixel-domain removal through containerized isolation (`mertizci/noai-watermark`), running under an unprivileged system user (`remover`) with pinned historical ML dependencies (`diffusers==0.27.2`, `transformers==4.37.2`) [service/Dockerfile.ctrlregen:1-66](), [service/scripts/requirements-ctrlregen.txt:1-32]().

```mermaid
graph TD
    NLSpace["User Natural Language Request"] --> SetupScript["setup_markllm.sh / setup_markdiffusion.sh"]
    SetupScript --> SparseClone["Git Sparse Checkout (THU-BPM)"]
    SparseClone --> VenvCreate["Create Isolated .venv"]
    VenvCreate --> TorchInstall["Install Platform-Specific torch"]
    TorchInstall --> ReqInstall["Install Pinned requirements-*.txt"]
    ReqInstall --> CodeExec["Run Detection / Harness Script"]

    Sources: service/scripts/setup_markllm.sh:1-134, service/scripts/setup_markdiffusion.sh:1-138, service/scripts/requirements-markllm.txt:1-36
```

For complete technical specifications, license caveats, and container security profiles, see [MarkLLM, MarkDiffusion, and CtrlRegen](#5.2).

Sources: `service/scripts/requirements-markllm.txt:1-36`, `service/scripts/setup_markllm.sh:1-134`, `service/scripts/setup_markdiffusion.sh:1-138`, `service/Dockerfile.ctrlregen:1-67`, `service/scripts/requirements-ctrlregen.txt:1-33`

---

## 5.3 Watermark Stealing Research Module (stealer/)

The codebase includes an isolated research module (`stealer/`) designed to analyze the robustness of statistical watermarks through black-box querying and parameter estimation. It features corpus generation (`download_prompts.py`), context tokenization counters (`tokens.py`), statistical estimators (`scorer.py`), and a CLI query-build-detect pipeline (`steal.py`). 

For details on the $s^*$ estimator, demote/promote tactics, and responsible research guidelines, see [Watermark Stealing Research Module (stealer/)](#5.3).

Sources: `service/scripts/requirements-markllm.txt:1-36`

---

# Page: SynthID Scorers (Pixel and Text)

# SynthID Scorers (Pixel and Text)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [service/Dockerfile.synthid](service/Dockerfile.synthid)
- [service/scripts/clean_image.py](service/scripts/clean_image.py)
- [service/scripts/inspect_image.py](service/scripts/inspect_image.py)
- [service/scripts/score_synthid.py](service/scripts/score_synthid.py)
- [service/scripts/setup_ctrlregen.sh](service/scripts/setup_ctrlregen.sh)
- [service/scripts/setup_synthid.sh](service/scripts/setup_synthid.sh)
- [service/scripts/synthid_score_server.py](service/scripts/synthid_score_server.py)
- [tests/test_inspect_synthid_verdict.py](tests/test_inspect_synthid_verdict.py)
- [tests/test_markllm_detect.py](tests/test_markllm_detect.py)
- [tests/test_synthid_score.py](tests/test_synthid_score.py)
- [tests/test_synthid_stdout_purity.py](tests/test_synthid_stdout_purity.py)

</details>



The purpose of this section is to document the optional, license-isolated SynthID detection and scoring infrastructure within `watermarks-remover`. Because Google SynthID pixel-watermarking technology and its research reverse-engineering counterparts (e.g., `aloshdenny/reverse-SynthID`) operate under non-commercial research licenses and depend on heavy external libraries (such as OpenCV, SciPy, and PyWavelets), they are decoupled from the core HTTP service and container images. This page details the `score_synthid.py` adapter, exit codes, bootstrapping scripts (`setup_synthid.sh`), HTTP sidecars (`synthid_score_server.py`), and container isolation (`Dockerfile.synthid`).

---

## 1. `score_synthid.py` Adapter and Exit Codes

The `score_synthid.py` script serves as a specialized adapter that bridges the `watermarks-remover` pipeline with an external `reverse-SynthID` checkout [service/scripts/score_synthid.py:2-16](). It avoids vendoring copyrighted research code by dynamically importing extractors at runtime [service/scripts/score_synthid.py:4-8]().

### Core Implementation
The entry point exposes `score_file(path, *, upstream_dir=None, codebook=None, model=None)` [service/scripts/score_synthid.py:39-45](). It resolves the upstream repository directory via the `REVERSE_SYNTHID_DIR` environment variable or the `--upstream-dir` CLI flag [service/scripts/score_synthid.py:57-58](). It verifies the presence of the extraction path (`src/extraction`) and the spectral codebook artifact (`artifacts/spectral_codebook_v4.npz`) [service/scripts/score_synthid.py:66-75]().

To prevent upstream library chatter (such as `print()` calls during codebook initialization) from corrupting JSON payloads requested by parent processes like `image_meta.py`, `score_file` uses `contextlib.redirect_stdout(sys.stderr)` during extractor execution [service/scripts/score_synthid.py:93-101]().

### Exit Codes Contract
The script uses a strict exit-code contract to signal execution status:
* `0`: Scored successfully (payload emitted on stdout).
* `1`: Scorer runtime error (exception during extraction) [service/scripts/score_synthid.py:10-14]().
* `2`: Bad input (missing/unreadable file or invalid arguments) [service/scripts/score_synthid.py:10-14]().
* `3`: Scorer unavailable (missing `REVERSE_SYNTHID_DIR`, missing dependencies, or missing codebook) [service/scripts/score_synthid.py:10-14]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Pixel Watermark Inspection"]
    end

    subgraph "Code Entity Space"
        B["inspect_image.py"] -->|calls| C["image_meta.py:run_synthid_score()"]
        C -->|invokes subprocess| D["score_synthid.py:main()"]
        D -->|calls| E["score_synthid.py:score_file()"]
        E -->|imports dynamically| F["RobustSynthIDExtractor"]
        E -->|loads codebook| G["SpectralCodebookV4"]
    end

    A -.->|corresponds to| B
    F -.->|external upstream ref| H["aloshdenny/reverse-SynthID"]
    G -.->|reads file| I["artifacts/spectral_codebook_v4.npz"]
```
Sources: [service/scripts/score_synthid.py:39-121](), [service/scripts/inspect_image.py:32-35]()

---

## 2. Reverse-SynthID Checkout and Spectral Codebook Artifact

Because the reverse-SynthID repository is licensed under a non-commercial research license, bootstrapping is handled via explicit setup scripts (`setup_synthid.sh` and Windows PowerShell equivalents).

### Bootstrapping via `setup_synthid.sh`
The bootstrap script performs a shallow, sparse Git clone of `https://github.com/aloshdenny/reverse-SynthID.git` locked to a pinned commit SHA (`b11083676fd3ee3ff97ce9d03c0e409e46905902`) [service/scripts/setup_synthid.sh:14-16]() to prevent supply-chain drift. It configures a sparse checkout retrieving only:
* `/src/` (extraction engine)
* `/artifacts/spectral_codebook_v4.npz` (Fourier-domain coefficient table)
* `/requirements.txt` / `/LICENSE` / `/README.md` [service/scripts/setup_synthid.sh:78-83]()

It then initializes a Python virtual environment at `$DIR/.venv`, pins `pip==26.2.1`, and installs either scorer-only dependencies (`requirements-synthid-scorer.txt`) or full upstream requirements via `--full` [service/scripts/setup_synthid.sh:113-127]().

```mermaid
graph TD
    subgraph "Bootstrap Script Space"
        A["setup_synthid.sh"] -->|clones with sparse-checkout| B["aloshdenny/reverse-SynthID"]
        B -->|retrieves| C["spectral_codebook_v4.npz"]
        A -->|creates venv| D["$REVERSE_SYNTHID_DIR/.venv"]
        D -->|installs requirements| E["requirements-synthid-scorer.txt"]
    end
```
Sources: [service/scripts/setup_synthid.sh:1-133]()

---

## 3. HTTP Sidecars: `synthid_score_server.py` and Text Server Components

To support containerized deployments where the core `watermarks-remover` service remains clean of non-commercial code, optional sidecar servers handle extraction requests over HTTP.

### `synthid_score_server.py` Implementation
`synthid_score_server.py` is a lightweight `ThreadingHTTPServer` sidecar that exposes the pixel scorer [service/scripts/synthid_score_server.py:1-16](). 

Endpoints:
* `GET /health`: Returns service status and version info `{"ok": true, "version": ...}` [service/scripts/synthid_score_server.py:10-11]()
* `POST /score`: Accepts a JSON envelope containing a base64-encoded image `{"file": "<base64>"}` [service/scripts/synthid_score_server.py:11]()

```mermaid
graph TD
    subgraph "HTTP Routing Space"
        A["HTTP Client / Core Service"] -->|POST /score JSON base64| B["synthid_score_server.py:Handler.do_POST()"]
        B -->|decodes base64 & writes tempfile| C["tempfile.TemporaryDirectory"]
        C -->|invokes score_file()| D["score_synthid.py:score_file()"]
        D -->|returns JSON payload| B
        B -->|HTTP 200 OK / JSON response| A
    end
```
Sources: [service/scripts/synthid_score_server.py:53-150]()

### Security and Hardening in Sidecars
The sidecar mirrors the core server's hardening standards:
* **Authorization**: Optional bearer token validation via `WATERMARKS_SYNTHID_SCORER_API_KEY` [service/scripts/synthid_score_server.py:45]().
* **Payload Limits**: Enforces `MAX_BODY_BYTES` and `MAX_INPUT_BYTES` to prevent memory exhaustion and buffer bloat [service/scripts/synthid_score_server.py:42-43]().
* **Safe Temporary Files**: Uses isolated temporary directories (`tempfile.TemporaryDirectory`) for inbound binary payloads [service/scripts/synthid_score_server.py:129]().

---

## 4. Containerization: `Dockerfile.synthid`

The `Dockerfile.synthid` file packages the reverse-SynthID scorer into an isolated container image (`watermarks-remover-synthid-scorer`) [service/scripts/Dockerfile.synthid:1-6]().

### Build and Runtime Invariants
* **Base Image Digest Pinned**: Uses `python:3.14-slim@sha256:ce40764625a4ff50df3548277632e7f96c4e77fe75fa848aae9885476e7df5a4` to eliminate tag drift [service/scripts/Dockerfile.synthid:22]().
* **Upstream Commit Pinned**: Accepts `REVERSE_SYNTHID_REF` as a build argument matching the setup script [service/scripts/Dockerfile.synthid:18-19]().
* **Unprivileged User**: Creates and runs under a dedicated unprivileged user (`scorer`, UID `10001`) with a read-only rootfs assumption and tmpfs mounts [service/scripts/Dockerfile.synthid:15-16,55-56]().
* **Entrypoint**: Configures `ENTRYPOINT ["python3", "/app/score_synthid.py"]` [service/scripts/Dockerfile.synthid:64]().

Sources: [service/Dockerfile.synthid:1-64]()

---

# Page: MarkLLM, MarkDiffusion, and CtrlRegen

# MarkLLM, MarkDiffusion, and CtrlRegen

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [requirements-dev.txt](requirements-dev.txt)
- [service/Dockerfile.ctrlregen](service/Dockerfile.ctrlregen)
- [service/scripts/clean_ctrlregen.py](service/scripts/clean_ctrlregen.py)
- [service/scripts/markdiffusion_harness.py](service/scripts/markdiffusion_harness.py)
- [service/scripts/requirements-ctrlregen.txt](service/scripts/requirements-ctrlregen.txt)
- [service/scripts/requirements-markllm.txt](service/scripts/requirements-markllm.txt)
- [service/scripts/requirements-synthid-scorer.txt](service/scripts/requirements-synthid-scorer.txt)
- [service/scripts/setup_ctrlregen.ps1](service/scripts/setup_ctrlregen.ps1)
- [service/scripts/setup_markdiffusion.sh](service/scripts/setup_markdiffusion.sh)
- [service/scripts/setup_markllm.sh](service/scripts/setup_markllm.sh)
- [skills/remove-ai-marks/references/markdiffusion.md](skills/remove-ai-marks/references/markdiffusion.md)
- [tests/test_ctrlregen_clean.py](tests/test_ctrlregen_clean.py)
- [tests/test_markdiffusion_harness.py](tests/test_markdiffusion_harness.py)

</details>



This page details the optional, license-isolated research harnesses and pixel-domain removal engines integrated into the codebase: the **MarkLLM** text-watermark verification harness [service/scripts/setup_markllm.sh:4-13](), the **MarkDiffusion** image-watermark evaluation and `DiffusionPurification` framework [skills/remove-ai-marks/references/markdiffusion.md:4-28](), and the **CtrlRegen** pixel-domain removal backend (`mertizci/noai-watermark`) [service/scripts/requirements-ctrlregen.txt:1-4](). Because these components rely on research repositories with restrictive or non-commercial licensing terms, they are never bundled directly but are bootstrapped via dedicated setup scripts [service/scripts/setup_markllm.sh:4-10](), Python requirements files [service/scripts/requirements-markllm.txt:1-5](), and isolated container definitions [service/Dockerfile.ctrlregen:1-17]().

---

## 1. MarkLLM Text-Watermark Harness

The MarkLLM subsystem integrates the upstream `THU-BPM/MarkLLM` repository to provide detection verification for statistical and token-sampling text watermarks (such as KGW and SynthID-text) [service/scripts/setup_markllm.sh:4-13]().

### Requirements (`requirements-markllm.txt`)
The harness relies on a carefully pinned set of machine learning and utility libraries to ensure reproducibility without pulling full evaluation suites [service/scripts/requirements-markllm.txt:1-5](). 
* `torch==2.14.0.*`: Dynamically resolved against CPU or NVIDIA CUDA platform indexes [service/scripts/requirements-markllm.txt:13-18]().
* `transformers==5.15.0`: Model loading and tokenization infrastructure [service/scripts/requirements-markllm.txt:19]().
* `tokenizers==0.22.2`: C-accelerated tokenization bound by version compatibility limits [service/scripts/requirements-markllm.txt:20-22]().
* `datasets==5.0.1` and `accelerate==1.15.0`: Data pipeline and execution scaling [service/scripts/requirements-markllm.txt:23-24]().

### Bootstrap Logic (`setup_markllm.sh`)
The bootstrap script [service/scripts/setup_markllm.sh:1-133]() executes a sparse clone of `THU-BPM/MarkLLM`, checking out a pinned commit hash (`c45ddc40`) and restricting the sparse checkout to required modules like `/watermark/`, `/config/`, and `/utils/` [service/scripts/setup_markllm.sh:19-84]().

**MarkLLM Bootstrap and Verification Flow**
```mermaid
graph TD
    Start["setup_markllm.sh"] --> CheckRepo["Check $MARKLLM_DIR/.git"]
    CheckRepo -- "Missing" --> SparseClone["git clone --sparse THU-BPM/MarkLLM"]
    SparseClone --> CheckoutRef["Checkout Pinned Commit c45ddc40"]
    CheckRepo -- "Exists" --> CreateVenv["Create Virtual Environment"]
    CheckoutRef --> CreateVenv
    CreateVenv --> InstallTorch["Install PyTorch (Platform Index)"]
    InstallTorch --> InstallReqs["pip install requirements-markllm.txt"]
    InstallReqs --> RunDetector["detect_text_watermark.py detect TEXT --scheme kgw"]
    RunDetector --> End["Verification Result"]
```
**Sources:** [service/scripts/setup_markllm.sh:1-133](), [service/scripts/requirements-markllm.txt:1-35]()

---

## 2. MarkDiffusion Image-Watermark Harness

The MarkDiffusion subsystem (`THU-BPM/MarkDiffusion`) provides generative watermarking evaluations and blind regeneration attacks for latent diffusion images [skills/remove-ai-marks/references/markdiffusion.md:1-28]().

### Capabilities and Architecture
MarkDiffusion covers pattern-based algorithms (Tree-Ring, Ring-ID, ROBIN, WIND, SFW) and key-based algorithms (Gaussian-Shading, GaussMarker, PRC, SEAL) [skills/remove-ai-marks/references/markdiffusion.md:10-16](). It provides two primary tools to the framework:
1. **Same-Scheme Detector**: Utilizes `AutoWatermark.load()` to evaluate specific watermarking configurations [skills/remove-ai-marks/references/markdiffusion.md:21-23]().
2. **`DiffusionPurification`**: Implements a DiffPure-style blind regeneration attack (encode $\rightarrow$ partial noise $\rightarrow$ reverse-denoise) exposed via `clean_image.py` as `--remove-pixel diffusion` [skills/remove-ai-marks/references/markdiffusion.md:24-28]().

### Bootstrap and Execution (`setup_markdiffusion.sh`)
The bootstrap script [service/scripts/setup_markdiffusion.sh:1-137]() establishes a dedicated virtual environment, installs PyTorch with appropriate platform wheel acceleration [service/scripts/setup_markdiffusion.sh:105-121](), and pulls the pinned MarkDiffusion package version (`1.0.2`) [service/scripts/setup_markdiffusion.sh:21-29]() or an editable checkout [service/scripts/setup_markdiffusion.sh:79-94]().

**Sources:** [service/scripts/setup_markdiffusion.sh:1-137](), [skills/remove-ai-marks/references/markdiffusion.md:1-80]()

---

## 3. CtrlRegen Pixel-Domain Removal Backend

CtrlRegen (`mertizci/noai-watermark`) is an optional pixel-domain removal backend that performs controllable ControlNet regeneration to strip watermarks from images [tests/test_ctrlregen_clean.py:1-65](). Because the upstream repository lacks a formal license file, its code is treated as all-rights-reserved and is isolated from the main distribution [service/scripts/setup_ctrlregen.ps1:9-13]().

### Requirements (`requirements-ctrlregen.txt`)
The backend pins specific legacy research versions of machine learning libraries required by the upstream codebase [service/scripts/requirements-ctrlregen.txt:1-32]():
* `diffusers==0.27.2` and `transformers==4.37.2`: Diffusion pipeline execution [service/scripts/requirements-ctrlregen.txt:21-22]().
* `controlnet-aux==0.0.10` and `color-matcher==0.6.0`: ControlNet preprocessing helpers [service/scripts/requirements-ctrlregen.txt:24-25]().
* `huggingface_hub==0.24.0`: Capped at `<=0.25.0` to preserve the `cached_download` symbol imported by `diffusers==0.27.2` [service/scripts/requirements-ctrlregen.txt:27-30]().

### Windows PowerShell Bootstrap (`setup_ctrlregen.ps1`)
On Windows platforms, `setup_ctrlregen.ps1` handles environment bootstrapping, probing CUDA compatibility, and checking out the pinned commit (`b642ae45`) [service/scripts/setup_ctrlregen.ps1:1-39](). Unlike the Linux shell scripts, it dynamically probes PyTorch wheel indices based on the active compute capability and driver version [service/scripts/setup_ctrlregen.ps1:108-146]().

### Containerization (`Dockerfile.ctrlregen`)
For containerized isolation, `Dockerfile.ctrlregen` packages the CtrlRegen remover on top of a `python:3.11-slim` base image [service/Dockerfile.ctrlregen:1-25](). 

**CtrlRegen Container Execution Flow**
```mermaid
graph TD
    subgraph "Docker Container"
        BaseImg["FROM python:3.11-slim"] --> AptInstall["apt-get install git libgl1"]
        AptInstall --> CloneRepo["git clone --sparse noai-watermark"]
        CloneRepo --> CopyFiles["COPY clean_ctrlregen.py /app/"]
        CopyFiles --> PipInstall["pip install requirements-ctrlregen.txt"]
        PipInstall --> AddUser["useradd remover (UID 10001)"]
        AddUser --> Entrypoint["ENTRYPOINT python3 /app/clean_ctrlregen.py"]
    end

    subgraph "Execution Path"
        Entrypoint --> RunAdapter["run_ctrlregen_clean()"]
        RunAdapter --> Engine["CtrlRegenEngine.run()"]
    end
```
**Sources:** [service/Dockerfile.ctrlregen:1-66](), [tests/test_ctrlregen_clean.py:1-194]()

---

## 4. Security, Isolation, and License Caveats

The optional backends documented in this section carry specific operational and governance constraints:

* **Dependency Isolation**: Because research packages like `requirements-ctrlregen.txt` pin older library versions (such as `transformers==4.37.2` and `diffusers==0.27.2`) that contain published advisories, they are strictly quarantined within dedicated virtual environments or container images (`Dockerfile.ctrlregen`) [service/scripts/requirements-ctrlregen.txt:11-20](). They are never merged into core service dependencies or exposed directly to untrusted public network entrypoints [service/scripts/requirements-ctrlregen.txt:17-20]().
* **Unprivileged Runtime Execution**: Containers built via `Dockerfile.ctrlregen` create and execute under an unprivileged user (`remover`, UID 10001), preventing arbitrary file modification rights across host mounts [service/Dockerfile.ctrlregen:54-58]().
* **Licensing Boundaries**: Upstream repositories such as `mertizci/noai-watermark` (all-rights-reserved) and `THU-BPM/MarkLLM` (Apache-2.0) are dynamically fetched at build or setup time and are never redistributed directly within this repository [service/scripts/setup_markllm.sh:4-10](), [service/scripts/setup_ctrlregen.ps1:9-13]().

**Sources:** [service/scripts/requirements-ctrlregen.txt:1-32](), [service/Dockerfile.ctrlregen:1-66](), [service/scripts/setup_markllm.sh:1-133]()

---

# Page: Watermark Stealing Research Module (stealer/)

# Watermark Stealing Research Module (stealer/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stealer/README.md](stealer/README.md)
- [stealer/__init__.py](stealer/__init__.py)
- [stealer/download_prompts.py](stealer/download_prompts.py)
- [stealer/scorer.py](stealer/scorer.py)
- [stealer/steal.py](stealer/steal.py)
- [stealer/tokens.py](stealer/tokens.py)
- [tests/test_stealer.py](tests/test_stealer.py)

</details>



The `stealer/` module implements a black-box watermark-stealing and analysis pipeline targeting statistical token-sampling watermarks (such as SynthID-Text and KGW variants). Rather than recovering secret keys or internal states, the module queries a watermarked model over a large corpus of prompts, measures frequency shifts in next-token distributions relative to a baseline, and derives a reusable statistical estimator table `s*(token | context)`. Downstream components can then consume `s*` to demote "green" tokens (scrubbing) or promote them (spoofing).

Sources: `[stealer/__init__.py:1-21]`, `[stealer/README.md:1-16]`

---

## Corpus Fetch and Resilient Downloader (`download_prompts.py`)

The prompt downloader fetches a large, diverse prompt corpus from Hugging Face datasets-server without requiring heavy third-party dependencies like `datasets` or `pyarrow`. By default, it targets `allenai/c4` under the `realnewslike` configuration.

Key functions and data flows:
- `fetch_rows()`: Issues unauthenticated or bearer-authenticated requests (`HF_TOKEN`) to the Hugging Face `rows` REST API [[stealer/download_prompts.py:29-55]()].
- `fetch_rows_retrying()`: Implements exponential backoff with jitter and respects `Retry-After` HTTP headers when encountering transient HTTP errors or rate limits [[stealer/download_prompts.py:68-109]().
- State Checkpointing: `load_state()` and `save_state()` maintain cursor position and row counts inside a local `.download-state.json` sidecar file within the output directory, ensuring interrupted runs can safely resume without duplicating data [[stealer/download_prompts.py:111-129](), [tests/test_stealer.py:151-190]()].

### Diagram: Downloader Dataflow and State Machine

```mermaid
graph TD
    A["CLIEntryPoint" / "download_prompts.main"] --> B["load_state" / ".download-state.json"]
    B --> C["fetch_rows_retrying" / "HF datasets-server API"]
    C -->|HTTP 429/5xx| D["Exponential Backoff with Retry-After"]
    D --> C
    C -->|Success Page| E["Filter & Append" / "prompts.jsonl"]
    E --> F["save_state" / "Update Cursor Offset"]
```
Sources: `[stealer/download_prompts.py:29-190]`, `[tests/test_stealer.py:127-190]`

---

## Tokenization and N-gram Counting (`tokens.py`)

To analyze the relationship between preceding contexts and generated tokens, `tokens.py` parses texts into lowercase word and punctuation components and aggregates occurrences.

- `default_tokenize()`: Splits raw text using a regular expression pattern `_WORD_RE` capturing words and discrete punctuation symbols [[stealer/tokens.py:9-21]()].
- `count_ngrams()`: Iterates through an iterable of texts, recording sliding context windows of length `context_len` alongside their immediate subsequent tokens. It returns a triple `(context_map, context_totals, unigrams)` where `context_map[ctx][tok]` holds the exact frequency counts [[stealer/tokens.py:23-52](), [tests/test_stealer.py:38-47]()].

### Diagram: Natural Language Space to Code Entity Space — Token Counting

```mermaid
graph TD
    NL1["Raw Text Corpus" / "prompts.jsonl"] --> FN1["tokens.default_tokenize" / "Regex Token Splitter"]
    FN1 --> LS1["Token Sequence" / "list[str]"]
    LS1 --> FN2["tokens.count_ngrams" / "Sliding Context Window"]
    FN2 --> CE1["Context Map Dictionary" / "context_map[ctx][tok]"]
    FN2 --> CE2["Context Totals Counter" / "context_totals[ctx]"]
    FN2 --> CE3["Unigram Counter" / "unigrams[tok]"]
```
Sources: `[stealer/tokens.py:1-52]`, `[tests/test_stealer.py:31-47]`

---

## Scorer Estimation and Application (`scorer.py`)

The scorer component transforms raw n-gram counts into a normalized score table `s*` that isolates watermarked token preferences.

- `_prob()`: Calculates add-alpha smoothed probabilities with a fallback floor to prevent zero-division [[stealer/scorer.py:17-21]()].
- `context_key()`: Converts token tuples into stable JSON strings (`["a", "b"]`) to eliminate collision risks caused by whitespace-embedded tokens [[stealer/scorer.py:23-32](), [tests/test_stealer.py:49-53]()].
- `build_scorer()`: Computes log-ratios between watermarked probabilities and baseline probabilities for each context, retaining the top `topk` scored tokens per context [[stealer/scorer.py:34-93](), [tests/test_stealer.py:55-67]()].
- `score_sequence()`: Aggregates `s*` matches over a candidate text sequence [[stealer/scorer.py:102-124](), [tests/test_stealer.py:81-89]()].
- `apply_delta()`: Adjusts model logits by subtracting `delta * s*` for identified green tokens (scrubbing when `delta > 0`, spoofing when `delta < 0`) [[stealer/scorer.py:127-144](), [tests/test_stealer.py:69-79]()].

### Diagram: Natural Language Space to Code Entity Space — Scorer Derivation & Logit Modulation

```mermaid
graph TD
    CM1["Watermark Counts" / "wm_map"] --> BS["scorer.build_scorer" / "Log-Ratio Estimator"]
    CM2["Baseline Counts" / "base_map"] --> BS
    BS --> SK["Serialized Scorer Table" / "s_star.json"]
    SK --> SS["scorer.load_scorer" / "JSON Parser"]
    SS --> SC["scorer.score_sequence" / "Sequence Evaluator"]
    SK --> AD["scorer.apply_delta" / "Logit Adjustment"]
    AD --> LD["Modified Logits" / "adjusted[tok]"]
```
Sources: `[stealer/scorer.py:1-144]`, `[tests/test_stealer.py:55-89]`

---

## CLI Orchestration Pipeline (`steal.py`)

The `steal.py` command-line interface links corpus querying, scorer building, and text detection into a unified workflow.

- `cmd_query()`: Reads a prompt corpus and queries either a dry-run placeholder generator or an OpenAI-compatible chat completion endpoint with concurrency support via `ThreadPoolExecutor`. It enforces security checks to prevent accidental exfiltration to non-loopback endpoints unless `WATERMARKS_STEAL_ALLOW_REMOTE=1` or `--allow-remote` is explicitly set [[stealer/steal.py:95-139]()].
- `cmd_build()`: Consumes watermarked and baseline reply files to generate the `s*` JSON artifact [[stealer/steal.py:142-165]()].
- `cmd_detect()`: Evaluates candidate text files against an existing `s*` table [[stealer/steal.py:168-177]()].

Sources: `[stealer/steal.py:1-177]`, `[stealer/README.md:27-121]`

---

## Honest-Use Caveats and Limitations

- **Black-Box Estimation**: `s*` is an empirical statistical estimator of the watermark's green-set prior, not an exact recovery of the underlying secret key or vendor model weights.
- **Drift**: The generated scorer is valid specifically for the model family, version, and context-length parameters active during data collection. Vendor updates to sampling or watermarking parameters invalidate existing `s*` artifacts.
- **Scope**: This module is intended for defensive research, robustness auditing, and remediation testing of models and content you own or are explicitly authorized to test.

Sources: `[stealer/__init__.py:1-14]`, `[stealer/README.md:12-15]`, `[stealer/README.md:142-151]`

---

# Page: Auditing, Hooks, and Agent Skills

# Auditing, Hooks, and Agent Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [service/scripts/audit_dir.py](service/scripts/audit_dir.py)
- [service/scripts/audit_lib.py](service/scripts/audit_lib.py)
- [service/scripts/check_staged.py](service/scripts/check_staged.py)
- [skills/remove-ai-marks/SKILL.md](skills/remove-ai-marks/SKILL.md)
- [tests/test_unscanned_file_accounting.py](tests/test_unscanned_file_accounting.py)

</details>



## Purpose and Scope

This page provides a high-level overview of how `watermarks-remover` integrates into developer environments and automated agent workflows. The integration framework spans three core pillars: recursive repository and website audit pipelines, deterministic Git pre-commit hooks and agent write hooks, and cross-platform agent skills with editor integrations. 

Because this is a parent page, deep technical implementation details are delegated to its child pages:
- For repository and website scanning mechanics, see [Audit Pipeline (audit_lib, audit_dir, audit_website)](#6.1).
- For pre-commit gates and post-tool-use hooks, see [Git Hooks and Agent Write Hooks](#6.2).
- For skill manifests, installation targets, and editor setups, see [Agent Skills and Editor Integrations](#6.3).

Sources: [README.md:1-132](), [service/scripts/audit_lib.py:1-43]()

---

## 6.1 Audit Pipeline

The auditing subsystem provides batch inspection capabilities across directory trees and web properties. It normalizes text, images, AV containers, and structured documents into unified audit records [service/scripts/audit_lib.py:38-156](). 

Key components include multi-threaded directory traversal (`audit_dir.py`), unread/unrecognized file accounting [tests/test_unscanned_file_accounting.py:1-114](), and compliance reporting in human-readable, JSON, and OASIS SARIF 2.1.0 formats [service/scripts/audit_dir.py:58-165]().

For details, see [Audit Pipeline (audit_lib, audit_dir, audit_website)](#6.1).

### Diagram: Audit Pipeline Dataflow (Natural Language Space to Code Entity Space)

```mermaid
graph TD
    "DirectoryTree" -->|[service/scripts/audit_dir.py:40]| "walk_files"
    "walk_files" -->|[service/scripts/audit_lib.py:38]| "scan_file"
    "scan_file" -->|"classify"| "format_dispatch.py:classify"
    "scan_file" -->|"text"| "text_unicode.py:inspect_text"
    "scan_file" -->|"image"| "image_meta.py:inspect_image"
    "scan_file" -->|"container"| "container_meta.py:inspect_container"
    "scan_file" -->|"aggregate"| "audit_lib.py:aggregate"
    "aggregate" -->|"summary"| "SARIF/JSON/Human"
```
Sources: [service/scripts/audit_dir.py:40-125](), [service/scripts/audit_lib.py:38-182]()

---

## 6.2 Git Hooks and Agent Write Hooks

To prevent provenance marks from entering version control or persisting after agent executions, the codebase provides deterministic hooks. The pre-commit integration (`check_staged.py`) inspects staged files and fails commits if actionable marks are detected [service/scripts/check_staged.py:27-81](). 

Similarly, agent write hooks intercept post-tool-use writing events (`hook_written_file.py`) to either check or clean files autonomously.

For details, see [Git Hooks and Agent Write Hooks](#6.2).

---

## 6.3 Agent Skills and Editor Integrations

The agent skill ecosystem allows coding assistants (such as Claude Code, Cursor, and Cowork environments) to invoke the watermark removal service via thin HTTP wrappers. The deployment script `install_skill.py` packages and installs these skills into target-specific configuration directories [README.md:32-58]().

For details, see [Agent Skills and Editor Integrations](#6.3).

### Diagram: Agent & Pre-Commit Enforcement Architecture

```mermaid
graph TD
    "AgentOrCommit" -->|"StagedFiles"| "service/scripts/check_staged.py:27"
    "AgentOrCommit" -->|"WrittenFile"| "service/scripts/hook_written_file.py"
    "check_staged.py" -->|"audit_lib.py:scan_file"| "ActionableCheck["is_actionable()"]"
    "hook_written_file.py" -->|"CleanOrCheck"| "service/scripts/clean_file.py"
    "SkillClient" -->|"HTTP POST /inspect|clean"| "service/scripts/server.py"
```
Sources: [service/scripts/check_staged.py:27-54](), [README.md:68-96]()

---

# Page: Audit Pipeline (audit_lib, audit_dir, audit_website)

# Audit Pipeline (audit_lib, audit_dir, audit_website)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [service/scripts/audit_dir.py](service/scripts/audit_dir.py)
- [service/scripts/audit_lib.py](service/scripts/audit_lib.py)
- [service/scripts/audit_website.py](service/scripts/audit_website.py)
- [service/scripts/check_staged.py](service/scripts/check_staged.py)
- [service/scripts/inspect_file.py](service/scripts/inspect_file.py)
- [tests/test_audit.py](tests/test_audit.py)
- [tests/test_audit_sarif_and_concurrency.py](tests/test_audit_sarif_and_concurrency.py)
- [tests/test_unscanned_file_accounting.py](tests/test_unscanned_file_accounting.py)
- [tests/test_website_format_routing.py](tests/test_website_format_routing.py)

</details>



The audit pipeline provides a unified mechanism for scanning directory trees and remote websites for AI provenance metadata, watermarks, and Unicode carriers. It normalizes inspection outputs across text, images, audio/video (AV), and document containers into a common data structure, enabling aggregated reporting, pre-commit gating, and OASIS SARIF 2.1.0 compliance reporting.

Sources: `[service/scripts/audit_lib.py:1-5]`, `[service/scripts/audit_dir.py:2-6]`, `[service/scripts/audit_website.py:2-8]`

---

## 1. Core Audit Library and Normalization (`audit_lib.py`)

The core logic for file inspection and data aggregation resides in `service/scripts/audit_lib.py`. It bridges format-specific sniffers and inspectors into a normalized per-item dictionary representation.

### Key Functions
* `scan_file(path: Path, display_name: str | None, check_stylometry: bool) -> dict[str, Any]`: Inspects a single local file by classifying its format via `classify(path)` (`[service/scripts/format_dispatch.py]()`), routing it to the appropriate inspector (`inspect_text`, `inspect_image`, `inspect_av`, or `inspect_container`), and returning a standardized dictionary containing findings, confidence classifications, and metadata flags [service/scripts/audit_lib.py:38-156]().
* `is_actionable(item: dict[str, Any]) -> bool`: Evaluates whether a normalized audit item contains confirmed or probable provenance findings or C2PA manifests [service/scripts/audit_lib.py:159-164]().
* `aggregate(files: list[dict[str, Any]]) -> dict[str, Any]`: Computes global statistics from a list of scanned items, separating total files considered from files actually read (`read`) versus unrecognized/unscanned files (`unrecognized`) [service/scripts/audit_lib.py:166-182]().

### Confidence Normalization
Text homoglyph findings are assigned confidence levels via `text_hit_confidence(kind)`, where exotic space homoglyphs are treated as `informational` and invisible carriers (such as zero-width spaces) are classified as `probable` [service/scripts/audit_lib.py:22-24](). Container and binary findings rely on `classify_finding_confidence(f)` from `service/scripts/common.py` [service/scripts/audit_lib.py:14-16]().

```mermaid
graph TD
    A["File Path"] --> B["classify(path)"]
    B --> C{{"Format Type"}}
    C -->|"text"| D["inspect_text(text)"]
    C -->|"image"| E["inspect_image(path)"]
    C -->|"av"| F["inspect_av(path)"]
    C -->|"container"| G["inspect_container(path)"]
    C -->|"unknown"| H["Unrecognized Handling"]
    D --> I["scan_file() Normalized Dict"]
    E --> I
    F --> I
    G --> I
    H --> I
    I --> J["is_actionable(item)"]
    I --> K["aggregate(files)"]
```
*Sources: `[service/scripts/audit_lib.py:38-182]`, `[service/scripts/audit_website.py:31-34]`*

---

## 2. Directory Traversal and Concurrency (`audit_dir.py`)

`service/scripts/audit_dir.py` implements recursive directory auditing with configurable concurrency, exclusion filters, and multi-format output rendering (human, JSON, SARIF).

### Traversal and Skip Filtering
The directory tree walker `walk_files(root, skip_dirs)` uses `os.walk` to traverse directories while pruning standard build artifacts, dependency caches, and version control directories defined in `DEFAULT_SKIP_DIRS` (e.g., `.git`, `node_modules`, `.venv`, `target`) [service/scripts/audit_dir.py:21-47]().

### Worker Concurrency
File processing is parallelized using `ThreadPoolExecutor` via `_scan_worker(path, check_stylometry)` [service/scripts/audit_dir.py:49-56, 116-125](). If a file exceeds `MAX_INPUT_BYTES` or raises an exception during scanning, the error is isolated into a `skipped` list rather than crashing the audit run [service/scripts/audit_dir.py:50-55]().

```mermaid
graph TD
    A["Main CLI Argument Parser"] --> B["walk_files(root, skip_dirs)"]
    B --> C["Path List Collection"]
    C --> D{{"Jobs > 1?"}}
    D -->|"Yes"| E["ThreadPoolExecutor.submit(_scan_worker)"]
    D -->|"No"| F["Serial Loop over _scan_worker"]
    E --> G["Aggregate Results & Skipped Files"]
    F --> G
    G --> H["aggregate(files)"]
    H --> I{{"Output Format Selection"}}
    I -->|"human"| J["print_human_report()"]
    I -->|"json"| K["emit_json(report)"]
    I -->|"sarif"| L["format_sarif(report)"]
```
*Sources: `[service/scripts/audit_dir.py:40-125]`, `[service/scripts/audit_dir.py:140-160]`*

---

## 3. Website Auditing and Format Routing (`audit_website.py`)

`service/scripts/audit_website.py` performs aggregate AI-provenance audits over remote URLs harvested from sitemaps, operating entirely within Python standard library constraints.

### Sitemap Parsing and XML Security
Sitemaps (including gzip-compressed `.xml.gz` files) are parsed via `parse_sitemap(data)` [service/scripts/audit_website.py:71-97](). To mitigate XML External Entity (XXE) and billion-laughs internal entity expansion attacks (`GHSA-pjg6-92pm-mmcf`), documents declaring `<!DOCTYPE` or `<!ENTITY` are explicitly rejected before parsing with `ElementTree.fromstring` [service/scripts/audit_website.py:88-91]().

### Format Routing
Downloaded URLs are classified via `guess_kind(url, data, content_type)`, inspecting HTTP `Content-Type` headers, URL file extensions, and magic bytes sequentially [service/scripts/audit_website.py:100-209](). This correctly routes binary formats (such as WebP, AVIF, HEIC, MP4, and EPUB) to their respective media and container inspectors rather than misclassifying them as raw text [service/scripts/audit_website.py:124-154]().

```mermaid
graph TD
    A["Remote URL Download"] --> B["guess_kind(url, data, content_type)"]
    B --> C{{"Header / Suffix / Magic match"}}
    C -->|"image/webp or WEBP magic"| D["inspect_webp()"]
    C -->|"application/pdf or %PDF magic"| E["inspect_pdf()"]
    C -->|"text/html or .html suffix"| F["inspect_container() (HTML)"]
    C -->|"text/plain or .txt suffix"| G["inspect_text()"]
    D --> H["Normalized Audit Item"]
    E --> H
    F --> H
    G --> H
```
*Sources: `[service/scripts/audit_website.py:71-209]`, `[tests/test_website_format_routing.py:35-92]`*

---

## 4. SARIF 2.1.0 and Output Reporting

Both `audit_dir.py` and `audit_website.py` support emitting OASIS SARIF 2.1.0 compliance documents via `format_sarif()` (`[service/scripts/audit_lib.py]()`). 

### SARIF Structure Mapping
* **Driver Name**: `watermarks-remover` [tests/test_audit_sarif_and_concurrency.py:108-109]()
* **Rules**: 
  * `AI-WATERMARK-C2PA` (Mapped to SARIF level `error` for confirmed C2PA/manifest presence) [tests/test_audit_sarif_and_concurrency.py:110-120]()
  * `AI-WATERMARK-METADATA` (Mapped to SARIF level `warning` for AI generator hints) [tests/test_audit_sarif_and_concurrency.py:112]()
  * `AI-WATERMARK-UNICODE-LAYER-A` (Mapped to SARIF level `warning` for Layer A zero-width carriers and homoglyphs) [tests/test_audit_sarif_and_concurrency.py:113-124]()

Sources: `[tests/test_audit_sarif_and_concurrency.py:70-128]`

---

## 5. Exit Codes and Unscanned File Accounting

### Exit Code Definitions
Audit scripts return precise exit codes to communicate execution status to CI pipelines and pre-commit hooks:
* `0`: Clean (no actionable findings and no skipped/failed files) [service/scripts/audit_dir.py:164]().
* `1`: Actionable findings detected (confirmed/probable watermarks or C2PA present) [service/scripts/audit_dir.py:164]().
* `2`: Usage error (invalid path or unsupported arguments) [service/scripts/audit_dir.py:95-97]().
* `3` (`EXIT_PARTIAL`): Partial scan (one or more files could not be read or processed) [service/scripts/audit_dir.py:164](). Partial scan signals take precedence over actionable findings because an incomplete audit represents an unverified coverage gap [tests/test_audit_sarif_and_concurrency.py:38-68]().

### Unscanned File Accounting
Files with unrecognized suffixes (`classify()` returns `"unknown"`) are tracked separately in aggregation summaries (`summary["unrecognized"]`) rather than being silently counted as scanned-and-clean [service/scripts/audit_lib.py:169-173](). This ensures pre-commit tools like `check_staged.py` explicitly report coverage gaps for unhandled file types [service/scripts/check_staged.py:47-61]().

Sources: `[service/scripts/audit_dir.py:162-164]`, `[service/scripts/check_staged.py:27-82]`, `[tests/test_unscanned_file_accounting.py:50-115]`

---

# Page: Git Hooks and Agent Write Hooks

# Git Hooks and Agent Write Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-hooks.yaml](.pre-commit-hooks.yaml)
- [hooks/hooks.json](hooks/hooks.json)
- [hooks/run_hook.js](hooks/run_hook.js)
- [service/scripts/clean_staged.py](service/scripts/clean_staged.py)
- [service/scripts/hook_written_file.py](service/scripts/hook_written_file.py)
- [tests/test_child_console_windows.py](tests/test_child_console_windows.py)
- [tests/test_hook_written_file.py](tests/test_hook_written_file.py)
- [tests/test_plugin_manifest.py](tests/test_plugin_manifest.py)
- [tests/test_precommit_hooks.py](tests/test_precommit_hooks.py)

</details>



## Purpose and Scope

This page covers how `watermarks-remover` integrates deterministically into developer and AI agent workflows through Git pre-commit hooks and Claude Code PostToolUse hooks. It details the pre-commit configuration (`.pre-commit-hooks.yaml`) and wrapper scripts (`check_staged.py`, `clean_staged.py`), the agent write hook engine (`hook_written_file.py`), the cross-platform Node.js launcher (`hooks/hooks.json` and `hooks/run_hook.js`), and Windows child-console suppression (`subprocess_creationflags`).

---

## 1. Pre-Commit Framework Integration

The repository integrates into local Git workflows via `.pre-commit-hooks.yaml`, exposing two hooks that process staged files before a commit is finalized: `watermarks-remover-check` and `watermarks-remover-clean` [.pre-commit-hooks.yaml:1-16]().

```
+-------------------------------------------------------+
|                 Git Staged Files                      |
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
|         .pre-commit-hooks.yaml (pre-commit stage)     |
+-------------------------------------------------------+
       |                                         |
       v (id: watermarks-remover-check)          v (id: watermarks-remover-clean)
+-----------------------------+         +-----------------------------+
| check_staged.py             |         | clean_staged.py             |
| - Scans staged paths        |         | - Invokes clean_file.py     |
| - Exits 1 if marked         |         | - In-place content rewrite  |
| - Exits 0 if clean          |         | - Exits 1 requesting re-stage|
+-----------------------------+         +-----------------------------+
```

### Check Staged (`check_staged.py`)
`check_staged.py` evaluates staged files for Layer A Unicode artifacts, statistical text markers, metadata, or C2PA signatures [tests/test_precommit_hooks.py:60-104](). If any file contains provenance marks, the script exits with `1` and outputs offending file names and detector diagnostics to `stderr`. Clean files pass with exit code `0`, and unrecognized binary formats are skipped safely.

### Clean Staged (`clean_staged.py`)
`clean_staged.py` wraps `clean_file.py --in-place` across a batch of staged file paths [service/scripts/clean_staged.py:1-43](). Following standard pre-commit auto-fixer conventions (such as `black` or `ruff --fix`), it performs the following:
- Computes incremental SHA-256 file digests before and after cleaning to detect real mutations [service/scripts/clean_staged.py:46-56]()].
- Ignores non-modifying informational action lines returned in clean reports (e.g., filler actions like "no PNG metadata chunks removed") [service/scripts/clean_staged.py:58-66]().
- Exits `1` when at least one file is modified, instructing the developer to review the diff and re-stage the cleaned files [service/scripts/clean_staged.py:10-13]().
- Exits `3` (`EXIT_PARTIAL`) if any file encounters a hard processing failure or an unparsable JSON report from `clean_file.py`, outranking the auto-fix exit code to prevent uncleaned files from silently slipping into a commit [service/scripts/clean_staged.py:15-22]().

Sources: [.pre-commit-hooks.yaml:1-16](), [service/scripts/clean_staged.py:1-187](), [tests/test_precommit_hooks.py:1-174]()

---

## 2. Agent Write Hooks (`hook_written_file.py`)

When an AI agent writes or modifies code/documentation using tools like `Write`, `Edit`, `MultiEdit`, `NotebookEdit`, or `Update`, `hook_written_file.py` intercepts the PostToolUse event [service/scripts/hook_written_file.py:1-46](). Unlike agent skills—which merely *ask* a model to clean its text (relying on compliance)—hooks execute deterministically inside the harness regardless of model cooperation [service/scripts/hook_written_file.py:2-9]().

```
+-------------------------------------------------------+
|               Claude Code PostToolUse                 |
|       {"tool_name": "Write", "tool_input": ...}       |
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
|         hook_written_file.py (Stdin Payload)          |
+-------------------------------------------------------+
                           |
            +--------------+--------------+
            |                             |
            v (mode: check)               v (mode: clean)
+-----------------------------+ +-----------------------------+
| run_check()                 | | run_clean()                 |
| - Scans via audit_lib       | | - Cleans via clean_file.py  |
| - Emits systemMessage       | | - Uses sibling temp file    |
| - Exits 2 (SHOW_MODEL)      | | - Swaps on digest change    |
+-----------------------------+ +-----------------------------+
```

### Execution Modes and Configuration
The hook operates in two distinct modes, resolved via CLI flags, plugin configuration options, or environment variables (`WATERMARKS_HOOK_MODE` and `CLAUDE_PLUGIN_OPTION_HOOK_MODE`) [service/scripts/hook_written_file.py:55-81]():
1. **`check` (Default)**: Inspects the written file via `scan_file()` and `is_actionable()` from `audit_lib` [service/scripts/hook_written_file.py:113-118](). If provenance marks or C2PA/AI metadata are detected, it outputs a warning via `systemMessage` and exits with `2` (`EXIT_SHOW_MODEL`), surfacing the warning directly to the model's context window [service/scripts/hook_written_file.py:102-140]().
2. **`clean`**: Automatically strips provenance markers in place [service/scripts/hook_written_file.py:143-170](). To prevent file watcher churn and redundant `mtime` updates, cleaning is executed against a sibling temporary file (`tempfile.mkstemp`) and swapped into place only if the SHA-256 content hash differs [service/scripts/hook_written_file.py:146-170]().

Sources: [service/scripts/hook_written_file.py:1-271](), [tests/test_hook_written_file.py:1-195]()

---

## 3. Cross-Platform Launcher (`hooks.json` & `run_hook.js`)

Claude Code plugins declare PostToolUse bindings in `hooks/hooks.json` [hooks/hooks.json:1-20](). Because Windows environments do not standardly provide `python3.exe`, executing Python scripts directly from JSON manifests creates cross-platform compatibility failures [tests/test_plugin_manifest.py:157-163](). 

To solve this, the hook runner delegates execution to `hooks/run_hook.js`, which executes under Node.js (guaranteed to exist wherever Claude Code runs) [hooks/run_hook.js:1-14]().

```
+-------------------------------------------------------+
|                   hooks/hooks.json                    |
|       PostToolUse -> node run_hook.js                 |
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
|                   hooks/run_hook.js                   |
| - Probes python candidates (py -3, python3, python)   |
| - Validates sys.version_info >= (3, 10)               |
| - Spawns hook_written_file.py with stdio inherited    |
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
|             service/scripts/hook_written_file.py      |
+-------------------------------------------------------+
```

### Interpreter Probing Sequence
`run_hook.js` executes the following initialization steps:
1. **Candidate Selection**: Generates an ordered list of interpreter commands tailored to the host OS (`['py', ['-3']]`, `['python', []]`, `['python3', []]` on Windows; `['python3', []]`, `['python', []]` on POSIX) [hooks/run_hook.js:18-28]().
2. **Version Verification**: Executes an inline Python check (`import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)`), rejecting Python 2 or legacy Python 3 installations [hooks/run_hook.js:30-32]()].
3. **Process Proxying**: Once a valid Python 3.10+ interpreter is verified, it spawns `hook_written_file.py` with `stdio: 'inherit'` and `windowsHide: true`, proxying exit codes and payloads transparently [hooks/run_hook.js:39-61]().

Sources: [hooks/hooks.json:1-20](), [hooks/run_hook.js:1-88](), [tests/test_plugin_manifest.py:1-163]()

---

## 4. Windows Child-Console Suppression

When GUI-hosted or console-less parent processes (such as `pythonw.exe` or services) spawn external tools on Windows (e.g., stripping metadata using `exiftool`, `qpdf`, `ghostscript`, or `c2patool`), Windows automatically allocates a new console window for each child process. This causes visible window blinking and steals keyboard focus in rapid bursts [tests/test_child_console_windows.py:1-13]().

### Implementation via `subprocess_creationflags`
The repository enforces console suppression across all subprocess spawn sites by passing `subprocess_creationflags` [tests/test_child_console_windows.py:60-72]():
- On Windows, `subprocess_creationflags` evaluates to `subprocess.CREATE_NO_WINDOW`.
- On POSIX systems, it evaluates to `0` (which `subprocess` treats as a no-op).

```
+-------------------------------------------------------+
|         Python Subprocess Spawning Code               |
|   subprocess.run(..., creationflags=...)              |
+-------------------------------------------------------+
                           |
        +------------------+------------------+
        | Windows (nt)                        | POSIX
        v                                     v
+-------------------------------+     +-------------------------------+
| subprocess.CREATE_NO_WINDOW   |     | 0 (No-op)                     |
| - Suppresses console window   |     | - Standard POSIX behavior     |
| - Prevents focus stealing     |     |                               |
+-------------------------------+     +-------------------------------+
```

A static AST test suite (`test_child_console_windows.py`) scans all repository `.py` files to guarantee that every invocation of `subprocess.run`, `Popen`, `check_output`, or `call` explicitly includes the `creationflags=subprocess_creationflags` parameter, preventing accidental regressions [tests/test_child_console_windows.py:32-72]().

Sources: [tests/test_child_console_windows.py:1-161](), [service/scripts/clean_staged.py:35-42]()

---

## Sources
- [.pre-commit-hooks.yaml:1-16]()
- [hooks/hooks.json:1-20]()
- [hooks/run_hook.js:1-88]()
- [service/scripts/clean_staged.py:1-187]()
- [service/scripts/hook_written_file.py:1-271]()
- [tests/test_child_console_windows.py:1-161]()
- [tests/test_hook_written_file.py:1-195]()
- [tests/test_plugin_manifest.py:1-163]()
- [tests/test_precommit_hooks.py:1-174]()

---

# Page: Agent Skills and Editor Integrations

# Agent Skills and Editor Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [install-skill.sh](install-skill.sh)
- [install_skill.py](install_skill.py)
- [integrations/cursor/clean-user-facing-text.mdc](integrations/cursor/clean-user-facing-text.mdc)
- [skills/clean-user-facing-text/SKILL.md](skills/clean-user-facing-text/SKILL.md)
- [skills/clean-user-facing-text/references/responsible-use.md](skills/clean-user-facing-text/references/responsible-use.md)
- [skills/clean-user-facing-text/references/watermark-notes.md](skills/clean-user-facing-text/references/watermark-notes.md)
- [skills/clean-user-facing-text/references/writing-in-your-voice.md](skills/clean-user-facing-text/references/writing-in-your-voice.md)
- [skills/clean-user-facing-text/scripts/clean_text.py](skills/clean-user-facing-text/scripts/clean_text.py)
- [skills/clean-user-facing-text/scripts/common.py](skills/clean-user-facing-text/scripts/common.py)
- [skills/clean-user-facing-text/scripts/inspect_text.py](skills/clean-user-facing-text/scripts/inspect_text.py)
- [skills/clean-user-facing-text/scripts/score_stylometry.py](skills/clean-user-facing-text/scripts/score_stylometry.py)
- [tests/test_install_skill.py](tests/test_install_skill.py)
- [tests/test_lightweight_skill.py](tests/test_lightweight_skill.py)
- [tests/test_source_extensions_scanned.py](tests/test_source_extensions_scanned.py)
- [tests/test_space_confidence_parity.py](tests/test_space_confidence_parity.py)

</details>



## Purpose and Scope

This page details how the `watermarks-remover` project extends its provenance removal engines into agentic coding environments and editor workflows. It covers the dual skill structure (`remove-ai-marks` and `clean-user-facing-text`), the deployment engine (`install_skill.py`), Claude Code plugin manifests, marketplace metadata, and Cursor IDE rule integrations (`integrations/cursor/clean-user-facing-text.mdc`). 

---

## 1. Skill Architecture and Bundled Packages

The codebase ships two distinct agent skills designed for different environment constraints:

1. **`remove-ai-marks`**: A thin client skill designed to communicate with a running instance of the project's HTTP service (see Section 4). It delegates heavy container parsing, multi-stage PDF remediation, and statistical rewriting to the service backend.
2. **`clean-user-facing-text`**: A self-contained, zero-LLM skill bundled with pure Python scripts that execute deterministic Layer A Unicode cleaning, zero-dependency stylometric scoring, and rule-based prose polishing entirely locally without network dependencies [`skills/clean-user-facing-text/SKILL.md:80-90`]().

```
+-----------------------------------------------------------------+
|                    Natural Language Space                       |
|         (Agent Prompt / User Requests to Clean Prose)           |
+-----------------------------------------------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
|                      Code Entity Space                          |
|  - skills/clean-user-facing-text/SKILL.md                       |
|  - skills/clean-user-facing-text/scripts/clean_text.py          |
|  - skills/clean-user-facing-text/scripts/inspect_text.py        |
|  - skills/clean-user-facing-text/scripts/common.py              |
+-----------------------------------------------------------------+
```

### Sources
- `skills/clean-user-facing-text/SKILL.md:1-101`
- `tests/test_lightweight_skill.py:1-150`

---

## 2. Deployment Infrastructure: `install_skill.py`

The repository provides a standalone CLI installer, `install_skill.py`, which discovers, validates, and deploys agent skills to supported host environments [`install_skill.py:1-14`]().

### Deployment Targets

| Target Argument | Destination Path | Description |
| :--- | :--- | :--- |
| `claude-code` | `~/.claude/skills/<skill>` | Personal global installation for Claude Code |
| `claude-project` | `<project>/.claude/skills/<skill>` | Repository-local installation |
| `cowork` | `<skill>.zip` (via temporary archive) | Upload bundle for web-based cowork/routine sessions |
| `cursor` | `~/.cursor/skills/<skill>` | Default historical Cursor IDE installation |

### Validation and Frontmatter Parsing

Before installing or packaging, `install_skill.py` executes strict spec validation via `validate_skill()` and `parse_frontmatter()` to guarantee compliance with agent specification standards [`install_skill.py:85-166`]().

```
+-----------------------------------------------------------------+
|                    Natural Language Space                       |
|      (Deployment Request: claude-code, cursor, cowork)          |
+-----------------------------------------------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
|                      Code Entity Space                          |
|  - install_skill.py::available_skills()                         |
|  - install_skill.py::validate_skill()                           |
|  - install_skill.py::parse_frontmatter()                        |
|  - install_skill.py::skill_files()                              |
+-----------------------------------------------------------------+
```

```mermaid
graph TD
    A["UserCommand"] --> B["install_skill.py"]
    B --> C[validate_skill]
    C --> D[parse_frontmatter]
    D --> E{TargetType}
    E -->|claude-code| F["HomeClaudeSkills"]
    E -->|claude-project| G["ProjectClaudeSkills"]
    E -->|cursor| H["CursorSkillsDirectory"]
    E -->|cowork| I["ZipUploadBundle"]

    sub-class-validation["Spec Verification"]
    C -.-> sub-class-validation
```

### Sources
- `install_skill.py:1-185`
- `tests/test_install_skill.py:1-196`

---

## 3. Plugin Manifests and Marketplace Integration

The repository is packaged as an official Claude plugin via `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` [`.claude-plugin/plugin.json:1-32`]().

### Plugin Specification (`plugin.json`)
The plugin manifest defines metadata, versioning (`0.7.0`), search keywords, and user configuration variables such as `hook_mode` [`.claude-plugin/plugin.json:24-31`]():
- **`hook_mode`**: Controls PostToolUse behavior on files written by agents:
  - `'check'`: Reports provenance marks and leaves the file untouched [`.claude-plugin/plugin.json:28`]().
  - `'clean'`: Strips provenance markers in place automatically [`.claude-plugin/plugin.json:28`]().

### Sources
- `.claude-plugin/plugin.json:1-33`
- `.claude-plugin/marketplace.json:1-42`

---

## 4. Editor Integrations and Cursor Rules

The codebase includes editor-specific rules under `integrations/cursor/` (e.g., `integrations/cursor/clean-user-facing-text.mdc`) which instruct IDE assistants to automatically apply Layer A Unicode hygiene and Layer B statistical watermark audits on user-facing prose edits.

---

## 5. Lightweight Engine Implementation & Shared Helpers

The standalone `clean-user-facing-text` skill vendors core detection and cleaning scripts from the service architecture to operate without an active HTTP server [`tests/test_lightweight_skill.py:136-150`]().

### Shared Helpers (`common.py`)
`skills/clean-user-facing-text/scripts/common.py` provides input boundary guards, input size limits, and stream reconfigurations:
- **`MAX_INPUT_BYTES`**: Defaults to 256 MiB (`WATERMARKS_MAX_INPUT_BYTES`) to prevent host memory exhaustion [`skills/clean-user-facing-text/scripts/common.py:18`]().
- **`BINARY_MAGIC`**: Sniffs binary containers (ZIP, PDF, PNG, JPEG, ELF) in the first 8,192 bytes to prevent corrupting non-text files [`skills/clean-user-facing-text/scripts/common.py:65-95`]().
- **`guard_binary()`**: Refuses binary inputs for text-only workflows unless `--force-text` is specified [`skills/clean-user-facing-text/scripts/common.py:138-155`]().

### CLI Wrappers (`clean_text.py` & `inspect_text.py`)
- **`clean_text.py`**: Invokes `text_unicode.clean_text()` to strip invisible codepoints, zero-width spaces, bidi overrides, and space homoglyphs, supporting flags like `--nfkc`, `--aggressive-homoglyphs`, and `--stats` [`skills/clean-user-facing-text/scripts/clean_text.py:23-70`]().
- **`inspect_text.py`**: Runs structural inspections (`inspect_text()`) combined with zero-LLM stylometric scoring (`score_text_stylometry()`), emitting JSON reports or human-readable diagnostics [`skills/clean-user-facing-text/scripts/inspect_text.py:19-73`]().

```
+-----------------------------------------------------------------+
|                    Natural Language Space                       |
|           (CLI Inspection and Sanitization Calls)               |
+-----------------------------------------------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
|                      Code Entity Space                          |
|  - common.py::guard_binary()                                    |
|  - common.py::looks_binary()                                    |
|  - clean_text.py::main()                                        |
|  - inspect_text.py::main()                                      |
+-----------------------------------------------------------------+
```

### Sources
- `skills/clean-user-facing-text/scripts/common.py:1-181`
- `skills/clean-user-facing-text/scripts/clean_text.py:23-95`
- `skills/clean-user-facing-text/scripts/inspect_text.py:19-133`
- `tests/test_lightweight_skill.py:15-55`

---

# Page: Benchmarking and Evaluation

# Benchmarking and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coderabbit.yaml](.coderabbit.yaml)
- [benchmarks/README.md](benchmarks/README.md)
- [benchmarks/benchmark-full.sh](benchmarks/benchmark-full.sh)
- [benchmarks/corpus-large/beekeeping.txt](benchmarks/corpus-large/beekeeping.txt)
- [benchmarks/corpus-large/bicycle-maintenance.txt](benchmarks/corpus-large/bicycle-maintenance.txt)
- [docs/synthid-text-benchmark.md](docs/synthid-text-benchmark.md)
- [service/scripts/bench_synthid_text.py](service/scripts/bench_synthid_text.py)
- [service/scripts/requirements-semantic.txt](service/scripts/requirements-semantic.txt)
- [tests/test_bench_synthid_text.py](tests/test_bench_synthid_text.py)

</details>



The benchmarking and evaluation infrastructure measures the efficacy, cost, and semantic fidelity of Layer B statistical watermark removal [service/scripts/bench_synthid_text.py:2-29] (`rewrite_text.py`). Because statistical token-sampling watermarks (such as SynthID-text and KGW variants) are embedded across the generated document body rather than stored in metadata, their removal requires careful rewriting and rigorous evaluation metrics [docs/synthid-text-benchmark.md:3-16]. The evaluation subsystem uses reproducible, same-config MarkLLM detection to assess clear rates, score suppression, and lexical/semantic divergence [service/scripts/bench_synthid_text.py:20-22].

For details on the benchmark harness, orchestration loops, and metrics, see [bench_synthid_text.py Harness](#7.1). For details on the underlying corpus structure and shell drivers, see [Corpora and Benchmark Scripts](#7.2).

```mermaid
graph TD
    A["Natural Language Prompt"] --> B["MarkLLM Generation & Watermarking"]
    B --> C["Watermarked Artifact Corpus"]
    C --> D["bench_synthid_text.py Orchestrator"]
    D --> E["MarkLLMWorker JSON-lines Worker"]
    D --> F["rewrite_text.py Layer B Tactic Loop"]
    F --> G["SemanticEmbedder & Divergence Evaluation"]
    G --> H["Generated Metrics JSON / CSV / Report"]

    style A fill:#none,stroke:#333,stroke-width:2px
    style B fill:#none,stroke:#333,stroke-width:2px
    style C fill:#none,stroke:#333,stroke-width:2px
    style D fill:#none,stroke:#333,stroke-width:2px
    style E fill:#none,stroke:#333,stroke-width:2px
    style F fill:#none,stroke:#333,stroke-width:2px
    style G fill:#none,stroke:#333,stroke-width:2px
    style H fill:#none,stroke:#333,stroke-width:2px
```
*Figure 1: Benchmark Harness Architecture linking natural language input generation to code execution paths in `bench_synthid_text.py`.*

Sources: `service/scripts/bench_synthid_text.py:1-29`, `docs/synthid-text-benchmark.md:1-18`

---

## 7.1. bench_synthid_text.py Harness

The benchmark harness orchestrated by `bench_synthid_text.py` automates the generation of watermarked corpora, runs removal variants or minimal-rewrite scans, and computes comprehensive quantitative metrics [service/scripts/bench_synthid_text.py:4-18]. It utilizes a persistent JSON-lines worker (`MarkLLMWorker`) to interface with MarkLLM detection routines without incurring high per-call model startup overhead, and optionally evaluates semantic divergence via `sentence-transformers` integration [docs/synthid-text-benchmark.md:21-32].

For deep technical details on variant specifications, strategy parsing, candidate selection loops, no-op guards, and report generation, see [bench_synthid_text.py Harness](#7.1).

Sources: `service/scripts/bench_synthid_text.py:1-107`, `tests/test_bench_synthid_text.py:1-40`, `docs/synthid-text-benchmark.md:1-127`

---

## 7.2. Corpora and Benchmark Scripts

Corpora and evaluation scripts under the `benchmarks/` directory provide standardized, factual prompts that serve as seeds for benchmark generation [benchmarks/README.md:3-6]. These include standard corpora, large supersets (`corpus-large/`), and specialized test sets (`corpus-polish/`) designed to test robust text handling across diverse domains [benchmarks/README.md:13-15]. Shell drivers such as `benchmark-smoke.sh` and `benchmark-full.sh` streamline automated, reproducible runs across multiple seeds and rewrite strategies [benchmarks/benchmark-full.sh:1-29].

```mermaid
graph TD
    A["benchmarks/corpus Directory"] --> B["benchmark-full.sh Script Driver"]
    B --> C["bench_synthid_text.py Execution"]
    C --> D["load_corpus() File Ingestion"]
    D --> E["aggregate() Statistical Metrics"]
    E --> F["out/bench-full/ Reports & CSVs"]

    style A fill:#none,stroke:#333,stroke-width:2px
    style B fill:#none,stroke:#333,stroke-width:2px
    style C fill:#none,stroke:#333,stroke-width:2px
    style D fill:#none,stroke:#333,stroke-width:2px
    style E fill:#none,stroke:#333,stroke-width:2px
    style F fill:#none,stroke:#333,stroke-width:2px
```
*Figure 2: Corpus Selection and Evaluation Pipeline mapping benchmark assets in `benchmarks/` to execution and aggregation functions.*

For details on corpus directory layouts, custom corpus integration, and shell execution drivers, see [Corpora and Benchmark Scripts](#7.2).

Sources: `benchmarks/README.md:1-22`, `benchmarks/benchmark-full.sh:1-29`, `service/scripts/bench_synthid_text.py:60-66`

---

# Page: bench_synthid_text.py Harness

# bench_synthid_text.py Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coderabbit.yaml](.coderabbit.yaml)
- [benchmarks/benchmark-full.sh](benchmarks/benchmark-full.sh)
- [docs/synthid-text-benchmark.md](docs/synthid-text-benchmark.md)
- [service/scripts/bench_synthid_text.py](service/scripts/bench_synthid_text.py)
- [service/scripts/requirements-semantic.txt](service/scripts/requirements-semantic.txt)
- [tests/test_bench_synthid_text.py](tests/test_bench_synthid_text.py)

</details>



## Purpose and Scope

The `service/scripts/bench_synthid_text.py` harness orchestrates reproducible evaluations of Layer B statistical watermark removal (`rewrite_text.py`) against MarkLLM-generated text watermarks (specifically targeting the `synthid` scheme and related token-sampling algorithms). Because Google retired SynthID text watermarking on its public APIs, detection is handled locally via a same-config MarkLLM checkout. 

The harness controls corpus generation, execution of removal variants or minimal-rewrite scans, metric computation (clear rate, removal margin, lexical and semantic divergence, no-op guards), and artifact emission (`results.json`, `results.csv`, and `report.md`).

Sources: `[service/scripts/bench_synthid_text.py:1-79]()`, `[docs/synthid-text-benchmark.md:1-38]()`

---

## Benchmark Orchestration and Worker Architecture

The benchmark runner is encapsulated within the `Benchmark` class inside `bench_synthid_text.py`. Because MarkLLM model loading and inference require heavy deep-learning dependencies (such as PyTorch and Transformers) that can be unstable or slow when initialized repeatedly in the main thread, the harness utilizes a persistent worker model (`MarkLLMWorker`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["CorpusTextFiles"] --> B["WatermarkedCorpus"]
    end
    subgraph "CodeEntitySpace"
        B --> C["bench_synthid_text.py:Benchmark"]
        C --> D["service/scripts/bench_synthid_text.py:MarkLLMWorker"]
        D --> E["service/scripts/detect_text_watermark.py"]
        D --> F["service/scripts/rewrite_text.py"]
        C --> G["service/scripts/bench_synthid_text.py:SemanticEmbedder"]
    end
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
```

Sources: `[service/scripts/bench_synthid_text.py:1-174]()`, `[tests/test_bench_synthid_text.py:1-125]()`

---

## Operating Modes

The harness supports three primary execution modes controlled via command-line arguments:

1. **Variant Mode (`--mode variants`)**: Runs specific named tactics with candidate counts per round (e.g., `--variants "paraphrase:3,backtranslate:3"`). The Layer B loop evaluates multiple candidates per round and selects based on margin-aware policies.
2. **Minimal Rewrite Level Mode (`--mode minimal`)**: Searches for the smallest numeric rewrite level in $(0, 1]$ that successfully clears the watermark, starting from `--rewrite-level-start` up to `--rewrite-level-max`.
3. **Strategy Mode (`--mode strategy`)**: Executes ordered sequences of tactics and intensities (e.g., `--strategies "chunk@0.6+paraphrase@0.3"`).

```mermaid
graph TD
    subgraph "ExecutionModes"
        M1["--mode variants"] --> V1["parse_variants()"]
        M2["--mode minimal"] --> V2["parse_float_grid()"]
        M3["--mode strategy"] --> V3["parse_strategy()"]
    end
    subgraph "CodeHandlers"
        V1 --> H1["Benchmark.run_variants()"]
        V2 --> H2["Benchmark.run_minimal()"]
        V3 --> H3["Benchmark.run_strategies()"]
    end
    style M1 fill:none,stroke:#000,stroke-width:2px
    style M2 fill:none,stroke:#000,stroke-width:2px
    style M3 fill:none,stroke:#000,stroke-width:2px
    style V1 fill:none,stroke:#000,stroke-width:2px
    style V2 fill:none,stroke:#000,stroke-width:2px
    style V3 fill:none,stroke:#000,stroke-width:2px
    style H1 fill:none,stroke:#000,stroke-width:2px
    style H2 fill:none,stroke:#000,stroke-width:2px
    style H3 fill:none,stroke:#000,stroke-width:2px
```

Sources: `[service/scripts/bench_synthid_text.py:80-174]()`, `[docs/synthid-text-benchmark.md:75-127]()`

---

## Metrics and Evaluation Engine

The evaluation engine tracks several quantitative metrics per document and aggregates them across the corpus:

| Metric | Code Representation / Definition | Purpose |
| :--- | :--- | :--- |
| **Clear Rate** | `cleared` boolean (before-positive $\rightarrow$ after-negative) | Measures absolute removal success under same-config MarkLLM detection. |
| **Removal Margin** | `threshold - score` after removal | Enforces robust removal; ensures the score doesn't hover right below the threshold. |
| **Score Suppression** | `score_before - score_after` | Tracks magnitude of detector score drop. |
| **Lexical Divergence** | Bigram Jaccard distance via `_lexical_divergence` | Measures surface-form text modification. |
| **Semantic Divergence** | `1 - cosine_similarity` via `SemanticEmbedder` | Measures meaning drift independently of wording using `sentence-transformers`. |
| **No-Op Guard** | `noop_lex_floor` | Rejects trivial rewrites where lexical divergence falls below the noise floor. |

Sources: `[service/scripts/bench_synthid_text.py:55-58]()`, `[docs/synthid-text-benchmark.md:8-37]()`

---

## Report Outputs and Artifacts

Upon completion, the benchmark writes out standardized artifacts into the specified `--out-dir`:
- `results.json`: Full structured records including per-document candidate statistics, token cost estimates, and timing metrics.
- `results.csv`: Flat tabular representation suitable for data analysis pipelines.
- `report.md`: Markdown summary containing comparative tables for clear rates, divergence, and execution efficiency.

Sources: `[service/scripts/bench_synthid_text.py:13-18]()`, `[docs/synthid-text-benchmark.md:1-6]`

---

# Page: Corpora and Benchmark Scripts

# Corpora and Benchmark Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/README.md](benchmarks/README.md)
- [benchmarks/benchmark-smoke.sh](benchmarks/benchmark-smoke.sh)
- [benchmarks/corpus-large/beekeeping.txt](benchmarks/corpus-large/beekeeping.txt)
- [benchmarks/corpus-large/bicycle-maintenance.txt](benchmarks/corpus-large/bicycle-maintenance.txt)
- [benchmarks/corpus-large/cheese-making.txt](benchmarks/corpus-large/cheese-making.txt)
- [benchmarks/corpus-large/cloud-computing.txt](benchmarks/corpus-large/cloud-computing.txt)
- [benchmarks/corpus-large/coffee-brewing.txt](benchmarks/corpus-large/coffee-brewing.txt)
- [benchmarks/corpus-large/dog-training.txt](benchmarks/corpus-large/dog-training.txt)
- [benchmarks/corpus-polish/01_chmura-obliczeniowa.txt](benchmarks/corpus-polish/01_chmura-obliczeniowa.txt)
- [benchmarks/corpus-polish/02_parzenie-kawy.txt](benchmarks/corpus-polish/02_parzenie-kawy.txt)
- [benchmarks/corpus/cloud-computing.txt](benchmarks/corpus/cloud-computing.txt)
- [benchmarks/corpus/coffee-brewing.txt](benchmarks/corpus/coffee-brewing.txt)
- [benchmarks/corpus/hiking-checklist.txt](benchmarks/corpus/hiking-checklist.txt)
- [benchmarks/corpus/nutrition-myths.txt](benchmarks/corpus/nutrition-myths.txt)

</details>



The `benchmarks/` directory provides the benchmarking corpora, seed texts, and execution driver scripts (`benchmark-smoke.sh` and `benchmark-full.sh`) used to evaluate statistical watermark removal, suppression margins, and semantic/lexical divergence under the SynthID-text benchmark harness (`service/scripts/bench_synthid_text.py`) [benchmarks/README.md:1-21, benchmarks/benchmark-smoke.sh:1-15]().

## Directory Layout and Corpus Structure

The `benchmarks/` folder contains structured seed text corpora across various languages and domain scales. Seeds are deterministic, factual, neutral short texts (50–90 words) designed so that model generation (e.g., via MarkLLM's `facebook/opt-1.3b`) dominates the text artifact where token-sampling watermarks reside [benchmarks/README.md:3-9, 20-21].

| Directory / File | Scope / Purpose |
| :--- | :--- |
| `benchmarks/corpus/` | Base 8-document corpus spanning concise, multi-domain topics (e.g., coffee brewing, nutrition myths, cloud computing, hiking) [benchmarks/README.md:13-14]. |
| `benchmarks/corpus-large/` | 30-document superset (the base corpus plus 22 additional domains such as beekeeping, bicycle maintenance, cheese making, dog training) used for high-powered benchmark runs [benchmarks/README.md:13-14]. |
| `benchmarks/corpus-polish/` | Polish-language domain corpus (`corpus-polish/01_chmura-obliczeniowa.txt`, `corpus-polish/02_parzenie-kawy.txt`, etc.) for evaluating multilingual watermark resilience [benchmarks/corpus-polish/01_chmura-obliczeniowa.txt:1-2, benchmarks/corpus-polish/02_parzenie-kawy.txt:1-2]. |
| `benchmarks/corpus-polish/additional/` | Extended Polish-language seed documents. |
| `benchmarks/corpus-polish/excluded-numeric/` | Special-case numeric-heavy or data-dense Polish seed texts excluded from standard lexical runs to avoid parsing skews. |
| `benchmarks/benchmark-smoke.sh` | Fast integration driver script running a minimal smoke test (2 docs, 1 seed, 128 tokens) [benchmarks/benchmark-smoke.sh:1-15]. |
| `benchmarks/benchmark-full.sh` | Comprehensive evaluation driver script executing full corpora suites across multiple removal strategies and intensity configurations. |

Sources: `benchmarks/README.md:1-21`, `benchmarks/corpus-polish/01_chmura-obliczeniowa.txt:1-2`, `benchmarks/corpus-polish/02_parzenie-kawia.txt` (referenced), `benchmarks/benchmark-smoke.sh:1-15`

---

## Benchmark Driver Scripts

The driver scripts configure environment variables (`MARKLLM_DIR`, `HF_HOME`), load `.env` overrides, and invoke `service/scripts/bench_synthid_text.py` with specific flags [benchmarks/benchmark-smoke.sh:1-15].

```mermaid
graph TD
    A["Environment Setup (.env)"] --> B["benchmark-smoke.sh / benchmark-full.sh"]
    B --> C["bench_synthid_text.py"]
    C --> D["MarkLLMWorker (facebook/opt-1.3b)"]
    C --> E["Corpus Selection (corpus/, corpus-large/, corpus-polish/)"]
    C --> F["Strategy Variants (paraphrase, etc.)"]
    C --> G["Output Directory (out/bench-smoke/ or out/bench-full/)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Benchmark driver execution flow mapping corpus inputs through the test harness to evaluation outputs.*

Sources: `benchmarks/benchmark-smoke.sh:1-15`, `benchmarks/README.md:1-21`

---

## Corpus Selection and Reproducible Runs

To ensure reproducible runs, corpora selection adheres to specific conventions:
- **Seed Independence**: Seeds serve as deterministic generation prompts only; the watermark is injected during the model generation step (e.g., 300 new tokens by default) [benchmarks/README.md:20-21].
- **Sanity-Gate Accounting**: The benchmark reports sanity-gate exclusions (e.g., watermarked samples not initially detected) and duplicate generations across seeds so that the effective sample size is never hidden [benchmarks/README.md:16-18].
- **Custom Corpora**: Custom directories can be substituted at runtime using the `--corpus /path/to/dir` parameter [benchmarks/README.md:11].

Sources: `benchmarks/README.md:1-21`

---

# Page: Testing, CI, and Governance

# Testing, CI, and Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [pytest.ini](pytest.ini)
- [requirements-dev.txt](requirements-dev.txt)
- [service/scripts/setup_ctrlregen.ps1](service/scripts/setup_ctrlregen.ps1)
- [tests/fixtures/sample_ai.html](tests/fixtures/sample_ai.html)
- [tests/fixtures/sample_ai.md](tests/fixtures/sample_ai.md)
- [tests/fixtures/sample_meta.svg](tests/fixtures/sample_meta.svg)

</details>



The `watermarks-remover` repository maintains a rigorous quality infrastructure encompassing an extensive `pytest` test suite, cross-platform GitHub Actions continuous integration, automated static analysis, and strict repository governance policies. This framework guarantees that watermark removal operations across text, image, audio, video, container, and PDF formats remain robust, secure, and regression-free.

The testing infrastructure bridges user requirements (Natural Language Space) to execution components and validation mechanisms (Code Entity Space).

**CI & Quality Infrastructure Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        PR["Pull Request / Push Workflow"]
    end

    subgraph "Code Entity Space"
        CI[".github/workflows/ci.yml"] --> TEST["python -m pytest -q"]
        CI --> LINT["python -m ruff check service tests"]
        CI --> SPEC["python -c server.openapi_spec()"]
        CI --> AUDIT["python -m pip_audit"]
        DEV["requirements-dev.txt"] --> TEST
        INI["pytest.ini"] --> TEST
    end

    PR --> CI
```
*Sources: [.github/workflows/ci.yml:1-103](), [requirements-dev.txt:1-6](), [pytest.ini:1-4]()*

---

## 8.1. Test Suite and Fixtures

The test suite is organized into over 80 test modules covering distinct functional areas including text cleaning, image/AV metadata parsing, container traversal, PDF remediation, HTTP server endpoints, detection heuristics, git hooks, and agent skills. Test execution is governed by `pytest.ini` which sets test discovery paths and default CLI options [[pytest.ini:1-4]().

Test fixtures located under `tests/fixtures/` supply standardized assets such as watermarked text samples [tests/fixtures/sample_ai.md](), AI-generated HTML/SVG markup [tests/fixtures/sample_ai.html](), [tests/fixtures/sample_meta.svg](), and structural metadata samples. For comprehensive details on module organization, fixture payloads, and roundtrip assertions, see [Test Suite and Fixtures](#8.1).

**Component Coverage Map**
```mermaid
graph LR
    subgraph "Test Configuration"
        TP["pytest.ini"]
    end

    subgraph "Test Fixtures"
        TF1["tests/fixtures/sample_ai.md"]
        TF2["tests/fixtures/sample_ai.html"]
        TF3["tests/fixtures/sample_meta.svg"]
    end

    subgraph "Execution Target"
        SUT["pytest test suite"]
    end

    TP --> SUT
    TF1 --> SUT
    TF2 --> SUT
    TF3 --> SUT
```
*Sources: [pytest.ini:1-4](), [tests/fixtures/sample_ai.md:1-8](), [tests/fixtures/sample_ai.html:1-12](), [tests/fixtures/sample_meta.svg:1-5]()*

*Sources: [pytest.ini:1-4](), [tests/fixtures/sample_ai.md:1-8](), [tests/fixtures/sample_ai.html:1-12](), [tests/fixtures/sample_meta.svg:1-5]()*

---

## 8.2. Security Hardening and Robustness Tests

Security-focused test suites enforce strict execution boundaries and defensive coding invariants across all parser layers. Key invariants verified include ReDoS-safe linear-time scanning, strict zip-bomb budgets, decompression caps, safe handling of truncated or malformed inputs, stdout purity guarantees, backup preservation, and binary execution guards.

These tests ensure that processing untrusted files or adversarial inputs cannot trigger denial-of-service conditions, memory exhaustion, or unexpected side effects. For a complete analysis of security invariants and test implementations, see [Security Hardening and Robustness Tests](#8.2).

*Sources: [.github/workflows/ci.yml:34-43](), [.github/workflows/codeql.yml:1-28]()*

---

## 8.3. CI Workflows and Repository Governance

Continuous integration is orchestrated via GitHub Actions workflows defined in `.github/workflows/ci.yml` and `.github/workflows/codeql.yml`. The primary CI pipeline executes a matrix across `ubuntu-latest`, `windows-latest`, and `macos-latest` running Python 3.12 [[.github/workflows/ci.yml:13-16](). 

The CI checks include:
*   **Test Execution**: Running `python -m pytest -q` across all platforms [[.github/workflows/ci.yml:26-27]().
*   **Static Analysis & Formatting**: Validating code style and lint rules using `ruff check` and `ruff format --check` via `requirements-dev.txt` dependencies [[requirements-dev.txt:6](), [.github/workflows/ci.yml:74-78]().
*   **OpenAPI Validation**: Ensuring the HTTP server's OpenAPI specification remains valid [[.github/workflows/ci.yml:29-32]().
*   **Security Auditing**: Scanning dependencies for known vulnerabilities using `pip-audit` [[requirements-dev.txt:4](), [.github/workflows/ci.yml:57-62]()].
*   **Static Code Analysis**: Scheduled and push-based analysis via CodeQL [[.github/workflows/codeql.yml:1-28]().

Repository governance is maintained through pinned development dependencies, automated dependency updates via Dependabot, issue and PR templates, and explicit codes of conduct and security reporting guidelines. For deep dives into CI workflows, matrix configurations, dependency dry-runs, and governance documents, see [CI Workflows and Repository Governance](#8.3).

*Sources: [.github/workflows/ci.yml:1-103](), [.github/workflows/codeql.yml:1-28](), [requirements-dev.txt:1-6]() *

---

# Page: Test Suite and Fixtures

# Test Suite and Fixtures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [config/clean_strategy.json](config/clean_strategy.json)
- [pytest.ini](pytest.ini)
- [tests/conftest.py](tests/conftest.py)
- [tests/fixtures/sample_ai.html](tests/fixtures/sample_ai.html)
- [tests/fixtures/sample_ai.md](tests/fixtures/sample_ai.md)
- [tests/fixtures/sample_meta.svg](tests/fixtures/sample_meta.svg)
- [tests/fixtures/sample_watermarked.txt](tests/fixtures/sample_watermarked.txt)
- [tests/test_clean_strategy.py](tests/test_clean_strategy.py)
- [tests/test_inspect_file.py](tests/test_inspect_file.py)
- [tests/test_makefile_targets.py](tests/test_makefile_targets.py)

</details>



The test suite validates the integrity of watermark detection and removal across text, images, audio/video, container formats, HTTP servers, detectors, git hooks, and agent skills. It utilizes `pytest` alongside custom fixtures and mocking layers to ensure cross-platform reliability without requiring live proprietary model endpoints or external binaries for standard test runs.

---

## 1. Test Infrastructure Configuration (`pytest.ini` and `conftest.py`)

The test suite execution is governed by `pytest.ini`, which sets the target directory to `tests`, matches files starting with `test_*.py`, and defaults to quiet output formatting [pytest.ini:1-4]().

The shared session configuration in `tests/conftest.py` manages environment quirks, notably handling Layer B text rewriting dependencies [tests/conftest.py:1-9](). Because Layer B text cleaning normally requires an active LLM backend (`WATERMARKS_REWRITE_*`) or `transformers` for the `mlm` tactic, non-strategy tests would otherwise fail when executing text-based validation [tests/conftest.py:3-9](). To solve this, `conftest.py` implements an `autouse` fixture (`_noop_layer_b_for_non_strategy_tests`) that injects a default strategy and mocks `server._apply_layer_b` as a pass-through for all test modules except `test_clean_strategy.py` [tests/conftest.py:25-43]().

### Conftest Layer B Interception Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        TestRun["Pytest Test Execution"] --> CheckNode{"Is test_clean_strategy.py?"}
    end

    subgraph "Code Entity Space"
        CheckNode -- "Yes" --> RealLayerB["Run Real server._apply_layer_b()"]
        CheckNode -- "No" --> MockLayerB["Inject _DEFAULT_STRATEGY mlm@0.3"]
        MockLayerB --> PassThrough["Monkeypatch server._apply_layer_b to Pass-Through"]
    end

    RealLayerB --> TestResult["Test Completes"]
    PassThrough --> TestResult
```

**Sources:**
- [pytest.ini:1-4]()
- [tests/conftest.py:1-43]()

---

## 2. Organization of Test Modules by Area

The test repository contains over 80 test modules organized by functional subsystem:

| Functional Area | Primary Test Modules | Scope & Key Validations |
|:---|:---|:---|
| **Text** | `test_clean_text.py`, `test_text_unicode.py` | Zero-width characters (`\u200b`), soft hyphens, space homoglyphs, bidirectional overrides, tag characters, and NFKC normalization. |
| **Image** | `test_clean_image.py`, `test_image_meta.py` | PNG chunk stripping (`tEXt`/`iTXt`), JPEG APP11/JUMBF segments, and EXIF/XMP removal. |
| **Audio/Video** | `test_clean_av.py`, `test_av_meta.py` | ID3v2 tag parsing, RIFF/FLAC metadata blocks, and ISOBMFF atom inspection. |
| **Container** | `test_container_meta.py` | SVG metadata, HTML/Markdown frontmatter, and archive relationship pruning. |
| **PDF** | `test_pdf_clean.py`, `test_qpdf.py` | Structural rewrites against incremental update leaks and Ghostscript deep-image passes. |
| **HTTP Server** | `test_server.py`, `test_api_endpoints.py` | Stdin/stdout purity, `/inspect`, `/detect`, `/clean`, and `/watermark` endpoints, batch isolation. |
| **Detectors** | `test_text_detectors.py`, `test_synthid_score.py` | MarkLLM, keyed-Gumbel detection scoring, and SynthID confidence parser adapters. |
| **Hooks** | `test_git_hooks.py`, `test_agent_hooks.py` | Staged file pre-commit checking and PostToolUse agent file scanning. |
| **Skills** | `test_skills.py` | Agent integration script wrappers and manifest validation. |

**Sources:**
- [tests/conftest.py:1-20]()
- [tests/test_inspect_file.py:1-36]()
- [tests/test_clean_strategy.py:1-199]()

---

## 3. Test Fixtures in `tests/fixtures/`

The `tests/fixtures/` directory supplies deterministic input samples for ingestion, parsing, and cleaning tests across various file types:

- **Watermarked Text (`sample_watermarked.txt`)**: Contains injected zero-width spaces, soft hyphens, and exotic spacing characters to verify Layer A extraction [tests/fixtures/sample_watermarked.txt:1]().
- **AI Markdown (`sample_ai.md`)**: Includes YAML frontmatter with generator keys (`generator: Claude`, `ai_generated: true`) and inline zero-width marks [tests/fixtures/sample_ai.md:1-8]().
- **AI HTML (`sample_ai.html`)**: Features generator meta tags, structured `application/ld+json` blocks declaring `trainedAlgorithmicMedia`, and custom `data-ai-model` attributes [tests/fixtures/sample_ai.html:1-12]().
- **SVG Metadata (`sample_meta.svg`)**: Contains `<metadata>` blocks with C2PA content credentials strings [tests/fixtures/sample_meta.svg:1-5]().
- **Other Binary/Document Fixtures**: Includes generated XLSX/PPTX spreadsheets and presentations, AVIF/HEIC container samples containing C2PA JUMBF boxes, and stylometry reference samples.

**Sources:**
- [tests/fixtures/sample_watermarked.txt:1]()
- [tests/fixtures/sample_ai.md:1-8]()
- [tests/fixtures/sample_ai.html:1-12]()
- [tests/fixtures/sample_meta.svg:1-5]()

---

## 4. Strategy, CLI, and Meta-Testing Modules

Complex logic modules are validated by specialized unit tests:

### Strategy Parsing and Validation (`test_clean_strategy.py`)
This module tests Layer B strategy string parsing, tactic validation, intensity bounds, and default configuration loading. It ensures that invalid tactics or out-of-range intensities (e.g., `nope@0.2` or `paraphrase@1.5`) raise `ValueError` [tests/test_clean_strategy.py:30-47](). It also verifies that the default configuration loaded from `config/clean_strategy.json` does not include destructive heuristics like `humanize`, which degrades human-likeness metrics [tests/test_clean_strategy.py:56-65]().

### CLI and Build Integrity (`test_inspect_file.py`, `test_makefile_targets.py`)
- `test_inspect_file.py` guarantees that CLI inspection commands explicitly print target file paths in both human-readable and JSON reporting modes [tests/test_inspect_file.py:25-36]().
- `test_makefile_targets.py` validates all `.PHONY` targets in the root `Makefile` via `make --dry-run` and `sh -n` to ensure recipes expand correctly and contain valid shell syntax without swallowed declarations [tests/test_makefile_targets.py:35-106]().

### Strategy and Makefile Verification Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        MakeTarget["Makefile Targets"] --> DryRun["make --dry-run"]
        StrategyInput["Strategy Strings"] --> ParseStrat["parse_strategy()"]
    end

    subgraph "Code Entity Space"
        DryRun --> TestValidShell["test_phony_target_recipe_is_valid_shell()"]
        TestValidShell --> ShCheck["sh -n Validation"]
        
        ParseStrat --> ValidateTactic["Verify Tactic & Intensity Bounds"]
        ValidateTactic --> LoadDefault["_load_default_strategy()"]
    end

    ShCheck --> BuildPass["CI Build Success"]
    LoadDefault --> StrategyPass["Strategy Config Valid"]
```

**Sources:**
- [tests/test_clean_strategy.py:22-65]()
- [tests/test_inspect_file.py:25-36]()
- [tests/test_makefile_targets.py:35-106]()
- [config/clean_strategy.json:1-3]()

---

# Page: Security Hardening and Robustness Tests

# Security Hardening and Robustness Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [service/scripts/clean_text.py](service/scripts/clean_text.py)
- [tests/test_backup_preserved.py](tests/test_backup_preserved.py)
- [tests/test_binary_guard.py](tests/test_binary_guard.py)
- [tests/test_isobmff_truncated_bytescan.py](tests/test_isobmff_truncated_bytescan.py)
- [tests/test_svg_security_hardening.py](tests/test_svg_security_hardening.py)
- [tests/test_zip_partial_evidence.py](tests/test_zip_partial_evidence.py)

</details>



This leaf page details the security-focused testing infrastructure and the core safety invariants enforced across `watermarks-remover`. The system encounters untrusted user-supplied content—ranging from weaponized SVG files and zip bombs to malformed binary containers and hidden Unicode streams. The test suite verifies that input processing remains resilient, bounded, and side-effect-free against malicious or corrupted payloads.

---

## 1. ReDoS-Safe Scanning and SVG/XML DTD Hardening

To protect against XML External Entity (XXE) injection, XML entity expansion attacks (billion laughs / ReDoS), and malformed document structures, SVG cleaning logic implements strict token-based parsing. Rather than relying on vulnerable regex patterns or unconstrained parsers, `container_meta.py` and its test suite enforce safe handling of DTD definitions, multi-line identifiers, and comments containing close tokens (`]>`).

The security test suite validates that SVG sanitization aggressively strips `<!DOCTYPE>` and `<!ENTITY` declarations while preserving safe CDATA blocks, comments, and quoted attributes.

### Diagram: SVG Parsing and DTD Sanitization Flow

```mermaid
graph TD
    InputSVG["Raw SVG Input Bytes"] --> CheckDTD["Scan for <!DOCTYPE> & <!ENTITY>"]
    CheckDTD --> FilterContext{"Inside CDATA / Comment / Attr?"}
    FilterContext -- "Yes" --> Preserve["Preserve Declarative-Like Text"]
    FilterContext -- "No" --> Strip["Strip Malicious DTD/Entity Subsets"]
    Preserve --> CleanAttrs["Remove Generator & Inkscape Attributes"]
    Strip --> CleanAttrs
    CleanAttrs --> Output["Sanitized SVG Bytes"]

    classDef default stroke:#000,fill:#fff;
```
**Sources:** `tests/test_svg_security_hardening.py:1-153`

---

## 2. Zip-Bomb Budgets and Decompression Caps

Container formats such as DOCX, ODT, and EPUB are ZIP archives containing hierarchical XML and media parts. Malicious archives can compress massive payloads into tiny files (zip bombs) or trigger infinite recursion during traversal. 

The container inspection and cleaning modules enforce explicit decompression budgets and memory caps. When iterating through archive members via `container_meta.py`, the system tracks uncompressed byte lengths, rejects members exceeding safety thresholds, and safely intercepts parser exceptions.

### Sources:
- `tests/test_zip_partial_evidence.py:1-112`

---

## 3. Truncated and Malformed Input Handling

Real-world files are frequently truncated, corrupted during transmission, or malformed. The testing infrastructure guarantees that parser failures do not result in silent data loss or false negatives (reporting an item as "clean" simply because it crashed).

### Truncated ISOBMFF Containers
For media containers like AVIF, HEIC, and MP4 (`image_meta.py`), boxes whose declared sizes exceed the remaining file length traditionally caused early returns. The robustness tests verify that truncated files still fall back to whole-file byte scanning for C2PA markers.

```mermaid
sequenceDiagram
    participant Test as test_truncated_avif_bytescan
    participant Parser as image_meta.inspect_isobmff()
    participant Fallback as Byte-Scan Fallback

    Test->>Parser: Pass Truncated AVIF Bytes
    Parser->>Parser: Read Box Size (Overruns File)
    alt Box Parse Fails
        Parser->>Fallback: Trigger b"c2pa" Byte-Scan Search
        Fallback-->>Parser: Return findings + parse error note
    end
    Parser-->>Test: has_c2pa=True, findings=[parse_err, byte_scan_hit]
```
**Sources:** `tests/test_isobmff_truncated_bytescan.py:1-60`

### Partial ZIP Reads and Evidence Preservation
When parsing compound documents (DOCX, ODT, EPUB), an unreadable or corrupt member (e.g., due to a CRC mismatch or invalid compression) must not wipe out markers detected in earlier files. The test suite asserts that evidence collection accumulates across members and attaches a partial-read warning rather than failing closed into a false "clean" state.

**Sources:** `tests/test_zip_partial_evidence.py:1-112`

---

## 4. Binary Guards and Refusal Invariants

Text-oriented scripts (`inspect_text.py`, `clean_text.py`) process plain text streams. Running text cleaning algorithms directly on binary files (such as compiled binaries, SQLite databases, or compressed archives) would corrupt data.

The binary input guard (`common.looks_binary` and `common.guard_binary`) inspects initial magic bytes and null-byte distributions. If a binary stream is presented to a text tool without an explicit override (`--force-text`), the script immediately aborts with exit code `2` before touching disk or creating sidecars.

### Diagram: Binary Guard and Refusal Pipeline

```mermaid
graph TD
    CLIArgs["CLI Input Path / Stdin"] --> ReadBytes["Read Header Bytes"]
    ReadBytes --> Sniff{"common.looks_binary()"}
    Sniff -- "Matches Magic / NUL" --> CheckOverride{"--force-text Provided?"}
    CheckOverride -- "No" --> Abort["Exit 2: Refuse Binary Input"]
    CheckOverride -- "Yes" --> ProceedText["Proceed with Text Clean"]
    Sniff -- "Clean Text" --> ProceedText

    classDef default stroke:#000,fill:#fff;
```
**Sources:** `tests/test_binary_guard.py:1-201`, `service/scripts/clean_text.py:1-98`

---

## 5. Backup Preservation Invariants

When executing in-place modifications (`--in-place`), utilities must generate a `.bak` backup of the pristine original file. A known failure mode in automated pre-commit hooks involved running the cleaner, failing commit verification due to formatting, re-staging, and running the cleaner a second time—which previously overwrote the backup with the *already-cleaned* output, destroying the pristine original.

`common.backup_path()` implements backup preservation checks: if a `.bak` file already exists, it is preserved rather than overwritten.

```mermaid
sequenceDiagram
    participant CLI as clean_text.py / --in-place
    participant Backup as common.backup_path()
    participant File as Target File (.bak)

    CLI->>Backup: Request backup for file
    alt .bak does not exist
        Backup->>File: Copy original to .bak
        Backup-->>CLI: created=True
    else .bak already exists
        Backup->>Backup: Retain existing pristine .bak
        Backup-->>CLI: created=False
    end
```
**Sources:** `tests/test_backup_preserved.py:1-57`, `service/scripts/clean_text.py:1-98`

---

## 6. Stdout Purity and Logging Separation

To enable reliable pipeline composition (e.g., piping cleaned text or JSON reports through shell commands), output channels are strictly partitioned:
* Data streams (cleaned text, file payloads) are written exclusively to `stdout` or designated output files.
* Diagnostics, execution stats, and error notices are directed exclusively to `stderr` (`common.eprint()`).

The test suite ensures no conversational logging or progress noise contaminates `stdout`.

**Sources:** `service/scripts/clean_text.py:1-98`

---

# Page: CI Workflows and Repository Governance

# CI Workflows and Repository Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/release_suggestion.md](.github/ISSUE_TEMPLATE/release_suggestion.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/release-images.yml](.github/workflows/release-images.yml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [compose-check.sh](compose-check.sh)
- [requirements-dev.txt](requirements-dev.txt)
- [service/scripts/setup_ctrlregen.ps1](service/scripts/setup_ctrlregen.ps1)

</details>



This page details the automated quality assurance, Continuous Integration (CI) pipelines, security analysis, and governance structures of the `watermarks-remover` repository. The project enforces rigorous cross-platform testing, static analysis, dependency auditing, and strict access controls to maintain codebase integrity and script reliability.

---

## Continuous Integration Pipeline (`ci.yml`)

The project uses GitHub Actions to validate every change submitted to the codebase [CONTRIBUTING.md:16-18](). The primary workflow is defined in `.github/workflows/ci.yml` and is split into specialized jobs covering cross-platform execution, linting, formatting, and optional dependency resolution [.github/workflows/ci.yml:1-103]().

### 1. Test Matrix and Platform Validation (`test` Job)
The `test` job executes across a matrix of operating systems using Python 3.12 [.github/workflows/ci.yml:12-22]():
* **Runners**: `ubuntu-latest`, `windows-latest`, and `macos-latest` [.github/workflows/ci.yml:15-16]().
* **Test Suite**: Installs developer dependencies from `requirements-dev.txt` and runs `python -m pytest -q` [.github/workflows/ci.yml:23-27]().
* **OpenAPI Validation**: On `ubuntu-latest`, the job imports `server.py` and validates the OpenAPI schema using `openapi-spec-validator` [.github/workflows/ci.yml:29-33]().
* **Windows-Specific Smoke & PowerShell Tests**: On `windows-latest`, the job executes end-to-end smoke tests against text and container cleaning scripts, and validates PowerShell script syntax (`setup_ctrlregen.ps1`, `setup_synthid.ps1`) using the .NET PowerShell parser [.github/workflows/ci.yml:34-56]().
* **Dependency Auditing**: On `ubuntu-latest`, `pip-audit` scans dev requirements and optional SynthID scorer requirements for known vulnerabilities [.github/workflows/ci.yml:57-62]().

### 2. Linting and Formatting (`lint` Job)
Running on `ubuntu-latest`, the `lint` job enforces code style and syntax rules using `ruff` [.github/workflows/ci.yml:63-79]():
* **Lint Check**: `python -m ruff check service tests` [.github/workflows/ci.yml:74-75]()
* **Format Check**: `python -m ruff format --check service tests` [.github/workflows/ci.yml:77-78]()

### 3. Optional Dependencies Dry Runs (`deps` Job)
Optional research backends (CtrlRegen, MarkLLM, MarkDiffusion) maintain isolated requirement files [.github/workflows/ci.yml:80-87](). Because CI does not build these heavy containers by default, the `deps` job executes `pip install --dry-run` to verify full dependency graph resolution across `requirements-ctrlregen.txt`, `requirements-markllm.txt`, `requirements-semantic.txt`, and `requirements-markdiffusion.txt` without downloading packages [.github/workflows/ci.yml:87-103]().

**CI Pipeline Architecture**
```mermaid
graph TD
    subgraph "GitHub_Actions[GitHub Actions CI]"
        Trigger["git push / pull_request"] --> TestJob["job: test (Ubuntu/Windows/macOS)"]
        Trigger --> LintJob["job: lint (Ruff)"]
        Trigger --> DepsJob["job: deps (Dry-Run Resolution)"]
        
        TestJob --> Pytest["python -m pytest -q"]
        TestJob --> OpenAPI["openapi-spec-validator"]
        TestJob --> WinSmoke["Windows Smoke & PowerShell Parse"]
        TestJob --> PipAudit["pip-audit"]
        
        LintJob --> RuffCheck["ruff check service tests"]
        LintJob --> RuffFmt["ruff format --check service tests"]
        
        DepsJob --> DryRunCtrl["pip install --dry-run requirements-ctrlregen.txt"]
        DepsJob --> DryRunLLM["pip install --dry-run requirements-markllm.txt"]
    end
```
**Sources:** `.github/workflows/ci.yml:1-104()`, `requirements-dev.txt:1-6()`

---

## Security Scanning and Image Publishing

In addition to standard CI checks, the repository runs automated security analysis and container publishing workflows.

### CodeQL Analysis (`codeql.yml`)
The project utilizes GitHub's CodeQL analysis engine for Python [.github/workflows/codeql.yml:1-22](). It is triggered on pushes to `main`, pull requests, and on a weekly cron schedule (`23 3 * * 1`) [.github/workflows/codeql.yml:3-9](). Results are uploaded directly to GitHub Security Events (`security-events: write`) [.github/workflows/codeql.yml:10-14]().

### Release Images (`release-images.yml`)
When a new version tag (`v*`) is pushed or via workflow dispatch, the `release-images.yml` pipeline builds and publishes container images to GitHub Container Registry (`ghcr.io`) [.github/workflows/release-images.yml:1-14]():
* **Core Image**: Builds `service/Dockerfile` tagged with the version and `latest` [.github/workflows/release-images.yml:15-42]().
* **Harness Images**: Builds `service/Dockerfile.markllm` and `service/Dockerfile.markdiffusion` as isolated research sidecars [.github/workflows/release-images.yml:43-73]().

### Dependabot Integration (`dependabot.yml`)
Automated dependency updates are managed via `.github/dependabot.yml` on a weekly or monthly schedule [.github/dependabot.yml:1-41]():
* **GitHub Actions**: Weekly updates for SHA-pinned workflow actions [.github/dependabot.yml:7-12]().
* **Root Pip Packages**: Weekly updates for `requirements-dev.txt` [.github/dependabot.yml:14-20]().
* **Optional Scorer Pip Packages**: Weekly updates for `/service/scripts` requirements, with human review required for compatibility against pinned upstream repos [.github/dependabot.yml:22-33]().
* **Docker Base Images**: Monthly updates for base container digests [.github/dependabot.yml:35-41]().

**Security & Governance Pipeline**
```mermaid
graph LR
    subgraph "Security_Workflows[Security & Release Workflows]"
        CodeQL["codeql.yml (Python Analysis)"]
        Images["release-images.yml (GHCR Push)"]
        Dependabot["dependabot.yml (Weekly/Monthly)"]
    end

    CodeQL --> SecTab["GitHub Security Tab"]
    Images --> GHCR["ghcr.io/guillaumemeyer/watermarks-remover"]
    Dependabot --> PRs["Automated Pull Requests"]
```
**Sources:** `.github/workflows/codeql.yml:1-29()`, `.github/workflows/release-images.yml:1-74()`, `.github/dependabot.yml:1-42()`

---

## Repository Governance and Branch Protection

The repository enforces strict access control, code ownership, and vulnerability reporting guidelines.

### Code Ownership (`CODEOWNERS`)
The project uses `.github/CODEOWNERS` to mandate review requirements [.github/CODEOWNERS:1-10](). While general contributions require review from any designated code owner, security-sensitive surfaces are strictly restricted to the lead maintainer (`@guillaumemeyer`) [.github/CODEOWNERS:5-10]():
* **General Files**: `* @guillaumemeyer @bentalay @poorvith-mp` [.github/CODEOWNERS:3-3]()
* **Security-Sensitive Files**: `/.github/`, `CODE_OF_CONDUCT.md`, `LICENSE`, `SECURITY.md` -> `@guillaumemeyer` [.github/CODEOWNERS:7-10]()

### Security Policy (`SECURITY.md`)
The security policy specifies that security fixes target `main` and the latest release [SECURITY.md:1-6](). Vulnerabilities must be reported privately via GitHub Security Advisories rather than public issues [SECURITY.md:8-15](). The scope includes path traversal, command injection, parser resource exhaustion, and log leakage, while evasion of AI watermarks for malicious fraud remains out of scope [SECURITY.md:31-49]().

### Contributing and Conduct
* **`CONTRIBUTING.md`**: Outlines prerequisites (Python 3.12, pytest), layout maps, and rules for pull requests [CONTRIBUTING.md:1-83](). Direct pushes to `main` are blocked [CONTRIBUTING.md:16-18]().
* **`CODE_OF_CONDUCT.md`**: Defines community standards and expected behavior.

---

## Issue and Pull Request Templates

To maintain high-quality issue reporting and PR hygiene, standardized templates are enforced:
* **Bug Report (`bug_report.md`)**: Captures environment details, OS, Python version, optional tools (`c2patool`, `exiftool`), and CLI diagnostic commands (`inspect_file.py`, `inspect_text.py`) [.github/ISSUE_TEMPLATE/bug_report.md:1-51]().
* **Feature Request (`feature_request.md`)**: Structures new feature proposals.
* **Release Suggestion (`release_suggestion.md`)**: Standardizes requests for cutting new versions and changelog highlights [.github/ISSUE_TEMPLATE/release_suggestion.md:1-23]().
* **Pull Request Template (`PULL_REQUEST_TEMPLATE.md`)**: Requires a summary of changes, problem statement, test verification checklist, and reviewer notes [.github/PULL_REQUEST_TEMPLATE.md:1-22]().

---

## Mapping: Natural Language to Code Entities

The following diagrams bridge the governance and CI concepts to their concrete code implementations in the repository.

**Governance Entity Mapping**
```mermaid
graph LR
    subgraph "Natural_Language_Space[Governance & CI Concepts]"
        CIWorkflow["Cross-Platform CI Matrix"]
        LintingFormat["Static Linting & Formatting"]
        SecurityScan["Vulnerability & CodeQL Analysis"]
        CodeOwners["Strict Maintainer Ownership"]
        Templates["Issue & PR Standards"]
    end

    subgraph "Code_Entity_Space[Repository Code Entities]"
        CIFile[".github/workflows/ci.yml"]
        RuffFile["requirements-dev.txt"]
        CodeQLFile[".github/workflows/codeql.yml"]
        OwnersFile[".github/CODEOWNERS"]
        BugTmpl[".github/ISSUE_TEMPLATE/bug_report.md"]
        PRTmpl[".github/PULL_REQUEST_TEMPLATE.md"]
    end

    CIWorkflow --> CIFile
    LintingFormat --> RuffFile
    SecurityScan --> CodeQLFile
    CodeOwners --> OwnersFile
    Templates --> BugTmpl
    Templates --> PRTmpl
```
**Sources:** `.github/workflows/ci.yml:1-104()`, `requirements-dev.txt:1-6()`, `.github/workflows/codeql.yml:1-29()`, `.github/CODEOWNERS:1-11()`, `.github/ISSUE_TEMPLATE/bug_report.md:1-52()`, `.github/PULL_REQUEST_TEMPLATE.md:1-23()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [service/scripts/av_meta.py](service/scripts/av_meta.py)
- [service/scripts/container_meta.py](service/scripts/container_meta.py)
- [service/scripts/image_meta.py](service/scripts/image_meta.py)
- [skills/remove-ai-marks/SKILL.md](skills/remove-ai-marks/SKILL.md)
- [skills/remove-ai-marks/references/removal-matrix.md](skills/remove-ai-marks/references/removal-matrix.md)
- [tests/test_ai_generator_hints.py](tests/test_ai_generator_hints.py)
- [tests/test_av_meta.py](tests/test_av_meta.py)
- [tests/test_container_meta.py](tests/test_container_meta.py)
- [tests/test_embedded_data_uris.py](tests/test_embedded_data_uris.py)
- [tests/test_security_hardening.py](tests/test_security_hardening.py)
- [tests/test_truncated_tail_preserved.py](tests/test_truncated_tail_preserved.py)

</details>



## Purpose and Scope
This page defines codebase-specific terms, abbreviations, architectural components, and domain concepts used throughout the `watermarks-remover` repository. It provides technical definitions, data flow contexts, and direct code pointers to bridge conceptual terminology with concrete implementations across the HTTP service [`service/`](), agent skills [`skills/`](), and test suites [`tests/`]().

---

## 1. Core Domain Concepts and Terminology

### 1.1 Layer A and Layer B Watermarking
*   **Layer A (Deterministic):** Refers to edit-based watermarks embedded via invisible Unicode characters, zero-width spaces, bidi controls, variation selectors, tag characters, and Latin confusables. These do not affect text semantics and are cleaned deterministically.
    *   *Implementation:* [service/scripts/text_unicode.py:1-271]()
*   **Layer B (Statistical):** Refers to generative token-sampling watermarks (such as SynthID-Text or Kirchenbauer green-list methods) embedded in the probability distribution of generated tokens. These require semantic rewriting tactics rather than simple character stripping.
    *   *Implementation:* [skills/remove-ai-marks/references/removal-matrix.md:44-54]()

### 1.2 Provenance and Container Standards
*   **C2PA (Coalition for Content Provenance and Authenticity):** An open standard for embedding cryptographically signed tamper-evident manifests in digital media containers.
    *   *Implementation:* [service/scripts/image_meta.py:77-87]()
*   **JUMBF (JPEG Universal Metadata Box Format):** A container and serialization format (ISO/IEC 19566-5) used by C2PA to store structured metadata manifests within raster image chunks and ISOBMFF boxes.
    *   *Implementation:* [service/scripts/image_meta.py:77-87]()
*   **ISOBMFF (ISO Base Media File Format):** The container standard (ISO/IEC 14496-12) underlying MP4, MOV, M4A, M4V, AVIF, and HEIC files, where C2PA manifests are stored in `jumb` and `uuid` boxes.
    *   *Implementation:* [service/scripts/av_meta.py:68-156]()
*   **OOXML parts:** The individual XML components (e.g., `word/document.xml`, `docProps/core.xml`, `customXml/`) contained within zipped Office Open XML documents (DOCX, XLSX, PPTX) inspected and scrubbed for provenance.
    *   *Implementation:* [service/scripts/container_meta.py:132-148]()

### 1.3 Detection, Scoring, and Purification Mechanisms
*   **SynthID:** Google's multi-modal watermarking technology applied to text (via tournament sampling) and pixel data (via spread-spectrum frequency modification).
    *   *Implementation:* [service/scripts/image_meta.py:36-42]()
*   **MarkLLM:** An open-source toolkit and framework used for text watermark generation, detection, and evaluation, integrated via evaluation benchmarks and detection sidecars.
    *   *Implementation:* [skills/remove-ai-marks/SKILL.md:60-64]()
*   **MarkDiffusion:** An optional research harness and purification pipeline focused on diffusion-based image watermarks (such as Tree-Ring).
    *   *Implementation:* [skills/remove-ai-marks/references/removal-matrix.md:20-21]()
*   **CtrlRegen:** A PyTorch-based diffusion model backend used for pixel-domain watermark purification and image regeneration. Requires higher address-space resource limits (`WATERMARKS_CTRLREGEN_RLIMIT_AS`).
    *   *Implementation:* [service/scripts/image_meta.py:46-60]()
*   **keyed-Gumbel:** An exponential-family / Gumbel-based token watermarking scheme (Aaronson-style) tested via detection scripts.
    *   *Implementation:* [skills/remove-ai-marks/references/removal-matrix.md:36-37]()
*   **s\* estimator:** A black-box watermark estimation statistic computed in the watermark-stealing research module (`stealer/`) to approximate secret key distributions.
    *   *Implementation:* [skills/remove-ai-marks/references/removal-matrix.md:26-27]()

### 1.4 Processing Strategies and Safety Invariants
*   **Deep-image pass:** A multi-rung PDF remediation process that inspects and cleans metadata carried inside embedded raster images or attachments.
    *   *Implementation:* [skills/remove-ai-marks/SKILL.md:92-100]()
*   **Structural rewrite:** The strongest Layer B text rewriting tactic (or qpdf structural rewrite for PDFs) that reconstructs prose from outlines or structural representations to break generative sampling watermarks.
    *   *Implementation:* [skills/remove-ai-marks/references/removal-matrix.md:44-54]()
*   **Zip budget:** Cumulative decompressed size safety caps (`MAX_ZIP_DECOMPRESSED_BYTES = 128 * 1024 * 1024`) enforced during archive traversal to defend against zip bomb attacks.
    *   *Implementation:* [service/scripts/container_meta.py:66-135](), [tests/test_security_hardening.py:59-130]()
*   **No-op guard:** A verification mechanism ensuring that files or text already free of provenance marks are left byte-identical, preserving file modification timestamps (`mtime`) and preventing unnecessary file watcher triggers.
    *   *Implementation:* [tests/test_embedded_data_uris.py:157-172]()
*   **Removal margin:** The quantified difference in detection confidence scores or metric thresholds measured before and after applying a cleaning or rewrite pipeline.
    *   *Implementation:* [skills/remove-ai-marks/references/removal-matrix.md:3-36]()
*   **Actionable file:** A file identified by the audit library (`scan_file` / `is_actionable`) as containing target watermarks or provenance metadata, triggering remediation actions.
    *   *Implementation:* [README.md:92-97]()
*   **SARIF:** Static Analysis Results Interchange Format (version 2.1.0), used by audit runners to output structured inspection findings.
    *   *Implementation:* [README.md:94-96]()

Sources: [service/scripts/container_meta.py:66-135](), [service/scripts/image_meta.py:36-87](), [service/scripts/av_meta.py:68-156](), [skills/remove-ai-marks/SKILL.md:60-100](), [skills/remove-ai-marks/references/removal-matrix.md:3-54](), [tests/test_security_hardening.py:59-130](), [tests/test_embedded_data_uris.py:157-172]()

---

## 2. Natural Language to Code Entity Mappings

To assist developers in navigating the codebase, the following diagrams bridge abstract domain concepts and natural language descriptions to exact code entities and functions.

### Diagram: Natural Language to Code Mapping (Text & Containers)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A[""InvisibleCharacters""]
        B[""AIWritingStyle""]
        C[""ConfusableLetters""]
        D[""ZipBombProtection""]
    end

    subgraph "CodeEntitySpace"
        A --> E["STRIP_CODEPOINTS"]
        C --> F["LATIN_CONFUSABLES"]
        E & F --> G["inspect_text"]
        G --> H["clean_text"]
        B --> I["rewrite_text"]
        D --> J["_check_zip_budget"]
    end

    style G stroke-width:2px
    style H stroke-width:2px
    style I stroke-width:2px
    style J stroke-width:2px
```
Sources: [service/scripts/container_meta.py:66-110](), [skills/remove-ai-marks/references/removal-matrix.md:44-54]()

### Diagram: Natural Language to Code Mapping (Media & Provenance)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        K[""ContentCredentials""]
        L[""PixelWatermark""]
        M[""AlreadyCleanGuard""]
    end

    subgraph "CodeEntitySpace"
        K --> N["inspect_isobmff"]
        K --> O["_contains_c2pa_prov_box"]
        L --> P["ctrlregen_preexec_fn"]
        M --> Q["_read_zip_member"]
    end

    style N stroke-width:2px
    style O stroke-width:2px
    style P stroke-width:2px
    style Q stroke-width:2px
```
Sources: [service/scripts/image_meta.py:46-64](), [service/scripts/image_meta.py:77-87](), [service/scripts/container_meta.py:112-135]()

---

## 3. Summary of Abbreviations

| Abbreviation | Expanded Term | Primary Module / Reference |
| :--- | :--- | :--- |
| **C2PA** | Coalition for Content Provenance and Authenticity | [service/scripts/image_meta.py]() |
| **ISOBMFF** | ISO Base Media File Format | [service/scripts/av_meta.py]() |
| **JUMBF** | JPEG Universal Metadata Box Format | [service/scripts/image_meta.py]() |
| **OOXML** | Office Open XML | [service/scripts/container_meta.py]() |
| **SARIF** | Static Analysis Results Interchange Format | [README.md]() |
| **ZWSP / ZWJ / ZWNJ** | Zero-Width Space / Joiner / Non-Joiner | [service/scripts/text_unicode.py]() |

Sources: [README.md](), [service/scripts/container_meta.py](), [service/scripts/image_meta.py](), [service/scripts/av_meta.py]()