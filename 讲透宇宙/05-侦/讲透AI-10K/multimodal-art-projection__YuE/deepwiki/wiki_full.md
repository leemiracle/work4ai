# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/wechat-yue2-group.png](assets/wechat-yue2-group.png)
- [docs/sheetsage2_technical_report.pdf](docs/sheetsage2_technical_report.pdf)
- [docs/technical_report.pdf](docs/technical_report.pdf)
- [pyproject.toml](pyproject.toml)

</details>



YuE2 is an AR-NAR mixture-of-transformers system that turns style prompts and lyrics into 48 kHz stereo songs via an editable symbolic (ABC) plan [README.md:14-36](). This page provides a high-level overview of the repository layout, system architecture, and core capabilities. 

For detailed technical design, see [System Architecture](#1.1). For licensing information, see [Licensing and Usage Terms](#1.2).

Sources: [README.md:14-36]()

## Purpose and Capabilities

YuE2 bridges symbolic music representation and neural audio generation. Given a style prompt and lyrics, the system generates an editable melody-and-chord plan in ABC notation, predicts semantic tokens autoregressively, generates acoustic latents via flow matching, and decodes them into high-fidelity 48 kHz stereo audio [README.md:31-56]().

Key capabilities include:
- **Symbolic Planning**: Inspect and edit the intermediate composition before rendering [README.md:34-48]().
- **Zero-Shot Covers and Agentic Editing**: Adapt transcribed melodies to new styles or refine songs iteratively through score/lyric edits [README.md:35-48]().
- **Frontier Quality**: High text alignment and audio production quality [README.md:33-39]().

Sources: [README.md:31-56]()

## System Architecture and Repository Layout

The codebase is organized around a modular inference package (`src/yue2`), agent skills (`skills/yue2-music`), examples (`examples/`), documentation (`docs/`), and tests (`tests/`) [README.md:56-129](). 

The generation workflow bridges natural language inputs (`style`, `lyrics`) to code execution entities such as `SongRequest`, `YuE2Pipeline`, `modeling_yue2.py`, `nar.py`, and `modeling_vae.py` [README.md:52-56]().

### Pipeline Dataflow and Code Entities

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        NL1["Style Prompt"]
        NL2["Lyrics Text"]
    end

    subgraph "Code Entity Space"
        REQ["SongRequest (protocol.py)"]
        PIPE["YuE2Pipeline (cli.py)"]
        AR["YuE2Model (modeling_yue2.py)"]
        NAR["FlowMatchingNAR (nar.py)"]
        VAE["YuE2Decoder (modeling_vae.py)"]
    end

    NL1 --> REQ
    NL2 --> REQ
    REQ --> PIPE
    PIPE --> AR
    AR --> NAR
    NAR --> VAE
```
*Figure 1: Mapping natural language generation inputs to core Python classes and modules in `src/yue2` [README.md:52-56]().*

Sources: [README.md:52-56](), [pyproject.toml:33-37]()

### Repository Module Map

```mermaid
graph TD
    subgraph "Repository Root"
        SRC["src/yue2/"]
        SKILLS["skills/yue2-music/"]
        EX["examples/"]
        DOCS["docs/"]
        TST["tests/"]
    end

    subgraph "src/yue2 Modules"
        M_PIPE["pipeline.py"]
        M_PROTO["protocol.py"]
        M_AR["modeling_yue2.py"]
        M_NAR["nar.py"]
        M_VAE["modeling_vae.py"]
        M_CLI["cli.py"]
    end

    SRC --> M_PIPE
    SRC --> M_PROTO
    SRC --> M_AR
    SRC --> M_NAR
    SRC --> M_VAE
    SRC --> M_CLI
```
*Figure 2: Overview of package layout under `src/yue2` [pyproject.toml:33-37]().*

For a detailed breakdown of module interactions, intermediate ABC plans, and decoder stages, see [System Architecture](#1.1).

Sources: [pyproject.toml:33-37](), [README.md:52-56]()

## Licensing and Usage Terms

YuE2 code is distributed under the Apache-2.0 license, governed by `pyproject.toml` and accompanying license files [pyproject.toml:11-12](). Model weights, third-party notices, and asset provenance rules are detailed in project documentation and the `licenses/` directory [pyproject.toml:12]().

For complete legal terms, asset usage guidelines, and third-party disclaimers, see [Licensing and Usage Terms](#1.2).

Sources: [pyproject.toml:11-12]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [assets/wechat-yue2-group.png](assets/wechat-yue2-group.png)
- [docs/sheetsage2_technical_report.pdf](docs/sheetsage2_technical_report.pdf)
- [docs/technical_report.pdf](docs/technical_report.pdf)
- [src/yue2/pipeline.py](src/yue2/pipeline.py)

</details>



## Purpose and Scope
This document defines the high-level system architecture of YuE2, detailing the AR-NAR (Autoregressive-Non-Autoregressive) mixture-of-transformers pipeline. It maps natural language inputs (style prompts and lyrics) to code entities across `src/yue2`, explaining the data flow from editable symbolic plans (`SymbolicPlan` in `src/yue2/pipeline.py`) through semantic token generation, flow-matching acoustic latents, and VAE decoding into 48 kHz stereo audio.

Sources: [README.md:14-56](), [src/yue2/pipeline.py:1-147]()

## 1. High-Level Data Flow and Pipeline Stages
YuE2 replaces multi-stage decoupled legacy pipelines with a unified AR-NAR mixture-of-transformers architecture orchestrated by `YuE2Pipeline`. The progression follows four distinct operational phases: planning, semantic generation, acoustic synthesis, and VAE decoding.

### Data Flow Diagram
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Style["StylePrompt"]
        Lyrics["LyricsText"]
    end
    
    subgraph "SymbolicPlanSpace"
        ABCPlan["SymbolicPlan"]
    end
    
    subgraph "TokenAndLatentSpace"
        SemTokens["SemanticTokens"]
        AcousticLatents["AcousticLatentsFlowMatching"]
    end
    
    subgraph "AudioOutputSpace"
        StereoAudio["StereoAudio48kHz"]
    end
    
    Style --> ABCPlan
    Lyrics --> ABCPlan
    ABCPlan --> SemTokens
    SemTokens --> AcousticLatents
    AcousticLatents --> StereoAudio
```
Sources: [README.md:31-56](), [src/yue2/pipeline.py:20-84]()

## 2. Module Map of `src/yue2` and Code Entity Mapping
The `src/yue2` package organizes responsibilities into specialized modules handling protocol definitions, autoregressive modeling, non-autoregressive flow matching, VAE decoding, tokenization, and backend execution.

### Module Architecture and Code Mapping
```mermaid
graph TB
    subgraph "ProtocolAndConfig"
        Protocol["protocol.py:SongRequest"]
        Storage["storage.py:resolve_model"]
    end
    
    subgraph "CoreModelingAndGeneration"
        Pipeline["pipeline.py:YuE2Pipeline"]
        AR["modeling_yue2.py:YuE2ARModel"]
        NAR["nar.py:NarHead"]
        VAE["modeling_vae.py:YuEVae"]
        Sampling["sampling.py:generate_tokens"]
        Tokenizer["tokenization_yue2.py:YuE2TextTokenizer"]
    end
    
    subgraph "ExecutionAndAcceleration"
        Fast["fast.py:backends"]
    end

    Protocol --> Pipeline
    Tokenizer --> Pipeline
    AR --> Pipeline
    NAR --> Pipeline
    VAE --> Pipeline
    Sampling --> Pipeline
    Fast --> Pipeline
    Storage --> Pipeline
```
Sources: [README.md:50-95](), [src/yue2/pipeline.py:121-147]()

## 3. Detailed Stage Breakdown and Code Entity Bridge
The staged pipeline maps directly to methods exposed by `YuE2Pipeline` and underlying classes across the codebase.

### Pipeline Execution Sequence
```mermaid
sequenceDiagram
    participant Client as "ClientCode"
    participant Pipe as "pipeline.py:YuE2Pipeline"
    participant Tok as "tokenization_yue2.py:YuE2TextTokenizer"
    participant AR as "modeling_yue2.py:YuE2ARModel"
    participant NAR as "nar.py:NarHead"
    participant VAE as "modeling_vae.py:YuEVae"

    Client->>Pipe: "generate()"
    Note over Pipe: "Stage 1: plan"
    Pipe->>Tok: "tokenize_style_lyrics()"
    Tok->>AR: "text_token_ids"
    AR->>Pipe: "SymbolicPlan"
    
    Note over Pipe: "Stage 2: generate_semantic"
    Pipe->>AR: "prompt_abc_plan"
    AR->>Pipe: "semantic_tokens"
    
    Note over Pipe: "Stage 3: synthesize"
    Pipe->>NAR: "semantic_tokens"
    NAR->>Pipe: "acoustic_latents"
    
    Note over Pipe: "Stage 4: decode"
    Pipe->>VAE: "acoustic_latents"
    VAE->>Client: "SongResult (FLAC/WAV)"
```
Sources: [README.md:50-86](), [src/yue2/pipeline.py:121-147]()

### Component Responsibilities & Class Bindings
- **Request Protocol & Configuration**: Defined in `src/yue2/protocol.py`, managing `SongRequest`, `GenerationConfig`, and sampling parameters [src/yue2/pipeline.py:12-12].
- **Autoregressive Backbone**: Implemented in `src/yue2/modeling_yue2.py`, handling text tokenization via `YuE2TextTokenizer` [src/yue2/pipeline.py:14-14], ABC plan generation, and semantic token autoregression.
- **Non-Autoregressive Synthesis**: Implemented in `src/yue2/nar.py`, generating continuous acoustic latents via flow-matching ODE steps.
- **Latent Decoding**: Implemented in `src/yue2/modeling_vae.py`, translating acoustic latents into uncompressed 48 kHz stereo waveforms.
- **Execution Backends**: Managed via `src/yue2/fast.py`, providing torch eager, compiled, or vLLM backends, CUDA graph capture, and memory offloading.

Sources: [README.md:50-95](), [src/yue2/pipeline.py:12-147]()

---

# Page: Licensing and Usage Terms

# Licensing and Usage Terms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MODEL_LICENSE](MODEL_LICENSE)
- [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)
- [docs/source-notes.md](docs/source-notes.md)
- [skills/yue2-music/LICENSE](skills/yue2-music/LICENSE)

</details>



This page details the licensing framework, model weight terms, third-party code notices, agent skill licensing, and asset provenance rules governing the YuE2 codebase, model checkpoints, and documentation assets across `[LICENSE]()`, `[MODEL_LICENSE]()`, `[THIRD_PARTY_NOTICES.md]`, `[skills/yue2-music/LICENSE]`, and `[docs/source-notes.md]()`.

## 1. Codebase and Skill Licensing (Apache-2.0)

The YuE2 codebase and its associated agent skill package (`skills/yue2-music`) are released under the terms of the **Apache License, Version 2.0**. This permissive open-source license governs both the primary repository source implementation and the skill wrapper.

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        RootRepo["YuE2 Main Repository Code"]
        SkillPkg["Agent Skill Wrapper Package"]
    end
    subgraph "CodeEntitySpace"
        MainLicense["LICENSE"]
        SkillLicense["skills/yue2-music/LICENSE"]
    end
    RootRepo -->|"Governed by"| MainLicense
    SkillPkg -->|"Governed by"| SkillLicense
```

Sources: [LICENSE:1-202](), [skills/yue2-music/LICENSE:1-202]()

### 1.1 Grant of Rights and Obligations

Under `[LICENSE]()` and `[skills/yue2-music/LICENSE]()`, contributors grant a perpetual, worldwide, non-exclusive, no-charge, royalty-free copyright and patent license to reproduce, prepare derivative works of, publicly display, publicly perform, sublicense, and distribute the work.

Key compliance requirements for redistributing derivative works include:
- Providing recipients with a copy of the Apache-2.0 license `[LICENSE:95-96]`.
- Ensuring modified source files carry prominent notices indicating file modifications `[LICENSE:98-99]()`.
- Retaining all copyright, patent, trademark, and attribution notices in distributed source forms `[LICENSE:101-105]()`.
- Including a readable copy of the `NOTICE` file if present in the distribution `[LICENSE:107-116]()`.

Sources: [LICENSE:67-123](), [skills/yue2-music/LICENSE:67-123]()

## 2. Model Weights Licensing (`MODEL_LICENSE`)

The YuE2 model checkpoint weights (`YuE2-3B`, `YuE2-Vae`, and `YuE2-Vae-legacy`) are licensed under **Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)**, augmented by specific permissions for individual creators, content creators, musicians, and academic researchers `[MODEL_LICENSE:1-6]`.

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        ModelWeights["YuE2 Checkpoint Weights"]
        IndividualCreators["Personal Users and Musicians"]
        AcademicUsers["Students and Researchers"]
    end
    subgraph "CodeEntitySpace"
        WeightLicense["MODEL_LICENSE"]
        SafetensorsFiles["model.safetensors"]
    end
    ModelWeights -->|"Governed by"| WeightLicense
    SafetensorsFiles -->|"Stored in"| ModelWeights
    IndividualCreators -->|"Granted monetized output waiver"| WeightLicense
    AcademicUsers -->|"Non-commercial research rights"| WeightLicense
```

Sources: [MODEL_LICENSE:1-89]()

### 2.1 Scope, Permissions, and Restrictions

- **Scope:** Applies to checkpoint weights located in `model.safetensors` or corresponding `models/<model-name>/model.safetensors` files `[MODEL_LICENSE:8-9]()`.
- **Individual Creators:** Personal users, content creators, and musicians acting in an individual capacity are granted permission to use model weights free of charge to generate, publish, distribute, sell, and monetize outputs without paying royalties or requiring separate commercial licenses `[MODEL_LICENSE:26-38]()`.
- **Academic Use:** Students, educators, and researchers may use weights free of charge for non-commercial research and education under CC BY-NC 4.0 `[MODEL_LICENSE:40-48]()`.
- **Company Restrictions:** The individual creator permission does not authorize commercial use by companies. Companies wishing commercial access must contact the project maintainers `[MODEL_LICENSE:59-62]()`.
- **Responsible Use:** Users must not use model weights or outputs for illegal, harmful, deceptive, or unethical purposes `[MODEL_LICENSE:64-69]()`.

Sources: [MODEL_LICENSE:1-89]()

## 3. Third-Party Code Notices and the `licenses/` Directory

Certain network modules in the codebase integrate or adapt third-party implementations. These source components retain their original licenses, cataloged in `[THIRD_PARTY_NOTICES.md]` with full license texts housed in the `licenses/` directory.

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        VAEModule["Oobleck VAE & SnakeBeta Modules"]
        ThirdPartyRepo["stable-audio-tools & BigVGAN"]
    end
    subgraph "CodeEntitySpace"
        ModelingVAE["modeling_vae.py"]
        NoticesFile["THIRD_PARTY_NOTICES.md"]
        LicensesDir["licenses/ directory"]
    end
    VAEModule -->|"Derived from"| ThirdPartyRepo
    VAEModule -->|"Implemented in"| ModelingVAE
    NoticesFile -->|"References"| LicensesDir
```

Sources: [THIRD_PARTY_NOTICES.md:1-16]()

### 3.1 Third-Party Components

- **Oobleck VAE:** Derived from `stable-audio-tools` (commit `a6ae0cdf8b2eb1567a4b42ceadddec3712d99d45`), licensed under the **MIT License** (`licenses/stable-audio-tools-MIT.txt`) `[THIRD_PARTY_NOTICES.md:3-9]()`.
- **SnakeBeta / BigVGAN:** Activation and normalization equations derived from NVIDIA Corporation, licensed under the **MIT License** (`licenses/SnakeBeta-NVIDIA-MIT.txt`) `[THIRD_PARTY_NOTICES.md:10-11]()`.

Sources: [THIRD_PARTY_NOTICES.md:1-16]()

## 4. Asset Provenance and Documentation Rules

Documentation assets, figures, institution marks, and benchmark logs follow strict sanitization and provenance protocols specified in `[docs/source-notes.md]()`.

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        DemoFigures["Demo Frontier and Architecture Figures"]
        OrgMarks["Institution SVG Banners & Logo"]
        MetricsData["WildSongBench Benchmark Results"]
    end
    subgraph "CodeEntitySpace"
        SourceNotes["docs/source-notes.md"]
        BenchmarkCSV["benchmark-results.csv"]
        LegacyLogo["YuE-v1/assets/logo"]
    end
    DemoFigures -->|"Documented in"| SourceNotes
    OrgMarks -->|"Sanitized in"| SourceNotes
    OrgMarks -->|"Preserved from"| LegacyLogo
    MetricsData -->|"Archived in"| BenchmarkCSV
```

Sources: [docs/source-notes.md:1-18]()

### 4.1 Metadata Sanitization and Citation Standards

According to `[docs/source-notes.md]()`, visual assets and documentation elements adhere to specific constraints:
- **Image Metadata:** PNG text chunks, timestamps, and EXIF metadata are stripped from documentation images and SVG banners, while original image pixels and vector artwork are preserved `[docs/source-notes.md:3-5]()`.
- **Benchmark Data:** The September 12, 2026 result set displayed on the demo page is preserved in `benchmark-results.csv` and governed by scoping rules detailed in project documentation `[docs/source-notes.md:7]()`.
- **Bibliographic Metadata:** Citation entries (such as MERT and YuE references) are manually cross-verified against primary records (arXiv) to maintain consistent version metadata across documentation `[docs/source-notes.md:9-18]()`.

Sources: [docs/source-notes.md:1-18]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/wechat-yue2-group.png](assets/wechat-yue2-group.png)
- [docs/sheetsage2_technical_report.pdf](docs/sheetsage2_technical_report.pdf)
- [docs/technical_report.pdf](docs/technical_report.pdf)
- [pyproject.toml](pyproject.toml)

</details>



This page covers the installation and environment setup for `yue2-infer`, obtaining model weights, and verifying your installation. YuE2 is packaged via `pyproject.toml` and requires Python 3.10+ along with a CUDA-enabled GPU [pyproject.toml:1-41](). For detailed system requirements, PyTorch version pins, optional extras (`fast` and `test`), and packaging specifications, see [System Requirements and Packaging](#2.1). For details on obtaining and resolving model weights (YuE2-3B, YuE2-Vae, SheetSage2, MERT-v2) and revision pinning, see [Available Models and Weight Resolution](#2.2).

Sources: [pyproject.toml:1-41](), [skills/yue2-music/references/models-and-setup.md:1-152]()

## Installation Overview

The YuE2 inference system can be installed using standard Python packaging tools from the repository or via editable local installs [skills/yue2-music/references/models-and-setup.md:46-63](). The package defines its core dependencies, optional acceleration extras (`fast`), and console scripts (`yue2 = "yue2.cli:main"`) in `pyproject.toml` [pyproject.toml:1-41]().

Diagrammatic mapping from natural language installation concepts to code entities:

```mermaid
flowchart TD
    subgraph "Natural_Language_Space"
        A["Environment Setup"] --> B["Package Installation"]
        B --> C["CLI Script Registration"]
        C --> D["Weight Download & Storage"]
    end

    subgraph "Code_Entity_Space"
        E["pyproject.toml"]
        F["yue2.cli:main"]
        G["storage.py"]
    end

    A -.-> E
    B -.-> E
    C -.-> F
    D -.-> G
```
Sources: [pyproject.toml:1-41](), [skills/yue2-music/references/models-and-setup.md:46-63]()

## Environment Verification and Weight Resolution Mapping

To ensure correct execution of the inference pipeline, the environment must satisfy version constraints for PyTorch, Transformers, and Hub utilities, while weights are resolved through centralized storage utilities.

```mermaid
flowchart TD
    subgraph "Verification_Components"
        H["Doctor Command"] --> I["Check CUDA Availability"]
        H --> J["Verify Model Checkpoints"]
    end

    subgraph "Code_Entity_Space"
        K["yue2.cli:main"]
        L["storage.py"]
    end

    H -.-> K
    J -.-> L
```
Sources: [pyproject.toml:1-41](), [skills/yue2-music/references/models-and-setup.md:1-44]()

## Child Pages Summary

- **[System Requirements and Packaging](#2.1)**: Details Python version constraints, PyTorch version pins (`torch==2.10.0`), optional dependency groups (`fast` and `test`), GPU VRAM budgets, and packaging metadata (`pyproject.toml`) [pyproject.toml:1-41]().
- **[Available Models and Weight Resolution](#2.2)**: Covers model distribution IDs (`m-a-p/YuE2-3B`, `m-a-p/YuE2-Vae`, `m-a-p/SheetSage2`, `m-a-p/MERT-v2-FullSong`), offline modes, revision pinning, and local directory resolution in `storage.py` and `cli.py` [skills/yue2-music/references/models-and-setup.md:1-44]().

Sources: [pyproject.toml:1-41](), [skills/yue2-music/references/models-and-setup.md:1-44]()

---

# Page: System Requirements and Packaging

# System Requirements and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [MANIFEST.in](MANIFEST.in)
- [assets/institutions-mobile.svg](assets/institutions-mobile.svg)
- [assets/institutions.svg](assets/institutions.svg)
- [pyproject.toml](pyproject.toml)

</details>



This page defines the system requirements, environment version pins, optional dependency profiles, GPU memory constraints, and packaging configurations for the `yue2-infer` codebase. It details how the project is specified in `pyproject.toml`, packaged via `MANIFEST.in`, and how working directories are kept clean using `.gitignore`.

## 1. Python Environment and Version Pins

The `yue2-infer` package requires a modern Python runtime and strictly pinned core deep learning dependencies to ensure numerical reproducibility and API compatibility across the autoregressive (AR), non-autoregressive (NAR), and VAE latent modules.

According to `pyproject.toml`, the minimum Python version is `3.10` [pyproject.toml:10-10](). The core runtime dependencies and their exact version constraints are declared under `[project.dependencies]` [pyproject.toml:13-22]():

| Dependency | Version Pin | Role in Codebase |
|------------|-------------|------------------|
| `torch` | `==2.10.0` | Deep learning tensor core and execution engine [pyproject.toml:14-14]() |
| `transformers` | `==4.57.6` | Base transformer architecture primitives for `modeling_yue2.py` [pyproject.toml:15-15]() |
| `huggingface-hub` | `==0.36.2` | Model weights resolution and repository management in `storage.py` [pyproject.toml:16-16]() |
| `safetensors` | `==0.7.0` | Secure and fast tensor serialization format for model weights [pyproject.toml:17-17]() |
| `tiktoken` | `==0.12.0` | Fast text tokenization for `YuE2TextTokenizer` [pyproject.toml:18-18]() |
| `numpy` | `==2.2.6` | Numerical processing and array handling [pyproject.toml:19-19]() |
| `soundfile` | `==0.13.1` | Audio file I/O for saving 48 kHz stereo songs [pyproject.toml:20-20]() |
| `accelerate` | `==1.13.0` | Device placement and multi-device execution utilities [pyproject.toml:21-21]() |

```mermaid
graph TD
    subgraph "Natural Language Space: Environment Setup"
      A["Python Runtime"] --> B["PyTorch Core Engine"]
      B --> C["HuggingFace Transformers"]
      B --> D["Safetensors Weight Loader"]
    end
    subgraph "Code Entity Space: pyproject.toml Configuration"
      P1["requires-python >= 3.10"] --> P2["torch==2.10.0"]
      P2 --> P3["transformers==4.57.6"]
      P2 --> P4["safetensors==0.7.0"]
    end
    A -.-> P1
    B -.-> P2
    C -.-> P3
    D -.-> P4
```

Sources: [pyproject.toml:1-23]()

## 2. Optional Dependencies and Extras

The project defines modular installation extras under `[project.optional-dependencies]` in `pyproject.toml` to support high-performance serving and test suites without bloating standard installations [pyproject.toml:24-26]().

- **`fast`**: Installs high-throughput execution dependencies (`vllm==0.19.0` and `triton==3.6.0`) utilized by `fast.py` for accelerated autoregressive generation and CUDA graph capture [pyproject.toml:25-25]().
- **`test`**: Installs test execution frameworks (`pytest==9.0.3`) required to run the `tests/` directory according to `[tool.pytest.ini_options]` [pyproject.toml:26-26](), [pyproject.toml:39-41]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace: Optional Profiles"
      O1["Fast Performance Profile"] --> O1A["vLLM and Triton Acceleration"]
      O2["Test Suite Profile"] --> O2A["PyTest Verification Engine"]
    end
    subgraph "CodeEntitySpace: Optional Extras"
      X1["fast = [vllm==0.19.0, triton==3.6.0]"] --> X1A["src/yue2/fast.py"]
      X2["test = [pytest==9.0.3]"] --> X2A["tests/"]
    end
    O1 -.-> X1
    O2 -.-> X2
```

Sources: [pyproject.toml:24-27](), [pyproject.toml:39-41]()

## 3. GPU Memory Budgets and Hardware Tiers

Running YuE2 (incorporating the 3B AR model, flow-matching NAR head, VAE decoder, and auxiliary modules like SheetSage2 or MERT-v2) imposes specific VRAM constraints:

- **Entry-Level (24GB VRAM)**: Suitable for single-session inference using default eager execution or quantized weight formats. Memory budgeting requires careful handling of context windows and sequence segment lengths (`--max_new_tokens`).
- **Production-Level (80GB+ VRAM, e.g., A100 / H800)**: Supports multi-session generation, large batch sizes for the NAR flow-matching head, and optional `fast` backend optimizations using Triton kernels and vLLM execution paths.

Sources: [pyproject.toml:13-26]()

## 4. Project Packaging and Build Configuration

The package metadata, build system, and console entry points are governed by `pyproject.toml` and `MANIFEST.in`.

### Build System and Entry Points
The package uses `setuptools` with the `setuptools.build_meta` backend [pyproject.toml:1-3](). The console entry point for the Command Line Interface is mapped under `[project.scripts]` [pyproject.toml:33-34]() to the main entry point function:

```toml
[project.scripts]
yue2 = "yue2.cli:main"
```

### Source Distribution Inclusion (`MANIFEST.in`)
To ensure all necessary documentation, licenses, assets, and tests are bundled into source distributions (`sdist`), `MANIFEST.in` explicitly includes top-level files and recursive directory trees:

- Core documents: `README.md`, `LICENSE`, `MODEL_LICENSE`, `THIRD_PARTY_NOTICES.md` [MANIFEST.in:1-1]()
- Recursive includes: `licenses/`, `docs/`, `examples/`, `skills/`, `tests/`, `tools/`, `assets/` [MANIFEST.in:2-8]()
- Exclusions: Python bytecode caches (`__pycache__`, `*.py[cod]`) and virtual environments (`.venv*`, `skills/yue2-music/.venv*`) [MANIFEST.in:9-11]()

Sources: [pyproject.toml:1-38](), [MANIFEST.in:1-11]()

## 5. Ignored Artifacts and Clean Working Directories

To prevent accidental check-in of generated weights, runtime outputs, caches, and virtual environments, `.gitignore` explicitly excludes local artifacts.

- **Python Bytecode & Caches**: `__pycache__/`, `*.py[cod]`, `.pytest_cache/`, `.cache/`, `.coverage`, `htmlcov/`
- **Virtual Environments & Environments**: `.venv*/`, `.env`, `.env.*` (while preserving `.env.example`)
- **Build and Distribution Outputs**: `build/`, `dist/`, `*.egg-info/`
- **Local Model Weights & Checkpoints**: `models/`, `*.safetensors`, `*.ckpt`, `*.pt`, `*.pth`
- **Runtime Outputs & Logs**: `outputs/`, `runs/`, `*.whl`, `*.partial`, `.DS_Store`

Sources: [pyproject.toml:1-38](), [MANIFEST.in:1-11]()

---

# Page: Available Models and Weight Resolution

# Available Models and Weight Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/yue2-music/references/models-and-setup.md](skills/yue2-music/references/models-and-setup.md)
- [src/yue2/cli.py](src/yue2/cli.py)
- [src/yue2/storage.py](src/yue2/storage.py)
- [tests/test_cli_batch.py](tests/test_cli_batch.py)

</details>



This page details the pre-trained models supporting the YuE2 architecture, their distribution identifiers, repository roles, and the weight resolution mechanisms implemented for local directories, revision pinning, and offline environments within `src/yue2/storage.py` and `src/yue2/cli.py`.

Sources: [src/yue2/storage.py:34-55](), [src/yue2/cli.py:13-24](), [skills/yue2-music/references/models-and-setup.md:10-18]()

## Model Catalog and Roles

YuE2 separates generation, decoding, transcription, and feature extraction into distinct specialized models. Primary weights are hosted on Hugging Face under the `m-a-p` organization.

| Model | Distribution ID | Role in System |
|---|---|---|
| YuE2-3B | `m-a-p/YuE2-3B` | AR-NAR Mixture-of-Transformers backbone for style, lyrics, symbolic plan generation, semantic tokens, and acoustic latents. |
| YuE2-Vae | `m-a-p/YuE2-Vae` | Default listening decoder mapping acoustic latents to 48 kHz stereo audio. |
| YuE2-Vae-legacy | `m-a-p/YuE2-Vae-legacy` | Benchmark decoder for reproducing legacy evaluation protocols. |
| SheetSage2 | `m-a-p/SheetSage2` | Audio transcription model providing melody, chords, beats, key, structure, and ABC notation. |
| MERT-v2-FullSong | `m-a-p/MERT-v2-FullSong` | Automatically loaded continuous audio encoder parent for SheetSage2. |
| MERT-v2-30s | `m-a-p/MERT-v2-30s` | Optional continuous feature extractor for short audio clips. |

Sources: [skills/yue2-music/references/models-and-setup.md:10-18]()

### Natural Language Space to Code Entity Mapping

The following diagram bridges user-facing model descriptions to their corresponding code entities and pipeline interfaces.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["YuE2-3B Generation Checkpoint"]
        NL2["YuE2-Vae Latent Decoder"]
        NL3["SheetSage2 Transcription Adapter"]
        NL4["MERT-v2 Continuous Encoder"]
    end
    subgraph "CodeEntitySpace"
        CE1["YuE2Pipeline.from_pretrained(model)"]
        CE2["modeling_vae.py / YuE2Pipeline"]
        CE3["models/SheetSage2 / AutoModel.from_pretrained()"]
        CE4["transformers.AutoModel trust_remote_code=True"]
    end
    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4
```

Sources: [skills/yue2-music/references/models-and-setup.md:95-103]()

## Local Weight Resolution and Storage Implementation

The inference pipeline and command-line interfaces resolve model weights through centralized routines defined in `src/yue2/storage.py`. The function `resolve_model()` manages local path checks versus remote Hugging Face Hub fetching.

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        SM["storage.py resolve_model()"]
        CP["cli.py model_paths()"]
        MI["storage.py model_identity()"]
    end
    subgraph "StorageLogic"
        LDIR["Path.is_dir() local models/"]
        HFHub["huggingface_hub snapshot_download()"]
        Manifest["weights_manifest.json validation"]
    end
    CP --> SM
    SM --> LDIR
    LDIR -->|Exists| LocalLoad["Return resolved Path"]
    LDIR -->|Missing| HFHub
    HFHub --> Manifest
    LocalLoad --> MI
    Manifest --> MI
```

Sources: [src/yue2/storage.py:44-56](), [src/yue2/storage.py:106-124](), [src/yue2/cli.py:17-25]()

### Storage and Security Protocols

- **Explicit File Whitelists (`MODEL_FILES`)**: Only permitted files (`config.json`, `generation_config.json`, `weights_manifest.json`, `model.safetensors`, shard patterns, tokenizer files, code definitions, and licenses) are retrieved or exported [src/yue2/storage.py:34-41]().
- **Revision Pinning**: `resolve_model` accepts a `revision` argument to pull exact commits or tags from the Hugging Face Hub [src/yue2/storage.py:44-55]().
- **Offline Mode (`local_files_only`)**: Setting `local_files_only=True` enforces air-gapped execution, preventing network calls during `snapshot_download` [src/yue2/storage.py:44-55]().
- **Content Integrity via `model_identity`**: Calculates SHA-256 hashes of safetensors shards and compares them against `weights_manifest.json` entries to detect corruption [src/yue2/storage.py:106-124]().

Sources: [src/yue2/storage.py:34-56](), [src/yue2/storage.py:106-124]()

## CLI Path Resolution and `YUE2_KIT` Integration

The CLI utility (`src/yue2/cli.py`) utilizes `kit_root()` to locate the root workspace directory from the `YUE2_KIT` environment variable or fallback relative paths [src/yue2/cli.py:13-15]().

The `model_paths(args)` function resolves model directories following these rules:
1. Checks whether `models/YuE2-3B` exists beneath `kit_root()`. If present, uses the local directory; otherwise falls back to `m-a-p/YuE2-3B` [src/yue2/cli.py:17-21]().
2. Inspects `args.vae` (`standard` vs `legacy`) to target either `YuE2-Vae` or `YuE2-Vae-legacy` in the local `models/` directory or falls back to `m-a-p/YuE2-Vae` [src/yue2/cli.py:20-24]().
3. Passes these values to `YuE2Pipeline.from_pretrained()` via `get_pipe(args)` with options for offline execution (`local_files_only=args.offline`) and revision pinning (`revision`, `vae_revision`) [src/yue2/cli.py:27-38]().

Sources: [src/yue2/cli.py:13-38]()

## Environment Separation for Ancillary Models

Ancillary models such as SheetSage2 and MERT-v2 operate under distinct dependency pins (e.g., specific versions of Transformers and NumPy) compared to the core YuE2 inference runtime. Users maintain separate virtual environments and exchange intermediary assets (`.abc` files, `.wav` recordings, `.json` run manifests) via disk storage.

Sources: [skills/yue2-music/references/models-and-setup.md:39-44]()

---

# Page: Inference System

# Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/yue2/pipeline.py](src/yue2/pipeline.py)

</details>



Overview of the `src/yue2` inference package, detailing the `YuE2Pipeline` architecture, supporting modules, and pipeline stages that unify symbolic music composition and acoustic generation [src/yue2/pipeline.py:121]().

For full technical specifications, see the child pages covering [Generation Pipeline and Request Protocol](#3.1), [Model Implementations: AR, NAR and VAE](#3.2), [Tokenization and Symbolic Plans](#3.3), [Performance Backends and Memory](#3.4), and [Artifacts, Storage and Reproducibility](#3.5).

Sources: [src/yue2/pipeline.py:1-147]()

## Pipeline Architecture and Module Map

The `src/yue2` package implements a staged pipeline that orchestrates text prompts, style tags, and optional ABC notation through an Autoregressive (AR) transformer, a non-autoregressive (NAR) flow-matching head, and a VAE latent decoder [src/yue2/pipeline.py:121]().

### System Architecture to Code Entity Mapping

```mermaid
flowchart TB
    subgraph "NaturalLanguageSpace"
        Style["Style Prompt & Lyrics"]
        ABC["ABC Score Input"]
    end

    subgraph "CodeEntitySpace"
        Req["SongRequest / GenerationConfig\nsrc/yue2/protocol.py"]
        Pipe["YuE2Pipeline\nsrc/yue2/pipeline.py"]
        Tok["YuE2TextTokenizer\nsrc/yue2/tokenizer.py"]
        AR["AR Transformer\nsrc/yue2/modeling_yue2.py"]
        NAR["Flow-Matching NAR Head\nsrc/yue2/nar.py"]
        VAE["Latent VAE Decoder\nsrc/yue2/modeling_vae.py"]
        Fast["Performance Backends\nsrc/yue2/fast.py"]
        Store["Artifact Storage\nsrc/yue2/storage.py"]
    end

    Style --> Req
    ABC --> Req
    Req --> Pipe
    Pipe --> Tok
    Tok --> AR
    AR --> NAR
    NAR --> VAE
    Pipe -.-> Fast
    Pipe -.-> Store
```

Sources: [src/yue2/protocol.py:1-40](), [src/yue2/pipeline.py:1-147]()

### Data Flow and Execution Stages

```mermaid
flowchart LR
    subgraph "ExecutionStages"
        P["SymbolicPlan.save()\nsrc/yue2/pipeline.py:28"]
        S["SemanticResult\nsrc/yue2/pipeline.py:67"]
        R["SongResult\nsrc/yue2/pipeline.py:75"]
    end

    Req["SongRequest"] --> P
    P --> S
    S --> R
```

Sources: [src/yue2/pipeline.py:20-119]()

## Inference Package Modules

The inference package is divided into discrete functional modules managing request validation, tokenization, transformer modeling, decoding backends, and result serialization:

| Module | Core Classes / Functions | Primary Responsibility |
| :--- | :--- | :--- |
| `src/yue2/protocol.py` | `SongRequest`, `GenerationConfig`, `SongResult` | Request schema validation, token prefixes, and special ID constants |
| `src/yue2/pipeline.py` | `YuE2Pipeline`, `SymbolicPlan`, `SongResult` | Staged execution (`plan`, `generate_semantic`, `synthesize`, `decode`) |
| `src/yue2/tokenizer.py` | `YuE2TextTokenizer` | Multimodal text tokenization and codec token offset handling |
| `src/yue2/symbolic.py` | `SymbolicPlan` | ABC notation parsing, intermediate storage, and hash verification |
| `src/yue2/modeling_yue2.py` | `YuE2ForCausalLM` | Autoregressive transformer backbone for structure, melody, and semantics |
| `src/yue2/nar.py` | `YuE2NARModel` | Non-autoregressive flow-matching head for acoustic latent generation |
| `src/yue2/modeling_vae.py` | `YuE2VAE` | Latent audio decoder converting codes to 48 kHz stereo waveforms |
| `src/yue2/fast.py` | `FastBackend`, `vLLMWrapper` | Performance runtimes, vLLM acceleration, CUDA graph capture, and offload |
| `src/yue2/storage.py` | `ModelStorage`, `ArtifactManager` | Weight resolution from Hugging Face/local directories, hash manifests |

Sources: [src/yue2/protocol.py:1-50](), [src/yue2/pipeline.py:1-120](), [src/yue2/tokenizer.py:1-40](), [src/yue2/modeling_yue2.py:1-50](), [src/yue2/nar.py:1-30](), [src/yue2/modeling_vae.py:1-30](), [src/yue2/fast.py:1-40](), [src/yue2/storage.py:1-50]()

## Sub-Topics and Child Pages

### 3.1 Generation Pipeline and Request Protocol
The `YuE2Pipeline` class exposes modular entry points corresponding to pipeline stages: plan generation, semantic generation, synthesis, and VAE decoding [src/yue2/pipeline.py:121](). Requests are structured via `SongRequest` and `GenerationConfig` data classes defined in `protocol.py`, which manage special token IDs, token prefixes, chain-of-thought flags, and configuration constraints [src/yue2/pipeline.py:1-15]().
For details, see [Generation Pipeline and Request Protocol](#3.1).

Sources: [src/yue2/pipeline.py:1-147](), [src/yue2/protocol.py:1-20]()

### 3.2 Model Implementations: AR, NAR and VAE
Music generation combines multiple neural architectures. `modeling_yue2.py` houses the large Autoregressive (AR) transformer responsible for predicting symbolic plans and semantic tokens. `nar.py` implements a non-autoregressive flow-matching head that models acoustic latents via ODE steps. `modeling_vae.py` provides the variational autoencoder decoder, translating latents into high-fidelity stereo waveforms, while sampling loops handle token generation [src/yue2/pipeline.py:10-15]().
For details, see [Model Implementations: AR, NAR and VAE](#3.2).

Sources: [src/yue2/pipeline.py:10-15](), [src/yue2/modeling_yue2.py:1-200](), [src/yue2/nar.py:1-150](), [src/yue2/modeling_vae.py:1-100]()

### 3.3 Tokenization and Symbolic Plans
Text input, lyrics, and symbolic notation are processed by `YuE2TextTokenizer`. ABC notation serves as an editable intermediate symbolic plan managed by `SymbolicPlan`, supporting save/load mechanisms, codec token offset transformations, and SHA-256 hash verification to guarantee reproducibility across edits [src/yue2/pipeline.py:20-64]().
For details, see [Tokenization and Symbolic Plans](#3.3).

Sources: [src/yue2/pipeline.py:20-64](), [src/yue2/tokenizer.py:1-100]()

### 3.4 Performance Backends and Memory
To manage memory budgets and accelerate generation, `fast.py` implements pluggable execution backends including torch eager mode and vLLM integration. It manages CUDA graph captures, weight quantization, AR model offloading between pipeline stages, and real-time progress reporting [src/yue2/pipeline.py:121-147]().
For details, see [Performance Backends and Memory](#3.4).

Sources: [src/yue2/pipeline.py:121-147]()

### 3.5 Artifacts, Storage and Reproducibility
`storage.py` handles model identity resolution, local caching under `models/`, and manifest verification. It tracks input/output artifacts such as `result.json` and `plan.json`, ensuring deterministic seeding and exact-plan reuse across generations [src/yue2/pipeline.py:28-42]().
For details, see [Artifacts, Storage and Reproducibility](#3.5).

Sources: [src/yue2/pipeline.py:28-42](), [src/yue2/storage.py:1-120]()

---

# Page: Generation Pipeline and Request Protocol

# Generation Pipeline and Request Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/yue2/pipeline.py](src/yue2/pipeline.py)

</details>



## Purpose and Scope

This page details the generation pipeline and request protocol for YuE2, an AR-NAR (Autoregressive - Non-Autoregressive) mixture-of-transformers system [README.md:54](). The inference pipeline is encapsulated within `YuE2Pipeline` [src/yue2/pipeline.py:121-147](), transforming style prompts, lyrics, and optional symbolic (ABC) plans into high-fidelity 48 kHz stereo songs [README.md:31,56](). We examine the staged API (`plan()` → `generate_semantic()` → `synthesize()` → `decode()`) [README.md:56](), data structures (`SongRequest`, `GenerationConfig`, `Sampling`, `SymbolicPlan`, `SemanticResult`, `SongResult`) [src/yue2/pipeline.py:19-118](), and protocol specifications (`protocol.py`) [src/yue2/pipeline.py:12]().

Sources: [README.md:31-56](), [src/yue2/pipeline.py:1-147]()

## Overview of the YuE2 Pipeline Stages

YuE2 breaks down music generation into distinct, modular stages managed by `YuE2Pipeline` [src/yue2/pipeline.py:121-147](). This staged design allows users and agentic workflows to inspect, modify, or substitute intermediate artifacts (such as the symbolic ABC plan or semantic tokens) before final acoustic synthesis.

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language & Prompt Space"]
        stylePrompt["StylePrompt"]
        lyricsText["LyricsText"]
        abcInput["OptionalABCPlan"]
    end

    subgraph YuE2PipelineExecution["YuE2Pipeline Execution Stages"]
        stagePlan["plan() -> SymbolicPlan"]
        stageSem["generate_semantic() -> SemanticTokens"]
        stageSyn["synthesize() -> AcousticLatents"]
        stageDec["decode() -> StereoAudio"]
    end

    subgraph CodeEntities["Code Entities & Modules"]
        proto["src/yue2/protocol.py"]
        pipe["src/yue2/pipeline.py"]
        arModel["modeling_yue2.py (AR)"]
        narModel["nar.py (NAR Flow-Matching)"]
        vaeModel["modeling_vae.py (VAE Decoder)"]
    end

    stylePrompt --> proto
    lyricsText --> proto
    abcInput --> proto
    proto --> stagePlan
    stagePlan --> stageSem
    stageSem --> stageSyn
    stageSyn --> stageDec

    stagePlan -.-> pipe
    stageSem -.-> arModel
    stageSyn -.-> narModel
    stageDec -.-> vaeModel
```

Sources: [README.md:31-56](), [src/yue2/pipeline.py:1-147]()

## Pipeline Stages Technical Breakdown

The `YuE2Pipeline` execution flow [src/yue2/pipeline.py:121-147]() consists of four primary operations:

1. **`plan()`**: Translates style prompts and lyrics into a structured, editable symbolic plan represented by `SymbolicPlan` [src/yue2/pipeline.py:19-38]() using ABC notation [README.md:31,56](). When `cot="full"` or `cot="melody"` is selected, the AR model generates melody and chord information [README.md:88-93](). Plans can be serialized and restored using `SymbolicPlan.save()` and `SymbolicPlan.load()` [src/yue2/pipeline.py:28-64]().
2. **`generate_semantic()`**: Consumes the symbolic plan (or raw text prompt if `cot="off"`) alongside lyrics to generate discrete semantic tokens encapsulated in `SemanticResult` via the autoregressive transformer backbone [README.md:54,88-93](), [src/yue2/pipeline.py:67-72]().
3. **`synthesize()`**: Takes the semantic tokens and applies a non-autoregressive (NAR) flow-matching head to generate continuous acoustic latents [README.md:54]().
4. **`decode()`**: Passes the acoustic latents through a Variational Autoencoder (VAE) decoder to reconstruct 48 kHz stereo audio waveforms, wrapped into a `SongResult` object supporting artifact persistence via `SongResult.save_artifacts()` [src/yue2/pipeline.py:75-118]().

```mermaid
sequenceDiagram
    participant User as "User / Client"
    participant Pipe as "YuE2Pipeline"
    participant AR as "AR Transformer"
    participant NAR as "NAR Flow-Matching"
    participant VAE as "VAE Decoder"

    User->>Pipe: pipe(**SongRequest)
    Pipe->>AR: plan() [Symbolic ABC Generation]
    AR--->Pipe: SymbolicPlan
    Pipe->>AR: generate_semantic()
    AR--->Pipe: SemanticTokens
    Pipe->>NAR: synthesize()
    NAR--->Pipe: AcousticLatents
    Pipe->>VAE: decode()
    VAE--->Pipe: StereoWaveform
    Pipe--->User: GeneratedSongArtifacts
```

Sources: [README.md:31-56](), [src/yue2/pipeline.py:19-118]()

## Request Protocol and Data Structures

The request protocol (`src/yue2/protocol.py`) [src/yue2/pipeline.py:12]() defines the schemas and data contracts required to interface with `YuE2Pipeline` [src/yue2/pipeline.py:121-147](). It standardizes inputs and configurations to ensure reproducible generation and seamless agentic integration.

### Core Protocol Components

- **`SongRequest`**: Encapsulates all user-facing inputs, including style descriptions, structured lyrics, chain-of-thought (`cot`) configuration flags (`full`, `melody`, `off`), and optional inline ABC scores [README.md:88-94](), [src/yue2/protocol.py:1]().
- **`GenerationConfig`**: Controls generation boundaries, guidance scale (`cfg_scale`), step counts for flow matching, and device placement [README.md:79-84](), [src/yue2/protocol.py:1]().
- **`Sampling`**: Manages decoding parameters such as temperature, top-k, top-p, and repetition penalties during token generation [src/yue2/pipeline.py:12]().
- **Token Prefixes & Special Token IDs**: `protocol.py` establishes reserved token ranges, special control markers (`token_prefixes`, `negative_prefix`), and codec offsets (`CODEC_OFFSET`) used by the tokenizer to separate style tags, lyrics segments, and structural ABC markers [src/yue2/pipeline.py:12]().

```mermaid
flowchart LR
    subgraph ProtocolDefinitions["src/yue2/protocol.py"]
        req["SongRequest"]
        cfg["GenerationConfig"]
        samp["Sampling"]
        tokens["SpecialTokenIDsAndPrefixes"]
    end

    subgraph PipelineExecution["YuE2Pipeline Execution"]
        init["YuE2Pipeline.__init__"]
        exec["pipeline.py"]
    end

    req --> exec
    cfg --> exec
    samp --> exec
    tokens --> exec
    init --> exec
```

Sources: [README.md:74-87](), [src/yue2/pipeline.py:1-147](), [src/yue2/protocol.py:1-12]()

## Summary of Generation Modes

Depending on the operational mode requested in `SongRequest`, the pipeline adjusts its preprocessing and generation steps:

| Chain-of-Thought Mode (`cot`) | Input Conditioning | Typical Use Case |
|--------------------------------|--------------------|------------------|
| `cot="full"` | Generates melody and chord plan automatically | Default for new song generation [README.md:88](). |
| `cot="melody"` | Uses a melody plan with free accompaniment | Recommended for zero-shot covers and score conditioning [README.md:89](). |
| `cot="off"` | Generates directly from lyrics and style tags | Fast generation without intermediate symbolic planning [README.md:90](). |

Sources: [README.md:88-92]()

---

# Page: Model Implementations: AR, NAR and VAE

# Model Implementations: AR, NAR and VAE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/yue2/modeling_vae.py](src/yue2/modeling_vae.py)
- [src/yue2/pipeline.py](src/yue2/pipeline.py)

</details>



## Purpose and Scope

This page details the core neural model implementations underlying the YuE2 inference engine. YuE2 employs an autoregressive (AR) and non-autoregressive (NAR) mixture-of-transformers architecture to handle symbolic planning, semantic token generation, and flow-matching acoustic latent synthesis, followed by a variational autoencoder (VAE) decoder to produce final 48 kHz stereo audio [README.md:54-55]().

The subsystems covered in this section include:
- **AR Transformer (`src/yue2/modeling_yue2.py`)**: Predicts the symbolic plan (ABC notation) and semantic music tokens autoregressively.
- **Flow-Matching NAR Head (`src/yue2/nar.py`)**: Generates continuous acoustic latents non-autoregressively using conditional flow matching.
- **Latent Decoder VAE (`src/yue2/modeling_vae.py`)**: Decodes acoustic latents into high-fidelity stereo audio waveforms via `OobleckDecoder`.
- **Decoding Loop (`src/yue2/sampling.py`)**: Manages token generation, temperature scaling, top-k/top-p filtering, and staged sampling execution.

Sources: [README.md:54-56](), [src/yue2/modeling_vae.py:1-210](), [src/yue2/pipeline.py:1-147]()

---

## Architecture Overview: AR-NAR Mixture-of-Transformers

The YuE2 pipeline bridges symbolic composition and audio generation through a hybrid model cascade. The data flow moves from text prompts and lyrics through the AR transformer (`modeling_yue2.py`), transitions to acoustic latents via the NAR head (`nar.py`), and concludes at the VAE decoder (`modeling_vae.py`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Prompt["StyleAndLyricsPrompt"] --> Request["SongRequestClass"]
    end
    
    subgraph "CodeEntitySpace"
        Request --> Pipeline["YuE2PipelineClass"]
        Pipeline --> AR["AR Transformer<br>src/yue2/modeling_yue2.py"]
        AR --> Plan["SymbolicPlanClass<br>src/yue2/pipeline.py"]
        AR --> Semantics["SemanticTokens"]
        Semantics --> NAR["Flow-Matching NAR Head<br>src/yue2/nar.py"]
        NAR --> Latents["AcousticLatentsTensor"]
        Latents --> VAE["OobleckDecoder<br>src/yue2/modeling_vae.py"]
        VAE --> Audio["StereoAudioWaveform"]
    end
```

Sources: [README.md:51-56](), [src/yue2/pipeline.py:20-120](), [src/yue2/modeling_vae.py:208-210]()

---

## AR Transformer and Pipeline Orchestration (`modeling_yue2.py`, `pipeline.py`)

The Autoregressive (AR) transformer serves as the primary backbone of YuE2. It processes textual prompts, structured lyrics, and optional symbolic melody inputs to generate both the intermediate editable musical plan in ABC notation and discrete semantic tokens, coordinated via `YuE2Pipeline` and `SymbolicPlan`.

### Key Responsibilities
- **Symbolic Planning (`cot="full"` / `cot="melody"` mode)**: Generates chord progressions and melodic structures as explicit text tokens before audio token realization. Managed by `SymbolicPlan.save()` and `SymbolicPlan.load()` [src/yue2/pipeline.py:20-64]().
- **Semantic Token Prediction**: Autoregressively produces high-level semantic tokens that encapsulate musical phrasing, rhythm, and vocal contours using `generate_tokens()` [src/yue2/pipeline.py:15]().
- **Pipeline Execution**: `YuE2Pipeline` sets up device contexts, precision settings (`torch.set_float32_matmul_precision`), and orchestrates pipeline steps [src/yue2/pipeline.py:121-147]().

```mermaid
graph LR
    subgraph "ARProcessing"
        Tokens["InputTokenIDs"] --> Emb["EmbeddingAndPositionalEncoding"]
        Emb --> Blocks["TransformerBlocks<br>src/yue2/modeling_yue2.py"]
        Blocks --> Head["LMOutputHead"]
        Head --> NextTokens["PredictedNextTokens"]
    end
```

Sources: [src/yue2/pipeline.py:1-147](), [src/yue2/modeling_vae.py:1-10]()

---

## Flow-Matching NAR Head (`src/yue2/nar.py`)

Once the AR transformer generates the semantic token sequence, the Non-Autoregressive (NAR) flow-matching head takes over to synthesize continuous acoustic latents.

### Key Responsibilities
- **Flow-Matching ODE**: Solves ordinary differential equations (ODEs) conditioned on semantic tokens to map noise to high-resolution acoustic latents.
- **Acoustic Detail Expansion**: Fills in fine-grained spectral and timbral details required for expressive vocal and instrumental performance.

```mermaid
graph LR
    subgraph "NARFlowMatching"
        SemTokens["SemanticTokens"] --> Condition["ConditioningEncoder"]
        Noise["GaussianNoise"] --> ODE["FlowMatchingODESolver<br>src/yue2/nar.py"]
        Condition --> ODE
        ODE --> Latents["AcousticLatents"]
    end
```

Sources: [README.md:54-56]()

---

## Latent Decoder VAE (`src/yue2/modeling_vae.py`)

The Variational Autoencoder (VAE) latent decoder converts continuous acoustic latents into time-domain audio waveforms. The architecture uses weight-normalized 1D convolutions (`WNConv1d`, `WNConvTranspose1d`), `SnakeBeta` activation functions, and `DecoderBlock` modules [src/yue2/modeling_vae.py:26-154]().

### Key Responsibilities
- **Latent Upsampling & Decoding**: Translates compressed acoustic latent representations into high-frequency multi-channel audio frames via `OobleckDecoder` [src/yue2/modeling_vae.py:208-210]().
- **Residual Unit Processing**: Applies dilated convolutions within `ResidualUnit` blocks with activation checkpointing for memory efficiency [src/yue2/modeling_vae.py:82-111]().

```mermaid
graph TD
    subgraph "CodeEntitySpaceVAE"
        LatentIn["AcousticLatentsTensor"] --> Decoder["OobleckDecoder<br>src/yue2/modeling_vae.py"]
        Decoder --> Block["DecoderBlock<br>src/yue2/modeling_vae.py"]
        Block --> Res["ResidualUnit<br>src/yue2/modeling_vae.py"]
        Res --> Act["SnakeBeta<br>src/yue2/modeling_vae.py"]
        Act --> Transpose["WNConvTranspose1d"]
        Transpose --> AudioOut["StereoAudioWaveform"]
    end
```

Sources: [src/yue2/modeling_vae.py:1-210]()

---

## Decoding and Sampling Loop (`src/yue2/sampling.py`)

The sampling module orchestrates generation loops for both the AR transformer and the NAR head, implementing control logic for decoding strategies.

### Key Responsibilities
- **Token Filtering**: Implements temperature scaling, top-k, and top-p (nucleus) filtering during autoregressive generation.
- **Staged Execution Coordination**: Manages the handoff between plan generation, semantic generation, synthesis, and VAE decoding phases [src/yue2/pipeline.py:15]().

```mermaid
graph TD
    subgraph "SamplingControlFlow"
        Start["InitializeGenerationRequest"] --> ARLoop["AR Token Generation Loop<br>src/yue2/sampling.py"]
        ARLoop --> CheckStop["CheckEOSOrLengthLimits"]
        CheckStop -- "Continue" --> ARLoop
        CheckStop -- "Complete" --> NARHandoff["HandoffToFlowMatchingNAR"]
        NARHandoff --> VAEDecode["VAEWaveformSynthesis"]
        VAEDecode --> Finished["ArtifactSerialization"]
    end
```

Sources: [README.md:54-56](), [src/yue2/pipeline.py:15]()

---

# Page: Tokenization and Symbolic Plans

# Tokenization and Symbolic Plans

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/yue2/storage.py](src/yue2/storage.py)
- [tests/test_text_encoding.py](tests/test_text_encoding.py)

</details>



## Purpose and Scope

This section covers the tokenization infrastructure and symbolic planning mechanisms in YuE2. Specifically, it examines `YuE2TextTokenizer`, codec token offsets, the use of ABC notation as an editable intermediate representation, and the `SymbolicPlan` class responsible for serialization, deserialization, and cryptographic hash verification. These components bridge natural language inputs (style prompts and lyrics) with the autoregressive (AR) and non-autoregressive (NAR) generation backbones while ensuring robust UTF-8 handling for international text and musical annotations [src/yue2/storage.py:1-31](), [tests/test_text_encoding.py:1-36]().

---

## 1. YuE2TextTokenizer and Codec Token Offsets

YuE2 utilizes a specialized text tokenizer (`YuE2TextTokenizer`) that coordinates text sub-word tokenization alongside specialized audio codec token spaces. Audio codec tokens (derived from neural audio codecs or vector quantizers) are shifted by fixed codebook offsets to prevent collisions with standard text vocabulary indices. Furthermore, to prevent platform-dependent encoding bugs (such as Windows `cp1252`), all text I/O and token sequence serializations explicitly enforce UTF-8 encoding [tests/test_text_encoding.py:1-7]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        StylePrompt["StylePrompt String"]
        LyricsText["SongRequest lyrics"]
    end

    subgraph "CodeEntitySpace"
        Tokenizer["YuE2TextTokenizer"]
        TokenPrefixes["token_prefixes()"]
        TokenSequence["Unified Token IDs"]
    end

    StylePrompt --> Tokenizer
    LyricsText --> Tokenizer
    Tokenizer --> TokenPrefixes
    TokenPrefixes --> TokenSequence

    style Tokenizer fill:none,stroke:#000,stroke-width:2px
    style TokenPrefixes fill:none,stroke:#000,stroke-width:2px
    style TokenSequence fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Bridging natural language prompts to token IDs via `YuE2TextTokenizer` and `token_prefixes`.*

Sources: [tests/test_text_encoding.py:1-36](), [src/yue2/storage.py:1-40]()

---

## 2. ABC Notation as an Editable Intermediate

Rather than generating raw audio tokens blindly from text, YuE2 introduces an editable symbolic intermediate layer using ABC notation. During the planning stage, the model autoregressively generates an ABC score containing melody, chords, and structural markers [tests/test_text_encoding.py:23-28]().

```mermaid
sequenceDiagram
    participant User as "User / Agent"
    participant Request as "SongRequest"
    participant Tokenizer as "Tokenizer"
    participant Plan as "SymbolicPlan"

    User->>Request: "SongRequest(style, lyrics, abc)"
    Request->>Tokenizer: "Encode text & score components"
    Tokenizer->>Plan: "SymbolicPlan(request, score, ids, prefixes)"
    Plan->>User: "Editable ABC score file (.abc)"
```
*Figure 2: Data flow for constructing the editable ABC symbolic plan from a `SongRequest`.*

Sources: [tests/test_text_encoding.py:23-65]()

---

## 3. SymbolicPlan Structure, Save/Load, and Non-ASCII Round-Trips

The `SymbolicPlan` class encapsulates the ABC notation, generation configuration, token IDs, and token prefixes. To support multilingual lyrics and international character sets (such as Mandarin or accented European characters) without mojibake, plan serialization (`SymbolicPlan.save`) and deserialization (`SymbolicPlan.load`) operate via explicit UTF-8 encoding [tests/test_text_encoding.py:59-65]().

```mermaid
classDiagram
    class SymbolicPlan {
        +SongRequest request
        +str abc_content
        +list token_ids
        +list prefixes
        +save(directory: Path)
        +load(directory: Path)
    }

    class SongRequest {
        +str style
        +str lyrics
        +str abc
    }

    class StorageUtils {
        +write_json(path: Path, value: dict)
        +sha256_file(path: Path)
    }

    SymbolicPlan --> SongRequest : "contains"
    SymbolicPlan --> StorageUtils : "serializes via"
```
*Bridge Diagram: Linking `SymbolicPlan` and `SongRequest` code entities to storage utility functions.*

Sources: [tests/test_text_encoding.py:59-65](), [src/yue2/storage.py:24-31]()

---

## 4. Verification, Storage, and Integrity Flow

When a symbolic plan or result artifact is stored or loaded, content identity and integrity are verified using SHA-256 hashing and atomic file writes via `src/yue2/storage.py` [src/yue2/storage.py:11-31]().

```mermaid
flowchart LR
    subgraph "CodeEntitySpace"
        Write["write_json() / plan.save()"] --> Temp["Create .tmp PID file"]
        Temp --> Replace["os.path.replace()"]
        Replace --> Verify["verify_result() / sha256_file()"]
        Verify --> Check{"Match Expected Hash?"}
        Check -- Yes --> Success["Artifact Validated"]
        Check -- No --> Fail["Raise ValueError"]
    end

    style Write fill:none,stroke:#000,stroke-width:2px
    style Replace fill:none,stroke:#000,stroke-width:2px
    style Verify fill:none,stroke:#000,stroke-width:2px
```
*Figure 3: Atomic write and SHA-256 hash verification workflow.*

Sources: [src/yue2/storage.py:11-31](), [src/yue2/storage.py:132-145]()

---

# Page: Performance Backends and Memory

# Performance Backends and Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/yue2/fast.py](src/yue2/fast.py)

</details>



## Purpose and Scope

This page covers the performance execution backends, memory management strategies, and optimization subsystems in YuE2. It details how the inference pipeline interfaces with standard PyTorch (`torch-eager`) and high-throughput serving runtimes via `src/yue2/fast.py`, implements checkpoint derivation for vLLM, manages autoregressive (AR) offloading, enforces GPU memory budgets, and provides progress reporting during generation stages.

---

## 1. Execution Backends and Integration

YuE2 supports multiple execution backends to balance eager-mode flexibility with high-throughput serving performance. The core inference orchestrator interacts with these backends to execute the AR transformer, NAR flow-matching head, and VAE decoder.

- **`torch-eager`**: The default fallback backend utilizing standard PyTorch operators. It provides maximum compatibility across hardware configurations and supports dynamic shape execution during symbolic planning and semantic token generation.
- **`vllm`**: An optional high-performance serving backend enabled via `src/yue2/fast.py` [src/yue2/fast.py:1-7]. Base imports never require `vllm` or `triton` [src/yue2/fast.py:1-2], allowing standard eager execution without heavy dependencies. When active, it manages an independent subprocess worker to retain its engine between ABC and semantic generation, closing the process group before NAR/VAE execution [src/yue2/fast.py:3-6].

```mermaid
graph TD
    sub5["User Request / YuE2Pipeline"] --> sub6["Backend Dispatcher"]
    sub6 --> sub7["TorchEagerBackend"]
    sub6 --> sub8["VLLMBackend src/yue2/fast.py"]
    sub7 --> sub9["PyTorch Operators torch-eager"]
    sub8 --> sub10["WindowedPenalty src/yue2/fast.py"]
    
    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 1: Natural Language Space to Code Entity Space mapping for backend dispatch in src/yue2/fast.py.*

Sources: `src/yue2/fast.py:1-7`, `pyproject.toml:14-26`

---

## 2. Memory Optimization: CUDA Graph Capture, Quantization, and KV Caching

To minimize kernel launch overhead and reduce memory footprint during repetitive token generation steps, YuE2 incorporates hardware-level optimizations:

- **CUDA Graph Capture**: Fixed-shape token generation steps can be captured into CUDA graphs, eliminating CPU-to-GPU dispatch latency for the autoregressive decoding loop.
- **KV Cache Budget Calculation**: Memory for attention key-value caches is dynamically estimated using `kv_cache_bytes()` in `src/yue2/fast.py`, taking into account hidden layers, key-value heads, head dimension, and sequence block sizes (`block_size=16`) [src/yue2/fast.py:109-111].
- **Custom Triton Logits Processing**: Advanced decoding features include the `WindowedPenalty` class and its associated Triton kernel `penalty_kernel`, which efficiently applies windowed token penalties directly on GPU memory [src/yue2/fast.py:123-143].

```mermaid
graph TD
    sub17["kv_cache_bytes src/yue2/fast.py"] --> sub18["Compute Sequence Blocks"]
    sub18 --> sub19["Calculate Layer & Head Dimensions"]
    sub19 --> sub20["Allocate KV Cache Memory"]
    sub21["penalty_kernel src/yue2/fast.py"] --> sub22["WindowedPenalty src/yue2/fast.py"]
    sub22 --> sub23["Triton Logits Processing"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 2: Memory optimization and Triton kernel integration flow.*

Sources: `src/yue2/fast.py:109-143`

---

## 3. Autoregressive (AR) Checkpoint Derivation, Offloading, and Memory Budgets

Because YuE2 combines an AR Mixture-of-Transformers backbone with NAR flow-matching heads and a VAE latent decoder, peak VRAM consumption can exceed standard single-GPU limits if all modules remain resident simultaneously.

- **AR Checkpoint Derivation**: The standard Qwen3 AR subset is derived from the full MoT checkpoint into a content-addressed cache via `derive_ar_checkpoint()` [src/yue2/fast.py:3-5, 57-106]. It uses file locking (`fcntl.flock`) to prevent simultaneous writer collisions on Linux systems, validates sha256 checksums of extracted tensors (`model.safetensors`, `config.json`), and maps model configurations via `qwen_config()` [src/yue2/fast.py:45-106].
- **AR Offloading**: The pipeline manages module lifecycle states by offloading inactive components (such as transferring the heavy AR backbone or MERT/SheetSage encoders) to CPU memory when transitioning between planning, semantic token generation, synthesis, and VAE decoding stages (`close_vllm()`) [src/yue2/fast.py:5-6].
- **Memory Budgets**: Execution enforces strict allocation limits, utilizing helper utilities to coordinate device placement and tensor sharding where applicable.

```mermaid
graph TD
    sub11["derive_ar_checkpoint src/yue2/fast.py"] --> sub12["Extract AR Tensors ar_keys"]
    sub12 --> sub13["Validate sha256 Manifest"]
    sub13 --> sub14{"Cache Exists?"}
    sub14 -->|Yes| sub15["Load Derived Checkpoint"]
    sub14 -->|No| sub16["Atomically Write temp Directory"]
    sub16 --> sub17["close_vllm Release Process Group"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 3: AR Checkpoint derivation and process lifecycle management.*

Sources: `src/yue2/fast.py:3-106`

---

## 4. Progress Reporting and Monitoring

During long-running generation tasks—such as multi-stage Chain-of-Thought (CoT) planning, semantic token prediction, and flow-matching ODE sampling—the inference engine emits progress updates.

- **Status Hooks**: The runtime hooks into sampling loops to report token generation progress, ODE solver step counts, and artifact serialization status.
- **Integration with CLI and API**: Progress indicators provide feedback to both programmatic Python API consumers and CLI wrapper scripts.

Sources: `src/yue2/fast.py:1-7`, `src/yue2/protocol.py:1-30`

---

# Page: Artifacts, Storage and Reproducibility

# Artifacts, Storage and Reproducibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/yue2/storage.py](src/yue2/storage.py)

</details>



## Purpose and Scope
This section details the artifact management, persistent storage structures, model identity resolution, hash manifests, verification procedures, and atomic file operations implemented in `src/yue2/storage.py` [src/yue2/storage.py:1-149](). The storage subsystem guarantees reproducibility across execution environments by serializing generation plans, semantic tokens, acoustic latents, configuration metadata, and raw weights into standardized, cryptographically verified bundles.

Sources: [src/yue2/storage.py:1-149]()

---

## Model Identity and Hash Manifests
YuE2 tracks model checkpoints through strict revision pinning, explicit allow-lists, and hash manifests [src/yue2/storage.py:34-40,106-123](). When loading weights via `resolve_model`, the storage layer interfaces with Hugging Face Hub or local paths, restricting downloaded or accessed files to a defined set of public model files (`MODEL_FILES`) and specific license notices (`MODEL_LICENSES`) [src/yue2/storage.py:34-55]().

The function `model_identity(path, verify=True)` scans safetensors shards, computes SHA-256 digests via `sha256_file`, and compares them against `weights_manifest.json` to prevent drift between local caches and remote repositories [src/yue2/storage.py:11-16,106-123]().

```mermaid
graph TD
    sub1["User Call"] --> A["resolve_model(model, revision, ...)"]
    A --> B["snapshot_download(allow_patterns=MODEL_FILES)"]
    B --> C["model_identity(path, verify=True)"]
    C --> D["sha256_file(file)"]
    D --> E["weights_manifest.json"]
    E --> F["Validated Weights & Config"]

    sub "Code Entities"
    style sub fill:none,stroke:none
```
*Figure 1: Model Resolution and Hash Verification Flow mapping `resolve_model` and `model_identity` execution.*

Sources: [src/yue2/storage.py:11-55,106-123]()

---

## Artifact Structures and Atomic Writing
Generated outputs and intermediate representations are serialized using atomic file patterns to prevent partial writes. The `write_json(path, value)` helper serializes dictionaries to JSON, writes them to a temporary file in the same directory (`.pid.tmp`), and uses `os.replace` for atomic replacement [src/yue2/storage.py:24-30]().

Additionally, `copy_model_files(source, destination)` exports a model to an empty directory with strict file boundaries, copying verified model architectures, generation configs, licenses, and generating a new `weights_manifest.json` [src/yue2/storage.py:58-104](). The utility `collect_hashes(directory)` recursively indexes all generated assets and calculates their byte sizes and SHA-256 hashes [src/yue2/storage.py:126-129]().

```mermaid
graph TD
    sub2["Pipeline Output"] --> A["write_json(path, value)"]
    A --> B["Path.with_name(path.name + .pid.tmp)"]
    B --> C["os.replace(temporary, path)"]
    C --> D["Persistent Artifact Storage"]
    D --> E["collect_hashes(directory)"]
    E --> F["Directory Hash Manifest"]

    sub "Code Entities"
    style sub fill:none,stroke:none
```
*Figure 2: Atomic Serialization and Hashing Data Flow utilizing `write_json` and `collect_hashes`.*

Sources: [src/yue2/storage.py:24-30,58-104,126-129]()

---

## Result Verification and Integrity
To verify output completeness and state consistency, `verify_result(directory, expected_identity=None)` inspects completed generation directories [src/yue2/storage.py:132-145](). It reads `result.json`, ensures the execution status is marked complete, validates the optional model/request identity hash, and checks for the presence of required output artifacts (`audio.flac`, `prefix.npy`, `semantic.npy`, `latent.npy`, `request.json`, `config.json`) [src/yue2/storage.py:134-142](). It also guards against path traversal vulnerabilities by confirming that all artifact paths remain safely relative to the target directory [src/yue2/storage.py:143-145]().

Sources: [src/yue2/storage.py:132-145]()

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [assets/wechat-yue2-group.png](assets/wechat-yue2-group.png)
- [docs/sheetsage2_technical_report.pdf](docs/sheetsage2_technical_report.pdf)
- [docs/technical_report.pdf](docs/technical_report.pdf)

</details>



This page serves as a high-level practical guide for users operating the YuE2 system. It covers command-line execution, Python API integration, generation modes, prompt engineering principles, and score editing workflows. 

For deep technical details, parameter configurations, and comprehensive code walkthroughs, please refer to the child pages:
- [CLI and Python API](#4.1)
- [Generation Modes (cot: full / melody / off)](#4.2)
- [Prompt Engineering: Style and Lyrics](#4.3)
- [Examples and Score Editing](#4.4)

Sources: [README.md:74-95](), [skills/yue2-music/SKILL.md:11-30]()

---

## 4.1. CLI and Python API

YuE2 exposes both a command-line interface via console scripts and a structured Python API centered around `YuE2Pipeline` [README.md:79-86](). Users can initiate generation tasks directly using JSON request files or integrate pipeline stages programmatically within Python scripts.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLIReq["CLI Request JSON\n(e.g., song.json)"]
        PyCode["Python Script API\n(YuE2Pipeline)"]
    end
    
    subgraph "CodeEntitySpace"
        CLIEntry["src/yue2/cli.py\n(yue2 console script)"]
        PipelineClass["src/yue2/pipeline.py\n(YuE2Pipeline.from_pretrained)"]
        SongReq["src/yue2/protocol.py\n(SongRequest / GenerationConfig)"]
    end
    
    CLIReq --> CLIEntry
    PyCode --> PipelineClass
    CLIEntry --> SongReq
    PipelineClass --> SongReq
```

For complete documentation on subcommands, the `doctor` utility, request JSON fields, and advanced pipeline orchestration, see [CLI and Python API](#4.1).

Sources: [README.md:77-86](), [skills/yue2-music/SKILL.md:61-75]()

---

## 4.2. Generation Modes (cot: full / melody / off)

YuE2 supports distinct chain-of-thought (CoT) and direct generation modes to handle symbolic planning, melody conditioning, and unguided rendering [README.md:88-94](). 

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ModeFull["Editable Melody & Chords\n(cot=full)"]
        ModeMelody["Melody Conditioned\n(cot=melody)"]
        ModeOff["Direct Generation\n(cot=off)"]
    end
    
    subgraph "CodeEntitySpace"
        PlanStage["YuE2Pipeline.plan()\n(modeling_yue2.py)"]
        SemStage["YuE2Pipeline.generate_semantic()\n(sampling.py)"]
        SynthStage["YuE2Pipeline.synthesize()\n(nar.py flow matching)"]
    end
    
    ModeFull --> PlanStage
    ModeMelody --> SemStage
    ModeOff --> SynthStage
```

For guidelines on selecting generation modes, adjusting guidance scales, and handling configuration parameters, see [Generation Modes (cot: full / melody / off)](#4.2).

Sources: [README.md:88-96](), [skills/yue2-music/SKILL.md:13-21]()

---

## 4.3. Prompt Engineering: Style and Lyrics

Effective music generation relies on well-structured style prompts and properly tagged lyric sections [README.md:210-233](). Style prompts describe genre, instruments, mood, gender, and timbre, while lyrics utilize section headers like `[verse]` and `[chorus]` separated by double newlines [README.md:222-233]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        StylePrompt["Style Tags\n(genre, instrumentation, timbre)"]
        LyricsText["Structured Lyrics\n([verse], [chorus], [bridge])"]
    end
    
    subgraph "CodeEntitySpace"
        TokenTokenizer["src/yue2/tokenizer.py\n(YuE2TextTokenizer)"]
        ProtoValidation["src/yue2/protocol.py\n(SongRequest schema)"]
    end
    
    StylePrompt --> TokenTokenizer
    LyricsText --> TokenTokenizer
    TokenTokenizer --> ProtoValidation
```

For detailed prompt construction templates, constraints, and adherence to request schemas, see [Prompt Engineering: Style and Lyrics](#4.3).

Sources: [README.md:210-233](), [skills/yue2-music/SKILL.md:55-60]()

---

## 4.4. Examples and Score Editing

The `examples/` directory provides sample files such as `song.json`, `score.abc`, `melody.abc`, and `score-jazz.abc` that demonstrate end-to-end usage [README.md:81](). Users can inspect ABC notation files, perform zero-shot covers using `SheetSage2`, and execute score-editing workflows [README.md:97-116]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ABCScore["Editable ABC Score\n(score.abc / melody.abc)"]
        CoverAudio["Source Recording\n(reference.wav)"]
    end
    
    subgraph "CodeEntitySpace"
        ABCTools["skills/yue2-music/scripts/abc_tools.py\n(inspect / compare / strip-chords)"]
        TranscribeScript["skills/yue2-music/scripts/transcribe.py\n(SheetSage2 integration)"]
        GenScript["examples/generate.py\n(Pipeline execution)"]
    end
    
    ABCScore --> ABCTools
    CoverAudio --> TranscribeScript
    TranscribeScript --> GenScript
    ABCTools --> GenScript
```

For workflows covering ABC modifications, chord stripping, audio transcription, and zero-shot covers, see [Examples and Score Editing](#4.4).

Sources: [README.md:97-118](), [skills/yue2-music/SKILL.md:76-128]()

---

# Page: CLI and Python API

# CLI and Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/yue2/cli.py](src/yue2/cli.py)
- [tests/test_cli_batch.py](tests/test_cli_batch.py)

</details>



## Purpose and Scope
This page covers the user-facing interfaces of the YuE2 inference package: the `yue2` console script CLI (`src/yue2/cli.py`), its subcommands including the diagnostic `doctor` utility, request JSON schema fields, batch processing logic, and the programmatic Python API centered around `YuE2Pipeline.from_pretrained` and its staged execution methods.

---

## 1. The `yue2` Console Script and CLI Subcommands

The console script entry point is registered in `pyproject.toml` under `[project.scripts]`:

```toml
yue2 = "yue2.cli:main"
```
`[pyproject.toml:33-35]()`

The `yue2` CLI delegates execution to subcommands defined in `cli.py` (`doctor`, `generate`, and `batch`). These subcommands share default configurations, model path resolution, and artifact logging protocols.

```mermaid
graph TD
    CLIInvocation["CLIConsoleScript yue2"] --> Main["src/yue2/cli:main"]
    Main --> SubcommandRouter["cli.py Subcommands"]
    SubcommandRouter --> DoctorCmd["cli.py:doctor()"]
    SubcommandRouter --> GenerateCmd["cli.py:generate()"]
    SubcommandRouter --> BatchCmd["cli.py:batch()"]
    DoctorCmd --> DepCheck["Environment & Checkpoint Diagnostics"]
    GenerateCmd --> PipeExec["YuE2Pipeline Execution"]
    BatchCmd --> JsonlReader["Batch JSONL Processing"]
```
*Figure 1: CLI execution and subcommand routing bridging user commands to code entities.*

Sources: `[pyproject.toml:33-35]`, `[src/yue2/cli.py:1-146]()`

### Subcommand Implementation Details
- **`doctor` (`[src/yue2/cli.py:60-87]()`)**: Inspects package version availability (`torch`, `transformers`, `huggingface-hub`, `safetensors`, `tiktoken`, `soundfile`), queries CUDA device properties and compute capabilities, checks MPS availability, and optionally verifies model checkpoint hashes via `model_identity` when `--verify-hashes` is specified.
- **`generate` (`[src/yue2/cli.py:89-142]()`)**: Loads generation requests from JSON files or CLI arguments, handles pipeline initialization via `get_pipe(args)`, checks resume conditions (`--resume`), and executes either planning or full generation, writing failure receipts (`failure.json`) on exceptions.
- **`batch` (`[src/yue2/cli.py:144-146]()`)**: Iterates over batch request streams. Individual request preflight or generation failures are caught and recorded to permit remaining songs in a batch to run, generating a summary receipt (`batch.json`) (`[tests/test_cli_batch.py:1-61]()`).

Sources: `[src/yue2/cli.py:60-146]`, `[tests/test_cli_batch.py:1-62]`

---

## 2. Request JSON Structure and Generation Parameters

Generation requests can be supplied via JSON files or passed as individual keyword arguments. The request schema governs how style prompts, lyrics, chain-of-thought planning modes, and symbolic plans interact.

The `request_kwargs` function (`[src/yue2/cli.py:40-57]`) validates payload fields against allowed keys and metadata:

| Field | Type | Description |
| :--- | :--- | :--- |
| `style` / `tags` | string | Natural language string describing genre, instrumentation, tempo, and vocal timbre (`[src/yue2/cli.py:41]()`). |
| `lyrics` | string | Structured text or lyrics with structural markers (`[src/yue2/cli.py:41]()`). |
| `cot` | string | Chain-of-thought planning mode (`"full"`, `"melody"`, or `"off"`) (`[src/yue2/cli.py:41]()`). |
| `abc` / `abc_path` | string / path | Optional editable symbolic plan in ABC notation; mutually exclusive (`[src/yue2/cli.py:41-50]()`). |
| `seed` | int | Integer for deterministic pseudo-random number generation (`[src/yue2/cli.py:41]()`). |
| `cfg_scale` | float | Guidance scale parameter for generation (`[src/yue2/cli.py:41]()`). |
| `id` | string | Song identifier used for output directory naming (`[src/yue2/cli.py:41]()`). |
| `abc_sampling` / `semantic_sampling` | dict | Advanced sampling hyperparameters (`[src/yue2/cli.py:41]()`). |

Sources: `[src/yue2/cli.py:40-57]`

---

## 3. Python API: `YuE2Pipeline.from_pretrained` and Staged Execution

The programmatic Python API provides high-level convenience methods as well as granular control over each stage of the generation pipeline (`plan` -> `generate_semantic` -> `synthesize` -> `decode`).

```mermaid
graph TD
    UserScript["UserPythonScript"] --> InitAPI["YuE2Pipeline.from_pretrained"]
    InitAPI --> PlanStage["YuE2Pipeline:plan"]
    PlanStage --> SemanticStage["YuE2Pipeline:generate_semantic"]
    SemanticStage --> SynthStage["YuE2Pipeline:synthesize"]
    SynthStage --> DecodeStage["YuE2Pipeline:decode"]
    DecodeStage --> SaveMethod["SongResult:save_artifacts"]
```
*Figure 2: Python API pipeline architecture mapping high-level user code to pipeline classes and methods.*

### Context Management and Initialization
Pipelines are instantiated using `YuE2Pipeline.from_pretrained`, which handles model weight resolution from local directories or Hugging Face repositories, revision pinning, device placement, memory budgeting, and backend selection (`[src/yue2/cli.py:27-38]()`).

```python
with YuE2Pipeline.from_pretrained("m-a-p/YuE2-3B", device="cuda") as pipe:
    song = pipe(**request)
    song.save_artifacts("outputs/my-song")
```
`[src/yue2/cli.py:27-38]()`, `[src/yue2/pipeline.py]()`

### Granular Staged Execution
For advanced workflows such as zero-shot covers or plan editing, execution can be broken down into discrete programmatic steps:
1. **Planning (`plan()`)**: Generates or processes the symbolic ABC plan from the request.
2. **Semantic Generation (`generate_semantic()`)**: Autoregressively predicts semantic tokens conditioned on the plan and lyrics.
3. **Synthesis (`synthesize()`)**: Generates acoustic latents using flow matching.
4. **Decoding (`decode()`)**: Decodes acoustic latents through the VAE to produce 48 kHz stereo audio.

Sources: `[src/yue2/cli.py:27-38]`, `[src/yue2/pipeline.py]()`

---

# Page: Generation Modes (cot: full / melody / off)

# Generation Modes (cot: full / melody / off)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [assets/wechat-yue2-group.png](assets/wechat-yue2-group.png)
- [docs/sheetsage2_technical_report.pdf](docs/sheetsage2_technical_report.pdf)
- [docs/technical_report.pdf](docs/technical_report.pdf)
- [src/yue2/cli.py](src/yue2/cli.py)
- [tests/test_cli_batch.py](tests/test_cli_batch.py)

</details>



## Purpose and Scope

This page details the generation modes (`cot="full"`, `cot="melody"`, and `cot="off"`) in YuE2. It covers the chain-of-thought (CoT) symbolic planning process, how musical constraints are passed via ABC notation, configuration of guidance and sampling parameters (`cfg_scale`), and decision criteria for selecting the appropriate mode during song creation, covering, or editing.

Sources: [src/yue2/cli.py:40-57]()

---

## 1. Overview of YuE2 Generation Modes

YuE2 separates music generation into symbolic planning and acoustic realization stages. The chain-of-thought (`cot`) parameter controls how the autoregressive-non-autoregressive (AR-NAR) Mixture-of-Transformers backbone processes style tags and lyrics into musical structures.

The three available modes are:
- **`cot="full"`**: Generates or accepts a complete melody-and-chord plan in ABC notation before semantic tokenization and acoustic synthesis [src/yue2/cli.py:53-54]().
- **`cot="melody"`**: Uses a melody-only plan combined with free accompaniment generation, typically used for zero-shot covers or style transfers [src/yue2/cli.py:53-54]().
- **`cot="off"`**: Bypasses symbolic planning entirely, generating semantic tokens directly from style prompts and lyrics [src/yue2/cli.py:53-54]().

### Natural Language Space to Code Entity Space: Mode Routing

The following diagram maps user intent and natural language inputs to the underlying Python classes and pipeline methods handling each mode.

```mermaid
flowchart TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        StylePrompt["Style Prompts & Lyrics"]
        ScoreInput["Editable ABC Score / Cover Audio"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        Request["SongRequest / GenerationConfig"]
        Pipeline["YuE2Pipeline"]
        PlanMethod["YuE2Pipeline.plan()"]
        GenMethod["YuE2Pipeline.generate_semantic()"]
        SynthMethod["YuE2Pipeline.synthesize()"]
        DecodeMethod["YuE2Pipeline.decode()"]
    end

    StylePrompt --> Request
    ScoreInput --> Request
    Request --> Pipeline
    Pipeline -->|cot=full| PlanMethod
    Pipeline -->|cot=melody| PlanMethod
    Pipeline -->|cot=off| GenMethod
    PlanMethod --> GenMethod
    GenMethod --> SynthMethod
    SynthMethod --> DecodeMethod

    classDef plainbox fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class NaturalLanguageSpace,CodeEntitySpace,StylePrompt,ScoreInput,Request,Pipeline,PlanMethod,GenMethod,SynthMethod,DecodeMethod plainbox;
```

Sources: [src/yue2/cli.py:40-57]()

---

## 2. Mode Mechanics and Data Flow

Each `cot` setting alters the sequence of transformations inside the pipeline.

### Natural Language Space to Code Entity Space: Pipeline Execution Flow

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        UserInput["Style, Lyrics & Optional ABC"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        ReqFunc["cli.request_kwargs()"]
        SongReq["protocol.SongRequest"]
        PipeCall["YuE2Pipeline.__call__()"]
        PlanCall["YuE2Pipeline.plan()"]
    end

    UserInput --> ReqFunc
    ReqFunc --> SongReq
    SongReq --> PipeCall
    SongReq --> PlanCall

    classDef plainbox fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class NaturalLanguageSpace,CodeEntitySpace,UserInput,ReqFunc,SongReq,PipeCall,PlanCall plainbox;
```

Sources: [src/yue2/cli.py:40-57](), [src/yue2/cli.py:125-135]()

- **`cot="full"` Pipeline Execution**: The model first generates an ABC score containing both melody and harmony (chords). This score can be inspected, edited by users or agents, and re-submitted via `abc_path` or CLI flags [src/yue2/cli.py:40-50]().
- **`cot="melody"` Pipeline Execution**: The system utilizes a melody line while stripping chord symbols, allowing the arrangement engine to synthesize fresh accompaniment matching the new target style [src/yue2/cli.py:40-57]().
- **`cot="off"` Pipeline Execution**: Omits intermediate symbolic representations. The transformer generates semantic tokens directly from text tokens, trading editability for speed [src/yue2/cli.py:53-54]().

Sources: [src/yue2/cli.py:40-57](), [src/yue2/cli.py:125-135]()

---

## 3. Guidance and Sampling Parameters

When executing generation across different `cot` modes, decoding behavior is governed by parameters configured in `GenerationConfig` and sampling utilities:

- **Classifier-Free Guidance (`cfg_scale`)**: Controls adherence to style prompts and symbolic constraints. Default configuration values vary by mode (e.g., `1.0` for full/melody, `1.01` for off) [src/yue2/cli.py:77]().
- **Repetition Penalty**: Prevents looping in autoregressive planning stages.
- **Temperature and Top-P/Top-K**: Modulates sampling stochasticity during semantic token prediction and NAR flow matching steps [src/yue2/cli.py:41]().

Sources: [src/yue2/cli.py:41](), [src/yue2/cli.py:77]()

---

## 4. When to Use Each Mode

| Feature / Goal | `cot="full"` | `cot="melody"` | `cot="off"` |
|----------------|----------------|----------------|----------------|
| **Primary Input** | Style, lyrics, optional ABC | Style, lyrics, chord-free ABC | Style and lyrics only |
| **Symbolic Plan** | Melody + Chords (Editable) | Melody only (Chords stripped) | None |
| **Recommended Use Case** | Original compositions requiring precise harmonic and melodic control | Zero-shot covers, transferring melodies to new styles | Rapid prototyping, exploring diverse creative variations without structure constraints |
| **Editability** | High (Full score manipulation) | Medium (Melody contour preserved, new arrangement) | None (Black-box generation) |

Sources: [src/yue2/cli.py:40-57](), [src/yue2/cli.py:77]()

---

# Page: Prompt Engineering: Style and Lyrics

# Prompt Engineering: Style and Lyrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [assets/wechat-yue2-group.png](assets/wechat-yue2-group.png)
- [docs/sheetsage2_technical_report.pdf](docs/sheetsage2_technical_report.pdf)
- [docs/technical_report.pdf](docs/technical_report.pdf)
- [tests/test_skill_requests.py](tests/test_skill_requests.py)

</details>



This page details the construction of style prompts and structured lyrics for the YuE2 generation pipeline, adhering to `docs/generation.md` guidance and `SongRequest` schema constraints [README.md:56](). Proper prompt formatting ensures optimal alignment between text instructions and the underlying AR-NAR mixture-of-transformers architecture [README.md:54]().

## 1. Style Tagging and Specifications

Style prompts dictate the musical genre, instrumentation, emotional mood, vocal gender, and acoustic timbre of the generated output. In YuE2, style strings are parsed and embedded to condition both symbolic planning and acoustic realization.

### Components of an Effective Style String

An effective style prompt combines space-delimited tags representing distinct musical dimensions:
- **Genre & Subgenre**: Primary style identifiers (e.g., `pop`, `jazz`, `electronic`) [README.md:108]()
- **Instrumentation**: Core accompanying instruments (e.g., `piano`, `rhodes`, `bass`, `drums`, `synthesizer`) [README.md:108]()
- **Mood & Atmosphere**: Emotional tone (e.g., `uplifting`, `inspiring`, `romantic`, `melancholic`)
- **Vocal Attributes**: Gender and timbre (e.g., `female`, `male`, `airy vocal`, `bright vocal`, `warm lead vocal`) [README.md:108]()

```mermaid
graph TD
    StylePrompt["StyleString Input"]
    
    StylePrompt --> Genre["Genre Tags
    (pop, jazz-funk, rock)"]
    
    StylePrompt --> Instrument["Instrumentation
    (Rhodes, bass, drums, synth)"]
    
    StylePrompt --> Mood["Emotional Mood
    (uplifting, warm, energetic)"]
    
    StylePrompt --> Timbre["Vocal Timbre & Gender
    (warm lead vocal, female, male)"]
```

Sources: [README.md:108]()

### Style Prompt Data Flow in Request Handling

```mermaid
graph LR
    subgraph "Natural Language Space"
        S1["Style Description String"]
        L1["Structured Lyrics Text"]
    end
    
    subgraph "Code Entity Space"
        Req["SongRequestSchema
        (protocol.py)"]
        Pipe["YuE2Pipeline.plan()
        (pipeline.py)"]
    end
    
    S1 -->|"Validated field"| Req
    L1 -->|"Validated field"| Req
    Req -->|"Parsed parameters"| Pipe
```

Sources: [README.md:81-86]()

## 2. Structured Lyrics Formatting

YuE2 relies on structural section markers to segment lyrics, enabling the model to map transitions, cadences, and dynamic shifts across verses, choruses, and bridges.

### Format Specifications

1. **Section Markers**: Every section must begin with a lowercase tag enclosed in brackets, such as `[verse]`, `[chorus]`, `[bridge]`, or `[outro]`.
2. **Section Separation**: Sections must be separated by double newlines (`\n\n`).
3. **Line Density**: Keeping lines concise with moderate word count prevents meter crowding and melodic degradation.

```mermaid
graph TD
    subgraph "Lyrics Structure Protocol"
        S1["[verse]\nFirst stanza lines...\nBalanced meter"]
        S2["[chorus]\nCore hook lines...\nRepeated motifs"]
        S3["[bridge]\nContrasting transition...\nKey or rhythm shift"]
    end
    
    S1 -->|"Double Newline (\n\n)"| S2
    S2 -->|"Double Newline (\n\n)"| S3
```

Sources: [README.md:220-232]()

## 3. Request Schema Constraints

When invoking the inference API programmatically or via JSON payloads (e.g., `examples/song.json`), requests are validated against strict schema rules enforced by `SongRequest` and `GenerationConfig` [README.md:81-86]().

### Key Schema Validation Rules

- **`style`**: Must be a non-empty string containing space-separated descriptive tags. Avoid contradictory tokens (e.g., mixing `heavy metal` with `ambient classical` without clear fusion tags).
- **`lyrics`**: Must include valid section bracket tokens (`[verse]`, `[chorus]`, etc.) to guide symbolic planning when `cot="full"` or `cot="melody"` is active [README.md:90-93]().
- **`cot` (Chain-of-Thought mode)**:
  - `"full"`: Generates both melody and chord plans [README.md:90]().
  - `"melody"`: Uses melody planning with free accompaniment, recommended for zero-shot covers [README.md:91, 99]().
  - `"off"`: Direct generation from lyrics and style without intermediate symbolic planning [README.md:92]().
- **`abc`**: Optional string allowing injection of custom ABC notation scores for score-conditioned generation [README.md:93]().

Sources: [README.md:80-95](), [tests/test_skill_requests.py:35-85]()

---

# Page: Examples and Score Editing

# Examples and Score Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/generate.py](examples/generate.py)
- [tests/test_example_generate.py](tests/test_example_generate.py)

</details>



## Purpose and Scope

This page details the contents of the `examples/` directory (`generate.py`, `song.json`, `score.abc`, `melody.abc`, `score-jazz.abc`) and the operational workflows documented in `docs/editing.md` and `docs/covers.md`. It covers how symbolic plans (ABC notation) enable white-box music editing, zero-shot audio covers via SheetSage2 integration, and script-driven execution.

Sources: [examples/generate.py:1-42](), [tests/test_example_generate.py:1-45]()

## Example Assets Layout and Structure

The `examples/` directory provides baseline JSON requests and editable symbolic plans that demonstrate YuE2 generation modes.

| Asset File | Role and Format |
|---|---|
| `examples/song.json` | JSON request payload containing `style`, `lyrics`, and generation parameters. |
| `examples/score.abc` | Full symbolic plan (`cot="full"`) with melody, chords, and lyrics alignment. |
| `examples/melody.abc` | Melody-only ABC score used for zero-shot covers (`cot="melody"`). |
| `examples/score-jazz.abc` | Reharmonized jazz variant ABC score demonstrating score editing. |
| `examples/generate.py` | CLI execution script invoking `YuE2Pipeline` using example assets. |

Sources: [examples/generate.py:11-18]()

## Execution via `examples/generate.py`

The script `examples/generate.py` loads request structures from disk, parses CLI arguments (`--request`, `--abc-file`, `--cot`, `--output`, `--model`, `--vae`, `--revision`, `--vae-revision`), and executes the generation pipeline [examples/generate.py:10-19](). As verified by [tests/test_example_generate.py:19-45](), external ABC scores (supporting various newline encodings) are read and injected into the request dictionary without corrupting formatting or character encoding.

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        PromptJSON["Song Request JSON\nexamples/song.json"]
        ABCFile["Symbolic Score\nexamples/score.abc"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Script["generate.py\nexamples/generate.py:9"]
        Pipeline["YuE2Pipeline.from_pretrained\nexamples/generate.py:31"]
        SongRequestDict["Request Dictionary\nexamples/generate.py:22"]
        Artifacts["Song Artifacts\nsave_artifacts()\nexamples/generate.py:36"]
    end

    PromptJSON -->|Read JSON| Script
    ABCFile -->|Optional ABC Override| Script
    Script -->|Instantiate Context| Pipeline
    Script -->|Construct Payload| SongRequestDict
    SongRequestDict -->|Execute Generation| Pipeline
    Pipeline -->|Save Output Files| Artifacts
```

Sources: [examples/generate.py:1-42](), [tests/test_example_generate.py:1-45]()

## Zero-Shot Cover Workflow (`docs/covers.md`)

Zero-shot covers decouple source melody extraction from style-conditioned audio realization. Audio recordings are transcribed into symbolic plans using SheetSage2, stripped of pre-existing chords, and fed into YuE2 with `cot="melody"`.

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        AudioInput["Source Recording\nreference.wav"]
        TargetStyle["Target Style & Lyrics\ncover-lyrics.txt"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        SheetSage["SheetSage2 MERT2 Encoder\ntranscribe.py"]
        ABCTools["Chord Stripping Tool\nabc_tools.py"]
        PipelineCover["YuE2Pipeline (cot=melody)\nsrc/yue2/pipeline.py"]
        OutputAudio["Decoded Stereo Audio\naudio.flac"]
    end

    AudioInput -->|Transcribe Notes| SheetSage
    SheetSage -->|Raw Score ABC| ABCTools
    ABCTools -->|Chord-Free Melody ABC| PipelineCover
    TargetStyle -->|Style/Lyrics Payload| PipelineCover
    PipelineCover -->|Flow Matching & VAE| OutputAudio
```

Sources: [examples/generate.py:23-28]()

## Score Editing and Reharmonization (`docs/editing.md`)

White-box music editing allows users or agentic pipelines to modify harmony, structure, or melody directly within ABC notation prior to final acoustic synthesis.

1. **Baseline Export**: Export the symbolic plan and audio artifacts from an initial generation run.
2. **Symbolic Modification**: Edit `score.abc` or apply a reharmonized score like `examples/score-jazz.abc`.
3. **Invariant Validation**: Inspect musical structures and verify pitch or rhythm constraints using `abc_tools.py`.
4. **Score-Conditioned Regeneration**: Pass the edited ABC file back into `YuE2Pipeline` via `--abc-file` [examples/generate.py:23-24]() or `abc_path`.

Sources: [examples/generate.py:23-24](), [tests/test_example_generate.py:19-45]()

---

# Page: Agent Skill: yue2-music

# Agent Skill: yue2-music

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/yue2-music/SKILL.md](skills/yue2-music/SKILL.md)
- [skills/yue2-music/agents/openai.yaml](skills/yue2-music/agents/openai.yaml)

</details>



The `yue2-music` agent package (`skills/yue2-music/SKILL.md`) defines a structured, reproducible contract for generating, covering, transcribing, and editing songs using YuE2 and supporting tools like SheetSage2 and MERT-v2 [skills/yue2-music/SKILL.md:1-4](). It bridges natural language prompts and human musical intent into concrete, verifiable artifacts including symbolic ABC notation, semantic token plans, and 48 kHz stereo audio [skills/yue2-music/SKILL.md:6-30]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NLReq[""Musical Request / Style & Lyrics""]
        NLEdit[""Editing Instructions & Invariants""]
    end

    subgraph "Code Entity Space"
        Skill[""skills/yue2-music/SKILL.md""]
        RunScript[""scripts/run_yue2.py""]
        TransScript[""scripts/transcribe.py""]
        ToolsScript[""scripts/abc_tools.py""]
        Common[""scripts/common.py""]
    end

    NLReq --> Skill
    NLEdit --> Skill
    Skill -->|"Generation & Planning"| RunScript
    Skill -->|"Transcription"| TransScript
    Skill -->|"Symbolic Inspection/Editing"| ToolsScript
    RunScript --> Common
    TransScript --> Common
    ToolsScript --> Common
```
Sources: [skills/yue2-music/SKILL.md:1-128]()

---

## 5.1 Skill Scripts

The agent skill package includes a robust suite of Python command-line interfaces under `skills/yue2-music/scripts/` that encapsulate dataflows for running YuE2 generation modes, transcribing audio with SheetSage2, manipulating ABC notation, and evaluating audio outputs [skills/yue2-music/SKILL.md:60-122](). These scripts handle request parsing, asset resolution, subprocess orchestration, and artifact saving.

For detailed documentation on the CLI surfaces, argument parameters, and internal dataflow of individual scripts such as `run_yue2.py`, `transcribe.py`, `abc_tools.py`, `listen.py`, and `common.py`, see [Skill Scripts](#5.1).

Sources: [skills/yue2-music/SKILL.md:60-122]()

---

## 5.2 Skill References and Workflows

To ensure reproducible music generation and reliable agentic editing, the package maintains an extensive collection of reference documentation under `skills/yue2-music/references/` [skills/yue2-music/SKILL.md:35-104](). These guides cover model setup requirements, generation workflows (`cot="full"`, `cot="melody"`, `cot="off"`), zero-shot audio covers, advanced ABC editing rules, and listening evaluation protocols.

For deep dives into environment setup, generation modes, edit manifests, invariant checking, and evaluation guidelines, see [Skill References and Workflows](#5.2).

Sources: [skills/yue2-music/SKILL.md:35-104]()

---

## 5.3 Instrumental Sub-Skill

The package bundles a dedicated instrumental sub-skill under `skills/yue2-music/instrumental/` governed by its own `SKILL.md` contract [skills/yue2-music/SKILL.md:16-22]() and MIT licensing terms [skills/yue2-music/SKILL.md:56](). It specializes in text-to-instrumental generation, automated "Vocal-to-Ins" score retracking, and zero-shot instrumental covers from audio or ABC sources.

```mermaid
graph TD
    subgraph "Natural Language Space"
        InsReq[""Instrumental Style / Prompt""]
        CoverReq[""Audio / ABC Reference""]
    end

    subgraph "Code Entity Space"
        InstSkill[""skills/yue2-music/instrumental/SKILL.md""]
        InstPy[""instrumental.py pipeline""]
        CompileScript[""compile_score.py""]
        InstScript[""instrumentalize.py""]
        TransCover[""transcribe_cover.py""]
    end

    InsReq --> InstSkill
    CoverReq --> InstSkill
    InstSkill -->|"Run Pipeline"| InstPy
    InstPy --> CompileScript
    InstPy --> InstScript
    InstPy --> TransCover
```
Sources: [skills/yue2-music/SKILL.md:14-23]()

For comprehensive details on the instrumental contract, the `instrumental.py` execution pipeline, scoring scripts, and event schemas, see [Instrumental Sub-Skill](#5.3).

Sources: [skills/yue2-music/SKILL.md:14-23]()

---

## 5.4 Skill Bundling and Release Verification

To guarantee that agent packages and their assets can be securely distributed and verified across environments, the skill implements a release validation framework comprising bundle manifests, verification scripts, and automated test suites.

For details on `bundle-manifest.json`, `verify_bundle.py`, `test_tools.py`, release JSON validation, and build tooling, see [Skill Bundling and Release Verification](#5.4).

Sources: [skills/yue2-music/SKILL.md:50-70]()

---

# Page: Skill Scripts

# Skill Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/yue2-music/SKILL.md](skills/yue2-music/SKILL.md)

</details>



The purpose of this page is to document the CLI surfaces, implementation roles, and dataflows of the agent skill scripts located under `skills/yue2-music/scripts/` (specifically `run_yue2.py`, `transcribe.py`, `abc_tools.py`, `listen.py`, and `common.py`). These scripts serve as the primary glue between user requests, audio transcription (SheetSage2), symbolic score editing (ABC notation), and the core `YuE2Pipeline` generation engine `[skills/yue2-music/SKILL.md:1-12]().

---

## 1. Overview of Skill Scripts

The `yue2-music` skill bundles several specialized Python scripts designed to operate within isolated environment boundaries (such as a separate environment for SheetSage2 dependency pins) `[skills/yue2-music/SKILL.md:50-53]()`. They coordinate audio-to-ABC transcription, symbolic manipulation, chain-of-thought generation modes, and listening evaluations `[skills/yue2-music/SKILL.md:24-37]()`.

### Script Summaries
* `run_yue2.py`: The primary CLI driver for executing YuE2 generation requests across various chain-of-thought planning modes (`cot="full"`, `cot="melody"`, and `cot="off"`), handling request JSON parsing, ABC file binding, and artifact persistence `[skills/yue2-music/SKILL.md:28-31](), [skills/yue2-music/SKILL.md:77-80]()`.
* `transcribe.py`: A SheetSage2 wrapper script used to transcribe reference audio recordings into editable ABC notation, supporting tasks like full vocal melody transcription (`melody-full`) `[skills/yue2-music/SKILL.md:39-40](), [skills/yue2-music/SKILL.md:103-104]()`.
* `abc_tools.py`: A symbolic processing utility for inspecting scores, stripping chord annotations (`strip-chords`), comparing voices and rhythms between baseline and edited scores, and validating musical events `[skills/yue2-music/SKILL.md:32-34](), [skills/yue2-music/SKILL.md:105-105]()`.
* `listen.py`: Coordinates reproducible listening comparisons and VAE decoding using either `YuE2-Vae` or `YuE2-Vae-legacy` model snapshots `[skills/yue2-music/SKILL.md:63-65]()`.
* `common.py`: Provides shared utility functions, configuration parsers, and validation routines across all skill scripts.

Sources: `[skills/yue2-music/SKILL.md:1-125]()`

---

## 2. Natural Language and Audio to Code Entity Space

The following diagram bridges user-facing musical tasks (natural language prompts and audio recordings) to the specific script entities and pipeline components that process them.

```mermaid
graph TD
    AudioIn["RawAudioInput"] -->|"transcribe.py"| SheetSage["SheetSage2Transcriber"]
    SheetSage --> RawABC["score.abc"]
    RawABC --> ABCTools["abc_tools.py"]
    ABCTools -->|"strip-chords / edit"| CleanABC["cover.abc"]
    
    StyleLyrics["StyleAndLyrics JSON"] --> RunYuE["run_yue2.py"]
    CleanABC -->|"--abc-file"| RunYuE
    
    RunYuE --> Pipeline["YuE2Pipeline"]
    Pipeline --> Artifacts["Artifacts (result.json, latent.npy, .wav)"]
    Artifacts --> Listen["listen.py"]
```

Sources: `[skills/yue2-music/SKILL.md:38-44](), [skills/yue2-music/SKILL.md:103-110]()`

---

## 3. Dataflow and Execution Pipeline

The skill scripts execute in a sequential, artifact-preserving pipeline. When executing generation tasks, requests flow from JSON configuration files through plan creation or direct semantic token generation, culminating in acoustic latent synthesis and VAE decoding `[skills/yue2-music/SKILL.md:38-44]()`.

```mermaid
graph LR
    Req["prompt.json"] -->|"generate / plan"| RunYue["run_yue2.py"]
    RunYue --> Res["result.json & score.abc"]
    Res --> Inspect["abc_tools.py inspect/compare"]
    AudioFile["reference.wav"] --> Trans["transcribe.py"]
    Trans --> RawABC["score.abc"]
    RawABC --> Strip["abc_tools.py strip-chords"]
    Strip --> CondABC["cover.abc"]
    CondABC -->|"cot=melody"| RunYue
```

### Detailed Command Flows
1. **Generation & Planning (`run_yue2.py`)**:
   Reads genre, instruments, vocal character, language, and tempo from `style`, and section tags/words from `lyrics` `[skills/yue2-music/SKILL.md:72-74]()`. Supports `--cot full`, `melody`, or `off` modes `[skills/yue2-music/SKILL.md:29-31]()`.
2. **Cover Workflow (`transcribe.py` & `abc_tools.py`)**:
   Transcribes audio via SheetSage2, strips or retains chords using `abc_tools.py`, and feeds the resulting ABC melody into YuE2 with `cot="melody"` `[skills/yue2-music/SKILL.md:91-110]()`.
3. **Editing & Verification (`abc_tools.py`)**:
   Compares edited ABC files against baseline plans while respecting voices, accidentals, ties, and tempo invariants `[skills/yue2-music/SKILL.md:34-35](), [skills/yue2-music/SKILL.md:116-125]()`.

Sources: `[skills/yue2-music/SKILL.md:38-125]()`

---

# Page: Skill References and Workflows

# Skill References and Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/yue2-music/SKILL.md](skills/yue2-music/SKILL.md)
- [skills/yue2-music/references/models-and-setup.md](skills/yue2-music/references/models-and-setup.md)

</details>



This page details the reference documents and operational workflows associated with the `yue2-music` agent package (`skills/yue2-music/`). It covers model interoperability across separate runtime environments, generation and zero-shot cover pipelines, ABC notation editing protocols, invariant enforcement, and edit manifests.

Sources: [skills/yue2-music/SKILL.md:1-44](), [skills/yue2-music/references/models-and-setup.md:1-18]()

## Reference Document Ecosystem and Model Interoperability

The `yue2-music` skill relies on distinct reference guides and isolated model environments to orchestrate music generation, audio transcription via `SheetSage2`, and symbolic editing. Because dependencies differ between YuE2 and SheetSage2, models operate in separate virtual environments while exchanging serialized artifacts (`result.json`, `score.abc`, `latent.npy`) [skills/yue2-music/SKILL.md:37-43](), [skills/yue2-music/references/models-and-setup.md:39-44]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        AudioPrompt["SourceAudio"]
        StyleLyrics["StyleAndLyrics"]
    end

    subgraph "CodeEntitySpace"
        SheetSageModel["AutoModel.from_pretrained('models/SheetSage2')"]
        TranscribeMethod["model.transcribe()"]
        ABCExport["score.abc"]
        YuE2Pipeline["YuE2Pipeline.from_pretrained()"]
        SemanticGen["generate_semantic()"]
        AcousticLatents["latent.npy"]
        VAEModel["YuE2-Vae / YuE2-Vae-legacy"]
    end

    AudioPrompt --> SheetSageModel
    SheetSageModel --> TranscribeMethod
    TranscribeMethod --> ABCExport
    ABCExport --> YuE2Pipeline
    StyleLyrics --> YuE2Pipeline
    YuE2Pipeline --> SemanticGen
    SemanticGen --> AcousticLatents
    AcousticLatents --> VAEModel
```

| Model | Distribution ID | Role in Skill Workflow |
|---|---|---|
| `YuE2-3B` | `m-a-p/YuE2-3B` | Style/lyrics parsing, optional symbolic plan generation, semantic tokens, and acoustic latent synthesis [skills/yue2-music/references/models-and-setup.md:10-12](). |
| `YuE2-Vae` | `m-a-p/YuE2-Vae` | Default listening decoder mapping acoustic latents to stereo audio [skills/yue2-music/references/models-and-setup.md:13-13](). |
| `YuE2-Vae-legacy` | `m-a-p/YuE2-Vae-legacy` | Benchmark decoder used for reproducing recorded evaluation protocols [skills/yue2-music/references/models-and-setup.md:14-14](). |
| `SheetSage2` | `m-a-p/SheetSage2` | Audio-to-symbolic transcription (melody, chords, beats, key, ABC, MIDI) [skills/yue2-music/references/models-and-setup.md:15-15](). |
| `MERT-v2-FullSong` | `m-a-p/MERT-v2-FullSong` | Automatically loaded encoder parent for `SheetSage2`; provides continuous musical features [skills/yue2-music/references/models-and-setup.md:16-17](). |

Sources: [skills/yue2-music/SKILL.md:11-23](), [skills/yue2-music/references/models-and-setup.md:8-18]()

## Generation and Cover Workflows

YuE2 supports three primary chain-of-thought (`cot`) generation modes governed by request settings and symbolic planning inputs [skills/yue2-music/SKILL.md:28-31](), [skills/yue2-music/SKILL.md:86-90]():

1. **`cot="full"`**: Uses a complete symbolic plan (ABC notation containing both melody and harmony) alongside style tags and lyrics [skills/yue2-music/SKILL.md:29]().
2. **`cot="melody"`**: Uses a chord-free melody ABC plan combined with free accompaniment generation [skills/yue2-music/SKILL.md:30]().
3. **`cot="off"`**: Bypasses symbolic planning entirely, generating directly from style and lyrics [skills/yue2-music/SKILL.md:31]().

```mermaid
graph TD
    subgraph "RequestParameters"
        SongReq["SongRequest(style, lyrics, cot)"]
        ABCInput["SymbolicPlan.load(abc_path)"]
    end

    subgraph "ExecutionFlow"
        ModeCheck{{"cot mode"}}
        FullGen["cot=full: plan + harmony"]
        MelodyGen["cot=melody: melody-only ABC"]
        OffGen["cot=off: direct generation"]
        LatentSynth["Synthesize Acoustic Latents"]
        VAEDecode["VAE Decode (YuE2-Vae)"]
    end

    SongReq --> ModeCheck
    ABCInput --> ModeCheck
    ModeCheck -->|"full"| FullGen
    ModeCheck -->|"melody"| MelodyGen
    ModeCheck -->|"off"| OffGen
    FullGen --> LatentSynth
    MelodyGen --> LatentSynth
    OffGen --> LatentSynth
    LatentSynth --> VAEDecode
```

To execute a cover workflow, `SheetSage2` transcribes a reference audio file into score representations, after which chord symbols can be stripped using `abc_tools.py` before passing the melody to YuE2 with `cot="melody"` [skills/yue2-music/SKILL.md:91-110](), [skills/yue2-music/references/models-and-setup.md:19-27]().

Sources: [skills/yue2-music/SKILL.md:24-34](), [skills/yue2-music/references/models-and-setup.md:19-38]()

## ABC Notation and Score Editing

Symbolic plans serve as editable intermediate structures stored in ABC notation format [skills/yue2-music/SKILL.md:29-34](). Editors (human or agentic) manipulate headers, voices (`Vocal`, `Ins`), measure structures, accidentals, and lyrics directly within the ABC file [skills/yue2-music/SKILL.md:34]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        ABCFile["score.abc"]
        ABCTools["scripts/abc_tools.py"]
        InspectCmd["inspect_abc()"]
        CompareCmd["compare_abc(baseline, edited)"]
        RunYuE2["scripts/run_yue2.py generate"]
    end

    ABCFile --> ABCTools
    ABCTools --> InspectCmd
    ABCTools --> CompareCmd
    InspectCmd --> RunYuE2
    CompareCmd -->|"Invariant Validation"| RunYuE2
```

Key validation rules for ABC editing:
- Musical events (ties, accidentals, rests) take precedence over character string diffs [skills/yue2-music/SKILL.md:82-89]().
- Use `python scripts/abc_tools.py compare baseline.abc edited.abc --voices Vocal` to verify pitch and structural constraints [skills/yue2-music/SKILL.md:105-115]().
- Pass `--allow-tempo-change` only when intentional tempo modifications occur [skills/yue2-music/SKILL.md:115-125]().

Sources: [skills/yue2-music/SKILL.md:100-125]()

## Editing Workflows and Invariant Checking

When performing agentic or manual reharmonization, lyric adaptation, or structural editing, strict invariants must be maintained between the baseline and generated outputs [skills/yue2-music/SKILL.md:118-125]().

```mermaid
sequenceDiagram
    participant User
    participant Baseline as "Baseline Run (Frozen)"
    participant Agent as "Editing Agent / User"
    participant Validator as "abc_tools.py compare"
    participant Generator as "YuE2Pipeline"

    User->>Baseline: Render baseline (full plan)
    Baseline->>Agent: Export score.abc & request.json
    Agent->>Agent: Apply edits (pitch/rhythm/lyrics)
    Agent->>Validator: Run structural and voice comparison
    Validator-->>Agent: Invariant report
    Agent->>Generator: Submit edited ABC with --abc-file
    Generator->>User: Render modified audio & result.json
```

Edit manifests record the delta between original and modified parameters, ensuring reproducibility across runs. If `abc: null` or no `--abc-file` is specified, YuE2 discards the edit and builds a fresh plan [skills/yue2-music/SKILL.md:80-90]().

Sources: [skills/yue2-music/SKILL.md:116-125]()

## Listening and Evaluation

To evaluate audio outputs reliably:
- Use `YuE2-Vae` for general listening quality and day-to-day inspection [skills/yue2-music/SKILL.md:63-64]().
- Use `YuE2-Vae-legacy` when reproducing exact benchmark evaluation metrics against recorded baseline protocols [skills/yue2-music/SKILL.md:63-64]().
- Maintain separate output directories (`outputs/pop`, `outputs/cover-song`) to prevent cross-contamination of latent tensors (`latent.npy`) and result manifests (`result.json`) [skills/yue2-music/SKILL.md:66-84]().

Sources: [skills/yue2-music/SKILL.md:60-85](), [skills/yue2-music/references/models-and-setup.md:10-15]()

---

# Page: Instrumental Sub-Skill

# Instrumental Sub-Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/yue2-music/instrumental/PRIVACY.md](skills/yue2-music/instrumental/PRIVACY.md)
- [skills/yue2-music/instrumental/README.md](skills/yue2-music/instrumental/README.md)
- [skills/yue2-music/instrumental/SKILL.md](skills/yue2-music/instrumental/SKILL.md)
- [skills/yue2-music/instrumental/references/cover.md](skills/yue2-music/instrumental/references/cover.md)
- [skills/yue2-music/instrumental/references/event-schema.md](skills/yue2-music/instrumental/references/event-schema.md)
- [skills/yue2-music/instrumental/scripts/compile_score.py](skills/yue2-music/instrumental/scripts/compile_score.py)
- [skills/yue2-music/instrumental/scripts/instrumental.py](skills/yue2-music/instrumental/scripts/instrumental.py)

</details>



## Purpose and Scope

The `skills/yue2-music/instrumental` sub-skill package provides an agent-driven and CLI-orchestrated pipeline for generating instrumental music and instrumental covers using YuE2. It encapsulates symbolic planning, automated Vocal-to-Ins (Instrumental) track conversion, event compilation, cover transcription (via SheetSage2 and MERT-v2-FullSong), and local `listen/` preview web asset exports [skills/yue2-music/instrumental/SKILL.md:1-56](), [skills/yue2-music/instrumental/README.md:1-48]().

Sources: [skills/yue2-music/instrumental/SKILL.md:1-56](), [skills/yue2-music/instrumental/README.md:1-48]()

---

## SKILL.md Contract and Execution Modes

The `SKILL.md` contract defines how execution agents (such as GPT-6 Astra) interact with the YuE2 inference stack [skills/yue2-music/instrumental/SKILL.md:1-10](). By default, generation relies on YuE2's model-based symbolic planner (`--composer model`), automatically shifting melodic information from the `Vocal` voice to the `Ins` (Instrumental) voice to guarantee zero sung words while preserving melodic fidelity [skills/yue2-music/instrumental/SKILL.md:12-18]().

### Natural Language Space to Code Entity Space Mapping

```mermaid
graph TD
    NL1[""User Text Prompt / Style Description""] --> AGENT[""Agent Contract yue2-instrumental (SKILL.md)""]
    NL2[""User ABC / Reference Audio""] --> AGENT
    
    subgraph CodeEntitySpace["Code Entity Space"]
        AGENT --> CLI[""scripts/instrumental.py (CLI / Orchestrator)""]
        CLI --> COMP[""scripts/compile_score.py (compile_events)""]
        CLI --> INS[""scripts/instrumentalize.py (convert_score)""]
        CLI --> VAL[""scripts/instrumental.py (validate_score / validate_request)""]
        VAL --> YUE[""YuE2 Pipeline & VAE Decoder""]
    end

    Sources: [skills/yue2-music/instrumental/SKILL.md:1-20](), [skills/yue2-music/instrumental/scripts/instrumental.py:29-146]()
```

Sources: [skills/yue2-music/instrumental/SKILL.md:1-20](), [skills/yue2-music/instrumental/scripts/instrumental.py:29-146]()

---

## The `instrumental.py` Run Pipeline

The orchestration script `skills/yue2-music/instrumental/scripts/instrumental.py` manages preparation, validation, generation execution, and audit artifacts [skills/yue2-music/instrumental/scripts/instrumental.py:1-149]().

### Pipeline Dataflow and Processing Stages

```mermaid
graph TD
    INPUT[""CLI Input Args (--style, --abc, --events, --audio)""] --> PREPARE[""prepare(args) in instrumental.py""]
    
    PREPARE --> CHECK_EV[""compile_events() if events.json provided""]
    PREPARE --> CHECK_ABC[""validate_score(text) / parse_abc()""]
    
    CHECK_ABC --> VAL_REQ[""validate_request(request)""]
    CHECK_EV --> VAL_REQ
    
    VAL_REQ --> DUMP[""Write prepared artifacts (request.json, score.abc, prompt.txt)""]
    DUMP --> GEN[""YuE2 Model Inference (AR, NAR, VAE Decode)""]
    GEN --> EXPORT[""Export listen/index.html & listening.mp3""]

    Sources: [skills/yue2-music/instrumental/scripts/instrumental.py:29-146]()
```

Sources: [skills/yue2-music/instrumental/scripts/instrumental.py:29-146]()

The `prepare(args)` function builds and verifies the generation request, ensuring that `Vocal` contains no sounding notes and that all musical actions are correctly routed to the `Ins` voice [skills/yue2-music/instrumental/scripts/instrumental.py:102-146]().

Sources: [skills/yue2-music/instrumental/scripts/instrumental.py:102-146]()

---

## Supporting Scripts

The sub-skill relies on several specialized helper scripts located in `skills/yue2-music/instrumental/scripts/`:

1. **`compile_score.py`**: Compiles explicit beat-domain JSON events (with quarter-note counts, meter shifts, and MIDI pitches) into YuE2's instrumental ABC dialect [skills/yue2-music/instrumental/scripts/compile_score.py:1-154](). It validates power-of-two rhythmic grids and rejects overlapping melody notes [skills/yue2-music/instrumental/scripts/compile_score.py:124-143]().
2. **`instrumentalize.py`**: Implements `convert_score()`, performing the Vocal-to-Ins retracking logic. It shifts vocal note onsets and durations into the instrument track while preserving non-overlapping accompaniment.
3. **`transcribe_cover.py`**: Interacts with SheetSage2 and MERT-v2-FullSong environments to convert reference audio files into ABC notation scores [skills/yue2-music/references/cover.md:15-47]().
4. **`abc_tools.py`**: Provides parsing, structural reporting, and syntax inspection for ABC notation files [skills/yue2-music/instrumental/scripts/compile_score.py:17-18]().

Sources: [skills/yue2-music/instrumental/scripts/compile_score.py:1-154](), [skills/yue2-music/references/cover.md:15-47]()

---

## Reference Guides and Workflows

The package includes detailed operational references under `skills/yue2-music/instrumental/references/`:

* **`setup.md`**: Environment provisioning instructions for Linux, Python 3.10+, BF16-capable NVIDIA GPUs (24GB+), and dependency configurations [skills/yue2-music/instrumental/README.md:17-22]().
* **`cover.md`**: Workflows for processing audio or ABC reference covers, invoking SheetSage2 in isolated virtual environments, and executing `--keep-harmony` options [skills/yue2-music/references/cover.md:1-54]().
* **`abc-repair.md`**: Rules for correcting malformed ABC inputs, resolving voice collisions, and ensuring alignment with YuE2 token requirements.
* **`event-schema.md`**: JSON schema specification defining score metadata (`bpm`, `key`), `bars`, `notes` (`[onset, duration, midi_pitch]`), and `chords` [skills/yue2-music/references/event-schema.md:1-33]().

Sources: [skills/yue2-music/instrumental/README.md:17-22](), [skills/yue2-music/references/cover.md:1-54](), [skills/yue2-music/references/event-schema.md:1-33]()

---

## Assets, Distribution, and Privacy Rules

Distribution rules and privacy constraints are defined in `PRIVACY.md` [skills/yue2-music/instrumental/PRIVACY.md:1-15](). 

### Distribution and Privacy Boundaries

| Item Category | Included in Release Bundle? | Handling Rules |
| :--- | :--- | :--- |
| **Skill Metadata & Scripts** | Yes | Publicly distributed under MIT terms; verified via `verify_bundle.py` [skills/yue2-music/README.md:39-44](). |
| **Test Scores & Examples** | Yes | Specially written short test scores; no user-session work or personal data [skills/yue2-music/PRIVACY.md:3-5](). |
| **Model Weights & Credentials** | No | Excluded from packages; fetched via Hugging Face Hub with strict hash checking [skills/yue2-music/PRIVACY.md:5-9](). |
| **Local Work Directories / Logs** | No | Excluded from release ZIP archives to protect user privacy and absolute file paths [skills/yue2-music/PRIVACY.md:7-15](). |

Sources: [skills/yue2-music/PRIVACY.md:1-16](), [skills/yue2-music/README.md:39-44]()

---

# Page: Skill Bundling and Release Verification

# Skill Bundling and Release Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/yue2-music/instrumental/bundle-manifest.json](skills/yue2-music/instrumental/bundle-manifest.json)
- [skills/yue2-music/instrumental/scripts/verify_bundle.py](skills/yue2-music/instrumental/scripts/verify_bundle.py)
- [tests/test_skill_release.py](tests/test_skill_release.py)
- [tools/build_release.py](tools/build_release.py)

</details>



This page covers the technical mechanisms used for bundling, verifying, and packaging the `yue2-music` agent skill and its nested instrumental sub-skill. It details the manifest structures, validation scripts, strict release constraints, and automation tooling used to ensure reproducible distributions.

## Purpose and Scope

The skill bundling and release verification subsystem guarantees that exported agent skill archives (`yue2-music.zip`) are cryptographically sound, complete, and free of local development pollution (such as temporary logs, compiled bytecode, or extraneous assets). 

The scope includes:
- **Manifest Configuration**: Declarative tracking of files via `bundle-manifest.json` [skills/yue2-music/instrumental/bundle-manifest.json:1-111]().
- **Verification Logic**: Standalone integrity checks implemented in `verify_bundle.py` and `test_tools.py` [skills/yue2-music/instrumental/scripts/verify_bundle.py:1-48]().
- **Release Automation**: Build orchestration, checksum generation, and zip metadata normalization via `tools/build_release.py` [tools/build_release.py:1-87]().
- **Regression Testing**: Automated test suites verifying artifact reproducibility and strict manifest compliance via `tests/test_skill_release.py` [tests/test_skill_release.py:1-59]().

---

## 1. Bundle Manifest Architecture (`bundle-manifest.json`)

The instrumental sub-skill maintains a strict cryptographic inventory at `skills/yue2-music/instrumental/bundle-manifest.json`. This JSON document defines the expected file layout, byte counts, and SHA-256 hashes for every shipped file.

### Structure and Fields
- `schema`: Integer version identifier for the manifest format (`1`) [skills/yue2-music/instrumental/bundle-manifest.json:2]().
- `name`: Package slug (`"yue2-instrumental"`) [skills/yue2-music/instrumental/bundle-manifest.json:3]().
- `version`: Semantic version string (`"1.2.0"`) [skills/yue2-music/instrumental/bundle-manifest.json:4]().
- `files`: Dictionary mapping relative paths to metadata objects containing `bytes` (file size) and `sha256` (hex digest) [skills/yue2-music/instrumental/bundle-manifest.json:5-110]().

```json
{
  "schema": 1,
  "name": "yue2-instrumental",
  "version": "1.2.0",
  "files": {
    "SKILL.md": {
      "sha256": "bb4cae9cfbff4355c7b5b8c377a2156c2c36350fd674caea5c9af9e636ecc0c2",
      "bytes": 4291
    },
    "scripts/instrumental.py": {
      "sha256": "bd294e4a57f1100722f7eeb14ed2457e1bc65b7a6cf516c4225fb1c3e7a441b0",
      "bytes": 27464
    }
  }
}
```

Sources: [skills/yue2-music/instrumental/bundle-manifest.json:1-111]()

---

## 2. Release Verification (`verify_bundle.py`)

The script `skills/yue2-music/instrumental/scripts/verify_bundle.py` executes standalone validation of the installed or unpacked skill bundle. It depends exclusively on Python standard libraries and `common.py` [skills/yue2-music/instrumental/scripts/verify_bundle.py:1-9]().

### Verification Flow
1. **Manifest Parsing**: Loads `bundle-manifest.json` from the skill root [skills/yue2-music/instrumental/scripts/verify_bundle.py:14]().
2. **Mandatory File Checks**: Asserts that all core entrypoints, scripts, asset release files, and requirements files are present in the manifest [skills/yue2-music/instrumental/scripts/verify_bundle.py:15-18]().
3. **Strict Mode (Optional)**: When `--strict` is passed, walks the directory tree using `Path.rglob('*')`, rejecting any symbolic links or unlisted files [skills/yue2-music/instrumental/scripts/verify_bundle.py:21-30]().
4. **Path Traversal Protection**: Ensures that no manifest path escapes the root directory [skills/yue2-music/instrumental/scripts/verify_bundle.py:32-34]().
5. **Cryptographic Integrity**: Validates that each file's size matches `st_size` and its computed SHA-256 hash matches the manifest record [skills/yue2-music/instrumental/scripts/verify_bundle.py:35-36]().

```mermaid
sequenceDiagram
    participant CLI as "verify_bundle.py"
    participant FS as "FileSystem"
    participant Manifest as "bundle-manifest.json"

    CLI->>Manifest: "json.loads(bundle-manifest.json)"
    CLI->>FS: "Verify required entrypoints present"
    alt Strict Mode Enabled
        CLI->>FS: "rglob('*') check for symlinks & extra files"
    end
    loop For each file in Manifest
        CLI->>FS: "Check file existence and size"
        CLI->>FS: "Compute sha256(path)"
        CLI->>Manifest: "Compare hash and size"
    end
    CLI-->>CLI: "Print JSON pass status"
```

Sources: [skills/yue2-music/instrumental/scripts/verify_bundle.py:1-48]()

---

## 3. Build Automation and Metadata Normalization (`tools/build_release.py`)

The release builder `tools/build_release.py` coordinates packaging for both the Python wheel/sdist distributions and the portable agent skill zip file [tools/build_release.py:1-87]().

### Key Functions and Classes

- `build_skill(root: Path, output: Path) -> Path`:
  - Executes `verify_bundle.py --strict` as a subprocess prerequisite [tools/build_release.py:21-24]().
  - Collects skill files, filtering out dotfiles, `__pycache__`, compiled bytecode (`.pyc`), and unlisted directories [tools/build_release.py:26-35]().
  - Packs files into `yue2-music.zip` using deterministic ZIP metadata (`date_time=(2020, 1, 1, 0, 0, 0)`) and standard POSIX permissions (`0o100644`) to guarantee reproducible binary checksums [tools/build_release.py:40-45]().
  - Validates the resulting archive via `zipfile.ZipTest()` and exact file content assertions [tools/build_release.py:46-50]().

- `write_checksums(output: Path, artifacts: list[Path]) -> None`:
  - Computes SHA-256 digests for all generated build artifacts and writes them to a standard `SHA256SUMS` manifest [tools/build_release.py:54-59]().

```mermaid
graph TD
    A["tools/build_release.py"] -->|Calls| B["verify_bundle.py --strict"]
    B -->|Validates| C["skills/yue2-music"]
    A -->|Filters & Collects| D["Deterministic ZIP Creation"]
    D -->|Writes| E["dist/yue2-music.zip"]
    A -->|Runs setuptools build| F["Python Wheel & SDist"]
    E & F -->|Computed via hashlib| G["dist/SHA256SUMS"]
```

Sources: [tools/build_release.py:1-87]()

---

## 4. Release Regression Testing (`tests/test_skill_release.py`)

Automated tests in `tests/test_skill_release.py` enforce release invariants and prevent accidental pollution of distributed archives [tests/test_skill_release.py:1-59]().

### Test Scenarios
- **Reproducibility Test (`test_reproducible_archive_contains_complete_instrumental_workflow`)**: Builds the skill twice in isolated temporary directories and asserts byte-for-byte identical archive output. Verifies that all expected entrypoints are present and that forbidden artifacts (`.mp3`, `.flac`, `.npy`, `.log`, `.pyc`) are absent [tests/test_skill_release.py:18-33]().
- **Unlisted File Rejection (`test_rejects_unlisted_private_work_file`)**: Injects a temporary private work file (`.private-run.log`) into the skill directory and asserts that `build_skill` raises a `CalledProcessError` or `ValueError`, preventing export [tests/test_skill_release.py:39-46]().
- **Manifest Drift Rejection (`test_rejects_changed_manifest_payload`)**: Modifies a tracked asset file (`example-style.txt`) without updating `bundle-manifest.json`, asserting that verification fails and release build aborts [tests/test_skill_release.py:48-56]().

Sources: [tests/test_skill_release.py:1-59]()

---

# Page: Testing, Benchmarks and Project Assets

# Testing, Benchmarks and Project Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/benchmarks.md](docs/benchmarks.md)
- [tests/test_public_export.py](tests/test_public_export.py)

</details>



This page covers the quality infrastructure, verification protocols, evaluation metrics, and supporting visual and textual assets for the `yue2-infer` codebase. The testing suite validates model components, generation pipelines, and agent skills through `pytest` and GitHub Actions workflows [pyproject.toml:26-41](). Performance and quality are measured via standardized benchmarking protocols, while project assets provide official branding, architectural figures, and provenance guidelines.

For complete technical specifications, consult the respective child pages:
- For testing layouts and CI configurations, see [Test Suite and CI](#6.1).
- For benchmark metrics and evaluation datasets, see [Benchmarks and Evaluation](#6.2).
- For visual assets, banners, and provenance rules, see [Documentation Assets and Provenance](#6.3).

---

## Quality Infrastructure to Code Entities

The following diagram bridges the high-level quality assurance concepts (Natural Language Space) to the concrete modules, configuration files, and test harnesses in the repository (Code Entity Space).

### Quality Infrastructure Architecture
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Test Suite"] --> B["Continuous Integration"]
        A --> C["Optional Testing Dependencies"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        B --> D["pyproject.toml:pytest.ini_options"]
        C --> E["pyproject.toml:optional-dependencies.test"]
        D --> F["tests/ directory"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class NaturalLanguageSpace,CodeEntitySpace default;
```

**Sources:** [pyproject.toml:26-26](), [pyproject.toml:39-41]()

---

## Benchmark and Asset Management

The benchmarking and asset pipelines map evaluation datasets and project collateral to execution results and documentation directories.

### Benchmark and Asset Mapping
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Benchmark Evaluation"] --> B["WildSongBench Protocol"]
        C["Project Assets"] --> D["Logos and SVG Banners"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        B --> E["benchmark-results.csv"]
        C --> F["assets/ directory"]
        C --> G["docs/source-notes.md"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class NaturalLanguageSpace,CodeEntitySpace default;
```

**Sources:** [pyproject.toml:12-12]()

---

## 6.1 Test Suite and CI

The testing framework uses `pytest` configured via `pyproject.toml` to execute unit and integration tests located under the `tests/` directory [pyproject.toml:39-41](). Testing requirements are isolated in the optional dependencies group `test` (`pytest==9.0.3`) [pyproject.toml:26-26](). 

For detailed coverage of test subdirectories (including model verification, flow-matching NAR heads, VAE decoders, CUDA graph captures, protocols, and public export assertions such as `tests/test_public_export.py`), as well as GitHub Actions CI pipelines, see [Test Suite and CI](#6.1).

**Sources:** [pyproject.toml:26-26](), [pyproject.toml:39-41](), [tests/test_public_export.py:1-48]()

---

## 6.2 Benchmarks and Evaluation

Model performance is assessed using the WildSongBench protocol, measuring subjective and objective audio quality across metrics such as SongBench Average, AudioBox PQ, MuLan, PER, and CLEWS mAP [docs/benchmarks.md:1-68](). Results are tracked via standardized CSV telemetry and evaluated against models like Suno v5/v6 and Mureka 9 [docs/benchmarks.md:9-41]().

For detailed metric breakdowns, evaluation scripts, and legacy VAE reproduction instructions (such as `YuE2-Vae-legacy`), see [Benchmarks and Evaluation](#6.2).

**Sources:** [docs/benchmarks.md:1-68](), [pyproject.toml:12-12]()

---

## 6.3 Documentation Assets and Provenance

Project assets include architectural diagrams, institution SVG banners, logos, and licensing documentation governed by strict provenance and sanitization rules. Asset licenses and third-party notices are tracked in `licenses/` and declared in project metadata [pyproject.toml:12-12]().

For detailed inventory of visual assets, layout guidelines, and provenance rules (such as `docs/source-notes.md`), see [Documentation Assets and Provenance](#6.3).

**Sources:** [pyproject.toml:12-12]()

---

# Page: Test Suite and CI

# Test Suite and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [tests/test_public_export.py](tests/test_public_export.py)
- [tests/test_skill_requests.py](tests/test_skill_requests.py)

</details>



The test suite and Continuous Integration (CI) infrastructure for YuE provide automated verification across core components, including AR and NAR models, VAE decoders, execution backends (`fast.py`), communication protocols, progress tracking, public exports, and agent skill scripts. Testing is configured via `pyproject.toml` and executed using `pytest`, while automated CI runs on CPU runners via GitHub Actions.

Sources: `pyproject.toml:39-42` [pyproject.toml:39-41](), `.github/workflows/tests.yml:1-42` [.github/workflows/tests.yml:1-41]()

---

## 1. Test Infrastructure and Pytest Configuration

The testing framework uses `pytest`, specified under optional test dependencies in `pyproject.toml` [pyproject.toml:26](). 

The pytest environment configuration is defined in `pyproject.toml` [pyproject.toml:39-41]() under `[tool.pytest.ini_options]`:
- `testpaths`: Points to the `tests` directory (`["tests"]`) [pyproject.toml:40]().
- `pythonpath`: Adds the source directory (`["src"]`) to the Python path to allow imports from `yue2` [pyproject.toml:41]().

Exclusions for test artifacts, caches, and local runs are managed via `.gitignore`, which ignores `.pytest_cache/`, `.coverage`, `htmlcov/`, `outputs/`, `runs/`, and local model weights [/.gitignore:3-20]().

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["src"]
```

Sources: `pyproject.toml:26` [pyproject.toml:26](), `pyproject.toml:39-42` [pyproject.toml:39-41](), `.gitignore:3-20` [.gitignore:3-20]()

---

## 2. Test Suite Layout and Component Coverage

The `tests/` directory is partitioned by subsystem to isolate failures across the AR-NAR mixture-of-transformers pipeline, inference engines, export safeguards, and external skills.

| Test Module / Subsystem | Target Component / File | Description |
| :--- | :--- | :--- |
| `test_model.py` | `src/yue2/modeling_yue2.py` | Validates AR transformer forward passes, weight loading, and attention mask constraints. |
| `test_nar.py` | `src/yue2/nar.py` | Tests non-autoregressive flow-matching head integration and ODE step logic. |
| `test_vae.py` | `src/yue2/modeling_vae.py` | Verifies latent decoding and audio reconstruction fidelity for VAE/legacy VAE. |
| `test_fast.py` | `src/yue2/fast.py` | Benchmarks and validates `vllm` and `triton` accelerated backends. |
| `test_cuda_graph.py` | `src/yue2/fast.py` | Ensures CUDA graph capture and replay correctness without memory leaks. |
| `test_protocol.py` | `src/yue2/protocol.py` | Checks `SongRequest`, `GenerationConfig`, and token prefix serialization. |
| `test_progress.py` | `src/yue2/progress.py` | Validates progress reporting hooks and callback execution during pipeline stages. |
| `test_public_export.py` | `tests/test_public_export.py` | Verifies public model export behavior, rejection of private directory residue, and restricted Hugging Face downloads [tests/test_public_export.py:1-75](). |
| `test_skill_requests.py` | `tests/test_skill_requests.py` | Validates agent skill request handling, explicit score edits, and validation constraints [tests/test_skill_requests.py:1-88](). |

Sources: `pyproject.toml:39-42` [pyproject.toml:39-41](), `tests/test_public_export.py:1-76` [tests/test_public_export.py:1-75](), `tests/test_skill_requests.py:1-89` [tests/test_skill_requests.py:1-88]()

```mermaid
graph TD
    subgraph "TestSubsystems"
        A["TestModel"] --> B["tests/test_model.py"]
        C["TestNAR"] --> D["tests/test_nar.py"]
        E["TestVAE"] --> F["tests/test_vae.py"]
        G["TestFast"] --> H["tests/test_fast.py"]
        I["TestCudaGraph"] --> J["tests/test_cuda_graph.py"]
        K["TestProtocol"] --> L["tests/test_protocol.py"]
        M["TestProgress"] --> N["tests/test_progress.py"]
        O["TestPublicExport"] --> P["tests/test_public_export.py"]
        Q["TestSkillRequests"] --> R["tests/test_skill_requests.py"]
    end

    subgraph "PytestRunner"
        S["pytest"] --> A
        S --> C
        S --> E
        S --> G
        S --> I
        S --> K
        S --> M
        S --> O
        S --> Q
    end

    style A fill:#none,stroke:#000,stroke-width:1px
    style S fill:#none,stroke:#000,stroke-width:1px
```
Sources: `pyproject.toml:39-42` [pyproject.toml:39-41](), `tests/test_public_export.py:1-76` [tests/test_public_export.py:1-75](), `tests/test_skill_requests.py:1-89` [tests/test_skill_requests.py:1-88]()

---

## 3. Continuous Integration and GitHub Actions Workflow

The CI pipeline executes tests automatically on GitHub Actions CPU runners defined in `.github/workflows/tests.yml` [.github/workflows/tests.yml:1-41](). The workflow triggers on pushes and pull requests, setting environment variables (`CUDA_VISIBLE_DEVICES: ""`, offline mode flags) to ensure deterministic CPU execution [.github/workflows/tests.yml:3-18]().

The pipeline steps include:
1. Checking out the repository and setting up Python 3.12 with pip caching [.github/workflows/tests.yml:20-24]().
2. Installing PyTorch CPU distribution and the package with test extras (`.[test]`) [.github/workflows/tests.yml:25-29]().
3. Verifying public command-line interface entries (`yue2 --help`, `yue2 generate --help`, `yue2 batch --help`, `yue2 doctor`) [.github/workflows/tests.yml:30-35]().
4. Running the pytest suite in quiet mode (`python -m pytest -q`) [.github/workflows/tests.yml:36-37]().
5. Validating instrumental agent workflows and portable bundle build tools (`python -B skills/yue2-music/instrumental/scripts/test_tools.py` and `tools/build_release.py`) [.github/workflows/tests.yml:38-41]().

```mermaid
graph TD
    Trigger["Push / Pull Request"] --> Checkout["Checkout Repository"]
    Checkout --> SetupPython["Set Up Python 3.12"]
    SetupPython --> InstallDeps["Install PyTorch CPU & .[test]"]
    InstallDeps --> CheckCLI["Verify yue2 CLI Commands"]
    CheckCLI --> RunPytest["Run pytest -q"]
    RunPytest --> CheckSkill["Check Instrumental Tools & Bundle Build"]

    style Trigger fill:#none,stroke:#000,stroke-width:1px
    style RunPytest fill:#none,stroke:#000,stroke-width:1px
```
Sources: `.github/workflows/tests.yml:1-42` [.github/workflows/tests.yml:1-41]()

---

## 4. System to Code Entity Mapping

The following diagram bridges natural language test specifications to the concrete codebase structures and verification test scripts executed by `pytest` and CI workflows.

```mermaid
graph TD
    NLPPlan["Symbolic Plan & Protocol Testing"] --> CodeProtocol["src/yue2/protocol.py"]
    NLPLatent["Latent VAE & Reconstruction"] --> CodeVAE["src/yue2/modeling_vae.py"]
    NLPFlow["Flow Matching NAR Testing"] --> CodeNAR["src/yue2/nar.py"]
    NLPFast["Fast Execution & CUDA Graph"] --> CodeFast["src/yue2/fast.py"]
    NLPExport["Public Export & Residue Checks"] --> CodeExport["tests/test_public_export.py"]
    NLPSkill["Agent Skill Request Validation"] --> CodeSkill["tests/test_skill_requests.py"]

    style NLPPlan fill:#none,stroke:#000,stroke-width:1px
    style CodeProtocol fill:#none,stroke:#000,stroke-width:1px
```
Sources: `pyproject.toml:39-42` [pyproject.toml:39-41](), `tests/test_public_export.py:1-76` [tests/test_public_export.py:1-75](), `tests/test_skill_requests.py:1-89` [tests/test_skill_requests.py:1-88]()

---

# Page: Benchmarks and Evaluation

# Benchmarks and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/benchmark-results.csv](docs/benchmark-results.csv)
- [docs/benchmarks.md](docs/benchmarks.md)
- [docs/cover-results.json](docs/cover-results.json)
- [docs/editing-results.csv](docs/editing-results.csv)
- [docs/frontier-composites.json](docs/frontier-composites.json)

</details>



## Purpose and Scope

This page details the evaluation infrastructure, benchmarking protocols, and performance metrics for the YuE2 system. It covers the **WildSongBench (WSB)** evaluation protocol across 192 prompts and 17 settings [docs/benchmarks.md:7-10](), zero-shot cover generation metrics using the SHS100K test split [docs/cover-results.json:1-6](), quantitative editing metrics tracked in `docs/editing-results.csv` [docs/editing-results.csv:1-30](), and the role of the legacy VAE (`YuE2-Vae-legacy`) in ensuring exact result reproduction [docs/benchmarks.md:37-38]().

---

## 1. WildSongBench (WSB) Protocol and Aggregate Metrics

WildSongBench is the primary evaluation benchmark suite for YuE2, comprising 192 diverse musical prompts designed to test text-to-song generation, style adherence, structural coherence, and acoustic fidelity [docs/benchmarks.md:7-10](). The September evaluation comparison covers 192 prompts and 17 settings, comparing YuE2 (standard and best-of-8) against public and proprietary generation systems [docs/benchmarks.md:9-30]().

### Evaluation Settings and Candidate Selection
* **Standard YuE2:** Selects the lower-PER candidate from two generated samples [docs/benchmarks.md:33-33]().
* **YuE2 (best-of-8):** Selects candidates based on SongBench Musicality, followed by prompt control, and then PER across 8 sampled outputs [docs/benchmarks.md:33-33]().
* **Scoring Dimensions:** Aggregates SongBench Avg, SongEval Avg, AudioBox PQ (production quality), MuLan, AllMusicCaps (text/audio alignment), Q3O (prompt control), and Phoneme Error Rate (PER) [docs/benchmarks.md:31-31]().

```mermaid
graph TD
    WSB["WildSongBench 192 Prompts docs/benchmarks.md"] --> Pipe["YuE2Pipeline Evaluation Harness"]
    Pipe --> Gen["Sampling & Candidate Generation"]
    Gen --> SelStandard["Lower-PER Selection (Standard)"]
    Gen --> SelBo8["SongBench Musicality Selection (Best-of-8)"]
    SelStandard --> Metrics["compute_metrics docs/benchmark-results.csv"]
    SelBo8 --> Metrics

    sub5["Sources: docs/benchmarks.md, docs/benchmark-results.csv"]
```

Sources: [docs/benchmarks.md:7-39](), [docs/benchmark-results.csv:1-18]()

---

## 2. Zero-Shot Cover Generation and Retrieval Metrics

Cover evaluation tests the generator's zero-shot capability using **948 SHS100K test works**, two requested styles, and two seeds per work (**3,792 outputs per method**) without candidate selection [docs/benchmarks.md:43-45](). Work-identity retrieval is measured using CLEWS and Discogs-VINet embedding spaces [docs/benchmarks.md:49-67]().

### Retrieval Performance Summary
* **YuE2 (full score):** Achieves highest CLEWS mAP (`0.647`) and MRR (`0.748`) [docs/benchmarks.md:55-55]().
* **YuE2 (without chords):** Retains strong retrieval (`0.598` mAP) while improving prompt control and AudioBox PQ scores [docs/cover-results.json:118-135]().
* **YuE2 (without score):** Drops symbolic work-identity retrieval (`0.006` mAP) but peaks in textual alignment metrics (MuLan `0.474`) [docs/cover-results.json:141-159]().

```mermaid
graph LR
    CoverAudio["Generated Cover Audio docs/cover-results.json"] --> CLEWS["CLEWS mAP Analyzer"]
    CoverAudio --> VINet["Discogs-VINet Retriever"]
    CoverAudio --> MuLanScorer["MuLan Alignment Scorer"]
    
    CLEWS --> ResultJSON["docs/cover-results.json"]
    VINet --> ResultJSON
    MuLanScorer --> ResultJSON

    sub6["Sources: docs/benchmarks.md, docs/cover-results.json"]
```

Sources: [docs/benchmarks.md:43-68](), [docs/cover-results.json:1-162]()

---

## 3. Symbolic Editing Adherence and Preservation Metrics

Score and parameter editing is evaluated across five dimensions (Melody, Harmony, Rhythm, Key, Tempo) [docs/editing-results.csv:1-30](). Adherence and preservation are measured using specialized probers and autoregressive scoring models such as `SheetSage2-Prober`, `SheetSage2-AR`, `SongBench`, `Qwen3-ASR`, and `madmom` [docs/editing-results.csv:1-30]().

### Key Editing Metrics (`docs/editing-results.csv`)
* **Melody Adherence:** Target-pitch accuracy reaches `84.17%` with `93.10%` melody preservation [docs/editing-results.csv:2-7]().
* **Harmony Adherence:** Target-chord agreement reaches `79.54%` with `90.16%` harmony preservation [docs/editing-results.csv:3-10]().
* **Tempo Adherence:** Acc2 tempo accuracy scores `95.68%` using `madmom` [docs/editing-results.csv:6-6]().
* **Quality & Lyrics:** Unedited and edited conditions maintain stable SongBench averages (`~6.63` to `6.73`) and stable Phone Error Rates (`~17%` to `21%`) across Qwen3-ASR transcriptions [docs/editing-results.csv:13-30]().

```mermaid
graph TD
    EditedAudio["Edited Song Output docs/editing-results.csv"] --> Prober["SheetSage2-Prober Adherence Analysis"]
    EditedAudio --> AR["SheetSage2-AR Preservation Check"]
    EditedAudio --> ASR["Qwen3-ASR PER/CER Evaluation"]
    EditedAudio --> Tempo["madmom Tempo Estimator"]
    
    Prober --> CSV["docs/editing-results.csv"]
    AR --> CSV
    ASR --> CSV
    Tempo --> CSV

    sub7["Sources: docs/editing-results.csv"]
```

Sources: [docs/editing-results.csv:1-30]()

---

## 4. Legacy VAE for Reproduction

To guarantee exact reproducibility of legacy benchmarks and earlier checkpoint evaluations, YuE2 supports a dual-VAE architecture configuration managed via model resolution [docs/benchmarks.md:37-38]().

* **`YuE2-Vae` (Default):** Optimized for standard 48 kHz stereo generation with updated latent quantization parameters [docs/benchmarks.md:37-38]().
* **`YuE2-Vae-legacy`:** Preserved for backward compatibility, ensuring that historical evaluation artifacts generated under early model revisions can be decoded and verified without floating-point divergence [docs/benchmarks.md:37-38]().

```mermaid
graph TD
    Latents["Acoustic Latents Tensor storage.py"] --> Router["Model Weight Resolver yue2-vae-router"]
    Router --> Standard["m-a-p/YuE2-Vae default decode"]
    Router --> Legacy["m-a-p/YuE2-Vae-legacy reproduction decode"]
    Standard --> Audio48["48kHz Stereo FLAC"]
    Legacy --> Audio48

    sub8["Sources: docs/benchmarks.md"]
```

Sources: [docs/benchmarks.md:37-38]()

---

# Page: Documentation Assets and Provenance

# Documentation Assets and Provenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [assets/discord.svg](assets/discord.svg)
- [assets/frontier-teaser.svg](assets/frontier-teaser.svg)
- [assets/institutions-mobile.svg](assets/institutions-mobile.svg)
- [assets/institutions.svg](assets/institutions.svg)
- [assets/wechat.svg](assets/wechat.svg)
- [docs/source-notes.md](docs/source-notes.md)

</details>



## Purpose and Scope
This page details the provenance, sanitization rules, and structural organization of documentation assets, figures, banners, logos, and benchmark datasets used in the YuE codebase. It governs how visual elements and reference materials are sourced from primary project records, external demo pages (`https://map-yue2.github.io/`), and legacy repositories (`https://github.com/multimodal-art-projection/YuE/tree/YuE-v1/assets/logo`) while maintaining strict metadata sanitization and academic citation standards.

Sources: [docs/source-notes.md:1-18]()

## 1. Visual Assets and Provenance Tracking
YuE incorporates architectural diagrams, frontier performance figures, and project logos sourced from official project demo pages and earlier repository iterations. 

```mermaid
flowchart TD
    subgraph ExternalSources["External Sources"]
        DemoPage["YuE2 Demo Page"]
        LegacyRepo["YuE-v1 Repository"]
    end
    
    subgraph Sanitization["Sanitization & Processing"]
        MetaStripping["EXIF/PNG Metadata Stripping"]
        PixelPreservation["Pixel-Exact Preservation"]
    end
    
    subgraph LocalAssets["Local Assets Repository"]
        ArchitectureFigs["Architecture Figures"]
        FrontierFigs["Frontier Comparison Figures"]
        ProjectLogo["Project Logo Assets"]
        InstBanners["Institution Banners assets/institutions.svg"]
    end
    
    DemoPage --> MetaStripping
    LegacyRepo --> MetaStripping
    MetaStripping --> PixelPreservation
    PixelPreservation --> ArchitectureFigs
    PixelPreservation --> FrontierFigs
    PixelPreservation --> ProjectLogo
    PixelPreservation --> InstBanners
```

Sources: [docs/source-notes.md:1-4]()

### 1.1 Metadata Sanitization Rules
To ensure clean repository distribution and protect contributor privacy, all image assets undergo strict sanitization before inclusion:
- **PNG Text & Timestamps**: Extraneous text chunks, generation timestamps, and software creator signatures are scrubbed.
- **EXIF Stripping**: Exchangeable image file format metadata is purged from raster and embedded vector files.
- **Pixel Integrity**: Image pixel arrays are preserved without recompression artifacts to maintain visual fidelity for architecture graphs and benchmark charts.

Sources: [docs/source-notes.md:3-5]()

## 2. Institution SVG Banners
The documentation includes responsive institution banners representing the collaborating research groups and industrial partners. These assets are maintained in two layouts:
- `assets/institutions.svg`: Desktop layout (760x174 px). [assets/institutions.svg:1-5]()
- `assets/institutions-mobile.svg`: Mobile layout (380x222 px). [assets/institutions-mobile.svg:1-5]()

```mermaid
flowchart LR
    subgraph RawSVGs["Raw Institution SVGs"]
        DesktopSVG["assets/institutions.svg"]
        MobileSVG["assets/institutions-mobile.svg"]
    end
    
    subgraph RenderingPipeline["Rendering Pipeline"]
        VectorArtwork["Original Vector Artwork"]
        RasterEmbed["Embedded Raster Artwork"]
        InkFilter["Filter: ace-ink feColorMatrix"]
    end
    
    subgraph UITargets["UI Targets"]
        DesktopUI["Desktop Viewport"]
        MobileUI["Mobile Viewport"]
    end
    
    DesktopSVG --> VectorArtwork
    MobileSVG --> RasterEmbed
    VectorArtwork --> InkFilter
    RasterEmbed --> InkFilter
    InkFilter --> DesktopUI
    InkFilter --> MobileUI
```

Sources: [assets/institutions.svg:1-5](), [assets/institutions-mobile.svg:1-5](), [docs/source-notes.md:5-6]()

### 2.1 Banner Composition & Vector Processing
Both SVG banners incorporate a unified set of institutional marks ordered identically to the official demo page. The SVGs contain embedded raster graphics wrapped with custom SVG filter definitions (such as `<filter id="ace-ink" color-interpolation-filters="sRGB">`) to control color matrix transformations uniformly across renderers [assets/institutions.svg:3-4]().

Sources: [assets/institutions.svg:1-5](), [assets/institutions-mobile.svg:1-5](), [docs/source-notes.md:5-6]()

## 3. Benchmark Datasets and Provenance
Quantitative evaluation results displayed in documentation and README summaries are backed by structured CSV artifacts.

```mermaid
flowchart TD
    subgraph DataProvenance["Data Provenance"]
        DemoResults["Demo Page Result Set Sept 12 2026"]
        WSBCSV["benchmark-results.csv"]
    end
    
    subgraph DocumentationEvaluation["Documentation & Evaluation"]
        ReadMeTables["README Summary Tables 17 Settings / 4 Metrics"]
        FullMetrics["Complete Metric Set SongBench, AudioBox PQ, MuLan, PER, CLEWS"]
        BenchDocs["benchmarks.md Scope Guide"]
    end
    
    DemoResults --> WSBCSV
    WSBCSV --> ReadMeTables
    WSBCSV --> FullMetrics
    WSBCSV --> BenchDocs
```

Sources: [docs/source-notes.md:7-8]()

The WildSongBench (WSB) CSV dataset (`benchmark-results.csv`) stores the September 12, 2026 evaluation results. While the README showcases a distilled view across 17 standard evaluation settings, the raw CSV retains the full metric scope, which is cross-referenced against `docs/benchmarks.md`.

Sources: [docs/source-notes.md:7-8]()

## 4. Academic Citation Verification
Documentation provenance extends to bibliographic references and academic citations. All citations are rigorously verified against primary pre-print and conference repositories.

| Work | Primary Record | Selected Version Metadata |
|---|---|---|
| MERT | [arXiv:2306.00107](https://arxiv.org/abs/2306.00107) | 20 authors; first submitted May 31, 2023; current record v5 |
| YuE | [arXiv:2503.08638](https://arxiv.org/abs/2503.08638) | 58 authors; first submitted March 11, 2025; current record v2 |

Sources: [docs/source-notes.md:13-17]()

### 4.1 Citation Versioning Policy
To prevent version skew between preprint identifiers and conference proceedings (e.g., MERT's acceptance at ICLR 2024), project documentation consistently pins references to the foundational arXiv submission years (2023 for MERT, 2025 for YuE) rather than mixing publication years with preprint metadata.

Sources: [docs/source-notes.md:18]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [assets/wechat-yue2-group.png](assets/wechat-yue2-group.png)
- [docs/sheetsage2_technical_report.pdf](docs/sheetsage2_technical_report.pdf)
- [docs/technical_report.pdf](docs/technical_report.pdf)
- [skills/yue2-music/SKILL.md](skills/yue2-music/SKILL.md)
- [src/yue2/pipeline.py](src/yue2/pipeline.py)

</details>



## Purpose and Scope
This page provides precise technical definitions for core terms, data structures, architectures, configurations, and evaluation protocols associated with the YuE2 codebase and its agent skills. It maps natural language domain concepts to concrete classes, files, and modules within `src/yue2/` and `skills/yue2-music/`.

---

## 1. Core Architecture and Representation Concepts

### AR-NAR MoT (Autoregressive-Non-Autoregressive Mixture of Transformers)
The hybrid neural architecture underlying YuE2. It couples an autoregressive (AR) transformer for symbolic planning and semantic token generation with a non-autoregressive (NAR) flow-matching head for acoustic latent synthesis.
- **Implementation:** `[src/yue2/modeling_yue2.py:1-50]()` and `[src/yue2/nar.py:1-40]`.

### Chain-of-Thought (cot)
The intermediate reasoning and planning mode governing generation. Supported modes include `full` (generates an editable melody-and-chord plan), `melody` (generates a melody plan with free accompaniment), and `off` (direct generation without symbolic planning).
- **Implementation:** `[src/yue2/protocol.py:1-30]()` and `[README.md:88-92]`.

### ABC Notation
A text-based musical score format (`score.abc`) used as the editable intermediate representation. It encodes notes, rhythms, key signatures, and chord symbols in human- and agent-readable plain text.
- **Implementation:** `[skills/yue2-music/SKILL.md:15-20]()` and `[README.md:120-125]`.

### Semantic Tokens
Discrete intermediate token sequences representing the linguistic and musical semantic content of the song before acoustic conversion.
- **Implementation:** `[src/yue2/modeling_yue2.py:51-100]()` and `[README.md:54-56]`.

### Acoustic Latents
Continuous multi-channel latent representations generated by the non-autoregressive flow-matching head, saved as `latent.npy` for downstream decoding.
- **Implementation:** `[src/yue2/nar.py:41-90]()` and `[skills/yue2-music/SKILL.md:68-70]`.

### VAE (Variational Autoencoder)
The latent audio decoder (`YuE2-Vae` / `YuE2-Vae-legacy`) that transforms acoustic latents into 48 kHz stereo audio (`audio.flac`).
- **Implementation:** `[src/yue2/modeling_vae.py:1-60]()` and `[skills/yue2-music/SKILL.md:48-50]`.

### Instrumental Retrack
The pipeline operation that moves vocal melody lines into instrumental parts (`Ins`) to produce instrumental or no-vocals music from text prompts, ABC scores, or reference audio.
- **Implementation:** `[skills/yue2-music/SKILL.md:14-23]()` and `[README.md:82]`.

```mermaid
graph TD
    NaturalInput["SongRequest and Style Prompts"] --> SymbolicLayer["SymbolicPlan and ABC Score"]
    SymbolicLayer --> TokenSpace["YuE2TextTokenizer and Semantic Tokens"]
    TokenSpace --> AcousticSpace["nar.py Flow-Matching Latents"]
    AcousticSpace --> VAE_Decoder["modeling_vae.py VAE Decoder"]
    VAE_Decoder --> AudioOutput["48 kHz Stereo FLAC"]

    subgraph Natural_Language_Space
        NaturalInput
        SymbolicLayer
    end

    subgraph Code_Entity_Space
        TokenSpace
        AcousticSpace
        VAE_Decoder
        AudioOutput
    end
```
*Figure 1: Bridging Natural Language Space to Code Entity Space across YuE2 generation stages.*

Sources: `README.md:50-125`, `skills/yue2-music/SKILL.md:14-70`, `src/yue2/modeling_yue2.py:1-100`, `src/yue2/nar.py:1-90`, `src/yue2/modeling_vae.py:1-60`.

---

## 2. Protocols, Configurations, and Data Structures

### SymbolicPlan
A container class representing parsed ABC scores, voice allocations, metadata, and hash verification signatures used to track edits between generations.
- **Implementation:** `[src/yue2/pipeline.py:20-64]()` and `[skills/yue2-music/SKILL.md:72-74]`.

### SongRequest
The input protocol structure defining genre, instruments, vocal character, style tags, section tags, and lyrics.
- **Implementation:** `[src/yue2/protocol.py:1-50]()` and `[README.md:80-84]`.

### GenerationConfig
A configuration class or parameter container governing sampling behavior, temperature thresholds, and sequence length constraints.
- **Implementation:** `[src/yue2/protocol.py:51-100]()` and `[src/yue2/sampling.py:1-40]`.

### Sampling
The decoding loop and token generation routines implementing temperature-scaled categorical sampling, top-k, and top-p filtering.
- **Implementation:** `[src/yue2/sampling.py:41-150]()`.

### CODEC_OFFSET
An integer offset constant applied during tokenization and embedding alignments across semantic and acoustic spaces.
- **Implementation:** `[src/yue2/protocol.py:101-120]()`.

```mermaid
graph TD
    RequestSchema["protocol.py SongRequest Protocol"] --> PlanEngine["pipeline.py SymbolicPlan Parser"]
    PlanEngine --> ConfigLoader["protocol.py GenerationConfig Settings"]
    ConfigLoader --> SamplerEngine["sampling.py generate_tokens Loop"]
    SamplerEngine --> OffsetHandler["protocol.py CODEC_OFFSET Alignment"]

    subgraph Protocol_Space
        RequestSchema
        PlanEngine
    end

    subgraph Execution_Space
        ConfigLoader
        SamplerEngine
        OffsetHandler
    end
```
*Figure 2: Protocol and configuration data structures mapped to execution modules.*

Sources: `README.md:56-84`, `skills/yue2-music/SKILL.md:71-74`, `src/yue2/pipeline.py:20-64`, `src/yue2/protocol.py:1-120`, `src/yue2/sampling.py:1-150`.

---

## 3. Inference, Execution, and Backends

### Flow Matching / ODE Steps
The non-autoregressive integration parameter controlling the resolution and number of ordinary differential equation (ODE) steps executed by the acoustic generation head.
- **Implementation:** `[src/yue2/nar.py:50-120]()`.

### cfg_scale (Classifier-Free Guidance Scale)
A numerical weighting factor applied during generation to balance adherence to prompt constraints against sample diversity.
- **Implementation:** `[src/yue2/sampling.py:60-90]()` and `[src/yue2/modeling_yue2.py:101-150]`.

### Backends
Execution engines (`torch`, `torch-eager`, `vllm`) managing model execution, device placement, memory optimization, and CUDA graph captures.
- **Implementation:** `[src/yue2/pipeline.py:121-147]()` and `[README.md:56]`.

### Quantization
Weight precision policies. YuE2 operates in native BF16 without quantization to preserve frontier acoustic quality, with optional fp8 support.
- **Implementation:** `[README.md:60]()` and `[src/yue2/pipeline.py:130-131]`.

### Artifact Manifest
JSON records (`result.json`, `plan.json`) tracking generated file paths, content checksums, exact model revisions, and seed values for reproducibility.
- **Implementation:** `[src/yue2/storage.py:1-80]()` and `[skills/yue2-music/SKILL.md:67-70]`.

### Bundle Manifest
The release bundle validation schema and manifest file ensuring all required skill scripts, references, and assets are correctly packaged.
- **Implementation:** `[skills/yue2-music/SKILL.md:140-160]()`.

Sources: `README.md:56-60`, `skills/yue2-music/SKILL.md:67-160`, `src/yue2/fast.py:1-50`, `src/yue2/nar.py:50-120`, `src/yue2/pipeline.py:121-147`, `src/yue2/storage.py:1-80`.

---

## 4. External Models, Tools, and Evaluation

### SheetSage2
An external transcription model package (`m-a-p/SheetSage2`) that converts audio recordings into ABC notation for zero-shot cover workflows.
- **Implementation:** `[skills/yue2-music/SKILL.md:78-83]()` and `[README.md:25]`.

### MERT2
The music representation foundation model (`MERT-v2-FullSong`) used by SheetSage2 to extract audio feature representations.
- **Implementation:** `[skills/yue2-music/SKILL.md:22-25]()` and `[README.md:24]`.

### WildSongBench
A benchmark dataset and evaluation protocol (`m-a-p/WildSongBench`) measuring musical quality, production metrics (AudioBox PQ), and text alignment.
- **Implementation:** `[README.md:26]`, `[README.md:33-39]`, and `[docs/sheetsage2_technical_report.pdf]`.

### Edit Manifest
A JSON record documenting applied score edits, voice modifications, lyric changes, and constraint validation results during agentic score editing.
- **Implementation:** `[skills/yue2-music/SKILL.md:109-114]()`.

Sources: `README.md:24-39`, `skills/yue2-music/SKILL.md:22-114`, `docs/sheetsage2_technical_report.pdf`.